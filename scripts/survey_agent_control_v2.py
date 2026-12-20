#!/usr/bin/env python3
"""Agent-first production control for Survey Production Core v2.

ChatGPT is the research/editorial operator. This module provides the minimum
repository control needed to make that work resumable and provenance-aware:

- one compact Stage Checkpoint per local/model-assisted lifecycle transition;
- per-stage implementation/contract provenance, allowing reviewed tool upgrades;
- direct exact-byte Architecture Review and Publication Preview approvals;
- no Action Spec / Handoff / Action Result ceremony on the normal local path.

Every local Stage Checkpoint also carries one deterministic CORE_STAGE_CONTRACT
result produced by the compact stage validator.  The controller independently
checks that result against the exact State/Profile/contract/tool/artifact basis;
a same-named or fabricated PASS file is not sufficient to advance lifecycle.

Richer workflow/reconciliation authority remains appropriate at external and
irreversible boundaries such as public Release.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from copy import deepcopy
from datetime import datetime, timezone
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from scripts import survey_drafting_v2 as drafting
from scripts import survey_production_v2 as core
from scripts import survey_publication_v2 as publication
from scripts import survey_publication_set_v2 as pubset
from scripts import survey_quality_v2 as quality
from scripts import survey_reader_publication_v2 as reader
from scripts import survey_reader_surface_gate_v2 as surface_gate
from scripts import survey_research_authority_v2 as low
from scripts import survey_review_attention_v2 as review_attention
from scripts import survey_schema_v2 as schema_gate

CHECKPOINT_SCHEMA = Path("schemas/stage-checkpoint-v2.schema.json")
STATE_SCHEMA = Path("schemas/survey-production-state.schema.json")
REVALIDATION_SCHEMA = Path("schemas/publication-surface-revalidation.schema.json")
REVALIDATION_BASENAME = "publication-surface-revalidation"
REVALIDATION_REASON_CLASSES = {"REVIEWED_CORE_CHANGE"}
EDITORIAL_REASON_CLASSES = {"REVIEWED_EDITORIAL_CORRECTION"}
EDITORIAL_ACTIVATION_KIND = "EDITORIAL_PUBLICATION_ACTIVATION_V1"
VERSIONED_REASON_CLASSES = {"REVIEWED_VERSIONED_CORE_RENEWAL"}
VERSIONED_ACTIVATION_KIND = "VERSIONED_RENEWAL_ACTIVATION_V1"
VERSIONED_SET_KIND = "VERSIONED_RENEWAL_SET_V1"
VERSIONED_SET_STATUS = "SEALED_INERT"
ACTIVE_PUBLICATION_ROLES_7 = (
    "reader-manuscript",
    "validated-source",
    "publication-pdf",
    "quality-regression-bundle",
    "semantic-review",
    "visual-review",
    "reader-surface-gate",
)
REVALIDATION_CHAIN_LIMIT = 32
REVIEW_KINDS = {"DETERMINISTIC", "AGENT_RESEARCH", "AGENT_EDITORIAL", "AGENT_VISUAL"}
CORE_STAGE_REVIEW_ID = "CORE_STAGE_CONTRACT"
RELEASE_RECONCILIATION_REVIEW_ID = "RELEASE_EXACT_BYTE_RECONCILIATION"
# DM022 pre-Architecture accepted-upstream correction (B ordinary-consumer side).
# Upstream research node only; never publication activation. See contract a345
# INCLUDING S11, pre-code ROOT INCLUDING S5, R4 40-row map, R6 17-site roles.
DM022_PREARCH_KIND = "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1"
DM022_PREARCH_REASON = "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION"
DM022_PREARCH_OPERATION = ("EVIDENCE_REVIEWED", "EVIDENCE_REVIEWED")
DM022_PREARCH_PRODUCER_BOUNDARY = ("CANDIDATES_NORMALIZED", "EVIDENCE_REVIEWED")
DM022_PREARCH_CHECKPOINTS = ("evidence", "materiality", "completeness")
DM022_PREARCH_ARTIFACT_NAMES = (
    "evidence-acceptance",
    "edition-views-acceptance",
    "materiality-ledger",
    "profile-completeness",
)
DM022_PREARCH_PROOF_CHECK_ID = "DM022_SUPERSESSION_PROOF"
# Seven canonical unaccepted downstream slots (decision S11.1), relative to
# validated Profile source_root. The runner audit slot is included.
DM022_SEVEN_SLOTS = (
    "candidate-matrix-v2.json",
    "candidate-selection-v2.json",
    "architecture-v2.json",
    "architecture-review-summary-v2.json",
    "architecture-review-attention-v2.json",
    "orchestration/v2/interactive/selection-architecture-input.json",
    "orchestration/v2/interactive/selection-architecture-audit.json",
)


def _is_prearchitecture_record(record: Any) -> bool:
    """Pure discriminator for the typed PREARCH research node (no file IO).

    Strict schema field is `reason` (not `reason_class`). Classification read
    precedes role admission; parsing valid never confers permission to stand
    in for validation/freeze/release/selection. Caller expected
    role/producer admission is enforced separately.
    """
    return (
        isinstance(record, dict)
        and record.get("kind") == DM022_PREARCH_KIND
        and record.get("reason") == DM022_PREARCH_REASON
    )


def _dm022_pinned_family(repo_root: Path, state: dict[str, Any]) -> str:
    """Strict pinned-record family (no triplet heuristic, no fallback).

    Reloads the pinned evidence checkpoint and inspects the strict typed
    family. Healthy LEGACY same-triplet states return LEGACY. Malformed
    records raise (fail closed, never fall back to the other branch).
    Diagnostic only; never grants write permission (caller producer
    readiness separate).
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


def _dm022_state_kind(state: dict[str, Any]) -> str:
    """Deprecated triplet heuristic: do not use for routing.

    Preserved for backward-compatible tests only. Routing must use
    _dm022_pinned_family(repo_root, state) with strict pinned-record
    classification. This heuristic returns PREARCH_CANDIDATE on same-triplet
    shape alone and misroutes healthy LEGACY same-triplet states.
    """
    prov = state.get("checkpoint_provenance", {})
    if not isinstance(prov, dict):
        return "LEGACY"
    refs = [prov.get(name) for name in DM022_PREARCH_CHECKPOINTS]
    if any(not isinstance(r, dict) or set(r) != {"path", "sha256"} for r in refs):
        return "LEGACY"
    paths = {str(r["path"]) for r in refs}  # type: ignore[index]
    shas = {str(r["sha256"]) for r in refs}  # type: ignore[index]
    if len(paths) != 1 or len(shas) != 1:
        return "LEGACY"
    return "PREARCH_CANDIDATE"


def _require_dm022_ready(repo_root: Path, state_path: Path) -> None:
    """Ordinary-producer readiness gate (passive, via required LOW).

    Entry + prepublish on every mutating caller. ANY guard present refuses
    with DM022_TRANSITION_ACTIVE; active PREARCH additionally requires exact
    completion consistency (COPY-derived expectedAfter, not LIVE equality).
    LOW is a required G76 dependency: direct static call, no optional
    fallback. No agent.validate_agent_state call here (no recursion); HIGH
    operational eligibility is separate.
    """
    low.require_research_operation_ready(repo_root, state_path)


def _require_no_dm022_guard_by_root(source_root: Path) -> None:
    """Passive guard-absence check derived from Profile source_root."""
    low.require_no_active_guard(source_root)


def _is_editorial_record(record: dict[str, Any]) -> bool:
    return (
        isinstance(record, dict)
        and record.get("reason_class") in EDITORIAL_REASON_CLASSES
        and record.get("kind") == EDITORIAL_ACTIVATION_KIND
    )


def _is_legacy_record(record: dict[str, Any]) -> bool:
    return (
        isinstance(record, dict)
        and record.get("reason_class") in REVALIDATION_REASON_CLASSES
        and "kind" not in record
    )


def _validate_prearchitecture_record_content(
    record: dict[str, Any], checkpoint: str
) -> list[str]:
    """Strict PREARCH branch predicates for one expected research checkpoint.

    Caller supplies expected checkpoint in {evidence, materiality,
    completeness}; parsing valid never authorizes validation/freeze/release
    or selection. Enforces kind/reason/operation/producer_boundary, exact
    3-checkpoint set, 4 NamedRef artifacts with same-record triplet, lineage
    (parent_checkpoint/original_anchor/supersedes), SELF digest and sole
    DM022_SUPERSESSION_PROOF deterministic review. History/lifecycle fields
    remain forward-truthful; forward schema is unchanged.
    """
    errors: list[str] = []
    if checkpoint not in DM022_PREARCH_CHECKPOINTS:
        return [f"DM022_WRONG_FAMILY for {checkpoint}: PREARCH refused outside upstream research roles"]
    if not _is_prearchitecture_record(record):
        return [f"DM022_WRONG_FAMILY for {checkpoint}: not a PREARCH record"]
    # Strict schema exact objects (no from/to or list aliases).
    if record.get("operation") != {"from_state": "EVIDENCE_REVIEWED", "to_state": "EVIDENCE_REVIEWED"}:
        errors.append("PREARCH operation must be exactly {from_state:EVIDENCE_REVIEWED,to_state:EVIDENCE_REVIEWED}")
    if record.get("producer_boundary") != {"from_state": "CANDIDATES_NORMALIZED", "to_state": "EVIDENCE_REVIEWED"}:
        errors.append("PREARCH producer_boundary must be exactly {from_state:CANDIDATES_NORMALIZED,to_state:EVIDENCE_REVIEWED}")
    checkpoints = record.get("checkpoints")
    if not isinstance(checkpoints, list) or sorted(checkpoints) != sorted(DM022_PREARCH_CHECKPOINTS):
        errors.append("PREARCH checkpoints must be exactly [evidence, materiality, completeness]")
    artifacts = record.get("artifacts")
    if not isinstance(artifacts, list):
        errors.append("PREARCH artifacts must be an array of 4 NamedRefs")
    else:
        names = [row.get("name") for row in artifacts if isinstance(row, dict)]
        if sorted(names) != sorted(DM022_PREARCH_ARTIFACT_NAMES):
            errors.append("PREARCH artifacts must be exactly the 4 research NamedRefs")
        for row in artifacts:
            if not isinstance(row, dict) or set(row) != {"name", "path", "sha256"}:
                errors.append(f"PREARCH artifact shape invalid: {row!r}" if isinstance(row, dict) else "PREARCH artifact row invalid")
                continue
            if not isinstance(row.get("path"), str) or not row.get("path").strip():
                errors.append(f"PREARCH artifact path invalid: {row.get('name')}")
            sha = row.get("sha256")
            if not isinstance(sha, str) or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
                errors.append(f"PREARCH artifact sha invalid: {row.get('name')}")
    # Same-record triplet is enforced by the caller comparing the three State
    # provenance refs; here require lineage fields exist.
    for key in ("parent_checkpoint", "original_anchor", "supersedes"):
        if key not in record:
            errors.append(f"PREARCH lineage missing: {key}")
    # Selected schema: reviews[].result is SizedRef {path,sha256,byte_count}
    # (not 2-key ArtifactRef). Strict exact keys, no foreign keys; byte_count
    # is int >= 1 (bool excluded). File rehash/size is enforced path-side in
    # _validate_core_stage_report and via the A3 4-path checker before any
    # authority consumer; this pure branch enforces shape only.
    reviews = record.get("reviews")
    if not isinstance(reviews, list) or len(reviews) != 1:
        errors.append("PREARCH requires exactly one DM022_SUPERSESSION_PROOF review")
    else:
        review = reviews[0]
        if not isinstance(review, dict) or review.get("check_id") != DM022_PREARCH_PROOF_CHECK_ID:
            errors.append("PREARCH review must be DM022_SUPERSESSION_PROOF")
        elif review.get("kind") != "DETERMINISTIC" or review.get("status") != "PASS":
            errors.append("DM022_SUPERSESSION_PROOF must be a deterministic PASS review")
        else:
            result = review.get("result")
            if not isinstance(result, dict) or set(result) != {"path", "sha256", "byte_count"}:
                errors.append("DM022_SUPERSESSION_PROOF result must be SizedRef {path,sha256,byte_count}")
            else:
                if not isinstance(result.get("path"), str) or not result["path"].strip():
                    errors.append("DM022_SUPERSESSION_PROOF result path invalid")
                sha = result.get("sha256")
                if not isinstance(sha, str) or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
                    errors.append("DM022_SUPERSESSION_PROOF result sha invalid")
                bc = result.get("byte_count")
                if not isinstance(bc, int) or isinstance(bc, bool) or bc < 1:
                    errors.append("DM022_SUPERSESSION_PROOF result byte_count must be int >= 1")
    # New CP bindings: SIZED vs ArtifactRef per selected schema (exact keys,
    # no inferred names, no generic subset).
    for _sized_key in ("before_state", "request", "retention_plan", "proof", "decision", "report"):
        _ref = record.get(_sized_key)
        if not isinstance(_ref, dict) or set(_ref) != {"path", "sha256", "byte_count"}:
            errors.append(f"PREARCH {_sized_key} must be SizedRef {{path,sha256,byte_count}}")
            continue
        _bc = _ref.get("byte_count")
        if not isinstance(_bc, int) or isinstance(_bc, bool) or _bc < 1:
            errors.append(f"PREARCH {_sized_key} byte_count must be int >= 1")
    _before_cp = record.get("before_checkpoint")
    if not isinstance(_before_cp, dict) or set(_before_cp) != {"evidence", "materiality", "completeness"}:
        errors.append("PREARCH before_checkpoint must be {evidence,materiality,completeness} ArtifactRefs")
    else:
        for _k in ("evidence", "materiality", "completeness"):
            _r = _before_cp.get(_k)
            if not isinstance(_r, dict) or set(_r) != {"path", "sha256"}:
                errors.append(f"PREARCH before_checkpoint.{_k} must be ArtifactRef {{path,sha256}}")
    for _art_key in ("parent_checkpoint", "original_anchor", "profile"):
        _r = record.get(_art_key)
        if not isinstance(_r, dict) or set(_r) != {"path", "sha256"}:
            errors.append(f"PREARCH {_art_key} must be ArtifactRef {{path,sha256}}")
    # Forward lifecycle/history/gates are never rewritten by this record; the
    # record must not claim from/to forward transition fields.
    for forbidden in ("from_state", "to_state"):
        if forbidden in record:
            errors.append(f"PREARCH record must not carry forward field: {forbidden}")
    return errors


def _validate_prearchitecture_core_proof(
    repo_root: Path,
    checkpoint_path: Path,
    record: dict[str, Any],
) -> list[str]:
    """Validate the bound proof/report/digest chain via LOW detached proof.

    Selected LOW signature is
    `check_supersession_record_from_paths(repo_root, checkpoint_path,
    report_path, before_copy_path) -> list[str]`. Paths are derived from the
    actual pinned checkpoint record and its revision retention mapping; no
    caller proof dict is trusted. The record is crossbound before use
    (same-record shape already checked by the caller; report/before refs must
    exist with exact shapes here). No State validation, no guard read, no
    recursion.
    """
    # Crossbind the pinned record before deriving paths: report + revision
    # refs must exist with exact shapes; malformed records refuse here.
    report_ref = record.get("report")
    if not isinstance(report_ref, dict) or set(report_ref) != {"path", "sha256", "byte_count"}:
        return ["PREARCH report ref shape invalid: expected SizedRef {path,sha256,byte_count}"]
    revision_root = record.get("revision_root")
    if not isinstance(revision_root, str) or not revision_root.strip() or ".." in revision_root:
        return ["PREARCH revision_root invalid"]
    report_path = repo_root / str(report_ref["path"])
    before_copy_path = repo_root / str(revision_root).rstrip("/") / "retention" / "state-before.json"
    result = low.check_supersession_record_from_paths(
        repo_root, Path(checkpoint_path), Path(report_path), Path(before_copy_path)
    )
    if isinstance(result, list):
        return [str(item) for item in result]
    return ["PREARCH detached proof returned non-list"]


def _is_renewal_record(record: dict[str, Any]) -> bool:
    """Exact renewal pair discriminator (new activation only, renewal-only branch).

    Matches exactly (kind=VERSIONED_RENEWAL_ACTIVATION_V1,
    reason_class=REVIEWED_VERSIONED_CORE_RENEWAL). Used for renewal-only new
    branches; not a blind rename target.
    """
    return (
        isinstance(record, dict)
        and record.get("reason_class") in VERSIONED_REASON_CLASSES
        and record.get("kind") == VERSIONED_ACTIVATION_KIND
    )


def _is_versioned_record(record: dict[str, Any]) -> bool:
    """Versioned predecessor discriminator (both explicit activation pairs).

    Per ROOT§2: recognizes BOTH explicit versioned kind/reason pairs through
    exact two-branch dispatch, not arbitrary reasons as editorial:
    old EDITORIAL (kind=EDITORIAL_PUBLICATION_ACTIVATION_V1,
    reason_class=REVIEWED_EDITORIAL_CORRECTION) and new RENEWAL
    (kind=VERSIONED_RENEWAL_ACTIVATION_V1,
    reason_class=REVIEWED_VERSIONED_CORE_RENEWAL).
    _is_renewal_record above is renewal-only; this is editorial|renewal.
    Legacy/schema original shapes preserved; callers needing renewal-only
    must use _is_renewal_record explicitly.
    """
    return _is_editorial_record(record) or _is_renewal_record(record)


def _is_versioned_seal(seal: dict[str, Any]) -> bool:
    """Exact versioned seal pair discriminator (set only)."""
    return (
        isinstance(seal, dict)
        and seal.get("kind") == VERSIONED_SET_KIND
        and seal.get("status") == VERSIONED_SET_STATUS
    )


def _record_sequence(path_value: str) -> int | None:
    name = Path(path_value).name
    prefix = REVALIDATION_BASENAME + "-r"
    suffix = ".json"
    if not name.startswith(prefix) or not name.endswith(suffix):
        return None
    middle = name[len(prefix):-len(suffix)]
    if not middle.isdigit() or (len(middle) > 1 and middle.startswith("0")):
        return None
    try:
        return int(middle)
    except ValueError:
        return None


def _check_editorial_rows(
    repo_root: Path, cfg: dict[str, Any], state: dict[str, Any],
    record: dict[str, Any], prior_record: dict[str, Any], *, live: bool,
) -> list[str]:
    """Editorial branch: 15-role seal table binding, no second active table.

    Delegates file/hash/schema/retained-COPY/digest work to the low-level
    identity layer (pubset) which uses only schema/low-level primitives.
    Checks here: seal binding, table shape, prior-checkpoint binding, anchor
    shape, no fake legacy rows, no second active-role table. Full
    retained-COPY/digest per-link proofs run in the chain walk and head
    resolve via pubset.validate_activation_record on exact record files, so
    every linked activation is proved, not table-checked only. Historical reads
    use retained State COPY, never live-State hash equality.
    """
    errors: list[str] = []
    # Authoritative low-level seal check (15 files, bundle refs, cross-bindings).
    # Full activation proofs run per-link in the chain walk and at the head via
    # pubset.validate_activation_record on exact files; this row check covers
    # table binding in all cases.
    try:
        set_ref = record.get("set_ref")
        if not isinstance(set_ref, dict):
            return ["editorial activation set_ref fields invalid"]
        seal = pubset.validate_seal(repo_root, repo_root / set_ref["path"])
    except (ValueError, OSError) as exc:
        return [f"editorial activation seal invalid: {exc}"]
    # No second active-role table: seal is the single selection table (exactly 15).
    if not isinstance(seal.get("roles"), dict) or set(seal["roles"]) != set(pubset.PUBLICATION_ROLES_15):
        errors.append("editorial activation carries second active-role table or wrong role set")
    # No fake legacy rows: editorial record must not contain legacy row keys.
    for legacy_key in ("superseded_artifacts", "preserved_artifacts", "validation"):
        if legacy_key in record:
            errors.append(f"editorial activation must not carry legacy row table: {legacy_key}")
    # before_state/supersedes/before-candidate/digest agreement via low level.
    # Full digest + retained-COPY proof runs inside validate_activation_record;
    # here re-verify the record file itself through pubset when its path is
    # known to the caller chain (live/historical both use retained COPY, never
    # live-State equality). If the record path cannot be re-derived here, the
    # chain loader (_check_revalidation_chain / _resolve) already calls pubset
    # with the exact file; this row check covers table binding only.
    if record.get("prior_checkpoint") != (state.get("checkpoint_provenance") or {}).get("validation"):
        errors.append("editorial activation does not bind the original validation checkpoint")
    # Anchor equality: recorded anchor must equal chain-derived identity.
    # Caller chain supplies full chronological chain; here check shape only.
    # Full equality is enforced in _resolve_publication_revalidation via pubset.
    anchor = record.get("canonical_anchor")
    if not isinstance(anchor, dict) or anchor.get("kind") not in ("VALIDATION_CHECKPOINT", "LEGACY_REVALIDATION"):
        errors.append("editorial activation canonical_anchor kind invalid")
    # Live mode additionally requires seal bytes present (already hash-verified
    # in validate_seal with live=True semantics: files must exist now).
    if live:
        try:
            pubset.validate_seal(repo_root, repo_root / set_ref["path"])
        except ValueError as exc:
            errors.append(f"editorial activation live seal drift: {exc}")
    return errors


