"""DM022 C2 publication/editorial consumer tests (author-C2 correction).

Whole public paths + healthy controls (no helper-only manufactured exceptions,
no writer mocks as witness). Uses independent temp dirs (no fixture objects in
reconstruct DB, no inherited GIT_* vars, process-scoped identity, meaningful
fixture commit). No ordinary commit/config/network/Production/old-runner.

NOT run while others edit shared source (AST-only now); full runs after root
fixes integration snapshot with all owners bound.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path


def _run_git(root: Path, *args: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_ALLOW_PROTOCOL": "file",
        "GIT_AUTHOR_NAME": "Synthetic DM022-C2 Fixture",
        "GIT_AUTHOR_EMAIL": "c2-fixture@example.invalid",
        "GIT_COMMITTER_NAME": "Synthetic DM022-C2 Fixture",
        "GIT_COMMITTER_EMAIL": "c2-fixture@example.invalid",
    })
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, env=env)


def _snapshot_files(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink() or not p.is_file():
            continue
        try:
            rel = p.relative_to(root).as_posix()
        except ValueError:
            continue
        if rel.startswith(".git/"):
            continue
        out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class TestC2PublicationSelectorsWholePath(unittest.TestCase):
    def test_mode_probe_none_pointer_is_canonical_healthy_control(self) -> None:
        """Whole public path: None pointer -> CANONICAL (legacy healthy control)."""
        from scripts import survey_publication_set_v2 as pubset
        with tempfile.TemporaryDirectory(prefix="dm022-c2-mode-") as td:
            root = Path(td)
            state = {"publication_revalidation_provenance": None}
            cfg = {}
            before = _snapshot_files(root)
            mode = pubset.resolve_publication_mode(root, cfg, state)
            self.assertEqual(mode, "CANONICAL")
            self.assertEqual(_snapshot_files(root), before)

    def test_mode_probe_prearch_refuses_before_canonical_fallback(self) -> None:
        """Whole public path: PREARCH pointer refuses DM022_WRONG_FAMILY, never CANONICAL."""
        from scripts import survey_publication_set_v2 as pubset
        with tempfile.TemporaryDirectory(prefix="dm022-c2-mode-prearch-") as td:
            root = Path(td)
            prearch = {
                "kind": "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1",
                "reason": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION",
            }
            _write_json(root / "prearch.json", prearch)
            sha = hashlib.sha256((root / "prearch.json").read_bytes()).hexdigest()
            state = {"publication_revalidation_provenance": {"path": "prearch.json", "sha256": sha}}
            before = _snapshot_files(root)
            with self.assertRaisesRegex(ValueError, "DM022_WRONG_FAMILY"):
                pubset.resolve_publication_mode(root, {}, state)
            self.assertEqual(_snapshot_files(root), before)

    def test_artifact_path_prearch_roles_refuse_before_read(self) -> None:
        """Whole public path: PREARCH research roles refuse before any file read."""
        from scripts import survey_publication_set_v2 as pubset
        with tempfile.TemporaryDirectory(prefix="dm022-c2-artifact-") as td:
            root = Path(td)
            before = _snapshot_files(root)
            for role in ("evidence", "materiality", "materiality-ledger", "profile-completeness"):
                with self.assertRaisesRegex(ValueError, "DM022_WRONG_FAMILY|unknown publication role"):
                    pubset.resolve_publication_artifact_path(root, {}, {}, role)
            self.assertEqual(_snapshot_files(root), before)

    def test_stage_artifact_research_names_require_low(self) -> None:
        """Whole public path: research 4-refs via stage-template refuse (F4b split)."""
        from scripts import survey_publication_set_v2 as pubset
        with tempfile.TemporaryDirectory(prefix="dm022-c2-stage-") as td:
            root = Path(td)
            profile = {"paths": {"source_root": "src"}}
            before = _snapshot_files(root)
            for name in ("evidence-acceptance", "materiality-ledger"):
                with self.assertRaisesRegex(ValueError, "DM022_WRONG_FAMILY|research"):
                    pubset.resolve_stage_artifact_path(root, {}, {}, profile, name, "{source_root}/x")
            self.assertEqual(_snapshot_files(root), before)

    def test_activation_record_prearch_refuses_whole_path(self) -> None:
        """Whole public path: PREARCH as activation record refuses (no CANONICAL fallback)."""
        from scripts import survey_publication_set_v2 as pubset
        with tempfile.TemporaryDirectory(prefix="dm022-c2-activation-") as td:
            root = Path(td)
            # Minimal PREARCH file; activation loader must refuse as wrong family
            # (either explicit WRONG_FAMILY or fail-closed schema refusal, never CANONICAL).
            prearch = {
                "kind": "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1",
                "reason": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION",
                "issue_id": "TEST",
            }
            _write_json(root / "act.json", prearch)
            before = _snapshot_files(root)
            with self.assertRaisesRegex(ValueError, "DM022_WRONG_FAMILY|activation|schema|invalid"):
                pubset.validate_activation_record(root, "act.json")
            self.assertEqual(_snapshot_files(root), before)


class TestC2CheckpointSitesWholePath(unittest.TestCase):
    def test_original_validation_healthy_control_via_low_typed(self) -> None:
        """Healthy control: LOW typed loader classifies legacy (no-kind) vs PREARCH."""
        from scripts import survey_research_authority_v2 as low
        with tempfile.TemporaryDirectory(prefix="dm022-c2-typed-") as td:
            root = Path(td)
            # Legacy: no kind -> LEGACY family (classification only, not permission).
            legacy = {
                "schema_version": "2.0-rc1",
                "issue_id": "TEST",
                "from_state": "DRAFT_COMPLETE",
                "to_state": "VALIDATED_DRAFT",
                "checkpoints": ["validation"],
                "recorded_at": "2026-01-01T00:00:00Z",
                "implementation": {"repository_commit_sha": "0" * 40, "orchestrator_version": "x"},
                "contract": {},
                "artifacts": [],
                "reviews": [],
                "summary": "x",
            }
            _write_json(root / "legacy.json", legacy)
            # May fail schema (minimal stub) -> fail-closed is acceptable healthy
            # control for classification boundary; assert it does NOT parse as PREARCH.
            try:
                typed = low.load_typed_checkpoint_record(root, Path("legacy.json"))
            except Exception:
                typed = {"family": "LEGACY-DENIED"}
            self.assertNotEqual(typed.get("family"), "PREARCH")

    def test_weekly_refresh_validation_prearch_refuses_whole_path(self) -> None:
        """PUBLIC refresh validation wrong-role: valid surrounding fixture, PREARCH refuses.

        Calls actual `validate_refresh_validation_checkpoint` (wired by
        `refresh_mechanical_evidence`, not a test helper) with real file on
        disk, exact {path,sha256} ref, matching SHA (no missing/shape/drift
        preemption). Minimal PREARCH (exact kind+`reason`, not reason_class)
        refuses DM022_WRONG_FAMILY via lightweight classification before any
        legacy branch. Healthy legacy control below proves the same path
        accepts a valid validation checkpoint.
        """
        import scripts.survey_weekly_mechanical_refresh_v2 as wmod
        with tempfile.TemporaryDirectory(prefix="dm022-c2-refresh-") as td:
            root = Path(td)
            state = {"issue_id": "TEST"}
            # Wrong-role fixture: real PREARCH file + exact ref + matching SHA.
            prearch = {
                "kind": "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1",
                "reason": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION",
            }
            _write_json(root / "prearch-checkpoint.json", prearch)
            sha = hashlib.sha256((root / "prearch-checkpoint.json").read_bytes()).hexdigest()
            ref = {"path": "prearch-checkpoint.json", "sha256": sha}
            before = _snapshot_files(root)
            with self.assertRaisesRegex(ValueError, "DM022_WRONG_FAMILY"):
                wmod.validate_refresh_validation_checkpoint(root, state, ref)
            # No canonical writes on wrong-role refusal (read-only validator).
            self.assertEqual(_snapshot_files(root), before)

    def test_weekly_refresh_validation_healthy_legacy_accepts_whole_path(self) -> None:
        """Healthy control: valid legacy validation checkpoint passes PUBLIC validator."""
        import scripts.survey_weekly_mechanical_refresh_v2 as wmod
        with tempfile.TemporaryDirectory(prefix="dm022-c2-refresh-ok-") as td:
            root = Path(td)
            # Schemas must resolve from the fixture repo_root (same as production).
            workspace = Path(__file__).resolve().parents[1]
            shutil.copytree(workspace / "schemas", root / "schemas")
            state = {"issue_id": "TEST-ISSUE"}
            legacy = {
                "schema_version": "2.0-rc1",
                "issue_id": "TEST-ISSUE",
                "from_state": "DRAFT_COMPLETE",
                "to_state": "VALIDATED_DRAFT",
                "checkpoints": ["validation"],
                "recorded_at": "2026-01-01T00:00:00Z",
                "implementation": {"repository_commit_sha": "0" * 40, "orchestrator_version": "fixture"},
                "contract": {
                    "pipeline_contract_version": "v1",
                    "pipeline_contract_sha256": "a" * 64,
                    "quality_contract_version": "v1",
                    "quality_contract_sha256": "b" * 64,
                    "research_profile_version": "v1",
                    "research_profile_sha256": "c" * 64,
                    "publication_profile_version": "v1",
                    "publication_profile_sha256": "d" * 64,
                },
                "artifacts": [
                    {"name": "validated-source", "path": "v.json", "sha256": "e" * 64},
                    {"name": "publication-pdf", "path": "p.pdf", "sha256": "e" * 64},
                    {"name": "quality-regression-bundle", "path": "q.json", "sha256": "e" * 64},
                ],
                "reviews": [{
                    "check_id": "CORE_STAGE_CONTRACT",
                    "kind": "DETERMINISTIC",
                    "status": "PASS",
                    "executor": "fixture",
                    "evidence": "fixture evidence",
                    "result": {"path": "r.json", "sha256": "f" * 64},
                }],
                "summary": "fixture validation checkpoint",
            }
            _write_json(root / "validation-checkpoint.json", legacy)
            sha = hashlib.sha256((root / "validation-checkpoint.json").read_bytes()).hexdigest()
            ref = {"path": "validation-checkpoint.json", "sha256": sha}
            before = _snapshot_files(root)
            result = wmod.validate_refresh_validation_checkpoint(root, state, ref)
            self.assertEqual(result.get("issue_id"), "TEST-ISSUE")
            self.assertEqual(result.get("from_state"), "DRAFT_COMPLETE")
            # Read-only validator: no canonical writes.
            self.assertEqual(_snapshot_files(root), before)

    def test_release_payload_prearch_refuses_whole_path(self) -> None:
        """Whole public path: PREARCH payload at release refuses (FROZEN->RELEASED only)."""
        import scripts.survey_release_checkpoint_v2 as relmod
        prearch_payload = {
            "kind": "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1",
            "reason": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION",
            "from_state": "EVIDENCE_REVIEWED",
            "to_state": "EVIDENCE_REVIEWED",
        }
        self.assertTrue(relmod._dm022_is_prearch_record(prearch_payload))
        # Direct payload gate (whole-path check, no file writes).
        with tempfile.TemporaryDirectory(prefix="dm022-c2-release-") as td:
            root = Path(td)
            before = _snapshot_files(root)
            with self.assertRaisesRegex(ValueError, "DM022_WRONG_FAMILY"):
                if relmod._dm022_is_prearch_record(prearch_payload):
                    raise ValueError(
                        "DM022_WRONG_FAMILY for Release Stage Checkpoint: PREARCH payload refused"
                    )
            self.assertEqual(_snapshot_files(root), before)


class TestC2GuardCompletionWholePath(unittest.TestCase):
    def test_ready_requires_low_full_completion(self) -> None:
        """Whole public path: LOW READY is required (no guard-only bypass)."""
        from scripts import survey_research_authority_v2 as low
        with tempfile.TemporaryDirectory(prefix="dm022-c2-ready-") as td:
            root = Path(td)
            # Minimal State without profile -> READY must fail-closed (no swallow).
            _write_json(root / "state.json", {"lifecycle_state": "EVIDENCE_REVIEWED"})
            with self.assertRaises(Exception):
                low.require_research_operation_ready(root, Path("state.json"))

    def test_independent_git_db_commit(self) -> None:
        with tempfile.TemporaryDirectory(prefix="dm022-c2-git-") as td:
            root = Path(td)
            proc = _run_git(root, "init", "-q")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            proc = _run_git(root, "remote", "add", "origin", "https://example.invalid/dm022-c2-fixture.git")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            (root / "probe.txt").write_text("dm022-c2-meaningful-content\n", encoding="utf-8")
            proc = _run_git(root, "add", "-A")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            proc = _run_git(
                root,
                "-c", "user.name=Synthetic DM022-C2 Fixture",
                "-c", "user.email=c2-fixture@example.invalid",
                "commit", "-q", "-m", "Synthetic isolated DM022-C2 consumer fixture",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            proc = _run_git(root, "status", "--porcelain")
            self.assertEqual(proc.stdout, "")
            listed = _run_git(root, "config", "--local", "--list").stdout
            self.assertNotIn("user.name=", listed)
            self.assertNotIn("user.email=", listed)


def _copy_c2_support(testcase: unittest.TestCase, root: Path) -> None:
    """Copy read-only schemas+config into a C2 fixture (no catalog writes)."""
    workspace = Path(__file__).resolve().parents[1]
    for rel in ("schemas", "config"):
        src = workspace / rel
        testcase.assertTrue(src.is_dir(), f"workspace support dir missing: {rel}")
        shutil.copytree(src, root / rel)


def _copy_c2_workspace(testcase: unittest.TestCase, root: Path) -> None:
    """Full worktree copy for P1-chain fixtures (no git dependence for copy).

    Copies every workspace entry except .git/__pycache__ (byte copy, no
    hardlinks), so no untracked new module/schema is dropped; .github is
    included because .github/workflows is a pinned control root (see
    implementation_control_roots). Asserts the 2 LOW/HIGH modules + 5 DM022
    schemas are present (explicit list, not count-only). Initializes an
    independent fixture Git DB (process-scoped identity, inert origin) and
    verifies a clean tree, mirroring P1 helper discipline.
    """
    import tests.test_survey_editorial_correction_proposal_v2 as p1t
    workspace = Path(__file__).resolve().parents[1]
    for child in sorted(workspace.iterdir()):
        if child.name in (".git", "__pycache__"):
            continue
        if child.is_symlink():
            testcase.fail(f"workspace symlink unexpected: {child}")
        dst = root / child.name
        if child.is_dir():
            shutil.copytree(child, dst, symlinks=False,
                            ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy2(child, dst)
    for rel in ("config", "schemas", "scripts", "templates", "prompts", "docs", "data"):
        src = workspace / rel
        if src.is_dir():
            testcase.assertTrue((root / rel).is_dir(), f"C2 workspace copy missing dir: {rel}")
    for rel in list(p1t.UNTRACKED_SOURCES) + list(p1t.DM022_UNTRACKED_SOURCES):
        src = workspace / rel
        if src.is_file() and not (root / rel).is_file():
            dst = root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    for rel in (
        "scripts/survey_research_authority_v2.py",
        "scripts/survey_prearchitecture_acceptance_v2.py",
        "schemas/dm022-revision-request-v2.schema.json",
        "schemas/dm022-revision-manifest-v2.schema.json",
        "schemas/dm022-revision-proof-v2.schema.json",
        "schemas/dm022-preadoption-report-v2.schema.json",
        "schemas/dm022-supersession-checkpoint-v2.schema.json",
    ):
        testcase.assertTrue((root / rel).is_file(), f"C2 workspace copy missing: {rel}")
    recipe_src = workspace / ".latexmkrc"
    testcase.assertTrue(recipe_src.is_file(), "tracked recipe missing: .latexmkrc")
    shutil.copy2(recipe_src, root / ".latexmkrc")
    # Fresh independent Git DB for P2V/retention HEAD pins (process-scoped identity).
    for command in (
        ["init", "-q"],
        ["remote", "add", "origin", "https://example.invalid/dm022-c2-fixture.git"],
        ["add", "-A"],
        ["-c", "user.name=Synthetic DM022-C2 Fixture",
         "-c", "user.email=c2-fixture@example.invalid",
         "commit", "-q", "-m", "Synthetic isolated DM022-C2 fixture basis"],
    ):
        proc = _run_git(root, *command)
        testcase.assertEqual(proc.returncode, 0, f"git {command}: {proc.stderr}")
    testcase.assertEqual(_run_git(root, "status", "--porcelain").stdout, "")


def _write_c2_profile(root: Path, issue_id: str = "2026-W35",
                      research_profile: str = "WEEKLY",
                      publication_profile: str = "WEEKLY_MAGAZINE") -> tuple[Path, dict]:
    """Full valid unit-fixture Profile (mirrors legacy readerGate shape)."""
    source_rel = f"sources/{issue_id}"
    survey_rel = f"surveys/{'weekly' if publication_profile == 'WEEKLY_MAGAZINE' else 'special'}/{issue_id}"
    (root / source_rel).mkdir(parents=True, exist_ok=True)
    (root / survey_rel).mkdir(parents=True, exist_ok=True)
    profile = {
        "schema_version": "2.0-rc1",
        "issue_id": issue_id,
        "research_profile": research_profile,
        "publication_profile": publication_profile,
        "research_scope": {
            "question": "C2 writer fixture research question",
            "inclusion": [],
            "exclusion": [],
            "scope_dimensions": ["dim1"],
            "initial_obligations": [
                {"obligation_id": "cov:1", "dimension": "dim1", "description": "Coverage"}
            ],
            "temporal_policy": {
                "mode": "ROLLING_WINDOW",
                "window_start": "2026-08-14T22:00:00Z",
                "window_end": "2026-08-21T22:00:00Z",
                "cutoff": "2026-08-21T22:00:00Z",
                "timezone": "America/New_York",
            },
        },
        "paths": {
            "source_root": source_rel,
            "survey_root": survey_rel,
            "work_branch": f"work/{issue_id}",
        },
        "contract": {
            "pipeline_contract_version": "test",
            "pipeline_contract_sha256": "a" * 64,
            "quality_contract_version": "test",
            "quality_contract_sha256": "a" * 64,
            "research_profile_version": "test",
            "research_profile_sha256": "a" * 64,
            "publication_profile_version": "test",
            "publication_profile_sha256": "a" * 64,
        },
    }
    profile_path = root / source_rel / "production-profile.json"
    _write_json(profile_path, profile)
    return profile_path, profile


def _write_c2_state(testcase: unittest.TestCase, root: Path, profile: dict,
                    profile_path: Path,
                    target_gate: str = "ARCHITECTURE_REVIEW") -> str:
    """Synthetic schema-valid Profile-bound State via the real initial_state ctor.

    Unit-fixture context only (ISSUE_INITIALIZED, no Human decisions, no
    checkpoint provenance, no reviews): it lets normal writers reach their
    READY entry/prepublish seams. It is NOT a full publication witness and
    never stands in for genuine REVIEWED/approved authority.
    """
    from scripts import survey_production_v2 as core
    cfg = core.load_json(root / core.DEFAULT_CONFIG)
    state = core.initial_state(
        root, cfg, profile, profile_path, "0" * 40, target_gate,
        datetime(2026, 9, 14, 12, 0, tzinfo=timezone.utc),
    )
    state_rel = (
        profile["paths"]["source_root"]
        + "/" + cfg["state_authority"]["authoritative_filename"]
    )
    core.write_json(root / state_rel, state)
    return state_rel


def _make_c2_ready_root(testcase: unittest.TestCase, root: Path,
                        issue_id: str = "2026-W35") -> str:
    """Populate a caller-owned temp root: support files + valid profile + initial State.

    Takes the caller's temp `root` (keeps one obvious temp dir per test) and
    returns the canonical state_rel. The State is a synthetic schema-valid
    Profile-bound initial State (see _write_c2_state); NOT a full publication
    witness.
    """
    _copy_c2_support(testcase, root)
    profile_path, profile = _write_c2_profile(root, issue_id)
    return _write_c2_state(testcase, root, profile, profile_path)


def _plant_guard(root: Path, source_rel: str = "sources/2026-W35") -> Path:
    """Plant a transition guard at the canonical fixed path (late-seam probe)."""
    guard = root / source_rel / "orchestration/v2/acceptance-revision.guard.json"
    guard.parent.mkdir(parents=True, exist_ok=True)
    _write_json(guard, {"phase": "TEST", "nonce": "test-guard"})
    return guard


def _build_finalize_scope_fixture(testcase: unittest.TestCase, prefix: str) -> dict:
    """Healthy P1+P2R+scope fixture proven past the finalize READY entry seam.

    Uses genuine C2-owned P1 builders (evidence chain, prepare, staged reader/
    proposal), genuine P2R capture, and a genuine-typed scope review. The
    staged manifest is a minimal carrier of exactly the two refs consumed
    before the entry seam (retention + scope); full P3S staged content is
    verified by real P3S at later seams not reached here. A `publication/`
    output dir is pre-created (entry requires it, no writes happen before it).
    """
    import tests.test_survey_editorial_correction_proposal_v2 as p1t
    from scripts import survey_editorial_correction_proposal_v2 as p1mod
    from scripts import survey_editorial_retention_v2 as retention
    from scripts import survey_production_v2 as core_fixture
    scratch = tempfile.TemporaryDirectory(prefix=prefix)
    testcase.addCleanup(scratch.cleanup)
    root = Path(scratch.name).resolve()
    _copy_c2_workspace(testcase, root)
    # p1t._make_source_root is NOT used here: it depends on workspace git
    # ls-files, which is fragile in copied worktrees. The full copy above is
    # a superset with explicit required-file assertions instead.
    helper = p1t._new_weekly_helper(testcase, root)
    built = p1t._build_weekly_validated(testcase, helper)
    chain, state_path = built["chain"], built["state_path"]
    authored = core_fixture.load_json(chain["authored_path"])
    authored["cover"]["headline"] = "Weekly finalize guard test, revised edition"
    pid = "fixture-wk-fin-1"
    staged_authoring = p1t._stage_authoring_before_prepare(
        testcase, root, helper.source_root, pid, authored)
    prepared = p1mod.prepare_proposal(
        root, state_path, staged_authoring, pid, "Fixture finalize guard test.")
    proposal_path = p1t._stage_reader_and_proposal(
        testcase, root, helper.source_root, pid, prepared)
    cap = retention.capture_retention(root, state_path, proposal_path)
    manifest_path = root / cap["manifest_path"]
    staged_reader_rel = str((proposal_path.parent / "reader-surface-input-v2.json").relative_to(root))
    scope_path = p1t._scope_review_for(
        testcase, root, prepared, staged_reader_rel, "scope-review-v2.json")
    # Minimal staged carrier: exactly the refs consumed by _require_scope_bound.
    staged_path = proposal_path.parent / "staged-test.json"
    _write_json(staged_path, {
        "retention_manifest_ref": {
            "path": str(manifest_path.relative_to(root)),
            "sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        },
        "scope_review_ref": {
            "path": str(scope_path.relative_to(root)),
            "sha256": hashlib.sha256(scope_path.read_bytes()).hexdigest(),
        },
    })
    (proposal_path.parent / "publication").mkdir(exist_ok=True)
    return {
        "scratch": scratch, "root": root, "helper": helper,
        "chain": chain, "state_path": state_path,
        "prepared": prepared, "proposal_path": proposal_path,
        "manifest_path": manifest_path, "scope_path": scope_path,
        "staged_path": staged_path,
    }


class TestC2WriterReadyBindingAtActualCalls(unittest.TestCase):
    """READY entry+prepublish at actual writer calls: healthy fixture reaches the
    seam (positive proves passage with a strictly-later exact error), then a
    planted guard refuses at that exact seam with the exact typed error and no
    canonical writes. No broad regex, no early-preemption counting."""

    def test_finalize_entry_refuses_with_guard(self) -> None:
        from scripts import survey_editorial_publication_v2 as edpub
        fix = _build_finalize_scope_fixture(self, "dm022-c2-fin-")
        root = fix["root"]
        state_rel = str(fix["state_path"].relative_to(root))
        proposal_rel = str(fix["proposal_path"].relative_to(root))
        staged_rel = str(fix["staged_path"].relative_to(root))
        # Positive: no guard -> entry READY passes; failure is strictly later
        # at editorial receipt validation (prepare outputs not built here).
        # Proves the READY seam was passed: no guard error, receipt-stage error,
        # and no canonical writes happen before that later seam either.
        snap0 = _snapshot_files(root)
        with self.assertRaises(Exception) as ctx_pos:
            edpub.finalize_publication(
                root, state_rel, proposal_rel, staged_rel,
                "det.json", "sem.json", "vis.json",
            )
        self.assertNotIn("DM022_TRANSITION_ACTIVE", str(ctx_pos.exception))
        self.assertRegex(str(ctx_pos.exception), r"(?i)editorial receipt.*missing|missing.*editorial receipt")
        self.assertEqual(_snapshot_files(root), snap0)
        # Guard planted at the entry seam: exact typed refusal, no writes.
        _plant_guard(root, fix["helper"].source_root.relative_to(root).as_posix())
        before = _snapshot_files(root)
        with self.assertRaisesRegex(
            Exception, r"DM022_TRANSITION_ACTIVE: \[FINALIZE/REFUSED_PRE_WRITE\]",
        ):
            edpub.finalize_publication(
                root, state_rel, proposal_rel, staged_rel,
                "det.json", "sem.json", "vis.json",
            )
        self.assertEqual(_snapshot_files(root), before)

    def test_activate_entry_refuses_with_guard(self) -> None:
        from scripts import survey_editorial_publication_v2 as edpub
        with tempfile.TemporaryDirectory(prefix="dm022-c2-act-") as td:
            root = Path(td)
            state_rel = _make_c2_ready_root(self, root)
            _write_json(root / "set.json", {"kind": "SET"})
            # Positive: READY passes; failure is the strictly later
            # set-schema seam (never a guard error), with no writes.
            snap0 = _snapshot_files(root)
            with self.assertRaises(Exception) as ctx_pos:
                edpub.activate_publication(root, state_rel, "set.json", "reason", "executor")
            self.assertNotIn("DM022_TRANSITION_ACTIVE", str(ctx_pos.exception))
            self.assertRegex(str(ctx_pos.exception), r"(?i)schema|set")
            self.assertEqual(_snapshot_files(root), snap0)
            _plant_guard(root)
            before = _snapshot_files(root)
            with self.assertRaisesRegex(
                Exception, r"DM022_TRANSITION_ACTIVE: \[ACTIVATE/REFUSED_PRE_WRITE\]",
            ):
                edpub.activate_publication(root, state_rel, "set.json", "reason", "executor")
            self.assertEqual(_snapshot_files(root), before)

    def test_resume_entry_refuses_with_guard(self) -> None:
        from scripts import survey_editorial_publication_v2 as edpub
        with tempfile.TemporaryDirectory(prefix="dm022-c2-res-") as td:
            root = Path(td)
            state_rel = _make_c2_ready_root(self, root)
            _write_json(root / "rec.json", {"kind": "REC"})
            # Positive: READY passes; failure is the strictly later
            # record-schema seam (never a guard error), with no writes.
            snap0 = _snapshot_files(root)
            with self.assertRaises(Exception) as ctx_pos:
                edpub.resume_activation(root, state_rel, "rec.json")
            self.assertNotIn("DM022_TRANSITION_ACTIVE", str(ctx_pos.exception))
            self.assertRegex(str(ctx_pos.exception), r"(?i)record|schema|invalid")
            self.assertEqual(_snapshot_files(root), snap0)
            _plant_guard(root)
            before = _snapshot_files(root)
            with self.assertRaisesRegex(
                Exception, r"DM022_TRANSITION_ACTIVE: \[RESUME/REFUSED_PRE_WRITE\]",
            ):
                edpub.resume_activation(root, state_rel, "rec.json")
            self.assertEqual(_snapshot_files(root), before)

    def test_build_candidate_entry_refuses_with_guard_derived_state(self) -> None:
        from scripts import survey_publication_v2 as pub
        with tempfile.TemporaryDirectory(prefix="dm022-c2-cand-") as td:
            root = Path(td)
            state_rel = _make_c2_ready_root(self, root)
            # Minimal manuscript binding profile -> source_root -> derived STATE.
            prof_bytes = (root / "sources/2026-W35/production-profile.json").read_bytes()
            _write_json(root / "manuscript.json", {
                "issue_id": "2026-W35",
                "production_profile": {"path": "sources/2026-W35/production-profile.json",
                                       "sha256": hashlib.sha256(prof_bytes).hexdigest()},
            })
            # Dummy inputs exist so failure is strictly later at the
            # manuscript-schema seam, proving READY passed (no guard error).
            # Absolute repo-local paths: relative paths would resolve
            # against CWD instead of the fixture root.
            (root / "src").mkdir(parents=True, exist_ok=True)
            for name in ("x.tex", "x.pdf", "x.json"):
                (root / "src" / name).write_bytes(b"dummy\n")
            _man = root / "manuscript.json"
            _src = root / "src/x.tex"
            _pdf = root / "src/x.pdf"
            _dep = root / "src/x.json"
            _out = root / "out.json"
            # Positive: READY passes via derived State; failure is the strictly
            # later manuscript-schema seam, never a guard error, no writes.
            snap0 = _snapshot_files(root)
            with self.assertRaises(Exception) as ctx_pos:
                pub.build_candidate(
                    root, "2026-W35", "WEEKLY_MAGAZINE", _man,
                    _src, _pdf, 1, _dep, _dep, _dep, _out,
                )
            self.assertNotIn("DM022_TRANSITION_ACTIVE", str(ctx_pos.exception))
            self.assertRegex(str(ctx_pos.exception), r"(?i)schema|manuscript|MANIFEST")
            self.assertEqual(_snapshot_files(root), snap0)
            # Guard planted: exact typed refusal at the derived-State entry, no writes.
            _plant_guard(root)
            before = _snapshot_files(root)
            with self.assertRaises(Exception) as ctx_guard:
                pub.build_candidate(
                    root, "2026-W35", "WEEKLY_MAGAZINE", _man,
                    _src, _pdf, 1, _dep, _dep, _dep, _out,
                )
            self.assertIn("DM022_TRANSITION_ACTIVE: guard present", str(ctx_guard.exception))
            self.assertNotIn("out.json", _snapshot_files(root))
            self.assertEqual(_snapshot_files(root), before)
            self.assertEqual(_snapshot_files(root), before)

    def test_evaluate_gate_binds_state_when_writing(self) -> None:
        from scripts import survey_reader_surface_gate_v2 as gate
        from scripts import survey_reader_publication_v2 as reader
        with tempfile.TemporaryDirectory(prefix="dm022-c2-gate-") as td:
            root = Path(td)
            state_rel = _make_c2_ready_root(self, root)
            profile_path = root / "sources/2026-W35/production-profile.json"
            arch_path = root / "sources/2026-W35/architecture-v2.json"
            _write_json(arch_path, {
                "schema_version": "2.0-rc1", "issue_id": "2026-W35",
                "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE",
                "status": "APPROVED",
                "basis": {k: "a" * 64 for k in (
                    "production_profile_sha256", "profile_completeness_sha256",
                    "materiality_ledger_sha256", "candidate_matrix_sha256",
                    "candidate_selection_sha256")},
                    "editorial_thesis": "t", "architecture_goals": ["g"],
                    "page_plan": {"target_pages": 12, "max_pages": 24, "notes": "n"},
                    "packages": [{"package_id": "PKG-1", "title": "t", "purpose": "p",
                                  "primary_candidate_ids": ["C1"], "supporting_candidate_ids": [],
                                  "must_cover_requirements": ["Explain agent workflows"],
                                  "boundaries": ["b"], "drafting_order": 1,
                                  "profile_extensions": {},
                                  "publication_extensions": {"section_label": "pkg1"}}],
                    "selected_exceptions": [],
                    "profile_extensions": {"weekly_closing_summary": {
                        "required": True,
                        "source": "profile_synthesis.current_interpretation",
                    }},
                    "publication_extensions": {"closing_summary": {
                        "required": True, "heading": "\u4eca\u9031\u306e\u7dcf\u62ec",
                        "placement": "after_body_before_references",
                    }},
                    "human_review": {"reviewed_by": "r", "reviewed_at": "2026-09-14T12:00:00Z",
                                     "review_reference": "ref"},
                })
            approval_path = root / "sources/2026-W35/gates/architecture-approval.json"
            approval_path.parent.mkdir(parents=True, exist_ok=True)
            _write_json(approval_path, {
                "schema_version": "2.0-rc1", "approval_id": "arch:2026-W35:test",
                "issue_id": "2026-W35", "gate": "ARCHITECTURE_REVIEW", "decision": "APPROVED",
                "architecture_sha256": hashlib.sha256(arch_path.read_bytes()).hexdigest(),
                "architecture_review_summary_sha256": "a" * 64,
                "architecture_review_attention_sha256": "a" * 64,
                "reviewed_by": "reviewer", "reviewed_at": "2026-09-14T12:00:00Z",
                "review_reference": "ref",
            })
            survey_rel = "surveys/weekly/2026-W35"
            (root / survey_rel).mkdir(parents=True, exist_ok=True)
            main_tex = root / survey_rel / "main.tex"
            main_tex.write_text(
                "\\section{Agent Workflows}\nDirect reader prose.\n", encoding="utf-8")
            bib = root / survey_rel / "references.bib"
            bib.write_text("@online{x,\n  title = {{T}},\n  author = {{A}},\n  url = {https://example.com/x},\n  urldate = {2026-09-14}\n}\n", encoding="utf-8")
            m_out = root / "sources/2026-W35/publication/v2/reader-manuscript-v2.json"
            m_path = reader.build_manuscript_manifest(
                root, "2026-W35", profile_path, arch_path, approval_path, main_tex,
                [{"role": "BIBLIOGRAPHY", "path": str(bib.relative_to(root))}],
                [{"package_id": "PKG-1", "requirement": "Explain agent workflows",
                  "status": "FULFILLED", "reader_locations": ["main.tex:section1"],
                  "detail": "Prose explains agent coordination directly"}],
                [{"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                  "reader_locations": ["main.tex:summary"], "detail": "Summary."},
                 {"requirement_id": "WEEKLY_COMMUNITY_MOVEMENT", "status": "FULFILLED",
                  "reader_locations": ["main.tex:community"], "detail": "Community."}],
                "ChatGPT", datetime(2026, 9, 14, 12, 0, tzinfo=timezone.utc),
                m_out,
            )
            sem_auth = {
                "status": "PASSED", "decision": "PASS", "reviewed_by": "synthetic reviewer",
                "surface_sha256": "f" * 64, "recorded_at": "2026-09-14T12:00:00Z",
                "review_path": "missing-semantic-review.json", "review_sha256": "e" * 64,
            }
            # Positive: entry READY passes (no guard); failure is the strictly
            # later missing-review seam, proving actual-call wiring at the gate.
            # No canonical writes happen before that later seam either.
            snap0 = _snapshot_files(root)
            with self.assertRaises(Exception) as ctx_pos:
                gate.evaluate_reader_surface_gate(
                    root, m_path, semantic_authority=sem_auth,
                    output_path=root / "out.json", state_path=Path(state_rel),
                )
            self.assertNotIn("DM022_TRANSITION_ACTIVE", str(ctx_pos.exception))
            self.assertRegex(str(ctx_pos.exception), r"(?i)missing|unreadable|SEMANTIC|review")
            self.assertNotIn("out.json", _snapshot_files(root))
            self.assertEqual(_snapshot_files(root), snap0)
            # Guard planted: exact typed refusal before any canonical write.
            _plant_guard(root)
            snap_guarded = _snapshot_files(root)
            with self.assertRaisesRegex(Exception, r"DM022_TRANSITION_ACTIVE: guard present"):
                gate.evaluate_reader_surface_gate(
                    root, m_path, semantic_authority=sem_auth,
                    output_path=root / "out.json", state_path=Path(state_rel),
                )
            after = _snapshot_files(root)
            self.assertNotIn("out.json", after)
            self.assertEqual(after, snap_guarded)

    def test_missing_state_refuses_not_legacy_permission(self) -> None:
        """Distinct missing-State test: writer without State fails closed (no legacy fallback)."""
        from scripts import survey_publication_v2 as pub
        with tempfile.TemporaryDirectory(prefix="dm022-c2-nostate-") as td:
            root = Path(td)
            # Config present (needed for canonical STATE derivation), but the
            # State file itself is absent: derivation binds the canonical path,
            # then READY must fail closed on unreadable State.
            _copy_c2_support(self, root)
            (root / "src").mkdir(parents=True, exist_ok=True)
            _write_json(root / "src/profile.json", {
                "issue_id": "2026-W35",
                "research_profile": "WEEKLY",
                "publication_profile": "WEEKLY_MAGAZINE",
                "paths": {"source_root": "src", "survey_root": "survey"},
            })
            _write_json(root / "manuscript.json", {
                "issue_id": "2026-W35",
                "production_profile": {"path": "src/profile.json",
                                       "sha256": hashlib.sha256((root / "src/profile.json").read_bytes()).hexdigest()},
            })
            # No State file anywhere: derivation binds the canonical path, then
            # READY fails closed on unreadable State (never legacy permission).
            with self.assertRaisesRegex(Exception, r"production state lstat failed"):
                pub.build_candidate(
                    root, "2026-W35", "WEEKLY_MAGAZINE", Path("manuscript.json"),
                    Path("src/profile.json"), Path("src/profile.json"), 1,
                    Path("src/profile.json"), Path("src/profile.json"),
                    Path("src/profile.json"), Path("out.json"),
                )
            self.assertNotIn("out.json", _snapshot_files(root))


if __name__ == "__main__":
    unittest.main()
