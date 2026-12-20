#!/usr/bin/env python3
"""Discovery provenance and profile-neutral Screening for Survey Production Core v2.

This module intentionally reuses the mature v1 *mechanical* contract pattern:
immutable inputs, bounded batches, exact hashes, complete-only acceptance, and
content-addressed accepted result sets. It does not reuse Weekly semantic fields
such as why_now or fixed A-L topic lanes.
"""

from __future__ import annotations

import argparse
import errno
import hashlib
import json
import os
import shutil
import stat
import sys
from pathlib import Path
from typing import Any, Iterable

from scripts import survey_production_v2 as core

DISCOVERY_SCHEMA = Path("schemas/survey-discovery-record.schema.json")
RUN_PACKAGE_SCHEMA = Path("schemas/screening-v2-run-package.schema.json")
RESULT_SCHEMA = Path("schemas/screening-v2-batch-result.schema.json")
PROMPT_PATH = Path("config/prompts/source-screening-v2.md")

ORIGINS = {
    "BASE",
    "CARRY_OVER",
    "REFERENCE_EXPANSION",
    "SUCCESSOR_EXPANSION",
    "PARALLEL_EXPANSION",
    "COMPETING_EXPANSION",
    "BRIDGE_EXPANSION",
    "GAP_FILL",
}
EXPANSION_REQUIRING_PARENT = {
    "REFERENCE_EXPANSION",
    "SUCCESSOR_EXPANSION",
    "PARALLEL_EXPANSION",
    "COMPETING_EXPANSION",
    "BRIDGE_EXPANSION",
}
DECISIONS = {"KEEP", "MAYBE", "DROP", "INSPECT"}
CONFIDENCE = {"low", "medium", "high"}

DISCOVERY_KEYS = {"schema_version", "issue_id", "discovery_id", "provenance", "source"}
PROVENANCE_KEYS = {"origin", "research_pass", "parent_refs", "obligation_ids", "reason"}
SOURCE_KEYS = {
    "source_type",
    "collector_id",
    "collector_run_id",
    "observed_at",
    "title",
    "locator",
    "raw_paths",
    "published_at",
    "summary_text",
    "metadata",
}
DECISION_KEYS = {
    "discovery_id",
    "decision",
    "reason",
    "scope_tags",
    "duplicate_group",
    "verification_targets",
    "confidence",
}


def canonical_line(value: dict[str, Any]) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    values: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, start=1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{lineno}: expected JSON object")
            values.append(value)
    return values


