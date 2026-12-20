#!/usr/bin/env python3
"""Compatibility wrapper adding bounded cross-package synthesis Draft support.

The canonical v2 Architecture permits a package with no direct PRIMARY or
SUPPORTING candidate destinations, while the original Draft builder rejected
all such packages. A single final empty-placement package is interpreted as an
explicit cross-package synthesis package: it may cite Evidence already
authorized by candidate placements in the other Architecture packages without
creating a second Architecture destination for those candidates.

Draft Package validation also remains upgrade-safe across reviewed Core JSON
serializer changes. Historical Matrix / Evidence Acceptance / Evidence Card
SHA-256 values bind their exact accepted raw bytes; the validator verifies those
raw files first and then compares their parsed objects to the embedded package
objects. It never attempts to reconstruct historical bytes by reserializing an
old parsed object with the current serializer.

All ordinary evidence-owning packages otherwise delegate unchanged to the
frozen base implementation. Cross-package references are Draft-time SUPPORTING
inputs only; they do not mutate Selection or Architecture destination semantics.
"""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Callable

from scripts import survey_drafting_v2_base as _base
from scripts import survey_production_v2 as core

_ORIGINAL_DERIVE_DRAFT_PACKAGE = _base.derive_draft_package
_ORIGINAL_VALIDATE_SELF_CONTAINED = _base.validate_self_contained_draft_package


def _direct_candidate_ids(package: dict[str, Any]) -> list[str]:
    return [
        *list(package.get("primary_candidate_ids", [])),
        *list(package.get("supporting_candidate_ids", [])),
    ]


def _cross_package_reference_ids(
    plan: dict[str, Any],
    plan_package: dict[str, Any],
) -> list[str]:
    """Return ordered Evidence references for one final synthesis-only package.

    Empty placement is intentionally narrow: exactly one Architecture package
    may have no direct candidates, and it must be last in drafting order. Its
    references are the de-duplicated candidates already placed in all other
    packages. These references do not count as Architecture destinations.
    """
    if _direct_candidate_ids(plan_package):
        return []
    packages = plan.get("packages")
    if not isinstance(packages, list) or not packages:
        raise ValueError("Architecture packages must be a non-empty array")
    empty_packages = [
        row for row in packages
        if isinstance(row, dict) and not _direct_candidate_ids(row)
    ]
    if len(empty_packages) != 1 or empty_packages[0].get("package_id") != plan_package.get("package_id"):
        raise ValueError(
            "Architecture may contain exactly one empty-placement cross-package synthesis package"
        )
    orders = [row.get("drafting_order") for row in packages if isinstance(row, dict)]
    if not orders or any(not isinstance(value, int) for value in orders):
        raise ValueError("Architecture drafting_order values must be integers")
    if plan_package.get("drafting_order") != max(orders):
        raise ValueError("cross-package synthesis package must be last in drafting order")

    references: list[str] = []
    seen: set[str] = set()
    for row in sorted(packages, key=lambda value: (value["drafting_order"], value["package_id"])):
        if row.get("package_id") == plan_package.get("package_id"):
            continue
        for candidate_id in _direct_candidate_ids(row):
            if candidate_id not in seen:
                seen.add(candidate_id)
                references.append(candidate_id)
    if not references:
        raise ValueError("cross-package synthesis package has no authorized Evidence references")
    return references


def _record_raw_hash(
    raw_hashes: dict[str, str],
    value: dict[str, Any],
    raw_sha256: str,
    label: str,
    errors: list[str],
) -> None:
    semantic = core.sha256_object(value)
    previous = raw_hashes.get(semantic)
    if previous is not None and previous != raw_sha256:
        errors.append(f"{label} semantic object maps to divergent accepted raw hashes")
        return
    raw_hashes[semantic] = raw_sha256


