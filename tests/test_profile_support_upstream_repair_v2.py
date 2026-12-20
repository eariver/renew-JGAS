#!/usr/bin/env python3
"""Profile/support ordinary upstream repair oracles — corrected replacement.

Ordinary scope ONLY (no DM022 HIGH/LOW; DM022 in separate snapshots).
Replaces the rejected draft archived in
notes/rephase-1-profile-support-implementation/rejected-test-draft-d-20261031T155231Z/
(MANIFEST preserved; original errors retained there, not erased).

Uses REAL validators/helpers/loaders, real SHAs, exact error substrings,
before/after byte/mode/directory no-write inventories and independent temp
trees. Git fixtures (where CURRENT proof is required) use independent DBs
with meaningful synthetic commits, process-scoped identity
(GIT_AUTHOR_*/GIT_COMMITTER_* env + `git -c user.*` on commit only),
inert example.invalid origin, no alternates/sharing, no --allow-empty,
no reconstruct objects, no `git config` writes. No genuine Human approval:
reviewer/executor labels are explicit SYNTHETIC_FIXTURE_* / fixture.

No new shipping runtime module/schema/family. This is a test-only module.
Run only on a fixed integrated snapshot (A+B landed, C present but untouched
here); do NOT run on the moving shared workcopy.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import run_evidence_v2_agent_first as adapter
from scripts import run_evidence_v2_interactive as runner
from scripts import survey_agent_tool_v2 as agent_tool
from scripts import survey_architecture_v2 as architecture
from scripts import survey_discovery_v2 as discovery_mod
from scripts import survey_evidence_v2 as evidence
from scripts import survey_period_v2 as period_mod
from scripts import survey_production_v2 as core
from scripts import survey_screening_v2 as screening
from scripts import survey_x_intake_v2 as x_mod

CANONICAL_TEN = {
    "PRIMARY_DOC": "PRIMARY_OFFICIAL",
    "PRIMARY_REPO": "PRIMARY_REPOSITORY",
    "PRIMARY_ANNOUNCEMENT": "PRIMARY_OFFICIAL",
    "PRIMARY_MODEL_CARD": "PRIMARY_OFFICIAL",
    "PRIMARY_SPEC": "PRIMARY_OFFICIAL",
    "SECONDARY_REFERENCE": "SECONDARY",
    "SECONDARY_TECHNICAL": "SECONDARY",
    "RUNTIME_RECIPE": "PRIMARY_OFFICIAL",
    "PACKAGING_DOCS": "PRIMARY_OFFICIAL",
    "RUNTIME_PR": "PRIMARY_REPOSITORY",
}

# All pre-existing mappings sampled from the current canonical table plus the
# dedicated regression file. Leaf-level unit probes; the genuine task/card path
# is covered separately for canonical10 with zero-error acceptance.
UNCHANGED_OLD_SAMPLE = {
    "paper": "PRIMARY_PAPER",
    "arxiv_atom_snapshot": "PRIMARY_PAPER",
    "official_web_fallback_observation": "PRIMARY_OFFICIAL",
    "official_release_notes_snapshot": "PRIMARY_OFFICIAL",
    "official_rss_index_snapshot": "PRIMARY_OFFICIAL",
    "official_research_index_snapshot": "PRIMARY_OFFICIAL",
    "SOCIAL": "SOCIAL",
    "SECONDARY": "SECONDARY",
    "github-release": "PRIMARY_REPOSITORY",
    "github-repository": "PRIMARY_REPOSITORY",
    "github-changelog": "PRIMARY_OFFICIAL",
    "official-feed-item": "PRIMARY_OFFICIAL",
    "official-index": "PRIMARY_OFFICIAL",
    "official-page": "PRIMARY_OFFICIAL",
    "first_party_release_or_docs": "PRIMARY_OFFICIAL",
    "first_party_official": "PRIMARY_OFFICIAL",
    "government_security_authority": "PRIMARY_OFFICIAL",
    "vendor_technical": "PRIMARY_OFFICIAL",
    "repository_release": "PRIMARY_REPOSITORY",
    "arxiv_primary": "PRIMARY_PAPER",
    "dailyx_x_observation": "SOCIAL",
    "x-community-signal": "SOCIAL",
    "carryover_recheck": "SECONDARY",
    "grok_x_observation_corrected_r2": "SOCIAL",
    "sol_discovery_working_record": "SECONDARY",
    "prior-week-authority": "SECONDARY",
    "first_party_product_release": "PRIMARY_OFFICIAL",
    "first_party_repository": "PRIMARY_REPOSITORY",
    "primary_research_record": "PRIMARY_PAPER",
    "first_party_announcement": "PRIMARY_OFFICIAL",
    "official_conference_paper": "PRIMARY_PAPER",
    "vulnerability_authority_api": "PRIMARY_OFFICIAL",
}

IMPLEMENTATION_FALLBACK = "4" * 40


def _sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _write(path: Path, payload: object) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
    return path


def _snapshot_tree(root: Path) -> dict[str, tuple[str, int, int]]:
    """Byte/mode/directory inventory (lstat, no follow) for no-write proof.

    Returns {rel: (kind, size, mode)} where kind is file/dir/symlink/other.
    Compares exact bytes/modes/directories, not filename-only lists.
    """
    out: dict[str, tuple[str, int, int]] = {}
    for dirpath, dirnames, filenames in os.walk(root, topdown=True, followlinks=False):
        # Record dirs themselves via lstat (including root's children).
        for name in list(dirnames) + list(filenames):
            p = Path(dirpath) / name
            try:
                st = os.lstat(p)
            except FileNotFoundError:
                continue
            rel = str(p.relative_to(root))
            if os.path.islink(p):
                out[rel] = ("symlink", 0, stat.S_IMODE(st.st_mode))
            elif stat.S_ISDIR(st.st_mode):
                out[rel] = ("dir", 0, stat.S_IMODE(st.st_mode))
            elif stat.S_ISREG(st.st_mode):
                out[rel] = ("file", st.st_size, stat.S_IMODE(st.st_mode))
            else:
                out[rel] = ("other", st.st_size, stat.S_IMODE(st.st_mode))
        # Prevent descent into symlinked dirs.
        dirnames[:] = [d for d in dirnames if not os.path.islink(Path(dirpath) / d)]
    # Include file content hashes for files (byte equality, not just size/mode).
    # Stored separately to keep the primary inventory small; callers compare
    # both dicts for full byte proof.
    return out


def _hash_tree_files(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in root.rglob("*"):
        if p.is_symlink() or not p.is_file():
            continue
        try:
            rel = str(p.relative_to(root))
        except ValueError:
            continue
        if ".git/" in f"{rel}/" or rel.startswith(".git/"):
            continue
        out[rel] = _sha_file(p)
    return out


def _assert_no_write(testcase: unittest.TestCase, root: Path, before_inv: dict, before_hash: dict) -> None:
    after_inv = _snapshot_tree(root)
    after_hash = _hash_tree_files(root)
    testcase.assertEqual(after_inv, before_inv, "unexpected file/mode/directory write")
    testcase.assertEqual(after_hash, before_hash, "unexpected byte change")


def _check_no_git_env() -> None:
    for var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
                "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR"):
        if os.environ.get(var):
            raise AssertionError(f"unsafe inherited Git root override: {var}")


def _git_init_process_scoped(root: Path, identity: str) -> tuple[str, str]:
    """Independent fixture Git DB with process-scoped identity (no git config).

    Meaningful synthetic commit (sandbox already has files); never --allow-empty.
    Uses env GIT_* + `git -c user.*` on commit only; never `git config` writes.
    """
    _check_no_git_env()
    user = f"Synthetic {identity}-{os.getpid()}"
    email = f"{identity}-{os.getpid()}@example.invalid"
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_AUTHOR_NAME": user, "GIT_AUTHOR_EMAIL": email,
           "GIT_COMMITTER_NAME": user, "GIT_COMMITTER_EMAIL": email}

    def run(*args: str) -> str:
        res = subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True, env=env, timeout=120)
        if res.returncode != 0:
            raise AssertionError(f"git {' '.join(args)} failed: {res.stderr[:2000]}")
        return res.stdout.strip()

    run("init", "-q")
    run("remote", "add", "origin", f"https://example.invalid/{identity}.git")
    run("add", "-A")
    # Meaningful content check: refuse empty commit explicitly.
    status = subprocess.run(["git", "status", "--porcelain"], cwd=str(root), capture_output=True, text=True, env=env, timeout=120).stdout.strip()
    if not status:
        raise AssertionError("refusing empty fixture commit (no staged content)")
    subprocess.run(["git", "-c", f"user.name={user}", "-c", f"user.email={email}",
                    "commit", "-q", "-m", f"Synthetic independent ordinary fixture ({identity})"],
                   cwd=str(root), check=True, capture_output=True, env=env, timeout=120)
    head = run("rev-parse", "HEAD")
    tree = run("rev-parse", "HEAD^{tree}")
    if (root / ".git" / "objects" / "info" / "alternates").exists():
        raise AssertionError("fixture Git DB must not use alternates")
    origin = run("remote", "get-url", "origin")
    if "example.invalid" not in origin:
        raise AssertionError("fixture origin must be inert example.invalid")
    return head, tree


def _sandbox_copy() -> tuple[tempfile.TemporaryDirectory, Path, dict]:
    temp = tempfile.TemporaryDirectory()
    root = Path(temp.name)
    src_root = REPO_ROOT
    source_cfg = core.load_json(src_root / "config/survey-production-v2.json")
    required = [
        "config/survey-production-v2.json",
        "config/weekly-pipeline.json",
        "schemas/survey-production-profile.schema.json",
        "schemas/survey-production-state.schema.json",
        *source_cfg["contract_files"]["pipeline"],
        *source_cfg["contract_files"]["quality"],
    ]
    for rel in dict.fromkeys(required):
        src = src_root / rel
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    cfg = core.load_json(root / "config/survey-production-v2.json")
    # Real committed fixture source BEFORE initialize (no repin of old accepted
    # authority). Per-fixture actual HEAD via process-scoped identity.
    for _var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
                 "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR"):
        if os.environ.get(_var):
            raise AssertionError(f"unsafe inherited Git root override: {_var}")
    _identity = f"ordinary-{os.getpid()}"
    _user = f"Synthetic {_identity}"
    _email = f"{_identity}@example.invalid"
    _env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": _user, "GIT_AUTHOR_EMAIL": _email,
            "GIT_COMMITTER_NAME": _user, "GIT_COMMITTER_EMAIL": _email}
    subprocess.run(["git", "init", "-q"], cwd=str(root), check=True, capture_output=True, env=_env, timeout=120)
    subprocess.run(["git", "remote", "add", "origin", f"https://example.invalid/{_identity}.git"],
                   cwd=str(root), check=True, capture_output=True, env=_env, timeout=120)
    subprocess.run(["git", "add", "-A"], cwd=str(root), check=True, capture_output=True, env=_env, timeout=120)
    _status = subprocess.run(["git", "status", "--porcelain"], cwd=str(root), capture_output=True, text=True, env=_env, timeout=120).stdout.strip()
    if not _status:
        raise AssertionError("refusing empty ordinary fixture commit")
    subprocess.run(["git", "-c", f"user.name={_user}", "-c", f"user.email={_email}",
                    "commit", "-q", "-m", f"Synthetic independent ordinary fixture ({_identity})"],
                   cwd=str(root), check=True, capture_output=True, env=_env, timeout=120)
    return temp, root, cfg


def _init_weekly_through_factory(root: Path, cfg: dict) -> tuple[Path, Path]:
    profile = core.weekly_profile(root, cfg, core.parse_instant("2026-08-22T02:00:00+09:00"), "2026-W33")
    head = core.repository_commit_sha(root)
    return core.initialize(root, cfg, profile, head, "ARCHITECTURE_REVIEW",
                           core.parse_instant("2026-08-22T02:05:00+09:00"))


def _init_thematic_through_factory(root: Path, cfg: dict) -> tuple[Path, Path]:
    profile = core.thematic_profile(root, cfg, {
        "issue_id": "SP001",
        "question": "How did a model lineage and its competing branch develop?",
        "temporal_mode": "OPEN_HISTORY_AS_OF",
        "as_of": "2026-08-22T02:00:00+09:00",
        "scope_dimensions": ["lineage", "competition"],
    })
    head = core.repository_commit_sha(root)
    return core.initialize(root, cfg, profile, head, "ARCHITECTURE_REVIEW",
                           core.parse_instant("2026-08-22T02:05:00+09:00"))


def _init_retro_through_factory(root: Path, cfg: dict) -> tuple[Path, Path]:
    # Real Retrospective Period factory (survey_period_v2.period_profile), NOT a
    # relabelled Weekly profile. Bounded custom spec with explicit period.
    spec = {
        "issue_id": "SP-2026-H1",
        "start": "2026-01-01T00:00:00+09:00",
        "end": "2026-06-30T23:59:59+09:00",
        "as_of": "2026-08-22T02:00:00+09:00",
        "timezone": "Asia/Tokyo",
        "question": "What materially changed in generative AI during 2026-H1, and how should the period be understood in retrospect?",
        "inclusion": ["material generative-AI developments inside the bounded period"],
        "exclusion": ["later facts used as if known inside the period"],
        "scope_dimensions": ["period coverage", "technical developments"],
        "source_root": "sources/SP-2026-H1",
        "survey_root": "surveys/special/SP-2026-H1",
        "work_branch": "special/SP-2026-H1-v2-work",
    }
    profile = period_mod.period_profile(root, cfg, spec)
    assert profile["research_profile"] == "RETROSPECTIVE_PERIOD"
    assert profile["publication_profile"] == "LONGFORM_SPECIAL"
    head = core.repository_commit_sha(root)
    return core.initialize(root, cfg, profile, head, "ARCHITECTURE_REVIEW",
                           core.parse_instant("2026-08-22T02:05:00+09:00"))


def _repin_state_to_head(root: Path, state_path: Path) -> str:
    """Legacy helper retained for compatibility; new fixtures use before-initialize HEAD.

    New _sandbox_copy + _init_* already initialize with the real committed HEAD,
    so repin is unnecessary. Kept to avoid breaking any residual caller; new code
    must NOT call repin on already-correct States.
    """
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root), capture_output=True, text=True, timeout=120).stdout.strip()
    if len(head) != 40:
        raise AssertionError("fixture HEAD not resolvable for CURRENT proof")
    state = core.load_json(state_path)
    state["implementation"] = {"repository_commit_sha": head, "orchestrator_version": core.load_json(root / "config/survey-production-v2.json")["orchestrator_version"]}
    for row in state.get("history", []):
        if isinstance(row, dict) and "repository_commit_sha" in row:
            row["repository_commit_sha"] = head
    core.write_json(state_path, state)
    return head


def _advance_to_discovery_collected(root: Path, cfg: dict, state_path: Path, head: str, dcp_record_path: Path) -> Path:
    """Advance a repinned ISSUE_INITIALIZED State to a valid DISCOVERY_COLLECTED State.

    Uses the real DCP record bytes for checkpoint_provenance.discovery, marks
    discovery passed/others pending, rewrites two-row history with HEAD SHAs
    and monotonic timestamps, then refreshes next_action/terminal via the real
    controller. Validated with the real agent validator before return.
    """
    from scripts import survey_agent_control_v2 as agent_mod

    state = core.load_json(state_path)
    if state.get("lifecycle_state") != "ISSUE_INITIALIZED":
        raise AssertionError("advance helper requires ISSUE_INITIALIZED State")
    dcp_rel = str(dcp_record_path.relative_to(root))
    state["lifecycle_state"] = "DISCOVERY_COLLECTED"
    state["machine_checkpoints"] = {name: ("passed" if name == "discovery" else "pending") for name in
                                    ("discovery", "screening", "evidence", "materiality", "completeness",
                                     "selection", "architecture", "draft", "validation", "publication_preview",
                                     "freeze", "release")}
    state["checkpoint_provenance"] = {name: ({"path": dcp_rel, "sha256": _sha_file(dcp_record_path)} if name == "discovery" else None) for name in
                                      ("discovery", "screening", "evidence", "materiality", "completeness",
                                       "selection", "architecture", "draft", "validation", "publication_preview",
                                       "freeze", "release")}
    state["history"] = [
        {"from": None, "to": "ISSUE_INITIALIZED", "recorded_at": "2026-08-22T02:05:00+09:00", "repository_commit_sha": head},
        {"from": "ISSUE_INITIALIZED", "to": "DISCOVERY_COLLECTED", "recorded_at": "2026-08-22T02:06:00+09:00", "repository_commit_sha": head},
    ]
    state["implementation"] = {"repository_commit_sha": head, "orchestrator_version": cfg["orchestrator_version"]}
    state = core.refresh_state_control(state, cfg)
    core.write_json(state_path, state)
    errs = agent_mod.validate_agent_state(root, cfg, core.load_json(state_path))
    if errs:
        raise AssertionError(f"advanced DISCOVERY_COLLECTED State must pass real agent validation: {errs}")
    return state_path


def _build_scp_chain(root: Path, cfg: dict, profile_path: Path, state_path: Path, screening_acceptance: Path, issue_id: str, head: str) -> tuple[Path, dict]:
    """Healthy ordinary LEGACY SCP record+report binding the real screening acceptance.

    From DISCOVERY_COLLECTED to CANDIDATES_NORMALIZED, checkpoints ["screening"],
    artifacts screening-acceptance -> real screening acceptance file. Executor
    labels are synthetic fixtures, never genuine Human approval.
    """
    profile = core.load_json(profile_path)
    state = core.load_json(state_path)
    canonical_state_rel = f"{profile['paths']['source_root']}/production-state.json"
    contract = core.contract_identity(root, cfg, profile["research_profile"], profile["publication_profile"])
    scr_rel = str(screening_acceptance.relative_to(root))
    scr_artifacts = [{"name": "screening-acceptance", "path": scr_rel, "sha256": _sha_file(screening_acceptance)}]
    report = {
        "schema_version": "2.0-rc1", "check_id": "CORE_STAGE_CONTRACT", "status": "PASS",
        "issue_id": issue_id, "from_state": "DISCOVERY_COLLECTED", "to_state": "CANDIDATES_NORMALIZED",
        "production_state": {"path": canonical_state_rel, "sha256": _sha_file(state_path)},
        "production_profile": {"path": str(profile_path.relative_to(root)), "sha256": _sha_file(profile_path)},
        "implementation_commit_sha": head, "contract": contract,
        "artifacts": scr_artifacts, "recorded_at": "2026-10-28T00:00:00Z",
    }
    report_path = root / "sources" / issue_id / "checkpoint-screening-report.json"
    _write(report_path, report)
    record = {
        "schema_version": "2.0-rc1", "issue_id": issue_id,
        "from_state": "DISCOVERY_COLLECTED", "to_state": "CANDIDATES_NORMALIZED",
        "checkpoints": ["screening"], "recorded_at": "2026-10-28T00:00:00Z",
        "implementation": {"repository_commit_sha": head, "orchestrator_version": cfg["orchestrator_version"]},
        "contract": contract, "artifacts": scr_artifacts,
        "reviews": [{"check_id": "CORE_STAGE_CONTRACT", "kind": "DETERMINISTIC", "status": "PASS",
                     "executor": "SYNTHETIC_FIXTURE_EXECUTOR", "evidence": "SYNTHETIC_FIXTURE_EVIDENCE",
                     "result": {"path": str(report_path.relative_to(root)), "sha256": _sha_file(report_path)}}],
        "summary": "synthetic ordinary SCP fixture",
    }
    record_path = root / profile["paths"]["source_root"] / cfg["state_authority"]["checkpoint_attestation_dir"] / "screening.json"
    record_path.parent.mkdir(parents=True, exist_ok=True)
    _write(record_path, record)
    return record_path, record


def _advance_to_candidates_normalized(root: Path, cfg: dict, state_path: Path, head: str, dcp_record_path: Path, scp_record_path: Path) -> Path:
    """Advance DISCOVERY_COLLECTED to valid CANDIDATES_NORMALIZED (agent-valid).

    Discovery + screening Stage Checkpoint provenance, three-row history with
    HEAD SHAs, next_action via real controller, validated with real agent
    validator (strict facade, not bare attestation). For runner.run which
    requires CANDIDATES_NORMALIZED + agent validation.
    """
    from scripts import survey_agent_control_v2 as agent_mod

    state = core.load_json(state_path)
    if state.get("lifecycle_state") != "DISCOVERY_COLLECTED":
        raise AssertionError("advance helper requires DISCOVERY_COLLECTED State")
    dcp_rel = str(dcp_record_path.relative_to(root))
    scp_rel = str(scp_record_path.relative_to(root))
    state["lifecycle_state"] = "CANDIDATES_NORMALIZED"
    state["machine_checkpoints"] = {name: ("passed" if name in ("discovery", "screening") else "pending") for name in
                                    ("discovery", "screening", "evidence", "materiality", "completeness",
                                     "selection", "architecture", "draft", "validation", "publication_preview",
                                     "freeze", "release")}
    prov = {}
    for name in ("discovery", "screening", "evidence", "materiality", "completeness",
                 "selection", "architecture", "draft", "validation", "publication_preview",
                 "freeze", "release"):
        if name == "discovery":
            prov[name] = {"path": dcp_rel, "sha256": _sha_file(dcp_record_path)}
        elif name == "screening":
            prov[name] = {"path": scp_rel, "sha256": _sha_file(scp_record_path)}
        else:
            prov[name] = None
    state["checkpoint_provenance"] = prov
    state["history"] = [
        {"from": None, "to": "ISSUE_INITIALIZED", "recorded_at": "2026-08-22T02:05:00+09:00", "repository_commit_sha": head},
        {"from": "ISSUE_INITIALIZED", "to": "DISCOVERY_COLLECTED", "recorded_at": "2026-08-22T02:06:00+09:00", "repository_commit_sha": head},
        {"from": "DISCOVERY_COLLECTED", "to": "CANDIDATES_NORMALIZED", "recorded_at": "2026-08-22T02:07:00+09:00", "repository_commit_sha": head},
    ]
    state["implementation"] = {"repository_commit_sha": head, "orchestrator_version": cfg["orchestrator_version"]}
    state = core.refresh_state_control(state, cfg)
    core.write_json(state_path, state)
    errs = agent_mod.validate_agent_state(root, cfg, core.load_json(state_path))
    if errs:
        raise AssertionError(f"advanced CANDIDATES_NORMALIZED State must pass real agent validation: {errs}")
    return state_path


def _full_discovery_record(issue_id: str, discovery_id: str, source_type: str,
                           obligation_ids: list[str] | None = None,
                           parent_refs: list[str] | None = None,
                           origin: str = "BASE", research_pass: int = 0) -> dict:
    return {
        "schema_version": "2.0-rc1",
        "issue_id": issue_id,
        "discovery_id": discovery_id,
        "provenance": {
            "origin": origin,
            "research_pass": research_pass,
            "parent_refs": list(parent_refs or []),
            "obligation_ids": list(obligation_ids or []),
            "reason": f"synthetic ordinary fixture for {discovery_id}",
        },
        "source": {
            "source_type": source_type,
            "collector_id": "test-collector",
            "collector_run_id": "run-001",
            "observed_at": "2026-08-22T02:00:00+09:00",
            "title": f"source {discovery_id}",
            "locator": f"https://example.invalid/{discovery_id}",
            "raw_paths": ["raw/source.json"],
            "published_at": "2025-01-01T00:00:00Z",
            "summary_text": "synthetic ordinary source",
            "metadata": {},
        },
    }


def _ensure_x_and_marker(root: Path, cfg: dict, profile_path: Path, discovery_path: Path, issue_id: str) -> Path:
    """Real X manifest (THEMATIC NOT_REQUIRED) + real Discovery acceptance marker."""
    # build_acceptance normalizes Raw bytes: every raw_path in the Discovery
    # JSONL must exist as a repository-local regular file.
    for raw_rel in ("raw/source.json", "raw/basis.json"):
        raw_abs = root / raw_rel
        if not raw_abs.is_file():
            raw_abs.parent.mkdir(parents=True, exist_ok=True)
            raw_abs.write_bytes(b'{"synthetic": "ordinary raw source"}\n')
    profile = core.load_json(profile_path)
    source_root = root / profile["paths"]["source_root"]
    spec_path = source_root / "external" / "x" / "spec.json"
    spec_path.parent.mkdir(parents=True, exist_ok=True)
    core.write_json(spec_path, {"decision": "NOT_REQUIRED", "rationale": "ordinary fixture does not require X intake",
                                "series_context": None, "runs": []})
    manifest_path = source_root / "external" / "x" / "x-source-intake-v2.json"
    if not manifest_path.is_file():
        x_mod.build_manifest(root, cfg, profile_path, core.load_json(spec_path), manifest_path)
    marker = source_root / "discovery" / "discovery-accepted-v2.json"
    if not marker.is_file():
        marker.parent.mkdir(parents=True, exist_ok=True)
        discovery_mod.build_acceptance(root, discovery_path, manifest_path, issue_id, marker)
    discovery_mod.validate_acceptance(root, marker)
    return marker


def _build_dcp_chain(root: Path, cfg: dict, profile_path: Path, state_path: Path, marker: Path, issue_id: str, head: str) -> tuple[Path, dict]:
    """Healthy ordinary LEGACY DCP record+report binding the canonical marker.

    Mirrors the in-map LEGACY DCP predicates (stage-checkpoint schema,
    issue/producer/checkpoints/artifacts, exactly-one discovery-acceptance
    NamedRef, exactly-one CORE_STAGE_CONTRACT DETERMINISTIC PASS with every
    deterministic result file-rehashed, historical 12-key report with
    record-owned profile/contract/implementation and canonical State path
    only). Executor labels are synthetic fixtures, never genuine Human approval.
    """
    profile = core.load_json(profile_path)
    state = core.load_json(state_path)
    canonical_state_rel = f"{profile['paths']['source_root']}/production-state.json"
    contract = core.contract_identity(root, cfg, profile["research_profile"],
                                      profile["publication_profile"])
    disc_rel = str(marker.relative_to(root))
    disc_artifacts = [{"name": "discovery-acceptance", "path": disc_rel, "sha256": _sha_file(marker)}]
    report = {
        "schema_version": "2.0-rc1", "check_id": "CORE_STAGE_CONTRACT", "status": "PASS",
        "issue_id": issue_id, "from_state": "ISSUE_INITIALIZED", "to_state": "DISCOVERY_COLLECTED",
        "production_state": {"path": canonical_state_rel, "sha256": _sha_file(state_path)},
        "production_profile": {"path": str(profile_path.relative_to(root)), "sha256": _sha_file(profile_path)},
        "implementation_commit_sha": head, "contract": contract,
        "artifacts": disc_artifacts, "recorded_at": "2026-10-28T00:00:00Z",
    }
    report_path = root / "sources" / issue_id / "checkpoint-discovery-report.json"
    _write(report_path, report)
    record = {
        "schema_version": "2.0-rc1", "issue_id": issue_id,
        "from_state": "ISSUE_INITIALIZED", "to_state": "DISCOVERY_COLLECTED",
        "checkpoints": ["discovery"], "recorded_at": "2026-10-28T00:00:00Z",
        "implementation": {"repository_commit_sha": head, "orchestrator_version": cfg["orchestrator_version"]},
        "contract": contract, "artifacts": disc_artifacts,
        "reviews": [{"check_id": "CORE_STAGE_CONTRACT", "kind": "DETERMINISTIC", "status": "PASS",
                     "executor": "SYNTHETIC_FIXTURE_EXECUTOR", "evidence": "SYNTHETIC_FIXTURE_EVIDENCE",
                     "result": {"path": str(report_path.relative_to(root)), "sha256": _sha_file(report_path)}}],
        "summary": "synthetic ordinary DCP fixture",
    }
    record_path = root / profile["paths"]["source_root"] / cfg["state_authority"]["checkpoint_attestation_dir"] / "discovery.json"
    record_path.parent.mkdir(parents=True, exist_ok=True)
    _write(record_path, record)
    return record_path, record


class DM016CanonicalTenTests(unittest.TestCase):
    def test_01_all_ten_leaf_mappings_exact(self) -> None:
        """Unit probe: canonical10 leaf mapping (not task/card acceptance)."""
        for source_type, expected in CANONICAL_TEN.items():
            with self.subTest(source_type=source_type):
                self.assertEqual(evidence._source_class(source_type), expected)

    def test_02_unchanged_old_mappings_preserved(self) -> None:
        """Unit probe: pre-existing mappings unchanged (not task/card acceptance)."""
        for source_type, expected in UNCHANGED_OLD_SAMPLE.items():
            with self.subTest(source_type=source_type):
                self.assertEqual(evidence._source_class(source_type), expected)

    def test_03_all_ten_through_actual_task_card_acceptance_zero_errors(self) -> None:
        """Genuine task/card path: one chain with 10 distinct canonical types.

        Each task is really built from its Discovery source_type (no mutated
        task hash); each card is validated with errors == [] for the expected
        class and refused for a mismatched class. Mapping proves resource
        provenance only, not publisher identity/merge/model/weights claims.
        """
        temp, root, cfg = _sandbox_copy()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = _init_thematic_through_factory(root, cfg)
        head = core.repository_commit_sha(root)
        issue_id = core.load_json(state_path)["issue_id"]
        # Ten discoveries, each with a different canonical10 source_type.
        records = []
        for idx, source_type in enumerate(sorted(CANONICAL_TEN)):
            did = f"canonical-{idx:02d}"
            records.append(_full_discovery_record(issue_id, did, source_type, [], [], "BASE", 0))
        discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path, records)
        package_path = screening.prepare_package(root, state_path, discovery_path,
                                                 root / "sources" / issue_id / "screening" / "v2" / "package", head)
        package = core.load_json(package_path)
        results_dir = package_path.parent / "results"
        results_dir.mkdir(parents=True)
        for batch in package["input"]["batches"]:
            batch_rows = screening.read_jsonl(package_path.parent / batch["path"])
            result = {
                "schema_version": "2.0-rc1", "issue_id": issue_id, "batch_id": batch["batch_id"],
                "basis": screening.expected_result_basis(root, package_path, package, batch),
                "decisions": [{"discovery_id": row["discovery_id"], "decision": "KEEP",
                               "reason": "explicit canonical10 disposition", "scope_tags": ["lineage"],
                               "duplicate_group": None, "verification_targets": ["subject identity"],
                               "confidence": "high"} for row in batch_rows],
            }
            core.write_json(results_dir / f"{batch['batch_id']}.json", result)
        screening_acceptance = screening.accept_results(root, package_path, results_dir,
                                                        root / "sources" / issue_id / "screening" / "v2" / "runs", head)
        # Evidence package: each task genuinely carries its Discovery source_type.
        from tests.test_survey_evidence_v2 import SurveyEvidenceV2Tests
        helper = SurveyEvidenceV2Tests()
        package_path2 = evidence.prepare_evidence_package(root, state_path, discovery_path, screening_acceptance,
                                                          root / "sources" / issue_id / "evidence" / "v2" / "package", head)
        package2 = core.load_json(package_path2)
        self.assertEqual(len(package2["tasks"]), 10)
        for meta in package2["tasks"]:
            task_path = package_path2.parent / meta["path"]
            # Genuine task bytes: file SHA must equal meta SHA (no mutated hash).
            self.assertEqual(_sha_file(task_path), meta["sha256"])
            task = core.load_json(task_path)
            source_type = task["source_records"][0]["source_type"]
            expected_class = CANONICAL_TEN[source_type]
            authorities = evidence.task_authority_sources(root, task, package2)
            self.assertEqual(authorities["src-1"]["source_class"], expected_class)
            base_card = helper.card_for_task(root, package_path2, meta)
            card = copy.deepcopy(base_card)
            # Rebind URL/title to the genuine task locator (same locator here).
            card["sources"][0]["url"] = task["source_records"][0]["locator"]
            card["sources"][0]["source_class"] = expected_class
            card["sources"][0]["title"] = task["source_records"][0].get("title") or task["source_records"][0]["locator"]
            card["sources"][0]["published_at"] = task["source_records"][0].get("published_at")
            errors = evidence.validate_evidence_card(card, task, meta["sha256"], package2, repo_root=root)
            self.assertEqual(errors, [], f"canonical {source_type} card must validate cleanly: {errors}")
            bad = copy.deepcopy(card)
            wrong = "SOCIAL" if expected_class != "SOCIAL" else "PRIMARY_PAPER"
            bad["sources"][0]["source_class"] = wrong
            bad_errors = evidence.validate_evidence_card(bad, task, meta["sha256"], package2, repo_root=root)
            self.assertIn("source_class does not match task-bound authority", "; ".join(bad_errors))

    def test_04_unknown_types_fail_closed_leaf(self) -> None:
        """Unit probe: unknown literals fail closed at the leaf."""
        for source_type in ("TOTALLY_ARBITRARY", "PRIMARY_DOC_typo", "", None):
            with self.subTest(source_type=source_type):
                with self.assertRaisesRegex(ValueError, "unsupported source_type"):
                    evidence._source_class(source_type)


class DM016UnknownDropPrewriteTests(unittest.TestCase):
    def test_05_unknown_including_prospective_drop_refuses_pure_preflight(self) -> None:
        """Unit probe: pure preflight refuses unknown in KEEP and prospective DROP."""
        good_r = [_full_discovery_record("2026-W33", "R-1", "paper", ["O-1"], [], "BASE", 0)]
        good_e = [_full_discovery_record("2026-W33", "R-1", "paper", ["O-1"], [], "BASE", 0)]
        screening.check_new_operation_admission(good_r, good_e)
        evidence._preflight_new_evidence_admission(good_r, good_e)
        bad_e = [_full_discovery_record("2026-W33", "R-1", "TOTALLY_ARBITRARY", ["O-1"], [], "BASE", 0)]
        with self.assertRaisesRegex(ValueError, "unsupported source_type"):
            screening.check_new_operation_admission(good_r, bad_e)
        with self.assertRaisesRegex(ValueError, "unsupported source_type"):
            evidence._preflight_new_evidence_admission(good_r, bad_e)
        drop_unknown = _full_discovery_record("2026-W33", "D-DROP", "TOTALLY_ARBITRARY", ["O-9"], [], "BASE", 0)
        with self.assertRaisesRegex(ValueError, "unsupported source_type"):
            screening.check_new_operation_admission(good_r, good_e + [drop_unknown])

    def test_06_screening_prepare_with_unknown_refuses_before_write_with_control(self) -> None:
        """Operation: Screening new-entry write boundary refuses unknown with no-write.

        Valid control (known type) prepares cleanly in a separate sandbox;
        unknown attempt leaves byte/mode/directory inventory exactly unchanged.
        """
        # Control: known type prepares (proves fixture otherwise valid).
        temp_c, root_c, cfg_c = _sandbox_copy()
        self.addCleanup(temp_c.cleanup)
        profile_c, state_c = _init_thematic_through_factory(root_c, cfg_c)
        head_c = core.repository_commit_sha(root_c)
        issue_c = core.load_json(state_c)["issue_id"]
        rec_c = _full_discovery_record(issue_c, "target-source", "paper", [], [], "BASE", 0)
        disc_c = root_c / "sources" / issue_c / "discovery" / "discovery.jsonl"
        screening.write_jsonl(disc_c, [rec_c])
        package_c = screening.prepare_package(root_c, state_c, disc_c,
                                              root_c / "sources" / issue_c / "screening" / "v2" / "package", head_c)
        self.assertTrue(package_c.is_file())
        # Unknown attempt: no-write inventory proof.
        temp, root, cfg = _sandbox_copy()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = _init_thematic_through_factory(root, cfg)
        head = core.repository_commit_sha(root)
        issue_id = core.load_json(state_path)["issue_id"]
        rec = _full_discovery_record(issue_id, "target-source", "TOTALLY_ARBITRARY", [], [], "BASE", 0)
        discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path, [rec])
        before_inv = _snapshot_tree(root)
        before_hash = _hash_tree_files(root)
        with self.assertRaisesRegex(ValueError, "unsupported source_type"):
            screening.prepare_package(root, state_path, discovery_path,
                                      root / "sources" / issue_id / "screening" / "v2" / "package", head)
        _assert_no_write(self, root, before_inv, before_hash)


class DM017UniverseLossTests(unittest.TestCase):
    def _rec(self, did: str, oids: list[str], parent_refs: list[str] | None = None,
             origin: str = "BASE", issue: str = "2026-W33") -> dict:
        return _full_discovery_record(issue, did, "paper", oids, parent_refs, origin, 1 if parent_refs else 0)

    def test_07_universe_is_initial_union_root_union_effective(self) -> None:
        """Unit: U = P ∪ named(R) ∪ named(E)."""
        p = {"P-1", "P-2"}
        r = [self._rec("R-1", ["O-R"]), self._rec("R-2", ["O-SHARED"])]
        e = [self._rec("E-1", ["O-E"], ["R-1"], "REFERENCE_EXPANSION")]
        u = screening.compute_obligation_universe(p, r, e)
        self.assertEqual(u, {"P-1", "P-2", "O-R", "O-SHARED", "O-E"})

    def test_08_shared_oid_global_equality_insufficient(self) -> None:
        """Unit: per-parent loss detected even when global OID sets match."""
        r = [self._rec("R-1", ["O-1"]), self._rec("R-2", ["O-1"])]
        e_loss = [self._rec("C-1", ["O-1"], ["R-1"], "REFERENCE_EXPANSION")]
        self.assertEqual(screening.find_declaration_loss(r, e_loss), [("R-2", "O-1")])
        with self.assertRaisesRegex(ValueError, "DECLARATION_LOSS"):
            screening.check_new_operation_admission(r, e_loss)
        e_ok = [self._rec("C-1", ["O-1"], ["R-1"], "REFERENCE_EXPANSION"),
                self._rec("C-2", ["O-1"], ["R-2"], "REFERENCE_EXPANSION")]
        self.assertEqual(screening.find_declaration_loss(r, e_ok), [])
        screening.check_new_operation_admission(r, e_ok)

    def test_09_direct_and_derived_carriers_pass_nonarray_refused(self) -> None:
        """Unit: identical DIRECT and valid derived carriers pass; non-array refused."""
        r = [self._rec("R-1", ["O-1"])]
        e_direct = [self._rec("R-1", ["O-1"])]
        self.assertEqual(screening.find_declaration_loss(r, e_direct), [])
        e_derived = [self._rec("C-1", ["O-1"], ["R-1"], "REFERENCE_EXPANSION")]
        self.assertEqual(screening.find_declaration_loss(r, e_derived), [])
        e_bad = self._rec("C-1", ["O-1"], ["R-1"], "REFERENCE_EXPANSION")
        e_bad["provenance"] = dict(e_bad["provenance"], parent_refs="R-1")
        self.assertEqual(screening.find_declaration_loss(r, [e_bad]), [("R-1", "O-1")])

    def test_10_derive_bindings_drop_safe_and_profile_only_empty(self) -> None:
        """Unit: profile-only yields ([],[]); DROP declarers yield DIDs, no invented tasks."""
        declaring, tasks = screening.derive_bindings("P-ONLY", [self._rec("R-1", ["O-1"])], {"R-1": ["task-1"]})
        self.assertEqual((declaring, tasks), ([], []))
        e = [self._rec("K-1", ["O-1"]), self._rec("D-DROP", ["O-1"])]
        declaring, tasks = screening.derive_bindings("O-1", e, {"K-1": ["task-k1"]})
        self.assertEqual(declaring, ["D-DROP", "K-1"])
        self.assertEqual(tasks, ["task-k1"])


class DM017OrdinaryInputTests(unittest.TestCase):
    def _real_profile(self, research_profile: str):
        temp, root, cfg = _sandbox_copy()
        self.addCleanup(temp.cleanup)
        if research_profile == "WEEKLY":
            profile_path, _ = _init_weekly_through_factory(root, cfg)
        elif research_profile == "THEMATIC":
            profile_path, _ = _init_thematic_through_factory(root, cfg)
        else:
            profile_path, _ = _init_retro_through_factory(root, cfg)
        return core.load_json(profile_path)

    def test_11_initial_only_three_fields_when_u_eq_p_real_profiles(self) -> None:
        """Validator unit with real Profile factories: initial-only 3-field passes iff U==P."""
        for research_profile in ("WEEKLY", "THEMATIC", "RETROSPECTIVE_PERIOD"):
            with self.subTest(profile=research_profile):
                profile = self._real_profile(research_profile)
                initial_ids = [row["obligation_id"] for row in profile["research_scope"]["initial_obligations"]]
                # Empty named obligations => U == P.
                r = [_full_discovery_record(profile["issue_id"], "R-1", "paper", [], [], "BASE", 0)]
                e = [_full_discovery_record(profile["issue_id"], "R-1", "paper", [], [], "BASE", 0)]
                obligations = [{"obligation_id": oid, "status": "SATISFIED", "rationale": "disposed"} for oid in initial_ids]
                closure = {"targeted_gap_fill_completed": True, "limitations": [], "status": "COMPLETE"} if research_profile == "THEMATIC" else None
                value = {"obligations": obligations, "residual_limitations": [], "closure": closure}
                out = runner._validate_completeness_input(value, profile, discovery_records=e, root_discovery_records=r)
                self.assertEqual({row["obligation_id"] for row in out["obligations"]}, set(initial_ids))

    def test_12_named_only_five_fields_with_real_dimension(self) -> None:
        """Validator unit with real Profiles: named-only 5-field with Profile dimension."""
        for research_profile in ("WEEKLY", "THEMATIC", "RETROSPECTIVE_PERIOD"):
            with self.subTest(profile=research_profile):
                profile = self._real_profile(research_profile)
                initial_ids = [row["obligation_id"] for row in profile["research_scope"]["initial_obligations"]]
                dimension = profile["research_scope"]["scope_dimensions"][0]
                r = [_full_discovery_record(profile["issue_id"], "R-1", "paper", ["O-NEW"], [], "BASE", 0)]
                e = [_full_discovery_record(profile["issue_id"], "R-1", "paper", ["O-NEW"], [], "BASE", 0)]
                obligations = [{"obligation_id": oid, "status": "SATISFIED", "rationale": "disposed"} for oid in initial_ids]
                obligations.append({"obligation_id": "O-NEW", "status": "LIMITATION", "rationale": "new semantics",
                                    "dimension": dimension, "description": "operator-supplied meaning"})
                closure = {"targeted_gap_fill_completed": True, "limitations": [], "status": "COMPLETE"} if research_profile == "THEMATIC" else None
                value = {"obligations": obligations, "residual_limitations": [], "closure": closure}
                out = runner._validate_completeness_input(value, profile, discovery_records=e, root_discovery_records=r)
                self.assertEqual({row["obligation_id"] for row in out["obligations"]}, set(initial_ids) | {"O-NEW"})

    def test_13_shape_status_dimension_coverage_refusals_real_profiles(self) -> None:
        """Validator unit: strict shape/dimension/status/coverage gates refuse."""
        profile = self._real_profile("WEEKLY")
        initial_id = profile["research_scope"]["initial_obligations"][0]["obligation_id"]
        dimension = profile["research_scope"]["scope_dimensions"][0]
        r = [_full_discovery_record(profile["issue_id"], "R-1", "paper", ["O-NEW"], [], "BASE", 0)]
        e = [_full_discovery_record(profile["issue_id"], "R-1", "paper", ["O-NEW"], [], "BASE", 0)]
        base = [
            {"obligation_id": initial_id, "status": "SATISFIED", "rationale": "disposed"},
            {"obligation_id": "O-NEW", "status": "SATISFIED", "rationale": "x", "dimension": dimension, "description": "y"},
        ]

        def _with(obligations):
            return {"obligations": obligations, "residual_limitations": [], "closure": None}

        bad = copy.deepcopy(base)
        bad[0] = {"obligation_id": initial_id, "status": "SATISFIED", "rationale": "d", "dimension": dimension, "description": "y"}
        with self.assertRaisesRegex(ValueError, "exact 3 fields"):
            runner._validate_completeness_input(_with(bad), profile, discovery_records=e, root_discovery_records=r)
        bad2 = copy.deepcopy(base)
        bad2[1] = {"obligation_id": "O-NEW", "status": "SATISFIED", "rationale": "x"}
        with self.assertRaisesRegex(ValueError, "exact 5 fields"):
            runner._validate_completeness_input(_with(bad2), profile, discovery_records=e, root_discovery_records=r)
        bad3 = copy.deepcopy(base)
        bad3[1]["dimension"] = "undeclared-dimension"
        with self.assertRaisesRegex(ValueError, "not Profile-declared"):
            runner._validate_completeness_input(_with(bad3), profile, discovery_records=e, root_discovery_records=r)
        bad4 = copy.deepcopy(base)
        bad4[1]["description"] = "  "
        with self.assertRaisesRegex(ValueError, "description missing"):
            runner._validate_completeness_input(_with(bad4), profile, discovery_records=e, root_discovery_records=r)
        with self.assertRaisesRegex(ValueError, "exact universe U"):
            runner._validate_completeness_input(_with([base[0]]), profile, discovery_records=e, root_discovery_records=r)
        with self.assertRaisesRegex(ValueError, "not in universe U"):
            runner._validate_completeness_input(_with(base + [{"obligation_id": "O-INVENTED", "status": "SATISFIED", "rationale": "x", "dimension": dimension, "description": "y"}]), profile, discovery_records=e, root_discovery_records=r)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            runner._validate_completeness_input(_with(base + [copy.deepcopy(base[0])]), profile, discovery_records=e, root_discovery_records=r)
        bad7 = copy.deepcopy(base)
        bad7[1] = dict(bad7[1], discovery_ids=["R-1"], evidence_task_ids=[])
        with self.assertRaisesRegex(ValueError, "exact 5 fields"):
            runner._validate_completeness_input(_with(bad7), profile, discovery_records=e, root_discovery_records=r)
        # Invalid status refuses.
        bads = copy.deepcopy(base)
        bads[0]["status"] = "BOGUS"
        with self.assertRaisesRegex(ValueError, "Completeness obligation invalid"):
            runner._validate_completeness_input(_with(bads), profile, discovery_records=e, root_discovery_records=r)

    def test_14_builder_derives_through_real_ledger_and_passes_full_validators(self) -> None:
        """Operation: _build_completeness derives discovery_ids/task_ids from effective+Ledger.

        Uses a real THEMATIC chain (KEEP + DROP) through actual Screening,
        Evidence, Views, Ledger builders and the unchanged
        validate_completeness. DROP declarers yield DIDs with no invented tasks.
        """
        temp, root, cfg = _sandbox_copy()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = _init_thematic_through_factory(root, cfg)
        head = core.repository_commit_sha(root)
        issue_id = core.load_json(state_path)["issue_id"]
        # KEEP declares O-NEW; DROP also declares O-NEW (DROP-safe binding).
        keep_rec = _full_discovery_record(issue_id, "keep-source", "paper", ["O-NEW"], [], "BASE", 0)
        drop_rec = _full_discovery_record(issue_id, "drop-source", "paper", ["O-NEW"], [], "BASE", 0)
        discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path, [keep_rec, drop_rec])
        package_path = screening.prepare_package(root, state_path, discovery_path,
                                                 root / "sources" / issue_id / "screening" / "v2" / "package", head)
        package = core.load_json(package_path)
        results_dir = package_path.parent / "results"
        results_dir.mkdir(parents=True)
        for batch in package["input"]["batches"]:
            batch_rows = screening.read_jsonl(package_path.parent / batch["path"])
            result = {
                "schema_version": "2.0-rc1", "issue_id": issue_id, "batch_id": batch["batch_id"],
                "basis": screening.expected_result_basis(root, package_path, package, batch),
                "decisions": [{"discovery_id": row["discovery_id"],
                               "decision": "DROP" if row["discovery_id"] == "drop-source" else "KEEP",
                               "reason": "explicit disposition", "scope_tags": ["lineage"],
                               "duplicate_group": None, "verification_targets": ["subject identity"],
                               "confidence": "high"} for row in batch_rows],
            }
            core.write_json(results_dir / f"{batch['batch_id']}.json", result)
        screening_acceptance = screening.accept_results(root, package_path, results_dir,
                                                        root / "sources" / issue_id / "screening" / "v2" / "runs", head)
        # Evidence for the single KEEP task.
        from tests.test_survey_evidence_v2 import SurveyEvidenceV2Tests
        helper = SurveyEvidenceV2Tests()
        package_path2 = evidence.prepare_evidence_package(root, state_path, discovery_path, screening_acceptance,
                                                          root / "sources" / issue_id / "evidence" / "v2" / "package", head)
        package2 = core.load_json(package_path2)
        results2 = package_path2.parent / "results"
        results2.mkdir(parents=True)
        for meta in package2["tasks"]:
            card = helper.card_for_task(root, package_path2, meta)
            core.write_json(results2 / Path(meta["path"]).name, card)
        evidence_acceptance = evidence.accept_evidence_results(root, package_path2, results2,
                                                               root / "sources" / issue_id / "evidence" / "v2" / "runs", head)
        profile = core.load_json(profile_path)
        views_dir = root / "views-input"
        views_dir.mkdir(parents=True, exist_ok=True)
        accepted = core.load_json(evidence_acceptance)
        for row in accepted["results"]:
            view = {"schema_version": "2.0-rc1", "issue_id": profile["issue_id"],
                    "research_profile": "THEMATIC", "evidence_task_id": row["evidence_task_id"],
                    "evidence_sha256": row["sha256"], "materiality": {"status": "MATERIAL", "rationale": "explicit"},
                    "scope_dimensions": list(profile["research_scope"]["scope_dimensions"][:1]),
                    "profile_annotations": {"lineage_role": "CORE", "branch_ids": ["main"], "transition_ids": [],
                                            "inheritance_note": "directly relevant", "historical_attribution_caveat": None}}
            core.write_json(views_dir / evidence.view_filename(row["evidence_task_id"]), view)
        views_acceptance = evidence.accept_edition_views(root, profile_path, evidence_acceptance, views_dir,
                                                         root / "views-accepted", head)
        ledger = evidence.build_materiality_ledger(root, profile_path, discovery_path, screening_acceptance,
                                                   evidence_acceptance, views_acceptance, head)
        ledger_path = root / "materiality.json"
        evidence.write_materiality_ledger(ledger_path, ledger)
        # Ledger binds the DROP row with no tasks.
        drop_rows = [row for row in ledger["rows"] if row["discovery_id"] == "drop-source"]
        self.assertEqual(len(drop_rows), 1)
        self.assertEqual(drop_rows[0]["evidence_task_ids"], [])
        effective = screening.read_jsonl(discovery_path)
        root_records = screening.read_jsonl(discovery_path)
        initial_ids = [row["obligation_id"] for row in profile["research_scope"]["initial_obligations"]]
        dimension = profile["research_scope"]["scope_dimensions"][0]
        input_value = {
            "obligations": [{"obligation_id": oid, "status": "SATISFIED", "rationale": "fixture disposes"} for oid in initial_ids] + [
                {"obligation_id": "O-NEW", "status": "SATISFIED", "rationale": "new semantics",
                 "dimension": dimension, "description": "operator-supplied meaning"}],
            "residual_limitations": [],
            "closure": {"targeted_gap_fill_completed": True, "limitations": [], "status": "COMPLETE"},
        }
        runner._validate_completeness_input(input_value, profile, discovery_records=effective, root_discovery_records=root_records)
        built = runner._build_completeness(root, profile, profile_path, effective, ledger_path, ledger, input_value)
        # Final7 shape from internal derivation.
        for row in built["obligations"]:
            self.assertEqual(set(row), {"obligation_id", "dimension", "description", "status", "discovery_ids", "evidence_task_ids", "rationale"})
        # O-NEW declares via both KEEP and DROP; tasks only from KEEP (no invention).
        onew = next(row for row in built["obligations"] if row["obligation_id"] == "O-NEW")
        self.assertEqual(sorted(onew["discovery_ids"]), ["drop-source", "keep-source"])
        self.assertEqual(len(onew["evidence_task_ids"]), 1)
        errors = evidence.validate_completeness(built, root, profile_path, discovery_path, screening_acceptance,
                                                evidence_acceptance, views_acceptance, ledger_path, head)
        self.assertEqual(errors, [])
        # Selection consumption: ledger + completeness refs exist and are valid
        # for downstream Selection (refs shape + validate_completeness == []).
        self.assertTrue(ledger_path.is_file())
        self.assertEqual(built["research_profile"], "THEMATIC")

    def test_14b_named5_to_accepted7_for_weekly_and_retro_with_selection_refs(self) -> None:
        """Operation for WEEKLY/RETROSPECTIVE_PERIOD: named5 → accepted7 + Selection refs.

        Real Screening/Evidence/Views/Ledger builders + _build + unchanged full
        validators, with profile-specific record shapes (window_relation vs
        period_role) and closure None (non-Thematic). Complements test_14
        (THEMATIC KEEP+DROP); together they cover normal named5→7 for all3
        real upstream Profiles, not only factory+validator loops.
        """
        from tests.test_survey_evidence_v2 import SurveyEvidenceV2Tests
        helper = SurveyEvidenceV2Tests()
        for research_profile, init in (("WEEKLY", _init_weekly_through_factory),
                                       ("RETROSPECTIVE_PERIOD", _init_retro_through_factory)):
            with self.subTest(profile=research_profile):
                temp, root, cfg = _sandbox_copy()
                self.addCleanup(temp.cleanup)
                profile_path, state_path = init(root, cfg)
                head = core.repository_commit_sha(root)
                profile = core.load_json(profile_path)
                issue_id = profile["issue_id"]
                keep_rec = _full_discovery_record(issue_id, "keep-source", "paper", ["O-NEW"], [], "BASE", 0)
                discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
                screening.write_jsonl(discovery_path, [keep_rec])
                package_path = screening.prepare_package(root, state_path, discovery_path,
                                                         root / "sources" / issue_id / "screening" / "v2" / "package", head)
                package = core.load_json(package_path)
                results_dir = package_path.parent / "results"
                results_dir.mkdir(parents=True)
                for batch in package["input"]["batches"]:
                    batch_rows = screening.read_jsonl(package_path.parent / batch["path"])
                    result = {
                        "schema_version": "2.0-rc1", "issue_id": issue_id, "batch_id": batch["batch_id"],
                        "basis": screening.expected_result_basis(root, package_path, package, batch),
                        "decisions": [{"discovery_id": row["discovery_id"], "decision": "KEEP",
                                       "reason": "explicit", "scope_tags": ["lineage"], "duplicate_group": None,
                                       "verification_targets": ["subject identity"], "confidence": "high"} for row in batch_rows],
                    }
                    core.write_json(results_dir / f"{batch['batch_id']}.json", result)
                screening_acceptance = screening.accept_results(root, package_path, results_dir,
                                                                root / "sources" / issue_id / "screening" / "v2" / "runs", head)
                package_path2 = evidence.prepare_evidence_package(root, state_path, discovery_path, screening_acceptance,
                                                                  root / "sources" / issue_id / "evidence" / "v2" / "package", head)
                package2 = core.load_json(package_path2)
                results2 = package_path2.parent / "results"
                results2.mkdir(parents=True)
                for meta in package2["tasks"]:
                    card = helper.card_for_task(root, package_path2, meta)
                    core.write_json(results2 / Path(meta["path"]).name, card)
                evidence_acceptance = evidence.accept_evidence_results(root, package_path2, results2,
                                                                       root / "sources" / issue_id / "evidence" / "v2" / "runs", head)
                views_dir = root / "views-input"
                views_dir.mkdir(parents=True, exist_ok=True)
                for row in core.load_json(evidence_acceptance)["results"]:
                    if research_profile == "WEEKLY":
                        annotations = {"why_this_issue": "material within window", "window_relation": "MAIN_EVENT", "carry_over": False}
                    else:
                        annotations = {"period_role": "chronology", "chronology_relevance": True}
                    view = {"schema_version": "2.0-rc1", "issue_id": profile["issue_id"],
                            "research_profile": research_profile, "evidence_task_id": row["evidence_task_id"],
                            "evidence_sha256": row["sha256"], "materiality": {"status": "MATERIAL", "rationale": "explicit"},
                            "scope_dimensions": list(profile["research_scope"]["scope_dimensions"][:1]),
                            "profile_annotations": annotations}
                    core.write_json(views_dir / evidence.view_filename(row["evidence_task_id"]), view)
                views_acceptance = evidence.accept_edition_views(root, profile_path, evidence_acceptance, views_dir,
                                                                 root / "views-accepted", head)
                ledger = evidence.build_materiality_ledger(root, profile_path, discovery_path, screening_acceptance,
                                                           evidence_acceptance, views_acceptance, head)
                ledger_path = root / "materiality.json"
                evidence.write_materiality_ledger(ledger_path, ledger)
                effective = screening.read_jsonl(discovery_path)
                initial_ids = [r["obligation_id"] for r in profile["research_scope"]["initial_obligations"]]
                dimension = profile["research_scope"]["scope_dimensions"][0]
                input_value = {
                    "obligations": [{"obligation_id": oid, "status": "SATISFIED", "rationale": "disposes"} for oid in initial_ids] + [
                        {"obligation_id": "O-NEW", "status": "SATISFIED", "rationale": "new semantics",
                         "dimension": dimension, "description": "operator meaning"}],
                    "residual_limitations": [], "closure": None,
                }
                runner._validate_completeness_input(input_value, profile, discovery_records=effective, root_discovery_records=effective)
                built = runner._build_completeness(root, profile, profile_path, effective, ledger_path, ledger, input_value)
                onew = next(r for r in built["obligations"] if r["obligation_id"] == "O-NEW")
                self.assertEqual(onew["discovery_ids"], ["keep-source"])
                self.assertEqual(len(onew["evidence_task_ids"]), 1)
                self.assertIsNone(built["closure"])
                self.assertEqual(evidence.validate_completeness(built, root, profile_path, discovery_path, screening_acceptance,
                                                                evidence_acceptance, views_acceptance, ledger_path, head), [])
                # Selection refs exist and are selection-consumable (ledger + completeness valid).
                self.assertTrue(ledger_path.is_file())


class ProfileParityTests(unittest.TestCase):
    def test_15_all_three_profiles_upstream_with_real_factories(self) -> None:
        """Operation-level validator with real factories (no relabel, no hand-built profiles)."""
        for research_profile, init in (("WEEKLY", _init_weekly_through_factory),
                                       ("THEMATIC", _init_thematic_through_factory),
                                       ("RETROSPECTIVE_PERIOD", _init_retro_through_factory)):
            with self.subTest(profile=research_profile):
                temp, root, cfg = _sandbox_copy()
                self.addCleanup(temp.cleanup)
                profile_path, _ = init(root, cfg)
                profile = core.load_json(profile_path)
                self.assertEqual(profile["research_profile"], research_profile)
                # Real initial IDs/dimensions from the factory, not hand-built.
                initial_ids = [row["obligation_id"] for row in profile["research_scope"]["initial_obligations"]]
                self.assertTrue(initial_ids)
                r = [_full_discovery_record(profile["issue_id"], "R-1", "paper", [], [], "BASE", 0)]
                e = [_full_discovery_record(profile["issue_id"], "R-1", "paper", [], [], "BASE", 0)]
                closure = {"targeted_gap_fill_completed": True, "limitations": [], "status": "COMPLETE"} if research_profile == "THEMATIC" else None
                value = {"obligations": [{"obligation_id": oid, "status": "SATISFIED", "rationale": "disposed"} for oid in initial_ids],
                         "residual_limitations": [], "closure": closure}
                out = runner._validate_completeness_input(value, profile, discovery_records=e, root_discovery_records=r)
                self.assertEqual({row["obligation_id"] for row in out["obligations"]}, set(initial_ids))

    def test_16_direct_and_agent_first_real_builder_parity_closure_first(self) -> None:
        """Delegation unit probe (NOT real public parity): real builder via adapter.

        No fake original, no source grep. Direct builder owns the closure-first
        residual union; the adapter helper is idempotent on real output.
        Thin delegation (adapter.main -> runner.main) is verified behaviorally
        with a mock, not by grepping source. Real public main/API parity is
        covered separately by test_16c with equivalent cloned fixtures.
        """
        temp, root, cfg = _sandbox_copy()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = _init_thematic_through_factory(root, cfg)
        head = core.repository_commit_sha(root)
        issue_id = core.load_json(state_path)["issue_id"]
        rec = _full_discovery_record(issue_id, "target-source", "paper", [], [], "BASE", 0)
        discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path, [rec])
        package_path = screening.prepare_package(root, state_path, discovery_path,
                                                 root / "sources" / issue_id / "screening" / "v2" / "package", head)
        package = core.load_json(package_path)
        results_dir = package_path.parent / "results"
        results_dir.mkdir(parents=True)
        for batch in package["input"]["batches"]:
            batch_rows = screening.read_jsonl(package_path.parent / batch["path"])
            result = {
                "schema_version": "2.0-rc1", "issue_id": issue_id, "batch_id": batch["batch_id"],
                "basis": screening.expected_result_basis(root, package_path, package, batch),
                "decisions": [{"discovery_id": row["discovery_id"], "decision": "KEEP",
                               "reason": "explicit", "scope_tags": ["lineage"], "duplicate_group": None,
                               "verification_targets": ["subject identity"], "confidence": "high"} for row in batch_rows],
            }
            core.write_json(results_dir / f"{batch['batch_id']}.json", result)
        screening_acceptance = screening.accept_results(root, package_path, results_dir,
                                                        root / "sources" / issue_id / "screening" / "v2" / "runs", head)
        from tests.test_survey_evidence_v2 import SurveyEvidenceV2Tests
        helper = SurveyEvidenceV2Tests()
        package_path2 = evidence.prepare_evidence_package(root, state_path, discovery_path, screening_acceptance,
                                                          root / "sources" / issue_id / "evidence" / "v2" / "package", head)
        package2 = core.load_json(package_path2)
        results2 = package_path2.parent / "results"
        results2.mkdir(parents=True)
        for meta in package2["tasks"]:
            card = helper.card_for_task(root, package_path2, meta)
            core.write_json(results2 / Path(meta["path"]).name, card)
        evidence_acceptance = evidence.accept_evidence_results(root, package_path2, results2,
                                                               root / "sources" / issue_id / "evidence" / "v2" / "runs", head)
        profile = core.load_json(profile_path)
        views_dir = root / "views-input"
        views_dir.mkdir(parents=True, exist_ok=True)
        for row in core.load_json(evidence_acceptance)["results"]:
            view = {"schema_version": "2.0-rc1", "issue_id": profile["issue_id"], "research_profile": "THEMATIC",
                    "evidence_task_id": row["evidence_task_id"], "evidence_sha256": row["sha256"],
                    "materiality": {"status": "MATERIAL", "rationale": "explicit"},
                    "scope_dimensions": list(profile["research_scope"]["scope_dimensions"][:1]),
                    "profile_annotations": {"lineage_role": "CORE", "branch_ids": ["main"], "transition_ids": [],
                                            "inheritance_note": "directly relevant", "historical_attribution_caveat": None}}
            core.write_json(views_dir / evidence.view_filename(row["evidence_task_id"]), view)
        views_acceptance = evidence.accept_edition_views(root, profile_path, evidence_acceptance, views_dir,
                                                         root / "views-accepted", head)
        ledger = evidence.build_materiality_ledger(root, profile_path, discovery_path, screening_acceptance,
                                                   evidence_acceptance, views_acceptance, head)
        ledger_path = root / "materiality.json"
        evidence.write_materiality_ledger(ledger_path, ledger)
        effective = screening.read_jsonl(discovery_path)
        initial_id = profile["research_scope"]["initial_obligations"][0]["obligation_id"]
        input_value = {
            "obligations": [{"obligation_id": initial_id, "status": "SATISFIED", "rationale": "parity fixture"}],
            "residual_limitations": ["residual-B", "residual-A"],
            "closure": {"targeted_gap_fill_completed": True, "limitations": ["residual-A"], "status": "LIMITED"},
        }
        direct = runner._build_completeness(root, profile, profile_path, effective, ledger_path, ledger, copy.deepcopy(input_value))
        # Real builder through the public adapter helper (not a fake).
        via_adapter = adapter.completeness_with_preserved_residual_limitations(
            runner._build_completeness, root, profile, profile_path, effective, ledger_path, ledger, copy.deepcopy(input_value))
        self.assertEqual(via_adapter, direct)
        self.assertEqual(direct["closure"]["limitations"], ["residual-A", "residual-B"])
        # Thin delegation, verified behaviorally: adapter.main calls runner.main once.
        with mock.patch.object(runner, "main", return_value=0) as mocked:
            rc = adapter.main()
            self.assertEqual(rc, 0)
            mocked.assert_called_once_with()
        # No monkey-patch residue: adapter import must not have replaced runner helpers.
        self.assertTrue(callable(runner._build_completeness))

    def test_16b_required_keyword_only_discovery_records(self) -> None:
        """API census (behavioral): R/E inputs are required keyword-only, no E-as-R default."""
        import inspect
        for fn in (runner._validate_completeness_input, runner.validate_interactive_input):
            sig = inspect.signature(fn)
            for name in ("discovery_records", "root_discovery_records"):
                self.assertIn(name, sig.parameters)
                self.assertEqual(sig.parameters[name].kind, inspect.Parameter.KEYWORD_ONLY)
                self.assertEqual(sig.parameters[name].default, inspect.Parameter.empty)
        # Missing keywords refuse (TypeError), not silent fallback.
        profile = {"issue_id": "2026-W33", "research_profile": "WEEKLY",
                   "research_scope": {"scope_dimensions": ["scope"], "initial_obligations": [{"obligation_id": "P-1"}]}}
        with self.assertRaises(TypeError):
            runner._validate_completeness_input({"obligations": [], "residual_limitations": [], "closure": None}, profile)  # type: ignore[call-arg]

    def test_16c_real_public_parity_direct_run_vs_agent_main_cloned_fixtures(self) -> None:
        """Real public parity: direct runner.run vs agent-first main on cloned fixtures.

        THEMATIC with named O-NEW (5-field input → 7-field accepted obligations).
        Two independent dirs cloned via copytree including .git (same HEAD, same
        bytes). Direct uses public runner.run API; agent-first uses real public
        adapter.main CLI (mocked sys.argv only for CLI harness, no runtime mock).
        Exact outputs/limitations compare (closure-first residual order,
        7-field discovery_ids/task_ids, Selection refs). No mocked main return.
        """
        import io
        # Build base fixture once (THEMATIC, single KEEP declaring O-NEW).
        temp_base, root_base, cfg_base = _sandbox_copy()
        self.addCleanup(temp_base.cleanup)
        profile_path_base, state_path_base = _init_thematic_through_factory(root_base, cfg_base)
        head_base = core.repository_commit_sha(root_base)
        profile_base = core.load_json(profile_path_base)
        issue_id = profile_base["issue_id"]
        keep_rec = _full_discovery_record(issue_id, "target-source", "paper", ["O-NEW"], [], "BASE", 0)
        discovery_path_base = root_base / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path_base, [keep_rec])
        package_path = screening.prepare_package(root_base, state_path_base, discovery_path_base,
                                                 root_base / "sources" / issue_id / "screening" / "v2" / "package", head_base)
        package = core.load_json(package_path)
        results_dir = package_path.parent / "results"
        results_dir.mkdir(parents=True)
        for batch in package["input"]["batches"]:
            batch_rows = screening.read_jsonl(package_path.parent / batch["path"])
            result = {
                "schema_version": "2.0-rc1", "issue_id": issue_id, "batch_id": batch["batch_id"],
                "basis": screening.expected_result_basis(root_base, package_path, package, batch),
                "decisions": [{"discovery_id": r["discovery_id"], "decision": "KEEP",
                               "reason": "explicit parity", "scope_tags": ["lineage"], "duplicate_group": None,
                               "verification_targets": ["subject identity"], "confidence": "high"} for r in batch_rows],
            }
            core.write_json(results_dir / f"{batch['batch_id']}.json", result)
        screening_acceptance = screening.accept_results(root_base, package_path, results_dir,
                                                        root_base / "sources" / issue_id / "screening" / "v2" / "runs", head_base)
        # Stage Checkpoints for CANDIDATES_NORMALIZED (agent-valid, strict facade).
        marker = _ensure_x_and_marker(root_base, cfg_base, profile_path_base, discovery_path_base, issue_id)
        dcp_path, _ = _build_dcp_chain(root_base, cfg_base, profile_path_base, state_path_base, marker, issue_id, head_base)
        _advance_to_discovery_collected(root_base, cfg_base, state_path_base, head_base, dcp_path)
        scp_path, _ = _build_scp_chain(root_base, cfg_base, profile_path_base, state_path_base, screening_acceptance, issue_id, head_base)
        _advance_to_candidates_normalized(root_base, cfg_base, state_path_base, head_base, dcp_path, scp_path)
        # Interactive input with named5 (initial 3-field + O-NEW 5-field, residual).
        initial_ids = [r["obligation_id"] for r in profile_base["research_scope"]["initial_obligations"]]
        dimension = profile_base["research_scope"]["scope_dimensions"][0]
        input_doc = {
            "schema_version": "2.0-rc1", "issue_id": issue_id,
            "runner": {"provider": "SYNTHETIC_FIXTURE_PROVIDER", "model": "SYNTHETIC_FIXTURE_MODEL",
                       "invocation": "SYNTHETIC_FIXTURE_INVOCATION_PARITY", "generated_at": "2026-08-22T02:10:00+09:00"},
            "records": [{
                "discovery_id": "target-source", "status": "VERIFIED",
                "entity": {"entity_id": "target", "canonical_name": "Target Model", "entity_type": "MODEL",
                           "organization": "Example", "canonical_url": "https://example.invalid/target-source"},
                "artifact_type": "MODEL",
                "claims": [{"text": "Target introduces the tested method.", "evidence_class": "AUTHOR_CLAIM", "context": None}],
                "limitations": [], "verification": [{"target": "subject identity", "status": "VERIFIED", "finding": "distinct"}],
                "materiality": "MATERIAL", "materiality_rationale": "explicit parity",
                "scope_dimensions": list(profile_base["research_scope"]["scope_dimensions"][:1]),
                "lineage_role": "CORE", "branch_ids": ["main"], "transition_ids": [],
                "inheritance_note": None, "historical_attribution_caveat": None,
            }],
            "completeness": {
                "obligations": [{"obligation_id": oid, "status": "SATISFIED", "rationale": "disposes"} for oid in initial_ids] + [
                    {"obligation_id": "O-NEW", "status": "LIMITATION", "rationale": "new semantics",
                     "dimension": dimension, "description": "operator meaning"}],
                "residual_limitations": ["residual-B", "residual-A"],
                "closure": {"targeted_gap_fill_completed": True, "limitations": ["residual-A"], "status": "LIMITED"},
            },
        }
        input_path_base = root_base / "parity-input.json"
        core.write_json(input_path_base, input_doc)
        # Clone to two independent dirs (including .git for same HEAD).
        temp_a = tempfile.TemporaryDirectory()
        self.addCleanup(temp_a.cleanup)
        root_a = Path(temp_a.name)
        shutil.copytree(root_base, root_a, dirs_exist_ok=True, symlinks=False)
        temp_b = tempfile.TemporaryDirectory()
        self.addCleanup(temp_b.cleanup)
        root_b = Path(temp_b.name)
        shutil.copytree(root_base, root_b, dirs_exist_ok=True, symlinks=False)
        # Re-resolve profile/state/input paths in each clone (same relative layout).
        profile_rel = str(profile_path_base.relative_to(root_base))
        state_rel = str(state_path_base.relative_to(root_base))
        input_rel = str(input_path_base.relative_to(root_base))
        # Direct public API (no mock).
        with agent_tool.current_stage_basis_override():
            out_a = runner.run(root_a, root_a / state_rel, root_a / input_rel)
        # Agent-first real public main (CLI harness only, no runtime mock).
        import sys as _sys
        argv_b = ["prog", "--repo-root", str(root_b), "--state", state_rel, "--input", input_rel]
        buf = io.StringIO()
        with mock.patch.object(_sys, "argv", argv_b):
            with mock.patch.object(_sys, "stdout", buf):
                with agent_tool.current_stage_basis_override():
                    rc_b = adapter.main()
        self.assertEqual(rc_b, 0)
        out_b = json.loads(buf.getvalue())
        # Exact outputs compare (relative paths, counts, statuses).
        self.assertEqual(out_a["evidence_result_count"], out_b["evidence_result_count"])
        self.assertEqual(out_a["completeness_status"], out_b["completeness_status"])
        self.assertEqual(out_a["evidence_acceptance"], out_b["evidence_acceptance"])
        self.assertEqual(out_a["edition_views_acceptance"], out_b["edition_views_acceptance"])
        self.assertEqual(out_a["materiality_ledger"], out_b["materiality_ledger"])
        self.assertEqual(out_a["profile_completeness"], out_b["profile_completeness"])
        # Exact limitations compare (closure-first residual order) + named5→7.
        comp_a = core.load_json(root_a / out_a["profile_completeness"])
        comp_b = core.load_json(root_b / out_b["profile_completeness"])
        self.assertEqual(comp_a["closure"]["limitations"], ["residual-A", "residual-B"])
        self.assertEqual(comp_b["closure"]["limitations"], ["residual-A", "residual-B"])
        self.assertEqual(comp_a, comp_b)
        onew_a = next(r for r in comp_a["obligations"] if r["obligation_id"] == "O-NEW")
        self.assertEqual(onew_a["discovery_ids"], ["target-source"])
        self.assertEqual(len(onew_a["evidence_task_ids"]), 1)
        # Selection consumption: ledger + completeness refs exist and validate.
        for _root, _out in ((root_a, out_a), (root_b, out_b)):
            _prof = core.load_json(_root / profile_rel)
            _led = core.load_json(_root / _out["materiality_ledger"])
            _comp = core.load_json(_root / _out["profile_completeness"])
            self.assertEqual(_comp["issue_id"], _prof["issue_id"])
            self.assertTrue(any(r["discovery_id"] == "target-source" for r in _led["rows"]))


class HistoryVersusNewOperationTests(unittest.TestCase):
    def test_17_healthy_history_readback_vs_new_refusal_for_shared_oid_loss(self) -> None:
        """Behavioral separation: same lossy graph passes historical, refuses new.

        No source-text assertions. Historical expansion checks child-subset and
        parent closure; the new gate additionally requires every (parent,OID)
        carrier. Uses a real temp repo with real Raw bytes for the historical
        validator's file checks.
        """
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        (root / "raw").mkdir(parents=True)
        (root / "raw" / "basis.json").write_bytes(b'{"synthetic": "history basis"}\n')
        issue_id = "2026-W33"

        def rec(did: str, oids: list[str], parents: list[str], origin: str) -> dict:
            return {
                "schema_version": "2.0-rc1", "issue_id": issue_id, "discovery_id": did,
                "provenance": {"origin": origin, "research_pass": 1 if parents else 0,
                               "parent_refs": list(parents), "obligation_ids": list(oids),
                               "reason": f"synthetic history fixture {did}"},
                "source": {"source_type": "paper", "collector_id": "test-collector", "collector_run_id": "run-001",
                           "observed_at": "2026-08-22T02:00:00+09:00", "title": did,
                           "locator": "https://example.invalid/shared",
                           "raw_paths": ["raw/basis.json"], "published_at": "2025-01-01T00:00:00Z",
                           "summary_text": "shared identity", "metadata": {}},
            }

        # Two roots share O-1 with identical source identity; derived covers both
        # roots (accounted) with subset obligations, but (R-2,O-1) has no carrier
        # (C-2 declares empty). Historical child-subset passes; new per-parent fails.
        roots = [rec("R-1", ["O-1"], [], "BASE"), rec("R-2", ["O-1"], [], "BASE")]
        derived_loss = [rec("C-1", ["O-1"], ["R-1"], "REFERENCE_EXPANSION"),
                        rec("C-2", [], ["R-2"], "REFERENCE_EXPANSION")]
        out = screening.validate_discovery_expansion(root, roots, derived_loss, issue_id)
        self.assertEqual(sorted(out["accounted_root_ids"]), ["R-1", "R-2"])
        with self.assertRaisesRegex(ValueError, "DECLARATION_LOSS"):
            screening.check_new_operation_admission(roots, derived_loss)
        with self.assertRaisesRegex(ValueError, "DECLARATION_LOSS"):
            evidence._preflight_new_evidence_admission(roots, derived_loss)
        # Healthy many-to-many passes both.
        derived_ok = [rec("C-1", ["O-1"], ["R-1"], "REFERENCE_EXPANSION"),
                      rec("C-2", ["O-1"], ["R-2"], "REFERENCE_EXPANSION")]
        out_ok = screening.validate_discovery_expansion(root, roots, derived_ok, issue_id)
        self.assertEqual(sorted(out_ok["accounted_root_ids"]), ["R-1", "R-2"])
        screening.check_new_operation_admission(roots, derived_ok)


class PrepackageBindingTests(unittest.TestCase):
    def _thematic_git_sandbox(self, identity: str):
        # Sandbox already carries a real committed HEAD; init already uses that
        # HEAD before initialize (no repin). Identity param retained for
        # readability; per-fixture HEAD comes from the sandbox commit.
        del identity
        temp, root, cfg = _sandbox_copy()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = _init_thematic_through_factory(root, cfg)
        head = core.repository_commit_sha(root)
        return temp, root, cfg, profile_path, state_path, head

    def test_18_initial_direct_preserved_no_marker(self) -> None:
        """Initial DIRECT (NO_MARKER): no marker, ISSUE_INITIALIZED, unclaimed."""
        temp, root, cfg, profile_path, state_path, head = self._thematic_git_sandbox("ordinary-prepackage-direct")
        issue_id = core.load_json(state_path)["issue_id"]
        rec = _full_discovery_record(issue_id, "target-source", "paper", [], [], "BASE", 0)
        discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path, [rec])
        before_inv = _snapshot_tree(root)
        before_hash = _hash_tree_files(root)
        ctx = screening.resolve_prepackage_root_effective(root, state_path, discovery_path, None)
        self.assertEqual(ctx["authorityKind"], "NO_MARKER")
        self.assertEqual(ctx["basisMode"], "DIRECT")
        self.assertEqual(ctx["root_records"], ctx["records"])
        _assert_no_write(self, root, before_inv, before_hash)

    def test_19_claimed_but_marker_missing_refuses_no_direct_fallback(self) -> None:
        """Stage-claimed lifecycle with absent marker refuses (no DIRECT fallback).

        State is a fully valid DISCOVERY_COLLECTED State (real DCP record bytes
        for provenance, correct checkpoints/history/next_action via the real
        controller). The canonical marker is then deleted; the resolver must
        refuse with marker-missing, not fall back to DIRECT.
        """
        temp, root, cfg, profile_path, state_path, head = self._thematic_git_sandbox("ordinary-prepackage-missing")
        issue_id = core.load_json(state_path)["issue_id"]
        rec = _full_discovery_record(issue_id, "target-source", "paper", [], [], "BASE", 0)
        discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path, [rec])
        marker = _ensure_x_and_marker(root, cfg, profile_path, discovery_path, issue_id)
        # FOREIGN-binding DCP so the record stays valid after the canonical
        # marker is deleted (FOREIGN file still exists). State stays strict-valid;
        # the resolver must refuse marker-missing without DIRECT fallback.
        foreign = marker.parent / "foreign-accepted.json"
        foreign.write_bytes(marker.read_bytes())
        record_path, _ = _build_dcp_chain(root, cfg, profile_path, state_path, foreign, issue_id, head)
        _advance_to_discovery_collected(root, cfg, state_path, head, record_path)
        # Delete only the canonical marker; FOREIGN + DCP record stay for State validity.
        marker.unlink()
        before_inv = _snapshot_tree(root)
        before_hash = _hash_tree_files(root)
        # Strict Stage facade: DISCOVERY_COLLECTED Stage Checkpoint States use
        # the actual operational override (strict agent validator), not bare
        # production attestation validation. Bare DIRECT remains for initial.
        with agent_tool.current_stage_basis_override():
            with self.assertRaisesRegex(ValueError, "marker is missing|claimed accepted"):
                screening.resolve_prepackage_root_effective(root, state_path, discovery_path, None)
        _assert_no_write(self, root, before_inv, before_hash)

    def test_20_initial_valid_marker_pending_and_mismatched_state_claim(self) -> None:
        """Initial valid-marker pending (CANONICAL_MARKER) vs mismatched State DCP claim.

        Healthy: valid marker + ISSUE_INITIALIZED/no claim => CANONICAL_MARKER.
        Mismatched: same valid marker + State DCP claim binding a FOREIGN
        acceptance file => refuses (no marker-only pass). This is the Astra #1
        case: present marker alone never establishes a claimed binding.
        """
        temp, root, cfg, profile_path, state_path, head = self._thematic_git_sandbox("ordinary-prepackage-marker")
        issue_id = core.load_json(state_path)["issue_id"]
        rec = _full_discovery_record(issue_id, "target-source", "paper", [], [], "BASE", 0)
        discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path, [rec])
        marker = _ensure_x_and_marker(root, cfg, profile_path, discovery_path, issue_id)
        # Healthy pending: no State claim + valid marker.
        ctx = screening.resolve_prepackage_root_effective(root, state_path, discovery_path, None)
        self.assertEqual(ctx["authorityKind"], "CANONICAL_MARKER")
        # Mismatched: foreign acceptance file + canonical DCP record binding
        # FOREIGN (not the canonical marker). State claims the canonical record
        # path (valid State), but the DCP artifact does not bind the canonical
        # marker, so the resolver must refuse.
        foreign = marker.parent / "foreign-accepted.json"
        foreign.write_bytes(marker.read_bytes())
        foreign_record_path, _ = _build_dcp_chain(root, cfg, profile_path, state_path, foreign, issue_id, head)
        _advance_to_discovery_collected(root, cfg, state_path, head, foreign_record_path)
        before_inv = _snapshot_tree(root)
        before_hash = _hash_tree_files(root)
        # Strict Stage facade for the claimed branch (healthy pending above stays bare).
        with agent_tool.current_stage_basis_override():
            with self.assertRaisesRegex(ValueError, "does not bind the canonical marker"):
                screening.resolve_prepackage_root_effective(root, state_path, discovery_path, None)
        _assert_no_write(self, root, before_inv, before_hash)

    def test_20b_healthy_stage_claimed_and_producer_report_negatives(self) -> None:
        """Healthy STAGE_CLAIMED binds the State-named DCP; producer/report tampering refuses.

        Validates the actual LEGACY DCP producer (config stage_plan) and
        record-owned report roles without any new unselected policy.
        """
        temp, root, cfg, profile_path, state_path, head = self._thematic_git_sandbox("ordinary-prepackage-claimed")
        issue_id = core.load_json(state_path)["issue_id"]
        rec = _full_discovery_record(issue_id, "target-source", "paper", [], [], "BASE", 0)
        discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path, [rec])
        marker = _ensure_x_and_marker(root, cfg, profile_path, discovery_path, issue_id)
        record_path, _ = _build_dcp_chain(root, cfg, profile_path, state_path, marker, issue_id, head)
        _advance_to_discovery_collected(root, cfg, state_path, head, record_path)
        # Strict Stage facade for all STAGE_CLAIMED branches (healthy + targeted
        # mismatches). Healthy control must pass before targeted mismatches count.
        with agent_tool.current_stage_basis_override():
            ctx = screening.resolve_prepackage_root_effective(root, state_path, discovery_path, None)
        self.assertEqual(ctx["authorityKind"], "STAGE_CLAIMED")
        # B3 extra-row positive: DCP with discovery-acceptance + one extra valid
        # NamedRef (all files rehashed, report equality preserved) must still
        # bind STAGE_CLAIMED (exactly-one-role, not exactly-one-total).
        healthy_record_bytes = record_path.read_bytes()
        healthy_report_path = root / "sources" / issue_id / "checkpoint-discovery-report.json"
        healthy_report_bytes = healthy_report_path.read_bytes()
        note_path = root / "sources" / issue_id / "provenance-note.txt"
        note_path.write_bytes(b"synthetic provenance note for B3 extra-row\n")
        record_two = core.load_json(record_path)
        report_two = core.load_json(healthy_report_path)
        extra_ref = {"name": "provenance-note", "path": str(note_path.relative_to(root)), "sha256": _sha_file(note_path)}
        record_two["artifacts"] = record_two["artifacts"] + [extra_ref]
        report_two["artifacts"] = report_two["artifacts"] + [extra_ref]
        # Rehash review result (report changed) and keep State valid.
        _write(healthy_report_path, report_two)
        record_two["reviews"][0]["result"] = {"path": str(healthy_report_path.relative_to(root)), "sha256": _sha_file(healthy_report_path)}
        _write(record_path, record_two)
        state_two = core.load_json(state_path)
        state_two["checkpoint_provenance"]["discovery"] = {"path": str(record_path.relative_to(root)), "sha256": _sha_file(record_path)}
        core.write_json(state_path, state_two)
        with agent_tool.current_stage_basis_override():
            ctx_two = screening.resolve_prepackage_root_effective(root, state_path, discovery_path, None)
        self.assertEqual(ctx_two["authorityKind"], "STAGE_CLAIMED")
        # Restore healthy single-artifact record, then tamper the report contract
        # while keeping State valid (record review SHA + State SHA updated so the
        # failure is contract mismatch, not SHA drift or State preemption).
        record_path.write_bytes(healthy_record_bytes)
        healthy_report_path.write_bytes(healthy_report_bytes)
        report_path = root / "sources" / issue_id / "checkpoint-discovery-report.json"
        report = core.load_json(report_path)
        report_bad = copy.deepcopy(report)
        report_bad["contract"] = {"pipeline_contract_version": "tampered"}
        _write(report_path, report_bad)
        # Keep State valid: rebind record review SHA to the tampered report and
        # State SHA to the updated record, so the refusal is contract mismatch.
        record_fix = core.load_json(record_path)
        record_fix["reviews"][0]["result"] = {"path": str(report_path.relative_to(root)), "sha256": _sha_file(report_path)}
        _write(record_path, record_fix)
        state_fix = core.load_json(state_path)
        state_fix["checkpoint_provenance"]["discovery"] = {"path": str(record_path.relative_to(root)), "sha256": _sha_file(record_path)}
        core.write_json(state_path, state_fix)
        with agent_tool.current_stage_basis_override():
            with self.assertRaisesRegex(ValueError, "contract"):
                screening.resolve_prepackage_root_effective(root, state_path, discovery_path, None)

    def test_21_symlink_nonregular_and_unreadable_markers_refuse(self) -> None:
        """Symlink, nonregular (directory) and unreadable markers refuse with no-write.

        Unreadable uses a controlled IO fault mock (PermissionError on the marker
        open only), proving fail-closed IO handling, not authority bypass.
        """
        # Symlink.
        temp, root, cfg, profile_path, state_path, head = self._thematic_git_sandbox("ordinary-prepackage-symlink")
        issue_id = core.load_json(state_path)["issue_id"]
        rec = _full_discovery_record(issue_id, "target-source", "paper", [], [], "BASE", 0)
        discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path, [rec])
        marker = _ensure_x_and_marker(root, cfg, profile_path, discovery_path, issue_id)
        real = marker.parent / "real.json"
        real.write_bytes(marker.read_bytes())
        marker.unlink()
        marker.symlink_to(real)
        before_inv = _snapshot_tree(root)
        before_hash = _hash_tree_files(root)
        with self.assertRaisesRegex(ValueError, "symlink|repository-local|missing or unsafe"):
            screening.resolve_prepackage_root_effective(root, state_path, discovery_path, None)
        _assert_no_write(self, root, before_inv, before_hash)
        temp.cleanup()
        # Nonregular: directory at the marker location.
        temp2, root2, cfg2, profile2, state2, head2 = self._thematic_git_sandbox("ordinary-prepackage-dir")
        issue2 = core.load_json(state2)["issue_id"]
        rec2 = _full_discovery_record(issue2, "target-source", "paper", [], [], "BASE", 0)
        disc2 = root2 / "sources" / issue2 / "discovery" / "discovery.jsonl"
        screening.write_jsonl(disc2, [rec2])
        marker2 = root2 / core.load_json(profile2)["paths"]["source_root"] / "discovery" / "discovery-accepted-v2.json"
        marker2.parent.mkdir(parents=True, exist_ok=True)
        marker2.mkdir(parents=True, exist_ok=True)
        before_inv2 = _snapshot_tree(root2)
        before_hash2 = _hash_tree_files(root2)
        with self.assertRaisesRegex(ValueError, "regular file|missing or unsafe|marker invalid|not a regular"):
            screening.resolve_prepackage_root_effective(root2, state2, disc2, None)
        _assert_no_write(self, root2, before_inv2, before_hash2)
        temp2.cleanup()
        # Unreadable via controlled mock (marker-only PermissionError).
        temp3, root3, cfg3, profile3, state3, head3 = self._thematic_git_sandbox("ordinary-prepackage-unreadable")
        issue3 = core.load_json(state3)["issue_id"]
        rec3 = _full_discovery_record(issue3, "target-source", "paper", [], [], "BASE", 0)
        disc3 = root3 / "sources" / issue3 / "discovery" / "discovery.jsonl"
        screening.write_jsonl(disc3, [rec3])
        marker3 = _ensure_x_and_marker(root3, cfg3, profile3, disc3, issue3)
        real_open = os.open

        def _faulting_open(path, flags, *args, **kwargs):
            try:
                if Path(path) == marker3 or str(path) == str(marker3):
                    raise PermissionError(13, "Permission denied (controlled fixture fault)")
            except PermissionError:
                raise
            except Exception:
                pass
            return real_open(path, flags, *args, **kwargs)

        before_inv3 = _snapshot_tree(root3)
        before_hash3 = _hash_tree_files(root3)
        with mock.patch.object(os, "open", side_effect=_faulting_open):
            with self.assertRaisesRegex(ValueError, "unreadable|missing or unsafe"):
                screening.resolve_prepackage_root_effective(root3, state3, disc3, None)
        _assert_no_write(self, root3, before_inv3, before_hash3)
        temp3.cleanup()


class DerivedOperationTests(unittest.TestCase):
    def _derived_sandbox(self, identity: str):
        temp, root, cfg = _sandbox_copy()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = _init_thematic_through_factory(root, cfg)
        head = core.repository_commit_sha(root)
        return temp, root, cfg, profile_path, state_path, head

    def _root_records_shared_oid(self, issue_id: str) -> list[dict]:
        # Two BASE roots sharing O-SHARED, same source identity + Rawunion.
        # Same locator for both => identical source tuple (type/collector/run/locator).
        recs = []
        for did in ("R-1", "R-2"):
            r = _full_discovery_record(issue_id, did, "paper", ["O-SHARED"], [], "BASE", 0)
            r["source"] = dict(r["source"], locator="https://example.invalid/shared")
            recs.append(r)
        return recs

    def _derived_records(self, issue_id: str, lossy: bool = False) -> list[dict]:
        # Distinct E children with real parent_refs, same sourceidentity/Rawunion.
        # Healthy: both carry O-SHARED (many-to-many). Lossy: C-2 empty => (R-2,O-SHARED) uncovered,
        # but still valid old expansion (empty subset, accounted roots, same Raw/header).
        recs = []
        for did, parent in (("C-1", "R-1"), ("C-2", "R-2")):
            oids = [] if (lossy and did == "C-2") else ["O-SHARED"]
            c = _full_discovery_record(issue_id, did, "paper", oids, [parent], "REFERENCE_EXPANSION", 1)
            c["source"] = dict(c["source"], locator="https://example.invalid/shared")
            recs.append(c)
        return recs

    def test_23_healthy_derived_many_to_many_named5_to_7_with_selection(self) -> None:
        """Genuine DERIVED R!=E public operation (THEMATIC, shared OID, many-to-many).

        Root BASE R1/R2 (shared O-SHARED) + distinct E children C-1/C-2 with real
        parent_refs, same sourceidentity/Rawunion, root acceptance (Discovery
        acceptance, never reaccept E as root) + E screening package/acceptance,
        true R/E from real resolver (prepackage + effective-basis, R!=E),
        ordinary named5 (O-SHARED 5-field + initial 3-field) → derived7 with
        effective-derived DIDs + Ledger tasks, full validators, actual Selection
        consumption via exact `derive_candidate_matrix` + `validate_selection`
        (not path.exists). Healthy many-to-many passes.
        """
        from tests.test_survey_evidence_v2 import SurveyEvidenceV2Tests
        helper = SurveyEvidenceV2Tests()
        temp, root, cfg, profile_path, state_path, head = self._derived_sandbox("ordinary-derived-healthy")
        profile = core.load_json(profile_path)
        issue_id = profile["issue_id"]
        # Real Raw file for _normalize_record + expansion Raw checks (same Rawunion).
        (root / "raw").mkdir(parents=True, exist_ok=True)
        (root / "raw" / "source.json").write_bytes(b'{"synthetic": "ordinary derived raw"}\n')
        # Root BASE file (never reaccept E as root) + root acceptance (marker).
        root_recs = self._root_records_shared_oid(issue_id)
        root_jsonl = root / "sources" / issue_id / "discovery" / "discovery-root.jsonl"
        root_jsonl.parent.mkdir(parents=True, exist_ok=True)
        screening.write_jsonl(root_jsonl, root_recs)
        marker = _ensure_x_and_marker(root, cfg, profile_path, root_jsonl, issue_id)
        # Effective derived file (supplied, distinct DIDs + real parent_refs).
        eff_recs = self._derived_records(issue_id, lossy=False)
        eff_jsonl = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(eff_jsonl, eff_recs)
        # True context from real resolver (not same JSONL for both).
        pre = screening.resolve_prepackage_root_effective(root, state_path, eff_jsonl, None)
        self.assertEqual(pre["authorityKind"], "CANONICAL_MARKER")
        self.assertEqual(pre["basisMode"], "DERIVED_EXPANSION")
        self.assertEqual(sorted(r["discovery_id"] for r in pre["root_records"]), ["R-1", "R-2"])
        self.assertEqual(sorted(r["discovery_id"] for r in pre["records"]), ["C-1", "C-2"])
        self.assertNotEqual({r["discovery_id"] for r in pre["root_records"]}, {r["discovery_id"] for r in pre["records"]})
        # Same sourceidentity (locator shared) + Rawunion (single file exists).
        self.assertEqual({r["source"]["locator"] for r in pre["root_records"]}, {"https://example.invalid/shared"})
        self.assertEqual({r["source"]["locator"] for r in pre["records"]}, {"https://example.invalid/shared"})
        # U + bindings via real helpers (not caller sets).
        initial_ids = [r["obligation_id"] for r in profile["research_scope"]["initial_obligations"]]
        u = screening.compute_obligation_universe(set(initial_ids), pre["root_records"], pre["records"])
        self.assertEqual(u, set(initial_ids) | {"O-SHARED"})
        # Screening prepare/accept on the derived E (NEW prewrite, history untouched).
        out_dir = root / "sources" / issue_id / "screening" / "v2" / "package"
        package_path = screening.prepare_package(root, state_path, eff_jsonl, out_dir, head)
        package = core.load_json(package_path)
        results_dir = package_path.parent / "results"
        results_dir.mkdir(parents=True)
        for batch in package["input"]["batches"]:
            batch_rows = screening.read_jsonl(package_path.parent / batch["path"])
            result = {
                "schema_version": "2.0-rc1", "issue_id": issue_id, "batch_id": batch["batch_id"],
                "basis": screening.expected_result_basis(root, package_path, package, batch),
                "decisions": [{"discovery_id": r["discovery_id"], "decision": "KEEP",
                               "reason": "explicit derived", "scope_tags": ["lineage"], "duplicate_group": None,
                               "verification_targets": ["subject identity"], "confidence": "high"} for r in batch_rows],
            }
            core.write_json(results_dir / f"{batch['batch_id']}.json", result)
        screening_acceptance = screening.accept_results(root, package_path, results_dir,
                                                        root / "sources" / issue_id / "screening" / "v2" / "runs", head)
        # Effective basis via real resolver (true R/E, not E-as-root).
        eff_basis = screening.resolve_effective_discovery_basis(root, package_path, head)
        self.assertEqual(sorted(r["discovery_id"] for r in eff_basis["root_records"]), ["R-1", "R-2"])
        self.assertEqual(sorted(r["discovery_id"] for r in eff_basis["records"]), ["C-1", "C-2"])
        # Evidence with derived E (preflight uses true R/E, not caller file).
        package_path2 = evidence.prepare_evidence_package(root, state_path, eff_jsonl, screening_acceptance,
                                                          root / "sources" / issue_id / "evidence" / "v2" / "package", head)
        package2 = core.load_json(package_path2)
        self.assertEqual(sorted(m["discovery_ids"][0] for m in package2["tasks"]), ["C-1", "C-2"])
        results2 = package_path2.parent / "results"
        results2.mkdir(parents=True)
        for meta in package2["tasks"]:
            card = helper.card_for_task(root, package_path2, meta)
            core.write_json(results2 / Path(meta["path"]).name, card)
            task = core.load_json(package_path2.parent / meta["path"])
            self.assertEqual(evidence.validate_evidence_card(card, task, meta["sha256"], package2, repo_root=root), [])
        evidence_acceptance = evidence.accept_evidence_results(root, package_path2, results2,
                                                               root / "sources" / issue_id / "evidence" / "v2" / "runs", head)
        # Views / Ledger / Completeness (named5 O-SHARED + initial 3-field → derived7).
        views_dir = root / "views-input"
        views_dir.mkdir(parents=True, exist_ok=True)
        for row in core.load_json(evidence_acceptance)["results"]:
            view = {"schema_version": "2.0-rc1", "issue_id": issue_id, "research_profile": "THEMATIC",
                    "evidence_task_id": row["evidence_task_id"], "evidence_sha256": row["sha256"],
                    "materiality": {"status": "MATERIAL", "rationale": "explicit derived"},
                    "scope_dimensions": list(profile["research_scope"]["scope_dimensions"][:1]),
                    "profile_annotations": {"lineage_role": "CORE", "branch_ids": ["main"], "transition_ids": [],
                                            "inheritance_note": "directly relevant", "historical_attribution_caveat": None}}
            core.write_json(views_dir / evidence.view_filename(row["evidence_task_id"]), view)
        views_acceptance = evidence.accept_edition_views(root, profile_path, evidence_acceptance, views_dir,
                                                         root / "views-accepted", head)
        ledger = evidence.build_materiality_ledger(root, profile_path, eff_jsonl, screening_acceptance,
                                                   evidence_acceptance, views_acceptance, head)
        ledger_path = root / "materiality.json"
        evidence.write_materiality_ledger(ledger_path, ledger)
        dimension = profile["research_scope"]["scope_dimensions"][0]
        input_value = {
            "obligations": [{"obligation_id": oid, "status": "SATISFIED", "rationale": "disposes"} for oid in initial_ids] + [
                {"obligation_id": "O-SHARED", "status": "SATISFIED", "rationale": "new semantics",
                 "dimension": dimension, "description": "operator meaning"}],
            "residual_limitations": [], "closure": {"targeted_gap_fill_completed": True, "limitations": [], "status": "COMPLETE"},
        }
        runner._validate_completeness_input(input_value, profile, discovery_records=eff_basis["records"], root_discovery_records=eff_basis["root_records"])
        built = runner._build_completeness(root, profile, profile_path, eff_basis["records"], ledger_path, ledger, input_value)
        onew = next(r for r in built["obligations"] if r["obligation_id"] == "O-SHARED")
        self.assertEqual(sorted(onew["discovery_ids"]), ["C-1", "C-2"])
        self.assertEqual(len(onew["evidence_task_ids"]), 2)
        self.assertEqual(evidence.validate_completeness(built, root, profile_path, eff_jsonl, screening_acceptance,
                                                        evidence_acceptance, views_acceptance, ledger_path, head), [])
        # Actual Selection consumption via exact existing API (not path.exists).
        # Build completeness file first (Selection needs the file, not just dict).
        completeness_path = root / "profile-completeness.json"
        core.write_json(completeness_path, built)
        matrix = architecture.derive_candidate_matrix(root, profile_path, eff_jsonl, screening_acceptance,
                                                      evidence_acceptance, views_acceptance, ledger_path,
                                                      completeness_path, head)
        matrix_path = root / "candidate-matrix-v2.json"
        architecture.write_candidate_matrix(matrix_path, matrix)
        # Minimal selection binding all matrix rows (exact API, real bytes).
        rows = matrix.get("rows", [])
        self.assertTrue(rows)
        assignments = [{
            "candidate_id": r["candidate_id"], "disposition": "SELECTED", "rationale": "explicit derived selection",
            "architecture_usage": "PRIMARY", "publication_role": f"{profile['publication_profile']}:FIXTURE_ROLE",
            "architecture_role": f"{profile['research_profile']}:FIXTURE_ROLE", "profile_extensions": {},
        } for r in rows]
        selection = {
            "schema_version": "2.0-rc1", "issue_id": issue_id, "research_profile": profile["research_profile"],
            "publication_profile": profile["publication_profile"], "selection_version": "v0.1", "status": "ESTABLISHED",
            "basis": {
                "production_profile_sha256": core.sha256_file(profile_path),
                "candidate_matrix_sha256": core.sha256_file(matrix_path),
                "profile_completeness_sha256": core.sha256_file(completeness_path),
                "materiality_ledger_sha256": core.sha256_file(ledger_path),
            },
            "assignments": assignments,
            "summary": {
                "candidate_count": len(assignments),
                "disposition_counts": {"SELECTED": len(assignments)},
                "selected_count": len(assignments),
            },
        }
        self.assertEqual(architecture.validate_selection(root, selection, profile_path, matrix_path, completeness_path, ledger_path), [])

    def test_24_lossy_derived_shared_oid_refuses_new_prewrite_with_full_inventory(self) -> None:
        """Lossy DERIVED (R-2,O-SHARED) with valid old expansion refuses NEW prewrite.

        Same roots/sourceidentity/Rawunion/headers as healthy, but C-2 declares
        EMPTY (so (R-2,O-SHARED) uncovered). Old `validate_discovery_expansion`
        still passes (empty subset, accounted roots, same Raw file, same headers),
        proving remainingraw/header validity; NEW `prepare_package` refuses
        DECLARATION_LOSS before first write with byte/mode/directory + hash
        inventory (no post-repair equality). Never reaccepts E as root.
        """
        temp, root, cfg = _sandbox_copy()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = _init_thematic_through_factory(root, cfg)
        head = core.repository_commit_sha(root)
        profile = core.load_json(profile_path)
        issue_id = profile["issue_id"]
        (root / "raw").mkdir(parents=True, exist_ok=True)
        (root / "raw" / "source.json").write_bytes(b'{"synthetic": "ordinary derived raw"}\n')
        root_recs = self._root_records_shared_oid(issue_id)
        root_jsonl = root / "sources" / issue_id / "discovery" / "discovery-root.jsonl"
        root_jsonl.parent.mkdir(parents=True, exist_ok=True)
        screening.write_jsonl(root_jsonl, root_recs)
        marker = _ensure_x_and_marker(root, cfg, profile_path, root_jsonl, issue_id)
        lossy_recs = self._derived_records(issue_id, lossy=True)
        eff_jsonl = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(eff_jsonl, lossy_recs)
        # Valid old expansion (historical, no new-policy gate) with real Raw file.
        out = screening.validate_discovery_expansion(root, root_recs, lossy_recs, issue_id)
        self.assertEqual(sorted(out["accounted_root_ids"]), ["R-1", "R-2"])
        # NEW prewrite refuses with full inventory (immediate, not post-repair).
        before_inv = _snapshot_tree(root)
        before_hash = _hash_tree_files(root)
        with self.assertRaisesRegex(ValueError, "DECLARATION_LOSS"):
            screening.prepare_package(root, state_path, eff_jsonl,
                                      root / "sources" / issue_id / "screening" / "v2" / "package", head)
        _assert_no_write(self, root, before_inv, before_hash)


class GuardNoOverwriteIdempotenceTests(unittest.TestCase):
    def test_22_prepare_guard_and_accept_idempotence(self) -> None:
        """Late guard/no-overwrite + idempotent accept re-read (no new writes)."""
        temp, root, cfg = _sandbox_copy()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = _init_thematic_through_factory(root, cfg)
        head = core.repository_commit_sha(root)
        issue_id = core.load_json(state_path)["issue_id"]
        rec = _full_discovery_record(issue_id, "target-source", "paper", [], [], "BASE", 0)
        discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path, [rec])
        out_dir = root / "sources" / issue_id / "screening" / "v2" / "package"
        package_path = screening.prepare_package(root, state_path, discovery_path, out_dir, head)
        self.assertTrue(package_path.is_file())
        # Second prepare to the same non-empty output refuses (guard, no overwrite).
        before_inv = _snapshot_tree(root)
        before_hash = _hash_tree_files(root)
        with self.assertRaisesRegex(ValueError, "refusing to overwrite"):
            screening.prepare_package(root, state_path, discovery_path, out_dir, head)
        _assert_no_write(self, root, before_inv, before_hash)
        # Accept once, then idempotent re-accept returns same path with no new writes.
        package = core.load_json(package_path)
        results_dir = package_path.parent / "results"
        results_dir.mkdir(parents=True)
        for batch in package["input"]["batches"]:
            batch_rows = screening.read_jsonl(package_path.parent / batch["path"])
            result = {
                "schema_version": "2.0-rc1", "issue_id": issue_id, "batch_id": batch["batch_id"],
                "basis": screening.expected_result_basis(root, package_path, package, batch),
                "decisions": [{"discovery_id": row["discovery_id"], "decision": "KEEP",
                               "reason": "explicit", "scope_tags": ["lineage"], "duplicate_group": None,
                               "verification_targets": ["subject identity"], "confidence": "high"} for row in batch_rows],
            }
            core.write_json(results_dir / f"{batch['batch_id']}.json", result)
        accepted1 = screening.accept_results(root, package_path, results_dir,
                                             root / "sources" / issue_id / "screening" / "v2" / "runs", head)
        before_inv2 = _snapshot_tree(root)
        before_hash2 = _hash_tree_files(root)
        accepted2 = screening.accept_results(root, package_path, results_dir,
                                             root / "sources" / issue_id / "screening" / "v2" / "runs", head)
        self.assertEqual(accepted1, accepted2)
        _assert_no_write(self, root, before_inv2, before_hash2)


if __name__ == "__main__":
    unittest.main()