def _check_versioned_rows(
    repo_root: Path, cfg: dict[str, Any], state: dict[str, Any],
    record: dict[str, Any], prior_record: dict[str, Any], *, live: bool,
) -> list[str]:
    """Versioned branch: renewal basis/proof/set bindings via HIST leaf.

    Delegates file/hash/schema/retained-COPY/digest work to the low-level
    versioned branch (pubset) which calls historian structurally only (no
    full source-proof/current-authority recursion). Checks here: seal binding,
    no fake legacy row tables, prior-checkpoint/anchor shape, retained COPY
    live. Full E/T + chain/anchor + observed==supported proofs run per-link
    via pubset.validate_activation_record (HIST leaf). Existing full public
    State validation remains in HIGH.
    """
    errors: list[str] = []
    try:
        set_ref = record.get("set_ref")
        basis_ref = record.get("renewal_basis_ref")
        proof_ref = record.get("renewal_proof_ref")
        if not isinstance(set_ref, dict) or not isinstance(basis_ref, dict) or not isinstance(proof_ref, dict):
            return ["versioned activation set/basis/proof ref fields invalid"]
        seal = pubset.validate_seal(repo_root, repo_root / set_ref["path"])
        if not _is_versioned_seal(seal):
            errors.append("versioned activation seal is not versioned branch")
    except (ValueError, OSError) as exc:
        return [f"versioned activation seal invalid: {exc}"]
    if not isinstance(seal.get("roles"), dict) or set(seal.get("roles")) != set(pubset.PUBLICATION_ROLES_15):
        errors.append("versioned activation carries wrong role set")
    for legacy_key in ("superseded_artifacts", "preserved_artifacts", "validation"):
        if legacy_key in record:
            errors.append(f"versioned activation must not carry legacy row table: {legacy_key}")
    # Required renewal links (no nulls for renewal).
    for key in ("supersedes", "before_candidate_ref", "before_state_ref", "retained_copy_ref"):
        if record.get(key) is None:
            errors.append(f"versioned activation missing required {key} (no null for renewal)")
    if record.get("prior_checkpoint") != (state.get("checkpoint_provenance") or {}).get("validation"):
        errors.append("versioned activation does not bind the original validation checkpoint")
    anchor = record.get("canonical_anchor")
    if not isinstance(anchor, dict) or anchor.get("kind") not in ("VALIDATION_CHECKPOINT", "LEGACY_REVALIDATION"):
        errors.append("versioned activation canonical_anchor kind invalid")
    # Renewal basis/proof refs must be live now (E live original/COPY).
    for ref_name in ("renewal_basis_ref", "renewal_proof_ref"):
        ref = record.get(ref_name)
        if isinstance(ref, dict):
            try:
                pubset.sha256_repo_file(repo_root, ref["path"], f"versioned activation {ref_name}")
            except ValueError as exc:
                errors.append(f"versioned activation {ref_name} drift: {exc}")
    if live:
        try:
            pubset.validate_seal(repo_root, repo_root / set_ref["path"])
        except ValueError as exc:
            errors.append(f"versioned activation live seal drift: {exc}")
    return errors


class AgentControlError(ValueError):
    pass


@dataclass(frozen=True)
class _PendingPublicationBasis:
    """Checked, disk-bound read context; never an active authority."""

    root: str
    state_path: str
    state_sha256: str
    config_sha256: str
    head: str
    validation_ref_sha256: str
    replacements: tuple[tuple[str, str, str, str, int], ...]
    preserved: tuple[tuple[str, str, str], ...]
    predecessor_path: str | None
    predecessor_sha256: str | None


def _pending_replacements(basis: _PendingPublicationBasis | None) -> dict[tuple[str, str], str]:
    if basis is None:
        return {}
    return {(name, path): new for name, path, _old, new, _size in basis.replacements}


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _rel(repo_root: Path, path: Path, label: str) -> str:
    root = repo_root.resolve()
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(root))
    except ValueError as exc:
        raise AgentControlError(f"{label} must be repository-local: {path}") from exc


def _authority(repo_root: Path, path: Path, label: str) -> dict[str, str]:
    rel = _rel(repo_root, path, label)
    try:
        digest = pubset.sha256_repo_file(repo_root, rel, label)
    except ValueError as exc:
        raise AgentControlError(f"{label} missing, aliased, or unsafe: {rel}: {exc}") from exc
    return {"path": rel, "sha256": digest}


def _named_authority(repo_root: Path, name: str, path: Path) -> dict[str, str]:
    if not isinstance(name, str) or not name.strip():
        raise AgentControlError("artifact name must be non-empty")
    return {"name": name, **_authority(repo_root, path, f"stage artifact {name}")}