def write_jsonl(path: Path, records: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as fh:
        for record in records:
            fh.write(canonical_line(record))


def _exact_regular_files(directory: Path, expected: set[str], label: str) -> dict[str, Path]:
    if not directory.is_dir():
        raise ValueError(f"{label} directory missing: {directory}")
    entries = list(directory.iterdir())
    if any(path.is_symlink() for path in entries):
        raise ValueError(f"{label} may not contain symlinks")
    non_files = sorted(path.name for path in entries if not path.is_file())
    if non_files:
        raise ValueError(f"{label} may contain files only: {non_files}")
    actual = {path.name for path in entries}
    if actual != expected:
        raise ValueError(
            f"{label} must be complete and exact: missing={sorted(expected-actual)} extra={sorted(actual-expected)}"
        )
    return {path.name: path for path in entries}


def validate_discovery(record: dict[str, Any], expected_issue_id: str | None = None) -> list[str]:
    errors: list[str] = []
    extra = sorted(set(record) - DISCOVERY_KEYS)
    missing = sorted(DISCOVERY_KEYS - set(record))
    if extra:
        errors.append(f"unexpected discovery fields: {', '.join(extra)}")
    if missing:
        errors.append(f"missing discovery fields: {', '.join(missing)}")
        return errors
    if record.get("schema_version") != "2.0-rc1":
        errors.append("discovery schema_version must be 2.0-rc1")
    issue_id = record.get("issue_id")
    if not isinstance(issue_id, str) or not issue_id:
        errors.append("issue_id must be a non-empty string")
    elif expected_issue_id is not None and issue_id != expected_issue_id:
        errors.append(f"issue_id mismatch: {issue_id} != {expected_issue_id}")
    if not isinstance(record.get("discovery_id"), str) or not record["discovery_id"]:
        errors.append("discovery_id must be a non-empty string")

    provenance = record.get("provenance")
    if not isinstance(provenance, dict):
        errors.append("provenance must be an object")
    else:
        if set(provenance) != PROVENANCE_KEYS:
            errors.append("provenance fields must exactly match the v2 discovery contract")
        origin = provenance.get("origin")
        if origin not in ORIGINS:
            errors.append(f"unsupported discovery origin: {origin}")
        research_pass = provenance.get("research_pass")
        if not isinstance(research_pass, int) or research_pass < 0:
            errors.append("research_pass must be a non-negative integer")
        parents = provenance.get("parent_refs")
        obligations = provenance.get("obligation_ids")
        if not isinstance(parents, list) or any(not isinstance(x, str) or not x for x in parents):
            errors.append("parent_refs must be a list of non-empty strings")
            parents = []
        if not isinstance(obligations, list) or any(not isinstance(x, str) or not x for x in obligations):
            errors.append("obligation_ids must be a list of non-empty strings")
            obligations = []
        if isinstance(parents, list) and len(parents) != len(set(parents)):
            errors.append("parent_refs must be unique")
        if isinstance(obligations, list) and len(obligations) != len(set(obligations)):
            errors.append("obligation_ids must be unique")
        if origin in EXPANSION_REQUIRING_PARENT and not parents:
            errors.append(f"{origin} requires at least one parent_ref")
        if origin == "GAP_FILL" and not obligations:
            errors.append("GAP_FILL requires at least one obligation_id")
        if origin == "BASE" and parents:
            errors.append("BASE discovery must not claim parent_refs")
        if not isinstance(provenance.get("reason"), str) or not provenance["reason"].strip():
            errors.append("discovery provenance reason must be non-empty")

    source = record.get("source")
    if not isinstance(source, dict):
        errors.append("source must be an object")
    else:
        if set(source) != SOURCE_KEYS:
            errors.append("source fields must exactly match the v2 discovery contract")
        for key in ("source_type", "collector_id", "collector_run_id", "observed_at", "locator"):
            if not isinstance(source.get(key), str) or not source[key]:
                errors.append(f"source.{key} must be a non-empty string")
        try:
            core.parse_instant(str(source.get("observed_at", "")))
        except ValueError:
            errors.append("source.observed_at must be an offset-aware ISO-8601 instant")
        raw_paths = source.get("raw_paths")
        if not isinstance(raw_paths, list) or not raw_paths or any(not isinstance(x, str) or not x for x in raw_paths):
            errors.append("source.raw_paths must be a non-empty list of non-empty strings")
        if not isinstance(source.get("metadata"), dict):
            errors.append("source.metadata must be an object")
    return errors


def validate_discovery_set(records: list[dict[str, Any]], issue_id: str) -> None:
    if not records:
        raise ValueError("discovery set must not be empty")
    seen: set[str] = set()
    for idx, record in enumerate(records, start=1):
        errors = validate_discovery(record, issue_id)
        if errors:
            raise ValueError(f"discovery record {idx} invalid: {'; '.join(errors)}")
        discovery_id = record["discovery_id"]
        if discovery_id in seen:
            raise ValueError(f"duplicate discovery_id: {discovery_id}")
        seen.add(discovery_id)


def partition_batches(records: list[dict[str, Any]], max_records: int, max_json_chars: int) -> list[list[dict[str, Any]]]:
    if max_records < 1 or max_json_chars < 1:
        raise ValueError("batch limits must be positive")
    batches: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    chars = 0
    for record in records:
        size = len(canonical_line(record).decode("utf-8"))
        if size > max_json_chars:
            raise ValueError(f"single discovery record exceeds max_json_chars: {record['discovery_id']}")
        if current and (len(current) >= max_records or chars + size > max_json_chars):
            batches.append(current)
            current = []
            chars = 0
        current.append(record)
        chars += size
    if current:
        batches.append(current)
    return batches


def _rel(repo_root: Path, path: Path) -> str:
    return str(path.resolve().relative_to(repo_root.resolve()))


def _repo_file(repo_root: Path, value: str, label: str) -> Path:
    """Resolve one repository-local, regular file without following a symlink."""

    path = core.repo_local_path(repo_root, value, label)
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{label} missing or unsafe: {value}")
    return path


def _source_identity(record: dict[str, Any]) -> tuple[str, str, str, str]:
    source = record["source"]
    return tuple(source[key] for key in ("source_type", "collector_id", "collector_run_id", "locator"))


def _raw_paths(record: dict[str, Any]) -> set[str]:
    return set(record["source"]["raw_paths"])


def validate_discovery_expansion(
    repo_root: Path,
    root_records: list[dict[str, Any]],
    derived_records: list[dict[str, Any]],
    issue_id: str,
) -> dict[str, list[str]]:
    """Validate a derived Screening Discovery set against an accepted root graph.

    The derived set declares its expansion scope through exact ``parent_refs``.
    Every accepted root must be included in that parent closure. A derived set
    that silently drops even a disjoint root is invalid: downstream expansion
    must account for the complete accepted root graph, not merely the subset
    whose Raw paths or source identities happen to be reused.
    """

    validate_discovery_set(root_records, issue_id)
    validate_discovery_set(derived_records, issue_id)
    root_by_id = {record["discovery_id"]: record for record in root_records}
    derived_ids = {record["discovery_id"] for record in derived_records}
    root_ids = set(root_by_id)
    overlap = sorted(root_ids & derived_ids)
    if overlap:
        raise ValueError(f"derived Discovery reuses accepted root Discovery ID: {overlap}")

    accounted_root_ids: set[str] = set()
    for child in derived_records:
        child_id = child["discovery_id"]
        provenance = child["provenance"]
        origin = provenance["origin"]
        if origin not in EXPANSION_REQUIRING_PARENT:
            raise ValueError(
                f"derived Discovery {child_id} must use a parent-requiring expansion origin; got {origin}"
            )
        parent_refs = provenance["parent_refs"]
        if not parent_refs:
            raise ValueError(f"derived Discovery {child_id} requires at least one accepted root parent")
        unknown = sorted(set(parent_refs) - root_ids)
        if unknown:
            raise ValueError(
                f"derived Discovery {child_id} has parent_ref outside accepted root Discovery IDs: {unknown}"
            )
        parents = [root_by_id[parent_id] for parent_id in parent_refs]
        accounted_root_ids.update(parent_refs)

        parent_raw_paths = set().union(*(_raw_paths(parent) for parent in parents))
        child_paths = _raw_paths(child)
        missing_raw = sorted(child_paths - parent_raw_paths)
        if missing_raw:
            raise ValueError(
                f"derived Discovery {child_id} uses Raw path outside declared parent Raw union: {missing_raw}"
            )
        for raw_path in child_paths:
            _repo_file(repo_root, raw_path, f"derived Discovery {child_id} Raw path")

        child_identity = _source_identity(child)
        parent_identities = {_source_identity(parent) for parent in parents}
        if child_identity not in parent_identities:
            raise ValueError(
                f"derived Discovery {child_id} source identity is not rooted in a declared accepted parent"
            )
        parent_obligations = set().union(
            *(set(parent["provenance"]["obligation_ids"]) for parent in parents)
        )
        child_obligations = set(provenance["obligation_ids"])
        invented = sorted(child_obligations - parent_obligations)
        if invented:
            raise ValueError(
                f"derived Discovery {child_id} invents obligations outside declared parent union: {invented}"
            )

    unaccounted_root_ids = sorted(root_ids - accounted_root_ids)
    if accounted_root_ids != root_ids:
        raise ValueError(
            "accepted root Discovery silently omitted from derived parent closure: "
            f"unaccounted_root_ids={unaccounted_root_ids}"
        )

    return {
        "accounted_root_ids": sorted(accounted_root_ids),
    }


def compute_obligation_universe(
    profile_initial_ids: set[str],
    root_records: list[dict[str, Any]],
    effective_records: list[dict[str, Any]],
) -> set[str]:
    """Return U = P union named(R) union named(E) (contract 62b14add 4).

    ``profile_initial_ids`` comes from the already-loaded Profile
    ``research_scope.initial_obligations``; ``root_records``/``effective_records``
    are the already-validated canonical lists (no re-validation, no I/O, no
    State, no authority token). Caller enforces 3/5/U input coverage.
    """

    def _named(records: list[dict[str, Any]]) -> set[str]:
        result: set[str] = set()
        for record in records:
            provenance = record.get("provenance") if isinstance(record, dict) else None
            if not isinstance(provenance, dict):
                continue
            for oid in provenance.get("obligation_ids", []):
                if isinstance(oid, str) and oid:
                    result.add(oid)
        return result

    return set(profile_initial_ids) | _named(root_records) | _named(effective_records)


def find_declaration_loss(
    root_records: list[dict[str, Any]],
    effective_records: list[dict[str, Any]],
) -> list[tuple[str, str]]:
    """Return sorted uncovered ``(parent_id, OID)`` pairs (contract 62b14add 4.1).

    For every root record ``r`` and every declared OID ``o``, require an
    effective carrier ``e`` with ``o`` in its ``provenance.obligation_ids``
    that is either the identical DIRECT record or a valid derived child with
    ``r.discovery_id`` in its actual string-array ``provenance.parent_refs``.
    Global OID set equality is insufficient when two parents share one OID.
    Returns ``[]`` on pass. Pure: no I/O, no State, no authority token.
    """
    uncovered: list[tuple[str, str]] = []
    for root in root_records:
        if not isinstance(root, dict):
            continue
        parent_id = root.get("discovery_id")
        provenance = root.get("provenance")
        if not isinstance(parent_id, str) or not isinstance(provenance, dict):
            continue
        obligations = provenance.get("obligation_ids", [])
        if not isinstance(obligations, list):
            continue
        for oid in obligations:
            if not isinstance(oid, str) or not oid:
                continue
            carried = False
            for candidate in effective_records:
                if not isinstance(candidate, dict):
                    continue
                cand_prov = candidate.get("provenance")
                if not isinstance(cand_prov, dict):
                    continue
                cand_oids = cand_prov.get("obligation_ids", [])
                if not isinstance(cand_oids, list) or oid not in cand_oids:
                    continue
                if candidate.get("discovery_id") == parent_id:
                    carried = True
                    break
                parent_refs = cand_prov.get("parent_refs", [])
                if isinstance(parent_refs, list) and parent_id in parent_refs:
                    carried = True
                    break
            if not carried:
                uncovered.append((parent_id, oid))
    return sorted(uncovered)


def derive_bindings(
    oid: str,
    effective_records: list[dict[str, Any]],
    ledger_task_by_discovery: dict[str, list[str]],
) -> tuple[list[str], list[str]]:
    """Derive ``(sorted_discovery_ids, sorted_task_ids)`` for one OID.

    ``declaring`` preserves every effective DID declaring ``oid`` (including
    DROP rows, which yield no invented tasks since the Ledger binds no tasks
    to them); profile-only OIDs legitimately yield ``([], [])``. Pure: no
    I/O, no State, no authority token.
    """
    declaring = sorted(
        record["discovery_id"]
        for record in effective_records
        if isinstance(record, dict)
        and isinstance(record.get("provenance"), dict)
        and isinstance(record["provenance"].get("obligation_ids"), list)
        and oid in record["provenance"]["obligation_ids"]
        and isinstance(record.get("discovery_id"), str)
    )
    task_ids = sorted(
        {
            task_id
            for did in declaring
            for task_id in ledger_task_by_discovery.get(did, [])
        }
    )
    return (declaring, task_ids)


def check_new_operation_admission(
    root_records: list[dict[str, Any]],
    effective_records: list[dict[str, Any]],
) -> None:
    """Fail-closed new-operation gate: unknown source_type plus loss.

    Checks every validated root/effective Discovery record (including
    prospective DROP rows) against the canonical Evidence ``_source_class``
    leaf via a function-local import (precedent ``:397``; no top-level
    Screening<->Evidence cycle), then requires per-parent preservation via
    ``find_declaration_loss``. Call only on NEW prepare/accept branches
    before the first write; shared historical expansion/``_content`` cores
    keep their original semantics. Raises ``ValueError`` with
    ``unsupported source_type`` or ``DECLARATION_LOSS`` on refusal.
    """
    from scripts import survey_evidence_v2 as evidence_mod

    for record in (*root_records, *effective_records):
        source = record.get("source") if isinstance(record, dict) else None
        source_type = source.get("source_type") if isinstance(source, dict) else None
        evidence_mod._source_class(source_type)
    uncovered = find_declaration_loss(root_records, effective_records)
    if uncovered:
        raise ValueError(f"DECLARATION_LOSS uncovered={uncovered!r}")


_CORE_STAGE_CONTRACT_ID = "CORE_STAGE_CONTRACT"
_DCP_CHECKPOINT_SCHEMA = Path("schemas/stage-checkpoint-v2.schema.json")
_DCP_ARTIFACT_NAME = "discovery-acceptance"
_HISTORICAL_DCP_REPORT_KEYS = (
    "schema_version", "check_id", "status", "issue_id", "from_state", "to_state",
    "production_state", "production_profile", "implementation_commit_sha", "contract",
    "artifacts", "recorded_at",
)


def _is_hex(value: Any, length: int) -> bool:
    return (
        isinstance(value, str)
        and len(value) == length
        and all(char in "0123456789abcdefABCDEF" for char in value)
    )


def _resolve_repo_local_input(repo_root: Path, path: Path, label: str) -> Path:
    """Resolve a Path input repository-locally with no-follow ancestor rules.

    Absolute paths are used as given; relative paths keep caller working-directory
    semantics (as before) via abspath. Anything escaping the repository root
    refuses. Ancestor and leaf symlink/nonregular checks follow the existing
    map's ``_repo_file`` rules (per-part lstat walk, resolved containment
    recheck, regular-file leaf). Raises ``ValueError`` on refusal.
    """
    root = repo_root.resolve()
    raw = path if path.is_absolute() else Path(os.path.abspath(os.fspath(path)))
    absolute = Path(os.path.abspath(str(raw)))
    try:
        relative = absolute.relative_to(root)
    except ValueError as exc:
        raise ValueError(f"{label} must be repository-local: {path}") from exc
    # No-follow hardening BEFORE any resolving call: per-part lstat must not
    # follow a symlinked ancestor or leaf. core.repo_local_path/.resolve()
    # follows symlinks, so a leaf symlink would otherwise resolve to its target
    # and escape the symlink refusal. Refuse here via lstat.
    current = root
    for part in relative.parts:
        current = current / part
        try:
            st = os.lstat(current)
        except OSError as exc:
            raise ValueError(f"{label} missing or unsafe: {relative.as_posix()}") from exc
        if stat.S_ISLNK(st.st_mode):
            raise ValueError(f"{label} must not traverse symlinked path: {relative.as_posix()}")
    return _repo_file(repo_root, relative.as_posix(), label)


def _probe_readable_no_follow(path: Path, label: str) -> None:
    """Prove readability with a no-follow open probe (stronger than os.access)."""
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except OSError as exc:
        raise ValueError(f"{label} is unreadable: {path}") from exc
    try:
        os.close(fd)
    except OSError as exc:
        raise ValueError(f"{label} is unreadable: {path}") from exc


def _dcp_named_ref_map(rows: Any, label: str) -> dict[str, dict[str, str]]:
    """Local NamedRef map for the prepackage DCP chain (mirrors in-map reference).

    Unique/non-empty names with exact ``{name,path,sha256}`` shape and 64-hex
    digests, matching the ordinary LEGACY DCP predicates. Raises ``ValueError``.
    """
    if not isinstance(rows, list):
        raise ValueError(f"{label} artifacts must be an array")
    result: dict[str, dict[str, str]] = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"name", "path", "sha256"}:
            raise ValueError(f"{label} artifact must be exactly {{name,path,sha256}}")
        name = row["name"]
        if not isinstance(name, str) or not name or name in result:
            raise ValueError(f"{label} artifact names must be unique/non-empty")
        if not isinstance(row["path"], str) or not row["path"]:
            raise ValueError(f"{label} artifact path must be a non-empty string")
        if not _is_hex(row["sha256"], 64):
            raise ValueError(f"{label} artifact sha256 must be 64-hex")
        result[name] = {"name": name, "path": row["path"], "sha256": row["sha256"]}
    return result