def _historical_raw_authority_hashes(
    package: dict[str, Any],
    profile_path: Path,
    evidence_ref: Path | None = None,
    matrix_ref: Path | None = None,
) -> tuple[list[str], dict[str, str]]:
    """DM022 B-side: accept versioned R4 Evidence/Matrix refs (NEW signature).

    Pure helper stays guard-free; the profile-aware entry enforces G + R4.
    When evidence_ref/matrix_ref are supplied (PREARCH mode), they are the
    exact versioned R paths from the same typed record (same SHA +
    parsed-equality discipline). Stale-matrix canonical reads refuse; the
    frozen semantic validator stays strict and never calls verify_state_basis.
    """
    """Verify exact canonical upstream bytes and map parsed objects to raw hashes.

    Core v2 production keeps the Candidate Matrix at the edition source root and
    accepted Evidence in its content-addressed ``evidence/v2/accepted`` tree.
    Older accepted JSON may use a serializer different from current
    ``core.json_bytes``. When canonical authority is present, validate exact raw
    SHA-256 first and require parsed-object equality with the Draft Package.

    Lightweight isolated unit fixtures that do not materialize the canonical
    accepted-Evidence tree retain the frozen validator's historical behavior.
    Once that tree exists, missing/drifted canonical files fail closed.
    """
    errors: list[str] = []
    raw_hashes: dict[str, str] = {}
    basis = package.get("basis")
    matrix = package.get("candidate_matrix")
    acceptance = package.get("evidence_acceptance")
    inputs = package.get("evidence_inputs")
    if not isinstance(basis, dict) or not isinstance(matrix, dict) or not isinstance(acceptance, dict):
        return errors, raw_hashes
    if not isinstance(inputs, list):
        return errors, raw_hashes

    # Explicit raw refs take precedence when supplied; stale reads refuse.
    # Evidence (PREARCH 4-ref): explicit path binds exact raw SHA/parsed/cards,
    # with NO unrelated inactive canonical accepted-Evidence tree prerequisite.
    # Matrix is the canonical current singleton `candidate-matrix-v2.json`,
    # NOT a PREARCH 4-ref record: explicit matrix_ref means explicit raw Matrix
    # path (same canonical bytes), otherwise the canonical singleton is used.
    source_root = profile_path.parent
    if matrix_ref is not None:
        matrix_path = matrix_ref
        if matrix_path.is_symlink() or not matrix_path.is_file():
            return ["Draft Package explicit raw Candidate Matrix is missing"], {}
    else:
        matrix_path = source_root / "candidate-matrix-v2.json"
    accepted_root = source_root / "evidence" / "v2" / "accepted"
    if evidence_ref is not None:
        # Explicit Evidence ref: must exist and bind the same acceptance
        # SHA below via the versioned accepted file; canonical tree is not
        # trusted as fallback and not required.
        if evidence_ref.is_symlink() or not evidence_ref.is_file():
            return ["Draft Package explicit Evidence acceptance is missing"], {}
        pass
    matrix_exists = matrix_path.is_file()
    accepted_root_exists = accepted_root.is_dir()
    if evidence_ref is not None:
        # Independent Evidence mode: require explicit Matrix path existence
        # (explicit or canonical singleton), but do NOT demand the unrelated
        # inactive canonical accepted-Evidence tree.
        if not matrix_exists:
            return ["Draft Package canonical Candidate Matrix is missing"], {}
        pass
    else:
        if not matrix_exists and not accepted_root_exists:
            # Compatibility is limited to isolated legacy/unit fixtures that never
            # materialized either canonical production authority component.
            return errors, raw_hashes
        if not matrix_exists:
            return ["Draft Package canonical Candidate Matrix is missing"], {}
        if not accepted_root_exists:
            return ["Draft Package canonical accepted Evidence authority is missing"], {}

    matrix_sha = basis.get("candidate_matrix_sha256")
    if not isinstance(matrix_sha, str) or core.sha256_file(matrix_path) != matrix_sha:
        errors.append("Draft Package canonical Candidate Matrix raw bytes drifted")
    else:
        raw_matrix = core.load_json(matrix_path)
        if raw_matrix != matrix:
            errors.append("Draft Package embedded Candidate Matrix differs from canonical accepted object")
        else:
            _record_raw_hash(raw_hashes, matrix, matrix_sha, "Candidate Matrix", errors)

    result_set = acceptance.get("result_set_sha256")
    if not isinstance(result_set, str) or not result_set:
        errors.append("Draft Package embedded Evidence acceptance lacks result_set_sha256")
        return errors, raw_hashes
    if evidence_ref is not None:
        acceptance_path = evidence_ref
        _ev_kind = "explicit Evidence"
    else:
        acceptance_path = accepted_root / result_set / "evidence-accepted.json"
        _ev_kind = "canonical Evidence"
    acceptance_sha = basis.get("evidence_acceptance_sha256")
    if (
        not acceptance_path.is_file()
        or not isinstance(acceptance_sha, str)
        or core.sha256_file(acceptance_path) != acceptance_sha
    ):
        errors.append(f"Draft Package {_ev_kind} Acceptance raw bytes drifted or are missing")
        return errors, raw_hashes
    raw_acceptance = core.load_json(acceptance_path)
    if raw_acceptance != acceptance:
        errors.append(f"Draft Package embedded Evidence Acceptance differs from {_ev_kind.lower()} accepted object")
        return errors, raw_hashes
    _record_raw_hash(raw_hashes, acceptance, acceptance_sha, "Evidence Acceptance", errors)

    results = acceptance.get("results")
    if not isinstance(results, list):
        errors.append("Draft Package embedded Evidence Acceptance results must be an array")
        return errors, raw_hashes
    by_task = {
        row.get("evidence_task_id"): row
        for row in results
        if isinstance(row, dict) and isinstance(row.get("evidence_task_id"), str)
    }
    for offset, item in enumerate(inputs):
        prefix = f"evidence_inputs[{offset}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix} must be an object")
            continue
        task_id = item.get("evidence_task_id")
        meta = by_task.get(task_id)
        if meta is None:
            errors.append(f"{prefix} has no {_ev_kind} Acceptance result")
            continue
        filename = meta.get("filename")
        expected_sha = item.get("evidence_sha256")
        if (
            not isinstance(filename, str)
            or not filename
            or not isinstance(expected_sha, str)
            or meta.get("sha256") != expected_sha
        ):
            errors.append(f"{prefix} Evidence Acceptance metadata mismatch")
            continue
        card_path = acceptance_path.parent / "results" / filename
        if not card_path.is_file() or core.sha256_file(card_path) != expected_sha:
            errors.append(f"{prefix} {_ev_kind} Card raw bytes drifted or are missing")
            continue
        raw_card = core.load_json(card_path)
        embedded_card = item.get("evidence_card")
        if not isinstance(embedded_card, dict) or raw_card != embedded_card:
            errors.append(f"{prefix} embedded Evidence Card differs from {_ev_kind.lower()} accepted object")
            continue
        _record_raw_hash(raw_hashes, embedded_card, expected_sha, prefix, errors)
    return errors, raw_hashes


