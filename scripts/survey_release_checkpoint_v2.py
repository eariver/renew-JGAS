#!/usr/bin/env python3
"""Adopt the external FROZEN -> RELEASED boundary with one compact checkpoint.

The public Release workflow performs the irreversible/external work and exact-byte
reconciliation. This helper records that result using the same agent-first Stage
Checkpoint format as local stages, without recreating Action/Handoff ceremony.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from scripts import survey_agent_control_v2 as agent
from scripts import survey_production_v2 as core
from scripts import survey_publication_v2 as publication
from scripts import survey_schema_v2 as schema_gate


# DM022 pre-Architecture (C2 publication consumer). Contract a345bb95 S11,
# ROOT FULL 0425c530 S5. R6 site 15: expected FROZEN->RELEASED + freeze/manifest/
# record artifacts; PREARCH refuses as wrong family. Research own lineage distinct
# from publication supersedes. Detached history never calls live State validation;
# normal HIGH writer requires full LIVE validation/guard (here: agent State basis +
# passive DM022 readiness at entry/prepublish).
PREARCH_KIND = "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1"
PREARCH_REASON = "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION"


def _dm022_is_prearch_record(record: object) -> bool:
    return (
        isinstance(record, dict)
        and record.get("kind") == PREARCH_KIND
        and record.get("reason") == PREARCH_REASON
    )


def _dm022_require_research_operation_ready(
    repo_root: Path, state_path: Path
) -> None:
    """Passive READY full completion (G76 required, entry AND prepublish).

    Calls REQUIRED LOW.require_research_operation_ready(repo_root, state_path):
    guard ANY present refuses; PREARCH triplet requires owned completion receipt
    exact verify (checkpoint SHA + COPY-derived expected_after + seven_plan).
    No fallback to guard-only, no swallowed content-invalid, no legacy fallback.
    """
    from scripts import survey_research_authority_v2 as _low  # type: ignore
    _low.require_research_operation_ready(repo_root, state_path)


def build_release_checkpoint(
    repo_root: Path,
    cfg: dict,
    state_path: Path,
    merge_verification: Path,
    release_record: Path,
    recorded_at: datetime,
    core_stage_contract_path: Path | None = None,
) -> Path:
    state = core.load_json(state_path)
    agent.verify_agent_state_basis(repo_root, cfg, state)
    # DM022 READY entry: full guard+completion BEFORE any payload work.
    _dm022_require_research_operation_ready(repo_root, state_path)
    # R6 site 15 payload gate NARROW: FROZEN->RELEASED only; PREARCH refused
    # ONLY where Release payload/validation/freeze/publication activation
    # expected. Upstream research trio (evidence/materiality/completeness) and
    # other upstream history MUST pass through Release (ROOT §3, R6 site 2,
    # contract §11.2). A blanket scan over EVERY checkpoint_provenance entry
    # is WRONG (would refuse valid adopted research). Classification via
    # REQUIRED LOW typed loader (exact `reason`, not `reason_class`);
    # wrong-family fails before any CANONICAL fallback. Content-invalid
    # failures propagate (no swallow to legacy).
    from scripts import survey_research_authority_v2 as _low15  # type: ignore
    _prov = state.get("checkpoint_provenance") if isinstance(state, dict) else None
    if isinstance(_prov, dict):
        for _rk in ("validation", "freeze", "release"):
            _ref = _prov.get(_rk)
            if not isinstance(_ref, dict) or set(_ref) != {"path", "sha256"}:
                continue
            _typed = _low15.load_typed_checkpoint_record(repo_root, Path(_ref["path"]))
            if _typed["family"] == "PREARCH":
                raise ValueError(
                    f"DM022_WRONG_FAMILY for release checkpoint: PREARCH research "
                    f"node refused at {_rk} (expected FROZEN->RELEASED release)"
                )
    # Publication activation pointer (REVALIDATION_SCHEMA, NEVER Stage/LOW).
    # Precode ROOT §5.1: NEVER publication activation through LOW Stage/PREARCH
    # loader (unknown kind for VERSIONED_RENEWAL_ACTIVATION_V1). Use strict proper
    # publication ref parser (raw kind+reason for explicit PREARCH + SHA binding
    # for tampered hash, NOT just allow known string). Full publication validation
    # already happens via agent.verify_agent_state_basis at entry (top:
    # validate_agent_state → resolve_active_publication_revalidation with REVALIDATION
    # schema, prior binding, establishment, immutable rows). No redundant LOW decoder.
    # Valid upstream research trio in checkpoint_provenance is allowed above.
    _pub_ptr = state.get("publication_revalidation_provenance") if isinstance(state, dict) else None
    if isinstance(_pub_ptr, dict) and set(_pub_ptr) == {"path", "sha256"}:
        _pub_path = str(_pub_ptr.get("path")); _pub_sha = str(_pub_ptr.get("sha256"))
        if not isinstance(_pub_path, str) or not _pub_path or "\\" in _pub_path or "://" in _pub_path or len(_pub_sha) != 64 or any(c not in "0123456789abcdef" for c in _pub_sha):
            raise ValueError("DM022_WRONG_FAMILY for release checkpoint: publication_revalidation_provenance ref invalid (expected {path,sha256})")
        try:
            _pub_bytes = (repo_root / _pub_path).read_bytes()
        except OSError as exc:
            raise ValueError(f"DM022_WRONG_FAMILY for release checkpoint: publication activation unreadable: {exc}") from exc
        if hashlib.sha256(_pub_bytes).hexdigest() != _pub_sha:
            raise ValueError("DM022_WRONG_FAMILY for release checkpoint: publication activation SHA mismatch (tampered hash refused, not just allow known string)")
        try:
            _pub_raw = json.loads(_pub_bytes.decode("utf-8"))
        except Exception as exc:
            raise ValueError(f"DM022_WRONG_FAMILY for release checkpoint: publication activation not JSON: {exc}") from exc
        if _dm022_is_prearch_record(_pub_raw):
            raise ValueError(
                "DM022_WRONG_FAMILY for release checkpoint: PREARCH research "
                "node refused at publication_revalidation_provenance "
                "(expected publication activation, not research)"
            )
        try:
            _act_rec, _act_errs = agent.resolve_active_publication_revalidation(repo_root, cfg, state)
        except Exception as exc:
            raise ValueError(f"DM022_WRONG_FAMILY for release checkpoint: publication activation resolve failed: {exc}") from exc
        if _act_errs:
            raise ValueError(f"DM022_WRONG_FAMILY for release checkpoint: publication activation invalid: {'; '.join(_act_errs[:3])}")
        if _act_rec is None:
            raise ValueError("DM022_WRONG_FAMILY for release checkpoint: publication activation missing (expected VERSIONED/EDITORIAL/LEGACY, not PREARCH)")
    # NOTE: supplied Release Record PREARCH is refused downstream by
    # publication.validate_release_record R4 row31 explicit
    # _dm022_refuse_prearch_as_publication; valid upstream PREARCH trio does
    # NOT refuse here (required for DM022-adopted issues to reach RELEASED).
    if state.get("lifecycle_state") != "FROZEN":
        raise ValueError("release checkpoint requires FROZEN Production State")
    stage = cfg["orchestration"]["stage_plan"].get("FROZEN")
    if not isinstance(stage, dict) or stage.get("action_kind") != "WORKFLOW_DISPATCH" or stage.get("next_state") != "RELEASED":
        raise ValueError("FROZEN release stage contract is not canonical")
    release = publication.validate_release_record(repo_root, release_record)
    if release.get("issue_id") != state.get("issue_id"):
        raise ValueError("Release Record issue_id mismatch")
    verification_ref = release.get("merge_verification_path")
    if verification_ref != str(merge_verification.resolve().relative_to(repo_root.resolve())):
        raise ValueError("Release Record does not bind supplied Merge Verification path")
    if core.sha256_file(merge_verification) != release.get("merge_verification_sha256"):
        raise ValueError("Release Record does not bind supplied Merge Verification bytes")
    profile_path, profile, source_root = agent._profile_and_source(repo_root, cfg, state)
    # DM022 READY entry (already checked at top; re-assert after profile bind).
    _dm022_require_research_operation_ready(repo_root, state_path)
    artifacts = [
        agent._named_authority(repo_root, "merge-verification", merge_verification),
        agent._named_authority(repo_root, "release-record", release_record),
    ]
    agent._validate_stage_artifacts(repo_root, cfg, state, profile, artifacts)
    impl = core.repository_commit_sha(repo_root)
    contract = core.contract_identity(repo_root, cfg, state["research_profile"], state["publication_profile"])

    target_contract_path = core_stage_contract_path
    if target_contract_path is None:
        target_contract_path = source_root / "publication/v2/core-stage-contract-v2.json"

    core_stage_report = {
        "schema_version": "2.0-rc1",
        "check_id": agent.CORE_STAGE_REVIEW_ID,
        "status": "PASS",
        "issue_id": state["issue_id"],
        "from_state": "FROZEN",
        "to_state": "RELEASED",
        "production_state": {
            "path": agent._rel(repo_root, state_path, "Production State"),
            "sha256": core.sha256_file(state_path),
        },
        "production_profile": {
            "path": agent._rel(repo_root, profile_path, "Production Profile"),
            "sha256": core.sha256_file(profile_path),
        },
        "implementation_commit_sha": impl,
        "contract": contract,
        "artifacts": sorted(artifacts, key=lambda row: row["name"]),
        "recorded_at": core.iso_utc(recorded_at),
    }
    if target_contract_path.exists():
        if core.load_json(target_contract_path) != core_stage_report:
            raise ValueError(f"refusing divergent CORE_STAGE_CONTRACT overwrite: {target_contract_path}")
    else:
        target_contract_path.parent.mkdir(parents=True, exist_ok=True)
        core.write_json(target_contract_path, core_stage_report)

    core_stage_authority = agent._authority(repo_root, target_contract_path, "CORE_STAGE_CONTRACT result")
    result_authority = agent._authority(repo_root, release_record, "Release Record")
    payload = {
        "schema_version": "2.0-rc1",
        "issue_id": state["issue_id"],
        "from_state": "FROZEN",
        "to_state": "RELEASED",
        "checkpoints": ["release"],
        "recorded_at": core.iso_utc(recorded_at),
        "implementation": {
            "repository_commit_sha": impl,
            "orchestrator_version": cfg["orchestrator_version"],
        },
        "contract": contract,
        "artifacts": artifacts,
        "reviews": [
            {
                "check_id": agent.CORE_STAGE_REVIEW_ID,
                "kind": "DETERMINISTIC",
                "status": "PASS",
                "executor": "survey-production-v2-release.yml",
                "evidence": "Exact pre-transition Production State, Production Profile, Core contract identity, implementation identity, and stage release artifacts were verified before release adoption.",
                "result": core_stage_authority,
            },
            {
                "check_id": agent.RELEASE_RECONCILIATION_REVIEW_ID,
                "kind": "DETERMINISTIC",
                "status": "PASS",
                "executor": "survey-production-v2-release.yml",
                "evidence": "Public issue-only Release identity, target and downloaded asset bytes were reconciled against the frozen Release Manifest before adoption.",
                "result": result_authority,
            },
        ],
        "summary": "Exact frozen publication bytes were released or reconciled idempotently, CORE_STAGE_CONTRACT was verified, and the immutable Release Record was validated.",
    }
    # R6 site 15 payload validation: forward FROZEN->RELEASED only; PREARCH never
    # admitted via forward builder payload. Explicit check before schema gate.
    if _dm022_is_prearch_record(payload):
        raise ValueError(
            "DM022_WRONG_FAMILY for Release Stage Checkpoint: PREARCH payload refused "
            "(expected FROZEN->RELEASED, not EVIDENCE->EVIDENCE)"
        )
    schema_gate.validate_instance(payload, repo_root / agent.CHECKPOINT_SCHEMA, label="Release Stage Checkpoint")
    # DM022 prepublish re-check: full READY must still hold before writes.
    _dm022_require_research_operation_ready(repo_root, state_path)
    path = agent.canonical_checkpoint_path(repo_root, cfg, state)
    if path.exists():
        if core.load_json(path) != payload:
            raise ValueError("refusing divergent Release Stage Checkpoint overwrite")
    else:
        core.write_json(path, payload)
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--config", default=str(core.DEFAULT_CONFIG))
    parser.add_argument("--state", required=True)
    parser.add_argument("--merge-verification", required=True)
    parser.add_argument("--release-record", required=True)
    parser.add_argument("--core-stage-contract")
    parser.add_argument("--recorded-at")
    args = parser.parse_args()
    root = Path(args.repo_root).resolve()
    def path(value: str) -> Path:
        p = Path(value)
        return p.resolve() if p.is_absolute() else (root / p).resolve()
    try:
        cfg = core.load_json(path(args.config))
        when = core.parse_instant(args.recorded_at) if args.recorded_at else datetime.now(timezone.utc)
        contract_path = path(args.core_stage_contract) if args.core_stage_contract else None
        checkpoint = build_release_checkpoint(
            root, cfg, path(args.state), path(args.merge_verification), path(args.release_record), when,
            core_stage_contract_path=contract_path,
        )
        state = agent.advance_with_checkpoint(root, cfg, path(args.state), checkpoint)
        print(json.dumps({"checkpoint": str(checkpoint.relative_to(root)), "state": state}, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, json.JSONDecodeError, agent.AgentControlError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