def _validate_prepackage_dcp_claim(
    repo_root: Path,
    cfg: dict[str, Any],
    state: dict[str, Any],
    state_rel: str,
    profile_path: Path,
    profile_sha256: str,
    marker: Path,
    marker_sha256: str,
    issue_id: str,
) -> dict[str, str]:
    """Validate the State-named ordinary Discovery checkpoint (DCP) claim.

    Binds the actual claimed checkpoint authority before the caller returns a
    STAGE_CLAIMED context: claim shape ``{path,sha256}`` → record file bytes →
    stage-checkpoint schema (PREARCH-shaped records fail it; discovery is never
    a PREARCH checkpoint) → issue/producer/checkpoint-membership → exactly-one
    ``discovery-acceptance`` NamedRef → exactly-one CORE_STAGE_CONTRACT
    DETERMINISTIC PASS with every deterministic result ref file-rehashed →
    historical 12-key report with record-owned profile/contract/implementation
    equality and canonical State path-only (no live SHA comparison) → DCP
    artifact path+SHA equality with the canonical marker. A valid but unrelated
    marker refuses here (mismatched DCP vs marker). Uses only LIVE-appropriate
    normal authority (already-verified LIVE State/Profile/cfg bytes, state-free
    Discovery acceptance, content file checks); never the public resolver on a
    future package, never screening acceptance (not yet prepared), never agent
    publication/machine-checkpoint machinery. Returns the bound artifact
    ``{path, sha256}``. Raises ``ValueError`` on any refusal.
    """
    from scripts import survey_schema_v2 as schema_gate

    label = "prepackage Discovery checkpoint"
    provenance = state.get("checkpoint_provenance")
    claim = provenance.get("discovery") if isinstance(provenance, dict) else None
    if not isinstance(claim, dict) or set(claim) != {"path", "sha256"}:
        raise ValueError(f"{label} named claim must be exactly {{path,sha256}}")
    if not isinstance(claim["path"], str) or not claim["path"]:
        raise ValueError(f"{label} named claim path must be a non-empty string")
    if not _is_hex(claim["sha256"], 64):
        raise ValueError(f"{label} named claim sha256 must be 64-hex")
    record_path = _repo_file(repo_root, claim["path"], f"{label} record")
    if core.sha256_file(record_path) != claim["sha256"]:
        raise ValueError(f"{label} record bytes drift from named claim")
    try:
        record = schema_gate.load_and_validate_json(
            record_path, repo_root / _DCP_CHECKPOINT_SCHEMA, label=f"{label} record"
        )
    except (OSError, ValueError) as exc:
        raise ValueError(f"{label} record invalid: {exc}") from exc
    if record.get("issue_id") != issue_id:
        raise ValueError(f"{label} issue_id must equal preparation issue")
    try:
        plan = cfg["orchestration"]["stage_plan"]
    except (KeyError, TypeError) as exc:
        raise ValueError(f"production config lacks orchestration.stage_plan: {exc}") from exc
    if not isinstance(plan, dict):
        raise ValueError("production config stage_plan must be an object")
    from_state = record.get("from_state")
    to_state = record.get("to_state")
    matched = False
    for stage_from, stage in plan.items():
        if not isinstance(stage, dict):
            continue
        checkpoints = stage.get("checkpoints", [])
        if "discovery" in checkpoints and stage.get("next_state") == to_state and stage_from == from_state:
            matched = True
            break
    if not matched:
        raise ValueError(
            f"{label} producer mismatch: from_state={from_state!r} to_state={to_state!r} "
            "binds no config stage_plan discovery producer"
        )
    checkpoints = record.get("checkpoints")
    if not isinstance(checkpoints, list) or "discovery" not in checkpoints:
        raise ValueError(f"{label} must list discovery in checkpoints")
    artifact_map = _dcp_named_ref_map(record.get("artifacts"), label)
    if _DCP_ARTIFACT_NAME not in artifact_map:
        raise ValueError(
            f"{label} must carry exactly one {_DCP_ARTIFACT_NAME} artifact "
            f"(got {sorted(artifact_map)})"
        )
    # Mirror LOW exactly-one-role (B3): other valid named rows allowed, but
    # every row's file is rehashed (no total-cap refusal of legitimate old paths).
    for _name, _ref in artifact_map.items():
        _ref_path = _repo_file(repo_root, _ref["path"], f"{label} artifact {_name}")
        if core.sha256_file(_ref_path) != _ref["sha256"]:
            raise ValueError(f"{label} artifact {_name} FILE sha drift")
    reviews = record.get("reviews")
    if not isinstance(reviews, list) or not reviews:
        raise ValueError(f"{label} reviews must be a non-empty array")
    for row in reviews:
        if not isinstance(row, dict):
            raise ValueError(f"{label} review row must be an object")
        for key in ("check_id", "kind", "status"):
            if not isinstance(row.get(key), str) or not row[key]:
                raise ValueError(f"{label} review row lacks {key}")
    matches = [row for row in reviews if row.get("check_id") == _CORE_STAGE_CONTRACT_ID]
    if len(matches) != 1:
        raise ValueError(
            f"{label} requires exactly one {_CORE_STAGE_CONTRACT_ID} review (got {len(matches)})"
        )
    core_row = matches[0]
    if core_row.get("kind") != "DETERMINISTIC" or core_row.get("status") != "PASS":
        raise ValueError(f"{label} {_CORE_STAGE_CONTRACT_ID} must be a deterministic PASS review")
    result_ref = core_row.get("result")
    if not isinstance(result_ref, dict) or set(result_ref) != {"path", "sha256"}:
        raise ValueError(f"{label} {_CORE_STAGE_CONTRACT_ID} result must be ArtifactRef {{path,sha256}}")
    report_path = _repo_file(repo_root, result_ref["path"], f"{label} CORE report")
    if core.sha256_file(report_path) != result_ref["sha256"]:
        raise ValueError(f"{label} {_CORE_STAGE_CONTRACT_ID} result FILE sha drift")
    for row in reviews:
        if row.get("kind") != "DETERMINISTIC":
            continue
        ref = row.get("result")
        if not isinstance(ref, dict) or "path" not in ref or "sha256" not in ref:
            raise ValueError(f"{label} deterministic review result fields invalid: {row.get('check_id')!r}")
        extra = set(ref) - {"path", "sha256", "byte_count"}
        if extra:
            raise ValueError(f"{label} deterministic review result foreign keys: {sorted(extra)}")
        ref_abs = _repo_file(repo_root, ref["path"], f"{label} deterministic result {row.get('check_id')}")
        try:
            ref_raw = ref_abs.read_bytes()
        except OSError as exc:
            raise ValueError(f"{label} deterministic review result unreadable: {row.get('check_id')}") from exc
        if hashlib.sha256(ref_raw).hexdigest() != ref["sha256"]:
            raise ValueError(
                f"{label} deterministic review result FILE sha drift: {row.get('check_id')}"
            )
        if "byte_count" in ref and len(ref_raw) != ref["byte_count"]:
            raise ValueError(
                f"{label} deterministic review result byte_count mismatch: {row.get('check_id')}"
            )
    try:
        report = core.load_json(report_path)
    except (OSError, ValueError) as exc:
        raise ValueError(f"{label} CORE report unreadable: {exc}") from exc
    if set(report) != set(_HISTORICAL_DCP_REPORT_KEYS):
        raise ValueError(
            f"{label} CORE report must carry exactly the original 12 keys "
            f"(missing={sorted(set(_HISTORICAL_DCP_REPORT_KEYS) - set(report))} "
            f"extra={sorted(set(report) - set(_HISTORICAL_DCP_REPORT_KEYS))})"
        )
    if report.get("schema_version") != "2.0-rc1":
        raise ValueError(f"{label} CORE report schema_version must be 2.0-rc1")
    if report.get("check_id") != _CORE_STAGE_CONTRACT_ID or report.get("status") != "PASS":
        raise ValueError(f"{label} CORE report check_id/status must be CORE_STAGE_CONTRACT/PASS")
    if report.get("issue_id") != issue_id or report.get("issue_id") != record.get("issue_id"):
        raise ValueError(f"{label} CORE report issue_id must equal record and preparation issue")
    if report.get("from_state") != record.get("from_state") or report.get("to_state") != record.get("to_state"):
        raise ValueError(f"{label} CORE report from/to must equal record from/to")
    expected_profile = {"path": _rel(repo_root, profile_path), "sha256": profile_sha256}
    if report.get("production_profile") != expected_profile:
        raise ValueError(f"{label} CORE report production_profile must equal the bound profile file ref")
    report_state = report.get("production_state")
    if not isinstance(report_state, dict) or set(report_state) != {"path", "sha256"}:
        raise ValueError(f"{label} CORE report production_state fields invalid")
    if report_state.get("path") != state_rel:
        raise ValueError(
            f"{label} CORE report production_state must be the canonical State path only "
            f"(got {report_state.get('path')!r}, want {state_rel!r}; no live SHA comparison)"
        )
    expected_contract = record.get("contract")
    if not isinstance(expected_contract, dict):
        raise ValueError(f"{label} record contract missing (record-owned equality required)")
    if report.get("contract") != expected_contract:
        raise ValueError(f"{label} CORE report contract != record-owned contract")
    implementation = record.get("implementation")
    expected_impl = implementation.get("repository_commit_sha") if isinstance(implementation, dict) else None
    if not isinstance(expected_impl, str) or not _is_hex(expected_impl, 40):
        raise ValueError(f"{label} record implementation commit sha invalid")
    if report.get("implementation_commit_sha") != expected_impl:
        raise ValueError(f"{label} CORE report implementation != record-owned implementation")
    try:
        core.parse_instant(str(report.get("recorded_at", "")))
    except ValueError as exc:
        raise ValueError(f"{label} CORE report recorded_at invalid: {exc}") from exc
    if _dcp_named_ref_map(report.get("artifacts"), f"{label} report") != artifact_map:
        raise ValueError(f"{label} CORE report artifacts differ from record artifacts")
    ref = artifact_map[_DCP_ARTIFACT_NAME]
    if _rel(repo_root, marker) != ref["path"] or marker_sha256 != ref["sha256"]:
        raise ValueError(
            f"{label} {_DCP_ARTIFACT_NAME} does not bind the canonical marker "
            f"(record points at {ref['path']!r}; marker is {_rel(repo_root, marker)!r})"
        )
    return {"path": ref["path"], "sha256": ref["sha256"]}