def _run_with_authoritative_raw_hashes(
    callback: Callable[[], list[str]],
    raw_hashes: dict[str, str],
) -> list[str]:
    """Let the frozen semantic validator consume verified historical raw hashes."""
    if not raw_hashes:
        return callback()
    original = _base._object_sha

    def authority_aware_object_sha(value: Any) -> str:
        if isinstance(value, dict):
            accepted = raw_hashes.get(core.sha256_object(value))
            if accepted is not None:
                return accepted
        return original(value)

    _base._object_sha = authority_aware_object_sha
    try:
        return callback()
    finally:
        _base._object_sha = original


def derive_draft_package(
    repo_root: Path,
    profile_path: Path,
    discovery_path: Path,
    screening_path: Path,
    evidence_path: Path,
    views_path: Path,
    ledger_path: Path,
    completeness_path: Path,
    matrix_path: Path,
    selection_path: Path,
    architecture_path: Path,
    review_summary_path: Path,
    approval_path: Path,
    package_id: str,
    implementation_sha: str,
) -> dict[str, Any]:
    plan = core.load_json(architecture_path)
    packages = [row for row in plan.get("packages", []) if row.get("package_id") == package_id]
    if len(packages) != 1:
        raise ValueError(f"Draft package_id must resolve exactly once in Architecture: {package_id}")
    plan_package = packages[0]
    if _direct_candidate_ids(plan_package):
        return _ORIGINAL_DERIVE_DRAFT_PACKAGE(
            repo_root, profile_path, discovery_path, screening_path, evidence_path,
            views_path, ledger_path, completeness_path, matrix_path, selection_path,
            architecture_path, review_summary_path, approval_path, package_id,
            implementation_sha,
        )

    reference_ids = _cross_package_reference_ids(plan, plan_package)
    upstream = _base._load_drafting_basis(
        repo_root, profile_path, discovery_path, screening_path, evidence_path,
        views_path, ledger_path, completeness_path, matrix_path, selection_path,
        architecture_path, review_summary_path, approval_path, implementation_sha,
    )
    profile = upstream["profile"]
    matrix = upstream["matrix"]
    evidence_acceptance = upstream["evidence"]
    plan_arch = upstream["architecture"]
    # Shared pure cross-package input construction (same algorithm as phase reuse).
    inputs = _base._build_evidence_inputs_cross(matrix, evidence_acceptance, reference_ids, evidence_path)
    # Shared envelope with empty placements preserved.
    return _base._build_package_envelope(
        profile, matrix, plan_arch, evidence_acceptance, plan_package, package_id,
        profile_path, architecture_path, review_summary_path, approval_path,
        matrix_path, selection_path, evidence_path, inputs,
    )


