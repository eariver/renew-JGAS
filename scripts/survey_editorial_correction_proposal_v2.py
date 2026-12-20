#!/usr/bin/env python3
"""DM021-P1 read-only editorial-correction proposal validator (preparatory).

No writes, no approval, no reason enum, no State adoption, no CLI, no PASS
generation. Two entry points:

  prepare_proposal(root, state_path, authoring_path, proposal_id)
      Read-only current-before validation plus real proposed derivation from a
      new publication-authored input. Returns the prospective proposal, the
      independently derived canonical proposed-reader bytes and mechanical
      binding data in memory. The proposed reader FILE need not exist yet.

  validate_proposal(root, state_path, proposal_path, scope_review_path=None)
      Re-derives before/proposal from actual named FILE bytes, compares exact
      canonical proposed-reader bytes and all bindings/plan rows, and
      optionally binds the existing independent scope review. Returns a typed
      deterministic result (REVIEW_REQUIRED or REVIEW_BOUND_PROPOSAL) plus
      input hashes. Never a Reader-Surface PASS, Gate or revalidation record.

All refusals raise ProposalError (a ValueError) with a machine-readable code
prefix. Entry snapshots (consumed-file bytes, full source/survey trees, HEAD,
config) are rechecked before return; any mid-call drift refuses.
"""
from __future__ import annotations

import json
import os
import re
import stat as _stat
from pathlib import Path
from typing import Any

from scripts import survey_agent_control_v2 as agent
from scripts import survey_longform_derivation_v2 as longform_derivation
from scripts import survey_longform_generated_v2 as longform_generated
from scripts import survey_production_v2 as core
from scripts import survey_publication_v2 as publication
from scripts import survey_quality_v2 as quality
from scripts import survey_reader_publication_v2 as reader
from scripts import survey_reader_surface_gate_v2 as surface_gate
from scripts import survey_schema_v2 as schema_gate
from scripts import survey_weekly_derivation_v2 as weekly

from scripts import survey_publication_set_v2 as _setmod  # type: ignore

from scripts import survey_editorial_publication_v2 as _edpub  # type: ignore

# DM022 pre-Architecture (C2 publication/editorial consumer, P1). Contract a345bb95
# S11, ROOT FULL 0425c530 S5, R4 row25, R6 row14 (ORIGINAL validation checkpoint).
# PREARCH is upstream RESEARCH only; publication activation/_record_kind/
# revalidation pointer NEVER accept it. R6 row14 expected = original validation
# checkpoint DRAFT_COMPLETE->VALIDATED_DRAFT + validation in checkpoints (NOT
# downstream selection/architecture/draft graph; those are R4 row25 separate).
# Classification read precedes role admission; downstream consumption follows.
PREARCH_KIND = "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1"
PREARCH_REASON = "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION"


def _dm022_is_prearch_record(record: object) -> bool:
    return (
        isinstance(record, dict)
        and record.get("kind") == PREARCH_KIND
        and record.get("reason") == PREARCH_REASON
    )


def _dm022_refuse_prearch_at_validation_site(record: object, label: str) -> None:
    if _dm022_is_prearch_record(record):
        raise _fail(
            "DM022_WRONG_FAMILY",
            f"{label}: PREARCH research node refused at original validation "
            "checkpoint site (expected DRAFT_COMPLETE->VALIDATED_DRAFT validation)",
        )


def _has_pointer(state: dict[str, Any]) -> bool:
    return isinstance(state, dict) and state.get("publication_revalidation_provenance") is not None


def _require_selection_strict(root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    """Strict frozen selection. Genuine no-pointer returns via L; invalid fail-closed.

    Unknown/missing/invalid revalidation/selection must fail closed at public call, never old canonical fallback.
    """
    sel = _setmod.resolve_publication_selection(root, cfg, state)
    if not isinstance(sel, dict):
        raise _fail("SELECTION_SHAPE", "selection shape invalid")
    return sel


def _versioned_active_selection(root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> dict[str, Any] | None:
    """Return frozen L selection when VERSIONED_ACTIVE, else None. Strict (no swallow).

    Unknown/missing/invalid when pointer present fails closed; genuine no-pointer initial returns None.
    """
    if isinstance(state, dict) and state.get("publication_revalidation_provenance") is None:
        return None
    sel = _setmod.resolve_publication_selection(root, cfg, state)
    if not isinstance(sel, dict):
        raise _fail("SELECTION_SHAPE", "selection shape invalid")
    if sel.get("mode") == "VERSIONED_ACTIVE":
        return sel
    return None


def _selected_renewal_proof_ref(
    root: Path, cfg: dict[str, Any], state: dict[str, Any]
) -> dict[str, Any] | None:
    """Derive the expected renewal proof from the sole State-selected seal.

    Returns None on the ordinary path (existing behavior unchanged). Refuses
    when VERSIONED_ACTIVE selects a seal whose bound proof bytes moved (no
    inert adoption, no canonical fallback).
    """
    sel = _versioned_active_selection(root, cfg, state)
    if sel is None:
        return None
    set_ref = sel.get("active_set_ref") or sel.get("set_ref")
    if not isinstance(set_ref, dict):
        raise _fail("SELECTION_SHAPE", "VERSIONED_ACTIVE without set_ref")
    try:
        seal = core.load_json(core.repo_local_path(root, str(set_ref["path"]), "State-selected seal"))
    except (OSError, ValueError, KeyError) as exc:
        raise _fail("SELECTION_SHAPE", f"State-selected seal unreadable: {exc}") from exc
    if not isinstance(seal, dict) or seal.get("kind") != "VERSIONED_RENEWAL_SET_V1":
        return None
    proof_ref = seal.get("renewal_proof_ref")
    if not isinstance(proof_ref, dict) or set(proof_ref) != {"path", "sha256"}:
        raise _fail("SELECTION_SHAPE", "State-selected seal proof ref invalid")
    try:
        live = core.sha256_file(core.repo_local_path(root, str(proof_ref["path"]), "State-selected proof"))
    except (OSError, ValueError, KeyError) as exc:
        raise _fail("SELECTION_SHAPE", f"State-selected proof unreadable: {exc}") from exc
    if live != proof_ref["sha256"]:
        raise _fail("SELECTION_SHAPE", "State-selected seal proof bytes changed")
    return {"path": str(proof_ref["path"]), "sha256": str(proof_ref["sha256"])}


def _renewal_lineage_scope_rel(col: _Collector, root: Path, receipt: dict[str, Any]) -> str:
    """Exact original scope via verified prior proof/basis/HIST lineage (renewal only).

    Strict kind: only for VERSIONED_RENEWAL_SOURCE_V1. Reloads renewal basis
    via collector pins, then HIST verdict on prior record (reloaded, never a
    caller dict), takes latest EDITORIAL original_scope_ref (exact path+SHA,
    live bytes verified). Same-reader renewal never changes reader, so this
    early scope remains valid for both U and C gates; replacement scope at a
    different path is never substituted. No fresh P2V SCOPE_BOUND on original
    old proposal is inferred. Raw receipt kind/sha unchanged; internal view
    carries explicit path provenance only.
    """
    if not isinstance(receipt, dict) or receipt.get("kind") != "VERSIONED_RENEWAL_SOURCE_V1":
        raise _fail("RENEWAL_SCOPE_KIND", "lineage scope requires VERSIONED_RENEWAL_SOURCE_V1 receipt")
    basis_ref = receipt.get("renewal_basis_ref")
    if not isinstance(basis_ref, dict) or set(basis_ref) != {"path", "sha256"}:
        raise _fail("RENEWAL_SCOPE_SHAPE", "renewal receipt lacks exact renewal_basis_ref")
    basis_rel = col.pinned({"path": basis_ref["path"], "sha256": basis_ref["sha256"]},
                           "renewal basis for lineage scope")
    try:
        basis = json.loads(col.files[basis_rel].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("RENEWAL_SCOPE_UNREADABLE", f"renewal basis not JSON: {exc}") from exc
    if not isinstance(basis, dict):
        raise _fail("RENEWAL_SCOPE_UNREADABLE", "renewal basis is not an object")
    prior_ref = basis.get("prior_record_ref")
    if not isinstance(prior_ref, dict) or set(prior_ref) != {"path", "sha256"}:
        raise _fail("RENEWAL_SCOPE_SHAPE", "renewal basis lacks exact prior_record_ref")
    # Pin prior record for stability (HIST reloads independently below).
    prior_rel = col.pinned({"path": prior_ref["path"], "sha256": prior_ref["sha256"]},
                           "prior record for lineage scope")
    _ = prior_rel
    from scripts import survey_versioned_renewal_history_v2 as _hist
    try:
        verdict = _hist.verify_versioned_history(root, str(prior_ref["path"]))
    except Exception as exc:
        code = getattr(exc, "code", None) or "HISTORY_DIGEST_MISMATCH"
        raise _fail(str(code), f"lineage scope history invalid: {exc}") from exc
    if not isinstance(verdict, dict):
        raise _fail("RENEWAL_SCOPE_SHAPE", "lineage history verdict not a dict")
    lineage = verdict.get("materialization_lineage", [])
    if not isinstance(lineage, list):
        raise _fail("RENEWAL_SCOPE_SHAPE", "lineage materialization not a list")
    editorial = [e for e in lineage if isinstance(e, dict) and e.get("kind") == "EDITORIAL"]
    if not editorial:
        raise _fail("REVIEW_TARGET_MISMATCH", "no editorial materialization producer in selected chain")
    scope_ref = editorial[-1].get("original_scope_ref", {})
    if not isinstance(scope_ref, dict) or set(scope_ref) != {"path", "sha256"}:
        raise _fail("REVIEW_TARGET_MISMATCH", "lineage scope ref invalid")
    scope_rel = col.pinned({"path": scope_ref["path"], "sha256": scope_ref["sha256"]},
                           "lineage scope review (early scope)")
    return scope_rel


def _dispatch_generated_receipt(root: Path, receipt_path: Path, state_path: Path):
    """Receipt header new-variant dispatch using actual `generator_route` (not old fakes).

    Editorial kind EDITORIAL_PUBLICATION_SOURCE_V1 dispatches to the high validator
    (actual P1 after retention, public refusal maintained) and returns its accepted context.
    Renewal kind VERSIONED_RENEWAL_SOURCE_V1 dispatches to the public
    validate_renewal_receipt (detached CURRENT proof, fully reloads basis/proof/build
    + Layer-B HIST+CURRENT closure/contract, no caller dict, raw kind/sha unchanged).
    Old canonical branches return None (caller uses Weekly/Longform dispatch, H owns).
    Fail-closed on unknown kind; no silent fallback, no cross-kind field guess.
    """
    raw = core.load_json(receipt_path)
    if not isinstance(raw, dict):
        raise _fail("RECEIPT_UNREADABLE", "generated receipt is not a JSON object")
    kind = raw.get("kind")
    if kind == "VERSIONED_RENEWAL_SOURCE_V1":
        gen = raw.get("generator_route")
        if gen not in ("WEEKLY_GENERATED_V2", "LONGFORM_GENERATED_V1"):
            raise _fail("RECEIPT_GENERATOR_ROUTE", f"renewal receipt generator_route invalid: {gen!r}")
        from scripts import survey_versioned_renewal_v2 as _renewal_high
        try:
            verdict = _renewal_high.validate_renewal_receipt(root, receipt_path)
        except ValueError as exc:
            if isinstance(exc, ProposalError):
                raise
            raise _fail("RENEWAL_RECEIPT_INVALID", str(exc)) from exc
        receipt = verdict.get("receipt") if isinstance(verdict, dict) else None
        if not isinstance(receipt, dict) or receipt.get("kind") != "VERSIONED_RENEWAL_SOURCE_V1":
            raise _fail("RENEWAL_RECEIPT_MISMATCH", "renewal validator returned mismatched kind")
        if receipt.get("generator_route") != gen:
            raise _fail("RENEWAL_RECEIPT_MISMATCH", "renewal validator returned mismatched generator_route")
        return receipt
    if kind == "EDITORIAL_PUBLICATION_SOURCE_V1":
        gen = raw.get("generator_route")
        if gen not in ("WEEKLY_GENERATED_V2", "LONGFORM_GENERATED_V1"):
            raise _fail("RECEIPT_GENERATOR_ROUTE", f"editorial receipt generator_route invalid: {gen!r}")
        # H requires repo-relative refs (absolute refused); P1 internally
        # carries absolute safe pins, so relativize at this boundary only.
        _hroot = Path(root).resolve()
        def _rel_for_h(value: str | Path) -> str:
            if isinstance(value, Path) and value.is_absolute():
                try:
                    return value.resolve().relative_to(_hroot).as_posix()
                except ValueError:
                    pass
            return value.as_posix() if isinstance(value, Path) else str(value)
        try:
            validated = _edpub.validate_editorial_receipt(
                root, _rel_for_h(receipt_path), _rel_for_h(state_path))
        except ValueError as exc:
            raise _fail("EDITORIAL_RECEIPT_INVALID", str(exc)) from exc
        if not isinstance(validated, dict) or validated.get("generator_route") != gen:
            raise _fail("EDITORIAL_RECEIPT_MISMATCH", "H validator returned mismatched generator_route")
        return validated
    if kind not in (None, "WEEKLY_PUBLICATION_SOURCE_V1", "LONGFORM_PUBLICATION_SOURCE_V1", "EDITORIAL_CORRECTION_SCOPE_V1"):
        # Unknown receipt kind fails closed explicitly (never silent
        # pass-through to canonical validators). Legacy kind absence stays on
        # strict Weekly/Longform schema.
        raise _fail("RECEIPT_KIND_UNKNOWN", f"generated receipt kind unknown: {kind!r}")
    # Old canonical branches retained strict (H owns Weekly/Longform dispatch).
    return None


def _derive_route_for_generator(generator_route: str) -> str:
    """Map actual generator_route to derivation loader key (not old profile fakes)."""
    if generator_route == "LONGFORM_GENERATED_V1":
        return LONGFORM_ROUTE
    if generator_route == "WEEKLY_GENERATED_V2":
        return WEEKLY_ROUTE
    raise _fail("RECEIPT_GENERATOR_ROUTE", f"unknown generator_route for derivation: {generator_route!r}")

PROPOSAL_SCHEMA = Path("schemas/editorial-correction-proposal-v2.schema.json")
# Strict token grammar: full-match only (no trailing-newline acceptance via `$`).
PROPOSAL_ID_RE = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
PROPOSAL_FILES = ("authoring-input.json", "reader-surface-input-v2.json", "proposal.json")
SCOPE_VERSION = "EDITORIAL_CORRECTION_SCOPE_V1"
SCOPE_CHECK_ID = "EDITORIAL_CORRECTION_SCOPE"
RESULT_REQUIRED = "REVIEW_REQUIRED"
RESULT_BOUND = "REVIEW_BOUND_PROPOSAL"

LONGFORM_ROUTE = "LONGFORM_SPECIAL"
WEEKLY_ROUTE = "WEEKLY_MAGAZINE"

# Frozen research/Architecture authority names (explicit enumeration).
# Includes the Draft authored archive; EXCLUDES mutable publication-authored
# inputs (publication-semantic-input / publication-authored-input) and all
# State/QA/tool/current-publication metadata (handled as operational graph
# members with COPY/KEEP per policy, never frozen digest members).
FROZEN_REF_PREFIXES = (
    "production-profile",
    "issue-architecture",
    "synthesis-",
    "draft-",
    "drafting-authored-archive",
    "drafting-archive",
    "evidence-",
    "edition-views-",
    "discovery-",
    "screening-",
    "candidate-",
    "selection",
    "materiality-",
    "profile-completeness",
    "accepted-draft-archive",
)


class ProposalError(ValueError):
    """Typed read-only refusal. Message starts with a CODE: prefix."""


def _fail(code: str, detail: str) -> ProposalError:
    return ProposalError(f"{code}: {detail}")


class _Collector:
    """Pins every directly consumed file's bytes; reverify() proves stability.

    Raw-first safety: lexical traversal/alias checks precede any read; config
    is routed through safe(); root is normalized once; FIFO/device refused;
    reverify() rechecks path safety/type plus bytes/HEAD/config.
    """

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.files: dict[str, bytes] = {}
        self.head = core.repository_commit_sha(self.root)
        # Route config through safe() so alias/regular checks precede hashing.
        cfg_rel = core.DEFAULT_CONFIG.as_posix()
        cfg_abs = self.safe(cfg_rel, "implementation config")
        self.config_sha = core.sha256_bytes(self.files[self.rel(cfg_abs)])

    def rel(self, path: Path) -> str:
        return path.resolve().relative_to(self.root).as_posix()

    def _check_ancestors(self, lexical: Path, label: str, raw: str) -> None:
        # Walk lexical components from repo root to parent; refuse symlinked
        # ancestors before any resolution (resolving first would erase alias).
        try:
            rel_parent = lexical.parent.relative_to(self.root)
            rel_parts: tuple[str, ...] = rel_parent.parts
        except ValueError:
            raise _fail("PATH_NOT_REPO_LOCAL", f"{label} escapes repository: {raw}") from None
        current = self.root
        for part in rel_parts:
            if part in ("..", ".", ""):
                raise _fail("PATH_TRAVERSAL", f"{label} has unsafe component: {raw}")
            current = current / part
            try:
                if current.is_symlink():
                    raise _fail("PATH_ALIAS", f"{label} has symlinked ancestor: {raw}")
            except OSError as exc:
                raise _fail("PATH_UNREADABLE", f"{label} ancestor unreadable: {raw}: {exc}") from exc

    def safe(self, value: str | Path, label: str) -> Path:
        """Repo-local regular non-symlink file; pins bytes on read (raw-first)."""
        raw = value.as_posix() if isinstance(value, Path) else str(value)
        if "\\" in raw:
            raise _fail("PATH_TRAVERSAL", f"{label} must not contain backslashes: {raw}")
        if ".." in Path(raw).parts:
            raise _fail("PATH_TRAVERSAL", f"{label} contains dotdot lexically: {raw}")
        if Path(raw).is_absolute():
            lexical = Path(raw)
            # Absolute inputs must still be inside root; ancestor walk below
            # enforces containment before resolution.
            if ".." in lexical.parts:
                raise _fail("PATH_TRAVERSAL", f"{label} contains dotdot: {raw}")
        else:
            lexical = self.root / raw
        # Leaf symlink refused before resolution (lstat, no follow).
        try:
            if lexical.is_symlink():
                raise _fail("PATH_ALIAS", f"{label} is a symlink: {raw}")
        except OSError as exc:
            raise _fail("PATH_UNREADABLE", f"{label} leaf unreadable: {raw}: {exc}") from exc
        self._check_ancestors(lexical, label, raw)
        candidate = lexical.resolve()
        try:
            rel = candidate.relative_to(self.root).as_posix()
        except ValueError:
            raise _fail("PATH_NOT_REPO_LOCAL", f"{label} escapes repository: {raw}") from None
        if ".." in Path(rel).parts:
            raise _fail("PATH_TRAVERSAL", f"{label} contains dotdot after resolve: {raw}")
        # Post-resolve type: must be regular file (no FIFO/device/dir/symlink).
        try:
            st = candidate.lstat()
        except OSError as exc:
            raise _fail("PATH_MISSING", f"{label} missing: {rel}: {exc}") from exc
        if _stat.S_ISLNK(st.st_mode):
            raise _fail("PATH_ALIAS", f"{label} resolves through a symlink: {rel}")
        if not _stat.S_ISREG(st.st_mode):
            # Covers FIFO/device/directory/socket; never open them.
            if candidate.is_symlink():
                raise _fail("PATH_ALIAS", f"{label} is a symlink: {rel}")
            if not candidate.exists():
                raise _fail("PATH_MISSING", f"{label} missing: {rel}")
            raise _fail("PATH_NOT_REGULAR", f"{label} not a regular file: {rel}")
        if not candidate.is_file():
            raise _fail("PATH_MISSING", f"{label} missing: {rel}")
        try:
            data = candidate.read_bytes()
        except OSError as exc:
            raise _fail("PATH_UNREADABLE", f"{label} unreadable: {rel}: {exc}") from exc
        previous = self.files.get(rel)
        if previous is not None and previous != data:
            raise _fail("STABILITY_VIOLATION", f"{label} changed mid-inspection: {rel}")
        self.files[rel] = data
        return candidate

    def pinned(self, ref: dict[str, Any], label: str) -> str:
        """Pin a {path,sha256} record against live bytes; return repo rel path."""
        if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
            raise _fail("REF_SHAPE", f"{label} is not an exact {{path,sha256}} record")
        live = self.safe(ref["path"], label)
        rel = self.rel(live)
        if core.sha256_bytes(self.files[rel]) != ref["sha256"]:
            raise _fail("REF_DRIFT", f"{label} bytes differ from recorded sha256: {rel}")
        return rel

    def reverify(self) -> None:
        # Reverify path safety/type (ancestor alias, regular file) plus bytes;
        # a replaced link that still serves old bytes must still refuse.
        for rel, data in self.files.items():
            full = self.root / rel
            try:
                # Ancestor alias recheck (lexical, before resolve).
                cursor = self.root
                for part in Path(rel).parent.parts:
                    if part in ("..", ".", ""):
                        raise _fail("PATH_TRAVERSAL", f"consumed path has unsafe part: {rel}")
                    cursor = cursor / part
                    if cursor.is_symlink():
                        raise _fail("PATH_ALIAS", f"consumed ancestor became symlink: {rel}")
                st = full.lstat()
            except OSError as exc:
                raise _fail("PATH_UNREADABLE", f"consumed file unreadable: {rel}: {exc}") from exc
            if _stat.S_ISLNK(st.st_mode):
                raise _fail("PATH_ALIAS", f"consumed file became symlink: {rel}")
            if not _stat.S_ISREG(st.st_mode):
                raise _fail("PATH_NOT_REGULAR", f"consumed file not regular: {rel}")
            try:
                live = full.read_bytes()
            except OSError as exc:
                raise _fail("PATH_UNREADABLE", f"consumed file unreadable: {rel}: {exc}") from exc
            if live != data:
                raise _fail("STABILITY_VIOLATION", f"consumed file changed: {rel}")
        if core.repository_commit_sha(self.root) != self.head:
            raise _fail("HEAD_MOVED", "repository HEAD changed during inspection")
        # Config safety + bytes (config is also in files, but check explicitly).
        cfg_rel = core.DEFAULT_CONFIG.as_posix()
        cfg_full = self.root / cfg_rel
        try:
            if cfg_full.is_symlink():
                raise _fail("PATH_ALIAS", "implementation config became symlink")
            if not _stat.S_ISREG(cfg_full.lstat().st_mode):
                raise _fail("PATH_NOT_REGULAR", "implementation config not regular")
            if core.sha256_bytes(self.files[cfg_rel]) != self.config_sha:
                raise _fail("CONFIG_DRIFT", "implementation config changed during inspection")
            if cfg_full.read_bytes() != self.files[cfg_rel]:
                raise _fail("CONFIG_DRIFT", "implementation config changed during inspection")
        except KeyError:
            raise _fail("CONFIG_DRIFT", "implementation config not pinned")


def _resolve_tree_base(root_resolved: Path, value: Path, label: str) -> Path:
    # Resolve edition-tree bases against the repo root (never PROCESS CWD).
    if value.is_absolute():
        lexical = value
    else:
        # Repo-relative: join with root without touching CWD.
        lexical = root_resolved / value
    if "\\" in str(value) or ".." in Path(str(value)).parts:
        raise _fail("PATH_TRAVERSAL", f"{label} must be repo-local without dotdot: {value}")
    # Ancestor alias check on lexical path before resolve.
    try:
        rel_parent = lexical.parent.relative_to(root_resolved)
    except ValueError:
        # Base itself may be root-relative; check base containment after resolve.
        pass
    else:
        cursor = root_resolved
        for part in rel_parent.parts:
            cursor = cursor / part
            if cursor.is_symlink():
                raise _fail("TREE_ALIAS", f"{label} has symlinked ancestor: {value}")
    if lexical.is_symlink():
        raise _fail("TREE_ALIAS", f"{label} base is a symlink: {value}")
    candidate = lexical.resolve()
    try:
        candidate.relative_to(root_resolved)
    except ValueError:
        raise _fail("PATH_NOT_REPO_LOCAL", f"{label} escapes repository: {value}") from None
    return candidate


def _tree_map(root: Path, source_root: Path, survey_root: Path) -> dict[str, str]:
    """Full byte map of the two edition trees (strict, root-anchored).

    Never resolves Profile-relative roots against PROCESS CWD; both bases are
    resolved against ``root``. Rejects symlink dirs/files, FIFO/device nodes;
    never silently skips symlink directories in a supposed complete inventory.
    """
    root_resolved = root.resolve()
    result: dict[str, str] = {}
    for base, label in ((source_root, "edition source_root"), (survey_root, "edition survey_root")):
        resolved_base = _resolve_tree_base(root_resolved, base, label)
        if not resolved_base.exists():
            raise _fail("TREE_MISSING", f"{label} missing: {base}")
        if not resolved_base.is_dir() or resolved_base.is_symlink():
            raise _fail("TREE_NOT_DIR", f"{label} not a directory: {base}")
        for dirpath, dirnames, filenames in os.walk(resolved_base):
            # Reject symlinked directories explicitly (never silently skip).
            for dirname in list(dirnames):
                full_dir = Path(dirpath) / dirname
                try:
                    if full_dir.is_symlink():
                        rel_d = full_dir.resolve().relative_to(root_resolved).as_posix() \
                            if str(full_dir.resolve()).startswith(str(root_resolved)) else str(full_dir)
                        raise _fail("TREE_ALIAS", f"symlink directory inside edition tree: {rel_d}")
                    if not full_dir.is_dir():
                        raise _fail("TREE_NOT_DIR", f"non-directory inside edition tree: {full_dir}")
                except OSError as exc:
                    raise _fail("PATH_UNREADABLE", f"edition tree dir unreadable: {full_dir}: {exc}") from exc
                if dirname == ".git":
                    dirnames.remove(dirname)
            # Remove .git if present (exact name match, after alias checks).
            if ".git" in dirnames:
                dirnames.remove(".git")
            for name in filenames:
                full = Path(dirpath) / name
                try:
                    rel = full.resolve().relative_to(root_resolved).as_posix()
                except ValueError:
                    raise _fail("PATH_NOT_REPO_LOCAL", f"edition tree file escapes root: {full}") from None
                if full.is_symlink():
                    raise _fail("TREE_ALIAS", f"symlink inside edition tree: {rel}")
                try:
                    st = full.lstat()
                except OSError as exc:
                    raise _fail("PATH_UNREADABLE", f"edition tree file unreadable: {rel}: {exc}") from exc
                if not _stat.S_ISREG(st.st_mode):
                    raise _fail("TREE_NOT_REGULAR", f"non-regular file inside edition tree: {rel}")
                try:
                    result[rel] = core.sha256_file(full)
                except OSError as exc:
                    raise _fail("PATH_UNREADABLE", f"edition tree file unreadable: {rel}: {exc}") from exc
    return result


def _check_proposal_id(proposal_id: str) -> None:
    # True full-match (strict terminal grammar); trailing newline rejected.
    if not isinstance(proposal_id, str) or PROPOSAL_ID_RE.fullmatch(proposal_id) is None:
        raise _fail("BAD_PROPOSAL_ID", f"proposal_id must full-match {PROPOSAL_ID_RE.pattern}")


def _eligibility(state: dict[str, Any]) -> None:
    problems: list[str] = []
    if state.get("lifecycle_state") != "VALIDATED_DRAFT":
        problems.append("requires healthy VALIDATED_DRAFT")
    if state.get("human_gates", {}).get("architecture_review") != "approved":
        problems.append("requires approved Architecture Review")
    if state.get("human_gates", {}).get("publication_preview") != "pending" or \
            state.get("human_gate_provenance", {}).get("publication_preview") is not None:
        problems.append("forbids Publication Preview decision/provenance")
    if any(state.get("machine_checkpoints", {}).get(n) != "pending"
           for n in ("publication_preview", "freeze", "release")):
        problems.append("forbids resolved downstream checkpoint")
    if state.get("exception_gate", {}).get("status") != "inactive":
        problems.append("forbids active Exception Gate")
    if problems:
        raise _fail("INELIGIBLE_STATE", "; ".join(problems))


def _route_of(profile: dict[str, Any]) -> str:
    if profile.get("research_profile") == "THEMATIC" and \
            profile.get("publication_profile") == "LONGFORM_SPECIAL":
        return LONGFORM_ROUTE
    if profile.get("research_profile") == "WEEKLY" and \
            profile.get("publication_profile") == WEEKLY_ROUTE:
        return WEEKLY_ROUTE
    raise _fail("UNSUPPORTED_ROUTE", "P1 supports THEMATIC/LONGFORM_SPECIAL and WEEKLY/WEEKLY_MAGAZINE only")


def _original_checkpoint(col: _Collector, root: Path,
                         state: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, str]]]:
    ref = (state.get("checkpoint_provenance") or {}).get("validation")
    if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
        raise _fail("ORIGINAL_REF_INVALID", "State lacks exact validation checkpoint reference")
    record_path = col.safe(ref["path"], "original validation checkpoint")
    if core.sha256_bytes(col.files[col.rel(record_path)]) != ref["sha256"]:
        raise _fail("ORIGINAL_CHECKPOINT_DRIFT", "original checkpoint bytes differ from State pin")
    record = schema_gate.load_and_validate_json(record_path, root / agent.CHECKPOINT_SCHEMA,
                                                 label="original validation checkpoint")
    # R6 row14 (ROOT-corrected): expected original validation checkpoint
    # DRAFT_COMPLETE->VALIDATED_DRAFT + validation in checkpoints. PREARCH refuses
    # here as wrong family; upstream PREARCH nodes resolve separately via LOW R4.
    _dm022_refuse_prearch_at_validation_site(record, "original validation checkpoint")
    if record.get("issue_id") != state.get("issue_id") or \
            record.get("from_state") != "DRAFT_COMPLETE" or \
            record.get("to_state") != "VALIDATED_DRAFT" or \
            "validation" not in record.get("checkpoints", []):
        raise _fail("ORIGINAL_IDENTITY_MISMATCH", "original checkpoint identity/producer mismatch")
    rows = record.get("artifacts", [])
    names = [row.get("name") for row in rows]
    if len(set(names)) != len(names):
        raise _fail("ORIGINAL_DUPLICATE_ROLE", "original checkpoint has duplicate artifact roles")
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"name", "path", "sha256"}:
            raise _fail("ORIGINAL_ROW_SHAPE", f"original row fields invalid: {row.get('name')}")
    return record, rows