def resolve_prepackage_root_effective(
    repo_root: Path,
    state_path: Path,
    discovery_path: Path,
    accepted_discovery_path: Path | None,
) -> dict[str, Any]:
    """PATH-only pre-package root/effective binding (R4 RB6, R5 section 4, ROOT 7.1).

    Derives the canonical marker ``source_root/discovery/discovery-accepted-v2.json``
    plus State/Profile provenance itself; the optional ``accepted_discovery_path``
    is an expected binding only (must equal the canonical marker when a marker
    is present) and ``None`` never suppresses a present marker. Only ``ENOENT``
    means absent; symlink/nonregular/unreadable/malformed markers refuse and a
    claimed accepted root never becomes a DIRECT fallback. All inputs resolve
    repository-locally with no-follow ancestor rules; issue/profile/ref hashes
    are checked, not just leaf probes.

    A present valid marker alone never establishes a claimed checkpoint
    binding: when State names a Discovery checkpoint (DCP), the actual claimed
    record is validated (path/ref/schema/report per the ordinary LEGACY DCP
    predicates) and its ``discovery-acceptance`` artifact must equal the
    marker, yielding ``STAGE_CLAIMED``. A mismatched DCP vs unrelated valid
    marker refuses. ``DISCOVERY_COLLECTED`` without a well-formed named claim
    refuses. Preserves the genuine initial no-marker DIRECT case
    (``NO_MARKER``) and the initial valid-marker pending case with no State
    claim (``CANONICAL_MARKER``).

    Returns ``authorityKind`` (``NO_MARKER`` | ``STAGE_CLAIMED`` |
    ``CANONICAL_MARKER``) plus ``basisMode`` (``DIRECT`` | ``DERIVED_EXPANSION``),
    overriding the R3 ``mode``/``marker_kind`` labels, with the R3 full context
    fields otherwise intact. Raises ``ValueError`` on any refusal.
    """
    repo_root = repo_root.resolve()
    state_abs = _resolve_repo_local_input(repo_root, state_path, "Screening preparation State")
    discovery_abs = _resolve_repo_local_input(repo_root, discovery_path, "Screening preparation Discovery")
    state = core.load_json(state_abs)
    cfg = core.load_json(repo_root / core.DEFAULT_CONFIG)
    implementation_sha = core.repository_commit_sha(repo_root)
    core.verify_state_basis(repo_root, cfg, state, implementation_sha)
    lifecycle = state.get("lifecycle_state")
    if lifecycle not in {"ISSUE_INITIALIZED", "DISCOVERY_COLLECTED"}:
        raise ValueError("Screening preparation requires ISSUE_INITIALIZED or DISCOVERY_COLLECTED state")
    profile_rel = state.get("profile", {}).get("path") if isinstance(state.get("profile"), dict) else None
    if not isinstance(profile_rel, str) or not profile_rel:
        raise ValueError("Screening package State profile authority is missing")
    profile_path = _repo_file(repo_root, profile_rel, "Screening package Profile")
    profile = core.load_json(profile_path)
    if profile.get("issue_id") != state.get("issue_id"):
        raise ValueError("Screening package State/Discovery issue identity divergence")
    issue_id = state["issue_id"]
    supplied_records = read_jsonl(discovery_abs)
    validate_discovery_set(supplied_records, issue_id)
    discovery_sha256 = core.sha256_file(discovery_abs)
    paths = profile.get("paths", {}) if isinstance(profile.get("paths"), dict) else {}
    source_root_rel = paths.get("source_root")
    if not isinstance(source_root_rel, str) or not source_root_rel:
        raise ValueError("Production Profile source_root is missing")
    source_root = core.repo_local_path(repo_root, source_root_rel, "Production Profile source_root")
    marker = source_root / "discovery/discovery-accepted-v2.json"
    try:
        os.lstat(marker)
        marker_exists = True
    except OSError as exc:
        if exc.errno == errno.ENOENT:
            marker_exists = False
        else:
            raise ValueError(f"accepted Discovery marker unreadable: {marker}") from exc
    if marker_exists:
        # Harden the marker itself repository-locally (ancestors + leaf,
        # no-follow), then prove readability with a no-follow open probe.
        marker = _resolve_repo_local_input(repo_root, marker, "accepted Discovery marker")
        _probe_readable_no_follow(marker, "accepted Discovery marker")
        from scripts import survey_discovery_v2 as discovery_mod

        try:
            accepted = discovery_mod.validate_acceptance(repo_root, marker)
        except (OSError, ValueError) as exc:
            raise ValueError(f"accepted Discovery marker invalid: {exc}") from exc
        root_rel = accepted.get("discovery_path")
        if not isinstance(root_rel, str) or not root_rel:
            raise ValueError("accepted Discovery marker Discovery path missing")
        root_path = _repo_file(repo_root, root_rel, "accepted Discovery JSONL")
        root_sha256 = core.sha256_file(root_path)
        if root_sha256 != accepted.get("discovery_sha256"):
            raise ValueError("accepted Discovery JSONL SHA drift")
        root_records = read_jsonl(root_path)
        validate_discovery_set(root_records, issue_id)
        accepted_ids = {row["discovery_id"] for row in accepted.get("records", [])}
        root_ids = {row["discovery_id"] for row in root_records}
        if accepted_ids != root_ids:
            raise ValueError("accepted Discovery graph IDs differ from accepted Discovery JSONL")
        accepted_sha256 = core.sha256_file(marker)
        accepted_count: int | None = accepted.get("record_count")
        if accepted_discovery_path is not None:
            expected = _resolve_repo_local_input(
                repo_root, accepted_discovery_path, "supplied accepted Discovery path"
            )
            try:
                if expected.resolve() != marker.resolve():
                    raise ValueError("supplied accepted Discovery path does not match canonical marker")
            except OSError as exc:
                raise ValueError("supplied accepted Discovery path does not match canonical marker") from exc
            if core.sha256_file(expected) != accepted_sha256:
                raise ValueError("supplied accepted Discovery path does not match canonical marker bytes")
        # Bind the State-named DCP claim (astra review #1): a present valid
        # marker alone never establishes a claimed checkpoint binding. A named
        # claim validates through the actual record/ref/schema/report chain and
        # must select this marker (STAGE_CLAIMED); a mismatched DCP vs an
        # unrelated valid marker refuses. No claim + DISCOVERY_COLLECTED
        # refuses (missing named claim); no claim + ISSUE_INITIALIZED keeps the
        # genuine initial valid-marker pending case (CANONICAL_MARKER).
        provenance = state.get("checkpoint_provenance")
        dcp_claim = provenance.get("discovery") if isinstance(provenance, dict) else None
        if dcp_claim is not None:
            _validate_prepackage_dcp_claim(
                repo_root,
                cfg,
                state,
                _rel(repo_root, state_abs),
                profile_path,
                core.sha256_file(profile_path),
                marker,
                accepted_sha256,
                issue_id,
            )
            authority_kind = "STAGE_CLAIMED"
        elif lifecycle == "DISCOVERY_COLLECTED":
            raise ValueError(
                "Stage-claimed lifecycle DISCOVERY_COLLECTED requires a named Discovery checkpoint claim"
            )
        else:
            authority_kind = "CANONICAL_MARKER"
        try:
            supplied_resolved = discovery_abs.resolve()
            root_resolved = root_path.resolve()
        except OSError as exc:
            raise ValueError("Screening Discovery basis does not match session root/effective basis") from exc
        if supplied_resolved == root_resolved:
            if discovery_sha256 != root_sha256:
                raise ValueError("direct Screening basis does not bind accepted Discovery bytes")
            return {
                "authorityKind": authority_kind,
                "basisMode": "DIRECT",
                "profile": profile,
                "profile_path": profile_path,
                "profile_sha256": core.sha256_file(profile_path),
                "state": state,
                "state_sha256": core.sha256_file(state_abs),
                "root_records": root_records,
                "root_path": root_path,
                "root_sha256": root_sha256,
                "root_record_count": len(root_records),
                "records": root_records,
                "discovery_path": discovery_abs,
                "discovery_sha256": discovery_sha256,
                "discovery_record_count": len(supplied_records),
                "accepted_path": marker,
                "accepted_sha256": accepted_sha256,
                "accepted_record_count": accepted_count,
            }
        accounting = validate_discovery_expansion(repo_root, root_records, supplied_records, issue_id)
        return {
            "authorityKind": authority_kind,
            "basisMode": "DERIVED_EXPANSION",
            "profile": profile,
            "profile_path": profile_path,
            "profile_sha256": core.sha256_file(profile_path),
            "state": state,
            "state_sha256": core.sha256_file(state_abs),
            "root_records": root_records,
            "root_path": root_path,
            "root_sha256": root_sha256,
            "root_record_count": len(root_records),
            "records": supplied_records,
            "discovery_path": discovery_abs,
            "discovery_sha256": discovery_sha256,
            "discovery_record_count": len(supplied_records),
            "accepted_path": marker,
            "accepted_sha256": accepted_sha256,
            "accepted_record_count": accepted_count,
            **accounting,
        }
    provenance = state.get("checkpoint_provenance")
    stage_claimed = lifecycle == "DISCOVERY_COLLECTED" or (
        isinstance(provenance, dict) and provenance.get("discovery") is not None
    )
    if stage_claimed:
        raise ValueError("Stage claimed accepted Discovery but marker is missing")
    if accepted_discovery_path is not None:
        raise ValueError("supplied accepted Discovery path has no canonical marker to bind")
    return {
        "authorityKind": "NO_MARKER",
        "basisMode": "DIRECT",
        "profile": profile,
        "profile_path": profile_path,
        "profile_sha256": core.sha256_file(profile_path),
        "state": state,
        "state_sha256": core.sha256_file(state_abs),
        "root_records": supplied_records,
        "root_path": discovery_abs,
        "root_sha256": discovery_sha256,
        "root_record_count": len(supplied_records),
        "records": supplied_records,
        "discovery_path": discovery_abs,
        "discovery_sha256": discovery_sha256,
        "discovery_record_count": len(supplied_records),
        "accepted_path": None,
        "accepted_sha256": None,
        "accepted_record_count": None,
    }