def derive_draft_package_from_accepted_state(
    repo_root: Path,
    state_path: Path,
    profile_path: Path,
    discovery_path: Path,
    screening_path: Path,
    evidence_path: Path,
    views_path: Path,
    ledger_path: Path,
    completeness_path: Path,
    matrix_path: Path,
    selection_path: Path,
    architecture_path: Path,
    review_summary_path: Path,
    approval_path: Path,
    package_id: str,
) -> dict[str, Any]:
    """Accepted-authority Drafting facade (State-path threading, no State SHA).

    Forwards to the base accepted-state facade for direct packages; handles
    the bounded cross-package synthesis package via the same content
    authorities (no State SHA wrapper, no re-pin, no skip flag).
    """
    plan = core.load_json(architecture_path)
    packages = [row for row in plan.get("packages", []) if row.get("package_id") == package_id]
    if len(packages) != 1:
        raise ValueError(f"Draft package_id must resolve exactly once in Architecture: {package_id}")
    plan_package = packages[0]
    if _direct_candidate_ids(plan_package):
        return _base.derive_draft_package_from_accepted_state(
            repo_root, state_path, profile_path, discovery_path, screening_path,
            evidence_path, views_path, ledger_path, completeness_path, matrix_path,
            selection_path, architecture_path, review_summary_path, approval_path,
            package_id,
        )
    reference_ids = _cross_package_reference_ids(plan, plan_package)
    # Re-derive via the accepted-state facade for consistent bindings, then
    # project cross-package SUPPORTING inputs (no second State SHA check).
    _direct_pkg = _base.derive_draft_package_from_accepted_state(
        repo_root, state_path, profile_path, discovery_path, screening_path,
        evidence_path, views_path, ledger_path, completeness_path, matrix_path,
        selection_path, architecture_path, review_summary_path, approval_path,
        _first_placed_package_id(plan),
    )
    # Reuse content-validated upstream from the direct call's authorities by
    # reloading the direct package's embedded Matrix/Evidence (same bytes).
    matrix = _direct_pkg["candidate_matrix"]
    evidence_acceptance = _direct_pkg["evidence_acceptance"]
    # Build synthesis-only inputs from already-validated authorities via shared
    # pure helper (same algorithm as phase reuse, no second upstream).
    inputs = _base._build_evidence_inputs_cross(matrix, evidence_acceptance, reference_ids, evidence_path)
    # Reuse direct package envelope for profile/basis with synthesis placements.
    _pkg = dict(_direct_pkg)
    _pkg["package_id"] = package_id
    _pkg["package"] = {
        "title": plan_package["title"],
        "purpose": plan_package["purpose"],
        "drafting_order": plan_package["drafting_order"],
        "primary_candidate_ids": [],
        "supporting_candidate_ids": [],
        "must_cover_requirements": list(plan_package["must_cover_requirements"]),
        "boundaries": list(plan_package["boundaries"]),
    }
    _pkg["evidence_inputs"] = inputs
    return _pkg


def _first_placed_package_id(plan: dict[str, Any]) -> str:
    for row in sorted(plan.get("packages", []), key=lambda r: (r.get("drafting_order", 0), r.get("package_id", ""))):
        if isinstance(row, dict) and _direct_candidate_ids(row):
            return str(row["package_id"])
    raise ValueError("Architecture has no placed package for accepted cross-package synthesis")