def _active_effective(col: _Collector, root: Path, cfg: dict[str, Any], state: dict[str, Any],
                      original_rows: list[dict[str, str]]) -> tuple[dict[str, Any], dict[str, Any] | None]:
    # Group C repeat support (contract §§5/8): canonical + active-set before-graphs.
    # When L reports VERSIONED_ACTIVE, the active_effective map is the versioned
    # map (active7 projection + versioned Candidate), never stale canonical bytes.
    # Prior immutable versioned publication/staged/seal/Candidate bytes are KEEP;
    # mutable live State remains COPY; first canonical capture stays conservative.
    # Ordinary receipt never calls P2V after activation (guard in P2V module).
    versioned = _versioned_active_selection(root, cfg, state)
    record, errors = agent.resolve_active_publication_revalidation(root, cfg, state)
    if errors:
        raise _fail("ACTIVE_RECORD_INVALID", "; ".join(errors))
    if versioned is not None:
        # Strict: L effective7 rows are {path,sha256,byte_count,origin} (4 keys, not 3).
        # Normalize known explicit keys; exact7; Candidate outside 7 per contract.
        effective7 = versioned.get("effective7") or {}
        cand_ref = versioned.get("candidate_ref")
        if not isinstance(effective7, dict) or len(effective7) != 7:
            raise _fail("VERSIONED_MAP_SHAPE", "VERSIONED_ACTIVE effective7 must carry exactly 7 rows")
        if set(effective7) != {"reader-manuscript", "validated-source", "publication-pdf", "quality-regression-bundle", "semantic-review", "visual-review", "reader-surface-gate"}:
            raise _fail("VERSIONED_MAP_SHAPE", "VERSIONED_ACTIVE effective7 must be exactly 7 publication roles")
        effective: dict[str, Any] = {}
        for rname, info in effective7.items():
            if not isinstance(info, dict) or set(info) != {"path", "sha256", "byte_count", "origin"}:
                raise _fail("VERSIONED_ROW_SHAPE", f"versioned row fields invalid (expected path/sha256/byte_count/origin): {rname}")
            if info["origin"] not in ("ORIGINAL", "ACTIVE"):
                raise _fail("VERSIONED_ORIGIN", f"versioned row origin invalid: {rname}")
            rel = col.pinned({"path": info["path"], "sha256": info["sha256"]},
                             f"versioned active-before {rname}")
            if info["sha256"] != core.sha256_bytes(col.files[rel]):
                raise _fail("VERSIONED_DRIFT", f"versioned active row drift: {rname}")
            if len(col.files[rel]) != info["byte_count"]:
                raise _fail("VERSIONED_SIZE", f"versioned active row byte_count drift: {rname}")
            effective[rname] = {"path": rel, "sha256": info["sha256"], "byte_count": info["byte_count"], "origin": info["origin"]}
        # Candidate outside 7 per contract; validate separately (not in effective table).
        # Bound candidate always active versioned, no canonical copy. Effective stays exactly 7;
        # _build_graph retrieves the active candidate via L selection (not via effective table).
        if cand_ref is not None:
            if not isinstance(cand_ref, dict) or set(cand_ref) != {"path", "sha256"}:
                raise _fail("VERSIONED_CANDIDATE_SHAPE", "versioned candidate_ref must be {path,sha256}")
            col.pinned(cand_ref, "versioned active Candidate (not stale canonical)")
        return effective, record
    if record is None:
        effective: dict[str, Any] = {}
        for row in original_rows:
            rel = col.pinned({"path": row["path"], "sha256": row["sha256"]},
                             f"active-before artifact {row['name']}")
            effective[row["name"]] = {"path": rel, "sha256": row["sha256"], "origin": "ORIGINAL"}
        return effective, None
    superseded = {row["name"]: row for row in record.get("superseded_artifacts", [])}
    preserved = {row["name"]: row for row in record.get("preserved_artifacts", [])}
    prior_names = {row["name"] for row in original_rows}
    if set(superseded) | set(preserved) != prior_names or set(superseded) & set(preserved):
        raise _fail("ACTIVE_ROW_MISMATCH", "active record rows do not cover original roles exactly once")
    effective = {}
    for row in original_rows:
        name = row["name"]
        other = superseded.get(name) or preserved.get(name)
        if row["path"] != other["path"]:
            raise _fail("ACTIVE_PATH_REBIND", f"{name} path rebound by active record")
        live = col.safe(row["path"], f"active-before artifact {name}")
        current = core.sha256_bytes(col.files[col.rel(live)])
        if name in superseded:
            if current != superseded[name]["new_sha256"]:
                raise _fail("ACTIVE_SUPERSEDED_DRIFT", f"{name} differs from active record adoption")
        elif current != preserved[name]["sha256"]:
            raise _fail("ACTIVE_PRESERVED_DRIFT", f"{name} differs from active record pin")
        effective[name] = {"path": col.rel(live), "sha256": current, "origin": "ACTIVE"}
    return effective, record