def _canonical_root_acceptance(
    repo_root: Path, package: dict[str, Any]
) -> tuple[Path, Path | None]:
    """Return the State-bound accepted Discovery path and acceptance, if present."""

    basis = package.get("basis")
    if not isinstance(basis, dict):
        raise ValueError("Screening package basis is missing")
    state_path = _repo_file(repo_root, basis.get("state_path"), "Screening package State")
    state = core.load_json(state_path)
    if state.get("issue_id") != package.get("issue_id"):
        raise ValueError("Screening package State/Discovery issue identity divergence")
    profile_ref = state.get("profile")
    if not isinstance(profile_ref, dict):
        raise ValueError("Screening package State profile authority is missing")
    profile_path = _repo_file(repo_root, profile_ref.get("path"), "Screening package Profile")
    profile = core.load_json(profile_path)
    source_root = core.repo_local_path(
        repo_root, profile.get("paths", {}).get("source_root"), "Production Profile source_root"
    )
    acceptance_path = source_root / "discovery/discovery-accepted-v2.json"
    if acceptance_path.is_symlink():
        raise ValueError("accepted Discovery acceptance is symlinked")
    if not acceptance_path.is_file():
        return source_root / "discovery/discovery-v2.jsonl", None
    return acceptance_path, acceptance_path


def resolve_effective_discovery_basis(
    repo_root: Path,
    package_path: Path,
    implementation_sha: str | None = None,
    accepted_root_path: Path | None = None,
) -> dict[str, Any]:
    """Resolve the root or mechanically validated derived Discovery basis.

    ``accepted_root_path`` is used by stage validation to bind the resolver to
    the exact accepted Discovery artifact in the Stage/Checkpoint authority.
    It is intentionally optional for legacy direct-basis unit fixtures that do
    not materialize a Discovery acceptance artifact.
    """

    del implementation_sha
    repo_root = repo_root.resolve()
    package_path = package_path.resolve()
    package = core.load_json(package_path)
    basis = package.get("basis")
    if not isinstance(basis, dict):
        raise ValueError("Screening package basis is missing")
    derived_path = _repo_file(repo_root, basis.get("discovery_path"), "Screening package Discovery")
    derived_sha256 = core.sha256_file(derived_path)
    if derived_sha256 != basis.get("discovery_sha256"):
        raise ValueError("Screening package basis drift: discovery_sha256")
    derived_records = read_jsonl(derived_path)
    validate_discovery_set(derived_records, package["issue_id"])

    acceptance_path, acceptance_marker = _canonical_root_acceptance(repo_root, package)
    if acceptance_marker is None:
        if accepted_root_path is not None:
            raise ValueError("accepted Discovery authority is missing for derived Screening basis")
        return {
            "mode": "DIRECT",
            "path": derived_path,
            "discovery_path": derived_path,
            "sha256": derived_sha256,
            "root_path": derived_path,
            "root_sha256": derived_sha256,
            "root_records": derived_records,
            "records": derived_records,
            "accounted_root_ids": sorted(row["discovery_id"] for row in derived_records),
        }

    from scripts import survey_discovery_v2 as discovery

    accepted = discovery.validate_acceptance(repo_root, acceptance_path)
    root_path = _repo_file(repo_root, accepted["discovery_path"], "accepted Discovery JSONL")
    if accepted_root_path is not None and root_path.resolve() != accepted_root_path.resolve():
        raise ValueError("Screening package root Discovery differs from accepted Stage Discovery authority")
    root_sha256 = core.sha256_file(root_path)
    if root_sha256 != accepted["discovery_sha256"]:
        raise ValueError("accepted Discovery JSONL SHA drift")
    root_records = read_jsonl(root_path)
    validate_discovery_set(root_records, package["issue_id"])
    accepted_ids = {row["discovery_id"] for row in accepted["records"]}
    root_ids = {row["discovery_id"] for row in root_records}
    if accepted_ids != root_ids:
        raise ValueError("accepted Discovery graph IDs differ from accepted Discovery JSONL")

    if derived_path.resolve() == root_path.resolve():
        if derived_sha256 != root_sha256:
            raise ValueError("direct Screening basis does not bind accepted Discovery bytes")
        return {
            "mode": "DIRECT",
            "path": root_path,
            "discovery_path": root_path,
            "sha256": root_sha256,
            "root_path": root_path,
            "root_sha256": root_sha256,
            "root_records": root_records,
            "records": root_records,
            "accounted_root_ids": sorted(root_ids),
        }

    accounting = validate_discovery_expansion(repo_root, root_records, derived_records, package["issue_id"])
    return {
        "mode": "DERIVED_EXPANSION",
        "path": derived_path,
        "discovery_path": derived_path,
        "sha256": derived_sha256,
        "root_path": root_path,
        "root_sha256": root_sha256,
        "root_records": root_records,
        "records": derived_records,
        **accounting,
    }


def resolve_active_screening_acceptance(
    repo_root: Path,
    state_path: Path,
    implementation_sha: str | None = None,
) -> dict[str, Any]:
    """Resolve and validate the Screening acceptance adopted by State.

    Once Screening has advanced, the accepted-directory contents are
    historical storage.  The passed Screening Stage Checkpoint is the only
    active-authority selector; its exact artifact is then revalidated under
    the current Screening contract.
    """
    repo_root = repo_root.resolve()
    state_path = state_path.resolve()
    state = core.load_json(state_path)
    if state.get("lifecycle_state") not in core.LIFECYCLE:
        raise ValueError("Production State lifecycle_state invalid")
    if core.LIFECYCLE.index(state["lifecycle_state"]) <= core.LIFECYCLE.index("DISCOVERY_COLLECTED"):
        raise ValueError(
            "active Screening acceptance requires a post-Screening Production State"
        )
    cfg = core.load_json(repo_root / core.DEFAULT_CONFIG)
    current_impl = core.repository_commit_sha(repo_root, implementation_sha)
    from scripts import survey_agent_control_v2 as agent

    resolved = agent.resolve_checkpoint_artifact(
        repo_root,
        cfg,
        state,
        "screening",
        "screening-acceptance",
    )
    acceptance_path = resolved["artifact_path"]
    # Screening packages are commonly created immediately before the
    # Screening -> Candidates transition and therefore retain the exact State
    # SHA from that earlier lifecycle boundary. The reviewed agent-first
    # compatibility scope rechecks that historical package/acceptance binding
    # while still validating the current State and current Core contract.
    from scripts import survey_agent_tool_v2 as runtime_tool

    with runtime_tool.current_stage_basis_override():
        acceptance = validate_acceptance(repo_root, acceptance_path, current_impl)
    return {
        **resolved,
        "path": acceptance_path,
        "acceptance": acceptance,
        "implementation_sha": current_impl,
    }