def validate_self_contained_draft_package(
    package: dict[str, Any],
    profile_path: Path,
    architecture_path: Path,
    review_summary_path: Path,
    approval_path: Path,
    evidence_ref: Path | None = None,
    matrix_ref: Path | None = None,
) -> list[str]:
    raw_errors, raw_hashes = _historical_raw_authority_hashes(package, profile_path, evidence_ref, matrix_ref)
    if raw_errors:
        return raw_errors

    plan = core.load_json(architecture_path)
    matching = [
        row for row in plan.get("packages", [])
        if row.get("package_id") == package.get("package_id")
    ]
    if len(matching) != 1:
        return ["Draft Package package_id does not resolve exactly once in Architecture"]
    plan_package = matching[0]
    if _direct_candidate_ids(plan_package):
        return _run_with_authoritative_raw_hashes(
            lambda: _ORIGINAL_VALIDATE_SELF_CONTAINED(
                package, profile_path, architecture_path, review_summary_path, approval_path
            ),
            raw_hashes,
        )

    try:
        reference_ids = _cross_package_reference_ids(plan, plan_package)
    except ValueError as exc:
        return [str(exc)]

    # Let the frozen validator verify the ordinary envelope/editorial package
    # with the cross-package reference list removed, while historical raw
    # Matrix/Acceptance SHA values are supplied from already verified authority.
    stripped = deepcopy(package)
    stripped["evidence_inputs"] = []
    errors = _run_with_authoritative_raw_hashes(
        lambda: _ORIGINAL_VALIDATE_SELF_CONTAINED(
            stripped, profile_path, architecture_path, review_summary_path, approval_path
        ),
        raw_hashes,
    )

    matrix = package.get("candidate_matrix")
    acceptance = package.get("evidence_acceptance")
    inputs = package.get("evidence_inputs")
    if not isinstance(matrix, dict) or not isinstance(acceptance, dict) or not isinstance(inputs, list):
        return errors + ["Draft Package Matrix/Evidence acceptance/inputs must be valid objects/array"]
    matrix_rows = matrix.get("rows")
    acceptance_results = acceptance.get("results")
    if not isinstance(matrix_rows, list) or not isinstance(acceptance_results, list):
        return errors + ["Draft Package Matrix rows/Evidence results must be arrays"]
    matrix_by_id = {
        row.get("candidate_id"): row for row in matrix_rows
        if isinstance(row, dict) and _base._nonempty(row.get("candidate_id"))
    }
    evidence_by_task = {
        row.get("evidence_task_id"): row for row in acceptance_results
        if isinstance(row, dict) and _base._nonempty(row.get("evidence_task_id"))
    }
    expected = set(reference_ids)
    seen: set[str] = set()
    for offset, item in enumerate(inputs):
        prefix = f"evidence_inputs[{offset}]"
        if not isinstance(item, dict) or set(item) != {
            "candidate_id", "architecture_usage", "evidence_task_id",
            "evidence_sha256", "evidence_card",
        }:
            errors.append(f"{prefix} fields invalid")
            continue
        candidate_id = item.get("candidate_id")
        if candidate_id in seen:
            errors.append(f"Draft Package duplicates candidate Evidence input: {candidate_id}")
            continue
        seen.add(candidate_id)
        row = matrix_by_id.get(candidate_id)
        if row is None or candidate_id not in expected:
            errors.append(
                f"{prefix} references candidate outside authorized cross-package synthesis basis: {candidate_id}"
            )
            continue
        if item.get("architecture_usage") != "SUPPORTING":
            errors.append(f"{prefix} cross-package reference must use SUPPORTING Draft usage")
        task_id = item.get("evidence_task_id")
        if task_id != row.get("evidence_task_id") or item.get("evidence_sha256") != row.get("evidence_sha256"):
            errors.append(f"{prefix} Candidate Matrix Evidence binding mismatch")
            continue
        meta = evidence_by_task.get(task_id)
        if meta is None or meta.get("sha256") != item.get("evidence_sha256"):
            errors.append(f"{prefix} Evidence acceptance binding mismatch")
        card = item.get("evidence_card")
        if isinstance(card, dict) and raw_hashes:
            authoritative_sha = raw_hashes.get(core.sha256_object(card))
        elif isinstance(card, dict):
            authoritative_sha = _base._object_sha(card)
        else:
            authoritative_sha = None
        if authoritative_sha != item.get("evidence_sha256"):
            errors.append(f"{prefix} embedded Evidence Card does not match exact accepted raw authority")
        elif card.get("evidence_task_id") != task_id or card.get("issue_id") != package.get("issue_id"):
            errors.append(f"{prefix} embedded Evidence Card identity mismatch")
    if seen != expected:
        errors.append(
            "cross-package synthesis Draft Package must contain exactly one reference to every candidate already placed by the other Architecture packages"
        )
    return errors


# Patch the frozen implementation's globals so its generic helpers and CLI use
# the repaired behavior while retaining all unrelated v2 logic byte-for-byte.
_base.derive_draft_package = derive_draft_package
_base.validate_self_contained_draft_package = validate_self_contained_draft_package


def __getattr__(name: str) -> Any:
    return getattr(_base, name)


def main() -> int:
    return _base.main()


if __name__ == "__main__":
    raise SystemExit(main())