def _profile_and_source(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> tuple[Path, dict[str, Any], Path]:
    profile_ref = state.get("profile")
    if not isinstance(profile_ref, dict) or set(profile_ref) != {"path", "sha256"}:
        raise AgentControlError("state.profile authority fields invalid")
    try:
        digest = pubset.sha256_repo_file(repo_root, profile_ref["path"], "state.profile.path")
    except ValueError as exc:
        raise AgentControlError(f"Production Profile bytes differ from initialized State authority: {exc}") from exc
    if digest != profile_ref.get("sha256"):
        raise AgentControlError("Production Profile bytes differ from initialized State authority")
    profile_path = pubset.resolve_raw_path(repo_root, profile_ref["path"], "state.profile.path")
    try:
        profile = pubset.load_json_strict(repo_root, profile_ref["path"], "Production Profile")
    except ValueError as exc:
        raise AgentControlError(f"Production Profile unreadable: {exc}") from exc
    errors = core.validate_profile(profile, cfg)
    if errors:
        raise AgentControlError("Production Profile invalid under current tool: " + "; ".join(errors))
    if profile.get("issue_id") != state.get("issue_id"):
        raise AgentControlError("Production Profile/State issue identity mismatch")
    if profile.get("research_profile") != state.get("research_profile") or profile.get("publication_profile") != state.get("publication_profile"):
        raise AgentControlError("Production Profile/State Profile identity mismatch")
    if profile.get("contract") != state.get("contract"):
        raise AgentControlError("Production State no longer binds its initialization Profile contract")
    try:
        source_root = pubset.resolve_raw_dir(repo_root, profile["paths"]["source_root"], "paths.source_root", require_exists=False)
    except (KeyError, TypeError, ValueError) as exc:
        raise AgentControlError(f"Production Profile source_root invalid: {exc}") from exc
    return profile_path, profile, source_root


def _expected_completed_checkpoints(cfg: dict[str, Any], lifecycle: str) -> set[str]:
    index = core.LIFECYCLE.index(lifecycle)
    result: set[str] = set()
    for state_name in core.LIFECYCLE[:index]:
        stage = cfg["orchestration"]["stage_plan"].get(state_name)
        if isinstance(stage, dict):
            result.update(stage.get("checkpoints", []))
    return result


def _producer_for_checkpoint(cfg: dict[str, Any], checkpoint: str) -> tuple[str, str] | None:
    for from_state, stage in cfg["orchestration"]["stage_plan"].items():
        if checkpoint in stage.get("checkpoints", []):
            return from_state, stage["next_state"]
    return None


def _artifact_map(rows: list[dict[str, Any]]) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    for row in rows:
        name = row.get("name")
        if not isinstance(name, str) or not name or name in result:
            raise AgentControlError("Stage Checkpoint artifact names must be unique/non-empty")
        result[name] = {"name": name, "path": row.get("path"), "sha256": row.get("sha256")}
    return result


def _validate_core_stage_report(
    repo_root: Path,
    cfg: dict[str, Any],
    state: dict[str, Any],
    artifact_rows: list[dict[str, str]],
    reviews: list[dict[str, Any]],
    *,
    state_path: Path | None = None,
    expected_contract: dict[str, Any] | None = None,
    expected_implementation_sha: str | None = None,
) -> None:
    # DM022 new-kind branch: bypass CORE_STAGE_CONTRACT lifecycle match ONLY
    # inside the PREARCH branch. Historical/legacy path retains exact old
    # predicates; forging old lifecycle fields for a PREARCH record refuses.
    _dm022_matches = [row for row in reviews if row.get("check_id") == DM022_PREARCH_PROOF_CHECK_ID]
    if _dm022_matches:
        if len(_dm022_matches) != 1 or len(reviews) != 1:
            raise AgentControlError("PREARCH record requires exactly one DM022_SUPERSESSION_PROOF review")
        _preview = _dm022_matches[0]
        if _preview.get("kind") != "DETERMINISTIC" or _preview.get("status") != "PASS":
            raise AgentControlError("DM022_SUPERSESSION_PROOF must be a deterministic PASS review")
        # Selected schema: reviews[].result is SizedRef {path,sha256,byte_count}
        # (not 2-key ArtifactRef). Exact keys, no foreign keys; byte_count is
        # int >= 1 with file rehash + size check. Legacy CORE_STAGE_CONTRACT
        # below keeps its old 2-key shape unchanged.
        _result_ref = _preview.get("result")
        if not isinstance(_result_ref, dict) or set(_result_ref) != {"path", "sha256", "byte_count"}:
            raise AgentControlError("DM022_SUPERSESSION_PROOF result must be SizedRef {path,sha256,byte_count}")
        _bc = _result_ref.get("byte_count")
        if not isinstance(_bc, int) or isinstance(_bc, bool) or _bc < 1:
            raise AgentControlError("DM022_SUPERSESSION_PROOF result byte_count must be int >= 1")
        try:
            _result_abs = pubset.resolve_raw_path(repo_root, _result_ref["path"], "DM022_SUPERSESSION_PROOF result")
        except ValueError as exc:
            raise AgentControlError(f"DM022_SUPERSESSION_PROOF result authority drift: {exc}") from exc
        try:
            if pubset.sha256_repo_file(repo_root, _result_ref["path"], "DM022_SUPERSESSION_PROOF result") != _result_ref.get("sha256"):
                raise AgentControlError("DM022_SUPERSESSION_PROOF result authority drift")
            if _result_abs.stat().st_size != _result_ref.get("byte_count"):
                raise AgentControlError("DM022_SUPERSESSION_PROOF result byte_count mismatch")
            _proof_doc = pubset.load_json_strict(repo_root, _result_ref["path"], "DM022_SUPERSESSION_PROOF result")
        except ValueError as exc:
            raise AgentControlError(f"DM022_SUPERSESSION_PROOF result authority drift: {exc}") from exc
        if not isinstance(_proof_doc, dict):
            raise AgentControlError("DM022_SUPERSESSION_PROOF result fields invalid")
        # SELF + artifact re-hash: proof must bind the same four artifact
        # names; full content proof is owned by LOW detached validators.
        _proof_artifacts = _proof_doc.get("artifacts") if isinstance(_proof_doc.get("artifacts"), list) else _proof_doc.get("proposed_artifacts")
        if isinstance(_proof_artifacts, dict):
            _proof_names = sorted(_proof_artifacts.keys())
            if _proof_names != sorted(DM022_PREARCH_ARTIFACT_NAMES):
                raise AgentControlError("DM022_SUPERSESSION_PROOF artifact set must be exactly the 4 research refs")
        elif isinstance(_proof_artifacts, list):
            _proof_names = sorted([r.get("name") for r in _proof_artifacts if isinstance(r, dict)])
            if _proof_names != sorted(DM022_PREARCH_ARTIFACT_NAMES):
                raise AgentControlError("DM022_SUPERSESSION_PROOF artifact set must be exactly the 4 research refs")
        # Never accept a mixed CORE_STAGE_CONTRACT + PREARCH proof.
        if any(row.get("check_id") == CORE_STAGE_REVIEW_ID for row in reviews):
            raise AgentControlError("PREARCH record must not carry CORE_STAGE_CONTRACT")
        return
    matches = [row for row in reviews if row.get("check_id") == CORE_STAGE_REVIEW_ID]
    if len(matches) != 1:
        raise AgentControlError("local Stage Checkpoint requires exactly one CORE_STAGE_CONTRACT review")
    review = matches[0]
    if review.get("kind") != "DETERMINISTIC" or review.get("status") != "PASS":
        raise AgentControlError("CORE_STAGE_CONTRACT must be a deterministic PASS review")
    result_ref = review.get("result")
    if not isinstance(result_ref, dict) or set(result_ref) != {"path", "sha256"}:
        raise AgentControlError("CORE_STAGE_CONTRACT requires deterministic result authority")
    try:
        if pubset.sha256_repo_file(repo_root, result_ref["path"], "CORE_STAGE_CONTRACT result") != result_ref.get("sha256"):
            raise AgentControlError("CORE_STAGE_CONTRACT result authority drift")
        report = pubset.load_json_strict(repo_root, result_ref["path"], "CORE_STAGE_CONTRACT result")
    except ValueError as exc:
        raise AgentControlError(f"CORE_STAGE_CONTRACT result authority drift: {exc}") from exc
    required = {
        "schema_version", "check_id", "status", "issue_id", "from_state", "to_state",
        "production_state", "production_profile", "implementation_commit_sha", "contract",
        "artifacts", "recorded_at",
    }
    if not isinstance(report, dict) or set(report) != required:
        raise AgentControlError("CORE_STAGE_CONTRACT result fields invalid")
    if report.get("schema_version") != "2.0-rc1" or report.get("check_id") != CORE_STAGE_REVIEW_ID or report.get("status") != "PASS":
        raise AgentControlError("CORE_STAGE_CONTRACT result identity/status invalid")
    stage = cfg["orchestration"]["stage_plan"].get(state["lifecycle_state"])
    if not isinstance(stage, dict):
        raise AgentControlError(f"no stage configured for {state['lifecycle_state']}")
    if (
        report.get("issue_id") != state.get("issue_id")
        or report.get("from_state") != state.get("lifecycle_state")
        or report.get("to_state") != stage.get("next_state")
    ):
        raise AgentControlError("CORE_STAGE_CONTRACT lifecycle/issue basis mismatch")
    profile_path, _, _ = _profile_and_source(repo_root, cfg, state)
    expected_profile = {"path": _rel(repo_root, profile_path, "Production Profile"), "sha256": core.sha256_file(profile_path)}
    if report.get("production_profile") != expected_profile:
        raise AgentControlError("CORE_STAGE_CONTRACT Production Profile authority mismatch")
    report_state = report.get("production_state")
    if not isinstance(report_state, dict) or set(report_state) != {"path", "sha256"}:
        raise AgentControlError("CORE_STAGE_CONTRACT Production State authority fields invalid")
    if state_path is not None:
        expected_state = {"path": _rel(repo_root, state_path, "Production State"), "sha256": core.sha256_file(state_path)}
        if report_state != expected_state:
            raise AgentControlError("CORE_STAGE_CONTRACT Production State authority mismatch")
    else:
        path = core.repo_local_path(repo_root, report_state["path"], "historical CORE_STAGE_CONTRACT State")
        if path.resolve() != core.repo_local_path(repo_root, expected_profile["path"], "Production Profile").parent.joinpath(cfg["state_authority"]["authoritative_filename"]).resolve():
            raise AgentControlError("historical CORE_STAGE_CONTRACT State path is not canonical")
    contract = expected_contract or core.contract_identity(
        repo_root, cfg, state["research_profile"], state["publication_profile"]
    )
    if report.get("contract") != contract:
        raise AgentControlError("CORE_STAGE_CONTRACT contract identity mismatch")
    implementation = expected_implementation_sha
    if implementation is None:
        implementation = report.get("implementation_commit_sha")
    if report.get("implementation_commit_sha") != implementation:
        raise AgentControlError("CORE_STAGE_CONTRACT implementation identity mismatch")
    try:
        core.parse_instant(str(report.get("recorded_at", "")))
    except ValueError as exc:
        raise AgentControlError("CORE_STAGE_CONTRACT recorded_at invalid") from exc
    report_artifacts = report.get("artifacts")
    if not isinstance(report_artifacts, list):
        raise AgentControlError("CORE_STAGE_CONTRACT artifacts must be an array")
    if _artifact_map(report_artifacts) != _artifact_map(artifact_rows):
        raise AgentControlError("CORE_STAGE_CONTRACT artifacts differ from Stage Checkpoint artifacts")


def _validate_release_reconciliation_review(
    repo_root: Path,
    cfg: dict[str, Any],
    state: dict[str, Any],
    artifacts: list[dict[str, Any]],
    reviews: list[dict[str, Any]],
) -> None:
    matches = [row for row in reviews if row.get("check_id") == RELEASE_RECONCILIATION_REVIEW_ID]
    if len(matches) != 1:
        raise AgentControlError(f"Release Stage Checkpoint requires exactly one {RELEASE_RECONCILIATION_REVIEW_ID} review")
    review = matches[0]
    if review.get("kind") != "DETERMINISTIC" or review.get("status") != "PASS":
        raise AgentControlError(f"{RELEASE_RECONCILIATION_REVIEW_ID} must be a deterministic PASS review")
    result_ref = review.get("result")
    if not isinstance(result_ref, dict) or set(result_ref) != {"path", "sha256"}:
        raise AgentControlError(f"{RELEASE_RECONCILIATION_REVIEW_ID} requires deterministic result authority")
    record_path = _revalidation_row_path(repo_root, result_ref["path"], f"{RELEASE_RECONCILIATION_REVIEW_ID} result")
    if pubset.sha256_repo_file(repo_root, result_ref["path"], f"{RELEASE_RECONCILIATION_REVIEW_ID} result") != result_ref.get("sha256"):
        raise AgentControlError(f"{RELEASE_RECONCILIATION_REVIEW_ID} result authority drift")
    try:
        release = publication.validate_release_record(repo_root, record_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        raise AgentControlError(f"invalid Release Record authority: {exc}") from exc
    if release.get("issue_id") != state.get("issue_id"):
        raise AgentControlError("Release Record issue_id mismatch")
    artifact_map = _artifact_map(artifacts)
    release_art = artifact_map.get("release-record")
    if not release_art or release_art.get("path") != result_ref["path"] or release_art.get("sha256") != result_ref["sha256"]:
        raise AgentControlError("release-record artifact does not match RELEASE_EXACT_BYTE_RECONCILIATION result")
    merge_art = artifact_map.get("merge-verification")
    if not merge_art:
        raise AgentControlError("Release Stage Checkpoint missing merge-verification artifact")
    if release.get("merge_verification_path") != merge_art.get("path") or release.get("merge_verification_sha256") != merge_art.get("sha256"):
        raise AgentControlError("Release Record does not bind Stage Checkpoint merge-verification authority")


def _validate_checkpoint_record(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any], checkpoint: str, authority: dict[str, Any], revalidation: dict[str, Any] | None = None, pending_basis: _PendingPublicationBasis | None = None) -> list[str]:
    errors: list[str] = []
    if not isinstance(authority, dict) or set(authority) != {"path", "sha256"}:
        return [f"checkpoint {checkpoint} provenance fields invalid"]
    try:
        if pubset.sha256_repo_file(repo_root, authority["path"], f"checkpoint {checkpoint}") != authority.get("sha256"):
            return [f"checkpoint {checkpoint} provenance SHA drift"]
        # DM022 generic classification before expected role: required LOW
        # typed loader dispatches PREARCH vs LEGACY explicitly. A malformed
        # PREARCH record never falls back to legacy; it refuses here. Valid
        # PREARCH parse never authorizes validation/freeze/release/selection;
        # caller expected checkpoint + boundary admission applies below.
        abs_checkpoint = pubset.resolve_raw_path(repo_root, authority["path"], f"checkpoint {checkpoint}")
        fam = low.load_typed_checkpoint_record(repo_root, abs_checkpoint)
        if isinstance(fam, dict) and fam.get("family") == "PREARCH":
            precord = fam.get("record")
            if not isinstance(precord, dict):
                return [f"checkpoint {checkpoint} PREARCH record unreadable"]
            if checkpoint not in DM022_PREARCH_CHECKPOINTS:
                return [f"DM022_WRONG_FAMILY for {checkpoint}: PREARCH refused outside upstream research roles"]
            perrs = _validate_prearchitecture_record_content(precord, checkpoint)
            if perrs:
                return perrs
            # Same-record triplet: all three research provenances must
            # reference this same typed record.
            prov = state.get("checkpoint_provenance", {})
            triplet = [prov.get(name) for name in DM022_PREARCH_CHECKPOINTS]
            if any(not isinstance(r, dict) or set(r) != {"path", "sha256"} for r in triplet):
                return [f"checkpoint {checkpoint} PREARCH triplet shape invalid"]
            if len({(r.get("path"), r.get("sha256")) for r in triplet}) != 1:  # type: ignore[union-attr]
                return [f"checkpoint {checkpoint} PREARCH triplet mismatch: evidence/materiality/completeness must reference the same record"]
            if precord.get("issue_id") != state.get("issue_id"):
                return [f"checkpoint {checkpoint} PREARCH issue identity mismatch"]
            # Full artifact proof via required 4-path checker (derived from
            # the pinned record, not a caller proof dict).
            return _validate_prearchitecture_core_proof(repo_root, abs_checkpoint, precord)
        record = pubset.load_and_validate_json_strict(
            repo_root, authority["path"], repo_root / CHECKPOINT_SCHEMA, label=f"Stage Checkpoint {checkpoint}"
        )
        # A PREARCH record reaching the legacy schema path must refuse as the
        # wrong family even though it parses as JSON (R6 row 4/14/17 etc.).
        if isinstance(record, dict) and record.get("kind") == DM022_PREARCH_KIND:
            return [f"DM022_WRONG_FAMILY for {checkpoint}: PREARCH refused at legacy Stage Checkpoint path"]
    except ValueError as exc:
        return [str(exc)]
    producer = _producer_for_checkpoint(cfg, checkpoint)
    if producer is None:
        return [f"checkpoint {checkpoint} has no lifecycle producer"]
    from_state, to_state = producer
    if record.get("issue_id") != state.get("issue_id"):
        errors.append(f"checkpoint {checkpoint} issue identity mismatch")
    if record.get("from_state") != from_state or record.get("to_state") != to_state:
        errors.append(f"checkpoint {checkpoint} lifecycle producer mismatch")
    if checkpoint not in record.get("checkpoints", []):
        errors.append(f"checkpoint {checkpoint} missing from Stage Checkpoint record")
    superseded: dict[tuple[str, str], str] = {}
    if revalidation is not None and _is_versioned_record(revalidation):
        # Editorial active projection: original canonical checkpoint templates
        # are historical and never rewritten; active roles resolve via the seal
        # table (pubset), not via superseded mapping. For the ORIGINAL
        # validation checkpoint, materialized canonical files are checked
        # against the chain-derived anchor's cumulative effective canonical7
        # (latest legacy effective when legacy precedes the first activation,
        # else the original validation seven) -- never the raw original SHA
        # when legacy R1 has moved the live bytes. New active set refs are
        # checked separately via low selection/seal. Other checkpoints keep
        # no superseded allowance here, even when authority.path ==
        # prior_checkpoint.path. No research role rebind, no drift bypass.
        if checkpoint == "validation":
            try:
                _selection = pubset.resolve_publication_selection(repo_root, cfg, state)
            except ValueError as exc:
                return [f"checkpoint {checkpoint} anchored selection invalid: {exc}"]
            if _selection.get("mode") != "VERSIONED_ACTIVE":
                return [f"checkpoint {checkpoint} editorial requires versioned active selection"]
            _canonical7 = _selection.get("canonical7")
            if not isinstance(_canonical7, dict) or set(_canonical7) != set(ACTIVE_PUBLICATION_ROLES_7):
                return [f"checkpoint {checkpoint} anchored canonical7 invalid"]
            for _aname, _arow in _canonical7.items():
                if not isinstance(_arow, dict):
                    return [f"checkpoint {checkpoint} anchored canonical row invalid: {_aname}"]
                if set(_arow) != {"path", "sha256", "byte_count", "origin"}:
                    return [f"checkpoint {checkpoint} anchored canonical row shape invalid: {_aname}"]
                if not isinstance(_arow.get("path"), str) or not isinstance(_arow.get("sha256"), str):
                    return [f"checkpoint {checkpoint} anchored canonical row invalid: {_aname}"]
                superseded[(_aname, _arow["path"])] = _arow["sha256"]
        else:
            superseded = {}
    elif revalidation is not None and authority.get("path") == revalidation.get("prior_checkpoint", {}).get("path"):
        superseded = {
            (row.get("name"), row.get("path")): row.get("new_sha256")
            for row in revalidation.get("superseded_artifacts", [])
        }
    if pending_basis is not None and checkpoint == "validation":
        superseded = _pending_replacements(pending_basis)
    for artifact in record.get("artifacts", []):
        try:
            resolved = _revalidation_row_path(repo_root, artifact["path"], f"checkpoint artifact {artifact['name']}")
        except AgentControlError as exc:
            errors.append(str(exc))
            continue
        expected = superseded.get((artifact.get("name"), artifact.get("path")), artifact.get("sha256"))
        try:
            if pubset.sha256_repo_file(repo_root, artifact["path"], f"checkpoint artifact {artifact['name']}") != expected:
                errors.append(f"Stage Checkpoint artifact drift: {artifact.get('name')}")
        except ValueError as exc:
            errors.append(str(exc))
            continue
    for row in record.get("reviews", []):
        if row.get("kind") == "DETERMINISTIC":
            result = row.get("result")
            if not isinstance(result, dict):
                errors.append(f"deterministic review lacks result authority: {row.get('check_id')}")
                continue
            try:
                _revalidation_row_path(repo_root, result["path"], f"review result {row.get('check_id')}")
                if pubset.sha256_repo_file(repo_root, result["path"], f"review result {row.get('check_id')}") != result.get("sha256"):
                    errors.append(f"deterministic review result drift: {row.get('check_id')}")
            except AgentControlError as exc:
                errors.append(str(exc))
                continue
    historical_state = dict(state)
    historical_state["lifecycle_state"] = from_state
    try:
        _validate_core_stage_report(
            repo_root,
            cfg,
            historical_state,
            record.get("artifacts", []),
            record.get("reviews", []),
            expected_contract=record.get("contract"),
            expected_implementation_sha=record.get("implementation", {}).get("repository_commit_sha"),
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        errors.append(str(exc))
    if from_state == "FROZEN":
        try:
            _validate_release_reconciliation_review(
                repo_root,
                cfg,
                historical_state,
                record.get("artifacts", []),
                record.get("reviews", []),
            )
        except (AgentControlError, OSError, ValueError, json.JSONDecodeError) as exc:
            errors.append(str(exc))
    return errors


def validate_agent_state(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> list[str]:
    """Strict public State validation; pending publication is never active State."""
    return _validate_agent_state(repo_root, cfg, state)


def _validate_agent_state(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any], pending_basis: _PendingPublicationBasis | None = None) -> list[str]:
    """Validate resumable State without globally pinning the edition tool commit.

    State.contract and State.implementation preserve initialization provenance.
    Each completed stage separately pins the implementation and current contract
    used at that boundary through its Stage Checkpoint record.
    """
    errors: list[str] = []
    if pending_basis is not None:
        errors.extend(_verify_pending_binding(repo_root, cfg, state, pending_basis))
        if errors:
            return errors
    try:
        schema_gate.validate_instance(state, repo_root / STATE_SCHEMA, label="Production State")
    except ValueError as exc:
        return [str(exc)]
    if state.get("lifecycle_state") not in core.LIFECYCLE:
        return ["Production State lifecycle_state invalid"]
    try:
        _, profile, source_root = _profile_and_source(repo_root, cfg, state)
    except (OSError, ValueError, KeyError) as exc:
        return [str(exc)]

    legacy = state.get("legacy_compatibility", {})
    try:
        legacy_path = core.repo_local_path(repo_root, legacy["legacy_state_path"], "legacy_state_path")
    except (KeyError, TypeError, ValueError) as exc:
        errors.append(str(exc))
    else:
        present = legacy_path.is_file()
        digest = core.sha256_file(legacy_path) if present else None
        if present != legacy.get("legacy_state_present") or digest != legacy.get("legacy_state_sha256"):
            errors.append("legacy compatibility artifact changed after v2 initialization")

    expected = _expected_completed_checkpoints(cfg, state["lifecycle_state"])
    if state.get("human_gates", {}).get("publication_preview") == "approved":
        expected.add("publication_preview")
    if pending_basis is None:
        revalidation, revalidation_errors = resolve_active_publication_revalidation(repo_root, cfg, state)
    else:
        revalidation = None
        _predecessor, revalidation_errors = _resolve_publication_revalidation(repo_root, cfg, state, live=False)
    errors.extend(revalidation_errors)
    checkpoints = state.get("machine_checkpoints", {})
    provenance = state.get("checkpoint_provenance", {})
    for name in core.CHECKPOINTS:
        wanted = "passed" if name in expected else "pending"
        if checkpoints.get(name) != wanted:
            errors.append(f"Production State checkpoint {name}={checkpoints.get(name)!r}; expected {wanted!r}")
        authority = provenance.get(name)
        if name == "publication_preview" and wanted == "passed":
            if not isinstance(authority, dict):
                errors.append("Publication Preview checkpoint lacks approval provenance")
            else:
                approval_path = source_root / cfg["state_authority"]["publication_preview_approval_path"]
                if authority.get("path") != _rel(repo_root, approval_path, "Publication Preview approval"):
                    errors.append("Publication Preview checkpoint provenance path is not canonical")
                elif not approval_path.is_file() or core.sha256_file(approval_path) != authority.get("sha256"):
                    errors.append("Publication Preview checkpoint approval provenance drift")
                else:
                    try:
                        publication.validate_preview_approval(repo_root, approval_path, issue_id=state["issue_id"])
                    except ValueError as exc:
                        errors.append(str(exc))
                if state.get("human_gates", {}).get("publication_preview") == "approved":
                    human = state.get("human_gate_provenance", {}).get("publication_preview")
                    if human != authority:
                        errors.append("Human Preview and checkpoint approval authorities disagree")
        elif wanted == "passed":
            if authority is None:
                errors.append(f"passed checkpoint lacks Stage Checkpoint provenance: {name}")
            else:
                errors.extend(_validate_checkpoint_record(repo_root, cfg, state, name, authority, revalidation, pending_basis))
        elif authority is not None:
            errors.append(f"pending checkpoint must not carry provenance: {name}")

    index = core.LIFECYCLE.index(state["lifecycle_state"])
    history = state.get("history")
    if not isinstance(history, list) or len(history) != index + 1:
        errors.append("Production State history length must exactly match lifecycle position")
    else:
        previous: datetime | None = None
        for row_index, row in enumerate(history):
            expected_to = core.LIFECYCLE[row_index]
            expected_from = None if row_index == 0 else core.LIFECYCLE[row_index - 1]
            if not isinstance(row, dict) or row.get("from") != expected_from or row.get("to") != expected_to:
                errors.append(f"Production State history[{row_index}] lifecycle path invalid")
                continue
            sha = row.get("repository_commit_sha")
            if not isinstance(sha, str) or len(sha) != 40 or any(c not in "0123456789abcdef" for c in sha):
                errors.append(f"Production State history[{row_index}] implementation SHA invalid")
            try:
                instant = core.parse_instant(str(row.get("recorded_at", "")))
                if previous is not None and instant < previous:
                    errors.append("Production State history timestamps must be monotonic")
                previous = instant
            except ValueError:
                errors.append(f"Production State history[{row_index}].recorded_at invalid")

    gate_provenance = state.get("human_gate_provenance", {})
    current_index = core.LIFECYCLE.index(state["lifecycle_state"])
    arch_index = core.LIFECYCLE.index("ARCHITECTURE_ESTABLISHED")
    arch_status = state.get("human_gates", {}).get("architecture_review")
    arch_auth = gate_provenance.get("architecture_review")
    if current_index < arch_index and arch_status != "pending":
        errors.append("Architecture Review cannot resolve before ARCHITECTURE_ESTABLISHED")
    if current_index > arch_index and arch_status != "approved":
        errors.append("post-Architecture lifecycle requires approved Architecture Review")
    if arch_status == "pending":
        if arch_auth is not None:
            errors.append("pending Architecture Review must not carry provenance")
    else:
        approval_path = source_root / cfg["state_authority"]["architecture_approval_path"]
        if not isinstance(arch_auth, dict) or arch_auth.get("path") != _rel(repo_root, approval_path, "Architecture approval"):
            errors.append("resolved Architecture Review lacks canonical approval provenance")
        elif not approval_path.is_file() or core.sha256_file(approval_path) != arch_auth.get("sha256"):
            errors.append("Architecture approval provenance drift")
        elif arch_status == "approved":
            architecture = source_root / "architecture-v2.json"
            summary = source_root / "architecture-review-summary-v2.json"
            if not architecture.is_file() or not summary.is_file():
                errors.append("approved Architecture Review lacks canonical review bytes")
            else:
                try:
                    approval = core.load_json(approval_path)
                    approval_errors = drafting.validate_architecture_approval(approval, architecture, summary, state["issue_id"])
                    errors.extend(approval_errors)
                except (OSError, ValueError, json.JSONDecodeError) as exc:
                    errors.append(str(exc))

    pub_index = core.LIFECYCLE.index("RELEASE_CANDIDATE")
    pub_status = state.get("human_gates", {}).get("publication_preview")
    if current_index < pub_index and pub_status != "pending":
        errors.append("Publication Preview cannot resolve before RELEASE_CANDIDATE")
    if current_index > pub_index and pub_status != "approved":
        errors.append("post-Publication Preview lifecycle requires approved Publication Preview")

    try:
        expected_action, expected_terminal = core.derive_control_fields(state, cfg)
    except (KeyError, ValueError) as exc:
        errors.append(f"Production State controller fields cannot be derived: {exc}")
    else:
        if state.get("next_action") != expected_action:
            errors.append(f"Production State next_action drift: {state.get('next_action')!r} != {expected_action!r}")
        if state.get("terminal_reason") != expected_terminal:
            errors.append(f"Production State terminal_reason drift: {state.get('terminal_reason')!r} != {expected_terminal!r}")
    return errors


def _resolve_prearchitecture_artifact(
    repo_root: Path,
    cfg: dict[str, Any],
    state: dict[str, Any],
    checkpoint: str,
    artifact_name: str,
) -> dict[str, Any]:
    """Resolve one research artifact from the same typed PREARCH record.

    Requires the full strict LIVE State predicates (via public
    validate_agent_state which now branches to the PREARCH kind), exact
    same-record triplet across evidence/materiality/completeness, live
    re-hash of all four refs, lineage + SELF/proof digest checks via LOW,
    and View->Evidence binding. No old canonical Ledger/Completeness
    fallback after supersession: callers must not reopen old canonical
    Singleton paths once the State triplet is PREARCH.
    """
    if checkpoint not in DM022_PREARCH_CHECKPOINTS:
        raise AgentControlError(
            f"DM022_WRONG_FAMILY for {checkpoint}: PREARCH refused outside upstream research roles"
        )
    if artifact_name not in DM022_PREARCH_ARTIFACT_NAMES:
        raise AgentControlError(
            f"DM022_WRONG_FAMILY for {checkpoint}: unknown research artifact {artifact_name}"
        )
    state_errors = validate_agent_state(repo_root, cfg, state)
    if state_errors:
        raise AgentControlError(
            "Production State invalid before PREARCH artifact resolution: " + "; ".join(state_errors)
        )
    provenance = state.get("checkpoint_provenance", {})
    triplet = [provenance.get(name) for name in DM022_PREARCH_CHECKPOINTS]
    if any(not isinstance(ref, dict) or set(ref) != {"path", "sha256"} for ref in triplet):
        raise AgentControlError("PREARCH triplet provenance fields invalid")
    paths = {(ref.get("path"), ref.get("sha256")) for ref in triplet}  # type: ignore[union-attr]
    if len(paths) != 1:
        raise AgentControlError("PREARCH triplet mismatch: evidence/materiality/completeness must reference the same record")
    authority = provenance.get(checkpoint)
    assert isinstance(authority, dict)
    checkpoint_path = pubset.resolve_raw_path(repo_root, authority["path"], f"checkpoint {checkpoint}")
    fam = low.load_typed_checkpoint_record(repo_root, checkpoint_path)
    if not isinstance(fam, dict) or fam.get("family") != "PREARCH":
        raise AgentControlError(f"DM022_WRONG_FAMILY for {checkpoint}: expected PREARCH research record")
    record = fam.get("record")
    if not isinstance(record, dict):
        raise AgentControlError(f"checkpoint {checkpoint} PREARCH record unreadable")
    content_errors = _validate_prearchitecture_record_content(record, checkpoint)
    if content_errors:
        raise AgentControlError(f"checkpoint {checkpoint} PREARCH authority invalid: " + "; ".join(content_errors))
    proof_errors = _validate_prearchitecture_core_proof(repo_root, checkpoint_path, record)
    if proof_errors:
        raise AgentControlError(f"checkpoint {checkpoint} PREARCH proof invalid: " + "; ".join(proof_errors))
    matches = [row for row in record.get("artifacts", []) if isinstance(row, dict) and row.get("name") == artifact_name]
    if len(matches) != 1:
        raise AgentControlError(f"PREARCH record must contain exactly one {artifact_name} artifact")
    artifact = matches[0]
    try:
        artifact_path = pubset.resolve_raw_path(repo_root, artifact.get("path"), f"PREARCH artifact {artifact_name}")
    except ValueError as exc:
        raise AgentControlError(f"PREARCH artifact {artifact_name} missing, aliased, or unsafe: {exc}") from exc
    try:
        actual_sha = pubset.sha256_repo_file(repo_root, artifact.get("path"), f"PREARCH artifact {artifact_name}")
    except ValueError as exc:
        raise AgentControlError(f"PREARCH artifact {artifact_name} unreadable: {exc}") from exc
    if actual_sha != artifact.get("sha256"):
        raise AgentControlError(f"PREARCH artifact SHA drift: {artifact_name}")
    return {
        "checkpoint": checkpoint,
        "checkpoint_path": checkpoint_path,
        "checkpoint_authority": deepcopy(authority),
        "checkpoint_record": record,
        "artifact": deepcopy(artifact),
        "artifact_path": artifact_path,
    }


def resolve_checkpoint_artifact(
    repo_root: Path,
    cfg: dict[str, Any],
    state: dict[str, Any],
    checkpoint: str,
    artifact_name: str,
) -> dict[str, Any]:
    return _resolve_checkpoint_artifact(repo_root, cfg, state, checkpoint, artifact_name)


def _resolve_checkpoint_artifact(
    repo_root: Path,
    cfg: dict[str, Any],
    state: dict[str, Any],
    checkpoint: str,
    artifact_name: str,
    pending_basis: _PendingPublicationBasis | None = None,
) -> dict[str, Any]:
    """Resolve one exact artifact adopted by a passed Stage Checkpoint.

    A content-addressed artifact directory is historical storage, not active
    authority.  Active authority is the artifact explicitly carried by the
    State-bound Stage Checkpoint.  This resolver centralizes that rule for
    downstream helpers and fails closed on every ambiguous or drifted link.
    """
    # DM022 role gate: generic classification before expected role. A PREARCH
    # record supplied as validation/freeze/release (or unrelated selection)
    # checkpoint must refuse as wrong family even though it parses. Every ref
    # is reloaded via file/path + live re-hash + schema; no caller dict
    # authority, no fallback swallowing.
    if checkpoint in ("validation", "freeze", "release", "publication_preview"):
        peek_prov = state.get("checkpoint_provenance", {}).get(checkpoint)
        if isinstance(peek_prov, dict) and set(peek_prov) == {"path", "sha256"}:
            peek_path = pubset.resolve_raw_path(repo_root, peek_prov["path"], f"checkpoint {checkpoint}")
            peek_fam = low.load_typed_checkpoint_record(repo_root, peek_path)
            if isinstance(peek_fam, dict) and peek_fam.get("family") == "PREARCH":
                raise AgentControlError(
                    f"DM022_WRONG_FAMILY for {checkpoint}: PREARCH refused at validation/freeze/release path"
                )
    if checkpoint not in core.CHECKPOINTS:
        # PREARCH upstream research checkpoints are resolved via the dedicated
        # four-ref resolver below, not via this legacy single-artifact path.
        # Unknown names (including selection labels) refuse here.
        raise AgentControlError(f"unsupported checkpoint: {checkpoint}")
    if not isinstance(artifact_name, str) or not artifact_name.strip():
        raise AgentControlError("checkpoint artifact name must be non-empty")
    if pending_basis is not None and checkpoint == "validation":
        raise AgentControlError("pending publication cannot resolve validation output as upstream authority")
    # DM022 upstream dispatch: generic classification first. Evidence /
    # materiality / completeness with one of the 4 research NamedRefs whose
    # pinned record classifies as PREARCH resolves through the typed
    # same-record path with full artifact proof. Malformed PREARCH never
    # falls back to legacy; legacy family falls through below.
    if checkpoint in DM022_PREARCH_CHECKPOINTS and artifact_name in DM022_PREARCH_ARTIFACT_NAMES:
        probe_prov = state.get("checkpoint_provenance", {}).get(checkpoint)
        if isinstance(probe_prov, dict) and set(probe_prov) == {"path", "sha256"}:
            probe_path = pubset.resolve_raw_path(repo_root, probe_prov["path"], f"checkpoint {checkpoint}")
            probe_fam = low.load_typed_checkpoint_record(repo_root, probe_path)
            if isinstance(probe_fam, dict) and probe_fam.get("family") == "PREARCH":
                return _resolve_prearchitecture_artifact(repo_root, cfg, state, checkpoint, artifact_name)

    state_errors = _validate_agent_state(repo_root, cfg, state, pending_basis)
    if state_errors:
        raise AgentControlError(
            "Production State invalid before checkpoint artifact resolution: "
            + "; ".join(state_errors)
        )

    if state.get("machine_checkpoints", {}).get(checkpoint) != "passed":
        raise AgentControlError(f"checkpoint {checkpoint} is not passed")
    provenance = state.get("checkpoint_provenance", {})
    authority = provenance.get(checkpoint)
    if not isinstance(authority, dict):
        raise AgentControlError(f"checkpoint {checkpoint} requires exactly one provenance authority")

    # Resolve the active revalidation basis for anchor-aware validation: the
    # checkpoint is validated with its proper legacy revalidation anchor (or
    # editorial guard), and only then may the seven publication roles project
    # to the active seal. Never the original checkpoint without revalidation.
    if pending_basis is None:
        active_revalidation, active_errors = _resolve_publication_revalidation(repo_root, cfg, state, live=True)
    else:
        active_revalidation, active_errors = _resolve_publication_revalidation(repo_root, cfg, state, live=False)
    if active_errors:
        raise AgentControlError(
            f"checkpoint {checkpoint} active revalidation invalid: " + "; ".join(active_errors)
        )
    checkpoint_errors = _validate_checkpoint_record(
        repo_root, cfg, state, checkpoint, authority, active_revalidation, pending_basis
    )
    if checkpoint_errors:
        raise AgentControlError(
            f"checkpoint {checkpoint} authority invalid: " + "; ".join(checkpoint_errors)
        )
    checkpoint_path = pubset.resolve_raw_path(repo_root, authority["path"], f"checkpoint {checkpoint}")
    try:
        checkpoint_record = pubset.load_and_validate_json_strict(
            repo_root, authority["path"], repo_root / CHECKPOINT_SCHEMA, label=f"Stage Checkpoint {checkpoint}"
        )
    except ValueError as exc:
        raise AgentControlError(f"checkpoint {checkpoint} authority invalid: {exc}") from exc
    producer = _producer_for_checkpoint(cfg, checkpoint)
    if producer is None:
        raise AgentControlError(f"checkpoint {checkpoint} has no lifecycle producer")
    producer_stage = cfg["orchestration"]["stage_plan"].get(producer[0])
    if not isinstance(producer_stage, dict) or set(checkpoint_record["checkpoints"]) != set(
        producer_stage.get("checkpoints", [])
    ):
        raise AgentControlError(
            f"checkpoint {checkpoint} checkpoint set does not match its lifecycle stage"
        )
    try:
        _artifact_map(checkpoint_record["artifacts"])
    except (KeyError, TypeError) as exc:
        raise AgentControlError(
            f"checkpoint {checkpoint} artifact authority is malformed"
        ) from exc
    matches = [
        row for row in checkpoint_record["artifacts"]
        if row.get("name") == artifact_name
    ]
    if len(matches) != 1:
        raise AgentControlError(
            f"checkpoint {checkpoint} must contain exactly one {artifact_name} artifact; "
            f"found {len(matches)}"
        )
    artifact = matches[0]
    try:
        artifact_path = _revalidation_row_path(repo_root, artifact.get("path"), f"checkpoint artifact {artifact_name}")
    except AgentControlError as exc:
        raise AgentControlError(f"checkpoint artifact {artifact_name} missing, aliased, or unsafe: {artifact.get('path')}: {exc}") from exc
    try:
        actual_sha = pubset.sha256_repo_file(repo_root, artifact.get("path"), f"checkpoint artifact {artifact_name}")
    except ValueError as exc:
        raise AgentControlError(f"checkpoint artifact {artifact_name} unreadable: {artifact.get('path')}: {exc}") from exc
    if actual_sha != artifact.get("sha256"):
        raise AgentControlError(
            f"checkpoint artifact {artifact_name} SHA drift: {artifact.get('path')}"
        )
    # Versioned active projection (seven publication roles only): the checkpoint
    # above was validated with its proper legacy revalidation anchor (or the
    # editorial guard for versioned mode), and the selection below revalidates
    # seal, anchor, digest and chain. Only then do the seven roles project to
    # the active seal. Other checkpoint roles retain their historical semantics
    # (no research/Architecture/Draft rebinding). Raw historical inspection
    # remains available via direct checkpoint record read.
    if checkpoint == "validation" and artifact_name in ACTIVE_PUBLICATION_ROLES_7:
        try:
            selection = pubset.resolve_publication_selection(repo_root, cfg, state)
        except ValueError as exc:
            raise AgentControlError(f"active publication selection invalid: {exc}") from exc
        if selection.get("mode") == "VERSIONED_ACTIVE":
            active_row = selection.get("effective7", {}).get(artifact_name)
            if not isinstance(active_row, dict):
                raise AgentControlError(f"active publication selection missing {artifact_name}")
            try:
                active_path = pubset.resolve_publication_artifact_path(repo_root, cfg, state, artifact_name)
            except ValueError as exc:
                raise AgentControlError(f"active publication artifact unresolvable: {exc}") from exc
            # Historical + active identity already checked above (canonical row
            # drift-free) and in pubset (seal hash/bytes/anchor). Return active
            # projection with identical envelope; historical bytes stay pinned.
            return {
                "checkpoint": checkpoint,
                "checkpoint_path": checkpoint_path,
                "checkpoint_authority": deepcopy(authority),
                "checkpoint_record": checkpoint_record,
                "artifact": {"name": artifact_name, "path": active_row.get("path"), "sha256": active_row.get("sha256")},
                "artifact_path": active_path,
            }
    return {
        "checkpoint": checkpoint,
        "checkpoint_path": checkpoint_path,
        "checkpoint_authority": deepcopy(authority),
        "checkpoint_record": checkpoint_record,
        "artifact": deepcopy(artifact),
        "artifact_path": artifact_path,
    }


def resolve_active_evidence_views(
    repo_root: Path,
    cfg: dict[str, Any],
    state: dict[str, Any],
) -> dict[str, Any]:
    """Resolve the active Evidence and Edition View pair from one checkpoint.

    Historical accepted directories may contain any number of immutable runs;
    only the exact artifacts named by the State-bound checkpoint are eligible.
    The View acceptance must also bind that exact Evidence acceptance,
    preventing a cross-run join. Structural selection uses the supplied State
    dict after its existing facade checks; full file/schema/content proof runs
    through LOW without a caller-verified token or current-State recursion.
    Existing historical adapters keep retained-bytes behavior; this facade
    preserves actual caller compatibility per coordination clarification.
    """
    # DM022: generic classification before expected role. When the pinned
    # evidence record classifies as PREARCH, resolve all four refs from that
    # same record (no old canonical Ledger/Completeness fallback). Malformed
    # PREARCH never falls back to legacy. Legacy path below is byte-identical
    # to the prior revision.
    prov = state.get("checkpoint_provenance", {}).get("evidence")
    if isinstance(prov, dict) and set(prov) == {"path", "sha256"}:
        ev_path = pubset.resolve_raw_path(repo_root, prov["path"], "checkpoint evidence")
        fam = low.load_typed_checkpoint_record(repo_root, ev_path)
        if isinstance(fam, dict) and fam.get("family") == "PREARCH":
            four = resolve_active_research_four_refs(repo_root, cfg, state)
            return {
                "evidence": four["evidence"],
                "views": four["views"],
                "evidence_path": four["evidence_path"],
                "views_path": four["views_path"],
            }
    evidence = resolve_checkpoint_artifact(
        repo_root, cfg, state, "evidence", "evidence-acceptance"
    )
    views = resolve_checkpoint_artifact(
        repo_root, cfg, state, "evidence", "edition-views-acceptance"
    )
    if evidence["checkpoint_authority"] != views["checkpoint_authority"]:
        raise AgentControlError(
            "active Evidence and Edition View authorities must come from the same Stage Checkpoint"
        )
    try:
        view_acceptance = pubset.load_json_strict_abs(repo_root, views["artifact_path"], "active Edition View acceptance")
    except ValueError as exc:
        raise AgentControlError(f"active Edition View acceptance unreadable: {exc}") from exc
    expected_evidence_sha = pubset.sha256_repo_file(repo_root, _rel(repo_root, evidence["artifact_path"], "active Evidence acceptance"), "active Evidence acceptance")
    if view_acceptance.get("evidence_acceptance_sha256") != expected_evidence_sha:
        raise AgentControlError(
            "active Edition View acceptance does not bind the checkpoint-bound Evidence acceptance"
        )
    return {
        "evidence": evidence,
        "views": views,
        "evidence_path": evidence["artifact_path"],
        "views_path": views["artifact_path"],
    }


def resolve_active_research_four_refs(
    repo_root: Path,
    cfg: dict[str, Any],
    state: dict[str, Any],
) -> dict[str, Any]:
    """Resolve all four active research refs from the same typed record.

    Returns {family, checkpoint, artifacts(parsed), lineage, artifact_refs,
    evidence, views, ledger, completeness} plus {evidence_path, views_path,
    ledger_path, completeness_path} for caller compatibility. Requires the
    same-record triplet, live re-hash of all four via required LOW, lineage +
    SELF/proof via the 4-path checker, and View->Evidence binding. Refuses
    mixed triplets and split authority. After adoption, callers must not
    reopen old canonical Ledger/Completeness.
    """
    evidence = _resolve_prearchitecture_artifact(repo_root, cfg, state, "evidence", "evidence-acceptance")
    views = _resolve_prearchitecture_artifact(repo_root, cfg, state, "evidence", "edition-views-acceptance")
    # Materiality Ledger and Completeness live at versioned R paths carried by
    # the same PREARCH record; resolve through their own checkpoint roles.
    ledger = _resolve_prearchitecture_artifact(repo_root, cfg, state, "materiality", "materiality-ledger")
    comp = _resolve_prearchitecture_artifact(repo_root, cfg, state, "completeness", "profile-completeness")
    # Authorities are dicts (unhashable); compare canonical path+sha tuples.
    _keys = {(a.get("path"), a.get("sha256")) for a in (evidence["checkpoint_authority"], views["checkpoint_authority"], ledger["checkpoint_authority"], comp["checkpoint_authority"])}
    if len(_keys) != 1:
        raise AgentControlError("active research four refs must come from the same PREARCH record")
    try:
        view_acceptance = pubset.load_json_strict_abs(repo_root, views["artifact_path"], "active Edition View acceptance")
    except ValueError as exc:
        raise AgentControlError(f"active Edition View acceptance unreadable: {exc}") from exc
    expected_evidence_sha = pubset.sha256_repo_file(repo_root, _rel(repo_root, evidence["artifact_path"], "active Evidence acceptance"), "active Evidence acceptance")
    if view_acceptance.get("evidence_acceptance_sha256") != expected_evidence_sha:
        raise AgentControlError("active Edition View acceptance does not bind the checkpoint-bound Evidence acceptance")
    # Selected return shape (A2-compatible): family + checkpoint record +
    # parsed artifacts + lineage + four NamedRef mapping, plus legacy
    # per-artifact envelopes/paths for existing B callers.
    checkpoint_record = evidence["checkpoint_record"]
    try:
        parsed = {
            "evidence-acceptance": pubset.load_json_strict_abs(repo_root, evidence["artifact_path"], "evidence-acceptance"),
            "edition-views-acceptance": view_acceptance,
            "materiality-ledger": pubset.load_json_strict_abs(repo_root, ledger["artifact_path"], "materiality-ledger"),
            "profile-completeness": pubset.load_json_strict_abs(repo_root, comp["artifact_path"], "profile-completeness"),
        }
    except ValueError as exc:
        raise AgentControlError(f"PREARCH parsed artifact unreadable: {exc}") from exc
    artifact_refs = {
        row["name"]: {"name": row["name"], "path": row["path"], "sha256": row["sha256"]}
        for row in checkpoint_record.get("artifacts", [])
        if isinstance(row, dict) and row.get("name") in DM022_PREARCH_ARTIFACT_NAMES
    }
    if set(artifact_refs) != set(DM022_PREARCH_ARTIFACT_NAMES):
        raise AgentControlError("PREARCH artifact_refs must be exactly the 4 NamedRefs")
    lineage = {
        "checkpoint_path": str(evidence["checkpoint_path"].resolve().relative_to(repo_root.resolve())) if evidence["checkpoint_path"].is_absolute() else str(evidence["checkpoint_path"]),
        "parent_checkpoint": checkpoint_record.get("parent_checkpoint"),
        "original_anchor": checkpoint_record.get("original_anchor"),
        "supersedes": checkpoint_record.get("supersedes", []),
        "triplet": True,
    }
    return {
        "family": "PREARCH",
        "checkpoint": checkpoint_record,
        "artifacts": parsed,
        "lineage": lineage,
        "artifact_refs": artifact_refs,
        "evidence": evidence,
        "views": views,
        "ledger": ledger,
        "completeness": comp,
        "evidence_path": evidence["artifact_path"],
        "views_path": views["artifact_path"],
        "ledger_path": ledger["artifact_path"],
        "completeness_path": comp["artifact_path"],
    }


def verify_agent_state_basis(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> None:
    errors = validate_agent_state(repo_root, cfg, state)
    if errors:
        raise AgentControlError("Production State is not safely resumable: " + "; ".join(errors))


def _revalidation_record_path(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any], sequence: int) -> Path:
    _, _, source_root = _profile_and_source(repo_root, cfg, state)
    return source_root / "publication" / "v2" / f"{REVALIDATION_BASENAME}-r{sequence}.json"


def _revalidation_existing_sequences(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> list[int]:
    _, _, source_root = _profile_and_source(repo_root, cfg, state)
    directory = source_root / "publication" / "v2"
    sequences: list[int] = []
    if not directory.is_dir():
        return sequences
    for child in sorted(directory.iterdir()):
        if child.is_symlink() or not child.is_file():
            continue
        name = child.name
        if name.startswith(REVALIDATION_BASENAME + "-r") and name.endswith(".json"):
            middle = name[len(REVALIDATION_BASENAME) + 2:-len(".json")]
            if middle.isdigit() and not middle.startswith("0") and not child.is_symlink():
                sequences.append(int(middle))
    return sorted(sequences)


def _revalidation_surface_roots(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> tuple[Path, Path]:
    _, profile, source_root = _profile_and_source(repo_root, cfg, state)
    try:
        survey_root = pubset.resolve_raw_dir(repo_root, profile["paths"]["survey_root"], "paths.survey_root", require_exists=False)
    except ValueError as exc:
        raise AgentControlError(f"Production Profile survey_root invalid: {exc}") from exc
    return source_root.resolve(), survey_root.resolve()


def _publication_revalidation_roles(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> dict[str, str]:
    """Exact configured validation artifacts, plus its canonical Reader Gate."""
    _, profile, source_root = _profile_and_source(repo_root, cfg, state)
    stage = cfg["orchestration"]["stage_plan"]["DRAFT_COMPLETE"]
    roles: dict[str, str] = {}
    for row in stage["artifacts"]:
        roles[row["name"]] = _expand_stage_path(row["path"], profile)
    roles["reader-surface-gate"] = _rel(repo_root, source_root / "publication/v2/reader-surface-gate-v2.json", "Reader Gate")
    return roles


def _pending_conditions(state: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if state.get("lifecycle_state") != "VALIDATED_DRAFT":
        errors.append("pending publication requires VALIDATED_DRAFT")
    if state.get("human_gates", {}).get("architecture_review") != "approved":
        errors.append("pending publication requires approved Architecture Review")
    if state.get("human_gates", {}).get("publication_preview") != "pending" or state.get("human_gate_provenance", {}).get("publication_preview") is not None:
        errors.append("pending publication forbids Publication Preview decision")
    if any(state.get("machine_checkpoints", {}).get(name) != "pending" for name in ("publication_preview", "freeze", "release")):
        errors.append("pending publication forbids downstream checkpoint")
    if state.get("exception_gate", {}).get("status") != "inactive":
        errors.append("pending publication forbids active Exception Gate")
    return errors


def _collect_pending_rows(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any], *, require_change: bool = True) -> tuple[tuple[tuple[str, str, str, str, int], ...], tuple[tuple[str, str, str], ...]]:
    ref = state.get("checkpoint_provenance", {}).get("validation")
    if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
        raise AgentControlError("pending publication requires exact validation checkpoint reference")
    checkpoint_path = _revalidation_row_path(repo_root, ref["path"], "pending validation checkpoint")
    if core.sha256_file(checkpoint_path) != ref["sha256"]:
        raise AgentControlError("pending validation checkpoint SHA drift")
    record = schema_gate.load_and_validate_json(checkpoint_path, repo_root / CHECKPOINT_SCHEMA, label="pending validation checkpoint")
    if record.get("issue_id") != state.get("issue_id") or record.get("from_state") != "DRAFT_COMPLETE" or record.get("to_state") != "VALIDATED_DRAFT" or "validation" not in record.get("checkpoints", []):
        raise AgentControlError("pending validation checkpoint identity/producer mismatch")
    allowed = _publication_revalidation_roles(repo_root, cfg, state)
    changed: list[tuple[str, str, str, str, int]] = []
    kept: list[tuple[str, str, str]] = []
    seen: set[tuple[str, str]] = set()
    seen_names: set[str] = set()
    for row in record["artifacts"]:
        name, raw, old = row["name"], row["path"], row["sha256"]
        key = (name, raw)
        if key in seen or name in seen_names:
            raise AgentControlError(f"pending validation checkpoint duplicate artifact: {name}")
        seen.add(key)
        seen_names.add(name)
        path = _revalidation_row_path(repo_root, raw, f"pending artifact {name}")
        current = core.sha256_file(path)
        if current == old:
            kept.append((name, raw, old))
        elif allowed.get(name) == raw:
            changed.append((name, raw, old, current, path.stat().st_size))
        else:
            raise AgentControlError(f"pending publication changed noncanonical or upstream role/path: {name}")
    if require_change and not changed:
        raise AgentControlError("pending publication requires changed publication bytes")
    return tuple(changed), tuple(kept)


def _verify_pending_binding(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any], basis: _PendingPublicationBasis) -> list[str]:
    errors = _pending_conditions(state)
    try:
        state_path = Path(basis.state_path)
        config_path = repo_root / core.DEFAULT_CONFIG
        _, _, source_root = _profile_and_source(repo_root, cfg, state)
        canonical_state = (source_root / cfg["state_authority"]["authoritative_filename"]).resolve()
        try:
            state_relative = state_path.relative_to(repo_root.resolve())
            safe_state = core.repo_local_path(repo_root, state_relative.as_posix(), "pending Production State")
        except ValueError:
            errors.append("pending publication State path is not repository-local")
        else:
            if state_path != safe_state or state_path.is_symlink() or safe_state != canonical_state:
                errors.append("pending publication State path is not canonical")
        if basis.root != str(repo_root.resolve()) or not state_path.is_file() or core.sha256_file(state_path) != basis.state_sha256 or pubset.load_json_strict_abs(repo_root, state_path, "pending Production State") != state:
            errors.append("pending publication State bytes changed")
        if core.sha256_file(config_path) != basis.config_sha256 or core.load_json(config_path) != cfg:
            errors.append("pending publication config bytes changed")
        if core.repository_commit_sha(repo_root) != basis.head:
            errors.append("pending publication implementation HEAD changed")
        ref = state.get("checkpoint_provenance", {}).get("validation")
        if not isinstance(ref, dict) or ref.get("sha256") != basis.validation_ref_sha256:
            errors.append("pending publication validation reference changed")
        changed, kept = _collect_pending_rows(repo_root, cfg, state)
        if changed != basis.replacements or kept != basis.preserved:
            errors.append("pending publication row snapshot changed")
        pointer = state.get("publication_revalidation_provenance")
        if pointer is None:
            if basis.predecessor_path is not None or basis.predecessor_sha256 is not None:
                errors.append("pending publication predecessor changed")
        elif pointer != {"path": basis.predecessor_path, "sha256": basis.predecessor_sha256}:
            errors.append("pending publication predecessor changed")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"pending publication basis cannot be rechecked: {exc}")
    return errors


def built_checked_pending_publication_basis(repo_root: Path, cfg: dict[str, Any], state_path: Path) -> _PendingPublicationBasis:
    """Build a fresh context from actual State, checkpoint and current publication files."""
    state_path = _revalidation_row_path(repo_root, _rel(repo_root, state_path, "Production State"), "Production State")
    state = pubset.load_json_strict_abs(repo_root, state_path, "Production State")
    _, _, source_root = _profile_and_source(repo_root, cfg, state)
    if state_path != (source_root / cfg["state_authority"]["authoritative_filename"]).resolve():
        raise AgentControlError("pending publication State path is not canonical")
    conditions = _pending_conditions(state)
    if conditions:
        raise AgentControlError("; ".join(conditions))
    changed, kept = _collect_pending_rows(repo_root, cfg, state)
    predecessor, predecessor_errors = _resolve_publication_revalidation(repo_root, cfg, state, live=False)
    if predecessor_errors:
        raise AgentControlError("pending publication predecessor invalid: " + "; ".join(predecessor_errors))
    pointer = state.get("publication_revalidation_provenance")
    basis = _PendingPublicationBasis(
        str(repo_root.resolve()), str(state_path), core.sha256_file(state_path),
        core.sha256_file(repo_root / core.DEFAULT_CONFIG), core.repository_commit_sha(repo_root),
        state["checkpoint_provenance"]["validation"]["sha256"], changed, kept,
        pointer["path"] if pointer else None, pointer["sha256"] if pointer else None,
    )
    errors = _validate_agent_state(repo_root, cfg, state, basis)
    if errors:
        raise AgentControlError("pending publication State invalid: " + "; ".join(errors))
    return basis


def _revalidation_row_path(repo_root: Path, raw: str, label: str) -> Path:
    try:
        return pubset.resolve_raw_path(repo_root, raw, label)
    except ValueError as exc:
        raise AgentControlError(f"{label} escapes repository, aliases, or is not a regular file: {raw}: {exc}") from exc


def _load_revalidation_record(
    repo_root: Path, ref: dict[str, Any], label: str
) -> tuple[dict[str, Any] | None, str | None]:
    """Load one revalidation record file with structural validation.

    Strict duplicate-key refusal plus schema validation, then hash binding.
    Returns (record, error). Error is a single string; None means success.
    """
    if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
        return None, f"{label} authority fields invalid"
    try:
        digest = pubset.sha256_repo_file(repo_root, ref["path"], label)
    except ValueError as exc:
        return None, f"{label} missing, aliased, or unreadable: {exc}"
    if digest != ref.get("sha256"):
        return None, f"{label} SHA mismatch"
    try:
        record = pubset.load_and_validate_json_strict(
            repo_root, ref["path"], repo_root / REVALIDATION_SCHEMA, label="Publication Surface Revalidation"
        )
    except ValueError as exc:
        return None, f"{label} invalid: {exc}"
    return record, None


def _check_immutable_revalidation_rows(
    repo_root: Path, cfg: dict[str, Any], state: dict[str, Any],
    record: dict[str, Any], prior_record: dict[str, Any],
    publication_dir: Path, survey_root: Path, *, live: bool,
) -> list[str]:
    """Check exact prior rows and QA references for active or historical records."""
    # Editorial branch: strict 15-role seal table binding (no second table,
    # no fake legacy rows). Legacy behavior preserved below. Versioned branch:
    # renewal basis/proof/set bindings via HIST leaf (no legacy row tables).
    if _is_editorial_record(record):
        return _check_editorial_rows(repo_root, cfg, state, record, prior_record, live=live)
    if _is_renewal_record(record):
        return _check_versioned_rows(repo_root, cfg, state, record, prior_record, live=live)
    if _is_legacy_record(record):
        pass
    elif record.get("reason_class") in EDITORIAL_REASON_CLASSES | VERSIONED_REASON_CLASSES:
        return ["publication revalidation branch kind invalid (unknown branch refuses)"]
    errors: list[str] = []
    prior_list = prior_record.get("artifacts", [])
    prior_rows = {(row.get("name"), row.get("path")): row for row in prior_list if isinstance(row, dict)}
    if len(prior_rows) != len(prior_list) or len({row.get("name") for row in prior_list if isinstance(row, dict)}) != len(prior_list):
        errors.append("publication revalidation prior checkpoint duplicates artifact identities")
    allowed_rows = _publication_revalidation_roles(repo_root, cfg, state)
    seen: set[tuple[str, str]] = set()
    for row in record.get("superseded_artifacts", []):
        key = (row.get("name"), row.get("path"))
        if key in seen:
            errors.append(f"publication revalidation duplicates superseded artifact: {key[0]}")
            continue
        seen.add(key)
        prior = prior_rows.get(key)
        if prior is None:
            errors.append(f"publication revalidation supersedes unknown prior artifact: {key[0]}")
            continue
        if row.get("prior_sha256") != prior.get("sha256"):
            errors.append(f"publication revalidation prior SHA mismatch: {key[0]}")
            continue
        if row.get("new_sha256") == prior.get("sha256"):
            errors.append(f"publication revalidation supersedes unchanged bytes: {key[0]}")
            continue
        if allowed_rows.get(key[0]) != key[1]:
            errors.append(f"publication revalidation role/path is not canonical: {key[0]}")
            continue
        try:
            resolved = _revalidation_row_path(repo_root, row["path"], f"revalidated artifact {key[0]}")
        except AgentControlError as exc:
            errors.append(str(exc))
            continue
        allowed = False
        for root_dir in (publication_dir, survey_root):
            try:
                resolved.resolve().relative_to(root_dir)
                allowed = True
            except ValueError:
                continue
        if not allowed:
            errors.append(f"publication revalidation escapes publication surface: {key[0]}")
            continue
        if live and core.sha256_file(resolved) != row.get("new_sha256"):
            errors.append(f"revalidated publication artifact drift: {key[0]}")
            continue
        if live and resolved.stat().st_size != row.get("byte_count"):
            errors.append(f"revalidated publication artifact byte count drift: {key[0]}")
    for row in record.get("preserved_artifacts", []):
        key = (row.get("name"), row.get("path"))
        if key in seen:
            errors.append(f"publication revalidation duplicates artifact: {key[0]}")
            continue
        seen.add(key)
        prior = prior_rows.get(key)
        if prior is None or row.get("sha256") != prior.get("sha256"):
            errors.append(f"publication revalidation preserved artifact mismatch: {key[0]}")
            continue
        try:
            resolved = _revalidation_row_path(repo_root, row["path"], f"preserved artifact {key[0]}")
        except AgentControlError as exc:
            errors.append(str(exc))
            continue
        if live and core.sha256_file(resolved) != row.get("sha256"):
            errors.append(f"preserved upstream artifact drift: {key[0]}")
    if seen != set(prior_rows):
        errors.append("publication revalidation artifact row union differs from prior checkpoint")
    effective = {
        (row["name"], row["path"]): row["new_sha256"]
        for row in record.get("superseded_artifacts", [])
    }
    effective.update({
        (row["name"], row["path"]): row["sha256"]
        for row in record.get("preserved_artifacts", [])
    })
    for label, role in (
        ("manuscript", "reader-manuscript"),
        ("quality_bundle", "quality-regression-bundle"),
        ("semantic_review", "semantic-review"),
        ("visual_review", "visual-review"),
        ("pdf", "publication-pdf"),
    ):
        ref = record.get("validation", {}).get(label)
        canonical = allowed_rows.get(role)
        if not isinstance(ref, dict) or ref.get("path") != canonical or ref.get("sha256") != effective.get((role, canonical)):
            errors.append(f"publication revalidation predecessor {label} is not bound to its artifact row")
        if label == "pdf" and isinstance(ref, dict):
            superseded_pdf = next((row for row in record.get("superseded_artifacts", []) if (row.get("name"), row.get("path")) == (role, canonical)), None)
            if superseded_pdf is not None and ref.get("byte_count") != superseded_pdf.get("byte_count"):
                errors.append("publication revalidation predecessor PDF byte count mismatch")
            if superseded_pdf is None and canonical is not None:
                try:
                    unchanged_pdf = _revalidation_row_path(repo_root, canonical, "preserved predecessor PDF")
                except AgentControlError as exc:
                    errors.append(str(exc))
                else:
                    if core.sha256_file(unchanged_pdf) == ref.get("sha256") and unchanged_pdf.stat().st_size != ref.get("byte_count"):
                        errors.append("publication revalidation predecessor preserved PDF byte count mismatch")
    return errors


def _check_revalidation_chain(
    repo_root: Path, cfg: dict[str, Any], state: dict[str, Any],
    record: dict[str, Any], prior_record: dict[str, Any],
    publication_dir: Path, survey_root: Path,
) -> list[str]:
    """Walk the immutable supersession chain; every link must exist byte-identical.

    Enforces same issue/original checkpoint, strictly increasing numeric
    sequence, nondecreasing valid timestamps, no cycles/duplicate links,
    bounded depth 32; missing/unknown branch refuses. Later legacy after
    editorial is unsupported fail-closed (not canonical fallback). Historical
    validation reads retained State copy (live=False for linked rows).
    """
    errors: list[str] = []
    seen: set[tuple[str, str]] = set()
    seen_sequences: list[int] = []
    seen_kinds: list[str] = []
    # Sequence of the head record (derived from State-pointer path when known
    # to the caller; link sequences are checked walking newest->oldest).
    # Total chain length (head plus links) is bounded by REVALIDATION_CHAIN_LIMIT.
    current: dict[str, Any] | None = record
    # Try to recover head sequence from State pointer when it points at record.
    pointer = state.get("publication_revalidation_provenance")
    if isinstance(pointer, dict) and pointer.get("path"):
        head_seq = _record_sequence(str(pointer.get("path")))
        if head_seq is not None:
            seen_sequences.append(head_seq)
            if _is_editorial_record(record):
                seen_kinds.append("editorial")
            elif _is_renewal_record(record):
                seen_kinds.append("versioned")
            elif _is_legacy_record(record):
                seen_kinds.append("legacy")
            else:
                errors.append("publication revalidation head branch unknown (missing/unknown refuses)")
                return errors
    for _ in range(REVALIDATION_CHAIN_LIMIT):
        if current is None:
            break
        link = current.get("supersedes")
        if link is None:
            break
        linked, error = _load_revalidation_record(repo_root, link, "superseded revalidation record")
        if error is not None:
            errors.append(error)
            return errors
        assert linked is not None
        link_key = (str(link.get("path", "")), str(link.get("sha256", "")))
        if link_key in seen:
            errors.append("publication revalidation supersession chain cycle")
            return errors
        seen.add(link_key)
        if linked.get("issue_id") != record.get("issue_id"):
            errors.append("publication revalidation chain issue identity mismatch")
            return errors
        if linked.get("prior_checkpoint") != record.get("prior_checkpoint"):
            errors.append("publication revalidation chain prior checkpoint mismatch")
            return errors
        # Sequence: strictly increasing numeric sequence in chronological
        # (oldest->newest) order == strictly decreasing when walking newest->oldest.
        seq = _record_sequence(str(link.get("path", "")))
        if seq is None:
            errors.append("publication revalidation chain sequence unknown (unknown branch refuses)")
            return errors
        if seen_sequences and not (seq < seen_sequences[-1]):
            errors.append("publication revalidation chain sequence must be strictly increasing")
            return errors
        seen_sequences.append(seq)
        if _is_legacy_record(linked):
            seen_kinds.append("legacy")
        elif _is_editorial_record(linked):
            seen_kinds.append("editorial")
        elif _is_renewal_record(linked):
            seen_kinds.append("versioned")
        else:
            errors.append("publication revalidation chain branch unknown (missing/unknown refuses)")
            return errors
        # Mixed chain: later legacy after editorial/versioned unsupported (head is newest).
        # seen_kinds is newest->oldest; reverse to oldest->newest for check.
        chronological_kinds = list(reversed(seen_kinds))
        for _first_kind in ("editorial", "versioned"):
            if _first_kind in chronological_kinds:
                _first = chronological_kinds.index(_first_kind)
                if any(k == "legacy" for k in chronological_kinds[_first + 1:]):
                    errors.append("mixed chain with later legacy successor unsupported (fail-closed, not canonical fallback)")
                    return errors
        try:
            linked_at = core.parse_instant(str(linked.get("recorded_at", "")))
            current_at = core.parse_instant(str(current.get("recorded_at", "")))
        except ValueError:
            errors.append("publication revalidation chain chronology invalid")
            return errors
        if linked_at > current_at:
            errors.append("publication revalidation chain chronology invalid")
            return errors
        if linked.get("reason_class") not in REVALIDATION_REASON_CLASSES | EDITORIAL_REASON_CLASSES | VERSIONED_REASON_CLASSES:
            errors.append("publication revalidation chain reason class unrecognized")
        if _is_editorial_record(linked) and linked.get("kind") != EDITORIAL_ACTIVATION_KIND:
            errors.append("publication revalidation chain editorial kind invalid")
        if _is_renewal_record(linked) and linked.get("kind") != VERSIONED_ACTIVATION_KIND:
            errors.append("publication revalidation chain versioned kind invalid")
        establishment = linked.get("establishment", {})
        for key, expected in (
            ("lifecycle", "VALIDATED_DRAFT"),
            ("architecture_review", "approved"),
            ("publication_preview", "pending"),
            ("freeze", "pending"),
            ("release", "pending"),
        ):
            if establishment.get(key) != expected:
                errors.append(f"publication revalidation chain establishment invalid: {key}")
        try:
            core.parse_instant(str(establishment.get("recorded_at", "")))
        except ValueError:
            errors.append("publication revalidation chain establishment recorded_at invalid")
        errors.extend(_check_immutable_revalidation_rows(
            repo_root, cfg, state, linked, prior_record, publication_dir, survey_root, live=False,
        ))
        if _is_versioned_record(linked):
            # Every linked activation gets the full retained-COPY/digest proof,
            # not table-only. Low module is readonly (never calls agent), so no
            # read-path recursion cycle. Versioned links use HIST leaf only.
            try:
                pubset.validate_activation_record(repo_root, link["path"])
            except ValueError as exc:
                errors.append(f"linked activation proof invalid: {exc}")
                return errors
        if errors:
            return errors
        current = linked
    else:
        errors.append("publication revalidation supersession chain too deep")
        return errors
    if current is None:
        return errors
    # Sequence uniqueness follows from strict increase; link identity from
    # (path,sha256) pairs, matching the low-level chain.
    return errors


def _check_revalidation_agreement(
    repo_root: Path, cfg: dict[str, Any], state: dict[str, Any], record: dict[str, Any]
) -> list[str]:
    """Require post-decision states to agree with Human-approved bytes.

    A revalidation record established pre-decision stays usable afterwards only
    while it binds exactly the PDF bytes the Human decisions approved. Any
    divergence (e.g. swapped live bytes with a forged consistent record) fails.
    """
    errors: list[str] = []
    # Editorial/versioned active PDF comes from the seal's publication-pdf (via
    # low-level selection), not the legacy validation.pdf. Legacy behavior
    # preserved below. Gate runs after current normal admission, separate.
    # _is_versioned_record covers both editorial and renewal predecessors.
    if _is_versioned_record(record):
        try:
            selection = pubset.resolve_publication_selection(repo_root, cfg, state)
        except ValueError as exc:
            return [f"active publication selection invalid for revalidation agreement: {exc}"]
        if selection.get("mode") != "VERSIONED_ACTIVE":
            return ["activation agreement requires versioned active selection"]
        record_pdf = (selection.get("effective7", {}).get("publication-pdf", {}) or {}).get("sha256")
    else:
        record_pdf = ((record.get("validation") or {}).get("pdf") or {}).get("sha256")
    gates = state.get("human_gates", {})
    provenance = state.get("human_gate_provenance", {})
    checkpoints = state.get("machine_checkpoints", {})
    _, _, source_root = _profile_and_source(repo_root, cfg, state)
    if gates.get("publication_preview") != "pending" or provenance.get("publication_preview") is not None:
        approval_ref = provenance.get("publication_preview")
        if not isinstance(approval_ref, dict) or set(approval_ref) != {"path", "sha256"}:
            errors.append("decided Publication Preview lacks gate provenance for revalidation agreement")
        else:
            try:
                approval_path = _revalidation_row_path(repo_root, approval_ref["path"], "Publication Preview approval")
                if pubset.sha256_repo_file(repo_root, approval_ref["path"], "Publication Preview approval") != approval_ref.get("sha256"):
                    errors.append("Publication Preview approval provenance drift for revalidation agreement")
                else:
                    try:
                        approval = pubset.load_json_strict(repo_root, approval_ref["path"], "Publication Preview approval")
                    except ValueError as exc:
                        errors.append(f"Publication Preview approval unreadable for revalidation agreement: {exc}")
                    else:
                        if (
                            approval.get("decision") != "APPROVED"
                            or approval.get("gate") != "PUBLICATION_PREVIEW"
                            or approval.get("issue_id") != state.get("issue_id")
                        ):
                            errors.append("Publication Preview approval identity invalid for revalidation agreement")
                        elif approval.get("pdf_sha256") != record_pdf:
                            errors.append("active revalidation PDF diverges from Human-approved Publication Preview bytes")
            except AgentControlError as exc:
                errors.append(str(exc))
    if checkpoints.get("freeze") == "passed":
        freeze_path = source_root / "publication" / "v2" / "freeze-record-v2.json"
        try:
            freeze = pubset.load_json_strict_abs(repo_root, freeze_path, "freeze record")
        except ValueError as exc:
            errors.append(f"freeze record unreadable for revalidation agreement: {exc}")
        else:
            if freeze.get("pdf_sha256") != record_pdf:
                errors.append("active revalidation PDF diverges from Freeze record bytes")
    if checkpoints.get("release") == "passed":
        manifest_path = source_root / "publication" / "v2" / "release-manifest-v2.json"
        try:
            manifest = pubset.load_json_strict_abs(repo_root, manifest_path, "release manifest")
        except ValueError as exc:
            errors.append(f"release manifest unreadable for revalidation agreement: {exc}")
        else:
            if manifest.get("pdf_sha256") != record_pdf:
                errors.append("active revalidation PDF diverges from Release Manifest bytes")
    return errors


def resolve_active_publication_revalidation(
    repo_root: Path, cfg: dict[str, Any], state: dict[str, Any]
) -> tuple[dict[str, Any] | None, list[str]]:
    return _resolve_publication_revalidation(repo_root, cfg, state, live=True)


def _resolve_publication_revalidation(
    repo_root: Path, cfg: dict[str, Any], state: dict[str, Any], *, live: bool
) -> tuple[dict[str, Any] | None, list[str]]:
    """Resolve the State-bound active publication-surface revalidation basis.

    The record is authoritative only through the exact {path, sha256} reference
    in production-state.json. A schema-valid file at a canonical location with
    no State reference is inert and never consulted. Returns (record, errors);
    (None, []) when the State carries no reference. A referenced-but-invalid
    record is a fail-closed error, never a fallback to old behavior.
    """
    pointer = state.get("publication_revalidation_provenance")
    if pointer is None:
        return None, []
    try:
        publication_dir, survey_root = _revalidation_surface_roots(repo_root, cfg, state)
    except (OSError, ValueError, KeyError) as exc:
        return None, [f"publication revalidation basis unresolvable: {exc}"]
    record, error = _load_revalidation_record(repo_root, pointer, "active publication revalidation authority")
    if error is not None:
        return None, [error]
    assert record is not None
    errors: list[str] = []
    if record.get("issue_id") != state.get("issue_id"):
        errors.append("publication revalidation issue identity mismatch")
    if _is_editorial_record(record):
        pass
    elif _is_renewal_record(record):
        pass
    elif _is_legacy_record(record):
        pass
    else:
        errors.append("publication revalidation reason class unrecognized (missing/unknown refuses)")
        return None, errors
    establishment = record.get("establishment", {})
    for key, expected in (
        ("lifecycle", "VALIDATED_DRAFT"),
        ("architecture_review", "approved"),
        ("publication_preview", "pending"),
        ("freeze", "pending"),
        ("release", "pending"),
    ):
        if establishment.get(key) != expected:
            errors.append(f"publication revalidation establishment not pre-decision sanctioned: {key}")
    try:
        core.parse_instant(str(establishment.get("recorded_at", "")))
    except ValueError:
        errors.append("publication revalidation establishment recorded_at invalid")
    prior_ref = record.get("prior_checkpoint")
    if not isinstance(prior_ref, dict) or set(prior_ref) != {"path", "sha256"}:
        errors.append("publication revalidation prior checkpoint authority fields invalid")
        return None, errors
    validation_ref = (state.get("checkpoint_provenance") or {}).get("validation")
    if validation_ref != prior_ref:
        errors.append("publication revalidation does not bind the active validation checkpoint")
    try:
        if pubset.sha256_repo_file(repo_root, prior_ref["path"], "revalidation prior checkpoint") != prior_ref.get("sha256"):
            errors.append("publication revalidation prior checkpoint drift")
            return None, errors
        prior_record = pubset.load_and_validate_json_strict(
            repo_root, prior_ref["path"], repo_root / CHECKPOINT_SCHEMA, label="revalidation prior Stage Checkpoint"
        )
    except ValueError as exc:
        errors.append(f"publication revalidation prior checkpoint unreadable: {exc}")
        return None, errors
    errors.extend(_check_immutable_revalidation_rows(
        repo_root, cfg, state, record, prior_record, publication_dir, survey_root, live=live,
    ))
    if _is_editorial_record(record):
        # Editorial: full low-level proof (seal, proposal/retention, retained
        # COPY, recomputed digest) + chain + agreement. Historical reads use
        # retained COPY, never live-State hash equality (enforced in pubset).
        try:
            pointer_path = core.repo_local_path(repo_root, pointer["path"], "active publication revalidation authority")
            pubset.validate_activation_record(repo_root, pointer_path)
        except ValueError as exc:
            errors.append(f"editorial activation invalid: {exc}")
        if not live:
            errors.extend(_check_revalidation_chain(repo_root, cfg, state, record, prior_record, publication_dir, survey_root))
            return (None, errors) if errors else (record, [])
        errors.extend(_check_revalidation_chain(repo_root, cfg, state, record, prior_record, publication_dir, survey_root))
        errors.extend(_check_revalidation_agreement(repo_root, cfg, state, record))
        if errors:
            return None, errors
        return record, []
    if _is_renewal_record(record):
        # Renewal-only: low structural proof via pubset renewal branch (HIST leaf
        # only, no full source-proof/current-authority recursion). Full public
        # State validation remains in HIGH; low calls historian structurally.
        try:
            pointer_path = core.repo_local_path(repo_root, pointer["path"], "active publication revalidation authority")
            pubset.validate_activation_record(repo_root, pointer_path)
        except ValueError as exc:
            errors.append(f"versioned activation invalid: {exc}")
        if not live:
            errors.extend(_check_revalidation_chain(repo_root, cfg, state, record, prior_record, publication_dir, survey_root))
            return (None, errors) if errors else (record, [])
        errors.extend(_check_revalidation_chain(repo_root, cfg, state, record, prior_record, publication_dir, survey_root))
        errors.extend(_check_revalidation_agreement(repo_root, cfg, state, record))
        if errors:
            return None, errors
        return record, []
    if not live:
        errors.extend(_check_revalidation_chain(repo_root, cfg, state, record, prior_record, publication_dir, survey_root))
        return (None, errors) if errors else (record, [])
    for label, ref in (
        ("revalidation manuscript", record.get("validation", {}).get("manuscript")),
        ("revalidation quality bundle", record.get("validation", {}).get("quality_bundle")),
        ("revalidation semantic review", record.get("validation", {}).get("semantic_review")),
        ("revalidation visual review", record.get("validation", {}).get("visual_review")),
    ):
        if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
            errors.append(f"{label} authority fields invalid")
            continue
        try:
            resolved = _revalidation_row_path(repo_root, ref["path"], label)
        except AgentControlError as exc:
            errors.append(str(exc))
            continue
        if core.sha256_file(resolved) != ref.get("sha256"):
            errors.append(f"{label} drift")
    pdf_ref = record.get("validation", {}).get("pdf", {})
    try:
        pdf_path = _revalidation_row_path(repo_root, pdf_ref.get("path", ""), "revalidation PDF")
    except AgentControlError as exc:
        errors.append(str(exc))
    else:
        if core.sha256_file(pdf_path) != pdf_ref.get("sha256") or pdf_path.stat().st_size != pdf_ref.get("byte_count"):
            errors.append("revalidation PDF drift")
    errors.extend(_check_revalidation_chain(repo_root, cfg, state, record, prior_record, publication_dir, survey_root))
    errors.extend(_check_revalidation_agreement(repo_root, cfg, state, record))
    if errors:
        return None, errors
    return record, []


def canonical_checkpoint_path(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any]) -> Path:
    _, _, source_root = _profile_and_source(repo_root, cfg, state)
    return source_root / cfg["state_authority"]["agent_checkpoint_dir"] / f"{state['lifecycle_state']}.json"


def _expand_stage_path(template: str, profile: dict[str, Any]) -> str:
    value = template
    for key, replacement in profile["paths"].items():
        value = value.replace("{" + key + "}", replacement)
    if "{" in value or "}" in value:
        raise AgentControlError(f"unsupported stage path template: {template}")
    return value


def _validate_stage_artifacts(repo_root: Path, cfg: dict[str, Any], state: dict[str, Any], profile: dict[str, Any], artifacts: list[dict[str, str]]) -> None:
    names = [row["name"] for row in artifacts]
    if len(names) != len(set(names)):
        raise AgentControlError("Stage Checkpoint artifact names must be unique")
    stage = cfg["orchestration"]["stage_plan"].get(state["lifecycle_state"])
    if not isinstance(stage, dict):
        raise AgentControlError(f"no lifecycle stage configured for {state['lifecycle_state']}")
    by_name = {row["name"]: row for row in artifacts}
    for configured in stage.get("artifacts", []):
        name = configured["name"]
        row = by_name.get(name)
        if row is None:
            raise AgentControlError(f"Stage Checkpoint missing configured canonical artifact: {name}")
        # Single central resolver (State-aware): publication-candidate derives
        # the active versioned path in revised mode or the canonical default;
        # every other name retains exact template behavior. Loaders recompute
        # plus compare, not only producers.
        try:
            expected_resolved = pubset.resolve_stage_artifact_path(
                repo_root, cfg, state, profile, name, configured["path"]
            )
        except ValueError as exc:
            raise AgentControlError(f"stage artifact path unresolvable for {name}: {exc}") from exc
        try:
            supplied = pubset.resolve_raw_path(repo_root, row["path"], f"Stage Checkpoint artifact {name}")
        except ValueError as exc:
            raise AgentControlError(str(exc)) from exc
        if supplied != expected_resolved:
            if name == "publication-candidate":
                raise AgentControlError(
                    f"Stage Checkpoint artifact path is not State-bound for {name}: "
                    f"expected {expected_resolved.relative_to(repo_root.resolve())}"
                )
            raise AgentControlError(f"Stage Checkpoint artifact path is not canonical for {name}: {configured['path']}")


def _load_reviews(repo_root: Path, path: Path | None) -> list[dict[str, Any]]:
    if path is None:
        return []
    payload = pubset.load_json_strict_abs(repo_root, path, "review file")
    rows = payload.get("reviews")
    if not isinstance(rows, list):
        raise AgentControlError("review file must contain a reviews array")
    result: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise AgentControlError(f"reviews[{index}] must be an object")
        allowed = {"check_id", "kind", "executor", "evidence", "result_path"}
        if set(row) - allowed:
            raise AgentControlError(f"reviews[{index}] has unsupported fields")
        check_id = row.get("check_id")
        kind = row.get("kind")
        executor = row.get("executor")
        evidence_text = row.get("evidence")
        if not isinstance(check_id, str) or not check_id.strip() or check_id in seen:
            raise AgentControlError(f"reviews[{index}].check_id must be unique and non-empty")
        seen.add(check_id)
        if kind not in REVIEW_KINDS:
            raise AgentControlError(f"reviews[{index}].kind invalid")
        if not isinstance(executor, str) or not executor.strip() or not isinstance(evidence_text, str) or not evidence_text.strip():
            raise AgentControlError(f"reviews[{index}] executor/evidence required")
        result_path_value = row.get("result_path")
        result_ref = None
        if kind == "DETERMINISTIC":
            if not isinstance(result_path_value, str) or not result_path_value:
                raise AgentControlError(f"deterministic review {check_id} requires result_path")
            result_ref = _authority(repo_root, repo_root / result_path_value, f"review result {check_id}")
        elif result_path_value is not None:
            raise AgentControlError(f"agent review {check_id} must not claim deterministic result_path")
        result.append({
            "check_id": check_id,
            "kind": kind,
            "status": "PASS",
            "executor": executor,
            "evidence": evidence_text,
            "result": result_ref,
        })
    return result


def build_stage_checkpoint(
    repo_root: Path,
    cfg: dict[str, Any],
    state_path: Path,
    artifacts: dict[str, Path],
    reviews_path: Path | None,
    summary: str,
    recorded_at: datetime,
    implementation_sha: str | None = None,
) -> Path:
    state = pubset.load_json_strict_abs(repo_root, state_path, "Production State")
    verify_agent_state_basis(repo_root, cfg, state)
    # DM022 ordinary readiness: forward builder requires guard absence (+
    # completion when PREARCH active). PREARCH records are built only by the
    # dedicated HIGH builder; this forward builder always refuses them.
    _require_dm022_ready(repo_root, state_path)
    _probe_reviews = _load_reviews(repo_root, reviews_path) if reviews_path is not None else []
    if any(isinstance(row, dict) and row.get("check_id") == DM022_PREARCH_PROOF_CHECK_ID for row in _probe_reviews):
        raise AgentControlError("DM022_WRONG_FAMILY: PREARCH via forward build_stage_checkpoint always refuses (producer NONE)")
    if state.get("terminal_reason") is not None:
        raise AgentControlError(f"cannot advance while State is terminal: {state['terminal_reason']}")
    stage = cfg["orchestration"]["stage_plan"].get(state["lifecycle_state"])
    if not isinstance(stage, dict):
        raise AgentControlError(f"no stage configured for {state['lifecycle_state']}")
    if stage.get("action_kind") == "WORKFLOW_DISPATCH":
        raise AgentControlError("external WORKFLOW_DISPATCH stage must use its dedicated workflow")
    if not isinstance(summary, str) or not summary.strip():
        raise AgentControlError("Stage Checkpoint summary required")
    _, profile, _ = _profile_and_source(repo_root, cfg, state)
    artifact_rows = [_named_authority(repo_root, name, path) for name, path in sorted(artifacts.items())]
    _validate_stage_artifacts(repo_root, cfg, state, profile, artifact_rows)
    reviews = _load_reviews(repo_root, reviews_path)
    if not reviews:
        raise AgentControlError("Stage Checkpoint requires at least one deterministic or ChatGPT review row")
    impl = core.repository_commit_sha(repo_root, implementation_sha)
    current_contract = core.contract_identity(repo_root, cfg, state["research_profile"], state["publication_profile"])
    _validate_core_stage_report(
        repo_root,
        cfg,
        state,
        artifact_rows,
        reviews,
        state_path=state_path,
        expected_contract=current_contract,
        expected_implementation_sha=impl,
    )
    payload = {
        "schema_version": "2.0-rc1",
        "issue_id": state["issue_id"],
        "from_state": state["lifecycle_state"],
        "to_state": stage["next_state"],
        "checkpoints": list(stage.get("checkpoints", [])),
        "recorded_at": core.iso_utc(recorded_at),
        "implementation": {
            "repository_commit_sha": impl,
            "orchestrator_version": cfg["orchestrator_version"],
        },
        "contract": current_contract,
        "artifacts": artifact_rows,
        "reviews": reviews,
        "summary": summary,
    }
    schema_gate.validate_instance(payload, repo_root / CHECKPOINT_SCHEMA, label="Agent Stage Checkpoint")
    path = canonical_checkpoint_path(repo_root, cfg, state)
    # DM022 prepublish: full readiness immediately before the canonical
    # checkpoint write (late guard/completion injected after entry must refuse
    # here with no write). Guard-free diagnostics and strict State/approval
    # predicates above are unchanged; no guard-owner permit.
    _require_dm022_ready(repo_root, state_path)
    if path.exists():
        if pubset.load_json_strict_abs(repo_root, path, "Stage Checkpoint") != payload:
            raise AgentControlError(f"refusing divergent Stage Checkpoint overwrite: {path}")
    else:
        core.write_json(path, payload)
    return path


def advance_with_checkpoint(repo_root: Path, cfg: dict[str, Any], state_path: Path, checkpoint_path: Path) -> dict[str, Any]:
    state = pubset.load_json_strict_abs(repo_root, state_path, "Production State")
    verify_agent_state_basis(repo_root, cfg, state)
    # DM022 ordinary readiness + role gate: forward advance requires guard
    # absence (+ completion when PREARCH active); PREARCH same-State records
    # never advance via this forward transition (HIGH single-file switch only).
    # LOW is required: generic classification first, no fallback swallowing.
    _require_dm022_ready(repo_root, state_path)
    adv_fam = low.load_typed_checkpoint_record(repo_root, checkpoint_path.resolve())
    if isinstance(adv_fam, dict) and adv_fam.get("family") == "PREARCH":
        raise AgentControlError("DM022_WRONG_FAMILY: PREARCH via advance_with_checkpoint always refuses (producer NONE)")
    canonical = canonical_checkpoint_path(repo_root, cfg, state)
    if checkpoint_path.resolve() != canonical.resolve():
        raise AgentControlError(f"Stage Checkpoint must use canonical path: {_rel(repo_root, canonical, 'Stage Checkpoint')}")
    record = schema_gate.load_and_validate_json(checkpoint_path, repo_root / CHECKPOINT_SCHEMA, label="Agent Stage Checkpoint")
    stage = cfg["orchestration"]["stage_plan"].get(state["lifecycle_state"])
    if not isinstance(stage, dict):
        raise AgentControlError(f"no stage configured for {state['lifecycle_state']}")
    if record["issue_id"] != state["issue_id"] or record["from_state"] != state["lifecycle_state"] or record["to_state"] != stage["next_state"]:
        raise AgentControlError("Stage Checkpoint does not match current lifecycle")
    if set(record["checkpoints"]) != set(stage.get("checkpoints", [])):
        raise AgentControlError("Stage Checkpoint checkpoint set does not match lifecycle contract")
    current_contract = core.contract_identity(repo_root, cfg, state["research_profile"], state["publication_profile"])
    if record["contract"] != current_contract:
        raise AgentControlError("Stage Checkpoint was not reviewed under the current repository contract")
    current_impl = core.repository_commit_sha(repo_root)
    if record["implementation"]["repository_commit_sha"] != current_impl or record["implementation"]["orchestrator_version"] != cfg["orchestrator_version"]:
        raise AgentControlError("Stage Checkpoint implementation identity differs from current executing tool")
    _, profile, _ = _profile_and_source(repo_root, cfg, state)
    _validate_stage_artifacts(repo_root, cfg, state, profile, record["artifacts"])
    _validate_core_stage_report(
        repo_root,
        cfg,
        state,
        record["artifacts"],
        record["reviews"],
        state_path=state_path,
        expected_contract=current_contract,
        expected_implementation_sha=current_impl,
    )
    if state["lifecycle_state"] == "FROZEN":
        _validate_release_reconciliation_review(
            repo_root,
            cfg,
            state,
            record["artifacts"],
            record["reviews"],
        )
    authority = _authority(repo_root, checkpoint_path, "Stage Checkpoint")
    updated = deepcopy(state)
    for checkpoint in stage.get("checkpoints", []):
        updated["machine_checkpoints"][checkpoint] = "passed"
        updated["checkpoint_provenance"][checkpoint] = deepcopy(authority)
    current = state["lifecycle_state"]
    updated["lifecycle_state"] = stage["next_state"]
    updated["history"].append({
        "from": current,
        "to": stage["next_state"],
        "recorded_at": record["recorded_at"],
        "repository_commit_sha": current_impl,
    })
    updated = core.refresh_state_control(updated, cfg)
    errors = validate_agent_state(repo_root, cfg, updated)
    if errors:
        raise AgentControlError("refusing inconsistent agent-first transition: " + "; ".join(errors))
    # DM022 prepublish: full readiness immediately before the canonical State
    # publish (late guard/completion injected after entry must refuse here with
    # no State write). Diagnostics above stay guard-free.
    _require_dm022_ready(repo_root, state_path)
    core.write_json(state_path, updated)
    return updated


def approve_architecture(
    repo_root: Path,
    cfg: dict[str, Any],
    state_path: Path,
    reviewed_by: str,
    reviewed_at: datetime,
    review_reference: str,
) -> dict[str, Any]:
    state = pubset.load_json_strict_abs(repo_root, state_path, "Production State")
    verify_agent_state_basis(repo_root, cfg, state)
    # DM022: successor regen must use fresh R4 Matrix/Selection/Architecture;
    # approval while the transition guard is held refuses. G released before
    # approval; active PREARCH additionally requires completion consistency.
    _require_dm022_ready(repo_root, state_path)
    if state["lifecycle_state"] != "ARCHITECTURE_ESTABLISHED" or state["human_gates"]["architecture_review"] != "pending":
        raise AgentControlError("Architecture approval requires pending ARCHITECTURE_ESTABLISHED Human Gate")
    if state["machine_checkpoints"].get("architecture") != "passed":
        raise AgentControlError("Architecture approval requires completed Architecture checkpoint")
    if not reviewed_by.strip() or not review_reference.strip():
        raise AgentControlError("reviewed_by and review_reference are required")
    _, _, source_root = _profile_and_source(repo_root, cfg, state)
    architecture = source_root / "architecture-v2.json"
    review = source_root / "architecture-review-summary-v2.json"
    attention = source_root / "architecture-review-attention-v2.json"
    try:
        for path in (architecture, review, attention):
            pubset.load_json_strict_abs(repo_root, path, "Architecture authority")
    except ValueError as exc:
        raise AgentControlError(f"Architecture authority missing, aliased, or malformed: {exc}") from exc
    review_attention.validate_attention(repo_root, attention)
    try:
        plan = pubset.load_json_strict_abs(repo_root, architecture, "Architecture")
        summary = pubset.load_json_strict_abs(repo_root, review, "Architecture Review Summary")
    except ValueError as exc:
        raise AgentControlError(f"Architecture authority unreadable: {exc}") from exc
    if plan.get("issue_id") != state["issue_id"] or plan.get("status") != "PROPOSED":
        raise AgentControlError("Architecture Human Gate requires immutable PROPOSED Architecture for this issue")
    if summary.get("issue_id") != state["issue_id"] or summary.get("readiness", {}).get("status") != "READY_FOR_ARCHITECTURE_REVIEW":
        raise AgentControlError("Architecture Review Summary is not ready for this issue")
    if summary.get("basis", {}).get("architecture_sha256") != core.sha256_file(architecture):
        raise AgentControlError("Architecture Review Summary does not bind exact Architecture bytes")
    approval_path = source_root / cfg["state_authority"]["architecture_approval_path"]
    seed = {
        "issue_id": state["issue_id"],
        "architecture_sha256": core.sha256_file(architecture),
        "review_summary_sha256": core.sha256_file(review),
        "review_attention_sha256": core.sha256_file(attention),
        "reviewed_at": core.iso_utc(reviewed_at),
        "review_reference": review_reference,
    }
    approval = {
        "schema_version": "2.0-rc1",
        "approval_id": f"approval:{state['issue_id']}:{core.sha256_object(seed)[:20]}",
        "issue_id": state["issue_id"],
        "gate": "ARCHITECTURE_REVIEW",
        "decision": "APPROVED",
        "architecture_sha256": core.sha256_file(architecture),
        "architecture_review_summary_sha256": core.sha256_file(review),
        "architecture_review_attention_sha256": core.sha256_file(attention),
        "reviewed_by": reviewed_by,
        "reviewed_at": core.iso_utc(reviewed_at),
        "review_reference": review_reference,
    }
    approval_errors = drafting.validate_architecture_approval(approval, architecture, review, state["issue_id"])
    if approval_errors:
        raise AgentControlError("Architecture Approval Record invalid: " + "; ".join(approval_errors))
    # DM022 prepublish (1/2): full readiness immediately before the canonical
    # approval-file write. Allowed prefix: if this write succeeds and the
    # second prepublish below refuses, the approval file remains (no rollback).
    _require_dm022_ready(repo_root, state_path)
    if approval_path.exists() and pubset.load_json_strict_abs(repo_root, approval_path, "Architecture Approval Record") != approval:
        raise AgentControlError("refusing divergent Architecture Approval overwrite")
    if not approval_path.exists():
        core.write_json(approval_path, approval)
    updated = deepcopy(state)
    updated["human_gates"]["architecture_review"] = "approved"
    updated["human_gate_provenance"]["architecture_review"] = _authority(repo_root, approval_path, "Architecture approval")
    updated = core.refresh_state_control(updated, cfg)
    errors = validate_agent_state(repo_root, cfg, updated)
    if errors:
        raise AgentControlError("refusing inconsistent Architecture approval State: " + "; ".join(errors))
    # DM022 prepublish (2/2): full readiness immediately before the canonical
    # State publish. Partial prefix (approval file above) is allowed to remain
    # on refusal here; no rollback, no global atomicity.
    _require_dm022_ready(repo_root, state_path)
    core.write_json(state_path, updated)
    return updated


def approve_publication_preview(
    repo_root: Path,
    cfg: dict[str, Any],
    state_path: Path,
    reviewed_by: str,
    reviewed_at: datetime,
    review_reference: str,
) -> dict[str, Any]:
    state = pubset.load_json_strict_abs(repo_root, state_path, "Production State")
    verify_agent_state_basis(repo_root, cfg, state)
    # DM022 entry: full readiness at function entry (guard/completion). The
    # approval-file write below is delegated to the guarded C2 builder
    # (publication.build_preview_approval entry 2123 + prepublish 2161); this
    # wrapper relies on that exact checked child boundary (identified + tested)
    # and adds its own prepublish before the State write below.
    _require_dm022_ready(repo_root, state_path)
    if state["lifecycle_state"] != "RELEASE_CANDIDATE" or state["human_gates"]["publication_preview"] != "pending":
        raise AgentControlError("Publication Preview approval requires pending RELEASE_CANDIDATE Human Gate")
    if not reviewed_by.strip() or not review_reference.strip():
        raise AgentControlError("reviewed_by and review_reference are required")
    _, _, source_root = _profile_and_source(repo_root, cfg, state)
    # Revised-mode exact active Candidate via shared resolver (§8); canonical
    # approval output path stays stable. Default path confers no authority.
    try:
        candidate = pubset.resolve_publication_artifact_path(repo_root, cfg, state, "publication-candidate")
    except ValueError as exc:
        raise AgentControlError(f"active Publication Candidate unresolvable: {exc}") from exc
    if candidate.is_symlink() or not candidate.is_file():
        raise AgentControlError("active Publication Candidate missing or unsafe")
    publication.validate_candidate(repo_root, candidate, issue_id=state["issue_id"])
    approval_path = source_root / cfg["state_authority"]["publication_preview_approval_path"]
    publication.build_preview_approval(repo_root, candidate, approval_path, reviewed_by, reviewed_at, review_reference)
    updated = deepcopy(state)
    updated["human_gates"]["publication_preview"] = "approved"
    approval_authority = _authority(repo_root, approval_path, "Publication Preview approval")
    updated["human_gate_provenance"]["publication_preview"] = approval_authority
    updated["machine_checkpoints"]["publication_preview"] = "passed"
    updated["checkpoint_provenance"]["publication_preview"] = deepcopy(approval_authority)
    updated = core.refresh_state_control(updated, cfg)
    errors = validate_agent_state(repo_root, cfg, updated)
    if errors:
        raise AgentControlError("refusing inconsistent Publication Preview approval State: " + "; ".join(errors))
    # DM022 prepublish: full readiness immediately before the canonical State
    # publish (late guard/completion injected after entry must refuse here with
    # no State write). Approval file above relies on the exact checked child
    # builder boundary; State write below is this wrapper's own boundary.
    _require_dm022_ready(repo_root, state_path)
    core.write_json(state_path, updated)
    return updated


def _verify_preserved_provenance(
    repo_root: Path,
    cfg: dict[str, Any],
    state: dict[str, Any],
    validation_ref: dict[str, str],
    superseded: list[dict[str, Any]],
) -> None:
    """Verify every checkpoint-bound byte except explicitly superseded publication rows.

    Mirrors the artifact and deterministic-review-result checks of ordinary basis
    validation across the whole checkpoint provenance, so no upstream mutation can
    be smuggled into a publication revalidation. Raises AgentControlError.
    """
    sup = {(row["name"], row["path"]): row["new_sha256"] for row in superseded}
    seen: set[str] = set()
    for name, authority in state.get("checkpoint_provenance", {}).items():
        if authority is None:
            continue
        if not isinstance(authority, dict) or set(authority) != {"path", "sha256"}:
            raise AgentControlError(f"checkpoint {name} provenance fields invalid during revalidation")
        try:
            path = _revalidation_row_path(repo_root, authority["path"], f"checkpoint {name}")
            if pubset.sha256_repo_file(repo_root, authority["path"], f"checkpoint {name}") != authority.get("sha256"):
                raise AgentControlError(f"checkpoint {name} provenance drift during revalidation")
            # DM022 R6 expected roles: classify by real record, not triplet
            # heuristic. Research trio with PREARCH kind uses LOW typed +
            # full path proof + same-record original refs/ownEpoch lineage
            # (no old-schema from_state, no caller dict, no State validator
            # recursion). All other checkpoints (validation/freeze/release and
            # legacy research trio with legacy kind) keep the legacy path
            # unchanged below, including strict Evidence graph checks.
            _fam = low.load_typed_checkpoint_record(repo_root, path)
        except (AgentControlError, ValueError) as exc:
            raise AgentControlError(str(exc)) from exc
        if isinstance(_fam, dict) and _fam.get("family") == "PREARCH":
            if name not in DM022_PREARCH_CHECKPOINTS:
                raise AgentControlError(f"DM022_WRONG_FAMILY for {name}: PREARCH refused at legacy Stage Checkpoint path")
            _precord = _fam.get("record")
            if not isinstance(_precord, dict):
                raise AgentControlError(f"checkpoint {name} PREARCH record unreadable during revalidation")
            _perrs = _validate_prearchitecture_record_content(_precord, name)
            if _perrs:
                raise AgentControlError(f"checkpoint {name} PREARCH authority invalid during revalidation: " + "; ".join(_perrs))
            # Same-record original refs: all three research provenances must
            # reference this same typed record (no split authority).
            _prov = state.get("checkpoint_provenance", {})
            _triplet = [_prov.get(_k) for _k in DM022_PREARCH_CHECKPOINTS]
            if any(not isinstance(_r, dict) or set(_r) != {"path", "sha256"} for _r in _triplet):
                raise AgentControlError(f"checkpoint {name} PREARCH triplet shape invalid during revalidation")
            if len({(_r.get("path"), _r.get("sha256")) for _r in _triplet}) != 1:  # type: ignore[union-attr]
                raise AgentControlError(f"checkpoint {name} PREARCH triplet mismatch during revalidation")
            # Own-epoch lineage is enforced by the A3 full checker (contract/
            # implementation vs stored manifest pins, never current source);
            # here enforce presence of lineage refs (parent/original/supersedes)
            # before delegating to the full path proof.
            for _lk in ("parent_checkpoint", "original_anchor", "supersedes"):
                if _lk not in _precord:
                    raise AgentControlError(f"checkpoint {name} PREARCH lineage missing during revalidation: {_lk}")
            # Full path proof via required 4-path checker (derived from the
            # pinned record, not a caller record dict; no State validator call).
            _report_ref = _precord.get("report")
            if not isinstance(_report_ref, dict) or set(_report_ref) != {"path", "sha256", "byte_count"}:
                raise AgentControlError(f"checkpoint {name} PREARCH report ref invalid during revalidation")
            _rev_root = _precord.get("revision_root")
            if not isinstance(_rev_root, str) or not _rev_root.strip() or ".." in _rev_root:
                raise AgentControlError(f"checkpoint {name} PREARCH revision_root invalid during revalidation")
            _report_path = repo_root / str(_report_ref["path"])
            _before_copy_path = repo_root / str(_rev_root).rstrip("/") / "retention" / "state-before.json"
            _proof_errs = low.check_supersession_record_from_paths(repo_root, path, _report_path, _before_copy_path)
            if _proof_errs:
                raise AgentControlError(f"checkpoint {name} PREARCH proof invalid during revalidation: " + "; ".join(str(_e) for _e in _proof_errs))
            # Live re-hash of the 4 NamedRefs + SizedRef review result
            # (exact keys, no foreign keys; byte_count + size checked).
            for _arow in _precord.get("artifacts", []):
                if not isinstance(_arow, dict) or set(_arow) != {"name", "path", "sha256"}:
                    raise AgentControlError(f"checkpoint {name} PREARCH artifact shape invalid during revalidation")
                try:
                    _ares = _revalidation_row_path(repo_root, _arow["path"], f"PREARCH artifact {_arow.get('name')}")
                except AgentControlError as exc:
                    raise AgentControlError(str(exc)) from exc
                try:
                    if pubset.sha256_repo_file(repo_root, _arow["path"], f"PREARCH artifact {_arow.get('name')}") != _arow.get("sha256"):
                        raise AgentControlError(f"PREARCH artifact drift during revalidation: {_arow.get('name')}")
                except ValueError as exc:
                    raise AgentControlError(f"PREARCH artifact unreadable during revalidation: {_arow.get('name')}: {exc}") from exc
            _reviews = _precord.get("reviews", [])
            if not isinstance(_reviews, list) or len(_reviews) != 1:
                raise AgentControlError(f"checkpoint {name} PREARCH review shape invalid during revalidation")
            _rv = _reviews[0]
            if not isinstance(_rv, dict) or set(_rv.get("result", {})) != {"path", "sha256", "byte_count"}:
                raise AgentControlError(f"checkpoint {name} PREARCH review result must be SizedRef during revalidation")
            try:
                _rv_abs = _revalidation_row_path(repo_root, _rv["result"]["path"], f"PREARCH review result {_rv.get('check_id')}")
                if pubset.sha256_repo_file(repo_root, _rv["result"]["path"], f"PREARCH review result {_rv.get('check_id')}") != _rv["result"].get("sha256"):
                    raise AgentControlError(f"PREARCH review result drift during revalidation: {_rv.get('check_id')}")
                if _rv_abs.stat().st_size != _rv["result"].get("byte_count"):
                    raise AgentControlError(f"PREARCH review result byte_count mismatch during revalidation: {_rv.get('check_id')}")
            except (AgentControlError, ValueError) as exc:
                raise AgentControlError(str(exc)) from exc
            seen.add(name)
            continue
        try:
            record = pubset.load_and_validate_json_strict(
                repo_root, authority["path"], repo_root / CHECKPOINT_SCHEMA, label=f"revalidation basis checkpoint {name}"
            )
        except (AgentControlError, ValueError) as exc:
            raise AgentControlError(str(exc)) from exc
        if record.get("issue_id") != state.get("issue_id"):
            raise AgentControlError(f"basis checkpoint issue identity mismatch: {name}")
        is_bound = authority.get("path") == validation_ref.get("path")
        for row in record.get("artifacts", []):
            key = (row.get("name"), row.get("path"))
            try:
                resolved = _revalidation_row_path(repo_root, row["path"], f"basis artifact {row.get('name')}")
            except AgentControlError as exc:
                raise AgentControlError(str(exc)) from exc
            expected = sup.get(key, row.get("sha256")) if is_bound else row.get("sha256")
            try:
                if pubset.sha256_repo_file(repo_root, row["path"], f"basis artifact {row.get('name')}") != expected:
                    if is_bound and key in sup:
                        raise AgentControlError(f"revalidated publication artifact drift during revalidation: {key[0]}")
                    raise AgentControlError(f"upstream artifact drift outside publication surface: {key[0]}")
            except ValueError as exc:
                raise AgentControlError(f"basis artifact unreadable during revalidation: {key[0]}: {exc}") from exc
        for review in record.get("reviews", []):
            if review.get("kind") != "DETERMINISTIC":
                continue
            result = review.get("result")
            if not isinstance(result, dict):
                raise AgentControlError(f"deterministic review lacks result authority: {review.get('check_id')}")
            try:
                _revalidation_row_path(repo_root, result["path"], f"review result {review.get('check_id')}")
                if pubset.sha256_repo_file(repo_root, result["path"], f"review result {review.get('check_id')}") != result.get("sha256"):
                    raise AgentControlError(f"deterministic review result drift: {review.get('check_id')}")
            except (AgentControlError, ValueError) as exc:
                raise AgentControlError(str(exc)) from exc
        seen.add(name)


def _reject_symlink_ancestors_reval(repo_root: Path, path: Path, label: str) -> None:
    """Reject symlink ancestors/aliases for owned revalidation writes.

    Walks lexical components from the resolved repo root to the target's
    parent, refusing any symlink component. The target itself must not be a
    symlink either. This prevents retention/guard/temp/live writes escaping
    the repository via an aliased directory. Does not claim global CAS or
    power-loss durability beyond the selected exclusive-create/replace ops.
    """
    root = repo_root.resolve()
    # Lexical safety before resolve: no absolute escape via .. is handled by
    # core.repo_local_path for derived paths, but double-check ancestors here.
    current = root
    try:
        rel = path.parent.relative_to(root) if path.is_absolute() else path.parent
        # If path is already absolute under root, walk its components.
        if path.is_absolute():
            try:
                rel_parts = path.parent.relative_to(root).parts
            except ValueError as exc:
                raise AgentControlError(f"{label} escapes repository root: {path}") from exc
            for part in rel_parts:
                if part in ("..", "."):
                    raise AgentControlError(f"{label} has unsafe path component: {part}")
                current = current / part
                if current.is_symlink():
                    raise AgentControlError(f"{label} has symlinked ancestor component: {current}")
        else:
            # Relative path: walk from root.
            for part in path.parent.parts:
                if part in ("..", "."):
                    raise AgentControlError(f"{label} has unsafe path component: {part}")
                if Path(part).is_absolute():
                    continue
                current = current / part
                if current.is_symlink():
                    raise AgentControlError(f"{label} has symlinked ancestor component: {current}")
    except AgentControlError:
        raise
    except Exception as exc:
        raise AgentControlError(f"{label} ancestor check failed: {exc}") from exc
    if path.is_symlink():
        raise AgentControlError(f"{label} is a symlink/refusal: {path}")


def _exclusive_create_record_bytes(record_path: Path, expected: bytes, label: str) -> tuple[int, int]:
    """Create a new revalidation record exclusively; return owned file identity.

    Uses atomic exclusive ``O_CREAT|O_EXCL|O_NOFOLLOW`` creation only; no prior exists-check is
    trusted. On FileExistsError raises collision without touching foreign
    bytes. Identity (dev/ino) is captured FROM the open fd at creation, and
    the written bytes are read back THROUGH that same fd (seek + read), so a
    same-byte replacement swapped in after close can never be mistaken for
    ours: ownership is the fd-captured identity plus expected bytes, never an
    os.stat-after-close claim. Returns the owned (st_dev, st_ino) identity.
    Close errors are explicitly classified: success-close failure raises typed
    AgentControlError; write-failure + close-failure reports primary + secondary
    ordered (close never masks primary, never suppressed). No CAS guarantee.
    """
    record_path.parent.mkdir(parents=True, exist_ok=True)
    import stat as _st_create
    flags = os.O_RDWR | os.O_CREAT | os.O_EXCL
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    if nofollow:
        flags |= nofollow
    fd = None
    _primary_ac_exc: AgentControlError | None = None
    result_id: tuple[int, int] | None = None
    try:
        try:
            fd = os.open(record_path, flags, 0o644)
        except FileExistsError as exc:
            raise AgentControlError(f"publication revalidation sequence collision: {record_path}") from exc
        except OSError as exc:
            raise AgentControlError(f"revalidation record exclusive open failed; live bytes preserved: {record_path}: {exc}") from exc
        # Short-write loop (no silent partial).
        view = memoryview(bytes(expected))
        off = 0
        while off < len(view):
            try:
                n = os.write(fd, view[off:])
            except OSError as exc:
                raise AgentControlError(f"revalidation record write failed; live bytes preserved for manual recovery: {record_path}: {exc}") from exc
            if n <= 0:
                raise AgentControlError(f"revalidation record short write returned 0; live bytes preserved: {record_path}")
            off += n
        try:
            os.fsync(fd)
        except OSError as exc:
            raise AgentControlError(f"revalidation record fsync failed; live bytes preserved for manual recovery: {record_path}: {exc}") from exc
        try:
            _fst = os.fstat(fd)
            owned_id = (_fst.st_dev, _fst.st_ino)
        except OSError as exc:
            raise AgentControlError(f"revalidation record identity capture failed: {exc}") from exc
        try:
            os.lseek(fd, 0, os.SEEK_SET)
        except OSError as exc:
            raise AgentControlError(f"revalidation record lseek failed: {exc}") from exc
        chunks: list[bytes] = []
        while True:
            try:
                part = os.read(fd, 65536)
            except OSError as exc:
                raise AgentControlError(f"revalidation record readback failed: {exc}") from exc
            if not part:
                break
            chunks.append(part)
        actual = b"".join(chunks)
        if actual != bytes(expected):
            raise AgentControlError(
                f"revalidation record bytes mismatch after exclusive create: {record_path}; "
                "live bytes preserved for manual recovery"
            )
        result_id = owned_id
    except AgentControlError as _primary:
        # Preserve owned partial/unknown: never unlink. Stash primary for combined close.
        _primary_ac_exc = _primary
        raise
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError as close_exc:
                if _primary_ac_exc is not None:
                    raise AgentControlError(
                        f"revalidation record primary [{_primary_ac_exc}] + secondary close failed; live bytes preserved: {record_path}: {close_exc}"
                    ) from _primary_ac_exc
                raise AgentControlError(
                    f"revalidation record close failed; live bytes preserved for manual recovery: {record_path}: {close_exc}"
                ) from close_exc
    assert result_id is not None
    return result_id


def _record_identity_matches(record_path: Path, owned_id: tuple[int, int] | None, expected: bytes) -> bool:
    """Check a record path still holds our exclusively created bytes.

    Requires BOTH the fd-captured file identity and exact expected bytes.
    A same-byte replacement (identical content, different inode) does NOT
    match and must be retained, never unlinked.
    """
    try:
        if record_path.is_symlink():
            return False
        if not record_path.is_file():
            return False
        if owned_id is not None:
            cur = os.stat(record_path)
            if (cur.st_dev, cur.st_ino) != owned_id:
                return False
        return record_path.read_bytes() == expected
    except OSError:
        return False


def _atomic_replace_state_bytes(state_path: Path, expected_old: bytes, new_bytes: bytes, label: str) -> None:
    """Replace State atomically from known serialized bytes via temp+replace.

    Rechecks current live bytes equal expected_old immediately before
    replacement; refuses on drift without blessing changed bytes. Temp file is
    created exclusively in the same directory, fsynced, verified, then
    atomically replaced. No truncating write_json is used for live State.
    """
    try:
        current = state_path.read_bytes()
    except OSError as exc:
        raise AgentControlError(f"{label} read failed before replace: {exc}") from exc
    if current != expected_old:
        raise AgentControlError(
            f"{label} drift before replace; live bytes preserved for manual recovery"
        )
    tmp = state_path.parent / f".{state_path.name}.tmp-reval-{core.sha256_bytes(new_bytes)[:16]}"
    if tmp.is_symlink() or tmp.exists():
        raise AgentControlError(f"{label} temp collision: {tmp}")
    # Explicit O_EXCL|O_NOFOLLOW creation with manual close handling:
    # with-open would auto-mask close errors; here primary + secondary ordered,
    # close never suppressed, fsync/close failures surfaced typed nonzero.
    _tfd = None
    tmp_id: tuple[int, int] | None = None
    _primary_tmp_exc: AgentControlError | None = None
    try:
        _tflags = os.O_RDWR | os.O_CREAT | os.O_EXCL
        _nofollow = getattr(os, "O_NOFOLLOW", 0)
        if _nofollow:
            _tflags |= _nofollow
        try:
            _tfd = os.open(tmp, _tflags, 0o644)
        except FileExistsError as exc:
            raise AgentControlError(f"{label} temp collision: {tmp}") from exc
        except OSError as exc:
            raise AgentControlError(f"{label} temp exclusive open failed; live bytes untouched: {tmp}: {exc}") from exc
        # Short-write loop.
        _tview = memoryview(bytes(new_bytes))
        _toff = 0
        while _toff < len(_tview):
            try:
                _n = os.write(_tfd, _tview[_toff:])
            except OSError as exc:
                raise AgentControlError(f"{label} temp write failed; live bytes preserved: {tmp}: {exc}") from exc
            if _n <= 0:
                raise AgentControlError(f"{label} temp short write returned 0; live bytes preserved: {tmp}")
            _toff += _n
        try:
            os.fsync(_tfd)
        except OSError as exc:
            raise AgentControlError(f"{label} temp fsync failed; live bytes preserved for manual recovery: {tmp}: {exc}") from exc
        try:
            _tmp_fst = os.fstat(_tfd)
            tmp_id = (_tmp_fst.st_dev, _tmp_fst.st_ino)
        except OSError as exc:
            raise AgentControlError(f"{label} temp identity capture failed: {exc}") from exc
        # Readback through same fd (lseek + read).
        try:
            os.lseek(_tfd, 0, os.SEEK_SET)
        except OSError as exc:
            raise AgentControlError(f"{label} temp lseek failed: {exc}") from exc
        _tchunks: list[bytes] = []
        while True:
            try:
                _part = os.read(_tfd, 65536)
            except OSError as exc:
                raise AgentControlError(f"{label} temp readback failed: {exc}") from exc
            if not _part:
                break
            _tchunks.append(_part)
        if b"".join(_tchunks) != bytes(new_bytes):
            raise AgentControlError(f"{label} temp bytes mismatch after exclusive create; live bytes untouched")
    except AgentControlError as _primary_tmp:
        _primary_tmp_exc = _primary_tmp
        raise
    finally:
        if _tfd is not None:
            try:
                os.close(_tfd)
            except OSError as close_exc:
                if _primary_tmp_exc is not None:
                    raise AgentControlError(
                        f"{label} temp primary [{_primary_tmp_exc}] + secondary close failed; live bytes preserved: {tmp}: {close_exc}"
                    ) from _primary_tmp_exc
                raise AgentControlError(
                    f"{label} temp close failed; live bytes preserved for manual recovery: {tmp}: {close_exc}"
                ) from close_exc

    def _drop_own_temp() -> None:
        """Remove the temp file only if it is still our exclusive creation.

        Requires the SAME fd-captured file identity AND bytes equal to the
        expected temporary serialization. Identity mismatch, changed content,
        alias, or unreadability all retain the temp: unknown bytes are never
        unlinked as potentially foreign, even when the inode matches but an
        external writer changed the contents.
        """
        try:
            if tmp.is_symlink():
                return
            cur = os.stat(tmp)
            if tmp_id is not None and (cur.st_dev, cur.st_ino) != tmp_id:
                return
            try:
                if tmp.read_bytes() != new_bytes:
                    return
            except OSError:
                return
            tmp.unlink(missing_ok=True)
        except OSError:
            pass

    try:
        if tmp.read_bytes() != new_bytes:
            _drop_own_temp()
            raise AgentControlError(f"{label} temp bytes mismatch; live bytes untouched")
    except OSError as exc:
        if isinstance(exc, AgentControlError):
            raise
        raise AgentControlError(f"{label} temp readback failed: {exc}") from exc
    # Re-verify live still equals expected_old immediately before replace
    # (detected interleave between temp write and replace).
    try:
        if state_path.read_bytes() != expected_old:
            _drop_own_temp()
            raise AgentControlError(
                f"{label} drift before replace; live bytes preserved for manual recovery"
            )
    except OSError as exc:
        if isinstance(exc, AgentControlError):
            raise
        _drop_own_temp()
        raise AgentControlError(f"{label} pre-replace recheck failed: {exc}") from exc
    # Re-verify the temp is still our known identity+bytes immediately before
    # publishing: a temp modified after verification must never be published.
    try:
        if tmp.is_symlink():
            raise AgentControlError(f"{label} temp is a symlink before replace; manual recovery required")
        _tmp_cur = os.stat(tmp)
        if tmp_id is not None and (_tmp_cur.st_dev, _tmp_cur.st_ino) != tmp_id:
            raise AgentControlError(f"{label} temp identity changed before replace; manual recovery required")
        if tmp.read_bytes() != new_bytes:
            raise AgentControlError(f"{label} temp bytes changed before replace; manual recovery required")
    except OSError as exc:
        if isinstance(exc, AgentControlError):
            raise
        raise AgentControlError(f"{label} temp pre-publish recheck failed: {exc}") from exc
    try:
        os.replace(tmp, state_path)
    except OSError as exc:
        raise AgentControlError(f"{label} replace failed; live bytes preserved for manual recovery: {exc}") from exc
    try:
        if state_path.read_bytes() != new_bytes:
            raise AgentControlError(f"{label} post-replace mismatch; manual recovery required")
    except OSError as exc:
        if isinstance(exc, AgentControlError):
            raise
        raise AgentControlError(f"{label} post-replace readback failed: {exc}") from exc


def revalidate_publication_surface(
    repo_root: Path,
    cfg: dict[str, Any],
    state_path: Path,
    reason_class: str,
    reason: str,
    executor: str,
    recorded_at: datetime,
    implementation_sha: str | None = None,
) -> Path:
    """Establish new immutable authority for legitimately regenerated publication bytes.

    Historical checkpoints are never rewritten. The new record explicitly
    supersedes the prior validation checkpoint for bounded publication-surface
    roles only; every other checkpoint-bound byte must match exactly.
    """
    # Existing reason enum cannot mint editorial authority: legacy writer only.
    if reason_class in EDITORIAL_REASON_CLASSES:
        raise AgentControlError(
            "publication revalidation writer refuses REVIEWED_EDITORIAL_CORRECTION "
            "(must use new versioned activation via survey_editorial_publication_v2)"
        )
    if reason_class not in REVALIDATION_REASON_CLASSES:
        raise AgentControlError(f"publication revalidation reason class unrecognized: {reason_class}")
    if not isinstance(reason, str) or not reason.strip():
        raise AgentControlError("publication revalidation requires a non-empty reason")
    if not isinstance(executor, str) or not executor.strip():
        raise AgentControlError("publication revalidation requires executor identity")
    state = pubset.load_json_strict_abs(repo_root, state_path, "Production State")
    # DM022 entry: full readiness at function entry (guard + completion).
    # Diagnostics below (validate_agent_state, detached proof) stay guard-free;
    # this writer refuses while the transition guard is held.
    _require_dm022_ready(repo_root, state_path)
    # Canonical revalidation writer refuses revised mode BEFORE destructive
    # action/output/guard creation (unless explicitly routed through the new
    # versioned operation). New H writer will call existing guarded
    # _exclusive_create_record_bytes/_atomic_replace_state_bytes APIs.
    try:
        pubset.assert_canonical_publication_mode(repo_root, cfg, state)
    except ValueError as exc:
        raise AgentControlError(f"canonical revalidation refused in revised mode: {exc}") from exc
    active, active_errors = resolve_active_publication_revalidation(repo_root, cfg, state)
    if active is not None and not active_errors:
        raise AgentControlError("active publication revalidation already validates current bytes; nothing to supersede")
    if state.get("lifecycle_state") != "VALIDATED_DRAFT":
        raise AgentControlError("publication revalidation requires VALIDATED_DRAFT lifecycle")
    if state.get("human_gates", {}).get("architecture_review") != "approved":
        raise AgentControlError("publication revalidation requires approved Architecture Review")
    if state.get("human_gates", {}).get("publication_preview") != "pending":
        raise AgentControlError("publication revalidation requires pending Publication Preview")
    if state.get("human_gate_provenance", {}).get("publication_preview") is not None:
        raise AgentControlError("publication revalidation forbids existing Publication Preview provenance")
    for gate in ("publication_preview", "freeze", "release"):
        if state.get("machine_checkpoints", {}).get(gate) != "pending":
            raise AgentControlError(f"publication revalidation forbids resolved {gate} checkpoint")
    exception = state.get("exception_gate", {})
    if exception.get("status") != "inactive":
        raise AgentControlError("publication revalidation forbids active Exception Gate")
    _, profile, source_root = _profile_and_source(repo_root, cfg, state)
    approval_path = source_root / cfg["state_authority"]["architecture_approval_path"]
    arch_auth = state.get("human_gate_provenance", {}).get("architecture_review")
    try:
        _approval_digest = pubset.sha256_repo_file(repo_root, arch_auth.get("path", ""), "Architecture approval") if isinstance(arch_auth, dict) else None
    except ValueError:
        _approval_digest = None
    if (
        not isinstance(arch_auth, dict)
        or arch_auth.get("path") != _rel(repo_root, approval_path, "Architecture approval")
        or _approval_digest != arch_auth.get("sha256")
    ):
        raise AgentControlError("publication revalidation requires intact Architecture approval provenance")
    validation_ref = state.get("checkpoint_provenance", {}).get("validation")
    if not isinstance(validation_ref, dict) or set(validation_ref) != {"path", "sha256"}:
        raise AgentControlError("publication revalidation requires validation checkpoint provenance")
    try:
        if pubset.sha256_repo_file(repo_root, validation_ref["path"], "validation checkpoint") != validation_ref.get("sha256"):
            raise AgentControlError("validation checkpoint provenance drift")
        prior_record = pubset.load_and_validate_json_strict(
            repo_root, validation_ref["path"], repo_root / CHECKPOINT_SCHEMA, label="revalidation prior Stage Checkpoint"
        )
    except ValueError as exc:
        raise AgentControlError(f"validation checkpoint unreadable: {exc}") from exc
    pending_basis = built_checked_pending_publication_basis(repo_root, cfg, state_path)
    if implementation_sha is not None and implementation_sha != pending_basis.head:
        raise AgentControlError("publication revalidation implementation must be actual current HEAD")
    publication_dir, survey_root = _revalidation_surface_roots(repo_root, cfg, state)
    superseded: list[dict[str, Any]] = []
    preserved: list[dict[str, Any]] = []
    for row in prior_record.get("artifacts", []):
        name, raw = row.get("name"), row.get("path")
        try:
            resolved = _revalidation_row_path(repo_root, raw, f"prior artifact {name}")
        except AgentControlError as exc:
            raise AgentControlError(str(exc)) from exc
        current_sha = pubset.sha256_repo_file(repo_root, raw, f"prior artifact {name}")
        under_surface = False
        for root_dir in (publication_dir, survey_root):
            try:
                resolved.resolve().relative_to(root_dir)
                under_surface = True
            except ValueError:
                continue
        if under_surface:
            if current_sha == row.get("sha256"):
                preserved.append({"name": name, "path": raw, "sha256": current_sha})
            else:
                superseded.append({
                    "name": name,
                    "path": raw,
                    "prior_sha256": row.get("sha256"),
                    "new_sha256": current_sha,
                    "byte_count": resolved.stat().st_size,
                })
        elif current_sha != row.get("sha256"):
            raise AgentControlError(f"upstream artifact drift outside publication surface: {name}")
        else:
            preserved.append({"name": name, "path": raw, "sha256": current_sha})
    if not superseded:
        raise AgentControlError("publication revalidation requires at least one regenerated publication artifact")
    expected_superseded = [
        {"name": name, "path": path, "prior_sha256": old, "new_sha256": new, "byte_count": size}
        for name, path, old, new, size in pending_basis.replacements
    ]
    expected_preserved = [
        {"name": name, "path": path, "sha256": sha}
        for name, path, sha in pending_basis.preserved
    ]
    if superseded != expected_superseded or preserved != expected_preserved:
        raise AgentControlError("publication revalidation rows differ from checked pending context")
    _verify_preserved_provenance(repo_root, cfg, state, validation_ref, superseded)
    publication_rows = superseded + preserved

    def unique_publication_path(name: str) -> Path:
        matches = [row for row in publication_rows if row.get("name") == name]
        if len(matches) != 1:
            raise AgentControlError(
                f"publication revalidation requires exactly one {name} artifact; found {len(matches)}"
            )
        return _revalidation_row_path(repo_root, matches[0]["path"], f"revalidation {name}")

    manuscript_path = unique_publication_path("reader-manuscript")
    gate_path = unique_publication_path("reader-surface-gate")
    manuscript_doc = bundle_doc = semantic_doc = visual_doc = None
    bundle_checks: list[dict[str, str]] = []
    bound_paths: dict[str, Path] = {}
    try:
        manuscript_doc = reader.validate_manuscript_manifest(
            repo_root, manuscript_path, issue_id=state["issue_id"]
        )
        bound_paths["manuscript"] = manuscript_path
        for row in publication_rows:
            path = core.repo_local_path(repo_root, row["path"], row["name"])
            if row["name"] == "quality-regression-bundle":
                bundle_doc = quality.validate_bundle(repo_root, path, issue_id=state["issue_id"])
                bound_paths["quality_bundle"] = path
    except ValueError as exc:
        raise AgentControlError(f"publication revalidation QA failed: {exc}") from exc
    if manuscript_doc is None or bundle_doc is None:
        raise AgentControlError("publication revalidation requires bound reader manuscript and quality bundle")
    try:
        for row in publication_rows:
            path = core.repo_local_path(repo_root, row["path"], row["name"])
            if row["name"] == "semantic-review":
                semantic_doc = reader.validate_review_record(repo_root, path, issue_id=state["issue_id"], expected_kind="SEMANTIC_EDITORIAL")
                bound_paths["semantic_review"] = path
            elif row["name"] == "visual-review":
                visual_doc = reader.validate_review_record(repo_root, path, issue_id=state["issue_id"], expected_kind="VISUAL")
                bound_paths["visual_review"] = path
    except ValueError as exc:
        raise AgentControlError(f"publication revalidation QA failed: {exc}") from exc
    if semantic_doc is None or visual_doc is None:
        raise AgentControlError("publication revalidation requires complete semantic and visual reviews")
    try:
        surface_gate.validate_reader_surface_gate(
            repo_root,
            gate_path,
            issue_id=state["issue_id"],
            publication_profile=profile["publication_profile"],
            expected_manuscript_path=manuscript_path,
            state_path=state_path,
        )
    except ValueError as exc:
        raise AgentControlError(f"publication revalidation Reader-Surface Gate failed: {exc}") from exc
    for check in bundle_doc.get("checks", []):
        if check.get("status") != "PASS":
            raise AgentControlError(f"publication revalidation quality check not PASS: {check.get('check_id')}")
        bundle_checks.append({"check_id": check.get("check_id"), "status": "PASS"})
    pdf_ref = bundle_doc.get("pdf", {})
    sequences = _revalidation_existing_sequences(repo_root, cfg, state)
    supersedes: dict[str, str] | None = None
    pointer = state.get("publication_revalidation_provenance")
    if pointer is not None:
        predecessor, predecessor_errors = _resolve_publication_revalidation(repo_root, cfg, state, live=False)
        if predecessor is None or predecessor_errors:
            raise AgentControlError("publication revalidation predecessor invalid: " + "; ".join(predecessor_errors))
        supersedes = {"path": pending_basis.predecessor_path, "sha256": pending_basis.predecessor_sha256}
    sequence = (max(sequences) + 1) if sequences else 1
    record_path = _revalidation_record_path(repo_root, cfg, state, sequence)
    if record_path.exists() or record_path.is_symlink():
        raise AgentControlError("publication revalidation sequence collision")
    establishment_state_sha = core.sha256_file(state_path)
    payload = {
        "schema_version": "2.0-rc1",
        "issue_id": state["issue_id"],
        "reason_class": reason_class,
        "reason": reason.strip(),
        "lifecycle": "VALIDATED_DRAFT",
        "prior_checkpoint": {"path": validation_ref["path"], "sha256": validation_ref["sha256"]},
        "superseded_artifacts": superseded,
        "preserved_artifacts": preserved,
        "validation": {
            "manuscript": _authority(repo_root, bound_paths["manuscript"], "revalidation manuscript"),
            "quality_bundle": _authority(repo_root, bound_paths["quality_bundle"], "revalidation quality bundle"),
            "semantic_review": _authority(repo_root, bound_paths["semantic_review"], "revalidation semantic review"),
            "visual_review": _authority(repo_root, bound_paths["visual_review"], "revalidation visual review"),
            "pdf": {"path": pdf_ref.get("path"), "sha256": pdf_ref.get("sha256"), "byte_count": pdf_ref.get("byte_count"), "page_count": semantic_doc.get("page_count")},
            "deterministic_checks": bundle_checks,
            "summary": f"post-VALIDATED_DRAFT publication-surface revalidation ({reason_class}): {len(superseded)} artifact(s) rebound with complete fresh QA; upstream authority preserved byte-identical",
        },
        "core": {
            "contract": core.contract_identity(repo_root, cfg, state["research_profile"], state["publication_profile"]),
            "implementation_commit_sha": pending_basis.head,
        },
        "executor": executor.strip(),
        "recorded_at": core.iso_utc(recorded_at),
        "supersedes": supersedes,
        "establishment": {
            "state_sha256": establishment_state_sha,
            "lifecycle": "VALIDATED_DRAFT",
            "architecture_review": "approved",
            "publication_preview": "pending",
            "freeze": "pending",
            "release": "pending",
            "implementation_commit_sha": pending_basis.head,
            "recorded_at": core.iso_utc(recorded_at),
        },
    }
    schema_gate.validate_instance(payload, repo_root / REVALIDATION_SCHEMA, label="Publication Surface Revalidation")
    final_errors = _validate_agent_state(repo_root, cfg, state, pending_basis)
    if final_errors:
        raise AgentControlError("pending publication basis changed before write: " + "; ".join(final_errors))
    original_state_bytes = state_path.read_bytes()
    if core.sha256_bytes(original_state_bytes) != pending_basis.state_sha256:
        raise AgentControlError("pending publication State bytes changed before write")
    # Known expected serializations (hashes are of expected bytes, never read-after-write blessing).
    record_bytes = core.json_bytes(payload)
    expected_record_sha = core.sha256_bytes(record_bytes)
    updated = deepcopy(state)
    updated["publication_revalidation_provenance"] = {
        "path": str(record_path.resolve().relative_to(repo_root.resolve())),
        "sha256": expected_record_sha,
    }
    state_bytes = core.json_bytes(updated)
    expected_state_sha = core.sha256_bytes(state_bytes)
    # Pre-mutation snapshot/basis recheck + ancestor safety (immediately before mutation).
    _reject_symlink_ancestors_reval(repo_root, record_path, "revalidation record")
    _reject_symlink_ancestors_reval(repo_root, state_path, "revalidation State")
    basis_recheck = _validate_agent_state(repo_root, cfg, pubset.load_json_strict_abs(repo_root, state_path, "Production State"), pending_basis)
    if basis_recheck:
        raise AgentControlError("pending publication basis changed before write: " + "; ".join(basis_recheck))
    if core.sha256_bytes(state_path.read_bytes()) != pending_basis.state_sha256:
        raise AgentControlError("pending publication State bytes changed before write")
    if core.repository_commit_sha(repo_root) != pending_basis.head:
        raise AgentControlError("pending publication HEAD changed before write")
    if record_path.is_symlink() or record_path.exists():
        raise AgentControlError(f"publication revalidation sequence collision: {record_path}")
    created = False
    wrote_state = False
    record_id: tuple[int, int] | None = None
    try:
        _reject_symlink_ancestors_reval(repo_root, record_path, "revalidation record")
        _reject_symlink_ancestors_reval(repo_root, state_path, "revalidation State")
        # DM022 prepublish (1/2): full readiness immediately before the canonical
        # revalidation record creation (late guard injected after entry must
        # refuse here with no record write).
        _require_dm022_ready(repo_root, state_path)
        # Exclusive record creation from known bytes (no exists-then-write TOCTOU).
        record_id = _exclusive_create_record_bytes(record_path, record_bytes, "revalidation record")
        created = True
        # Re-verify owned identity+bytes before adopting the record as the new
        # State reference: a same-byte replacement swapped in after creation
        # must never be adopted.
        if not _record_identity_matches(record_path, record_id, record_bytes):
            raise AgentControlError(
                f"revalidation record changed after exclusive create at {record_path}; "
                "live bytes preserved for manual recovery"
            )
        # DM022 prepublish (2/2): full readiness immediately before the canonical
        # State publish. Record prefix above may remain on refusal here only via
        # the existing owner-aware rollback below (no global atomicity claimed);
        # late guard must refuse here with no State write.
        _require_dm022_ready(repo_root, state_path)
        # Bounded temp+replace State from known bytes (no truncating write_json).
        _atomic_replace_state_bytes(state_path, original_state_bytes, state_bytes, "revalidation State")
        wrote_state = True
        post_errors = validate_agent_state(repo_root, cfg, pubset.load_json_strict_abs(repo_root, state_path, "Production State"))
        if post_errors:
            raise AgentControlError("resulting revalidation State invalid: " + "; ".join(post_errors))
    except Exception as exc:
        # DM022 rollback guard: no rollback writes while ANY guard is held or
        # readiness is unknown (guard present/completion/unknown). Only HIGH may
        # mutate while bound guard exists; late-guard refusal at 3247/3263 must
        # preserve prefix (record if created) and all State/record evidence,
        # never unlink/restore/replace under guard. Normal unguarded rollback
        # below runs only when full readiness passes (guard absent + completion
        # consistent when PREARCH active); existing owner-aware disposition +
        # identity checks then apply (no global atomicity claimed).
        try:
            _require_dm022_ready(repo_root, state_path)
        except Exception as _ready_exc:
            raise AgentControlError(
                f"revalidation refused with guard/unknown readiness; prefix preserved "
                f"(record if created), no rollback writes under guard, manual recovery required: {exc}"
            ) from exc
        # Owner-aware cleanup/restore; never delete unknown bytes; preserve cause.
        # Symlink ancestors are rechecked immediately here (not only at API
        # start): rollback must not traverse a swapped alias.
        try:
            _reject_symlink_ancestors_reval(repo_root, record_path, "revalidation record rollback")
            _reject_symlink_ancestors_reval(repo_root, state_path, "revalidation State rollback")
        except AgentControlError as alias_exc:
            raise AgentControlError(
                f"revalidation rollback refused unsafe path at rollback time; "
                f"live bytes preserved for manual recovery: {alias_exc}"
            ) from exc
        # Classify the ACTUAL State disposition regardless of the helper return
        # flag: os.replace may have succeeded before a post-rename readback
        # raised, leaving wrote_state=False while live State already references
        # the new record. The record must be preserved whenever State might
        # still reference it (exact known new, unknown, or unreadable).
        try:
            _cur_state: bytes | None = state_path.read_bytes()
        except OSError:
            _cur_state = None
        _state_is_original = _cur_state == original_state_bytes
        _state_is_new = _cur_state == state_bytes
        if _cur_state is None or (not _state_is_original and not _state_is_new):
            # Unknown/unreadable/foreign State: it might reference the record.
            # Preserve everything, delete nothing.
            if created:
                raise AgentControlError(
                    f"revalidation State disposition unknown after failure at {state_path}; "
                    "owned record preserved because State might still reference it, manual recovery required"
                ) from exc
            try:
                _exists_now = record_path.is_file() or record_path.is_symlink()
            except OSError:
                _exists_now = False
            if _exists_now:
                msg = str(exc)
                if "collision" in msg.lower() or "sequence collision" in msg:
                    raise
                raise AgentControlError(
                    f"revalidation left unknown record bytes at {record_path} with unknown State disposition; "
                    "no deletion performed, manual recovery required"
                ) from exc
            raise
        if _state_is_new:
            # Replacement succeeded (even if the helper raised on post-rename
            # readback): roll State back to original first, then handle record.
            try:
                _atomic_replace_state_bytes(state_path, state_bytes, original_state_bytes, "revalidation State rollback")
            except AgentControlError as rollback_exc:
                raise AgentControlError(
                    f"revalidation State rollback failed at {state_path}; owned record preserved because "
                    f"State might still reference it, manual recovery required: {rollback_exc}"
                ) from exc
            # State is original again: the record is now orphaned. Delete only
            # if it still holds exactly our known bytes AND our fd-captured
            # identity: a same-byte replacement (identical content, different
            # inode) is foreign evidence and must be retained, never unlinked.
            if created:
                if record_path.is_symlink():
                    raise AgentControlError(
                        f"revalidation rollback refused symlink record at {record_path}; manual recovery required"
                    ) from exc
                if not record_path.is_file():
                    raise AgentControlError(
                        f"revalidation record missing after failure at {record_path}; manual recovery required"
                    ) from exc
                try:
                    cur_record = record_path.read_bytes()
                except OSError as read_exc:
                    raise AgentControlError(
                        f"revalidation rollback refused unreadable record at {record_path}; manual recovery required"
                    ) from exc
                if cur_record != record_bytes:
                    raise AgentControlError(
                        f"revalidation rollback refused changed record bytes at {record_path} "
                        f"(expected {expected_record_sha[:16]}..); tampered evidence preserved, manual recovery required"
                    ) from exc
                if not _record_identity_matches(record_path, record_id, record_bytes):
                    raise AgentControlError(
                        f"revalidation rollback refused record file identity change at {record_path} "
                        "(same bytes, different file); foreign evidence preserved, manual recovery required"
                    ) from exc
                try:
                    record_path.unlink()
                except OSError as unlink_exc:
                    raise AgentControlError(
                        f"revalidation record cleanup failed at {record_path}; manual recovery required: {unlink_exc}"
                    ) from exc
            else:
                try:
                    _exists_now2 = record_path.is_file() or record_path.is_symlink()
                except OSError:
                    _exists_now2 = False
                if _exists_now2:
                    msg2 = str(exc)
                    if "collision" in msg2.lower() or "sequence collision" in msg2:
                        raise
                    raise AgentControlError(
                        f"revalidation left unknown record bytes at {record_path}; "
                        "no deletion performed, manual recovery required"
                    ) from exc
            raise
        # State is original (replacement never happened): record handling only.
        # Deletion additionally requires our fd-captured file identity: a
        # same-byte replacement is foreign evidence and must be retained.
        if created:
            if record_path.is_symlink():
                raise AgentControlError(
                    f"revalidation rollback refused symlink record at {record_path}; manual recovery required"
                ) from exc
            if not record_path.is_file():
                raise AgentControlError(
                    f"revalidation record missing after failure at {record_path}; manual recovery required"
                ) from exc
            try:
                cur_record = record_path.read_bytes()
            except OSError as read_exc:
                raise AgentControlError(
                    f"revalidation rollback refused unreadable record at {record_path}; manual recovery required"
                ) from exc
            if cur_record != record_bytes:
                raise AgentControlError(
                    f"revalidation rollback refused changed record bytes at {record_path} "
                    f"(expected {expected_record_sha[:16]}..); tampered evidence preserved, manual recovery required"
                ) from exc
            if not _record_identity_matches(record_path, record_id, record_bytes):
                raise AgentControlError(
                    f"revalidation rollback refused record file identity change at {record_path} "
                    "(same bytes, different file); foreign evidence preserved, manual recovery required"
                ) from exc
            try:
                record_path.unlink()
            except OSError as unlink_exc:
                raise AgentControlError(
                    f"revalidation record cleanup failed at {record_path}; manual recovery required: {unlink_exc}"
                ) from exc
        else:
            # No owned record: a file that appeared during the attempt (partial write
            # mismatch or competitor between precheck and exclusive create) must be
            # preserved, never deleted as unknown.
            try:
                exists_now = record_path.is_file() or record_path.is_symlink()
            except OSError:
                exists_now = False
            if exists_now:
                msg = str(exc)
                if "collision" in msg.lower() or "sequence collision" in msg:
                    raise
                raise AgentControlError(
                    f"revalidation left unknown record bytes at {record_path}; "
                    "no deletion performed, manual recovery required"
                ) from exc
        raise
    return record_path


def _path(root: Path, value: str | None) -> Path | None:
    if value is None:
        return None
    path = Path(value)
    return path if path.is_absolute() else root / path


def _parse_artifacts(root: Path, values: list[str]) -> dict[str, Path]:
    result: dict[str, Path] = {}
    for value in values:
        if "=" not in value:
            raise AgentControlError("--artifact must use NAME=PATH")
        name, raw = value.split("=", 1)
        if not name or not raw or name in result:
            raise AgentControlError("--artifact names/paths must be unique and non-empty")
        result[name] = _path(root, raw)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--config", default=str(core.DEFAULT_CONFIG))
    sub = parser.add_subparsers(dest="command", required=True)

    advance = sub.add_parser("advance-stage")
    advance.add_argument("--state", required=True)
    advance.add_argument("--artifact", action="append", default=[])
    advance.add_argument("--reviews")
    advance.add_argument("--summary", required=True)
    advance.add_argument("--recorded-at")
    advance.add_argument("--implementation-sha")

    arch = sub.add_parser("approve-architecture")
    arch.add_argument("--state", required=True)
    arch.add_argument("--reviewed-by", required=True)
    arch.add_argument("--reviewed-at", required=True)
    arch.add_argument("--review-reference", required=True)

    preview = sub.add_parser("approve-publication-preview")
    preview.add_argument("--state", required=True)
    preview.add_argument("--reviewed-by", required=True)
    preview.add_argument("--reviewed-at", required=True)
    preview.add_argument("--review-reference", required=True)

    revalidate = sub.add_parser("revalidate-publication-surface")
    revalidate.add_argument("--state", required=True)
    revalidate.add_argument("--reason-class", required=True)
    revalidate.add_argument("--reason", required=True)
    revalidate.add_argument("--executor", required=True)
    revalidate.add_argument("--recorded-at")
    revalidate.add_argument("--implementation-sha")

    refresh = sub.add_parser("refresh-mechanical-evidence")
    refresh.add_argument("--state", required=True)
    refresh.add_argument("--reason", required=True)
    refresh.add_argument("--executor", required=True)
    refresh.add_argument("--recorded-at")

    validate = sub.add_parser("validate-state")
    validate.add_argument("--state", required=True)

    args = parser.parse_args()
    root = Path(args.repo_root).resolve()
    config_path = _path(root, args.config)
    try:
        cfg = core.load_json(config_path)
        if args.command == "advance-stage":
            state_path = _path(root, args.state)
            checkpoint = build_stage_checkpoint(
                root,
                cfg,
                state_path,
                _parse_artifacts(root, args.artifact),
                _path(root, args.reviews),
                args.summary,
                core.parse_instant(args.recorded_at) if args.recorded_at else _now(),
                args.implementation_sha,
            )
            state = advance_with_checkpoint(root, cfg, state_path, checkpoint)
            print(json.dumps({
                "state": str(state_path.relative_to(root)),
                "checkpoint": str(checkpoint.relative_to(root)),
                "lifecycle_state": state["lifecycle_state"],
                "next_action": state["next_action"],
                "terminal_reason": state["terminal_reason"],
            }, indent=2))
            return 0
        if args.command == "approve-architecture":
            state_path = _path(root, args.state)
            state = approve_architecture(
                root,
                cfg,
                state_path,
                args.reviewed_by,
                core.parse_instant(args.reviewed_at),
                args.review_reference,
            )
            print(json.dumps({"state": str(state_path.relative_to(root)), "next_action": state["next_action"], "terminal_reason": state["terminal_reason"]}, indent=2))
            return 0
        if args.command == "approve-publication-preview":
            state_path = _path(root, args.state)
            state = approve_publication_preview(
                root,
                cfg,
                state_path,
                args.reviewed_by,
                core.parse_instant(args.reviewed_at),
                args.review_reference,
            )
            print(json.dumps({"state": str(state_path.relative_to(root)), "next_action": state["next_action"], "terminal_reason": state["terminal_reason"]}, indent=2))
            return 0
        if args.command == "revalidate-publication-surface":
            state_path = _path(root, args.state)
            record_path = revalidate_publication_surface(
                root,
                cfg,
                state_path,
                args.reason_class,
                args.reason,
                args.executor,
                core.parse_instant(args.recorded_at) if args.recorded_at else _now(),
                args.implementation_sha,
            )
            print(json.dumps({"state": str(state_path.relative_to(root)), "revalidation_record": str(record_path.relative_to(root))}, indent=2))
            return 0
        if args.command == "refresh-mechanical-evidence":
            # Scoped refresh-only hardening (no global core path-policy change):
            # refuse symlinked config ancestors BEFORE resolving the alias away.
            _config_raw_abs = config_path if config_path.is_absolute() else (root.resolve() / config_path)
            _cfg_cur = root.resolve()
            try:
                _cfg_parts = _config_raw_abs.parent.relative_to(_cfg_cur).parts
            except ValueError as exc:
                raise AgentControlError(f"refresh config escapes repository root: {config_path}") from exc
            for _part in _cfg_parts:
                _cfg_cur = _cfg_cur / _part
                if _cfg_cur.is_symlink():
                    raise AgentControlError(f"refresh config has symlinked ancestor component: {_cfg_cur}")
            if config_path.is_symlink():
                raise AgentControlError(f"refresh config is a symlink/refusal: {config_path}")
            canonical_config = (root / core.DEFAULT_CONFIG).resolve()
            if config_path.resolve() != canonical_config:
                raise AgentControlError("refresh-mechanical-evidence requires the canonical default config")
            # Lazy import: survey_weekly_derivation_v2 imports this controller at
            # top level, so a top-level refresh import would be circular.
            from scripts import survey_weekly_mechanical_refresh_v2 as refresh_owner
            state_path = _path(root, args.state)
            result = refresh_owner.refresh_mechanical_evidence(
                root,
                cfg,
                state_path,
                args.reason,
                args.executor,
                core.parse_instant(args.recorded_at) if args.recorded_at else _now(),
            )
            print(json.dumps(result, indent=2))
            return 0
        if args.command == "validate-state":
            state_path = core.repo_local_path(
                root,
                _rel(root, _path(root, args.state), "Production State"),
                "Production State",
            )
            state = pubset.load_json_strict_abs(root, state_path, "Production State")
            errors = validate_agent_state(root, cfg, state)
            if errors:
                raise AgentControlError(
                    "Production State invalid: " + "; ".join(errors)
                )
            print(json.dumps({
                "state": _rel(root, state_path, "Production State"),
                "valid": True,
                "lifecycle_state": state.get("lifecycle_state"),
                "next_action": state.get("next_action"),
                "terminal_reason": state.get("terminal_reason"),
            }, indent=2))
            return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