def prepare_package(
    repo_root: Path,
    state_path: Path,
    discovery_path: Path,
    output_dir: Path,
    implementation_sha: str,
    max_records: int = 50,
    max_json_chars: int = 120_000,
) -> Path:
    cfg = core.load_json(repo_root / core.DEFAULT_CONFIG)
    state = core.load_json(state_path)
    core.verify_state_basis(repo_root, cfg, state, implementation_sha)
    if state["lifecycle_state"] not in {"ISSUE_INITIALIZED", "DISCOVERY_COLLECTED"}:
        raise ValueError("Screening preparation requires ISSUE_INITIALIZED or DISCOVERY_COLLECTED state")
    profile_path = repo_root / state["profile"]["path"]
    profile = core.load_json(profile_path)
    issue_id = state["issue_id"]
    records = read_jsonl(discovery_path)
    validate_discovery_set(records, issue_id)
    # P1/P2 new-operation preflight (contract 62b14add sections 3-4, precode
    # ROOT bfb72bf2 section 7): PATH-only true-R/E binding plus unknown
    # source_type (incl prospective DROP) and per-parent declaration-loss
    # refusal before the first batch-directory/package write. Shared
    # historical expansion/_content semantics are unchanged.
    _prepackage = resolve_prepackage_root_effective(repo_root, state_path, discovery_path, None)
    check_new_operation_admission(_prepackage["root_records"], _prepackage["records"])

    prompt_path = repo_root / PROMPT_PATH
    result_schema_path = repo_root / RESULT_SCHEMA
    if not prompt_path.is_file() or not result_schema_path.is_file():
        raise ValueError("Screening v2 prompt/result contract files are missing")

    if output_dir.exists() and any(output_dir.iterdir()):
        raise ValueError(f"refusing to overwrite non-empty Screening package directory: {output_dir}")
    batch_dir = output_dir / "input/batches"
    batch_dir.mkdir(parents=True, exist_ok=True)
    batch_meta: list[dict[str, Any]] = []
    for index, batch in enumerate(partition_batches(records, max_records, max_json_chars), start=1):
        batch_id = f"batch-{index:03d}"
        path = batch_dir / f"{batch_id}.jsonl"
        write_jsonl(path, batch)
        batch_meta.append(
            {
                "batch_id": batch_id,
                "path": f"input/batches/{batch_id}.jsonl",
                "record_count": len(batch),
                "sha256": core.sha256_file(path),
            }
        )

    package = {
        "schema_version": "2.0-rc1",
        "issue_id": issue_id,
        "research_profile": profile["research_profile"],
        "basis": {
            "profile_path": _rel(repo_root, profile_path),
            "profile_sha256": core.sha256_file(profile_path),
            "state_path": _rel(repo_root, state_path),
            "state_sha256": core.sha256_file(state_path),
            "discovery_path": _rel(repo_root, discovery_path),
            "discovery_sha256": core.sha256_file(discovery_path),
        },
        "prompt": {"path": str(PROMPT_PATH), "sha256": core.sha256_file(prompt_path)},
        "result_contract": {"path": str(RESULT_SCHEMA), "sha256": core.sha256_file(result_schema_path)},
        "input": {
            "record_count": len(records),
            "batch_policy": {"max_records": max_records, "max_json_chars": max_json_chars},
            "batches": batch_meta,
        },
        "expected_outputs": {
            "file_pattern": "results/batch-###.json",
            "one_result_per_batch": True,
            "schema_version": "2.0-rc1",
        },
        "rules": [
            "Exactly one decision is required for every discovery record and no extra discovery_id is allowed.",
            "Core Screening uses free-form scope_tags; Weekly why_now and fixed A-L topic lanes are not result fields.",
            "Discovery provenance is not evidence of materiality; uncertain records remain INSPECT/MAYBE until verified.",
        ],
    }
    package_path = output_dir / "package.json"
    core.write_json(package_path, package)
    return package_path