def _load_profile(col: _Collector, state: dict[str, Any]) -> dict[str, Any]:
    prof_ref = state.get("profile") or {}
    if not isinstance(prof_ref, dict) or set(prof_ref) != {"path", "sha256"}:
        raise _fail("STATE_PROFILE_SHAPE", "State lacks exact Production Profile reference")
    profile_path = col.safe(prof_ref["path"], "Production Profile")
    rel = col.rel(profile_path)
    if core.sha256_bytes(col.files[rel]) != prof_ref.get("sha256"):
        raise _fail("PROFILE_DRIFT", "State-bound Production Profile bytes drifted")
    try:
        profile = json.loads(col.files[rel].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("PROFILE_UNREADABLE", f"Production Profile not JSON: {exc}") from exc
    if profile.get("issue_id") != state.get("issue_id"):
        raise _fail("PROFILE_ISSUE_MISMATCH", "Production Profile/State issue identity mismatch")
    return profile


def _derive(col: _Collector, root: Path, route: str, state_path: Path,
            authored_value: str | Path) -> dict[str, Any]:
    authored = col.safe(authored_value, "publication-authored input")
    try:
        if route == LONGFORM_ROUTE:
            context = longform_derivation.load_derivation_for_readback(root, state_path, authored)
        else:
            context = weekly.load_derivation(root, state_path, authored)
    except ValueError as exc:
        raise _fail("DERIVATION_REFUSED", str(exc)) from exc
    for key in ("surface", "accepted_refs", "archive_path", "authored_path", "profile", "state"):
        if key not in context:
            raise _fail("DERIVATION_CONTEXT_SHAPE", f"route loader omitted context key: {key}")
    col.safe(context["archive_path"], "bound drafting archive")
    return context


def _canonical(route: str, surface: dict[str, Any]) -> bytes:
    if route == LONGFORM_ROUTE:
        return longform_derivation.canonical_reader_bytes(surface)
    return core.json_bytes(surface)


class _Graph:
    def __init__(self) -> None:
        self.nodes: dict[str, dict[str, Any]] = {}
        self.edges: set[tuple[str, str, str, str]] = set()

    def node(self, path: str, sha256: str, byte_count: int, role: str, policy: str) -> None:
        node = self.nodes.get(path)
        if node is None:
            self.nodes[path] = {"path": path, "sha256": sha256, "byte_count": byte_count,
                                "roles": [role], "policy": policy}
            return
        if node["sha256"] != sha256 or node["byte_count"] != byte_count:
            raise _fail("HASH_CONFLICT", f"contradictory bytes for one path: {path}")
        if node["policy"] != policy:
            raise _fail("POLICY_CONFLICT", f"KEEP vs COPY classification for one path: {path}")
        if role not in node["roles"]:
            node["roles"].append(role)

    def edge(self, from_path: str, edge_type: str, to_path: str, to_sha256: str) -> None:
        self.edges.add((from_path, edge_type, to_path, to_sha256))

    def canonical(self) -> dict[str, Any]:
        nodes = [{"path": p, "sha256": n["sha256"], "byte_count": n["byte_count"],
                  "roles": sorted(n["roles"]), "policy": n["policy"]}
                 for p, n in sorted(self.nodes.items())]
        edges = [{"from_path": f, "edge_type": t, "to_path": p, "to_sha256": s}
                 for f, t, p, s in sorted(self.edges)]
        return {"nodes": nodes, "edges": edges}


def _frozen_kind(name: str) -> str | None:
    for prefix in FROZEN_REF_PREFIXES:
        if name == prefix or name.startswith(prefix):
            return name
    return None


def _check_bundle_profile_exact(bundle_profile: dict[str, Any], state: dict[str, Any],
                                manuscript: dict[str, Any], col: _Collector) -> None:
    """Exact path+SHA equality to State-bound Profile (C2, no-op pass removed).

    Requires bundle profile == State profile (path+SHA) and manuscript profile
    == State profile (coherent selected manuscript). Same-issue valid alternate
    path (same SHA, different path) must refuse via path mismatch, not broad
    hash failure. Caller pins live bytes; this checks exact binding.
    """
    state_prof = state.get("profile") or {}
    if not isinstance(state_prof, dict) or set(state_prof) != {"path", "sha256"}:
        raise _fail("STATE_PROFILE_SHAPE", "State lacks exact Production Profile reference")
    if bundle_profile.get("path") != state_prof.get("path") or \
            bundle_profile.get("sha256") != state_prof.get("sha256"):
        raise _fail("BUNDLE_PROFILE_DIVERGED",
                    "quality bundle Production Profile differs from State-bound Profile")
    manip_prof = (manuscript or {}).get("production_profile") or {}
    if manip_prof.get("path") != state_prof.get("path") or \
            manip_prof.get("sha256") != state_prof.get("sha256"):
        raise _fail("MANUSCRIPT_PROFILE_DIVERGED",
                    "selected manuscript Profile differs from State-bound Profile")
    if core.sha256_bytes(col.files[col.rel(col.safe(
            state_prof["path"], "State-bound Production Profile"))]) != state_prof.get("sha256"):
        raise _fail("PROFILE_DRIFT", "State-bound Production Profile bytes drifted")


def _frozen_member_kinds(roles: list[str]) -> list[str]:
    """All frozen kinds for a node (sorted unique); preserves union, not first-wins.

    Correctly handles ``receipt:accepted:<name>`` / ``receipt:authored:<name>``
    via prefix match (partition-on-first-colon bug fixed) and excludes mutable
    publication-authored inputs via _frozen_kind() (publication-* returns None).
    """
    kinds: set[str] = set()
    for role in sorted(roles):
        if role.startswith("receipt:accepted:"):
            name = role[len("receipt:accepted:"):]
            kind = _frozen_kind(name)
            if kind is not None:
                kinds.add(kind)
            continue
        if role.startswith("receipt:authored:"):
            name = role[len("receipt:authored:"):]
            kind = _frozen_kind(name)
            if kind is not None:
                kinds.add(kind)
            continue
        if role.startswith("upstream:"):
            kinds.add(role[len("upstream:"):])
            continue
        if role == "manuscript:profile":
            kinds.add("production-profile")
            continue
        if role == "manuscript:architecture":
            kinds.add("issue-architecture")
            continue
        if role == "manuscript:approval":
            kinds.add("architecture-approval")
            continue
    return sorted(kinds)


def _frozen_member_kind(roles: list[str]) -> str | None:
    """Single frozen kind for compatibility; deterministic first in sorted order.

    Preserves frozen membership when any role is frozen (sorted scan, not
    insertion order). Use _frozen_member_kinds() when all kinds are needed.
    """
    kinds = _frozen_member_kinds(roles)
    return kinds[0] if kinds else None


def _build_graph(col: _Collector, root: Path, cfg: dict[str, Any], state: dict[str, Any],
                 original_rows: list[dict[str, str]], effective: dict[str, Any],
                 active_record: dict[str, Any] | None, receipt: dict[str, Any],
                 receipt_rel: str, gate_record: dict[str, Any], manuscript: dict[str, Any],
                 bundle: dict[str, Any], pretex: dict[str, Any],
                 state_rel: str, profile: dict[str, Any],
                 renewal_scope_rel: str | None = None,
                 state_path: Path | None = None) -> tuple[dict[str, Any], list[dict[str, str]]]:
    graph = _Graph()

    # Strict kind dispatch (no fallback field guess): renewal carries
    # reviewed_reader_ref/authoring_refs and no staged/scope keys; editorial
    # carries reviewed_reader_input/authored_refs/scope_review_ref; old canonical
    # carries reviewed_reader_input/authored_refs/semantic_review.
    _receipt_kind = receipt.get("kind") if isinstance(receipt, dict) else None
    _is_renewal_receipt = _receipt_kind == "VERSIONED_RENEWAL_SOURCE_V1"
    _is_editorial_receipt = _receipt_kind == "EDITORIAL_PUBLICATION_SOURCE_V1"
    if _is_renewal_receipt and renewal_scope_rel is None:
        raise _fail("RENEWAL_SCOPE_MISSING", "renewal graph requires lineage scope rel (caller must derive via HIST)")

    # Mutable (COPY) = old mutable publication/State artifacts; KEEP = immutable
    # research/checkpoints/prior records/tools. Includes ALL effective rows
    # (later semantic/visual reviews are mutable, not excluded).
    mutable: set[str] = {info["path"] for info in effective.values()}
    mutable |= {output["path"] for output in (receipt.get("outputs") or {}).values()
                if isinstance(output, dict) and "path" in output}
    mutable.add(receipt_rel)
    if _is_renewal_receipt:
        _rr = receipt.get("reviewed_reader_ref") or {}
        if not isinstance(_rr, dict) or not isinstance(_rr.get("path"), str) or not _rr.get("path"):
            raise _fail("RECEIPT_REF_SHAPE", "renewal receipt lacks exact reviewed_reader_ref")
        mutable.add(_rr["path"])
    else:
        try:
            mutable.add(receipt["reviewed_reader_input"]["path"])
        except (KeyError, TypeError) as exc:
            raise _fail("RECEIPT_REF_SHAPE", f"receipt lacks reviewed_reader_input: {exc}") from exc
    for check in bundle.get("checks", []):
        result = (check or {}).get("result") or {}
        if isinstance(result, dict) and "path" in result:
            mutable.add(result["path"])
    # State adoption changes State: COPY.
    mutable.add(state_rel)
    # Pre-TeX review (old mutable publication review): COPY (added before node).
    # Editorial kind carries the early scope review instead of semantic_review.
    # Renewal kind carries NO staged/scope keys: early scope is the lineage scope
    # (HIST materialization, pinned by caller), never a receipt field guess.
    if _is_renewal_receipt:
        pretex_rel = renewal_scope_rel
    elif _is_editorial_receipt:
        pretex_rel = (receipt.get("scope_review_ref") or {}).get("path")
    else:
        pretex_rel = (receipt.get("semantic_review") or {}).get("path")
    if isinstance(pretex_rel, str) and pretex_rel:
        mutable.add(pretex_rel)
    # Publication-authored inputs are mutable COPY; Draft archives stay KEEP.
    # Editorial authored: proposed-publication-authoring is the mutable before
    # input (COPY); accepted-draft-archive is the frozen Draft archive (KEEP
    # via the prefixes above). Renewal uses authoring_refs (same two names,
    # strict kind, no cross-kind fallback).
    if _is_renewal_receipt:
        _author_groups: tuple[str, ...] = ("authoring_refs",)
    else:
        _author_groups = ("authored_refs",)
    for group in ("accepted_refs",) + _author_groups:
        for row in receipt.get(group, []) or []:
            if isinstance(row, dict) and row.get("name") in (
                    "publication-semantic-input", "publication-authored-input",
                    "proposed-publication-authoring"):
                if isinstance(row.get("path"), str):
                    mutable.add(row["path"])
    # True repeated before-graph (contract §5/§10, not cosmetic): prior immutable
    # versioned publication/staged/seal/Candidate bytes are KEEP; live State stays COPY.
    # No original-canonical false fallback when VERSIONED_ACTIVE; bound Candidate
    # always active versioned, no canonical copy. Sealed prior version-bound inputs
    # remain accepted-research immutable (graph roles below). Propagate selection errors.
    _ver = _versioned_active_selection(root, cfg, state)
    if _ver is not None:
        # KEEP all prior immutable versioned effective7 (active set for repeat).
        for row_name, info in (effective or {}).items():
            if isinstance(info, dict) and isinstance(info.get("path"), str):
                mutable.discard(info["path"])
        # Versioned Candidate KEEP (outside effective7, via L selection).
        try:
            _vcand = _ver.get("candidate_ref") or {}
            if isinstance(_vcand, dict) and isinstance(_vcand.get("path"), str):
                mutable.discard(_vcand["path"])
            # Prior seal itself KEEP (inert, never COPY).
            _vset = _ver.get("set_ref") or _ver.get("active_set_ref")
            if isinstance(_vset, dict) and isinstance(_vset.get("path"), str):
                mutable.discard(_vset["path"])
            # Prior versioned receipt-owned inputs are immutable versioned
            # bytes too (receipt, reviewed input, staged outputs, quality
            # results, pre-TeX/scope review, authored inputs): KEEP, never
            # COPY. Only live State stays COPY. Strict kind: renewal uses
            # reviewed_reader_ref/authoring_refs, others use reviewed_reader_input/authored_refs.
            _prior_keep: list[str] = []
            if isinstance(receipt_rel, str) and receipt_rel:
                _prior_keep.append(receipt_rel)
            if _is_renewal_receipt:
                _rev_in = (receipt.get("reviewed_reader_ref") or {}).get("path")
            else:
                _rev_in = (receipt.get("reviewed_reader_input") or {}).get("path")
            if isinstance(_rev_in, str) and _rev_in:
                _prior_keep.append(_rev_in)
            for _out in (receipt.get("outputs") or {}).values():
                if isinstance(_out, dict) and isinstance(_out.get("path"), str):
                    _prior_keep.append(_out["path"])
            for _check in bundle.get("checks", []):
                _res = (_check or {}).get("result") or {}
                if isinstance(_res, dict) and isinstance(_res.get("path"), str):
                    _prior_keep.append(_res["path"])
            if isinstance(pretex_rel, str) and pretex_rel:
                _prior_keep.append(pretex_rel)
            if _is_renewal_receipt:
                _prior_groups: tuple[str, ...] = ("accepted_refs", "authoring_refs")
            else:
                _prior_groups = ("accepted_refs", "authored_refs")
            for _grp in _prior_groups:
                for _r in receipt.get(_grp, []) or []:
                    if isinstance(_r, dict) and isinstance(_r.get("path"), str) and \
                            _r.get("name") in ("publication-semantic-input",
                                               "publication-authored-input",
                                               "proposed-publication-authoring"):
                        _prior_keep.append(_r["path"])
            for _kp in _prior_keep:
                mutable.discard(_kp)
        except Exception as exc:
            raise _fail("VERSIONED_KEEP", f"versioned KEEP classification failed: {exc}") from exc
        # Ensure live State remains COPY (never discarded).
        mutable.add(state_rel)

    def _pol(rel: str) -> str:
        """Single deterministic policy: mutable publication bytes COPY, else KEEP."""
        return "COPY_BEFORE_REPLACEMENT" if rel in mutable else "KEEP_IMMUTABLE"

    def _add_file(ref: dict[str, Any], role: str, label: str) -> str:
        if not isinstance(ref, dict) or "path" not in ref or "sha256" not in ref:
            raise _fail("REF_SHAPE", f"{label} lacks path/sha256 binding")
        rel = col.pinned({"path": ref["path"], "sha256": ref["sha256"]}, label)
        graph.node(rel, ref["sha256"], len(col.files[rel]), role, _pol(rel))
        return rel

    # Live State node (operational, COPY; never frozen digest member).
    state_info = col.files.get(state_rel)
    if state_info is None:
        raise _fail("STATE_NOT_PINNED", "live State not pinned before graph build")
    # State ref equality already checked via safe pin; add node.
    graph.node(state_rel, core.sha256_bytes(state_info), len(state_info),
               "state:authority", _pol(state_rel))

    for row in original_rows:
        info = effective[row["name"]]
        graph.node(info["path"], info["sha256"], len(col.files[info["path"]]),
                   f"checkpoint-row:{row['name']}", _pol(info["path"]))
    checkpoint_ref = (state.get("checkpoint_provenance") or {})["validation"]
    checkpoint_rel = col.pinned(checkpoint_ref, "original checkpoint file")
    graph.node(checkpoint_rel, checkpoint_ref["sha256"], len(col.files[checkpoint_rel]),
               "checkpoint:original-record", _pol(checkpoint_rel))
    # Original rows are metadata (original path/sha in original_rows, returned);
    # current overridden edges explicitly labelled EFFECTIVE (active record or
    # re-verified original bytes), not literal original-checkpoint refs to new hash.
    for row in original_rows:
        graph.edge(checkpoint_rel, f"EFFECTIVE {row['name']}",
                   effective[row["name"]]["path"], effective[row["name"]]["sha256"])
    # State -> checkpoint edge (State-bound provenance).
    graph.edge(state_rel, "STATE_CHECKPOINT validation", checkpoint_rel, checkpoint_ref["sha256"])
    if active_record is not None:
        pointer = state.get("publication_revalidation_provenance") or {}
        active_rel = col.pinned(pointer, "active revalidation record")
        graph.node(active_rel, pointer["sha256"], len(col.files[active_rel]),
                   "revalidation:active-record", _pol(active_rel))
        graph.edge(checkpoint_rel, "PREDECESSOR_CHAIN active", active_rel, pointer["sha256"])
        graph.edge(state_rel, "STATE_ACTIVE_RECORD", active_rel, pointer["sha256"])
        # Walk full State-bound predecessor chain via supersedes links (bounded).
        seen_chain: set[str] = set()
        current = active_record
        prev_rel = active_rel
        for _ in range(agent.REVALIDATION_CHAIN_LIMIT):
            link = (current or {}).get("supersedes")
            if link is None:
                break
            if not isinstance(link, dict) or set(link) != {"path", "sha256"}:
                raise _fail("PREDECESSOR_SHAPE", "predecessor supersedes link malformed")
            link_rel = col.pinned(link, "predecessor revalidation record")
            if link["sha256"] in seen_chain:
                raise _fail("PREDECESSOR_CYCLE", "predecessor chain cycle")
            seen_chain.add(link["sha256"])
            try:
                linked = json.loads(col.files[link_rel].decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                raise _fail("PREDECESSOR_UNREADABLE", f"predecessor record not JSON: {exc}") from exc
            if linked.get("issue_id") != state.get("issue_id"):
                raise _fail("PREDECESSOR_ISSUE_MISMATCH", "predecessor chain issue mismatch")
            if linked.get("prior_checkpoint") != active_record.get("prior_checkpoint"):
                raise _fail("PREDECESSOR_PRIOR_MISMATCH", "predecessor chain prior checkpoint mismatch")
            try:
                linked_at = core.parse_instant(str(linked.get("recorded_at", "")))
                current_at = core.parse_instant(str(current.get("recorded_at", "")))
            except ValueError as exc:
                raise _fail("PREDECESSOR_CHRONOLOGY", f"predecessor chain chronology invalid: {exc}") from exc
            if linked_at > current_at:
                raise _fail("PREDECESSOR_CHRONOLOGY", "predecessor chain chronology inverted")
            graph.node(link_rel, link["sha256"], len(col.files[link_rel]),
                       "revalidation:predecessor", _pol(link_rel))
            graph.edge(prev_rel, "PREDECESSOR_CHAIN supersedes", link_rel, link["sha256"])
            current = linked
            prev_rel = link_rel
        else:
            # Loop exhausted without break only if chain longer than limit and still has link.
            if (current or {}).get("supersedes") is not None:
                raise _fail("PREDECESSOR_TOO_DEEP", "predecessor chain exceeds bounded limit")

    manuscript_path = effective["reader-manuscript"]["path"]
    for key, role in (("production_profile", "manuscript:profile"),
                      ("architecture", "manuscript:architecture"),
                      ("architecture_approval", "manuscript:approval"),
                      ("primary_source", "manuscript:primary-source")):
        ref = manuscript.get(key)
        rel = _add_file(ref, role, f"manuscript {key}")
        graph.edge(manuscript_path, f"MANUSCRIPT_SUPPORT {key}", rel, ref["sha256"])
    for support in manuscript.get("supporting_files", []):
        rel = _add_file(support, f"manuscript:support:{support.get('role')}",
                        f"manuscript support {support.get('role')}")
        graph.edge(manuscript_path, f"MANUSCRIPT_SUPPORT {support['role']}", rel, support["sha256"])

    approval = core.load_json(col.safe(manuscript["architecture_approval"]["path"], "typed approval"))
    arch_dir = str(Path(manuscript["architecture"]["path"]).parent)
    for filename, field in (("architecture-review-summary-v2.json", "architecture_review_summary_sha256"),
                            ("architecture-review-attention-v2.json", "architecture_review_attention_sha256")):
        candidate = (Path(arch_dir) / filename).as_posix()
        rel = _add_file({"path": candidate, "sha256": approval.get(field, "")},
                        f"upstream:{filename}", f"architecture {filename}")
        graph.edge(manuscript["architecture_approval"]["path"], f"APPROVAL_DEPENDENCY {filename}",
                   rel, approval[field])

    gate_path = effective["reader-surface-gate"]["path"]
    derivation = gate_record.get("derivation") or {}
    receipt_ref = derivation.get("receipt") or {}
    if receipt_ref.get("path") != receipt_rel or \
            receipt_ref.get("sha256") != core.sha256_bytes(col.files[receipt_rel]):
        raise _fail("GATE_RECEIPT_BINDING", "gate derivation receipt does not match validated receipt")
    graph.node(receipt_rel, receipt_ref["sha256"], len(col.files[receipt_rel]),
               "receipt:record", _pol(receipt_rel))
    graph.edge(gate_path, "GATE_BINDING receipt", receipt_rel, receipt_ref["sha256"])
    if _is_renewal_receipt:
        reader_ref = receipt.get("reviewed_reader_ref") or {}
        reader_node_rel = col.pinned(reader_ref, "active-before reader input file")
        graph.node(reader_node_rel, reader_ref["sha256"], len(col.files[reader_node_rel]),
                   "reader:before-input", _pol(reader_node_rel))
        graph.edge(receipt_rel, "RECEIPT_CLOSURE reviewed-input", reader_node_rel,
                   reader_ref["sha256"])
    else:
        reader_ref = receipt.get("reviewed_reader_input") or {}
        reader_node_rel = col.pinned(reader_ref, "active-before reader input file")
        graph.node(reader_node_rel, reader_ref["sha256"], len(col.files[reader_node_rel]),
                   "reader:before-input", _pol(reader_node_rel))
        graph.edge(receipt_rel, "RECEIPT_CLOSURE reviewed-input", reader_node_rel,
                   reader_ref["sha256"])
    sem_auth = gate_record.get("semantic_authority") or {}
    if _is_renewal_receipt:
        # Renewal: gate-bound pre-TeX review is the lineage scope (HIST O17),
        # not a receipt field. Caller must have derived renewal_scope_rel via
        # verified prior proof/basis/HIST lineage. Exact equality with gate
        # semantic_authority review_path; no receipt semantic_review guess,
        # no fresh P2V on old proposal.
        review_path = sem_auth.get("review_path")
        if not review_path:
            raise _fail("GATE_REVIEW_SHAPE", "gate carries no semantic review binding")
        if renewal_scope_rel != review_path:
            raise _fail("GATE_REVIEW_BINDING", "gate review binding differs from lineage scope")
        review_rel = col.pinned({"path": renewal_scope_rel,
                                 "sha256": core.sha256_bytes(col.files[renewal_scope_rel])},
                                "gate-bound pre-TeX lineage scope")
    elif _is_editorial_receipt:
        # Editorial: gate-bound pre-TeX review is the exact early scope review
        # (scope_review_ref path). Exact equality with the validated receipt's
        # scope target; no copied review path.
        review_path = sem_auth.get("review_path")
        _scope_target = (receipt.get("scope_review_ref") or {}).get("path")
        if not review_path:
            raise _fail("GATE_REVIEW_SHAPE", "gate carries no semantic review binding")
        if _scope_target != review_path:
            raise _fail("GATE_REVIEW_BINDING", "gate review binding differs from validated receipt scope target")
        review_rel = col.pinned(receipt["scope_review_ref"], "gate-bound pre-TeX scope review")
    else:
        review_path = sem_auth.get("review_path") or (receipt.get("semantic_review") or {}).get("path")
        if not review_path:
            raise _fail("GATE_REVIEW_SHAPE", "gate carries no semantic review binding")
        if receipt.get("semantic_review", {}).get("path") != review_path:
            raise _fail("GATE_REVIEW_BINDING", "gate review binding differs from validated receipt")
        review_rel = col.pinned(receipt["semantic_review"], "gate-bound pre-TeX review")
    review_raw = json.loads(col.files[review_rel].decode("utf-8"))
    if review_raw.get("review_sha256") != pretex["review_sha256"]:
        raise _fail("REVIEW_DIGEST_UNBOUND", "pinned pre-TeX review digest differs from loader authority")
    graph.node(review_rel, core.sha256_bytes(col.files[review_rel]), len(col.files[review_rel]),
               "review:pre-tex-target", _pol(review_rel))
    graph.edge(gate_path, "GATE_BINDING pre-tex-review", review_rel,
               core.sha256_bytes(col.files[review_rel]))

    if _is_renewal_receipt:
        _graph_groups: tuple[tuple[str, str], ...] = (("accepted_refs", "receipt:accepted"),
                                                       ("authoring_refs", "receipt:authored"))
    else:
        _graph_groups = (("accepted_refs", "receipt:accepted"), ("authored_refs", "receipt:authored"))
    for group, prefix in _graph_groups:
        seen: set[str] = set()
        for row in receipt.get(group, []):
            if not isinstance(row, dict) or set(row) != {"name", "path", "sha256"}:
                raise _fail("RECEIPT_REF_SHAPE", f"receipt {group} row fields invalid")
            if row["name"] in seen:
                raise _fail("RECEIPT_DUP_ROLE", f"receipt {group} duplicate name: {row['name']}")
            seen.add(row["name"])
            # Accepted refs must be frozen authority; authored drafting-* frozen,
            # authored publication-* (and editorial proposed-publication-authoring)
            # are mutable operational COPY (not frozen). Editorial
            # accepted-draft-archive is frozen KEEP via the prefixes above.
            if group == "accepted_refs":
                if _frozen_kind(row["name"]) is None:
                    raise _fail("UNCLASSIFIED_DEPENDENCY",
                                f"receipt {group} row has no frozen class: {row['name']}")
            else:
                if row["name"] in ("publication-semantic-input", "publication-authored-input",
                                   "proposed-publication-authoring"):
                    # Mutable operational; ensure COPY policy (already in mutable set).
                    pass
                elif _frozen_kind(row["name"]) is None:
                    raise _fail("UNCLASSIFIED_DEPENDENCY",
                                f"receipt {group} row has no frozen/operational class: {row['name']}")
            rel = _add_file(row, f"{prefix}:{row['name']}", f"receipt {group} {row['name']}")
            graph.edge(receipt_rel, f"RECEIPT_CLOSURE {row['name']}", rel, row["sha256"])
    for row in receipt.get("current_tools", {}).get("closure", []):
        rel = _add_file(row, f"receipt:tool-closure:{row.get('name')}",
                        f"receipt tool closure {row.get('name')}")
        graph.edge(receipt_rel, f"RECEIPT_TOOL_CLOSURE {row['name']}", rel, row["sha256"])
    for role, output in (receipt.get("outputs") or {}).items():
        rel = _add_file(output, f"receipt:output:{role}", f"receipt output {role}")
        graph.edge(receipt_rel, f"RECEIPT_CLOSURE output:{role}", rel, output["sha256"])

    for check in bundle.get("checks", []):
        result = (check or {}).get("result") or {}
        rel = _add_file(result, f"quality:result:{(check or {}).get('check_id')}",
                        f"quality result {(check or {}).get('check_id')}")
        graph.edge(effective["quality-regression-bundle"]["path"],
                   f"QUALITY_OUTPUT {(check or {}).get('check_id')}", rel, result["sha256"])
    # Bundle source/Profile/PDF bindings (exact, via validated bundle record).
    bundle_profile = bundle.get("production_profile") or {}
    if bundle_profile:
        # Exact path+SHA equality to State-bound Profile (no-op pass removed).
        # Also coherent with selected manuscript Profile/Architecture/typed approval.
        _check_bundle_profile_exact(bundle_profile, state, manuscript, col)
        rel = _add_file(bundle_profile, "quality:production-profile", "quality production profile")
        graph.edge(effective["quality-regression-bundle"]["path"],
                   "QUALITY_OUTPUT production-profile", rel, bundle_profile["sha256"])
    bundle_source = bundle.get("source") or {}
    if bundle_source:
        rel = _add_file(bundle_source, "quality:source", "quality source")
        graph.edge(effective["quality-regression-bundle"]["path"],
                   "QUALITY_OUTPUT source", rel, bundle_source["sha256"])
        if bundle_source.get("sha256") != effective["validated-source"]["sha256"] or \
                bundle_source.get("path") != effective["validated-source"]["path"]:
            raise _fail("BUNDLE_SOURCE_DIVERGED", "quality bundle source differs from active publication source")
    bundle_pdf = bundle.get("pdf") or {}
    if isinstance(bundle_pdf, dict) and bundle_pdf.get("storage") == "REPOSITORY_FILE":
        # pdf ref has extra byte_count/actions_artifact; pin via path/sha only.
        rel = _add_file({"path": bundle_pdf["path"], "sha256": bundle_pdf["sha256"]},
                        "quality:pdf", "quality pdf")
        graph.edge(effective["quality-regression-bundle"]["path"],
                   "QUALITY_OUTPUT pdf", rel, bundle_pdf["sha256"])
        if bundle_pdf.get("sha256") != effective["publication-pdf"]["sha256"] or \
                bundle_pdf.get("path") != effective["publication-pdf"]["path"]:
            raise _fail("BUNDLE_PDF_DIVERGED", "quality bundle PDF differs from active publication PDF")

    for row_name, kind in (("semantic-review", "SEMANTIC_EDITORIAL"), ("visual-review", "VISUAL")):
        info = effective[row_name]
        try:
            if _is_renewal_receipt:
                _rproof_for_review = receipt.get("renewal_proof_ref")
                if not isinstance(_rproof_for_review, dict) or set(_rproof_for_review) != {"path", "sha256"}:
                    raise _fail("RENEWAL_PROOF_SHAPE", "renewal receipt lacks exact renewal_proof_ref for later review")
                # Pin proof for stability (graph also pins via prior renewal refs, but ensure here).
                col.pinned({"path": _rproof_for_review["path"], "sha256": _rproof_for_review["sha256"]},
                           "renewal proof for later review")
                record = reader.validate_review_record(
                    root, root / info["path"], issue_id=state.get("issue_id"), expected_kind=kind,
                    renewal_source_proof_ref=dict(_rproof_for_review))
            else:
                record = reader.validate_review_record(
                    root, root / info["path"], issue_id=state.get("issue_id"), expected_kind=kind)
        except ValueError as exc:
            # Preserve typed ProposalError (e.g. RENEWAL_PROOF_SHAPE) directly.
            if isinstance(exc, ProposalError):
                raise
            raise _fail("LATER_REVIEW_INVALID", f"later {kind} review invalid: {exc}") from exc
        # Complete equality to the selected effective manuscript/source/PDF.
        for refkey, eff_name in (("reader_manuscript", "reader-manuscript"),
                                 ("source", "validated-source"),
                                 ("pdf", "publication-pdf")):
            ref = record[refkey]
            if ref.get("path") != effective[eff_name]["path"] or \
                    ref.get("sha256") != effective[eff_name]["sha256"]:
                raise _fail("LATER_REVIEW_DIVERGED",
                            f"later {kind} {refkey} differs from active publication {eff_name}")
            # Pin + node for each bound file (lossless, not edge-only).
            live = col.safe(ref["path"], f"later review {kind} {refkey}")
            if core.sha256_bytes(col.files[col.rel(live)]) != ref["sha256"]:
                raise _fail("LATER_REVIEW_BINDING_DRIFT", f"later {kind} {refkey} drifted")
            # Ensure node exists with lossless role (union preserves all).
            graph.node(col.rel(live), ref["sha256"], len(col.files[col.rel(live)]),
                       f"review:{kind.lower()}:{refkey}", _pol(col.rel(live)))
            graph.edge(info["path"], f"REVIEW_TARGET {refkey}",
                       ref["path"], ref["sha256"])

    # Bound Candidate always active versioned when VERSIONED_ACTIVE, no canonical copy.
    # True repeated before-graph: versioned KEEP, not canonical COPY fallback.
    _ver_for_cand = _versioned_active_selection(root, cfg, state)
    if _ver_for_cand is not None:
        _vcand_ref = _ver_for_cand.get("candidate_ref")
        if not isinstance(_vcand_ref, dict) or set(_vcand_ref) != {"path", "sha256"}:
            raise _fail("VERSIONED_CANDIDATE_SHAPE", "VERSIONED_ACTIVE without valid candidate_ref")
        candidate_rel = _vcand_ref["path"]
        # Strict normalized path (no absolute/relative equality bug): must be repo-relative.
        if not isinstance(candidate_rel, str) or candidate_rel.startswith("/") or ".." in Path(candidate_rel).parts:
            raise _fail("VERSIONED_CANDIDATE_PATH", "versioned candidate path must be strict repo-relative")
        candidate_full = core.repo_local_path(root, candidate_rel, "versioned active Candidate")
        # KEEP: ensure not in mutable (prior immutable versioned Candidate).
        mutable.discard(candidate_rel)
    else:
        # Canonical initial: canonical Candidate path from validated Profile source_root.
        try:
            src_root_rel = profile["paths"]["source_root"]
            src_root_abs = core.repo_local_path(root, src_root_rel, "Candidate source_root")
        except (KeyError, TypeError, ValueError) as exc:
            raise _fail("CANDIDATE_ROOT_INVALID", f"profile source_root invalid for candidate: {exc}") from exc
        candidate_rel = (Path(src_root_rel) / "publication" / "v2" / "publication-candidate-v2.json").as_posix()
        candidate_full = root / candidate_rel
    # Raw alias check before safe pin (no open).
    try:
        if candidate_full.is_symlink():
            raise _fail("CANDIDATE_ALIAS", "observed candidate is a symlink")
    except OSError as exc:
        raise _fail("PATH_UNREADABLE", f"candidate path unreadable: {exc}") from exc
    if candidate_full.is_file():
        # Canonical initial: observed/unadopted COPY; versioned repeat: KEEP (already discarded above).
        if _ver_for_cand is None:
            mutable.add(candidate_rel)
        col.safe(candidate_rel, "observed candidate")
        try:
            if _is_renewal_receipt:
                _cproof = receipt.get("renewal_proof_ref")
                if not isinstance(_cproof, dict) or set(_cproof) != {"path", "sha256"}:
                    raise _fail("RENEWAL_PROOF_SHAPE", "renewal receipt lacks exact renewal_proof_ref for candidate")
                candidate = publication.validate_candidate(root, candidate_full, issue_id=state.get("issue_id"),
                                                           expected_proof_ref=dict(_cproof))
            else:
                candidate = publication.validate_candidate(root, candidate_full, issue_id=state.get("issue_id"))
        except ValueError as exc:
            if isinstance(exc, ProposalError):
                raise
            raise _fail("CANDIDATE_INVALID", f"observed candidate invalid: {exc}") from exc
        # Exact agreement on all candidate bindings (paths + bytes), not only 3 SHAs.
        for field, row_name in (("reader_manuscript", "reader-manuscript"),
                                ("source", "validated-source"),
                                ("pdf", "publication-pdf"),
                                ("quality_bundle", "quality-regression-bundle"),
                                ("semantic_review", "semantic-review"),
                                ("visual_review", "visual-review")):
            cand_ref = (candidate.get(field) or {})
            # pdf/quality_bundle have extra fields; compare path+sha.
            if cand_ref.get("path") != effective[row_name]["path"] or \
                    cand_ref.get("sha256") != effective[row_name]["sha256"]:
                raise _fail("CANDIDATE_DIVERGED", f"observed candidate {field} differs from active publication")
        # Candidate bundle/pdf/review bindings are already validated inside
        # validate_candidate (manuscript/source/pdf/bundle/review agreement); the
        # above ensures exact active-before equality. No ownership inferred.
        graph.node(candidate_rel, core.sha256_bytes(col.files[candidate_rel]),
                   len(col.files[candidate_rel]), "candidate:observed", _pol(candidate_rel))
        graph.edge(checkpoint_rel, "CANDIDATE_OBSERVED unadopted", candidate_rel,
                   core.sha256_bytes(col.files[candidate_rel]))

    # ---- Versioned prior artifacts (old set/seal/staged/proposal needed by P2R proof) ----
    # In VERSIONED_ACTIVE the prior activation's set/seal/proposal/staged/
    # retention refs are immutable versioned bytes: pin + KEEP nodes with
    # explicit edges (no silent omission). Ordinary initial receipts carry no
    # such refs; nothing is invented for them.
    if _ver_for_cand is not None and active_record is not None:
        _prior_set = _ver_for_cand.get("set_ref") or _ver_for_cand.get("active_set_ref")
        if isinstance(_prior_set, dict) and isinstance(_prior_set.get("path"), str):
            _set_rel = _add_file(_prior_set, "seal:prior-versioned-set", "prior versioned seal")
            _act_rel = (state.get("publication_revalidation_provenance") or {}).get("path")
            if isinstance(_act_rel, str) and _act_rel in col.files:
                graph.edge(_act_rel, "ACTIVATION_SET prior-seal", _set_rel,
                           _prior_set["sha256"])
        if _is_editorial_receipt:
            for _rkey, _rrole in (("proposal_ref", "proposal:prior-editorial"),
                                  ("staged_manifest_ref", "staged:prior-editorial"),
                                  ("retention_manifest_ref", "retention:prior-editorial")):
                _rref = receipt.get(_rkey)
                if isinstance(_rref, dict) and isinstance(_rref.get("path"), str) and \
                        isinstance(_rref.get("sha256"), str):
                    _rrel = _add_file(_rref, _rrole, f"prior editorial {_rkey}")
                    graph.edge(receipt_rel, f"RECEIPT_PRIOR {_rkey}", _rrel,
                               _rref["sha256"])
        _is_renewal_receipt = isinstance(receipt, dict) and \
            receipt.get("kind") == "VERSIONED_RENEWAL_SOURCE_V1"
        if _is_renewal_receipt:
            # Renewal→editorial: the prior renewal basis/proof/build-record are
            # immutable versioned bytes (KEEP, never re-derived). The stored
            # manuscript producer may be an older reachable ancestor (C→U→U),
            # not the immediate prior seal proof: pin the refs, never equate.
            for _rkey, _rrole in (("renewal_basis_ref", "basis:prior-renewal"),
                                  ("renewal_proof_ref", "proof:prior-renewal"),
                                  ("build_record_ref", "build:prior-renewal")):
                _rref = receipt.get(_rkey)
                if isinstance(_rref, dict) and isinstance(_rref.get("path"), str) and \
                        isinstance(_rref.get("sha256"), str):
                    _rrel = _add_file(_rref, _rrole, f"prior renewal {_rkey}")
                    graph.edge(receipt_rel, f"RECEIPT_PRIOR {_rkey}", _rrel,
                               _rref["sha256"])

    # ---- C1: checkpoint wrappers (State-bound, operational KEEP, not frozen) ----
    # Historical State SHA / old superseded SHAs stay provenance (no live nodes).
    for wname, wref in (state.get("checkpoint_provenance") or {}).items():
        if not isinstance(wref, dict) or set(wref) != {"path", "sha256"}:
            continue
        wrel = col.pinned(wref, f"checkpoint wrapper {wname}")
        graph.node(wrel, wref["sha256"], len(col.files[wrel]),
                   f"checkpoint-wrapper:{wname}", _pol(wrel))
        graph.edge(state_rel, f"STATE_CHECKPOINT {wname}", wrel, wref["sha256"])

    # ---- C1: finite typed Evidence/Screening/Discovery/Completeness transitives ----
    # Explicit known fields + implicit sibling paths only; no generic path-string
    # recursion, no URLs, no fake State. Upstream research deps use `upstream:*`
    # roles (frozen, KEEP); wrappers above stay operational (not frozen).
    for row in receipt.get("accepted_refs", []) or []:
        if not isinstance(row, dict) or row.get("name") != "evidence-acceptance":
            continue
        acc_rel = row["path"]
        try:
            acc_data = json.loads(col.files[acc_rel].decode("utf-8"))
        except (KeyError, UnicodeDecodeError, ValueError) as exc:
            raise _fail("EVIDENCE_SHAPE", f"evidence acceptance not JSON: {exc}") from exc
        if not isinstance(acc_data, dict) or "package_sha256" not in acc_data or "results" not in acc_data:
            raise _fail("EVIDENCE_SHAPE", "evidence acceptance missing package/results fields")
        pkg_rel = (Path(acc_rel).parent / "package.json").as_posix()
        pkg_expected = acc_data.get("package_sha256")
        if not isinstance(pkg_expected, str) or len(pkg_expected) != 64:
            raise _fail("EVIDENCE_SHAPE", "evidence acceptance package_sha256 invalid")
        col.pinned({"path": pkg_rel, "sha256": pkg_expected}, "evidence package")
        graph.node(pkg_rel, pkg_expected, len(col.files[pkg_rel]),
                   "upstream:evidence-package", _pol(pkg_rel))
        graph.edge(acc_rel, "EVIDENCE_PACKAGE package", pkg_rel, pkg_expected)
        try:
            pkg_data = json.loads(col.files[pkg_rel].decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise _fail("EVIDENCE_PACKAGE_SHAPE", f"evidence package not JSON: {exc}") from exc
        basis = pkg_data.get("basis") or {}
        # Screening acceptance + Discovery raw via explicit basis paths+SHAs.
        for key, role in (("screening_acceptance_path", "upstream:screening-acceptance"),
                          ("discovery_path", "upstream:discovery-raw")):
            sha_key = key.replace("_path", "_sha256") if key != "screening_acceptance_path" else "screening_acceptance_sha256"
            # screening_acceptance_path uses screening_acceptance_sha256; discovery uses discovery_sha256.
            if key == "screening_acceptance_path":
                sha_key = "screening_acceptance_sha256"
            elif key == "discovery_path":
                sha_key = "discovery_sha256"
            ref_path = basis.get(key, "")
            ref_sha = basis.get(sha_key, "")
            if not isinstance(ref_path, str) or not ref_path or not isinstance(ref_sha, str) or len(ref_sha) != 64:
                raise _fail("EVIDENCE_BASIS_SHAPE", f"evidence package basis {key} invalid")
            col.pinned({"path": ref_path, "sha256": ref_sha}, f"evidence basis {key}")
            graph.node(ref_path, ref_sha, len(col.files[ref_path]), role, _pol(ref_path))
            graph.edge(pkg_rel, f"EVIDENCE_BASIS {key}", ref_path, ref_sha)
        # Evidence tasks via explicit package.tasks[] (implicit sibling under run_dir).
        tasks = pkg_data.get("tasks") or []
        if not isinstance(tasks, list):
            raise _fail("EVIDENCE_PACKAGE_SHAPE", "evidence package tasks not a list")
        for task in tasks:
            if not isinstance(task, dict):
                raise _fail("EVIDENCE_TASK_SHAPE", "evidence task not an object")
            tid = task.get("evidence_task_id", "")
            tpath = task.get("path", "")
            tsha = task.get("sha256", "")
            if not tid or not isinstance(tpath, str) or not tpath or len(tsha) != 64:
                raise _fail("EVIDENCE_TASK_SHAPE", "evidence task fields invalid")
            task_rel = (Path(acc_rel).parent / tpath).as_posix()
            col.pinned({"path": task_rel, "sha256": tsha}, f"evidence task {tid}")
            graph.node(task_rel, tsha, len(col.files[task_rel]),
                       f"upstream:evidence-task:{tid}", _pol(task_rel))
            graph.edge(pkg_rel, f"EVIDENCE_TASK {tid}", task_rel, tsha)
    # Screening package/results/batches via newly pinned screening acceptances.
    # Collect screening acceptance paths pinned above (upstream:screening-acceptance nodes).
    screening_acc_rels = [p for p, n in graph.nodes.items()
                          if "upstream:screening-acceptance" in n.get("roles", [])]
    for sacc_rel in list(screening_acc_rels):
        try:
            sacc_data = json.loads(col.files[sacc_rel].decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise _fail("SCREENING_SHAPE", f"screening acceptance not JSON: {exc}") from exc
        if not isinstance(sacc_data, dict) or "package_sha256" not in sacc_data or "batches" not in sacc_data:
            raise _fail("SCREENING_SHAPE", "screening acceptance missing package/batches fields")
        spkg_rel = (Path(sacc_rel).parent / "package.json").as_posix()
        spkg_expected = sacc_data.get("package_sha256", "")
        if not isinstance(spkg_expected, str) or len(spkg_expected) != 64:
            raise _fail("SCREENING_SHAPE", "screening package_sha256 invalid")
        col.pinned({"path": spkg_rel, "sha256": spkg_expected}, "screening package")
        graph.node(spkg_rel, spkg_expected, len(col.files[spkg_rel]),
                   "upstream:screening-package", _pol(spkg_rel))
        graph.edge(sacc_rel, "SCREENING_PACKAGE package", spkg_rel, spkg_expected)
        try:
            spkg_data = json.loads(col.files[spkg_rel].decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise _fail("SCREENING_PACKAGE_SHAPE", f"screening package not JSON: {exc}") from exc
        # Input batches via explicit package.input.batches[] paths+SHAs.
        try:
            batches = (spkg_data.get("input") or {}).get("batches") or []
        except AttributeError:
            raise _fail("SCREENING_PACKAGE_SHAPE", "screening package input.batches invalid") from None
        if not isinstance(batches, list):
            raise _fail("SCREENING_PACKAGE_SHAPE", "screening input batches not a list")
        for brow in batches:
            if not isinstance(brow, dict):
                raise _fail("SCREENING_BATCH_SHAPE", "screening batch not an object")
            bid = brow.get("batch_id", "")
            bpath = brow.get("path", "")
            bsha = brow.get("sha256", "")
            if not bid or not isinstance(bpath, str) or not bpath or len(bsha) != 64:
                raise _fail("SCREENING_BATCH_SHAPE", "screening batch fields invalid")
            batch_rel = (Path(sacc_rel).parent / bpath).as_posix()
            col.pinned({"path": batch_rel, "sha256": bsha}, f"screening batch {bid}")
            graph.node(batch_rel, bsha, len(col.files[batch_rel]),
                       f"upstream:screening-batch:{bid}", _pol(batch_rel))
            graph.edge(spkg_rel, f"SCREENING_BATCH {bid}", batch_rel, bsha)
        # Results via explicit acceptance.batches[] SHAs + known implicit sibling pattern.
        abatches = sacc_data.get("batches") or []
        if not isinstance(abatches, list):
            raise _fail("SCREENING_SHAPE", "screening acceptance batches not a list")
        for ab in abatches:
            if not isinstance(ab, dict):
                raise _fail("SCREENING_RESULT_SHAPE", "screening result row not an object")
            bid = ab.get("batch_id", "")
            rsha = ab.get("result_sha256", "")
            if not bid or len(rsha) != 64:
                raise _fail("SCREENING_RESULT_SHAPE", "screening result fields invalid")
            result_rel = (Path(sacc_rel).parent / f"results/{bid}.json").as_posix()
            col.pinned({"path": result_rel, "sha256": rsha}, f"screening result {bid}")
            graph.node(result_rel, rsha, len(col.files[result_rel]),
                       f"upstream:screening-result:{bid}", _pol(result_rel))
            graph.edge(sacc_rel, f"SCREENING_RESULT {bid}", result_rel, rsha)
    # ---- R3: State-bound upstream checkpoints (exact producer/name map, no guessing) ----
    # discovery→discovery-acceptance; screening→screening-acceptance;
    # evidence/materiality/completeness producer → evidence-acceptance,
    #   edition-views-acceptance, materiality-ledger, profile-completeness
    #   (no separate views checkpoint); selection→candidate-matrix+selection;
    #   architecture→issue-architecture/summary/attention;
    #   draft→synthesis-input/result + actual package/result roles (dynamic via record).
    # Reuses agent.resolve_checkpoint_artifact / resolve_active_evidence_views where
    # appropriate; caches validated records per checkpoint to avoid redundant
    # full revalidation per row. No fake names, no glob/latest/presence authority.
    _ckpt_record_cache: dict[str, tuple[str, dict]] = {}

    def _ckpt_resolve(checkpoint: str, artifact_name: str) -> tuple[str, dict, str]:
        # Returns (artifact_rel, artifact_dict, wrapper_rel). Caches record.
        # DM022 R4 row25: pin SAME PREARCH wrapper for evidence+materiality+
        # completeness; resolve 4 via REQUIRED full-path LOW
        # resolve_research_authority(root, state_path) (typed + 4-artifact live
        # re-hash, not structural dict alone); retain old canonical bytes
        # history-only. Preserves P1 full predicates (agent resolver still runs).
        if checkpoint in ("evidence", "materiality", "completeness") and state_path is not None:
            from scripts import survey_research_authority_v2 as _low25  # type: ignore
            _full = _low25.resolve_research_authority(root, state_path)
            if _full.get("family") == "PREARCH":
                _cp = _full.get("checkpoint") or {}
                _arts = _full.get("artifacts") or {}
                _refs = _full.get("artifact_refs") or {}
                # Same-record triplet enforced inside LOW; here enforce 4-name set
                # on BOTH actual shapes: parsed artifacts AND NamedRef artifact_refs.
                _expected4 = {
                    "evidence-acceptance",
                    "edition-views-acceptance",
                    "materiality-ledger",
                    "profile-completeness",
                }
                if set(_arts) != _expected4 or set(_refs) != _expected4:
                    raise _fail(
                        "DM022_ARTIFACT_SET",
                        "PREARCH 4-artifact set mismatch (expected 4 NamedRefs in artifacts + artifact_refs)",
                    )
                for _nm in _expected4:
                    _ar = _refs.get(_nm) or {}
                    if set(_ar) != {"name", "path", "sha256"} or _ar.get("name") != _nm:
                        raise _fail(
                            "DM022_ARTIFACT_REF",
                            f"PREARCH artifact_ref {_nm} must be exact NamedRef",
                        )
                # Lineage preserved (parent/original/supersedes distinct from
                # publication supersedes); do not rebind by equal bytes.
                _ = _full.get("lineage")
                _ = _cp.get("supersession_checkpoint_sha256")
        if checkpoint in _ckpt_record_cache:
            wrapper_rel, record = _ckpt_record_cache[checkpoint]
            # Same-record triplet: if cached record is PREARCH, all three
            # upstream roles must share this wrapper; split/mixed refuses.
            if _dm022_is_prearch_record(record) and checkpoint in (
                "evidence",
                "materiality",
                "completeness",
            ):
                prov = state.get("checkpoint_provenance") or {}
                _refs = [prov.get(r) for r in ("evidence", "materiality", "completeness")]
                if not (
                    isinstance(_refs[0], dict)
                    and _refs[0] == _refs[1] == _refs[2]
                ):
                    raise _fail(
                        "DM022_SPLIT_AUTHORITY",
                        "PREARCH evidence/materiality/completeness must share the same record ref",
                    )
            matches = [r for r in record.get("artifacts", []) if r.get("name") == artifact_name]
            if len(matches) != 1:
                raise _fail("CHECKPOINT_ARTIFACT_MISSING",
                            f"{checkpoint}/{artifact_name} not in cached record")
            art = matches[0]
            if not isinstance(art, dict) or set(art) != {"name", "path", "sha256"}:
                raise _fail("CHECKPOINT_ROW_SHAPE", f"{checkpoint}/{artifact_name} fields invalid")
            arel = col.pinned({"path": art["path"], "sha256": art["sha256"]},
                              f"checkpoint {checkpoint} {artifact_name}")
            return arel, art, wrapper_rel
        try:
            resolved = agent.resolve_checkpoint_artifact(root, cfg, state, checkpoint, artifact_name)
        except Exception as exc:
            raise _fail("CHECKPOINT_RESOLVE_FAILED", f"{checkpoint}/{artifact_name}: {exc}") from exc
        # Pin wrapper (State provenance, explicit) + artifact (record SHA, explicit).
        # resolved.checkpoint_authority should equal State provenance (validated by API).
        try:
            wrapper_rel = col.pinned(resolved["checkpoint_authority"], f"checkpoint wrapper {checkpoint}")
        except Exception as exc:
            raise _fail("WRAPPER_PIN_FAILED", f"checkpoint wrapper {checkpoint}: {exc}") from exc
        # Load record from pinned wrapper bytes (no second-read switch, already validated by API).
        try:
            record = json.loads(col.files[wrapper_rel].decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise _fail("CHECKPOINT_RECORD_UNREADABLE", f"{checkpoint} record not JSON: {exc}") from exc
        # DM022: if this upstream record is PREARCH, enforce same-record triplet
        # across evidence/materiality/completeness State refs. Research own lineage
        # distinct from publication supersedes; old canonical Ledger/Completeness
        # retained history-only, never fallback.
        if _dm022_is_prearch_record(record) and checkpoint in (
            "evidence",
            "materiality",
            "completeness",
        ):
            prov = state.get("checkpoint_provenance") or {}
            _refs = [prov.get(r) for r in ("evidence", "materiality", "completeness")]
            if not (isinstance(_refs[0], dict) and _refs[0] == _refs[1] == _refs[2]):
                raise _fail(
                    "DM022_SPLIT_AUTHORITY",
                    "PREARCH evidence/materiality/completeness must share the same record ref",
                )
        _ckpt_record_cache[checkpoint] = (wrapper_rel, record)
        art = resolved["artifact"]
        # resolved.artifact_path is absolute; derive rel via col (stability, SHA already verified by API).
        arel = col.pinned({"path": art["path"], "sha256": art["sha256"]},
                          f"checkpoint {checkpoint} {artifact_name}")
        return arel, art, wrapper_rel

    def _ckpt_add(checkpoint: str, artifact_name: str, frozen_kind: str, edge_label: str) -> str:
        arel, art, wrel = _ckpt_resolve(checkpoint, artifact_name)
        # Lossless roles: checkpoint-artifact provenance + upstream frozen kind (union, same KEEP).
        graph.node(arel, art["sha256"], len(col.files[arel]),
                   f"checkpoint-artifact:{checkpoint}:{artifact_name}", _pol(arel))
        graph.node(arel, art["sha256"], len(col.files[arel]),
                   f"upstream:{frozen_kind}", _pol(arel))
        graph.edge(wrel, f"CHECKPOINT_ARTIFACT {artifact_name}", arel, art["sha256"])
        # Also edge for frozen provenance (optional, keeps edge family explicit).
        # Primary edge above suffices; frozen digest uses node roles.
        return arel

    # Discovery / screening (fixed names).
    _ckpt_add("discovery", "discovery-acceptance", "discovery-acceptance", "CHECKPOINT_ARTIFACT")
    _ckpt_add("screening", "screening-acceptance", "screening-acceptance", "CHECKPOINT_ARTIFACT")
    # Evidence/materiality/completeness producer (same CANDIDATES_NORMALIZED file).
    # Views pair via active resolver (same checkpoint + binding check, no cross-run join).
    try:
        agent.resolve_active_evidence_views(root, cfg, state)
    except Exception as exc:
        raise _fail("VIEWS_RESOLVE_FAILED", f"active evidence/views: {exc}") from exc
    # Pin evidence + views acceptances via checkpoint (exact, no guessing).
    _ckpt_add("evidence", "evidence-acceptance", "evidence-acceptance", "CHECKPOINT_ARTIFACT")
    _ckpt_add("evidence", "edition-views-acceptance", "edition-views-acceptance", "CHECKPOINT_ARTIFACT")
    _ckpt_add("materiality", "materiality-ledger", "materiality-ledger", "CHECKPOINT_ARTIFACT")
    _ckpt_add("completeness", "profile-completeness", "profile-completeness", "CHECKPOINT_ARTIFACT")
    # Selection (both matrix + selection, exact).
    _ckpt_add("selection", "candidate-matrix", "candidate-matrix", "CHECKPOINT_ARTIFACT")
    _ckpt_add("selection", "candidate-selection", "candidate-selection", "CHECKPOINT_ARTIFACT")
    # Architecture (all three, exact names from record).
    _ckpt_add("architecture", "issue-architecture", "issue-architecture", "CHECKPOINT_ARTIFACT")
    _ckpt_add("architecture", "architecture-review-summary", "architecture-review-summary", "CHECKPOINT_ARTIFACT")
    _ckpt_add("architecture", "architecture-review-attention", "architecture-review-attention", "CHECKPOINT_ARTIFACT")
    # Draft synthesis (fixed) + packages/results (dynamic via pinned record, no pid guessing).
    _ckpt_add("draft", "synthesis-input", "synthesis-input", "CHECKPOINT_ARTIFACT")
    _ckpt_add("draft", "synthesis-result", "synthesis-result", "CHECKPOINT_ARTIFACT")
    # Discover draft package/result names from already-validated pinned draft record (no guessing).
    if "draft" in _ckpt_record_cache:
        _, _draft_record = _ckpt_record_cache["draft"]
        for _row in _draft_record.get("artifacts", []) or []:
            _n = _row.get("name", "")
            if _n.startswith("draft-package:") or _n.startswith("draft-result:"):
                # Pin via cached record (no redundant API revalidation, SHA from record).
                _arel = col.pinned({"path": _row["path"], "sha256": _row["sha256"]},
                                   f"checkpoint draft {_n}")
                graph.node(_arel, _row["sha256"], len(col.files[_arel]),
                           f"checkpoint-artifact:draft:{_n}", _pol(_arel))
                graph.node(_arel, _row["sha256"], len(col.files[_arel]),
                           f"upstream:{_n}", _pol(_arel))
                # Wrapper rel for draft from cache.
                _wrel, _ = _ckpt_record_cache["draft"]
                graph.edge(_wrel, f"CHECKPOINT_ARTIFACT {_n}", _arel, _row["sha256"])
    # Views files via acceptance views[] (validator-defined schema/path conventions).
    # Find pinned views acceptance(s) (upstream:edition-views-acceptance nodes).
    _views_acc_rels = [p for p, n in graph.nodes.items()
                       if "upstream:edition-views-acceptance" in n.get("roles", [])]
    for _vacc_rel in list(_views_acc_rels):
        try:
            _vacc_data = json.loads(col.files[_vacc_rel].decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise _fail("VIEWS_SHAPE", f"views acceptance not JSON: {exc}") from exc
        _views = _vacc_data.get("views") or []
        if not isinstance(_views, list):
            raise _fail("VIEWS_SHAPE", "views acceptance views not a list")
        # Import view_filename convention (validator-defined, no guessing).
        try:
            from scripts.survey_evidence_v2 import view_filename as _view_filename
        except Exception as exc:
            raise _fail("VIEWS_FILENAME_UNAVAILABLE", f"view filename convention unavailable: {exc}") from exc
        for _vrow in _views:
            if not isinstance(_vrow, dict):
                raise _fail("VIEW_ROW_SHAPE", "view row not an object")
            _tid = _vrow.get("evidence_task_id", "")
            _vsha = _vrow.get("view_sha256", "")
            if not _tid or len(_vsha) != 64:
                raise _fail("VIEW_ROW_SHAPE", "view row fields invalid")
            _fname = _view_filename(_tid)
            _vrel = (Path(_vacc_rel).parent / "views" / _fname).as_posix()
            col.pinned({"path": _vrel, "sha256": _vsha}, f"edition view {_tid}")
            graph.node(_vrel, _vsha, len(col.files[_vrel]),
                       f"upstream:edition-view:{_tid}", _pol(_vrel))
            graph.edge(_vacc_rel, f"VIEWS_RESULT {_tid}", _vrel, _vsha)

    # ---- D1: Discovery x_source_intake + raw_refs + X-manifest locals (exact, typed) ----
    # Explicit local authority refs only ({path,sha256} + {path,sha256,byte_count});
    # source_locator (URL), drive paths, historical SHAs stay provenance (no follow,
    # no generic string recursion, no new intake). Research/raw KEEP+frozen;
    # tool/prompt/control refs (none in these fixtures' manifests) would be KEEP
    # operational — distinguished here, none required. Size bound where supplied.
    _disc_acc_rels = [p for p, n in graph.nodes.items()
                      if "upstream:discovery-acceptance" in n.get("roles", [])]
    for _dacc_rel in list(_disc_acc_rels):
        try:
            _dacc_data = json.loads(col.files[_dacc_rel].decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise _fail("DISCOVERY_SHAPE", f"discovery acceptance not JSON: {exc}") from exc
        # Top-level discovery raw JSONL (explicit discovery_path/sha256, no size in schema).
        _dpath = _dacc_data.get("discovery_path", "")
        _dsha = _dacc_data.get("discovery_sha256", "")
        if not isinstance(_dpath, str) or not _dpath or len(_dsha) != 64:
            raise _fail("DISCOVERY_SHAPE", "discovery path/sha invalid")
        col.pinned({"path": _dpath, "sha256": _dsha}, "discovery raw JSONL")
        graph.node(_dpath, _dsha, len(col.files[_dpath]),
                   "upstream:discovery-raw-jsonl", _pol(_dpath))
        graph.edge(_dacc_rel, "DISCOVERY_RAW_JSONL", _dpath, _dsha)
        # REQUIRED x_source_intake manifest (explicit local authority, not URL).
        _xref = _dacc_data.get("x_source_intake") or {}
        if not isinstance(_xref, dict) or set(_xref) != {"path", "sha256"}:
            raise _fail("DISCOVERY_X_SHAPE", "discovery x_source_intake fields invalid")
        _xrel = col.pinned(_xref, "discovery x_source_intake manifest")
        graph.node(_xrel, _xref["sha256"], len(col.files[_xrel]),
                   "upstream:x-source-intake", _pol(_xrel))
        graph.edge(_dacc_rel, "DISCOVERY_X_INTAKE", _xrel, _xref["sha256"])
        # X-manifest actually required locals via schema/validator conventions.
        try:
            _xdata = json.loads(col.files[_xrel].decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise _fail("X_MANIFEST_SHAPE", f"X manifest not JSON: {exc}") from exc
        _prod = _xdata.get("production_profile") or {}
        if not isinstance(_prod, dict) or set(_prod) != {"path", "sha256"}:
            raise _fail("X_MANIFEST_SHAPE", "X production_profile invalid")
        _prod_rel = col.pinned(_prod, "X manifest production profile")
        graph.node(_prod_rel, _prod["sha256"], len(col.files[_prod_rel]),
                   "upstream:x-production-profile", _pol(_prod_rel))
        graph.edge(_xrel, "X_MANIFEST production-profile", _prod_rel, _prod["sha256"])
        _runs = _xdata.get("runs") or []
        if not isinstance(_runs, list):
            raise _fail("X_MANIFEST_SHAPE", "X runs not a list")
        for _run in _runs:
            if not isinstance(_run, dict):
                raise _fail("X_RUN_SHAPE", "X run not an object")
            _rid = _run.get("run_id", "")
            _task = _run.get("task") or {}
            if not isinstance(_task, dict) or set(_task) != {"path", "sha256"}:
                raise _fail("X_TASK_SHAPE", f"X task fields invalid: {_rid}")
            _trel = col.pinned(_task, f"X task {_rid}")
            graph.node(_trel, _task["sha256"], len(col.files[_trel]),
                       f"upstream:x-task:{_rid}", _pol(_trel))
            graph.edge(_xrel, f"X_TASK {_rid}", _trel, _task["sha256"])
            _res = _run.get("result")
            if _res is None:
                continue
            if not isinstance(_res, dict):
                raise _fail("X_RESULT_SHAPE", f"X result not an object: {_rid}")
            _raw = _res.get("raw") or {}
            if not isinstance(_raw, dict) or set(_raw) != {"path", "sha256", "byte_count"}:
                raise _fail("X_RAW_SHAPE", f"X raw fields invalid: {_rid}")
            _rrel = col.pinned({"path": _raw["path"], "sha256": _raw["sha256"]}, f"X raw {_rid}")
            if len(col.files[_rrel]) != _raw["byte_count"]:
                raise _fail("X_RAW_SIZE_MISMATCH", f"X raw size drifted: {_rrel}")
            graph.node(_rrel, _raw["sha256"], _raw["byte_count"],
                       f"upstream:x-raw:{_rid}", _pol(_rrel))
            graph.edge(_xrel, f"X_RAW {_rid}", _rrel, _raw["sha256"])
        # Records raw_refs (explicit, with size; outside edition tree possible, e.g. raw/source.json).
        # source_locator (URL) deliberately NOT followed (provenance only).
        _records = _dacc_data.get("records") or []
        if not isinstance(_records, list) or not _records:
            raise _fail("DISCOVERY_SHAPE", "discovery records invalid")
        for _rec in _records:
            if not isinstance(_rec, dict):
                raise _fail("DISCOVERY_RECORD_SHAPE", "discovery record not an object")
            _did = _rec.get("discovery_id", "")
            _raws = _rec.get("raw_refs") or []
            if not isinstance(_raws, list) or not _raws:
                raise _fail("DISCOVERY_RAW_SHAPE", f"discovery {_did} raw_refs invalid")
            for _raw in _raws:
                if not isinstance(_raw, dict) or set(_raw) != {"path", "sha256", "byte_count"}:
                    raise _fail("DISCOVERY_RAW_SHAPE", f"discovery {_did} raw ref fields invalid")
                _rrel2 = col.pinned({"path": _raw["path"], "sha256": _raw["sha256"]},
                                     f"discovery raw {_did}")
                if len(col.files[_rrel2]) != _raw["byte_count"]:
                    raise _fail("DISCOVERY_RAW_SIZE_MISMATCH", f"discovery raw size drifted: {_rrel2}")
                graph.node(_rrel2, _raw["sha256"], _raw["byte_count"],
                           f"upstream:discovery-raw:{_did}", _pol(_rrel2))
                graph.edge(_dacc_rel, f"DISCOVERY_RAW {_did}", _rrel2, _raw["sha256"])

    # Frozen digest: ONE entry per (kind,path) to preserve all union roles.
    frozen: list[dict[str, str]] = []
    seen_frozen: set[tuple[str, str]] = set()
    for path, node in graph.nodes.items():
        for kind in _frozen_member_kinds(node["roles"]):
            key = (kind, path)
            if key in seen_frozen:
                continue
            seen_frozen.add(key)
            frozen.append({"kind": kind, "path": path, "sha256": node["sha256"]})
    frozen.sort(key=lambda row: (row["kind"], row["path"]))
    preserved_digest = core.sha256_object(frozen)
    return graph.canonical(), frozen, preserved_digest

def _retention_rows_for_graph(col: _Collector, graph: dict[str, Any], proposal_dir: str) -> list[dict[str, Any]]:
    # Data-only rows construction + common safety/namespace checks.
    # ONE row per node/path with sorted roles (plural only, no singular `role`);
    # KEEP => retained_ref, COPY => retained_dest only (P1 plan has NO measured
    # retained_sha256/retained_byte_count; those belong only to P2R manifest rows).
    # Destinations are deterministic prospective paths disjoint from live inputs.
    # No absence verdict here; callers apply fixed completion separately.
    if "\\" in proposal_dir or ".." in Path(proposal_dir).parts:
        raise _fail("RETENTION_DIR_TRAVERSAL", f"proposal dir unsafe: {proposal_dir}")
    seen_dest: set[str] = set()
    inputs = set(col.files)
    rows = []
    for node in graph["nodes"]:
        entry: dict[str, Any] = {"roles": node["roles"],
                                 "path": node["path"], "sha256": node["sha256"],
                                 "byte_count": node["byte_count"], "policy": node["policy"]}
        if node["policy"] == "KEEP_IMMUTABLE":
            entry["retained_ref"] = {"path": node["path"], "sha256": node["sha256"]}
        else:
            dest = (proposal_dir + "/retained/before/" + node["path"]).replace("//", "/")
            if "\\" in dest or ".." in Path(dest).parts:
                raise _fail("RETENTION_DEST_TRAVERSAL", f"retention destination unsafe: {dest}")
            # Raw ancestor alias checks even though dest is absent (prospective).
            # Determine repo-relative parts robustly (dest is repo-relative here).
            if Path(dest).is_absolute():
                try:
                    rel_parts = Path(dest).relative_to(col.root).parts
                except ValueError:
                    raise _fail("RETENTION_DEST_ESCAPE", f"retention destination escapes root: {dest}") from None
            else:
                rel_parts = Path(dest).parts
            cursor = col.root
            for part in rel_parts[:-1]:
                if part in ("..", ".", ""):
                    raise _fail("RETENTION_DEST_TRAVERSAL", f"retention destination unsafe part: {dest}")
                cursor = cursor / part
                try:
                    if cursor.is_symlink():
                        raise _fail("RETENTION_DEST_ALIAS", f"retention ancestor is symlink: {dest}")
                except OSError as exc:
                    raise _fail("PATH_UNREADABLE", f"retention ancestor unreadable: {dest}: {exc}") from exc
            if dest in inputs:
                raise _fail("RETENTION_OVERLAP", f"retention destination overlaps live input: {dest}")
            # Namespace overlap: dest must not be ancestor/descendant of any live input.
            for live in inputs:
                if dest == live or dest.startswith(live.rstrip("/") + "/") or live.startswith(dest.rstrip("/") + "/"):
                    raise _fail("RETENTION_OVERLAP", f"retention destination overlaps live input namespace: {dest}")
            if dest in seen_dest:
                raise _fail("RETENTION_DEST_CONFLICT", f"duplicate retention destination: {dest}")
            seen_dest.add(dest)
            entry["retained_dest"] = dest
        rows.append(entry)
    rows.sort(key=lambda row: row["path"])
    return rows


def _require_retention_dests_absent(col: _Collector, rows: list[dict[str, Any]]) -> None:
    # Fixed P1 absence completion only (including dangling aliases).
    # Never blesses unknown bytes; P2V never calls this (uses full retained verification instead).
    for entry in rows:
        if entry.get("policy") != "COPY_BEFORE_REPLACEMENT":
            continue
        dest = entry.get("retained_dest", "")
        try:
            if (col.root / dest).is_symlink() or (col.root / dest).exists():
                raise _fail("RETENTION_DEST_CONFLICT",
                            f"retention destination already present (no overwrite): {dest}")
        except OSError as exc:
            raise _fail("PATH_UNREADABLE", f"retention destination unreadable: {dest}: {exc}") from exc


def _retention_plan(col: _Collector, graph: dict[str, Any], proposal_dir: str) -> list[dict[str, Any]]:
    # Fixed P1 wrapper: rows + absence (preserves exact public P1 behavior).
    rows = _retention_rows_for_graph(col, graph, proposal_dir)
    _require_retention_dests_absent(col, rows)
    return rows


def _pipeline_data(col: _Collector, root: Path, state_path: Path, new_authored_value: str | Path,
                    proposal_id: str,
                    change_description: str | None = None) -> dict[str, Any]:
    # Data-only current-basis/context derivation (no acceptance policy, no
    # input_hashes/readiness, no stability/tree assertion). Builds rows via
    # common safety without absence verdict; fixed completions live in callers.
    _check_proposal_id(proposal_id)
    state_file = col.safe(state_path, "Production State")
    # Load State from pinned bytes (raw-first, no second-read switch).
    try:
        state = json.loads(col.files[col.rel(state_file)].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("STATE_UNREADABLE", f"Production State bytes are not JSON: {exc}") from exc
    if not isinstance(state, dict):
        raise _fail("STATE_UNREADABLE", "Production State is not a JSON object")
    # Config via safe (raw-first), loaded from pinned bytes.
    cfg_path = col.safe(core.DEFAULT_CONFIG.as_posix(), "implementation config")
    try:
        cfg = json.loads(col.files[col.rel(cfg_path)].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("CONFIG_UNREADABLE", f"implementation config bytes are not JSON: {exc}") from exc
    if agent.validate_agent_state(root, cfg, state):
        raise _fail("STATE_INVALID", "Production State fails strict validation")
    _eligibility(state)
    profile = _load_profile(col, state)
    # Canonical State enforcement: State path must equal Profile/config-derived
    # authoritative State path; an unreferenced clone is not live authority.
    try:
        src_root_for_state = core.repo_local_path(root, profile["paths"]["source_root"], "paths.source_root")
        canonical_state = (src_root_for_state / cfg["state_authority"]["authoritative_filename"]).resolve()
    except (KeyError, TypeError, ValueError) as exc:
        raise _fail("STATE_CANONICAL_INVALID", f"cannot derive canonical State path: {exc}") from exc
    if state_file.resolve() != canonical_state:
        raise _fail("STATE_NOT_CANONICAL", "Production State path is not the canonical authoritative State")
    route = _route_of(profile)
    # Canonical proposal directory under validated source_root (exact, not final2 names only).
    try:
        source_root_rel = profile["paths"]["source_root"]
        source_root_abs = core.repo_local_path(root, source_root_rel, "paths.source_root")
    except (KeyError, TypeError, ValueError) as exc:
        raise _fail("PROFILE_ROOT_INVALID", f"profile source_root invalid: {exc}") from exc
    expected_proposal_dir = (Path(source_root_rel) / "publication" / "v2" /
                             "editorial-corrections" / proposal_id).as_posix()
    # Authoring input must already be at the named proposal authoring-input.json
    # BEFORE prepare (fixtures/operator stage it outside P1; P1 writes nothing).
    # This avoids external-path refs silently accepted by digest alone.
    new_authored_abs = col.safe(new_authored_value, "new publication-authored input")
    new_authored_rel = col.rel(new_authored_abs)
    if new_authored_rel != (expected_proposal_dir + "/authoring-input.json").replace("//", "/"):
        raise _fail("AUTHORING_NOT_STAGED",
                    f"authoring input must already be at {expected_proposal_dir}/authoring-input.json")
    # Proposal dir layout checks: repo-local, no traversal/alias, disjoint from live canonical.
    if "\\" in expected_proposal_dir or ".." in Path(expected_proposal_dir).parts:
        raise _fail("PROPOSAL_LAYOUT", "proposal directory unsafe")
    # Planned reader ref (prospective; file need not exist at prepare time).
    planned_reader_rel = (expected_proposal_dir + "/reader-surface-input-v2.json").replace("//", "/")
    original_record, original_rows = _original_checkpoint(col, root, state)
    effective, active_record = _active_effective(col, root, cfg, state, original_rows)
    allowed = agent._publication_revalidation_roles(root, cfg, state)
    for row in original_rows:
        if allowed.get(row["name"]) != row["path"]:
            raise _fail("ROW_NOT_CANONICAL", f"original row outside configured roles: {row['name']}")

    try:
        # Renewal-aware manuscript context: on a VERSIONED_ACTIVE State the
        # active manuscript may carry a serialized renewal_source (e.g. U
        # reusing a C manuscript). Derive the expected proof from the sole
        # State-selected seal and pass it explicitly (reloaded inside); stale
        # refusal without proof is preserved for ordinary paths (None).
        _proof_ctx = _selected_renewal_proof_ref(root, cfg, state)
        manuscript_doc = reader.validate_manuscript_manifest(
            root, root / effective["reader-manuscript"]["path"], issue_id=state.get("issue_id"),
            renewal_source_proof_ref=_proof_ctx)
    except ValueError as exc:
        raise _fail("MANUSCRIPT_INVALID", f"reader manuscript validation failed: {exc}") from exc
    gate_abs = col.safe(effective["reader-surface-gate"]["path"], "active Gate record")
    try:
        gate_hint = json.loads(col.files[col.rel(gate_abs)].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("GATE_UNREADABLE", f"active Gate record not JSON: {exc}") from exc
    receipt_rel = ((gate_hint.get("derivation") or {}).get("receipt") or {}).get("path")
    if not receipt_rel:
        raise _fail("GATE_RECEIPT_SHAPE", "gate record carries no receipt binding")
    receipt_file = col.safe(receipt_rel, "generated receipt")
    try:
        envelope = json.loads(col.files[col.rel(receipt_file)].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("RECEIPT_UNREADABLE", f"generated receipt is not JSON: {exc}") from exc
    if not isinstance(envelope, dict):
        raise _fail("RECEIPT_UNREADABLE", "generated receipt is not a JSON object")
    # Active receipt kind determines derivation route via actual `generator_route`
    # (editorial) not old profile fakes. True repeated before-graph, not cosmetic.
    envelope_kind = envelope.get("kind") if isinstance(envelope, dict) else None
    if envelope_kind == "VERSIONED_RENEWAL_SOURCE_V1":
        # Renewal predecessor (renewal->editorial): route from the renewal
        # receipt's own generator_route; authoring rows keep editorial names
        # (proposed-publication-authoring + accepted-draft-archive, unchanged
        # across renewals); reviewed reader is reviewed_reader_ref (not the
        # editorial reviewed_reader_input key).
        envelope_gen = envelope.get("generator_route")
        if envelope_gen not in ("WEEKLY_GENERATED_V2", "LONGFORM_GENERATED_V1"):
            raise _fail("RECEIPT_GENERATOR_ROUTE", f"renewal receipt generator_route invalid: {envelope_gen!r}")
        derive_route = _derive_route_for_generator(envelope_gen)
        try:
            # Renewal receipts carry authoring_refs (basis/proof naming per the
            # renewal manifest schema); editorial receipts carry authored_refs.
            # Strict per-kind read, no silent cross-kind fallback.
            _auth_rows = envelope.get("authoring_refs", [])
            _auth_by_name = {r.get("name"): r.get("path") for r in _auth_rows if isinstance(r, dict)}
            before_authored_rel = _auth_by_name.get("proposed-publication-authoring")
            envelope_reader_rel = (envelope.get("reviewed_reader_ref") or {}).get("path")
        except (AttributeError, TypeError) as exc:
            raise _fail("RECEIPT_REF_SHAPE", f"renewal receipt routing refs unreadable: {exc}") from exc
        if not before_authored_rel or not envelope_reader_rel:
            raise _fail("RECEIPT_REF_SHAPE", "renewal receipt lacks routing refs")
    elif envelope_kind == "EDITORIAL_PUBLICATION_SOURCE_V1":
        envelope_gen = envelope.get("generator_route")
        if envelope_gen not in ("WEEKLY_GENERATED_V2", "LONGFORM_GENERATED_V1"):
            raise _fail("RECEIPT_GENERATOR_ROUTE", f"active editorial generator_route invalid: {envelope_gen!r}")
        derive_route = _derive_route_for_generator(envelope_gen)
        # Editorial authored refs: proposed-publication-authoring + accepted-draft-archive.
        try:
            _auth_by_name = {r.get("name"): r.get("path") for r in envelope.get("authored_refs", []) if isinstance(r, dict)}
            before_authored_rel = _auth_by_name.get("proposed-publication-authoring") or _auth_by_name.get("publication-semantic-input")
            envelope_reader_rel = (envelope.get("reviewed_reader_input") or {}).get("path")
        except (AttributeError, TypeError) as exc:
            raise _fail("RECEIPT_REF_SHAPE", f"editorial receipt routing refs unreadable: {exc}") from exc
        if not before_authored_rel or not envelope_reader_rel:
            raise _fail("RECEIPT_REF_SHAPE", "editorial receipt lacks routing refs")
    else:
        derive_route = route
        try:
            before_authored_rel = next(
                row["path"] for row in envelope.get("authored_refs", [])
                if isinstance(row, dict) and row.get("name") == "publication-semantic-input")
            envelope_reader_rel = (envelope.get("reviewed_reader_input") or {}).get("path")
        except (AttributeError, TypeError, StopIteration) as exc:
            raise _fail("RECEIPT_REF_SHAPE", f"generated receipt routing refs unreadable: {exc}") from exc
        if not before_authored_rel or not envelope_reader_rel:
            raise _fail("RECEIPT_REF_SHAPE", "generated receipt lacks routing refs")
    before_context = _derive(col, root, derive_route, state_file, before_authored_rel)
    reader_file = col.safe(envelope_reader_rel, "active-before reader input")
    before_canonical = _canonical(derive_route, before_context["surface"])
    if reader_file.read_bytes() != before_canonical:
        raise _fail("NONCANONICAL_BEFORE", "active-before reader file is not canonical derivation bytes")

    proposed_context = _derive(col, root, derive_route, state_file, new_authored_abs)
    proposed_canonical = _canonical(derive_route, proposed_context["surface"])
    if proposed_canonical == before_canonical:
        raise _fail("NO_EDITORIAL_CHANGE", "proposed reader bytes identical to active-before bytes")
    _proposed_upstream_check(before_context, proposed_context)

    # Strict-kind dispatch: renewal -> public validate_renewal_receipt (detached
    # CURRENT proof, fully reloads basis/proof/build, raw kind/sha unchanged);
    # editorial -> H validator; old canonical -> Weekly/Longform. No fallback
    # field guess, no normalized dict altering serialized kind/sha, no caller
    # verified token. Internal typed view from fully reloaded refs only with
    # explicit path provenance.
    dispatched = _dispatch_generated_receipt(root, receipt_file, state_file)
    _renewal_scope_rel: str | None = None
    if envelope_kind == "VERSIONED_RENEWAL_SOURCE_V1":
        if dispatched is None:
            raise _fail("RECEIPT_KIND_MISMATCH", "renewal envelope requires renewal dispatch (got None)")
        receipt = dispatched
        if receipt.get("kind") != "VERSIONED_RENEWAL_SOURCE_V1":
            raise _fail("RENEWAL_RECEIPT_MISMATCH", "dispatched kind differs from renewal envelope")
        if receipt.get("generator_route") != envelope_gen:
            raise _fail("RENEWAL_RECEIPT_MISMATCH", "renewal validator generator_route differs from envelope")
        # Strict per-kind authoring roles (renewal manifest: authoring_refs len2,
        # same two editorial names, no cross-kind fallback).
        _got_authoring = {r.get("name") for r in receipt.get("authoring_refs", []) if isinstance(r, dict)}
        if _got_authoring != {"proposed-publication-authoring", "accepted-draft-archive"}:
            raise _fail("RENEWAL_AUTHORED", "renewal accepted context authoring roles invalid")
        # FULL accepted list compare against before_context (names + path + sha).
        _frozen_names_check(receipt, before_context)
        for _row in receipt.get("accepted_refs", []):
            _match = next(item for item in before_context["accepted_refs"] if item["name"] == _row["name"])
            if _match["path"] != _row["path"]:
                raise _fail("UPSTREAM_PATH_DRIFT", f"accepted authority path differs: {_row['name']}")
        # Exact original scope via verified prior proof/basis/HIST lineage
        # (current reader/proposal exact binding below); no false fresh P2V.
        _renewal_scope_rel = _renewal_lineage_scope_rel(col, root, receipt)
    elif envelope_kind == "EDITORIAL_PUBLICATION_SOURCE_V1":
        if dispatched is None:
            raise _fail("RECEIPT_KIND_MISMATCH", "editorial envelope requires editorial dispatch (got None)")
        receipt = dispatched
        # Editorial accepted context: H validator already proved accepted refs,
        # contract, closure, trio, scope, replay. Generator route was derived
        # from the envelope above; the accepted context must agree with it.
        if receipt.get("generator_route") != envelope_gen:
            raise _fail("EDITORIAL_RECEIPT_MISMATCH", "H validator accepted context generator_route differs from envelope")
        # Early scope comes from the exact scope_review_ref (pinned here, exact
        # {path,sha256}); no unchecked caller dict, no semantic_review alias
        # (the new kind carries scope_review_ref, not semantic_review).
        _scope_ref = receipt.get("scope_review_ref")
        if not isinstance(_scope_ref, dict) or set(_scope_ref) != {"path", "sha256"}:
            raise _fail("EDITORIAL_SCOPE_SHAPE", "editorial accepted context lacks exact scope_review_ref")
        col.pinned({"path": _scope_ref["path"], "sha256": _scope_ref["sha256"]},
                   "editorial scope review (early scope)")
        # Actual authored role names (P1 fields, no invention).
        _got_authored = {r.get("name") for r in receipt.get("authored_refs", []) if isinstance(r, dict)}
        if _got_authored != {"proposed-publication-authoring", "accepted-draft-archive"}:
            raise _fail("EDITORIAL_AUTHORED", "editorial accepted context authored roles invalid")
        # FULL accepted list compare against before_context via the shared
        # frozen/check mechanism (names + path + sha, no dups) -- never a
        # single validation-checkpoint fake row. Original validation checkpoint
        # identity comes from State/proposal/activation, not accepted_refs.
        _frozen_names_check(receipt, before_context)
        for _row in receipt.get("accepted_refs", []):
            _match = next(item for item in before_context["accepted_refs"] if item["name"] == _row["name"])
            if _match["path"] != _row["path"]:
                raise _fail("UPSTREAM_PATH_DRIFT", f"accepted authority path differs: {_row['name']}")
    else:
        if dispatched is not None:
            raise _fail("RECEIPT_KIND_MISMATCH", "old canonical envelope must not dispatch (got validated)")
        try:
            if derive_route == LONGFORM_ROUTE:
                receipt = longform_generated.validate_receipt(root, receipt_file, state_file)
            else:
                receipt = weekly.validate_receipt(root, receipt_file, state_file)
        except ValueError as exc:
            raise _fail("RECEIPT_INVALID", f"generated receipt validation failed: {exc}") from exc
    renderer_commit = receipt["current_tools"]["repository_commit_sha"]
    if receipt["current_tools"]["contract"] != core.contract_identity(
            root, cfg, profile["research_profile"], profile["publication_profile"]):
        raise _fail("RECEIPT_CONTRACT_DRIFT", "validated receipt contract differs from current contract")
    if envelope_kind == "VERSIONED_RENEWAL_SOURCE_V1":
        _rr_path = (receipt.get("reviewed_reader_ref") or {}).get("path")
        if _rr_path != envelope_reader_rel:
            raise _fail("RECEIPT_BINDING_CHANGED", "validated renewal receipt reader binding differs from routing read")
        # Frozen already checked above for renewal; no second ordinary check.
    elif envelope_kind == "EDITORIAL_PUBLICATION_SOURCE_V1":
        if receipt["reviewed_reader_input"].get("path") != envelope_reader_rel:
            raise _fail("RECEIPT_BINDING_CHANGED", "validated receipt reader binding differs from routing read")
        # Editorial already ran frozen above.
    else:
        if receipt["reviewed_reader_input"].get("path") != envelope_reader_rel:
            raise _fail("RECEIPT_BINDING_CHANGED", "validated receipt reader binding differs from routing read")
        _frozen_names_check(receipt, before_context)
    # Editorial already ran the shared frozen/check (names + path + sha) at
    # dispatch; renewal ran it above; ordinary runs it here. No validation-checkpoint fake anywhere.

    if envelope_kind == "VERSIONED_RENEWAL_SOURCE_V1":
        _rproof = receipt.get("renewal_proof_ref")
        if not isinstance(_rproof, dict) or set(_rproof) != {"path", "sha256"}:
            raise _fail("RENEWAL_PROOF_SHAPE", "renewal receipt lacks exact renewal_proof_ref")
        col.pinned({"path": _rproof["path"], "sha256": _rproof["sha256"]},
                   "renewal proof for gate")
        _rreceipt_ref = {"path": col.rel(receipt_file),
                         "sha256": core.sha256_bytes(col.files[col.rel(receipt_file)])}
        try:
            gate_record = surface_gate.validate_reader_surface_gate(
                root, root / effective["reader-surface-gate"]["path"], issue_id=state.get("issue_id"),
                publication_profile=profile.get("publication_profile"),
                expected_manuscript_path=root / effective["reader-manuscript"]["path"],
                state_path=state_file,
                expected_proof_ref=dict(_rproof),
                expected_receipt_ref=dict(_rreceipt_ref))
        except ValueError as exc:
            raise _fail("GATE_INVALID", f"active Gate validation failed: {exc}") from exc
    else:
        try:
            gate_record = surface_gate.validate_reader_surface_gate(
                root, root / effective["reader-surface-gate"]["path"], issue_id=state.get("issue_id"),
                publication_profile=profile.get("publication_profile"),
                expected_manuscript_path=root / effective["reader-manuscript"]["path"],
                state_path=state_file)
        except ValueError as exc:
            raise _fail("GATE_INVALID", f"active Gate validation failed: {exc}") from exc
    if gate_record.get("status") != "PASSED":
        raise _fail("GATE_NOT_PASSED", "active Gate record is not PASSED")
    if envelope_kind == "VERSIONED_RENEWAL_SOURCE_V1":
        # Renewal: gate-bound pre-TeX review is the lineage scope (HIST O17),
        # pinned above via HIST. Targets active-before reader (exact binding,
        # no copied review path, no fresh P2V on old proposal).
        if _renewal_scope_rel is None:
            raise _fail("RENEWAL_SCOPE_MISSING", "renewal lineage scope missing for pre-TeX")
        try:
            pretex = surface_gate.load_and_validate_reader_surface_semantic_review(
                root, _renewal_scope_rel, expected_issue_id=state.get("issue_id"),
                expected_publication_profile=profile.get("publication_profile"),
                expected_surface_path=envelope_reader_rel,
                expected_surface_sha256=core.sha256_bytes(before_canonical), require_pass=True)
        except ValueError as exc:
            raise _fail("PRETEX_INVALID", f"renewal lineage scope validation failed: {exc}") from exc
    elif dispatched is not None and envelope_kind == "EDITORIAL_PUBLICATION_SOURCE_V1":
        # Editorial: gate-bound pre-TeX review is the exact early scope review
        # (scope_review_ref path, pinned at dispatch). The new kind carries no
        # semantic_review key. It targets the active-before reader (exact same
        # proposed scope target equality, no copied review path).
        _scope_pretex_rel = receipt["scope_review_ref"]["path"]
        try:
            pretex = surface_gate.load_and_validate_reader_surface_semantic_review(
                root, _scope_pretex_rel, expected_issue_id=state.get("issue_id"),
                expected_publication_profile=profile.get("publication_profile"),
                expected_surface_path=envelope_reader_rel,
                expected_surface_sha256=core.sha256_bytes(before_canonical), require_pass=True)
        except ValueError as exc:
            raise _fail("PRETEX_INVALID", f"editorial scope review validation failed: {exc}") from exc
    else:
        try:
            pretex = surface_gate.load_and_validate_reader_surface_semantic_review(
                root, receipt["semantic_review"]["path"], expected_issue_id=state.get("issue_id"),
                expected_publication_profile=profile.get("publication_profile"),
                expected_surface_path=envelope_reader_rel,
                expected_surface_sha256=core.sha256_bytes(before_canonical), require_pass=True)
        except ValueError as exc:
            raise _fail("PRETEX_INVALID", f"pre-TeX review validation failed: {exc}") from exc
    if envelope_kind == "VERSIONED_RENEWAL_SOURCE_V1":
        _rproof_for_bundle = receipt.get("renewal_proof_ref")
        if not isinstance(_rproof_for_bundle, dict) or set(_rproof_for_bundle) != {"path", "sha256"}:
            raise _fail("RENEWAL_PROOF_SHAPE", "renewal receipt lacks exact renewal_proof_ref for bundle")
        try:
            bundle = quality.validate_bundle(
                root, root / effective["quality-regression-bundle"]["path"], issue_id=state.get("issue_id"),
                expected_proof_ref=dict(_rproof_for_bundle))
        except ValueError as exc:
            raise _fail("BUNDLE_INVALID", f"quality bundle validation failed: {exc}") from exc
        _bbind = bundle.get("renewal_source_proof_ref")
        if _bbind != {"path": _rproof_for_bundle["path"], "sha256": _rproof_for_bundle["sha256"]}:
            raise _fail("BUNDLE_PROOF_MISMATCH", "quality bundle proof differs from renewal receipt proof")
    else:
        try:
            bundle = quality.validate_bundle(
                root, root / effective["quality-regression-bundle"]["path"], issue_id=state.get("issue_id"))
        except ValueError as exc:
            raise _fail("BUNDLE_INVALID", f"quality bundle validation failed: {exc}") from exc
    state_rel = col.rel(state_file)
    graph, frozen, preserved_digest = _build_graph(
        col, root, cfg, state, original_rows, effective, active_record,
        receipt, col.rel(receipt_file), gate_record, manuscript_doc, bundle, pretex,
        state_rel, profile, renewal_scope_rel=_renewal_scope_rel,
        state_path=state_file)
    graph_digest = core.sha256_object(graph)
    proposal_dir = expected_proposal_dir
    retention = _retention_rows_for_graph(col, graph, proposal_dir)
    # No absence, no reverify/tree here (fixed completions in callers).
    # Re-derive planned refs from independently derived bytes (no silent file re-serialization).
    planned_reader_sha = core.sha256_bytes(proposed_canonical)
    planned_reader_ref = {"path": planned_reader_rel, "sha256": planned_reader_sha}
    # Author-supplied change_description is descriptive input (nonempty), not machine approval.
    if change_description is None:
        effective_description = f"editorial correction proposal {proposal_id}"
    else:
        if not isinstance(change_description, str) or not change_description.strip():
            raise _fail("CHANGE_DESCRIPTION_EMPTY", "change_description must be nonempty")
        effective_description = change_description
    new_authored_rel = col.rel(col.safe(new_authored_abs, "new publication-authored input"))
    proposal = {
        "schema_version": "2.0-rc1",
        "proposal_id": proposal_id,
        "issue_id": state.get("issue_id"),
        "research_profile": profile.get("research_profile"),
        "publication_profile": profile.get("publication_profile"),
        "route": "EDITORIAL_CORRECTION_PROPOSAL_V1",
        "status": "PROPOSED",
        "basis": {
            "state_ref": {"path": col.rel(state_file),
                           "sha256": core.sha256_bytes(col.files[col.rel(state_file)])},
            "validation_checkpoint_ref": dict((state.get("checkpoint_provenance") or {})["validation"]),
            "active_revalidation_ref": dict(state.get("publication_revalidation_provenance"))
            if state.get("publication_revalidation_provenance") else None,
            "active_reader_input_ref": {"path": envelope_reader_rel,
                                        "sha256": core.sha256_bytes(before_canonical)},
            "before_graph_digest": graph_digest,
            "preserved_upstream_digest": preserved_digest,
            "generated_receipt_ref": {"path": col.rel(receipt_file),
                                      "sha256": core.sha256_bytes(col.files[col.rel(receipt_file)])},
            "renderer_commit": renderer_commit,
            "contract_identity": receipt["current_tools"]["contract"],
        },
        "proposed": {
            "authoring_input_ref": {"path": new_authored_rel,
                                    "sha256": core.sha256_bytes(col.files[new_authored_rel])},
            "proposed_reader_ref": dict(planned_reader_ref),
            "proposed_reader_canonical_sha256": planned_reader_sha,
            "change_description": effective_description,
        },
        "retention_plan": retention,
    }
    return {"proposal": proposal, "proposed_canonical": proposed_canonical,
            "before_canonical": before_canonical, "graph": graph, "frozen": frozen,
            "effective": effective, "original_rows": original_rows,
            "active_record": active_record, "route": route,
            "before_authored_rel": before_authored_rel,
            "new_authored_rel": new_authored_rel, "reader_rel": envelope_reader_rel,
            "planned_reader_ref": dict(planned_reader_ref), "proposal_dir": proposal_dir,
            "profile": dict(profile)}


def _pipeline(col: _Collector, root: Path, state_path: Path, new_authored_value: str | Path,
              proposal_id: str, tree_entry: dict[str, str],
              change_description: str | None = None) -> dict[str, Any]:
    # Fixed P1 wrapper: data + required absence + stability/tree checks.
    # Preserves exact public P1 behavior; no caller-selected policy.
    data = _pipeline_data(col, root, state_path, new_authored_value,
                          proposal_id, change_description)
    _require_retention_dests_absent(col, data["proposal"]["retention_plan"])
    col.reverify()
    profile = data["profile"]
    if _tree_map(root, Path(profile["paths"]["source_root"]),
                 Path(profile["paths"]["survey_root"])) != tree_entry:
        raise _fail("TREE_MOVED", "edition tree changed during inspection")
    # Preserve historical public shape (no profile key) for existing callers.
    return {k: data[k] for k in ("proposal", "proposed_canonical", "before_canonical",
                                 "graph", "frozen", "effective", "original_rows",
                                 "active_record", "route", "before_authored_rel",
                                 "new_authored_rel", "reader_rel",
                                 "planned_reader_ref", "proposal_dir")}


def _frozen_names_check(receipt: dict[str, Any], context: dict[str, Any]) -> None:
    receipt_names = {row["name"] for row in receipt.get("accepted_refs", [])}
    context_names = {row["name"] for row in context.get("accepted_refs", [])}
    if receipt_names != context_names:
        raise _fail("UPSTREAM_SET_DRIFT", "receipt accepted authority differs from rederived authority")
    for row in receipt.get("accepted_refs", []):
        match = next(item for item in context["accepted_refs"] if item["name"] == row["name"])
        if match["sha256"] != row["sha256"]:
            raise _fail("UPSTREAM_REF_DRIFT", f"accepted authority drifted: {row['name']}")


def _proposed_upstream_check(before_context: dict[str, Any], proposed_context: dict[str, Any]) -> None:
    # Proposed derivation must share exact upstream authority with before;
    # only the publication-authored input delta is allowed.
    before_names = {row["name"] for row in before_context.get("accepted_refs", [])}
    proposed_names = {row["name"] for row in proposed_context.get("accepted_refs", [])}
    if before_names != proposed_names:
        raise _fail("PROPOSED_UPSTREAM_SET_DRIFT",
                    "proposed accepted authority differs from before authority")
    for row in before_context.get("accepted_refs", []):
        match = next(item for item in proposed_context["accepted_refs"] if item["name"] == row["name"])
        if match["sha256"] != row["sha256"] or match["path"] != row["path"]:
            raise _fail("PROPOSED_UPSTREAM_REF_DRIFT",
                        f"proposed upstream differs from before: {row['name']}")
    if before_context.get("archive_path") != proposed_context.get("archive_path"):
        raise _fail("PROPOSED_ARCHIVE_DRIFT", "proposed drafting archive path differs from before")
    # Archive bytes already pinned via _derive (both pinned); verify equality.
    # Architecture authority equality is covered by accepted_refs (issue-architecture)
    # plus manuscript validation; explicit check here for clarity.
    if before_context.get("profile", {}).get("issue_id") != proposed_context.get("profile", {}).get("issue_id"):
        raise _fail("PROPOSED_PROFILE_DRIFT", "proposed profile identity differs from before")


def _canonical_state_path(root: Path, cfg: dict[str, Any], profile: dict[str, Any]) -> Path:
    try:
        src = core.repo_local_path(root, profile["paths"]["source_root"], "paths.source_root")
        return (src / cfg["state_authority"]["authoritative_filename"]).resolve()
    except (KeyError, TypeError, ValueError) as exc:
        raise _fail("STATE_CANONICAL_INVALID", f"cannot derive canonical State path: {exc}") from exc


def _validated_state_profile_for_tree(col: _Collector, root: Path,
                                      state_path_value: str | Path
                                      ) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Strict State/Profile authority BEFORE any broad tree walk (C4).

    Loads State/Profile ONLY via safe-pinned bytes (no broad reads), enforces
    strict validation, eligibility, Profile SHA/issue binding and canonical
    State path. Returns (state, cfg, profile) with validated roots. Preview
    contents are never trusted for directory inspection.
    """
    state_abs = col.safe(state_path_value, "Production State")
    try:
        state = json.loads(col.files[col.rel(state_abs)].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("STATE_UNREADABLE", f"Production State not JSON: {exc}") from exc
    if not isinstance(state, dict):
        raise _fail("STATE_UNREADABLE", "Production State is not a JSON object")
    try:
        cfg = json.loads(col.files[core.DEFAULT_CONFIG.as_posix()].decode("utf-8"))
    except (KeyError, UnicodeDecodeError, ValueError) as exc:
        raise _fail("CONFIG_UNREADABLE", f"implementation config not JSON: {exc}") from exc
    if agent.validate_agent_state(root, cfg, state):
        raise _fail("STATE_INVALID", "Production State fails strict validation")
    _eligibility(state)
    profile = _load_profile(col, state)
    if state_abs.resolve() != _canonical_state_path(root, cfg, profile):
        raise _fail("STATE_NOT_CANONICAL", "Production State path is not canonical authoritative State")
    # Validate roots are repo-local (no traversal/absolute escape) before walking.
    try:
        core.repo_local_path(root, profile["paths"]["source_root"], "paths.source_root")
        core.repo_local_path(root, profile["paths"]["survey_root"], "paths.survey_root")
    except (KeyError, TypeError, ValueError) as exc:
        raise _fail("PROFILE_ROOT_INVALID", f"profile roots invalid: {exc}") from exc
    return state, cfg, profile


def _final_full_receipt_recheck(col: _Collector, root: Path,
                                result: dict[str, Any], label: str) -> None:
    """Re-run ACTUAL full receipt/current-tool predicate (ancestry/dirty/
    untracked/closure/contract/replay), not contract-only (C3).

    Uses pinned receipt/State refs from the proposal basis; re-pins for
    stability, re-runs route's full `validate_receipt` (no pending bypass),
    then reverifies pinned stability. Caller rechecks tree/snapshots after.
    """
    route = result.get("route")
    basis = (result.get("proposal") or {}).get("basis") or {}
    receipt_rel = (basis.get("generated_receipt_ref") or {}).get("path", "")
    state_rel = (basis.get("state_ref") or {}).get("path", "")
    if not receipt_rel or not state_rel:
        raise _fail("RECHECK_SHAPE", f"{label} missing receipt/State refs for final recheck")
    receipt_abs = col.safe(receipt_rel, f"{label} final receipt")
    state_abs = col.safe(state_rel, f"{label} final State")
    # True repeat: peek actual kind; editorial uses generator_route + H validator,
    # never ordinary Weekly/Longform after activation. No ordinary receipt after activation.
    try:
        _peek = json.loads(col.files[col.rel(receipt_abs)].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("RECEIPT_RECHECK_FAILED", f"{label} final receipt not JSON: {exc}") from exc
    _peek_kind = _peek.get("kind") if isinstance(_peek, dict) else None
    try:
        if _peek_kind == "VERSIONED_RENEWAL_SOURCE_V1":
            _gen = _peek.get("generator_route")
            if _gen not in ("WEEKLY_GENERATED_V2", "LONGFORM_GENERATED_V1"):
                raise _fail("RECHECK_ROUTE", f"{label} renewal generator_route invalid: {_gen!r}")
            from scripts import survey_versioned_renewal_v2 as _renewal_high_recheck
            try:
                _verdict = _renewal_high_recheck.validate_renewal_receipt(
                    root, col.rel(receipt_abs))
            except ValueError as exc:
                if isinstance(exc, ProposalError):
                    raise
                raise _fail("RECEIPT_RECHECK_FAILED", f"{label} renewal receipt recheck failed: {exc}") from exc
            _r = _verdict.get("receipt") if isinstance(_verdict, dict) else None
            if not isinstance(_r, dict) or _r.get("kind") != "VERSIONED_RENEWAL_SOURCE_V1":
                raise _fail("RECEIPT_RECHECK_FAILED", f"{label} renewal recheck kind mismatch")
            if _r.get("generator_route") != _gen:
                raise _fail("RECEIPT_RECHECK_FAILED", f"{label} renewal recheck generator mismatch")
        elif _peek_kind == "EDITORIAL_PUBLICATION_SOURCE_V1":
            _gen = _peek.get("generator_route")
            if _gen not in ("WEEKLY_GENERATED_V2", "LONGFORM_GENERATED_V1"):
                raise _fail("RECHECK_ROUTE", f"{label} editorial generator_route invalid: {_gen!r}")
            # H requires repo-relative refs; col carries absolute safe pins.
            _edpub.validate_editorial_receipt(root, col.rel(receipt_abs), col.rel(state_abs))
        elif route == LONGFORM_ROUTE:
            # Ordinary receipt after activation is refused: if State is versioned active, do not run old validator.
            _st_for_check = None
            try:
                _st_for_check = json.loads(col.files[col.rel(state_abs)].decode("utf-8"))
            except Exception:
                pass
            if isinstance(_st_for_check, dict) and _has_pointer(_st_for_check):
                # When pointer present, ordinary recheck would be ordinary-after-activation; fail closed unless old initial.
                # Peek if active selection is VERSIONED_ACTIVE via strict helper (propagate errors).
                _sel_check = _versioned_active_selection(root, json.loads(col.files[col.rel(col.safe(core.DEFAULT_CONFIG.as_posix(), 'config'))].decode("utf-8")) if core.DEFAULT_CONFIG.as_posix() in col.files else {}, _st_for_check)
                if _sel_check is not None:
                    raise _fail("RECEIPT_AFTER_ACTIVATION", f"{label} ordinary receipt must not run after versioned activation")
            longform_generated.validate_receipt(root, receipt_abs, state_abs)
        elif route == WEEKLY_ROUTE:
            _st_for_check = None
            try:
                _st_for_check = json.loads(col.files[col.rel(state_abs)].decode("utf-8"))
            except Exception:
                pass
            if isinstance(_st_for_check, dict) and _has_pointer(_st_for_check):
                try:
                    _cfg_for_check = json.loads(col.files[col.rel(col.safe(core.DEFAULT_CONFIG.as_posix(), 'config'))].decode("utf-8"))
                except Exception:
                    _cfg_for_check = {}
                _sel_check = _versioned_active_selection(root, _cfg_for_check, _st_for_check)
                if _sel_check is not None:
                    raise _fail("RECEIPT_AFTER_ACTIVATION", f"{label} ordinary receipt must not run after versioned activation")
            weekly.validate_receipt(root, receipt_abs, state_abs)
        else:
            raise _fail("RECHECK_ROUTE", f"{label} unknown route for final recheck: {route}")
    except ValueError as exc:
        # _fail already typed; preserve it, else wrap.
        if isinstance(exc, ProposalError):
            raise
        raise _fail("RECEIPT_RECHECK_FAILED", f"{label} final receipt predicate failed: {exc}") from exc
    col.reverify()


def _pin_proposal_layout(col: _Collector, root: Path,
                         state_path_value: str | Path,
                         proposal_path_value: str | Path) -> dict[str, Any]:
    # Narrow layout pins + strict current guard BEFORE any broad walk.
    # No caller-supplied profile; actual _validated_state_profile_for_tree runs
    # inside. Grants no readiness. Returns named data bundle for callers.
    cfg_abs = col.safe(core.DEFAULT_CONFIG.as_posix(), "implementation config")
    try:
        cfg = json.loads(col.files[col.rel(cfg_abs)].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("CONFIG_UNREADABLE", f"implementation config not JSON: {exc}") from exc
    proposal_file = col.safe(proposal_path_value, "editorial correction proposal")
    if Path(proposal_file).name != "proposal.json":
        raise _fail("PROPOSAL_FILENAME", "proposal file must be named proposal.json")
    try:
        proposal = json.loads(col.files[col.rel(proposal_file)].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("PROPOSAL_UNREADABLE", f"proposal file not JSON: {exc}") from exc
    schema_gate.validate_instance(proposal, root / PROPOSAL_SCHEMA,
                                  label="editorial correction proposal")
    proposal_id = proposal.get("proposal_id")
    _check_proposal_id(proposal_id)
    # Strict State/Profile authority BEFORE deriving canonical dir/tree.
    state, cfg_validated, profile = _validated_state_profile_for_tree(col, root, state_path_value)
    # Use validated cfg (same pinned bytes; _validated reloads from pins).
    cfg = cfg_validated
    try:
        expected_dir = (Path(profile["paths"]["source_root"]) / "publication" / "v2" /
                        "editorial-corrections" / proposal_id).as_posix()
    except (KeyError, TypeError) as exc:
        raise _fail("PROPOSAL_LAYOUT", f"cannot derive canonical proposal dir: {exc}") from exc
    proposal_dir = proposal_file.parent
    try:
        observed_dir_rel = proposal_dir.resolve().relative_to(col.root).as_posix()
    except ValueError:
        raise _fail("PROPOSAL_LAYOUT", "proposal file outside repository") from None
    if observed_dir_rel != expected_dir:
        raise _fail("PROPOSAL_LAYOUT", f"proposal file outside canonical dir {expected_dir}: {observed_dir_rel}")
    for name in PROPOSAL_FILES:
        candidate = proposal_dir / name
        try:
            col.safe(candidate.relative_to(col.root).as_posix()
                     if candidate.is_absolute() and str(candidate).startswith(str(col.root))
                     else (observed_dir_rel + "/" + name), f"proposal directory entry {name}")
        except ProposalError as exc:
            raise _fail("PROPOSAL_LAYOUT", f"proposal directory entry invalid {name}: {exc}") from exc
    staged_authored = col.safe(observed_dir_rel + "/authoring-input.json", "staged authoring input")
    staged_reader = col.safe(observed_dir_rel + "/reader-surface-input-v2.json", "staged proposed reader")
    supplied_proposed = proposal.get("proposed") or {}
    if not isinstance(supplied_proposed.get("change_description"), str) or \
            not supplied_proposed["change_description"].strip():
        raise _fail("CHANGE_DESCRIPTION_EMPTY", "supplied change_description must be nonempty")
    if supplied_proposed.get("authoring_input_ref", {}).get("path") != \
            (expected_dir + "/authoring-input.json").replace("//", "/"):
        raise _fail("PROPOSED_AUTHORING_PATH", "supplied authoring ref path not canonical proposal input")
    if core.sha256_bytes(col.files[col.rel(staged_authored)]) != \
            supplied_proposed.get("authoring_input_ref", {}).get("sha256", ""):
        raise _fail("PROPOSED_AUTHORING_MISMATCH", "staged authoring bytes differ from proposal ref")
    if supplied_proposed.get("proposed_reader_ref", {}).get("path") != \
            (expected_dir + "/reader-surface-input-v2.json").replace("//", "/"):
        raise _fail("PROPOSED_READER_PATH", "supplied proposed reader ref path not canonical")
    tree_entry = _tree_map(root, Path(profile["paths"]["source_root"]),
                           Path(profile["paths"]["survey_root"]))
    return {"proposal": proposal, "proposal_id": proposal_id,
            "expected_dir": expected_dir, "observed_dir_rel": observed_dir_rel,
            "staged_authored": staged_authored, "staged_reader": staged_reader,
            "tree_entry": tree_entry, "state": state, "cfg": cfg, "profile": profile}


def _compare_supplied_to_rederived(supplied: dict[str, Any], rederived: dict[str, Any],
                                   staged_reader_bytes: bytes,
                                   proposed_canonical: bytes) -> None:
    # Shared ALL-field comparison (P1 COPY plan has retained_dest only; P2R
    # manifest extra retained_sha256/retained_byte_count NOT compared here).
    # Full P2R validation establishes the extra manifest-field relation.
    for key in ("schema_version", "proposal_id", "issue_id", "research_profile",
                "publication_profile", "route", "status"):
        if rederived.get(key) != supplied.get(key):
            raise _fail("HEADER_MISMATCH", f"rederived {key} differs from supplied proposal")
    if rederived["basis"] != supplied["basis"]:
        raise _fail("BASIS_MISMATCH", "rederived basis differs from supplied proposal")
    supplied_proposed = supplied.get("proposed") or {}
    if rederived["proposed"]["authoring_input_ref"] != supplied_proposed.get("authoring_input_ref"):
        raise _fail("PROPOSED_AUTHORING_MISMATCH", "rederived authoring ref differs from supplied")
    if rederived["proposed"]["proposed_reader_ref"] != supplied_proposed.get("proposed_reader_ref"):
        raise _fail("PROPOSED_READER_MISMATCH", "rederived proposed reader ref differs from supplied")
    if rederived["proposed"]["proposed_reader_canonical_sha256"] != \
            supplied_proposed.get("proposed_reader_canonical_sha256"):
        raise _fail("PROPOSED_DIGEST_MISMATCH", "rederived canonical digest differs from supplied")
    if rederived["proposed"]["change_description"] != supplied_proposed.get("change_description"):
        raise _fail("CHANGE_DESCRIPTION_MISMATCH", "rederived description differs from supplied")
    if rederived["proposed"]["proposed_reader_ref"]["sha256"] != \
            rederived["proposed"]["proposed_reader_canonical_sha256"]:
        raise _fail("PROPOSED_REF_DIGEST_MISMATCH", "planned reader ref sha differs from canonical sha")
    if rederived["retention_plan"] != supplied["retention_plan"]:
        raise _fail("RETENTION_MISMATCH", "rederived retention plan differs from supplied proposal")
    if staged_reader_bytes != proposed_canonical:
        raise _fail("PROPOSED_BYTES_MISMATCH", "staged proposed reader differs from rederived canonical bytes")


def prepare_proposal(root: str | Path, state_path: str | Path,
                     authoring_path: str | Path, proposal_id: str,
                     change_description: str | None = None) -> dict[str, Any]:
    """Read-only before validation plus real proposed derivation (in memory).

    The authoring file must already be staged at the canonical
    ``<source_root>/publication/v2/editorial-corrections/<proposal_id>/authoring-input.json``
    BEFORE calling (fixtures/operator prepare it outside P1; P1 writes nothing).
    The planned proposed-reader ref is prospective (file need not exist yet).
    Author-supplied ``change_description`` (nonempty) is preserved as descriptive
    input; when omitted a generated placeholder is used.
    """
    root_path = Path(root).resolve()
    col = _Collector(root_path)
    # Strict State/Profile authority BEFORE any broad tree walk (C4); preview untrusted.
    _, _, profile_validated = _validated_state_profile_for_tree(col, root_path, state_path)
    tree_entry = _tree_map(root_path, Path(profile_validated["paths"]["source_root"]),
                            Path(profile_validated["paths"]["survey_root"]))
    result = _pipeline(col, root_path, Path(state_path), authoring_path, proposal_id, tree_entry,
                       change_description)
    schema_gate.validate_instance(result["proposal"], root_path / PROPOSAL_SCHEMA,
                                  label="editorial correction proposal")
    # Final full receipt/control recheck AFTER schema (late-prepare seam must refuse).
    _final_full_receipt_recheck(col, root_path, result, "prepare")
    # Final known snapshot recheck after recheck (tree + stability).
    col.reverify()
    profile_final = _load_profile(col, json.loads(
        col.files[col.rel(col.safe(state_path, "Production State"))].decode("utf-8")))
    if _tree_map(root_path, Path(profile_final["paths"]["source_root"]),
                 Path(profile_final["paths"]["survey_root"])) != tree_entry:
        raise _fail("TREE_MOVED", "edition tree changed after final receipt recheck (prepare)")
    return result


def _validate_scope(col: _Collector, root: Path, scope_review_value: str | Path,
                    proposal: dict[str, Any], state: dict[str, Any],
                    profile: dict[str, Any]) -> str:
    raw_path = col.safe(scope_review_value, "scope review record")
    captured = raw_path.read_bytes()
    try:
        raw = json.loads(captured.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("SCOPE_UNREADABLE", f"scope review bytes are not JSON: {exc}") from exc
    if not isinstance(raw, dict):
        raise _fail("SCOPE_UNREADABLE", "scope review is not a JSON object")
    # After binding is the persisted proposed_reader_ref (path+sha); its sha must
    # equal the persisted canonical sha (enforced by validate_proposal equality).
    proposed_block = proposal.get("proposed") or {}
    reader_ref = proposed_block.get("proposed_reader_ref") or {}
    after_ref = {"path": reader_ref.get("path", ""), "sha256": reader_ref.get("sha256", "")}
    if not isinstance(after_ref["path"], str) or not after_ref["path"] or \
            not isinstance(after_ref["sha256"], str) or len(after_ref["sha256"]) != 64:
        raise _fail("SCOPE_AFTER_SHAPE", "proposal lacks exact proposed_reader_ref for scope binding")
    try:
        authority = surface_gate.load_and_validate_reader_surface_semantic_review(
            root, raw_path, expected_issue_id=state.get("issue_id"),
            expected_publication_profile=profile.get("publication_profile"),
            expected_surface_path=after_ref["path"],
            expected_surface_sha256=after_ref["sha256"], require_pass=True)
    except ValueError as exc:
        raise _fail("SCOPE_ORDINARY_INVALID", str(exc)) from exc
    if raw_path.read_bytes() != captured:
        raise _fail("SCOPE_BYTES_SWITCHED", "scope review file changed around loader call")
    if core.sha256_object({k: v for k, v in raw.items() if k != "review_sha256"}) != raw.get("review_sha256"):
        raise _fail("SCOPE_DIGEST_MISMATCH", "scope review object digest does not bind captured JSON")
    if authority.get("review_sha256") != raw.get("review_sha256"):
        raise _fail("SCOPE_DIGEST_MISMATCH", "loader digest does not bind captured review bytes")
    block = raw.get("editorial_correction_scope")
    if block is None:
        return RESULT_REQUIRED
    if not isinstance(block, dict) or block.get("version") != SCOPE_VERSION:
        raise _fail("SCOPE_BLOCK_SHAPE", "scope block version invalid")
    if block.get("decision") != "WITHIN_APPROVED_AUTHORITY":
        raise _fail("SCOPE_NOT_WITHIN_AUTHORITY",
                    f"scope decision cannot bind a correction: {block.get('decision')}")
    if block.get("before_reader_input") != proposal["basis"]["active_reader_input_ref"]:
        raise _fail("SCOPE_WRONG_BEFORE", "scope block before-reader does not match proposal basis")
    after_binding = {"path": after_ref["path"], "sha256": after_ref["sha256"]}
    if authority.get("surface_path") != after_binding["path"] or \
            authority.get("surface_sha256") != after_binding["sha256"]:
        raise _fail("SCOPE_WRONG_AFTER", "scope review does not target the proposed reader")
    if block.get("preserved_upstream_sha256") != proposal["basis"]["preserved_upstream_digest"]:
        raise _fail("SCOPE_STALE_UPSTREAM", "scope block upstream digest does not match proposal")
    if not isinstance(block.get("change_summary"), str) or not block["change_summary"].strip():
        raise _fail("SCOPE_BLOCK_SHAPE", "scope block change_summary empty")
    if not isinstance(block.get("evidence_locations"), list) or \
            not all(isinstance(item, str) and item.strip() for item in block["evidence_locations"]):
        raise _fail("SCOPE_BLOCK_SHAPE", "scope block evidence_locations empty")
    scope_checks = [c for c in authority.get("checks", []) if c.get("check_id") == SCOPE_CHECK_ID]
    if not scope_checks or any(c.get("status") != "PASS" for c in scope_checks):
        raise _fail("SCOPE_CHECK_NOT_PASS", "substantive scope check missing or not PASS")
    for check in scope_checks:
        if not check.get("detail", "").strip() or not check.get("evidence_locations"):
            raise _fail("SCOPE_CHECK_NOT_PASS", "scope check lacks substantive detail/evidence")
    return RESULT_BOUND


def validate_proposal(root: str | Path, state_path: str | Path, proposal_path: str | Path,
                      scope_review_path: str | Path | None = None) -> dict[str, Any]:
    """Re-derive from named FILE bytes; return typed result plus input hashes.

    Compares ALL derived identity/ref/digest fields (top-level, basis,
    authoring PATH+sha, proposed reader PATH+sha/canonical sha, retention);
    author-supplied ``change_description`` need only be nonempty (not equal to
    a generated placeholder). Returns the supplied proposal UNCHANGED
    (schema-valid) plus separate measured binding data; never repairs claims.
    """
    root_path = Path(root).resolve()
    col = _Collector(root_path)
    # Fixed layout pins + strict authority BEFORE broad walk (no trusted profile arg).
    layout = _pin_proposal_layout(col, root_path, state_path, proposal_path)
    proposal = layout["proposal"]
    proposal_id = layout["proposal_id"]
    expected_dir = layout["expected_dir"]
    observed_dir_rel = layout["observed_dir_rel"]
    staged_authored = layout["staged_authored"]
    staged_reader = layout["staged_reader"]
    tree_entry = layout["tree_entry"]
    supplied_proposed = (proposal.get("proposed") or {})
    # Rederive with supplied change_description so description equality is by construction;
    # all other fields must match exactly (no silent repair).
    result = _pipeline(col, root_path, Path(state_path), staged_authored, proposal_id, tree_entry,
                       supplied_proposed.get("change_description"))
    rederived = result["proposal"]
    _compare_supplied_to_rederived(proposal, rederived,
                                   staged_reader.read_bytes(),
                                   result["proposed_canonical"])
    # Load State/Profile for scope binding (from pinned bytes, no second-read switch).
    state_abs2 = col.safe(state_path, "Production State")
    try:
        state = json.loads(col.files[col.rel(state_abs2)].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise _fail("STATE_UNREADABLE", f"Production State not JSON: {exc}") from exc
    profile = _load_profile(col, state)
    if scope_review_path is None:
        outcome = RESULT_REQUIRED
    else:
        outcome = _validate_scope(col, root_path, scope_review_path, proposal, state, profile)
    # Final full receipt/control recheck AFTER scope/schema (C3, not contract-only).
    _final_full_receipt_recheck(col, root_path, result, "validate")
    # Final known snapshot recheck afterward (stability + validated tree).
    col.reverify()
    profile_final = _load_profile(col, json.loads(
        col.files[col.rel(col.safe(state_path, "Production State"))].decode("utf-8")))
    if _tree_map(root_path, Path(profile_final["paths"]["source_root"]),
                 Path(profile_final["paths"]["survey_root"])) != tree_entry:
        raise _fail("TREE_MOVED", "edition tree changed after final receipt recheck (validate)")
    # Return supplied proposal UNCHANGED (schema-valid) plus measured binding data.
    return {"result": outcome,
            "input_hashes": {rel: core.sha256_bytes(data) for rel, data in col.files.items()},
            "proposal": proposal,
            "measured": {"before_graph_digest": result["proposal"]["basis"]["before_graph_digest"],
                         "preserved_upstream_digest": result["proposal"]["basis"]["preserved_upstream_digest"],
                         "proposed_reader_sha256": core.sha256_bytes(result["proposed_canonical"]),
                         "graph_nodes": len(result["graph"]["nodes"]),
                         "graph_edges": len(result["graph"]["edges"])}}
