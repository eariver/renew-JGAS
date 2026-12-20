#!/usr/bin/env python3
"""Deterministic stage-contract validation for the compact agent-first hot path.

This module validates the exact artifacts ChatGPT intends to adopt at the next
local lifecycle transition. It deliberately does not create Action Specs,
Handoffs, Action Results, or Validation Attestations. The output is one small
PASS report referenced by the Stage Checkpoint's CORE_STAGE_CONTRACT review.

Post-W33/SP001 redesign note: DRAFT_COMPLETE now validates an explicitly
reader-facing manuscript plus deterministic, semantic/editorial, and exact-PDF
visual authority before VALIDATED_DRAFT. Shared Core does not author that prose.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import stat as _stat
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from scripts import survey_agent_control_v2 as agent
from scripts import survey_agent_tool_v2 as runtime_tool
from scripts import survey_architecture_v2 as architecture
from scripts import survey_architecture_v2_base as _arch_base
from scripts import survey_completeness_v2 as completeness
from scripts import survey_draft_profile_v2 as draft_profile
from scripts import survey_drafting_v2 as drafting
from scripts import survey_evidence_v2 as evidence
from scripts import survey_production_v2 as core
from scripts import survey_research_authority_v2 as low
from scripts import survey_publication_v2 as publication
from scripts import survey_quality_v2 as quality
from scripts import survey_reader_publication_v2 as reader
from scripts import survey_reader_surface_gate_v2 as surface_gate
from scripts import survey_review_attention_v2 as review_attention
from scripts import survey_schema_v2 as schema_gate
from scripts import survey_screening_v2 as screening

from scripts import survey_publication_set_v2 as _setmod  # type: ignore


def _has_pointer(state: dict[str, Any]) -> bool:
    return isinstance(state, dict) and state.get("publication_revalidation_provenance") is not None


def _require_selection(root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> dict[str, Any] | None:
    """Strict frozen L selection. Genuine no-pointer returns None without validation artifacts.

    Invalid/malformed pointer (even {}) fail-closed via L, never safe fallback.
    """
    if isinstance(state, dict) and state.get("publication_revalidation_provenance") is None:
        return None
    # Propagate L errors; invalid pointer never falls back to canonical.
    sel = _setmod.resolve_publication_selection(root, cfg, state)
    if not isinstance(sel, dict):
        raise StageValidationError("selection shape invalid")
    return sel


def _is_versioned_active(sel: dict[str, Any] | None) -> bool:
    return isinstance(sel, dict) and sel.get("mode") == "VERSIONED_ACTIVE"


def _selected_renewal_proof(
    root: Path, cfg: dict[str, Any], state: dict[str, Any]
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """Derive the expected renewal proof (+ receipt) from the sole State-selected
    set. Normal active consumers derive proof from the State-selected seal and
    demand equality with Candidate/QA/Gate bindings; a self-validating inert
    Candidate is never live selection. Returns (None, None) when the State does
    not select a renewal seal (ordinary editorial/canonical path unchanged)."""
    sel = _require_selection(root, cfg, state)
    if sel is None or not _is_versioned_active(sel):
        return None, None
    set_ref = sel.get("active_set_ref") or sel.get("set_ref")
    if not isinstance(set_ref, dict):
        raise StageValidationError("VERSIONED_ACTIVE without set_ref")
    seal_path = root / str(set_ref["path"])
    try:
        seal = core.load_json(seal_path)
    except (OSError, ValueError) as exc:
        raise StageValidationError(f"State-selected seal unreadable: {exc}") from exc
    if not isinstance(seal, dict) or seal.get("kind") != "VERSIONED_RENEWAL_SET_V1":
        return None, None
    proof_ref = seal.get("renewal_proof_ref")
    receipt_ref = seal.get("source_receipt_ref")
    for name, ref in (("proof", proof_ref), ("receipt", receipt_ref)):
        if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
            raise StageValidationError(f"State-selected seal {name} ref invalid")
        live = root / str(ref["path"])
        try:
            if core.sha256_file(live) != ref["sha256"]:
                raise StageValidationError(f"State-selected seal {name} bytes changed")
        except OSError as exc:
            raise StageValidationError(f"State-selected seal {name} unreadable: {exc}") from exc
    return ({"path": str(proof_ref["path"]), "sha256": str(proof_ref["sha256"])},
            {"path": str(receipt_ref["path"]), "sha256": str(receipt_ref["sha256"])})


def _l_stage_path(root: Path, cfg: dict[str, Any], state: dict[str, Any], profile: dict[str, Any], name: str, template: str) -> Path:
    """Single L stage resolver (thin adapter, preserves Path return).

    Delegates central decisions to L `resolve_stage_artifact_path`. All new modules
    now required (no NEEDS_L/getattr fallback). Invalid pointer fail-closed via L.
    """
    # No broad swallow: L validates shape/hash/path/branch/anchor; invalid never falls back.
    return Path(_setmod.resolve_stage_artifact_path(root, cfg, state, profile, name, template))


def _require_active_candidate_binding(
    root: Path, cfg: dict[str, Any], state: dict[str, Any], candidate_path: Path
) -> None:
    """When VERSIONED_ACTIVE, require exact State-bound active Candidate.

    Uses frozen L stage resolver; refuses on drift/ambiguity. Canonical mode: no-op.
    No swallowed pointer errors.
    """
    sel = _require_selection(root, cfg, state)
    if sel is None or not _is_versioned_active(sel):
        return
    # Recompute all active refs typed via L; no trusting failed load.
    try:
        expected = Path(_setmod.resolve_publication_artifact_path(root, cfg, state, "publication-candidate"))
    except Exception as exc:
        raise StageValidationError(f"active Candidate resolution failed: {exc}") from exc
    try:
        if candidate_path.resolve() != expected.resolve():
            raise StageValidationError(
                f"stale canonical Candidate in VERSIONED_ACTIVE mode: "
                f"{_rel(root, candidate_path)} != {_rel(root, expected)}"
            )
    except OSError as exc:
        raise StageValidationError(f"active Candidate path comparison failed: {exc}") from exc
    cand_ref = sel.get("candidate_ref")
    if isinstance(cand_ref, dict) and set(cand_ref) == {"path", "sha256"}:
        if _rel(root, expected) != cand_ref["path"] or core.sha256_file(expected) != cand_ref["sha256"]:
            raise StageValidationError("active Candidate bytes drift from selection pin")

LOCAL_STAGES = {
    "ISSUE_INITIALIZED",
    "DISCOVERY_COLLECTED",
    "CANDIDATES_NORMALIZED",
    "EVIDENCE_REVIEWED",
    "SELECTION_COMPLETE",
    "ARCHITECTURE_ESTABLISHED",
    "DRAFT_COMPLETE",
    "VALIDATED_DRAFT",
    "RELEASE_CANDIDATE",
}

REQUIRED_CURRENT = {
    "ISSUE_INITIALIZED": {"discovery-acceptance"},
    "DISCOVERY_COLLECTED": {"screening-acceptance"},
    "CANDIDATES_NORMALIZED": {
        "evidence-acceptance",
        "edition-views-acceptance",
        "materiality-ledger",
        "profile-completeness",
    },
    "EVIDENCE_REVIEWED": {"candidate-matrix", "candidate-selection"},
    "SELECTION_COMPLETE": {
        "issue-architecture",
        "architecture-review-summary",
        "architecture-review-attention",
    },
    "ARCHITECTURE_ESTABLISHED": {"synthesis-input", "synthesis-result"},
    "DRAFT_COMPLETE": {
        "reader-manuscript",
        "validated-source",
        "publication-pdf",
        "quality-regression-bundle",
        "semantic-review",
        "visual-review",
        "reader-surface-gate",
    },
    "VALIDATED_DRAFT": {"publication-candidate"},
    "RELEASE_CANDIDATE": {"freeze-record", "release-manifest", "visual-review-record"},
}


class StageValidationError(ValueError):
    pass


# DM022 B-side: REQUIRED_CURRENT names unchanged, VALUES become R4 refs
# post-adoption. CANDIDATES_NORMALIZED current is the 4 R refs when the State
# triplet is the typed PREARCH record. Pure historical validation of retained
# bytes MUST NOT require guard absence (detached proof rule); the mutating
# validation path requires READY at entry + before publish.
DM022_PREARCH_CHECKPOINTS = ("evidence", "materiality", "completeness")
DM022_PREARCH_KIND = "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1"


def _dm022_pinned_family(repo_root: Path, state: dict[str, Any]) -> str:
    """Strict pinned-record family (no triplet heuristic, no fallback).

    Healthy LEGACY same-triplet states return LEGACY. Malformed records raise
    (fail closed, never fall back to the other branch after an exception).
    """
    prov = state.get("checkpoint_provenance", {})
    if not isinstance(prov, dict):
        return "LEGACY"
    ev = prov.get("evidence")
    if not isinstance(ev, dict) or set(ev) != {"path", "sha256"}:
        return "LEGACY"
    fam = low.load_typed_checkpoint_record(repo_root, repo_root / str(ev["path"]))
    if isinstance(fam, dict):
        return str(fam.get("family", "LEGACY"))
    return "LEGACY"


def _dm022_require_ready(repo_root: Path, state_path: Path) -> None:
    low.require_research_operation_ready(repo_root, state_path)


def _dm022_verify_current_r4(
    repo_root: Path, cfg: dict[str, Any], state: dict[str, Any], values: dict[str, Path]
) -> None:
    """Verify CANDIDATES_NORMALIZED current values are R4 refs when PREARCH.

    Strict pinned-record family decides the branch (no triplet heuristic).
    """
    if _dm022_pinned_family(repo_root, state) != "PREARCH":
        return
    if state.get("lifecycle_state") != "CANDIDATES_NORMALIZED":
        return
    from scripts import survey_agent_control_v2 as agent
    four = agent.resolve_active_research_four_refs(repo_root, cfg, state)
    refs = four.get("artifact_refs")
    if not isinstance(refs, dict) or set(refs) != {"evidence-acceptance", "edition-views-acceptance", "materiality-ledger", "profile-completeness"}:
        raise StageValidationError("PREARCH artifact_refs must be exactly the 4 NamedRefs")
    expected = {
        "evidence-acceptance": repo_root / str(refs["evidence-acceptance"]["path"]),
        "edition-views-acceptance": repo_root / str(refs["edition-views-acceptance"]["path"]),
        "materiality-ledger": repo_root / str(refs["materiality-ledger"]["path"]),
        "profile-completeness": repo_root / str(refs["profile-completeness"]["path"]),
    }
    for key, active_path in expected.items():
        supplied = values.get(key)
        if supplied is None:
            raise StageValidationError(f"PREARCH current stage missing R4 ref: {key}")
        try:
            if supplied.resolve() != active_path.resolve() or core.sha256_file(supplied) != core.sha256_file(active_path):
                raise StageValidationError(f"PREARCH current {key} does not bind active R4 bytes (stale canonical refuse)")
        except OSError as exc:
            raise StageValidationError(f"PREARCH current {key} unreadable: {exc}") from exc


def _rel(repo_root: Path, path: Path) -> str:
    root = repo_root.resolve()
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(root)).replace("\\", "/")
    except ValueError as exc:
        raise StageValidationError(f"stage artifact must be repository-local: {path}") from exc


def _safe_file(repo_root: Path, path: Path, label: str) -> Path:
    rel = _rel(repo_root, path)
    resolved = core.repo_local_path(repo_root, rel, label)
    if resolved.is_symlink() or not resolved.is_file():
        raise StageValidationError(f"{label} missing or unsafe: {rel}")
    return resolved


def _authority(repo_root: Path, name: str, path: Path) -> dict[str, str]:
    file = _safe_file(repo_root, path, name)
    return {"name": name, "path": _rel(repo_root, file), "sha256": core.sha256_file(file)}


def _authority_ref_path(repo_root: Path, ref: dict[str, Any], label: str) -> Path:
    if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
        raise StageValidationError(f"{label} authority fields invalid")
    path = core.repo_local_path(repo_root, ref["path"], label)
    if path.is_symlink() or not path.is_file() or core.sha256_file(path) != ref["sha256"]:
        raise StageValidationError(f"{label} authority drift")
    return path


def _profile(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> tuple[Path, dict[str, Any]]:
    path = _authority_ref_path(repo_root, state["profile"], "Production Profile")
    payload = core.load_json(path)
    errors = core.validate_profile(payload, cfg)
    if errors:
        raise StageValidationError("Production Profile invalid under current contract: " + "; ".join(errors))
    if payload.get("issue_id") != state.get("issue_id"):
        raise StageValidationError("Production Profile/State issue identity mismatch")
    return path, payload


def _publication_approval_artifacts(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> dict[str, Path]:
    """Resolve the typed approval also stored in checkpoint provenance.

    This is Human authority, not a Stage Checkpoint. Bind its approved Candidate
    into the same artifact map so a different prior Candidate cannot replace it.
    """
    human = state.get("human_gate_provenance", {}).get("publication_preview")
    checkpoint = state.get("checkpoint_provenance", {}).get("publication_preview")
    if state.get("human_gates", {}).get("publication_preview") != "approved":
        if human is not None or checkpoint is not None or state.get("lifecycle_state") in {"RELEASE_CANDIDATE", "FROZEN", "RELEASED"}:
            raise StageValidationError("publication transition requires approved Human Preview authority")
        return {}
    if human is None or human != checkpoint or state.get("machine_checkpoints", {}).get("publication_preview") != "passed":
        raise StageValidationError("Human Preview and checkpoint approval authorities disagree")
    _, _, source_root = agent._profile_and_source(repo_root, cfg, state)
    approval_path = _authority_ref_path(repo_root, human, "Publication Preview Approval")
    canonical = source_root / cfg["state_authority"]["publication_preview_approval_path"]
    if human["path"] != _rel(repo_root, canonical):
        raise StageValidationError("Publication Preview approval path is not canonical")
    approval = publication.validate_preview_approval(repo_root, approval_path, issue_id=state["issue_id"])
    candidate_path = _authority_ref_path(repo_root, {
        "path": approval["publication_candidate_path"],
        "sha256": approval["publication_candidate_sha256"],
    }, "approved Publication Candidate")
    candidate = core.load_json(candidate_path)  # recursively validated by approval
    if candidate["publication_profile"] != state["publication_profile"]:
        raise StageValidationError("approved Candidate publication Profile mismatch")
    manuscript = core.load_json(core.repo_local_path(repo_root, candidate["reader_manuscript"]["path"], "approved Reader Manuscript"))
    if manuscript["research_profile"] != state["research_profile"]:
        raise StageValidationError("approved Candidate research Profile mismatch")
    # Group C active-aware (contract §8): in VERSIONED_ACTIVE the approved
    # Candidate must equal the exact State-bound active Candidate. Canonical
    # approval output path stays stable; only the Candidate ref projects.
    _require_active_candidate_binding(repo_root, cfg, state, candidate_path)
    return {"publication-candidate": candidate_path}


def _prior_artifacts(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> dict[str, Path]:
    # DM022: prior lineage gains the same PREARCH wrapper (3 entries -> 1
    # file). Unknown fails closed until updated; historical/diagnostic reads
    # never require guard absence. Strict pinned-record family decides the
    # branch (no triplet heuristic).
    if _dm022_pinned_family(repo_root, state) == "PREARCH":
        _prov = state.get("checkpoint_provenance", {})
        _paths = {( _prov.get(n) or {}).get("path") for n in DM022_PREARCH_CHECKPOINTS}
        if len(_paths) != 1 or None in _paths:
            raise StageValidationError("PREARCH prior lineage mismatch: evidence/materiality/completeness must share one record")
    result = _publication_approval_artifacts(repo_root, cfg, state)
    seen_checkpoint_paths: set[str] = set()
    revalidation, revalidation_errors = agent.resolve_active_publication_revalidation(repo_root, cfg, state)
    if revalidation_errors:
        raise StageValidationError("active publication revalidation invalid: " + "; ".join(revalidation_errors))
    superseded: dict[tuple[str, str], str] = {}
    bound_prior: str | None = None
    if revalidation is not None:
        bound_prior = revalidation["prior_checkpoint"]["path"]
        superseded = {
            (row["name"], row["path"]): row["new_sha256"]
            for row in revalidation.get("superseded_artifacts", [])
        }
    for name, ref in state.get("checkpoint_provenance", {}).items():
        if name == "publication_preview":
            # Fully validated above through its own schema and active pointers.
            continue
        if ref is None:
            continue
        path = _authority_ref_path(repo_root, ref, "prior Stage Checkpoint")
        rel = _rel(repo_root, path)
        try:
            fam = low.load_typed_checkpoint_record(repo_root, path)
        except Exception as exc:
            raise StageValidationError(f"prior Stage Checkpoint typed family invalid: {exc}") from exc
        family = fam.get("family") if isinstance(fam, dict) else None
        if family == "PREARCH":
            if name not in DM022_PREARCH_CHECKPOINTS:
                raise StageValidationError(f"DM022_WRONG_FAMILY for {name}: PREARCH refused outside upstream research roles")
            if rel in seen_checkpoint_paths:
                continue
            seen_checkpoint_paths.add(rel)
            try:
                errs = agent._validate_checkpoint_record(
                    repo_root, cfg, state, name, ref, revalidation=None, pending_basis=None
                )
            except Exception as exc:
                raise StageValidationError(f"prior PREARCH checkpoint validation failed: {exc}") from exc
            if errs:
                raise StageValidationError("; ".join(str(item) for item in errs))
            precord = fam.get("record") if isinstance(fam, dict) else None
            if not isinstance(precord, dict):
                raise StageValidationError("prior PREARCH record unreadable")
            for row in precord.get("artifacts", []):
                if not isinstance(row, dict):
                    raise StageValidationError("prior PREARCH artifact row invalid")
                artifact = core.repo_local_path(repo_root, row["path"], f"prior artifact {row['name']}")
                expected = row["sha256"]
                if artifact.is_symlink() or not artifact.is_file() or core.sha256_file(artifact) != expected:
                    raise StageValidationError(f"prior Stage Checkpoint artifact drift: {row['name']}")
                existing = result.get(row["name"])
                if existing is not None and existing.resolve() != artifact.resolve():
                    raise StageValidationError(f"prior Stage Checkpoints disagree on artifact name: {row['name']}")
                result[row["name"]] = artifact
            continue
        if family != "LEGACY":
            raise StageValidationError(f"prior Stage Checkpoint unknown family refused: {family!r}")
        if rel in seen_checkpoint_paths:
            continue
        seen_checkpoint_paths.add(rel)
        record = schema_gate.load_and_validate_json(path, repo_root / agent.CHECKPOINT_SCHEMA, label="prior Stage Checkpoint")
        if record.get("issue_id") != state.get("issue_id"):
            raise StageValidationError("prior Stage Checkpoint issue identity mismatch")
        for row in record.get("artifacts", []):
            artifact = core.repo_local_path(repo_root, row["path"], f"prior artifact {row['name']}")
            expected = row["sha256"]
            if bound_prior is not None and rel == bound_prior:
                expected = superseded.get((row["name"], row["path"]), expected)
            if artifact.is_symlink() or not artifact.is_file() or core.sha256_file(artifact) != expected:
                raise StageValidationError(f"prior Stage Checkpoint artifact drift: {row['name']}")
            existing = result.get(row["name"])
            if existing is not None and existing.resolve() != artifact.resolve():
                raise StageValidationError(f"prior Stage Checkpoints disagree on artifact name: {row['name']}")
            result[row["name"]] = artifact
    # Group C active7 projection (contract §§5/8): canonical checkpoint templates are
    # historical only, never rewritten. When VERSIONED_ACTIVE, validate canonical
    # anchor + historical original rows via L selection canonical7 (not mapped old
    # checkpoint SHA after R1), then overlay active7 paths. Revised originals retain
    # old hash (historical), not old byte-only pass. Downstream candidate must match
    # active exactly. Raw historical inspection remains available separately.
    sel = _require_selection(repo_root, cfg, state)
    if sel is not None and _is_versioned_active(sel):
        set_ref = sel.get("set_ref") or sel.get("active_set_ref")
        if set_ref is None:
            raise StageValidationError("VERSIONED_ACTIVE without set_ref")
        # No swallowed validation: propagate seal errors.
        _setmod.validate_seal(repo_root, core.repo_local_path(repo_root, set_ref["path"], "active publication set"))
        # Validate canonical anchor + historical original rows via L canonical7.
        canonical7 = sel.get("canonical7") or {}
        effective7 = sel.get("effective7") or {}
        if not isinstance(canonical7, dict) or not isinstance(effective7, dict):
            raise StageValidationError("selection canonical7/effective7 shape invalid")
        # Historical original rows were already byte-checked above against checkpoint
        # provenance; cross-check they agree with L canonical7 (not stale R1 mapping).
        for rname, rinfo in canonical7.items():
            if not isinstance(rinfo, dict) or set(rinfo) != {"path", "sha256", "byte_count", "origin"}:
                raise StageValidationError(f"canonical7 row shape invalid: {rname}")
        if set(effective7) != {"reader-manuscript", "validated-source", "publication-pdf", "quality-regression-bundle", "semantic-review", "visual-review", "reader-surface-gate"}:
            raise StageValidationError("effective7 must be exactly 7 publication roles")
        # Overlay active7 paths (recompute typed via L, no trusting failed load).
        for rname in effective7:
            try:
                active_path = Path(_setmod.resolve_publication_artifact_path(repo_root, cfg, state, rname))
            except Exception as exc:
                raise StageValidationError(f"active7 resolution failed for {rname}: {exc}") from exc
            info = effective7[rname]
            if not isinstance(info, dict) or info.get("path") != _rel(repo_root, active_path):
                raise StageValidationError(f"active7 path mismatch for {rname}")
            if core.sha256_file(active_path) != info.get("sha256"):
                raise StageValidationError(f"active7 bytes drift for {rname}")
            result[rname] = active_path
        # Downstream candidate must match active exactly.
        prior_cand = result.get("publication-candidate")
        if prior_cand is not None:
            _require_active_candidate_binding(repo_root, cfg, state, prior_cand)
        else:
            # When VERSIONED_ACTIVE, ensure active candidate is resolvable even if not in prior map.
            try:
                _setmod.resolve_publication_artifact_path(repo_root, cfg, state, "publication-candidate")
            except Exception as exc:
                raise StageValidationError(f"active Candidate unresolvable in VERSIONED_ACTIVE: {exc}") from exc
    return result


def _current_artifacts(repo_root: Path, state: dict[str, Any], values: dict[str, Path]) -> dict[str, Path]:
    lifecycle = state["lifecycle_state"]
    required = REQUIRED_CURRENT.get(lifecycle)
    if required is None:
        raise StageValidationError(f"no compact local stage validator for lifecycle: {lifecycle}")
    missing = sorted(required - set(values))
    if missing:
        raise StageValidationError("current stage artifacts missing: " + ", ".join(missing))
    if lifecycle != "ARCHITECTURE_ESTABLISHED":
        extra = sorted(set(values) - required)
        if extra:
            raise StageValidationError("unexpected current stage artifacts: " + ", ".join(extra))
    else:
        extras = set(values) - set(required)
        if any(not (name.startswith("draft-package:") or name.startswith("draft-result:")) for name in extras):
            raise StageValidationError("Draft stage extras must use draft-package:<id> or draft-result:<id>")
        packages = {name.split(":", 1)[1] for name in extras if name.startswith("draft-package:")}
        results = {name.split(":", 1)[1] for name in extras if name.startswith("draft-result:")}
        if not packages or packages != results:
            raise StageValidationError("Draft stage requires exactly paired draft-package:/draft-result: artifacts")
    return {name: _safe_file(repo_root, path, f"current artifact {name}") for name, path in values.items()}


def _merge_artifacts(prior: dict[str, Path], current: dict[str, Path]) -> dict[str, Path]:
    merged = dict(prior)
    for name, path in current.items():
        if name in merged and merged[name].resolve() != path.resolve():
            raise StageValidationError(f"current stage attempts to replace accepted upstream artifact: {name}")
        merged[name] = path
    return merged


def _require(mapping: dict[str, Path], *names: str) -> list[Path]:
    missing = [name for name in names if name not in mapping]
    if missing:
        raise StageValidationError("stage validation missing artifact authorities: " + ", ".join(missing))
    return [mapping[name] for name in names]


# --- Bounded scaling phase (PREARCH EVIDENCE_REVIEWED / SELECTION_COMPLETE only) ---

class _StageSelectionPins:
    """DATA-only stage-owned pins (no authority, no validation)."""

    __slots__ = ("pins", "docs")

    def __init__(self, pins: tuple, docs: dict[str, Any]) -> None:
        self.pins = pins
        self.docs = docs


class _StageValidatedPhase:
    """Invocation-local validated phase (owner-constructed, no cross-call reuse)."""

    __slots__ = (
        "repo_root", "state_path", "state_doc", "cfg_deep", "cfg_anchor",
        "profile_path", "profile_doc", "source_root",
        "supplied_frozen", "current_frozen", "prior_frozen",
        "read_set", "stage_pins",
        "expectations", "root_records", "root_path",
        "current_impl", "contract",
        "discovery_path", "screening_path", "evidence_path", "views_path",
        "ledger_path", "completeness_path",
        "active", "effective",
        "upstream", "lifecycle", "output_lex",
        "recorded_at", "_valid",
    )

    def __init__(self, **kwargs: Any) -> None:
        for k in self.__slots__:
            setattr(self, k, kwargs.get(k))


def _lexical_absolute(path: Path, base: Path | None = None) -> Path:
    # Preserve direct-API CWD semantics: relative paths resolve against the
    # invocation CWD, never silently rebased to a different repo-root base.
    # `base` is accepted for backward compatibility but ignored for relative
    # inputs (no silent repo rebase). Absolute inputs are normalized.
    s = str(path)
    if not s:
        raise StageValidationError("empty path refused")
    if Path(s).is_absolute():
        return Path(os.path.normpath(s))
    return Path(os.path.normpath(os.path.join(os.getcwd(), s)))


def _cwd_absolute(path: Path) -> Path:
    s = str(path)
    if not s:
        raise StageValidationError("empty path refused")
    if Path(s).is_absolute():
        return Path(os.path.normpath(s))
    return Path(os.path.normpath(os.path.join(os.getcwd(), s)))


def _normalize_repo_root(repo_root: Path) -> Path:
    s = str(repo_root)
    if not s:
        raise StageValidationError("empty repo root refused")
    if Path(s).is_absolute():
        return Path(os.path.normpath(s))
    return Path(os.path.normpath(os.path.join(os.getcwd(), s)))


def _require_no_symlink_lexical(abs_lex: Path, label: str) -> None:
    parts = abs_lex.parts
    cur = Path(parts[0])
    try:
        if cur.is_symlink():
            raise StageValidationError(f"{label} traverses symlink: {cur}")
    except OSError as exc:
        raise StageValidationError(f"{label} lstat failed: {cur}: {exc}") from exc
    for part in parts[1:]:
        cur = cur / part
        try:
            if cur.is_symlink():
                raise StageValidationError(f"{label} traverses symlink: {cur}")
        except OSError as exc:
            raise StageValidationError(f"{label} lstat failed: {cur}: {exc}") from exc


def _stage_safe_read(repo_root: Path, abs_lex: Path, label: str) -> tuple[bytes, int, int]:
    """Strict no-follow byte read with dev/ino identity (containment BEFORE open).

    Lexical repo containment checked before any open; lstat must be regular
    non-symlink; open uses O_NOFOLLOW; fstat dev/ino must match lstat;
    ancestor symlink chain rechecked. Errors fail-closed as StageValidationError.
    """
    if not str(abs_lex):
        raise StageValidationError(f"{label} empty path refused")
    if not Path(str(abs_lex)).is_absolute():
        raise StageValidationError(f"{label} must be absolute lexical: {abs_lex}")
    if "\\" in str(abs_lex):
        raise StageValidationError(f"{label} backslash path refused: {abs_lex}")
    try:
        repo_norm = Path(os.path.normpath(str(repo_root)))
        abs_norm = Path(os.path.normpath(str(abs_lex)))
        abs_norm.relative_to(repo_norm)
    except (ValueError, OSError) as exc:
        raise StageValidationError(f"{label} escapes repository: {abs_lex}") from exc
    try:
        lst = os.lstat(abs_lex)
    except OSError as exc:
        raise StageValidationError(f"{label} unreadable: {abs_lex}: {exc}") from exc
    if _stat.S_ISLNK(lst.st_mode):
        raise StageValidationError(f"{label} must not be symlink: {abs_lex}")
    if not _stat.S_ISREG(lst.st_mode):
        raise StageValidationError(f"{label} is not a regular file: {abs_lex}")
    _require_no_symlink_lexical(abs_lex, label)
    try:
        fd = os.open(abs_lex, os.O_RDONLY | os.O_NOFOLLOW)
    except OSError as exc:
        raise StageValidationError(f"{label} open(O_NOFOLLOW) failed: {abs_lex}: {exc}") from exc
    try:
        try:
            fst = os.fstat(fd)
        except OSError as exc:
            raise StageValidationError(f"{label} fstat failed: {exc}") from exc
        if not _stat.S_ISREG(fst.st_mode):
            raise StageValidationError(f"{label} fstat is not regular: {abs_lex}")
        if (fst.st_dev, fst.st_ino) != (lst.st_dev, lst.st_ino):
            raise StageValidationError(f"{label} inode changed between lstat and open (replaced): {abs_lex}")
        chunks: list[bytes] = []
        while True:
            try:
                data = os.read(fd, 65536)
            except OSError as exc:
                raise StageValidationError(f"{label} read failed: {exc}") from exc
            if not data:
                break
            chunks.append(data)
        raw = b"".join(chunks)
    finally:
        try:
            os.close(fd)
        except OSError as exc:
            raise StageValidationError(f"{label} checked close failed: {exc}") from exc
    _require_no_symlink_lexical(abs_lex, f"{label} (post-read)")
    return raw, lst.st_dev, lst.st_ino


def _pin_observed_lexical(repo_root: Path, abs_lex: Path, label: str) -> tuple:
    raw, dev, ino = _stage_safe_read(repo_root, abs_lex, label)
    sha = hashlib.sha256(raw).hexdigest()
    return ((label, abs_lex, sha, len(raw), dev, ino), raw)


def _pin_expected_lexical(repo_root: Path, abs_lex: Path, label: str, expected_sha: str) -> tuple:
    pin, raw = _pin_observed_lexical(repo_root, abs_lex, label)
    if pin[2] != expected_sha:
        raise StageValidationError(f"{label} FILE sha drift: {abs_lex}")
    return (pin, raw)


def _capture_stage_selection_pins(
    repo_root: Path,
    state_doc: dict[str, Any],
    cfg_snapshot: dict[str, Any],
    supplied_snapshot: dict[str, Path],
) -> _StageSelectionPins:
    pins: list[tuple] = []
    docs: dict[str, Any] = {}
    if not isinstance(state_doc, dict):
        raise StageValidationError("stage capture State doc invalid")
    if not isinstance(cfg_snapshot, dict):
        raise StageValidationError("stage capture cfg invalid")
    # Supplied current files: entry-observed lexical pins, strict same-buffer JSON.
    if not isinstance(supplied_snapshot, dict):
        raise StageValidationError("stage capture supplied invalid")
    for name, raw_path in supplied_snapshot.items():
        if not isinstance(name, str) or not name or not isinstance(raw_path, Path):
            raise StageValidationError("stage capture supplied entry invalid")
        abs_lex = _lexical_absolute(raw_path, repo_root)
        pin, raw = _pin_observed_lexical(repo_root, abs_lex, f"supplied {name}")
        pins.append(pin)
        try:
            parsed = json.loads(raw.decode("utf-8"), object_pairs_hook=core._strict_object_pairs)
        except (ValueError, UnicodeDecodeError) as exc:
            raise StageValidationError(f"stage capture supplied {name} JSON invalid: {exc}") from exc
        if not isinstance(parsed, dict):
            raise StageValidationError(f"stage capture supplied {name} must be object")
        docs[f"supplied {name}"] = parsed
    # Provenance enum: exact ArtifactRef per role, no random path crawl.
    prov = state_doc.get("checkpoint_provenance")
    if not isinstance(prov, dict):
        raise StageValidationError("stage capture checkpoint_provenance missing")
    for role, ref in prov.items():
        if ref is None:
            continue
        if role == "publication_preview":
            continue
        if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
            raise StageValidationError(f"stage capture provenance {role} authority fields invalid")
        rel = ref.get("path")
        exp_sha = ref.get("sha256")
        if not isinstance(rel, str) or not rel or not isinstance(exp_sha, str) or not exp_sha:
            raise StageValidationError(f"stage capture provenance {role} path/sha invalid")
        if "\\" in rel or rel.startswith("/") or ".." in Path(rel).parts:
            raise StageValidationError(f"stage capture provenance {role} escapes repository: {rel}")
        abs_lex = Path(os.path.normpath(os.path.join(str(repo_root), rel)))
        pin, raw = _pin_expected_lexical(repo_root, abs_lex, f"provenance {role}", exp_sha)
        pins.append(pin)
        try:
            doc = json.loads(raw.decode("utf-8"), object_pairs_hook=core._strict_object_pairs)
        except (ValueError, UnicodeDecodeError) as exc:
            raise StageValidationError(f"stage capture provenance {role} JSON invalid: {exc}") from exc
        if not isinstance(doc, dict):
            raise StageValidationError(f"stage capture provenance {role} must be object")
        docs[f"provenance {role}"] = doc
        arts = doc.get("artifacts")
        if not isinstance(arts, list) or not arts:
            raise StageValidationError(f"stage capture provenance {role} artifacts missing")
        for art in arts:
            if not isinstance(art, dict) or "path" not in art or "sha256" not in art:
                raise StageValidationError(f"stage capture provenance {role} artifact shape invalid")
            apath = art.get("path")
            asha = art.get("sha256")
            if not isinstance(apath, str) or not apath or not isinstance(asha, str) or not asha:
                raise StageValidationError(f"stage capture provenance {role} artifact path/sha invalid")
            if "\\" in apath or apath.startswith("/") or ".." in Path(apath).parts:
                raise StageValidationError(f"stage capture provenance {role} artifact escapes: {apath}")
            a_abs = Path(os.path.normpath(os.path.join(str(repo_root), apath)))
            aname = art.get("name", apath)
            if not isinstance(aname, str) or not aname:
                raise StageValidationError(f"stage capture provenance {role} artifact name invalid")
            apin, _ = _pin_expected_lexical(repo_root, a_abs, f"prov {role} artifact {aname}", asha)
            pins.append(apin)
            # No duplicated weaker card/View enumeration here: LOW complete
            # research/task/card/View/Raw pins are authoritative. Stage owns only
            # the typed extra checkpoint/result/current-artifact/source/config pins.
        revs = doc.get("reviews")
        if revs is None:
            continue
        if not isinstance(revs, list):
            raise StageValidationError(f"stage capture provenance {role} reviews must be list")
        for rev in revs:
            if not isinstance(rev, dict):
                raise StageValidationError(f"stage capture provenance {role} review must be object")
            if rev.get("kind") != "DETERMINISTIC":
                continue
            result = rev.get("result")
            if isinstance(result, dict) and isinstance(result.get("path"), str) and isinstance(result.get("sha256"), str):
                rpath = str(result["path"])
                rsha = str(result["sha256"])
                if not rpath or not rsha:
                    raise StageValidationError(f"stage capture provenance {role} review path/sha invalid")
                if "\\" in rpath or rpath.startswith("/") or ".." in Path(rpath).parts:
                    raise StageValidationError(f"stage capture provenance {role} review escapes: {rpath}")
                r_abs = Path(os.path.normpath(os.path.join(str(repo_root), rpath)))
                rpin, rraw = _pin_expected_lexical(repo_root, r_abs, f"prov {role} review {rev.get('check_id', 'review')}", rsha)
                if "byte_count" in result:
                    bc = result.get("byte_count")
                    if not isinstance(bc, int) or bc != len(rraw):
                        raise StageValidationError(f"stage capture provenance {role} review byte_count mismatch")
                pins.append(rpin)
            elif isinstance(rev.get("result_path"), str):
                raise StageValidationError(f"stage capture provenance {role} deterministic result_path without expected SHA refused (no observed fallback)")
            elif result is None and rev.get("result_path") is None:
                raise StageValidationError(f"stage capture provenance {role} deterministic review result missing")
            else:
                raise StageValidationError(f"stage capture provenance {role} deterministic review result shape invalid")
    # Stage source control-root live pin (not G76/pipeline/closure).
    stage_rel = "scripts/survey_stage_validation_v2.py"
    stage_abs = Path(os.path.normpath(os.path.join(str(repo_root), stage_rel)))
    spin, _ = _pin_observed_lexical(repo_root, stage_abs, "stage validator source")
    pins.append(spin)
    # Passed cfg consumed contracts: pipeline/quality + default config actual refs.
    cf = cfg_snapshot.get("contract_files")
    if not isinstance(cf, dict):
        raise StageValidationError("stage capture cfg contract_files missing")
    pipe = cf.get("pipeline", [])
    qual = cf.get("quality", [])
    if not isinstance(pipe, list) or not isinstance(qual, list):
        raise StageValidationError("stage capture cfg pipeline/quality must be lists")
    cfg_files: list[str] = []
    cfg_files.extend([str(x) for x in pipe if isinstance(x, str)])
    cfg_files.extend([str(x) for x in qual if isinstance(x, str)])
    if len(cfg_files) != len([x for x in list(pipe) + list(qual) if isinstance(x, str)]):
        raise StageValidationError("stage capture cfg pipeline/quality entries must be strings")
    cfg_files.append(str(core.DEFAULT_CONFIG))
    for rel2 in dict.fromkeys(cfg_files):
        if not rel2 or "\\" in rel2 or rel2.startswith("/") or ".." in Path(rel2).parts:
            raise StageValidationError(f"stage capture cfg file invalid: {rel2!r}")
        c_abs = Path(os.path.normpath(os.path.join(str(repo_root), rel2)))
        try:
            cpin, _ = _pin_observed_lexical(repo_root, c_abs, f"cfg {rel2}")
        except StageValidationError as exc:
            raise StageValidationError(f"stage capture cfg file missing: {rel2}") from exc
        pins.append(cpin)
    return _StageSelectionPins(tuple(pins), docs)


def _recheck_stage_selection_pins(repo_root: Path, stage_pins: _StageSelectionPins) -> None:
    for pin in stage_pins.pins:
        if len(pin) != 6:
            raise StageValidationError(f"stage pin shape invalid (expected 6-tuple): {pin[0] if pin else '?'}")
        label, abs_path, exp_sha, exp_len, exp_dev, exp_ino = pin
        abs_lex = Path(str(abs_path))
        raw, dev, ino = _stage_safe_read(repo_root, abs_lex, f"{label} (recheck)")
        if len(raw) != exp_len or hashlib.sha256(raw).hexdigest() != exp_sha:
            raise StageValidationError(f"{label} bytes changed (recheck): {abs_lex}")
        if (dev, ino) != (exp_dev, exp_ino):
            raise StageValidationError(f"{label} inode replaced (recheck): {abs_lex}")


def _assert_low_covers_required(read_set: Any) -> None:
    """Verify LOW complete read-set actually covers card/task/View/Raw/X/supplement.

    Fail-closed scope refusal (not a new mirrored validator) if genuinely missing.
    """
    labels = [lbl for lbl, _, _, _ in read_set.pins]
    def _has_prefix(prefix: str) -> bool:
        return any(l.startswith(prefix) for l in labels)
    missing: list[str] = []
    for need in ("evidence task ", "evidence card ", "edition view ", "Discovery Raw ", "Discovery JSONL", "X manifest", "screening package", "evidence package"):
        if not _has_prefix(need):
            missing.append(need)
    # X raw/task are conditional on runs: if any X task exists, X raw must exist (and vice versa).
    has_xtask = _has_prefix("X task ")
    has_xraw = _has_prefix("X raw ")
    if has_xtask != has_xraw:
        missing.append("X task/raw pair incomplete")
    # If no X runs (healthy THEMATIC NOT_REQUIRED with 0 runs), neither X task nor X raw is required.
    # Supplement is conditional: required only when request carries a manifest.
    try:
        req_doc = (read_set.own_epoch or {}).get("request") or {}
    except (AttributeError, TypeError) as exc:
        raise StageValidationError(f"LOW own_epoch unreadable: {exc}") from exc
    wants_supp = isinstance(req_doc, dict) and req_doc.get("supplement_manifest") is not None
    has_supp = _has_prefix("supplement Raw ") or _has_prefix("supplement manifest") or _has_prefix("request supplement")
    if wants_supp and not has_supp:
        missing.append("supplement Raw (request wants supplement)")
    if missing:
        raise StageValidationError(f"LOW read-set missing required coverage (scope, not mirrored validator): {', '.join(missing)}")


def _build_stage_validated_phase(
    repo_root: Path,
    state_path: Path,
    cfg: dict[str, Any],
    supplied: dict[str, Path],
    output_path: Path,
) -> _StageValidatedPhase:
    # Normalize internal identities consistently to CWD-absolute once, without
    # rewriting caller output meaning. Relative repo/State resolve against CWD
    # (as original operations did via resolve()/open), not silently repo-based.
    # State path is NOT rebased repo twice: CWD-absolute once, then passed
    # absolute to LOW so its repo-join branch is not taken.
    repo_abs = _normalize_repo_root(repo_root)
    state_abs_cwd = _cwd_absolute(state_path)
    output_abs_cwd = _cwd_absolute(output_path)
    cfg_frozen = copy.deepcopy(cfg)
    cfg_anchor = copy.deepcopy(cfg)
    supplied_frozen = dict(supplied)
    output_lex = output_abs_cwd
    read_set = low._capture_selection_read_set(repo_abs, state_abs_cwd)
    _assert_low_covers_required(read_set)
    try:
        current_impl_early = core.repository_commit_sha(repo_abs)
    except (OSError, ValueError) as exc:
        raise StageValidationError(f"HEAD capture failed: {exc}") from exc
    state_doc = read_set.state_doc
    if not isinstance(state_doc, dict):
        raise StageValidationError("stage phase State doc invalid")
    lifecycle = state_doc.get("lifecycle_state")
    if lifecycle not in ("EVIDENCE_REVIEWED", "SELECTION_COMPLETE"):
        raise StageValidationError("stage phase only for PREARCH EVIDENCE/SELECTION")
    stage_pins = _capture_stage_selection_pins(repo_abs, state_doc, cfg_frozen, supplied_frozen)
    # Original initial authority once (same bound bytes).
    errors = agent.validate_agent_state(repo_abs, cfg_frozen, state_doc)
    if errors:
        raise StageValidationError("Production State invalid before stage validation: " + "; ".join(errors))
    _dm022_require_ready(repo_abs, state_abs_cwd)
    if state_doc.get("terminal_reason") == "HUMAN_GATE_REACHED":
        raise StageValidationError("cannot validate a local transition while the State is waiting at a Human Gate")
    if state_doc.get("terminal_reason") not in (None, ""):
        raise StageValidationError(f"cannot validate terminal State: {state_doc.get('terminal_reason')}")
    profile_path, profile_doc = _profile(repo_abs, cfg_frozen, state_doc)
    current = _current_artifacts(repo_abs, state_doc, supplied_frozen)
    _dm022_verify_current_r4(repo_abs, cfg_frozen, state_doc, current)
    prior = _prior_artifacts(repo_abs, cfg_frozen, state_doc)
    artifacts = _merge_artifacts(prior, current)
    try:
        current_impl = core.repository_commit_sha(repo_abs)
    except (OSError, ValueError) as exc:
        raise StageValidationError(f"HEAD capture failed: {exc}") from exc
    if current_impl != current_impl_early:
        raise StageValidationError(f"HEAD moved during initial validation (early {current_impl_early} vs late {current_impl})")
    # Original Screening/Evidence package basis once under unchanged facade.
    root_discovery_path = _discovery_path(repo_abs, artifacts, state_doc["issue_id"])
    screening_path, evidence_path, views_path, ledger_path, completeness_path = _require(
        artifacts,
        "screening-acceptance",
        "evidence-acceptance",
        "edition-views-acceptance",
        "materiality-ledger",
        "profile-completeness",
    )
    with runtime_tool.current_stage_basis_override():
        spkg_path = screening_path.parent / "package.json"
        spkg = core.load_json(spkg_path)
        screening.validate_package_basis(repo_abs, spkg_path, spkg, current_impl)
        epkg_path = evidence_path.parent / "package.json"
        epkg = core.load_json(epkg_path)
        evidence.validate_evidence_package_basis(repo_abs, epkg_path, epkg, current_impl)
    # Active Screening vs effective Discovery (current vs COPY true R/E).
    # resolve_active reloads DEFAULT + recomputes HEAD internally: bind to captured
    # impl SHA and pinned default bytes, never replace caller cfg.
    try:
        active = screening.resolve_active_screening_acceptance(repo_abs, state_abs_cwd, current_impl)
    except (OSError, ValueError) as exc:
        raise StageValidationError(f"active Screening resolution failed: {exc}") from exc
    try:
        effective = screening.resolve_effective_discovery_basis(
            repo_abs,
            screening_path.parent / "package.json",
            current_impl,
            accepted_root_path=root_discovery_path,
        )
    except (OSError, ValueError) as exc:
        raise StageValidationError(f"effective Discovery resolution failed: {exc}") from exc
    if not isinstance(active, dict) or not isinstance(effective, dict):
        raise StageValidationError("active/effective resolution shape invalid")
    if active.get("implementation_sha") != current_impl:
        raise StageValidationError("active Screening impl mismatch vs captured HEAD")
    try:
        eff_root = Path(str(effective.get("root_path"))) if effective.get("root_path") is not None else None
    except (OSError, ValueError) as exc:
        raise StageValidationError(f"effective root path invalid: {exc}") from exc
    if eff_root is None:
        raise StageValidationError("effective Discovery missing root_path")
    try:
        if eff_root.resolve() != root_discovery_path.resolve():
            raise StageValidationError("effective Discovery root differs from accepted Stage Discovery authority")
    except OSError as exc:
        raise StageValidationError(f"effective root comparison failed: {exc}") from exc
    # Active path must bind the selected Screening acceptance (no unused claim).
    try:
        active_path = Path(str(active.get("path")))
        if active_path.resolve() != screening_path.resolve():
            raise StageValidationError("active Screening path differs from selected acceptance")
    except OSError as exc:
        raise StageValidationError(f"active path comparison failed: {exc}") from exc
    discovery_path = effective["path"]
    # True R/E via bound COPY (never LIVE State as COPY).
    req_pin = None
    copy_pin = None
    for lbl, pp, ss, ll in read_set.pins:
        if lbl == "checkpoint request":
            req_pin = pp
        elif lbl == "retained state-before COPY":
            copy_pin = pp
    if req_pin is None or copy_pin is None:
        raise StageValidationError("PREARCH read set missing request/COPY for root derivation")
    ctx = low.derive_ordinary_root_effective_context(repo_abs, Path(req_pin), Path(copy_pin))
    root_records = ctx.get("root_records")
    root_path = ctx.get("root_path")
    if not isinstance(root_records, list) or not root_records or root_path is None:
        raise StageValidationError("PREARCH root derivation empty")
    own = read_set.own_epoch or {}
    reqd = own.get("request") or {}
    canon = (reqd.get("before_state") or {}).get("path")
    if not isinstance(canon, str) or not canon:
        raise StageValidationError("PREARCH canonical State path missing")
    exp_issue = (own.get("record") or {}).get("issue_id") or state_doc.get("issue_id")
    exp_prof = (own.get("record") or {}).get("research_profile") or profile_doc.get("research_profile")
    expectations = {"issue_id": exp_issue, "research_profile": exp_prof, "canonical_state_path": canon}
    if not expectations["issue_id"] or not expectations["research_profile"]:
        raise StageValidationError("PREARCH expectations missing")
    # Shared content upstream once (state-free, no impl SHA).
    source_root = read_set.source_root
    upstream = _arch_base._load_upstream_content(
        repo_abs, profile_path, discovery_path, screening_path,
        evidence_path, views_path, ledger_path, completeness_path,
        expectations, root_records, root_path,
    )
    # Full original pins recheck before constructing phase.
    low._recheck_selection_read_set(repo_abs, state_abs_cwd, read_set)
    _recheck_stage_selection_pins(repo_abs, stage_pins)
    if read_set.is_prearch:
        cur_state = core.load_json(state_abs_cwd)
        low.require_same_triplet(cur_state, low._resolve_research_from_state_bytes(repo_abs, cur_state))
        # Completion slots lightweight check (no new full READY inside helper).
        prov2 = cur_state.get("checkpoint_provenance", {}) or {}
        if not isinstance(prov2, dict):
            raise StageValidationError("completion slots provenance missing")
        ev2 = prov2.get("evidence") or {}
        if not isinstance(ev2, dict) or not isinstance(ev2.get("path"), str):
            raise StageValidationError("completion slots evidence ref missing")
        try:
            low._check_completion_slots_fresh(repo_abs, source_root, {"path": str(ev2.get("path")), "sha256": str(ev2.get("sha256"))})
        except (OSError, ValueError) as exc:
            raise StageValidationError(f"completion slots check failed: {exc}") from exc
    try:
        contract = core.contract_identity(repo_abs, cfg_frozen, state_doc["research_profile"], state_doc["publication_profile"])
    except (OSError, ValueError) as exc:
        raise StageValidationError(f"contract identity failed: {exc}") from exc
    current_frozen = dict(current)
    prior_frozen = dict(prior)
    return _StageValidatedPhase(
        repo_root=repo_abs, state_path=state_abs_cwd, state_doc=state_doc,
        cfg_deep=cfg_frozen, cfg_anchor=cfg_anchor,
        profile_path=profile_path, profile_doc=profile_doc, source_root=source_root,
        supplied_frozen=supplied_frozen, current_frozen=current_frozen, prior_frozen=prior_frozen,
        read_set=read_set, stage_pins=stage_pins,
        expectations=expectations, root_records=root_records, root_path=root_path,
        current_impl=current_impl, contract=contract,
        discovery_path=discovery_path, screening_path=screening_path,
        evidence_path=evidence_path, views_path=views_path,
        ledger_path=ledger_path, completeness_path=completeness_path,
        active=active, effective=effective,
        upstream=upstream, lifecycle=lifecycle, output_lex=output_lex,
        recorded_at=None, _valid=True,
    )


def _recheck_stage_validated_phase(repo_root: Path, phase: _StageValidatedPhase) -> None:
    if not getattr(phase, "_valid", False):
        raise StageValidationError("stage phase expired (no reuse across invocations)")
    # Normalize caller repo for identity (CWD-absolute once), compare to phase.
    try:
        caller_repo_abs = _normalize_repo_root(repo_root)
    except StageValidationError as exc:
        raise StageValidationError(f"recheck repo normalization failed: {exc}") from exc
    if str(caller_repo_abs) != str(phase.repo_root):
        raise StageValidationError("stage phase repo identity mismatch (recheck)")
    if phase.cfg_deep != phase.cfg_anchor:
        raise StageValidationError("stage phase cfg mutated")
    # Full original byte/ancestor/inventory/source/HEAD/own-epoch + guard +
    # completion_slot_fresh. No new duplicate full READY here; normal entry and
    # ONE prepublish READY are owned by validate_stage/factory.
    repo_use = phase.repo_root
    low._recheck_selection_read_set(repo_use, phase.state_path, phase.read_set)
    _recheck_stage_selection_pins(repo_use, phase.stage_pins)
    try:
        cur_head = core.repository_commit_sha(repo_use)
    except (OSError, ValueError) as exc:
        raise StageValidationError(f"HEAD recheck failed: {exc}") from exc
    if cur_head != phase.current_impl:
        raise StageValidationError(f"HEAD moved during stage validation (expected {phase.current_impl}, got {cur_head})")
    if not isinstance(phase.active, dict) or phase.active.get("implementation_sha") != phase.current_impl:
        raise StageValidationError("active Screening binding lost (recheck)")
    cur_state = core.load_json(phase.state_path)
    if cur_state.get("lifecycle_state") != phase.lifecycle:
        raise StageValidationError("State lifecycle changed during stage validation")
    if phase.read_set.is_prearch:
        low.require_same_triplet(cur_state, low._resolve_research_from_state_bytes(repo_use, cur_state))
    # Guard absence + completion slots freshness (lightweight, no full AG).
    try:
        low.require_no_active_guard(phase.source_root)
    except (OSError, ValueError) as exc:
        raise StageValidationError(f"guard present (recheck): {exc}") from exc
    if phase.read_set.is_prearch:
        prov = cur_state.get("checkpoint_provenance", {}) or {}
        if not isinstance(prov, dict):
            raise StageValidationError("completion slots provenance missing (recheck)")
        ev = prov.get("evidence") or {}
        if not isinstance(ev, dict) or not isinstance(ev.get("path"), str):
            raise StageValidationError("completion slots evidence ref missing (recheck)")
        try:
            low._check_completion_slots_fresh(repo_use, phase.source_root, {"path": str(ev.get("path")), "sha256": str(ev.get("sha256"))})
        except (OSError, ValueError) as exc:
            raise StageValidationError(f"completion slots check failed (recheck): {exc}") from exc
    # Frozen maps must still resolve to same bytes via safe no-follow reads
    # compared to stage pins (dev/ino + sha/len, no ordinary read_bytes).
    for name, p in phase.current_frozen.items():
        abs_p = _lexical_absolute(Path(str(p)), repo_use) if not Path(str(p)).is_absolute() else Path(os.path.normpath(str(p)))
        try:
            raw, dev, ino = _stage_safe_read(repo_use, abs_p, f"current {name} (recheck)")
        except StageValidationError as exc:
            raise StageValidationError(f"current {name} unreadable (recheck): {exc}") from exc
        found = False
        for pin in phase.stage_pins.pins:
            if len(pin) != 6:
                raise StageValidationError("stage pin shape invalid (recheck)")
            _lbl, ap, ss, ll, dd, ii = pin
            if str(Path(str(ap))) == str(abs_p):
                if len(raw) != ll or hashlib.sha256(raw).hexdigest() != ss:
                    raise StageValidationError(f"current {name} bytes changed (recheck)")
                if (dev, ino) != (dd, ii):
                    raise StageValidationError(f"current {name} inode replaced (recheck)")
                found = True
                break
        if not found:
            raise StageValidationError(f"current {name} not in stage pins (recheck)")


def _validate_selection_complete_from_phase(repo_root: Path, phase: _StageValidatedPhase) -> None:
    if not getattr(phase, "_valid", False):
        raise StageValidationError("stage phase expired (no reuse across invocations)")
    try:
        caller_repo_abs = _normalize_repo_root(repo_root)
    except StageValidationError as exc:
        raise StageValidationError(f"phase repo normalization failed: {exc}") from exc
    if str(caller_repo_abs) != str(phase.repo_root):
        raise StageValidationError("stage phase repo identity mismatch")
    repo_use = phase.repo_root
    lifecycle = phase.lifecycle
    profile_path = phase.profile_path
    if lifecycle == "EVIDENCE_REVIEWED":
        matrix_path, selection_path = phase.current_frozen["candidate-matrix"], phase.current_frozen["candidate-selection"]
        matrix = schema_gate.load_and_validate_json(matrix_path, repo_use / Path("schemas/candidate-matrix-v2.schema.json"), label="Candidate Matrix")
        expected = _arch_base._derive_matrix_rows_content(
            repo_use, phase.upstream, profile_path, phase.completeness_path, phase.ledger_path, phase.evidence_path, phase.views_path
        )
        if matrix != expected:
            raise StageValidationError("Candidate Matrix does not exactly match validated upstream derivation")
        sel_doc = schema_gate.load_and_validate_json(selection_path, repo_use / Path("schemas/candidate-selection-v2.schema.json"), label="Candidate Selection")
        errs = architecture.validate_selection(repo_use, sel_doc, profile_path, matrix_path, phase.completeness_path, phase.ledger_path)
        if errs:
            raise StageValidationError("Candidate Selection invalid: " + "; ".join(errs))
        return
    if lifecycle == "SELECTION_COMPLETE":
        matrix_path = phase.prior_frozen.get("candidate-matrix", phase.current_frozen.get("candidate-matrix"))
        selection_path = phase.prior_frozen.get("candidate-selection", phase.current_frozen.get("candidate-selection"))
        # Prefer current validated row projection: matrix file is prior at this stage.
        if matrix_path is None or selection_path is None:
            # Fall back to upstream-bound paths via current_frozen check.
            raise StageValidationError("stage phase missing matrix/selection for SELECTION_COMPLETE")
        matrix = schema_gate.load_and_validate_json(matrix_path, repo_use / Path("schemas/candidate-matrix-v2.schema.json"), label="Candidate Matrix")
        expected = _arch_base._derive_matrix_rows_content(
            repo_use, phase.upstream, profile_path, phase.completeness_path, phase.ledger_path, phase.evidence_path, phase.views_path
        )
        if matrix != expected:
            raise StageValidationError("Candidate Matrix does not exactly match validated upstream derivation")
        sel_doc = schema_gate.load_and_validate_json(selection_path, repo_use / Path("schemas/candidate-selection-v2.schema.json"), label="Candidate Selection")
        errs = architecture.validate_selection(repo_use, sel_doc, profile_path, matrix_path, phase.completeness_path, phase.ledger_path)
        if errs:
            raise StageValidationError("Candidate Selection invalid: " + "; ".join(errs))
        arch_path, review_path, attention_path = phase.current_frozen["issue-architecture"], phase.current_frozen["architecture-review-summary"], phase.current_frozen["architecture-review-attention"]
        plan = schema_gate.load_and_validate_json(arch_path, repo_use / Path("schemas/issue-architecture-v2.schema.json"), label="Issue Architecture")
        errs_a = architecture.validate_architecture(repo_use, plan, profile_path, phase.completeness_path, phase.ledger_path, matrix_path, selection_path, require_approved=False)
        if errs_a:
            raise StageValidationError("Issue Architecture invalid: " + "; ".join(errs_a))
        review = schema_gate.load_and_validate_json(review_path, repo_use / Path("schemas/architecture-review-summary-v2.schema.json"), label="Architecture Review Summary")
        expected_review = _arch_base._build_architecture_review_summary_with_upstream(
            repo_use, profile_path, phase.discovery_path, phase.screening_path, phase.evidence_path, phase.views_path,
            phase.ledger_path, phase.completeness_path, matrix_path, selection_path, arch_path, phase.upstream,
        )
        if review != expected_review:
            raise StageValidationError("Architecture Review Summary differs from validated derivation")
        review_attention.validate_attention(repo_root, attention_path)
        return
    raise StageValidationError("stage phase lifecycle unsupported")


def _check_original_target_alias(original_path: Path, label: str) -> None:
    """Lexical pre-collapse alias check on the caller-supplied target value.

    Walks the original components (relative anchored at CWD, absolute as is)
    with lstat no-follow before any normpath collapse. Refuses symlink
    components that normpath would erase (e.g. link/../out). Does not
    silently write a different normalized location.
    """
    s = str(original_path)
    if not s:
        raise StageValidationError(f"{label} empty path refused")
    orig = Path(s)
    if orig.is_absolute():
        # Walk absolute original prefixes.
        parts = orig.parts
        cur = Path(parts[0])
        # Check root itself? Root is always dir, not symlink target to refuse? Still check.
        try:
            rst = os.lstat(cur)
        except OSError as exc:
            raise StageValidationError(f"{label} root lstat failed {cur}: {exc}") from exc
        if _stat.S_ISLNK(rst.st_mode):
            raise StageValidationError(f"{label} traverses symlink: {cur}")
        for part in parts[1:]:
            if part == "..":
                # Preserve .. for OS resolution; still lstat the prefix containing ..
                # to ensure intermediate symlink already refused above. Continue.
                cur = cur / part
                continue
            cur = cur / part
            # Only check ancestors (not final file, which must be missing anyway).
            # We check all prefixes here; final existence is checked separately.
            try:
                cst = os.lstat(cur)
            except FileNotFoundError:
                # Absent prefix: deeper original prefixes will also be absent;
                # still continue to record? For alias check, absent is ok.
                # Break? No, continue to allow creation, but no symlink to refuse.
                # Once absent, remaining deeper paths are also absent (no symlink).
                # We can stop checking deeper (they don't exist).
                # However .. after absent? Still absent. Break is safe.
                # To keep simple, continue (subsequent lstats will also be ENOENT).
                continue
            except OSError as exc:
                raise StageValidationError(f"{label} lstat failed {cur}: {exc}") from exc
            if _stat.S_ISLNK(cst.st_mode):
                raise StageValidationError(f"{label} traverses symlink (pre-collapse refused): {cur}")
        return
    # Relative: anchor at CWD, walk original components without normpath collapse.
    cwd = Path(os.getcwd())
    cur = cwd
    for part in orig.parts:
        if part in (".", ""):
            continue
        if part == "..":
            cur = cur.parent
            continue
        cur = cur / part
        try:
            cst = os.lstat(cur)
        except FileNotFoundError:
            # Absent: remaining deeper are also absent, no symlink to refuse. Stop?
            # Continue to allow, but deeper will also be ENOENT. Break to avoid noise.
            # We need to know if deeper could be symlink? No, if parent absent,
            # child cannot exist as symlink. Break.
            # However there could be .. after absent? Still absent. Break is fine.
            # To be conservative, break on first absent (remaining are absent).
            # But what about a/b where a absent, b present? Impossible if a absent.
            break
        except OSError as exc:
            raise StageValidationError(f"{label} lstat failed {cur}: {exc}") from exc
        if _stat.S_ISLNK(cst.st_mode):
            raise StageValidationError(f"{label} traverses symlink (pre-collapse refused): {cur}")


def _pin_output_ancestors(repo_root: Path, output_lex: Path) -> tuple[tuple, tuple]:
    """Pin existing ancestor dev/ino/kind for the CWD-absolute target location.

    `repo_root` is accepted for signature compatibility but NOT used for
    containment: report targets may be CWD-relative (CWD-anchored) or explicit
    external absolute outside the candidate, as before. Only per-file no-follow,
    exclusive creation, dev/ino and ancestor identity are enforced.
    """
    # Target absolute for IO: CWD-anchored if relative, normpath if absolute.
    s = str(output_lex)
    if not s:
        raise StageValidationError(f"report target empty path refused")
    if Path(s).is_absolute():
        out_norm = Path(os.path.normpath(s))
    else:
        out_norm = Path(os.path.normpath(os.path.join(os.getcwd(), s)))
    parent = out_norm.parent
    # Build chain from filesystem root to parent (no repo containment for targets).
    # Walk each ancestor with lstat no-follow; refuse symlinks; record dev/ino.
    try:
        parts = list(parent.parts)
    except (OSError, ValueError) as exc:
        raise StageValidationError(f"report parent parts invalid: {parent}: {exc}") from exc
    if not parts:
        raise StageValidationError(f"report parent invalid: {parent}")
    existing: list[tuple] = []
    absent: list[str] = []
    cur = Path(parts[0])
    try:
        rst = os.lstat(cur)
    except OSError as exc:
        raise StageValidationError(f"report root lstat failed {cur}: {exc}") from exc
    if _stat.S_ISLNK(rst.st_mode):
        raise StageValidationError(f"report root is symlink: {cur}")
    if not _stat.S_ISDIR(rst.st_mode):
        raise StageValidationError(f"report root not directory: {cur}")
    for part in parts[1:]:
        cur = cur / part
        try:
            cst = os.lstat(cur)
        except FileNotFoundError:
            absent.append(str(cur))
            continue
        except OSError as exc:
            raise StageValidationError(f"report parent lstat failed {cur}: {exc}") from exc
        if _stat.S_ISLNK(cst.st_mode):
            raise StageValidationError(f"report parent traverses symlink: {cur}")
        if not _stat.S_ISDIR(cst.st_mode):
            raise StageValidationError(f"report parent not directory: {cur}")
        existing.append((str(cur), cst.st_dev, cst.st_ino))
    return (tuple(existing), tuple(absent))


def _recheck_output_ancestors(repo_root: Path, output_lex: Path, existing_pins: tuple, absent_paths: tuple, label: str) -> None:
    for path_str, exp_dev, exp_ino in existing_pins:
        cur = Path(path_str)
        try:
            cst = os.lstat(cur)
        except OSError as exc:
            raise StageValidationError(f"{label} ancestor missing after operation {cur}: {exc}") from exc
        if _stat.S_ISLNK(cst.st_mode):
            raise StageValidationError(f"{label} ancestor is symlink after operation: {cur}")
        if not _stat.S_ISDIR(cst.st_mode):
            raise StageValidationError(f"{label} ancestor not directory after operation: {cur}")
        if (cst.st_dev, cst.st_ino) != (exp_dev, exp_ino):
            raise StageValidationError(f"{label} ancestor replaced after operation: {cur}")
    for path_str in absent_paths:
        cur = Path(path_str)
        try:
            cst = os.lstat(cur)
        except FileNotFoundError:
            # Still absent: allowed only if it was never required to be created?
            # For post-mkdir/post-write, absent parents that should have been created
            # must now exist (since mkdir parents=True creates them). If still absent,
            # it means parent chain was not created (e.g., output in non-existent dir
            # that was not created due to failure) – allow only if output itself was
            # never written? For simplicity, allow still-absent only before write;
            # after write, all absent parents up to output parent must exist.
            # Caller distinguishes via label; here allow still-absent (conservative:
            # do not refuse solely on still-absent, since operation may not have
            # created it yet before mkdir). Post-mkdir/post-write callers must ensure
            # creation happened; if still absent after mkdir, that is a failure elsewhere.
            # To detect replacement vs creation, require that if absent before and now
            # exists, it must be dir non-symlink; if still absent, ok.
            continue
        except OSError as exc:
            raise StageValidationError(f"{label} ancestor lstat failed {cur}: {exc}") from exc
        if _stat.S_ISLNK(cst.st_mode):
            raise StageValidationError(f"{label} created ancestor is symlink (refused): {cur}")
        if not _stat.S_ISDIR(cst.st_mode):
            raise StageValidationError(f"{label} created ancestor not directory: {cur}")


def _lexical_output_precheck(repo_root: Path, output_lex: Path) -> tuple[tuple, tuple, Path]:
    # Target-safe precheck with NO repo containment: CWD-anchored if relative,
    # explicit absolute allowed even outside the candidate (as before).
    # Preserves lexical interpretation before normpath collapse: original
    # components are checked for symlink aliases first; refuses rather than
    # silently writing a different normalized location.
    s = str(output_lex)
    if not s:
        raise StageValidationError("report target empty path refused")
    _check_original_target_alias(output_lex, "report target")
    if Path(s).is_absolute():
        out_abs = Path(os.path.normpath(s))
    else:
        out_abs = Path(os.path.normpath(os.path.join(os.getcwd(), s)))
    try:
        st = os.lstat(out_abs)
    except FileNotFoundError:
        pass
    except OSError as exc:
        raise StageValidationError(f"report target lstat failed: {exc}") from exc
    else:
        if _stat.S_ISLNK(st.st_mode):
            raise StageValidationError(f"refusing to overwrite stage validation report (symlink target): {output_lex}")
        raise StageValidationError(f"refusing to overwrite stage validation report: {output_lex}")
    existing, absent = _pin_output_ancestors(repo_root, out_abs)
    return (existing, absent, out_abs)


def _target_safe_read(abs_target: Path, label: str) -> tuple[bytes, int, int]:
    """Target-safe no-follow read with dev/ino identity, no repo containment.

    For explicit caller-chosen report targets (CWD-relative or external absolute).
    lstat must be regular non-symlink; open O_NOFOLLOW; fstat dev/ino match.
    """
    if not str(abs_target):
        raise StageValidationError(f"{label} empty path refused")
    if not Path(str(abs_target)).is_absolute():
        raise StageValidationError(f"{label} must be absolute for target read: {abs_target}")
    try:
        lst = os.lstat(abs_target)
    except OSError as exc:
        raise StageValidationError(f"{label} unreadable: {abs_target}: {exc}") from exc
    if _stat.S_ISLNK(lst.st_mode):
        raise StageValidationError(f"{label} must not be symlink: {abs_target}")
    if not _stat.S_ISREG(lst.st_mode):
        raise StageValidationError(f"{label} is not a regular file: {abs_target}")
    _require_no_symlink_lexical(abs_target, label)
    try:
        fd = os.open(abs_target, os.O_RDONLY | os.O_NOFOLLOW)
    except OSError as exc:
        raise StageValidationError(f"{label} open(O_NOFOLLOW) failed: {abs_target}: {exc}") from exc
    try:
        try:
            fst = os.fstat(fd)
        except OSError as exc:
            raise StageValidationError(f"{label} fstat failed: {exc}") from exc
        if not _stat.S_ISREG(fst.st_mode):
            raise StageValidationError(f"{label} fstat is not regular: {abs_target}")
        if (fst.st_dev, fst.st_ino) != (lst.st_dev, lst.st_ino):
            raise StageValidationError(f"{label} inode changed between lstat and open (replaced): {abs_target}")
        chunks: list[bytes] = []
        while True:
            try:
                data = os.read(fd, 65536)
            except OSError as exc:
                raise StageValidationError(f"{label} read failed: {exc}") from exc
            if not data:
                break
            chunks.append(data)
        raw = b"".join(chunks)
    finally:
        try:
            os.close(fd)
        except OSError as exc:
            raise StageValidationError(f"{label} checked close failed: {exc}") from exc
    _require_no_symlink_lexical(abs_target, f"{label} (post-read)")
    return raw, lst.st_dev, lst.st_ino


def _exclusive_write_report(output_lex: Path, expected_bytes: bytes) -> tuple[int, int]:
    try:
        fd = os.open(str(output_lex), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
    except OSError as exc:
        raise StageValidationError(f"report target exists or unsafe (exclusive create refused): {output_lex}: {exc}") from exc
    try:
        # Write all bytes.
        view = memoryview(expected_bytes)
        offset = 0
        while offset < len(expected_bytes):
            try:
                n = os.write(fd, expected_bytes[offset:])
            except OSError as exc:
                raise StageValidationError(f"report write failed: {exc}") from exc
            if n <= 0:
                raise StageValidationError("report write returned no bytes")
            offset += n
        try:
            fst = os.fstat(fd)
        except OSError as exc:
            raise StageValidationError(f"report fstat failed: {exc}") from exc
        if not _stat.S_ISREG(fst.st_mode):
            raise StageValidationError(f"report created file not regular: {output_lex}")
        created = (fst.st_dev, fst.st_ino)
    finally:
        try:
            os.close(fd)
        except OSError as exc:
            raise StageValidationError(f"report checked close failed: {exc}") from exc
    return created


def _discovery_path(repo_root: Path, artifacts: dict[str, Path], issue_id: str) -> Path:
    (accepted_path,) = _require(artifacts, "discovery-acceptance")
    accepted = core.load_json(accepted_path)
    if accepted.get("issue_id") != issue_id:
        raise StageValidationError("Discovery acceptance issue identity mismatch")
    discovery_path = core.repo_local_path(repo_root, accepted.get("discovery_path"), "accepted Discovery JSONL")
    if discovery_path.is_symlink() or not discovery_path.is_file():
        raise StageValidationError("accepted Discovery JSONL missing")
    return discovery_path


def _evidence_basis(
    repo_root: Path,
    state: dict[str, Any],
    profile_path: Path,
    artifacts: dict[str, Path],
    implementation_sha: str,
) -> dict[str, Path]:
    root_discovery_path = _discovery_path(repo_root, artifacts, state["issue_id"])
    screening_path, evidence_path, views_path, ledger_path, completeness_path = _require(
        artifacts,
        "screening-acceptance",
        "evidence-acceptance",
        "edition-views-acceptance",
        "materiality-ledger",
        "profile-completeness",
    )
    package_path = screening_path.parent / "package.json"
    effective = screening.resolve_effective_discovery_basis(
        repo_root,
        package_path,
        implementation_sha,
        accepted_root_path=root_discovery_path,
    )
    discovery_path = effective["path"]
    evidence.validate_screening_acceptance(repo_root, screening_path, discovery_path, state["issue_id"], implementation_sha)
    evidence.validate_evidence_acceptance(repo_root, evidence_path, implementation_sha)
    evidence.validate_edition_views_acceptance(repo_root, profile_path, evidence_path, views_path, implementation_sha)
    ledger = core.load_json(ledger_path)
    evidence.validate_materiality_ledger(
        ledger,
        repo_root,
        profile_path,
        discovery_path,
        screening_path,
        evidence_path,
        views_path,
        implementation_sha,
    )
    completeness_payload = schema_gate.load_and_validate_json(
        completeness_path,
        repo_root / Path("schemas/profile-completeness-result.schema.json"),
        label="Profile Completeness",
    )
    errors = completeness.validate_profile_completeness(
        completeness_payload,
        repo_root,
        profile_path,
        discovery_path,
        screening_path,
        evidence_path,
        views_path,
        ledger_path,
        implementation_sha,
    )
    if errors:
        raise StageValidationError("Profile Completeness invalid: " + "; ".join(errors))
    return {
        "discovery": discovery_path,
        "screening": screening_path,
        "evidence": evidence_path,
        "views": views_path,
        "ledger": ledger_path,
        "completeness": completeness_path,
    }


def _selection_basis(
    repo_root: Path,
    state: dict[str, Any],
    profile_path: Path,
    artifacts: dict[str, Path],
    implementation_sha: str,
) -> dict[str, Path]:
    basis = _evidence_basis(repo_root, state, profile_path, artifacts, implementation_sha)
    matrix_path, selection_path = _require(artifacts, "candidate-matrix", "candidate-selection")
    matrix = schema_gate.load_and_validate_json(matrix_path, repo_root / Path("schemas/candidate-matrix-v2.schema.json"), label="Candidate Matrix")
    errors = architecture.validate_candidate_matrix(
        matrix,
        repo_root,
        profile_path,
        basis["discovery"],
        basis["screening"],
        basis["evidence"],
        basis["views"],
        basis["ledger"],
        basis["completeness"],
        implementation_sha,
    )
    if errors:
        raise StageValidationError("Candidate Matrix invalid: " + "; ".join(errors))
    selection = schema_gate.load_and_validate_json(
        selection_path, repo_root / Path("schemas/candidate-selection-v2.schema.json"), label="Candidate Selection"
    )
    errors = architecture.validate_selection(repo_root, selection, profile_path, matrix_path, basis["completeness"], basis["ledger"])
    if errors:
        raise StageValidationError("Candidate Selection invalid: " + "; ".join(errors))
    return {**basis, "matrix": matrix_path, "selection": selection_path}


def _validate_stage_semantics(
    repo_root: Path,
    cfg: dict[str, Any],
    state: dict[str, Any],
    profile_path: Path,
    profile: dict[str, Any],
    artifacts: dict[str, Path],
    current: dict[str, Path],
    implementation_sha: str,
    state_path: Path,
    *,
    _phase: _StageValidatedPhase | None = None,
) -> None:
    lifecycle = state["lifecycle_state"]
    # Optimized PREARCH phase branch (owner-passed only, never public).
    if _phase is not None:
        if not isinstance(_phase, _StageValidatedPhase):
            raise StageValidationError("stage phase type invalid")
        if not getattr(_phase, "_valid", False):
            raise StageValidationError("stage phase expired (no reuse across invocations)")
        try:
            caller_repo_abs = _normalize_repo_root(repo_root)
            caller_state_abs = _cwd_absolute(state_path)
        except StageValidationError as exc:
            raise StageValidationError(f"phase identity normalization failed: {exc}") from exc
        if str(caller_repo_abs) != str(_phase.repo_root) or str(caller_state_abs) != str(_phase.state_path):
            raise StageValidationError("stage phase repo/State identity mismatch")
        if _phase.state_doc != state:
            raise StageValidationError("stage phase State bytes mismatch")
        if _phase.profile_path != profile_path or _phase.profile_doc != profile:
            raise StageValidationError("stage phase Profile mismatch")
        if _phase.cfg_deep != cfg:
            raise StageValidationError("stage phase cfg mismatch")
        if _phase.current_frozen != current:
            raise StageValidationError("stage phase current map mismatch")
        expected_artifacts = {**_phase.prior_frozen, **_phase.current_frozen}
        if dict(artifacts) != expected_artifacts:
            raise StageValidationError("stage phase artifact map mismatch")
        if _phase.lifecycle != lifecycle or lifecycle not in ("EVIDENCE_REVIEWED", "SELECTION_COMPLETE"):
            raise StageValidationError("stage phase lifecycle mismatch")
        if _phase.current_impl != implementation_sha:
            raise StageValidationError("stage phase implementation mismatch")
        _validate_selection_complete_from_phase(repo_root, _phase)
        return
    if lifecycle == "ISSUE_INITIALIZED":
        (accepted_path,) = _require(current, "discovery-acceptance")
        accepted = __import__("scripts.survey_discovery_v2", fromlist=["validate_acceptance"]).validate_acceptance(repo_root, accepted_path)
        if accepted["issue_id"] != state["issue_id"]:
            raise StageValidationError("Discovery acceptance issue identity mismatch")
        return

    if lifecycle == "DISCOVERY_COLLECTED":
        discovery_path = _discovery_path(repo_root, artifacts, state["issue_id"])
        (screening_path,) = _require(current, "screening-acceptance")
        accepted = screening.validate_acceptance(repo_root, screening_path, implementation_sha)
        if accepted["issue_id"] != state["issue_id"]:
            raise StageValidationError("Screening acceptance issue identity mismatch")
        screening.resolve_effective_discovery_basis(
            repo_root,
            screening_path.parent / "package.json",
            implementation_sha,
            accepted_root_path=discovery_path,
        )
        return

    if lifecycle == "CANDIDATES_NORMALIZED":
        _evidence_basis(repo_root, state, profile_path, artifacts, implementation_sha)
        return

    if lifecycle == "EVIDENCE_REVIEWED":
        _selection_basis(repo_root, state, profile_path, artifacts, implementation_sha)
        return

    if lifecycle == "SELECTION_COMPLETE":
        basis = _selection_basis(repo_root, state, profile_path, artifacts, implementation_sha)
        architecture_path, review_path, attention_path = _require(
            current, "issue-architecture", "architecture-review-summary", "architecture-review-attention"
        )
        plan = schema_gate.load_and_validate_json(architecture_path, repo_root / Path("schemas/issue-architecture-v2.schema.json"), label="Issue Architecture")
        errors = architecture.validate_architecture(
            repo_root,
            plan,
            profile_path,
            basis["completeness"],
            basis["ledger"],
            basis["matrix"],
            basis["selection"],
            require_approved=False,
        )
        if errors:
            raise StageValidationError("Issue Architecture invalid: " + "; ".join(errors))
        review = schema_gate.load_and_validate_json(
            review_path,
            repo_root / Path("schemas/architecture-review-summary-v2.schema.json"),
            label="Architecture Review Summary",
        )
        expected = architecture.build_architecture_review_summary(
            repo_root,
            profile_path,
            basis["discovery"],
            basis["screening"],
            basis["evidence"],
            basis["views"],
            basis["ledger"],
            basis["completeness"],
            basis["matrix"],
            basis["selection"],
            architecture_path,
            implementation_sha,
        )
        if review != expected:
            raise StageValidationError("Architecture Review Summary differs from validated derivation")
        review_attention.validate_attention(repo_root, attention_path)
        return

    if lifecycle == "ARCHITECTURE_ESTABLISHED":
        architecture_path, review_path = _require(artifacts, "issue-architecture", "architecture-review-summary")
        approval_ref = state.get("human_gate_provenance", {}).get("architecture_review")
        approval_path = _authority_ref_path(repo_root, approval_ref, "Architecture Approval")
        approval = core.load_json(approval_path)
        errors = drafting.validate_architecture_approval(approval, architecture_path, review_path, state["issue_id"])
        if errors:
            raise StageValidationError("Architecture Approval invalid: " + "; ".join(errors))
        package_ids = sorted(name.split(":", 1)[1] for name in current if name.startswith("draft-package:"))
        draft_pairs: list[tuple[Path, Path]] = []
        for package_id in package_ids:
            package_path = current[f"draft-package:{package_id}"]
            result_path = current[f"draft-result:{package_id}"]
            package = core.load_json(package_path)
            result = core.load_json(result_path)
            errors = draft_profile.validate_extension_propagation(result, package)
            if errors:
                raise StageValidationError(f"Draft extension propagation invalid for {package_id}: " + "; ".join(errors))
            draft_pairs.append((package_path, result_path))
        # PREARCH: thread validated State-selected Evidence (4-ref) + canonical Matrix singleton
        # via strict family/ref resolution; LEGACY/default/history keeps 6-arg fallback.
        if _dm022_pinned_family(repo_root, state) == "PREARCH":
            four = agent.resolve_active_research_four_refs(repo_root, cfg, state)
            refs = four.get("artifact_refs") if isinstance(four, dict) else None
            if not isinstance(refs, dict) or set(refs) != {"evidence-acceptance", "edition-views-acceptance", "materiality-ledger", "profile-completeness"}:
                raise StageValidationError("PREARCH artifact_refs must be exactly the 4 NamedRefs")
            ev_path = repo_root / str(refs["evidence-acceptance"]["path"])
            try:
                _src_rel = profile.get("paths", {}).get("source_root")
                _src_root = core.repo_local_path(repo_root, _src_rel, "paths.source_root")
            except (KeyError, TypeError, ValueError) as exc:
                raise StageValidationError(f"Drafting Profile source_root invalid: {exc}") from exc
            mx_path = _src_root / "candidate-matrix-v2.json"
            expected_input = drafting.build_synthesis_input(repo_root, profile_path, architecture_path, review_path, approval_path, draft_pairs, evidence_ref=ev_path, matrix_ref=mx_path)
        else:
            expected_input = drafting.build_synthesis_input(repo_root, profile_path, architecture_path, review_path, approval_path, draft_pairs)
        synthesis_input_path, synthesis_result_path = _require(current, "synthesis-input", "synthesis-result")
        if core.load_json(synthesis_input_path) != expected_input:
            raise StageValidationError("Profile Synthesis Input differs from validated Draft Package/Result set")
        synthesis_result = schema_gate.load_and_validate_json(
            synthesis_result_path, repo_root / drafting.SYNTHESIS_RESULT_SCHEMA, label="Profile Synthesis Result"
        )
        errors = drafting.validate_synthesis_result(synthesis_result, synthesis_input_path, repo_root / drafting.SYNTHESIS_PROMPT)
        if errors:
            raise StageValidationError("Profile Synthesis Result invalid: " + "; ".join(errors))
        return

    if lifecycle == "DRAFT_COMPLETE":
        (
            manuscript_path,
            source_path,
            pdf_path,
            bundle_path,
            semantic_path,
            visual_path,
            gate_path,
        ) = _require(
            current,
            "reader-manuscript",
            "validated-source",
            "publication-pdf",
            "quality-regression-bundle",
            "semantic-review",
            "visual-review",
            "reader-surface-gate",
        )
        # Single State-selected proof pin per branch (fewer redundant selection
        # resolutions + live file reads, smaller TOCTOU window; identical values
        # and identical raise points as repeated calls).
        _stage_proof, _stage_receipt = _selected_renewal_proof(repo_root, cfg, state)
        manuscript = reader.validate_manuscript_manifest(repo_root, manuscript_path, issue_id=state["issue_id"],
                                                         renewal_source_proof_ref=_stage_proof)
        if manuscript["research_profile"] != profile["research_profile"] or manuscript["publication_profile"] != profile["publication_profile"]:
            raise StageValidationError("Reader Manuscript Profile identity differs from Production Profile")
        if manuscript["primary_source"]["path"] != _rel(repo_root, source_path) or manuscript["primary_source"]["sha256"] != core.sha256_file(source_path):
            raise StageValidationError("Reader Manuscript does not bind exact validated source")
        bundle = quality.validate_bundle(repo_root, bundle_path, issue_id=state["issue_id"],
                                         expected_proof_ref=_stage_proof)
        if bundle["research_profile"] != profile["research_profile"] or bundle["publication_profile"] != profile["publication_profile"]:
            raise StageValidationError("Quality Bundle Profile identity differs from Production Profile")
        if bundle["source"]["path"] != _rel(repo_root, source_path) or bundle["source"]["sha256"] != core.sha256_file(source_path):
            raise StageValidationError("Quality Bundle does not bind exact validated source")
        if bundle["pdf"]["storage"] != "REPOSITORY_FILE":
            raise StageValidationError("validated draft requires repository-resident exact PDF bytes for ChatGPT/Human review")
        if (
            bundle["pdf"]["path"] != _rel(repo_root, pdf_path)
            or bundle["pdf"]["sha256"] != core.sha256_file(pdf_path)
            or bundle["pdf"]["byte_count"] != pdf_path.stat().st_size
        ):
            raise StageValidationError("Quality Bundle does not bind exact publication PDF bytes")
        semantic = reader.validate_review_record(repo_root, semantic_path, issue_id=state["issue_id"], expected_kind="SEMANTIC_EDITORIAL",
                                                   renewal_source_proof_ref=_stage_proof)
        visual = reader.validate_review_record(repo_root, visual_path, issue_id=state["issue_id"], expected_kind="VISUAL",
                                               renewal_source_proof_ref=_stage_proof)
        for label, review in (("Semantic", semantic), ("Visual", visual)):
            if review["reader_manuscript"]["path"] != _rel(repo_root, manuscript_path) or review["reader_manuscript"]["sha256"] != core.sha256_file(manuscript_path):
                raise StageValidationError(f"{label} review does not bind exact Reader Manuscript")
            if review["source"]["path"] != _rel(repo_root, source_path) or review["source"]["sha256"] != core.sha256_file(source_path):
                raise StageValidationError(f"{label} review does not bind exact validated source")
            if review["pdf"]["path"] != _rel(repo_root, pdf_path) or review["pdf"]["sha256"] != core.sha256_file(pdf_path):
                raise StageValidationError(f"{label} review does not bind exact publication PDF")
        try:
            surface_gate.validate_reader_surface_gate(
                repo_root,
                gate_path,
                issue_id=state["issue_id"],
                publication_profile=profile["publication_profile"],
                expected_manuscript_path=manuscript_path,
                state_path=state_path,
                expected_proof_ref=_stage_proof,
                expected_receipt_ref=_stage_receipt,
            )
        except ValueError as exc:
            raise StageValidationError(f"Reader-Surface Gate validation failed: {exc}") from exc
        return

    if lifecycle == "VALIDATED_DRAFT":
        (candidate_path,) = _require(current, "publication-candidate")
        (
            manuscript_path,
            source_path,
            pdf_path,
            bundle_path,
            semantic_path,
            visual_path,
            gate_path,
        ) = _require(
            artifacts,
            "reader-manuscript",
            "validated-source",
            "publication-pdf",
            "quality-regression-bundle",
            "semantic-review",
            "visual-review",
            "reader-surface-gate",
        )
        candidate = publication.validate_candidate(repo_root, candidate_path, issue_id=state["issue_id"],
                                                     expected_proof_ref=None)
        if candidate["publication_profile"] != profile["publication_profile"]:
            raise StageValidationError("Publication Candidate publication Profile mismatch")
        expected_refs = {
            "reader_manuscript": manuscript_path,
            "source": source_path,
            "quality_bundle": bundle_path,
            "semantic_review": semantic_path,
            "visual_review": visual_path,
        }
        for key, expected_path in expected_refs.items():
            if candidate[key]["path"] != _rel(repo_root, expected_path) or candidate[key]["sha256"] != core.sha256_file(expected_path):
                raise StageValidationError(f"Publication Candidate does not bind exact {key}")
        if (
            candidate["pdf"]["path"] != _rel(repo_root, pdf_path)
            or candidate["pdf"]["sha256"] != core.sha256_file(pdf_path)
            or candidate["pdf"]["byte_count"] != pdf_path.stat().st_size
        ):
            raise StageValidationError("Publication Candidate does not bind exact publication PDF bytes")
        # Single pin reuse for the candidate above (payload-derived) and the
        # gate below (same branch, same values).
        _vd_proof, _vd_receipt = _selected_renewal_proof(repo_root, cfg, state)
        if candidate.get("renewal_source_proof_ref") != _vd_proof and _vd_proof is not None:
            raise StageValidationError("Publication Candidate proof differs from the State-selected proof")
        try:
            surface_gate.validate_reader_surface_gate(
                repo_root,
                gate_path,
                issue_id=state["issue_id"],
                publication_profile=profile["publication_profile"],
                expected_manuscript_path=manuscript_path,
                state_path=state_path,
                expected_proof_ref=_vd_proof,
                expected_receipt_ref=_vd_receipt,
            )
        except ValueError as exc:
            raise StageValidationError(f"Reader-Surface Gate validation failed: {exc}") from exc
        # Group C: active Candidate must be State-bound in revised mode.
        _require_active_candidate_binding(repo_root, cfg, state, candidate_path)
        return

    if lifecycle == "RELEASE_CANDIDATE":
        (candidate_path,) = _require(artifacts, "publication-candidate")
        freeze_path, manifest_path, visual_path = _require(current, "freeze-record", "release-manifest", "visual-review-record")
        approval_ref = state.get("human_gate_provenance", {}).get("publication_preview")
        approval_path = _authority_ref_path(repo_root, approval_ref, "Publication Preview Approval")
        approval = publication.validate_preview_approval(repo_root, approval_path, issue_id=state["issue_id"])
        _rc_proof = _selected_renewal_proof(repo_root, cfg, state)[0]
        candidate = publication.validate_candidate(repo_root, candidate_path, issue_id=state["issue_id"],
                                                     expected_proof_ref=_rc_proof)
        candidate_visual_path = core.repo_local_path(repo_root, candidate["visual_review"]["path"], "Candidate Visual Review")
        if _rel(repo_root, visual_path) != candidate["visual_review"]["path"] or core.sha256_file(visual_path) != candidate["visual_review"]["sha256"]:
            raise StageValidationError("Freeze visual-review-record must be the Candidate pre-preview Visual Review")
        visual = reader.validate_review_record(repo_root, candidate_visual_path, issue_id=state["issue_id"], expected_kind="VISUAL",
                                               renewal_source_proof_ref=candidate.get("renewal_source_proof_ref") if isinstance(candidate.get("renewal_source_proof_ref"), dict) else None)
        freeze = schema_gate.load_and_validate_json(freeze_path, repo_root / publication.FREEZE_SCHEMA, label="Freeze record")
        manifest = publication.validate_release_manifest(repo_root, manifest_path)
        if freeze.get("publication_candidate_path") != _rel(repo_root, candidate_path) or freeze.get("publication_candidate_sha256") != core.sha256_file(candidate_path):
            raise StageValidationError("Freeze record does not bind exact Publication Candidate")
        if freeze.get("publication_preview_approval_path") != _rel(repo_root, approval_path) or freeze.get("publication_preview_approval_sha256") != core.sha256_file(approval_path):
            raise StageValidationError("Freeze record does not bind exact Publication Preview approval")
        if freeze.get("visual_review_path") != _rel(repo_root, candidate_visual_path) or freeze.get("visual_review_sha256") != core.sha256_file(candidate_visual_path):
            raise StageValidationError("Freeze record does not bind Candidate pre-preview Visual Review")
        if candidate["pdf"]["sha256"] != approval["pdf_sha256"] or visual["pdf"]["sha256"] != approval["pdf_sha256"] or manifest["pdf_sha256"] != approval["pdf_sha256"]:
            raise StageValidationError("Publication Preview/Candidate Visual/Freeze/Manifest PDF authority diverged")
        # Group C: Freeze/Manifest outputs stay canonical stable paths, but their
        # Candidate ref must be the active one in revised mode.
        _require_active_candidate_binding(repo_root, cfg, state, candidate_path)
        return

    raise StageValidationError(f"unsupported local lifecycle: {lifecycle}")


def _is_optimized_prearch_stage(repo_root: Path, state: dict[str, Any]) -> bool:
    lifecycle = state.get("lifecycle_state")
    if lifecycle not in ("EVIDENCE_REVIEWED", "SELECTION_COMPLETE"):
        return False
    # Strict family errors PROPAGATE, never fallback False. LEGACY/other stages
    # default unchanged (return False only for non-PREARCH lifecycle or LEGACY
    # family, not on malformed record errors).
    return _dm022_pinned_family(repo_root, state) == "PREARCH"


def _report_state_profile_refs(repo_root: Path, phase: _StageValidatedPhase) -> tuple[dict[str, str], dict[str, str]]:
    try:
        s_label, s_path, s_sha, s_len = phase.read_set.state_pin
        p_label, p_path, p_sha, p_len = phase.read_set.profile_pin
    except (AttributeError, ValueError, TypeError) as exc:
        raise StageValidationError(f"LOW State/Profile pins missing: {exc}") from exc
    # Verify pinned paths match phase State/Profile via CWD-absolute forms,
    # not repo-joined relative (original CWD semantics, no double rebase).
    try:
        s_pin_abs = _cwd_absolute(Path(str(s_path)))
        ph_abs = _cwd_absolute(Path(str(phase.state_path)))
        if str(s_pin_abs) != str(ph_abs):
            raise StageValidationError("production State pin path mismatch vs phase State")
        p_pin_abs = _cwd_absolute(Path(str(p_path)))
        prof_abs = _cwd_absolute(Path(str(phase.profile_path)))
        if str(p_pin_abs) != str(prof_abs):
            raise StageValidationError("production Profile pin path mismatch vs phase Profile")
    except (OSError, ValueError) as exc:
        raise StageValidationError(f"State/Profile pin path comparison failed: {exc}") from exc
    # Report paths are repo-relative via CWD-aware _rel on normalized absolute.
    repo_use = phase.repo_root
    return (
        {"path": _rel(repo_use, phase.state_path), "sha256": s_sha},
        {"path": _rel(repo_use, phase.profile_path), "sha256": p_sha},
    )


def _report_artifact_ref(repo_root: Path, phase: _StageValidatedPhase, name: str, path: Path) -> dict[str, str]:
    abs_p = Path(os.path.normpath(str(path))) if Path(str(path)).is_absolute() else _lexical_absolute(Path(str(path)), repo_root)
    for pin in phase.stage_pins.pins:
        if len(pin) != 6:
            raise StageValidationError("stage pin shape invalid for report")
        _lbl, ap, ss, ll, _dd, _ii = pin
        if str(Path(os.path.normpath(str(ap)))) == str(abs_p):
            return {"name": name, "path": _rel(repo_root, abs_p), "sha256": ss}
    raise StageValidationError(f"current {name} not in stage pins for report (no rebaseline)")


def validate_stage(
    repo_root: Path,
    cfg: dict[str, Any],
    state_path: Path,
    supplied: dict[str, Path],
    output_path: Path,
    recorded_at: datetime,
) -> Path:
    # Optimized PREARCH branch owns its phase; all other paths keep original behavior.
    _pre_state: dict[str, Any] | None = None
    try:
        _pre_state = core.load_json(state_path)
    except (OSError, ValueError):
        _pre_state = None
    if isinstance(_pre_state, dict) and _is_optimized_prearch_stage(repo_root, _pre_state):
        phase = _build_stage_validated_phase(repo_root, state_path, cfg, supplied, output_path)
        # Bind report instant to invocation-local phase; invalidate in finally.
        phase.recorded_at = recorded_at
        try:
            with runtime_tool.current_stage_basis_override():
                _validate_stage_semantics(
                    repo_root, phase.cfg_deep, phase.state_doc, phase.profile_path, phase.profile_doc,
                    {**phase.prior_frozen, **phase.current_frozen}, phase.current_frozen,
                    phase.current_impl, phase.state_path, _phase=phase,
                )
            _dm022_require_ready(phase.repo_root, phase.state_path)
            _recheck_stage_validated_phase(repo_root, phase)
            state_ref, profile_ref = _report_state_profile_refs(phase.repo_root, phase)
            report = {
                "schema_version": "2.0-rc1",
                "check_id": "CORE_STAGE_CONTRACT",
                "status": "PASS",
                "issue_id": phase.state_doc["issue_id"],
                "from_state": phase.lifecycle,
                "to_state": phase.cfg_deep["orchestration"]["stage_plan"][phase.lifecycle]["next_state"],
                "production_state": state_ref,
                "production_profile": profile_ref,
                "implementation_commit_sha": phase.current_impl,
                "contract": phase.contract,
                "artifacts": sorted((_report_artifact_ref(phase.repo_root, phase, name, path) for name, path in phase.current_frozen.items()), key=lambda row: row["name"]),
                "recorded_at": core.iso_utc(phase.recorded_at),
            }
            expected_bytes = core.json_bytes(report)
            # Target-safe IO with NO repo containment: CWD-anchored if relative,
            # explicit external absolute allowed (as before). Preserve original
            # output_path value for return (same lexical), use CWD-absolute for IO.
            # Lexical alias pre-check before normpath collapse refuses symlinks.
            existing_pins, absent_paths, output_abs = _lexical_output_precheck(repo_root, output_path)
            try:
                output_abs.parent.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                raise StageValidationError(f"report parent creation failed: {exc}") from exc
            # Re-verify ancestry after mkdir (detect replacement; allow only expected creation).
            _recheck_output_ancestors(repo_root, output_abs, existing_pins, absent_paths, "report parent (post-mkdir)")
            # Also re-verify target still missing after mkdir (no planted target).
            try:
                os.lstat(output_abs)
            except FileNotFoundError:
                pass
            except OSError as exc:
                raise StageValidationError(f"report target lstat failed after mkdir: {exc}") from exc
            else:
                raise StageValidationError(f"refusing to overwrite stage validation report (planted before write): {output_path}")
            created_dev_ino = _exclusive_write_report(output_abs, expected_bytes)
            # Post-write full recheck + ancestry + exact expected-bytes + same-byte alias refusal.
            # Report readback uses target-safe IO (no repo containment), not input reader.
            try:
                _recheck_stage_validated_phase(repo_root, phase)
                _recheck_output_ancestors(repo_root, output_abs, existing_pins, absent_paths, "report parent (post-write)")
                try:
                    lst = os.lstat(output_abs)
                except OSError as exc:
                    raise StageValidationError(f"report target lstat failed after write: {exc}") from exc
                if _stat.S_ISLNK(lst.st_mode):
                    raise StageValidationError("report target is symlink after write (same-byte alias refused)")
                if not _stat.S_ISREG(lst.st_mode):
                    raise StageValidationError("report target not regular after write")
                if (lst.st_dev, lst.st_ino) != created_dev_ino:
                    raise StageValidationError("report target replaced after write (same-byte ancestor/leaf refused)")
                actual, actual_dev, actual_ino = _target_safe_read(output_abs, "report readback")
                if (actual_dev, actual_ino) != created_dev_ino:
                    raise StageValidationError("report readback inode differs (replaced after write)")
                if actual != expected_bytes:
                    raise StageValidationError("report bytes changed after write")
            except StageValidationError:
                # No automatic cleanup/rollback; failed owned report preserved.
                raise
            return output_path
        finally:
            # Finally invalidate active expiry; retained phase cannot be reused.
            try:
                phase._valid = False
            except (AttributeError, TypeError):
                pass
    state = core.load_json(state_path)
    if state.get("lifecycle_state") not in LOCAL_STAGES:
        raise StageValidationError("stage-contract validation is only for local pre-release lifecycle stages")
    errors = agent.validate_agent_state(repo_root, cfg, state)
    if errors:
        raise StageValidationError("Production State invalid before stage validation: " + "; ".join(errors))
    # DM022: mutating validation path requires READY at entry; pure historical
    # validation of retained bytes (callers invoking _prior_artifacts or
    # _evidence_basis directly as diagnostics) MUST NOT require guard absence.
    _dm022_require_ready(repo_root, state_path)
    if state.get("terminal_reason") == "HUMAN_GATE_REACHED":
        raise StageValidationError("cannot validate a local transition while the State is waiting at a Human Gate")
    if state.get("terminal_reason") not in {None, ""}:
        raise StageValidationError(f"cannot validate terminal State: {state.get('terminal_reason')}")

    profile_path, profile = _profile(repo_root, cfg, state)
    current = _current_artifacts(repo_root, state, supplied)
    # DM022 R4 VALUES wiring: CANDIDATES_NORMALIZED current must be R4 refs
    # when the State triplet is PREARCH (no old canonical fallback).
    _dm022_verify_current_r4(repo_root, cfg, state, current)
    prior = _prior_artifacts(repo_root, cfg, state)
    artifacts = _merge_artifacts(prior, current)
    current_impl = core.repository_commit_sha(repo_root)

    with runtime_tool.current_stage_basis_override():
        _validate_stage_semantics(repo_root, cfg, state, profile_path, profile, artifacts, current, current_impl, state_path)

    # DM022 prepublish: re-verify readiness before publishing the report.
    _dm022_require_ready(repo_root, state_path)
    current_contract = core.contract_identity(repo_root, cfg, state["research_profile"], state["publication_profile"])
    report = {
        "schema_version": "2.0-rc1",
        "check_id": "CORE_STAGE_CONTRACT",
        "status": "PASS",
        "issue_id": state["issue_id"],
        "from_state": state["lifecycle_state"],
        "to_state": cfg["orchestration"]["stage_plan"][state["lifecycle_state"]]["next_state"],
        "production_state": {"path": _rel(repo_root, state_path), "sha256": core.sha256_file(state_path)},
        "production_profile": {"path": _rel(repo_root, profile_path), "sha256": core.sha256_file(profile_path)},
        "implementation_commit_sha": current_impl,
        "contract": current_contract,
        "artifacts": sorted((_authority(repo_root, name, path) for name, path in current.items()), key=lambda row: row["name"]),
        "recorded_at": core.iso_utc(recorded_at),
    }
    if output_path.exists():
        raise StageValidationError(f"refusing to overwrite stage validation report: {output_path}")
    core.write_json(output_path, report)
    return output_path


def _parse_artifacts(values: list[str]) -> dict[str, Path]:
    result: dict[str, Path] = {}
    for value in values:
        if "=" not in value:
            raise StageValidationError("--artifact must use NAME=PATH")
        name, raw = value.split("=", 1)
        if not name or not raw or name in result:
            raise StageValidationError("--artifact names/paths must be unique and non-empty")
        result[name] = Path(raw)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--config", default=str(core.DEFAULT_CONFIG))
    parser.add_argument("--state", required=True)
    parser.add_argument("--artifact", action="append", default=[])
    parser.add_argument("--output", required=True)
    parser.add_argument("--recorded-at")
    args = parser.parse_args()
    root = Path(args.repo_root).resolve()
    cfg_path = Path(args.config)
    if not cfg_path.is_absolute():
        cfg_path = root / cfg_path
    state_path = Path(args.state)
    if not state_path.is_absolute():
        state_path = root / state_path
    output = Path(args.output)
    if not output.is_absolute():
        output = root / output
    artifacts = {name: (path if path.is_absolute() else root / path) for name, path in _parse_artifacts(args.artifact).items()}
    now = core.parse_instant(args.recorded_at) if args.recorded_at else datetime.now(timezone.utc)
    try:
        path = validate_stage(root, core.load_json(cfg_path), state_path, artifacts, output, now)
        print(path)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