def validate_decision(decision: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if set(decision) != DECISION_KEYS:
        errors.append("decision fields must exactly match Screening v2; Weekly why_now/topic-lane fields are forbidden")
        return errors
    if not isinstance(decision.get("discovery_id"), str) or not decision["discovery_id"]:
        errors.append("discovery_id must be non-empty")
    if decision.get("decision") not in DECISIONS:
        errors.append("decision must be KEEP/MAYBE/DROP/INSPECT")
    if not isinstance(decision.get("reason"), str) or not decision["reason"].strip():
        errors.append("reason must be non-empty")
    for key in ("scope_tags", "verification_targets"):
        values = decision.get(key)
        if not isinstance(values, list) or any(not isinstance(x, str) or not x for x in values):
            errors.append(f"{key} must be a list of non-empty strings")
        elif len(values) != len(set(values)):
            errors.append(f"{key} must be unique")
    duplicate_group = decision.get("duplicate_group")
    if duplicate_group is not None and (not isinstance(duplicate_group, str) or not duplicate_group):
        errors.append("duplicate_group must be null or a non-empty string")
    if decision.get("confidence") not in CONFIDENCE:
        errors.append("confidence must be low/medium/high")
    return errors


def expected_result_basis(repo_root: Path, package_path: Path, package: dict[str, Any], batch: dict[str, Any]) -> dict[str, str]:
    return {
        "package_sha256": core.sha256_file(package_path),
        "batch_sha256": batch["sha256"],
        "profile_sha256": package["basis"]["profile_sha256"],
        "state_sha256": package["basis"]["state_sha256"],
        "prompt_sha256": package["prompt"]["sha256"],
        "result_contract_sha256": package["result_contract"]["sha256"],
    }


def _validate_archived_screening_files(package_path: Path, package: dict[str, Any]) -> None:
    acceptance_path = package_path.parent / "screening-accepted.json"
    if not acceptance_path.is_file():
        return
    acceptance = core.load_json(acceptance_path)
    if core.sha256_file(package_path) != acceptance.get("package_sha256"):
        raise ValueError("accepted Screening package copy changed")
    batch_meta = {row.get("batch_id"): row for row in acceptance.get("batches", []) if isinstance(row, dict)}
    expected_inputs = {f"{batch['batch_id']}.jsonl" for batch in package["input"]["batches"]}
    expected_results = {f"{batch['batch_id']}.json" for batch in package["input"]["batches"]}
    input_files = _exact_regular_files(package_path.parent / "input/batches", expected_inputs, "accepted Screening input batches")
    result_files = _exact_regular_files(package_path.parent / "results", expected_results, "accepted Screening result batches")
    for batch in package["input"]["batches"]:
        batch_id = batch["batch_id"]
        if core.sha256_file(input_files[f"{batch_id}.jsonl"]) != batch["sha256"]:
            raise ValueError(f"accepted Screening input batch changed: {batch_id}")
        accepted_batch = batch_meta.get(batch_id)
        if not isinstance(accepted_batch, dict):
            raise ValueError(f"accepted Screening batch metadata missing: {batch_id}")
        if core.sha256_file(result_files[f"{batch_id}.json"]) != accepted_batch.get("result_sha256"):
            raise ValueError(f"accepted Screening result batch changed: {batch_id}")


def _check_screening_package_files_content(repo_root: Path, package_path: Path, package: dict[str, Any]) -> None:
    """State-free file/contract drift checks shared by current and renewal paths.

    Checks profile/discovery/prompt/contract SHA drift and archived files.
    Does NOT load State, does NOT call verify_state_basis, does NOT compare
    state_sha (original package State SHA stays historical per §11.3; fresh
    retained COPY linkage is enforced by the renewal session, not here).
    """
    basis = package["basis"]
    for hash_key, rel_key in (("profile_sha256", "profile_path"), ("discovery_sha256", "discovery_path")):
        rel = basis.get(rel_key)
        if not isinstance(rel, str) or not rel:
            raise ValueError(f"Screening package basis drift: {hash_key}")
        path = repo_root / rel
        if path.is_symlink() or not path.is_file() or core.sha256_file(path) != basis[hash_key]:
            raise ValueError(f"Screening package basis drift: {hash_key}")
    prompt_path = repo_root / package["prompt"]["path"]
    schema_path = repo_root / package["result_contract"]["path"]
    if prompt_path.is_symlink() or not prompt_path.is_file() or core.sha256_file(prompt_path) != package["prompt"]["sha256"]:
        raise ValueError("Screening prompt contract drift")
    if schema_path.is_symlink() or not schema_path.is_file() or core.sha256_file(schema_path) != package["result_contract"]["sha256"]:
        raise ValueError("Screening result contract drift")
    _validate_archived_screening_files(package_path, package)


def _validate_screening_package_basis_content(
    repo_root: Path,
    package_path: Path,
    package: dict[str, Any],
    expectations: dict[str, Any],
) -> None:
    """State-free renewal content core for Screening package basis (Layer-A).

    expectations = {"issue_id": str, "research_profile": str,
                    "canonical_state_path": str}.
    Enforces §11.3: original package bytes already pinned by caller (live SHA
    == accepted_ref SHA); here enforce path identity (basis.state_path ==
    canonical_state_path), package/profile identity via profile file (never
    live State), and every other predicate. Never loads State, never calls
    verify_state_basis, never compares basis.state_sha256 to live/retained
    (original stays historical; retained COPY linkage is session-owned).
    """
    basis = package.get("basis")
    if not isinstance(basis, dict):
        raise ValueError("Screening package basis is missing")
    canonical = expectations.get("canonical_state_path")
    if not isinstance(canonical, str) or not canonical:
        raise ValueError("Screening renewal expectations lack canonical_state_path")
    if basis.get("state_path") != canonical:
        raise ValueError("Screening package State path identity mismatch (BASIS_STATE_PATH_IDENTITY)")
    if package.get("issue_id") != expectations.get("issue_id") or package.get("research_profile") != expectations.get("research_profile"):
        raise ValueError("Screening package/renewal expectations identity mismatch")
    _check_screening_package_files_content(repo_root, package_path, package)
    profile_rel = basis.get("profile_path")
    if not isinstance(profile_rel, str) or not profile_rel:
        raise ValueError("Screening package basis drift: profile_sha256")
    profile_path = repo_root / profile_rel
    # _check already verified profile SHA; now verify profile identity via file (not State).
    try:
        profile = core.load_json(profile_path)
    except (OSError, ValueError) as exc:
        raise ValueError(f"Screening package Profile unreadable: {exc}") from exc
    if profile.get("issue_id") != expectations.get("issue_id") or profile.get("research_profile") != expectations.get("research_profile"):
        raise ValueError("Screening package/Profile identity divergence")


def validate_package_basis(repo_root: Path, package_path: Path, package: dict[str, Any], implementation_sha: str) -> None:
    cfg = core.load_json(repo_root / core.DEFAULT_CONFIG)
    basis = package["basis"]
    # Shared State-free file checks (profile/discovery/prompt/contract + archived).
    _check_screening_package_files_content(repo_root, package_path, package)
    # Original current-path State SHA drift (retained for current loaders; renewal
    # content skips this per §11.3 and enforces path identity instead).
    state_rel = basis.get("state_path")
    if not isinstance(state_rel, str) or not state_rel:
        raise ValueError("Screening package basis drift: state_sha256")
    state_path = repo_root / state_rel
    if state_path.is_symlink() or not state_path.is_file() or core.sha256_file(state_path) != basis.get("state_sha256"):
        raise ValueError("Screening package basis drift: state_sha256")
    state = core.load_json(state_path)
    core.verify_state_basis(repo_root, cfg, state, implementation_sha)
    if state["issue_id"] != package["issue_id"] or state["research_profile"] != package["research_profile"]:
        raise ValueError("Screening package/state profile identity divergence")


def _validate_result_batch(
    package_path: Path,
    package: dict[str, Any],
    batch: dict[str, Any],
    result_path: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    batch_id = batch["batch_id"]
    batch_path = package_path.parent / batch["path"]
    if batch_path.is_symlink() or not batch_path.is_file() or core.sha256_file(batch_path) != batch["sha256"]:
        raise ValueError(f"Screening batch bytes changed: {batch_id}")
    inputs = read_jsonl(batch_path)
    expected_ids = [row["discovery_id"] for row in inputs]
    result = core.load_json(result_path)
    if set(result) != {"schema_version", "issue_id", "batch_id", "basis", "decisions"}:
        raise ValueError(f"{batch_id}: unexpected top-level result fields")
    if result.get("schema_version") != "2.0-rc1" or result.get("issue_id") != package["issue_id"] or result.get("batch_id") != batch_id:
        raise ValueError(f"{batch_id}: result identity mismatch")
    if result.get("basis") != expected_result_basis(Path("."), package_path, package, batch):
        raise ValueError(f"{batch_id}: result basis hashes do not match package")
    decisions = result.get("decisions")
    if not isinstance(decisions, list):
        raise ValueError(f"{batch_id}: decisions must be an array")
    decision_ids: list[str] = []
    for decision in decisions:
        if not isinstance(decision, dict):
            raise ValueError(f"{batch_id}: every decision must be an object")
        errors = validate_decision(decision)
        if errors:
            raise ValueError(f"{batch_id}/{decision.get('discovery_id')}: {'; '.join(errors)}")
        discovery_id = decision["discovery_id"]
        if discovery_id in decision_ids:
            raise ValueError(f"{batch_id}: duplicate decision for {discovery_id}")
        decision_ids.append(discovery_id)
    if set(decision_ids) != set(expected_ids) or len(decision_ids) != len(expected_ids):
        raise ValueError(f"{batch_id}: decisions must cover exactly the batch discovery IDs")
    return decisions, {
        "batch_id": batch_id,
        "input_sha256": batch["sha256"],
        "result_sha256": core.sha256_file(result_path),
        "decision_count": len(decisions),
    }


def _result_set_digest(package_sha256: str, batches: list[dict[str, Any]], decisions: list[dict[str, Any]]) -> str:
    return core.sha256_object(
        {
            "package_sha256": package_sha256,
            "batches": batches,
            "decisions": sorted(decisions, key=lambda row: row["discovery_id"]),
        }
    )


def _check_screening_batches_and_digest(
    repo_root: Path,
    run_dir: Path,
    package_path: Path,
    package: dict[str, Any],
    acceptance: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Shared pure batch/count/digest checks (no State, no implementation_sha).

    Validates result batches via _validate_result_batch (State-free; retains
    Path(".") call-site behaviour per Astra §4, no fix), cross-batch dupes,
    record/batch counts, sorted decisions and content-addressed digest.
    Returns (accepted_batches, flattened decisions).
    """
    expected_results = {f"{batch['batch_id']}.json" for batch in package["input"]["batches"]}
    result_files = _exact_regular_files(run_dir / "results", expected_results, "accepted Screening result batches")
    accepted_batches: list[dict[str, Any]] = []
    flattened: list[dict[str, Any]] = []
    all_seen: set[str] = set()
    for batch in package["input"]["batches"]:
        decisions, meta = _validate_result_batch(
            package_path, package, batch, result_files[f"{batch['batch_id']}.json"]
        )
        overlap = all_seen.intersection(row["discovery_id"] for row in decisions)
        if overlap:
            raise ValueError(f"cross-batch duplicate decisions: {sorted(overlap)}")
        all_seen.update(row["discovery_id"] for row in decisions)
        flattened.extend(decisions)
        accepted_batches.append(meta)
    if acceptance["record_count"] != len(flattened) or acceptance["record_count"] != package["input"]["record_count"]:
        raise ValueError("Screening acceptance record_count mismatch")
    if acceptance["batch_count"] != len(accepted_batches) or acceptance["batches"] != accepted_batches:
        raise ValueError("Screening acceptance batch metadata mismatch")
    sorted_decisions = sorted(flattened, key=lambda row: row["discovery_id"])
    if acceptance["decisions"] != sorted_decisions:
        raise ValueError("Screening acceptance decisions differ from archived result bytes")
    digest = _result_set_digest(acceptance["package_sha256"], accepted_batches, flattened)
    if acceptance["result_set_sha256"] != digest or run_dir.name != digest:
        raise ValueError("Screening acceptance content-addressed identity mismatch")
    return accepted_batches, flattened


def _resolve_effective_discovery_basis_content(
    repo_root: Path,
    package_path: Path,
    package: dict[str, Any],
    root_records: list[dict[str, Any]] | None,
    root_path: Path | None,
) -> dict[str, Any]:
    """State-free effective Discovery basis check for renewal (Layer-A).

    Reuses pure validate_discovery_set / validate_discovery_expansion only;
    never calls _canonical_root_acceptance (State-bound) nor
    resolve_checkpoint_artifact / current_stage_basis_override.
    root_records/root_path come from the renewal session (discovery acceptance
    from basis.accepted_refs), not from live State.
    """
    basis = package.get("basis")
    if not isinstance(basis, dict):
        raise ValueError("Screening package basis is missing")
    derived_rel = basis.get("discovery_path")
    if not isinstance(derived_rel, str) or not derived_rel:
        raise ValueError("Screening package basis drift: discovery_sha256")
    derived_path = repo_root / derived_rel
    if derived_path.is_symlink() or not derived_path.is_file():
        raise ValueError("Screening package basis drift: discovery_sha256")
    if core.sha256_file(derived_path) != basis.get("discovery_sha256"):
        raise ValueError("Screening package basis drift: discovery_sha256")
    derived_records = read_jsonl(derived_path)
    validate_discovery_set(derived_records, package["issue_id"])
    if root_records is None or root_path is None:
        # DIRECT basis: derived must be the session root (caller passes same).
        return {
            "mode": "DIRECT",
            "path": derived_path,
            "records": derived_records,
        }
    # Validate session root set, then expansion (pure, shared with original).
    validate_discovery_set(root_records, package["issue_id"])
    try:
        caller_resolved = derived_path.resolve()
        root_resolved = root_path.resolve()
    except OSError as exc:
        raise ValueError("Screening Discovery basis does not match session root/effective basis") from exc
    if caller_resolved == root_resolved:
        if core.sha256_file(derived_path) != core.sha256_file(root_path):
            raise ValueError("direct Screening basis does not bind session Discovery bytes")
        return {"mode": "DIRECT", "path": derived_path, "records": derived_records}
    accounting = validate_discovery_expansion(repo_root, root_records, derived_records, package["issue_id"])
    return {"mode": "DERIVED_EXPANSION", "path": derived_path, "records": derived_records, **accounting}


def _validate_screening_acceptance_content(
    repo_root: Path,
    acceptance_path: Path,
    expectations: dict[str, Any],
    root_records: list[dict[str, Any]] | None = None,
    root_path: Path | None = None,
) -> dict[str, Any]:
    """State-free renewal content core for Screening acceptance (Layer-A).

    expectations = {"issue_id", "research_profile", "canonical_state_path"}.
    Verifies fields, package copy, basis content (§11.3 path identity, no
    State SHA), package/acceptance identity, batches/digest (shared helper),
    and pure effective Discovery basis via session root (no State). Never calls
    verify_state_basis, resolve_checkpoint_artifact, resolve_active_*,
    current_stage_basis_override or repository_commit_sha as authority.
    """
    acceptance = core.load_json(acceptance_path)
    expected_keys = {
        "schema_version", "issue_id", "research_profile", "result_set_sha256",
        "package_sha256", "record_count", "batch_count", "batches", "decisions",
    }
    if set(acceptance) != expected_keys or acceptance.get("schema_version") != "2.0-rc1":
        raise ValueError("Screening acceptance fields/schema_version invalid")
    if acceptance.get("issue_id") != expectations.get("issue_id") or acceptance.get("research_profile") != expectations.get("research_profile"):
        raise ValueError("Screening acceptance/renewal expectations identity mismatch")
    run_dir = acceptance_path.parent
    package_path = run_dir / "package.json"
    if not package_path.is_file() or core.sha256_file(package_path) != acceptance["package_sha256"]:
        raise ValueError("accepted Screening package copy missing or changed")
    package = core.load_json(package_path)
    _validate_screening_package_basis_content(repo_root, package_path, package, expectations)
    if package["issue_id"] != acceptance["issue_id"] or package["research_profile"] != acceptance["research_profile"]:
        raise ValueError("Screening package/acceptance identity mismatch")
    _check_screening_batches_and_digest(repo_root, run_dir, package_path, package, acceptance)
    _resolve_effective_discovery_basis_content(repo_root, package_path, package, root_records, root_path)
    return acceptance


def validate_acceptance(repo_root: Path, acceptance_path: Path, implementation_sha: str) -> dict[str, Any]:
    acceptance = core.load_json(acceptance_path)
    expected_keys = {
        "schema_version", "issue_id", "research_profile", "result_set_sha256",
        "package_sha256", "record_count", "batch_count", "batches", "decisions",
    }
    if set(acceptance) != expected_keys or acceptance.get("schema_version") != "2.0-rc1":
        raise ValueError("Screening acceptance fields/schema_version invalid")
    run_dir = acceptance_path.parent
    package_path = run_dir / "package.json"
    if not package_path.is_file() or core.sha256_file(package_path) != acceptance["package_sha256"]:
        raise ValueError("accepted Screening package copy missing or changed")
    package = core.load_json(package_path)
    validate_package_basis(repo_root, package_path, package, implementation_sha)
    if package["issue_id"] != acceptance["issue_id"] or package["research_profile"] != acceptance["research_profile"]:
        raise ValueError("Screening package/acceptance identity mismatch")
    # Shared pure batch/count/digest checks (no drift vs renewal content).
    _check_screening_batches_and_digest(repo_root, run_dir, package_path, package, acceptance)
    resolve_effective_discovery_basis(repo_root, package_path, implementation_sha)
    return acceptance


def accept_results(
    repo_root: Path,
    package_path: Path,
    results_dir: Path,
    accepted_root: Path,
    implementation_sha: str,
) -> Path:
    package = core.load_json(package_path)
    validate_package_basis(repo_root, package_path, package, implementation_sha)
    expected_files = {f"{batch['batch_id']}.json" for batch in package["input"]["batches"]}
    result_files = _exact_regular_files(results_dir, expected_files, "Screening result set")

    accepted_batches: list[dict[str, Any]] = []
    flattened: list[dict[str, Any]] = []
    all_seen: set[str] = set()
    for batch in package["input"]["batches"]:
        decisions, meta = _validate_result_batch(
            package_path, package, batch, result_files[f"{batch['batch_id']}.json"]
        )
        decision_ids = [row["discovery_id"] for row in decisions]
        overlap = all_seen.intersection(decision_ids)
        if overlap:
            raise ValueError(f"cross-batch duplicate decisions: {sorted(overlap)}")
        all_seen.update(decision_ids)
        flattened.extend(decisions)
        accepted_batches.append(meta)

    if len(flattened) != package["input"]["record_count"]:
        raise ValueError("accepted decision count does not equal discovery record count")
    package_sha = core.sha256_file(package_path)
    result_set_sha = _result_set_digest(package_sha, accepted_batches, flattened)
    run_dir = accepted_root / result_set_sha
    acceptance_path = run_dir / "screening-accepted.json"
    if run_dir.exists():
        if acceptance_path.is_file():
            validate_acceptance(repo_root, acceptance_path, implementation_sha)
            return acceptance_path
        raise ValueError(f"incomplete pre-existing Screening acceptance directory: {run_dir}")

    # P1/P2 new-operation preflight on the NEW accept branch only (ROOT
    # bfb72bf2 section 7): unknown source_type (incl prospective DROP) plus
    # per-parent declaration loss via the true LIVE-bound root/effective basis,
    # before the first copy2/package write. The idempotent re-read above keeps
    # its original historical validity without a new-policy gate.
    _accept_basis = resolve_effective_discovery_basis(repo_root, package_path, implementation_sha)
    check_new_operation_admission(_accept_basis["root_records"], _accept_basis["records"])
    (run_dir / "input/batches").mkdir(parents=True)
    (run_dir / "results").mkdir(parents=True)
    shutil.copy2(package_path, run_dir / "package.json")
    for batch in package["input"]["batches"]:
        batch_id = batch["batch_id"]
        source_input = package_path.parent / batch["path"]
        shutil.copy2(source_input, run_dir / "input/batches" / f"{batch_id}.jsonl")
        shutil.copy2(result_files[f"{batch_id}.json"], run_dir / "results" / f"{batch_id}.json")
    accepted = {
        "schema_version": "2.0-rc1",
        "issue_id": package["issue_id"],
        "research_profile": package["research_profile"],
        "result_set_sha256": result_set_sha,
        "package_sha256": package_sha,
        "record_count": package["input"]["record_count"],
        "batch_count": len(accepted_batches),
        "batches": accepted_batches,
        "decisions": sorted(flattened, key=lambda row: row["discovery_id"]),
    }
    core.write_json(acceptance_path, accepted)
    validate_acceptance(repo_root, acceptance_path, implementation_sha)
    return acceptance_path


def cmd_validate_discovery(args: argparse.Namespace, repo_root: Path) -> int:
    path = Path(args.discovery)
    if not path.is_absolute():
        path = repo_root / path
    records = read_jsonl(path)
    validate_discovery_set(records, args.issue_id)
    print(json.dumps({"passed": True, "record_count": len(records)}, indent=2))
    return 0


def cmd_prepare(args: argparse.Namespace, repo_root: Path) -> int:
    state_path = Path(args.state)
    discovery_path = Path(args.discovery)
    output_dir = Path(args.output_dir)
    for name, value in (("state", state_path), ("discovery", discovery_path), ("output_dir", output_dir)):
        if not value.is_absolute():
            if name == "output_dir":
                output_dir = repo_root / value
            elif name == "state":
                state_path = repo_root / value
            else:
                discovery_path = repo_root / value
    impl = core.repository_commit_sha(repo_root, args.implementation_sha)
    package = prepare_package(repo_root, state_path, discovery_path, output_dir, impl, args.max_records, args.max_json_chars)
    print(package)
    return 0


def cmd_accept(args: argparse.Namespace, repo_root: Path) -> int:
    package_path = Path(args.package)
    results_dir = Path(args.results_dir)
    accepted_root = Path(args.accepted_root)
    if not package_path.is_absolute():
        package_path = repo_root / package_path
    if not results_dir.is_absolute():
        results_dir = repo_root / results_dir
    if not accepted_root.is_absolute():
        accepted_root = repo_root / accepted_root
    impl = core.repository_commit_sha(repo_root, args.implementation_sha)
    accepted = accept_results(repo_root, package_path, results_dir, accepted_root, impl)
    print(accepted)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=".")
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate-discovery")
    validate.add_argument("--issue-id", required=True)
    validate.add_argument("--discovery", required=True)

    prepare = sub.add_parser("prepare")
    prepare.add_argument("--state", required=True)
    prepare.add_argument("--discovery", required=True)
    prepare.add_argument("--output-dir", required=True)
    prepare.add_argument("--max-records", type=int, default=50)
    prepare.add_argument("--max-json-chars", type=int, default=120000)
    prepare.add_argument("--implementation-sha")

    accept = sub.add_parser("accept")
    accept.add_argument("--package", required=True)
    accept.add_argument("--results-dir", required=True)
    accept.add_argument("--accepted-root", required=True)
    accept.add_argument("--implementation-sha")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    repo_root = Path(args.repo_root).resolve()
    try:
        if args.command == "validate-discovery":
            return cmd_validate_discovery(args, repo_root)
        if args.command == "prepare":
            return cmd_prepare(args, repo_root)
        if args.command == "accept":
            return cmd_accept(args, repo_root)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
