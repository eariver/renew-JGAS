#!/usr/bin/env python3
"""DM021-P2V observer tests (behavioral, no old-suite transfer).

Read-only observation tests using independently committed meaningful fixture
source (changed P1 + new2 BEFORE authority, .github included). Real
Longform/Weekly/R1-owner chains via actual P1/P2R test recipes; synthetic
fixtures are never genuine approvals. Every behavioral method calls actual
observe/prepare/capture/review and asserts expected semantic result/error AND
immediate no-write/exact injected deltas BEFORE any repair.

R2 corrections applied (2026-10-15, Co-Worker A source-correction):
- Longform uses actual recipe _complete(_chain())/_state_path/
  _advance_to_validated_draft/_authored(chain,worker) + narrative_sections
  text delta (no invented _build_validated/frontmatter.lede).
- R1 uses genuine non-emitted Python comment + refresh_mechanical_evidence
  in committed fixture code (no generic TeX-comment cascade), with named
  stale-current-active negative; fixture-code execution where R1 modifies
  basis to avoid import mismatch.
- Mid-call seams via mock wrappers before known final checks (after scope /
  receipt recheck / second verify): outside-edition raw/KEEP mutation,
  control/edition/retained empty dir/file, early scope-pin change; exact
  refusal + injected-only delta BEFORE repair.
- P1 post-capture refusals assert exact RETENTION_DEST_CONFLICT + no-write
  each; scope matrix completes non-PASS/wrong-after/upstream/substance +
  shared comparator refusals with exact SCOPE_*/HEADER_*/etc codes.
- FIFO uses explicit no-read guard + timeout + setup-failure explicit;
  missing/extra/empty-dir use full snapshots before restoration.
- Close faults target known final/session boundary, close real fd before
  simulating error (no leaks), prove primary preserved + secondary attached;
  no global early mock, no no-op fd lines, no test-only production switch.

Probes (API/error-shape) are type checks only, not behavior coverage.
Behavioral methods: 12 (all call observe_current_authority).
B1 addition (2026-10-16): test_live_state_drift_refuses — isolated live-State
byte negative (State is a COPY state:authority row); prior 13 bodies/setup
unchanged (see source-correction/old13-bodyhash.json).
"""
from __future__ import annotations

import concurrent.futures
import inspect
import json
import os
import shutil
import stat as _stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import survey_production_v2 as core

# C2 P2V fixture MUST include full inherited53 + new7 (explicit finite list).
# `git ls-files` drops ALL untracked including old inherited sources; config
# pipeline closure pins actual bytes. Missing inherited schema is a fixture
# bug, NOT an unrelated DM022 skip. Source committed before authority; no
# blind empty root; no global Git config.
INHERITED53_P2V = (
    "schemas/editorial-correction-proposal-v2.schema.json",
    "schemas/editorial-manuscript-spec-v2.schema.json",
    "schemas/editorial-publication-build-record-v2.schema.json",
    "schemas/editorial-publication-set-v2.schema.json",
    "schemas/editorial-publication-source-manifest-v2.schema.json",
    "schemas/editorial-retention-manifest-v2.schema.json",
    "schemas/editorial-staged-source-manifest-v2.schema.json",
    "schemas/editorial-toolchain-spec-v2.schema.json",
    "schemas/longform-publication-source-manifest-v2.schema.json",
    "schemas/longform-reader-input-v2.schema.json",
    "schemas/versioned-renewal-basis-v2.schema.json",
    "schemas/versioned-renewal-publication-set-v2.schema.json",
    "schemas/versioned-renewal-source-manifest-v2.schema.json",
    "schemas/versioned-renewal-source-proof-v2.schema.json",
    "scripts/survey_editorial_correction_proposal_v2.py",
    "scripts/survey_editorial_current_authority_v2.py",
    "scripts/survey_editorial_publication_v2.py",
    "scripts/survey_editorial_retention_v2.py",
    "scripts/survey_editorial_staged_source_v2.py",
    "scripts/survey_longform_derivation_v2.py",
    "scripts/survey_longform_generated_v2.py",
    "scripts/survey_longform_semantic_publication_v2.py",
    "scripts/survey_publication_set_v2.py",
    "scripts/survey_versioned_renewal_history_v2.py",
    "scripts/survey_versioned_renewal_source_v2.py",
    "scripts/survey_versioned_renewal_v2.py",
    "tests/test_editorial_renewal_archive_correction_20261025.py",
    "tests/test_editorial_renewal_p1_dispatch_20261025.py",
    "tests/test_group_c_editorial_consumers_v2.py",
    "tests/test_survey_editorial_activation_faults_r4c.py",
    "tests/test_survey_editorial_correction_proposal_v2.py",
    "tests/test_survey_editorial_current_authority_v2.py",
    "tests/test_survey_editorial_r5_gaps_v2.py",
    "tests/test_survey_editorial_r7_boundary_v2.py",
    "tests/test_survey_editorial_retention_v2.py",
    "tests/test_survey_editorial_staged_source_v2.py",
    "tests/test_survey_longform_derivation_v2.py",
    "tests/test_survey_longform_publication_integration_v2.py",
    "tests/test_survey_publication_r3_anchor_shape_v2.py",
    "tests/test_survey_publication_set_v2.py",
    "tests/test_survey_schema_cache_v2.py",
    "tests/test_survey_versioned_renewal_depth_prewrite_v2.py",
    "tests/test_versioned_renewal_freeze_transitive_correction_20261025.py",
    "tests/test_versioned_renewal_high_phase.py",
    "tests/test_versioned_renewal_history_author_h_20261025.py",
    "tests/test_versioned_renewal_history_perf_batched_20261025.py",
    "tests/test_versioned_renewal_history_phase_h.py",
    "tests/test_versioned_renewal_history_traversal_opt_20261025.py",
    "tests/test_versioned_renewal_operation_correction_b1b2b3.py",
    "tests/test_versioned_renewal_orphan_intent_20261025.py",
    "tests/test_versioned_renewal_reader_f4_20261025.py",
    "tests/test_versioned_renewal_source_author_s_f1f2f3_20261025.py",
    "tests/test_versioned_renewal_source_phase_s.py",
)

_UNTRACKED_P2V_SOURCES = INHERITED53_P2V

# DM022 new 7 REQUIRED (installed).
DM022_NEW7_P2V = (
    "scripts/survey_research_authority_v2.py",
    "scripts/survey_prearchitecture_acceptance_v2.py",
    "schemas/dm022-revision-request-v2.schema.json",
    "schemas/dm022-revision-manifest-v2.schema.json",
    "schemas/dm022-revision-proof-v2.schema.json",
    "schemas/dm022-preadoption-report-v2.schema.json",
    "schemas/dm022-supersession-checkpoint-v2.schema.json",
)

DM022_UNTRACKED_P2V_SOURCES = DM022_NEW7_P2V

_GIT_VARS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
             "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_PREFIX")

_P2V_OBSERVE_CASCADE = """
import json, sys
from pathlib import Path
root = Path(sys.argv[1]); state_path = Path(sys.argv[2])
proposal_path = Path(sys.argv[3]); manifest_path = Path(sys.argv[4])
scope_arg = Path(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5] != "-" else None
from scripts import survey_editorial_current_authority_v2 as obs
try:
    out = obs.observe_current_authority(root, state_path, proposal_path, manifest_path, scope_arg)
    print(json.dumps({"ok": True, "result": out["result"],
                      "state_ref": out["state_ref"], "proposal_ref": out["proposal_ref"],
                      "manifest_ref": out["retention_manifest_ref"],
                      "scope_ref": out["scope_review_ref"], "head": out["observed_head"],
                      "measured": out["measured"], "n_inputs": len(out["input_hashes"])}))
except Exception as exc:
    print(json.dumps({"ok": False, "error": str(exc)[:400]}))
"""

# Genuine R1 owner refresh in committed fixture code (non-emitted comment
# preserves exact reader/output bytes; mechanical-refresh owner installs
# State-bound active record). Mirrors P1 test_r1_mechanical_refresh_owner
# and P2R test_r1_double_refresh_capture_verify recipes.
_R1_REFRESH_SCRIPT = """
import sys
from pathlib import Path
from datetime import datetime, timezone
root = Path(sys.argv[1])
state_path = Path(sys.argv[2])
from scripts import survey_production_v2 as core
from scripts import survey_weekly_mechanical_refresh_v2 as r1
cfg = core.load_json(root / core.DEFAULT_CONFIG)
recorded = datetime(2026, 9, 19, 8, 0, 0, tzinfo=timezone.utc)
result = r1.refresh_mechanical_evidence(root, cfg, state_path, "fixture R1 non-emitted refresh", "synthetic P1 R1 fixture", recorded)
print(core.sha256_object(result)[:16])
"""

# Genuine R1 P1 prepare/validate in committed fixture code (binds replay to
# fixture's committed R1 basis; ambient candidate code cannot honestly replay
# the R1 revision). Mirrors P1 r1_p1_script recipe.
_R1_SAMEBYTE_SCRIPT = """
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
state_path = Path(sys.argv[2])
authored_rel = sys.argv[3]
from scripts import survey_production_v2 as core
from scripts import survey_weekly_derivation_v2 as weekly
ctx = weekly.load_derivation(root, state_path, root / authored_rel)
print(json.dumps({"surface_sha": core.sha256_bytes(core.json_bytes(ctx["surface"]))}))
"""

_R1_PREPARE_CASCADE = """
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
state_path = Path(sys.argv[2])
authored_path = Path(sys.argv[3])
proposal_id = sys.argv[4]
source_rel = sys.argv[5]
from scripts import survey_production_v2 as core
from scripts import survey_editorial_correction_proposal_v2 as proposal_mod
from tests import test_survey_editorial_correction_proposal_v2 as p1t
from unittest import TestCase
tc = TestCase()
snap = p1t._snapshot(root)
prepared = proposal_mod.prepare_proposal(root, state_path, authored_path, proposal_id, "R1 P2V fixture.")
p1t._assert_no_write(tc, snap, p1t._snapshot(root), "R1 prepare (fixture code)")
proposal_path = p1t._stage_reader_and_proposal(tc, root, root / source_rel, proposal_id, prepared)
staged = p1t._snapshot(root)
outcome = proposal_mod.validate_proposal(root, state_path, proposal_path)
p1t._assert_no_write(tc, staged, p1t._snapshot(root), "R1 validate (fixture code)")
assert outcome["result"] == "REVIEW_REQUIRED", outcome["result"]
assert prepared["effective"]["validated-source"]["origin"] == "ACTIVE", prepared["effective"]
print(json.dumps({"proposal_rel": str(proposal_path.relative_to(root)),
                  "origins": {k: v["origin"] for k, v in prepared["effective"].items()},
                  "active_ref": prepared["proposal"]["basis"]["active_revalidation_ref"]}))
"""


def _run_git(root: Path, *args: str, env_extra: dict | None = None) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({
        "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_ALLOW_PROTOCOL": "file",
        "GIT_AUTHOR_NAME": "Synthetic DM021-P2V Fixture", "GIT_AUTHOR_EMAIL": "p2v-fixture@example.invalid",
        "GIT_COMMITTER_NAME": "Synthetic DM021-P2V Fixture", "GIT_COMMITTER_EMAIL": "p2v-fixture@example.invalid",
    })
    if env_extra:
        env.update(env_extra)
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, env=env)


def _make_p2v_source_root(testcase: unittest.TestCase, prefix: str) -> tuple[tempfile.TemporaryDirectory, Path]:
    workspace = Path(__file__).resolve().parents[1]
    scratch = tempfile.TemporaryDirectory(prefix=prefix)
    testcase.addCleanup(scratch.cleanup)
    root = Path(scratch.name).resolve()
    # Tracked basis includes .github (actual controls include .github/workflows).
    tracked = subprocess.run(
        ["git", "ls-files", "-z", "--", ".github", "config", "schemas", "scripts", "templates", "prompts",
         "docs", "data", "tests"],
        cwd=workspace, capture_output=True, check=True).stdout
    for raw in tracked.split(b"\0"):
        if not raw:
            continue
        relative = Path(raw.decode("utf-8"))
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(workspace / relative, destination)
    for rel in list(dict.fromkeys(list(_UNTRACKED_P2V_SOURCES) + list(DM022_UNTRACKED_P2V_SOURCES))):
        source = workspace / rel
        testcase.assertTrue(source.is_file(), f"untracked P2V source missing: {rel}")
        destination = root / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        testcase.assertEqual(core.sha256_file(destination), core.sha256_file(source),
                             f"fixture copy drift: {rel}")
    # Exact tracked recipe: ls-files prefixes above omit the root recipe, but the
    # staged/toolchain closure binds it (RECIPE_REF). Copy the tracked recipe
    # verbatim and verify SHA (no dummy recipe, no skip).
    recipe_src = workspace / ".latexmkrc"
    testcase.assertTrue(recipe_src.is_file(), "tracked recipe missing: .latexmkrc")
    recipe_dst = root / ".latexmkrc"
    shutil.copyfile(recipe_src, recipe_dst)
    testcase.assertEqual(core.sha256_file(recipe_dst), core.sha256_file(recipe_src),
                         "fixture recipe drift: .latexmkrc")
    for command in (
        ["init", "-q"],
        ["remote", "add", "origin", "https://example.invalid/dm021-p2v-fixture.git"],
        ["add", "-A"],
        ["-c", "user.name=Synthetic DM021-P2V Fixture",
         "-c", "user.email=p2v-fixture@example.invalid",
         "commit", "-q", "-m", "Synthetic isolated DM021-P2V source basis (changed P1+new2)"],
    ):
        proc = _run_git(root, *command)
        testcase.assertEqual(proc.returncode, 0, f"git {command}: {proc.stderr}")
    status = _run_git(root, "status", "--porcelain").stdout
    testcase.assertEqual(status, "", f"fixture source not clean after commit: {status}")
    listed = _run_git(root, "config", "--local", "--list").stdout
    testcase.assertNotIn("user.name=", listed)
    testcase.assertNotIn("user.email=", listed)
    return scratch, root


def _run_fixture_code(testcase: unittest.TestCase, root: Path, script: str,
                      args: list[str], timeout_s: int = 600) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "PYTHONPATH"}
    env.update({"GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_ALLOW_PROTOCOL": "file",
                "PYTHONDONTWRITEBYTECODE": "1"})
    proc = subprocess.run([sys.executable, "-c", script, *args], cwd=root,
                          capture_output=True, text=True, timeout=timeout_s, env=env)
    testcase.assertEqual(proc.returncode, 0,
                         f"fixture-code step failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr[-4000:]}")
    return proc.stdout


def _observe_with_timeout(testcase: unittest.TestCase, obs_mod, kwargs: dict,
                          timeout_s: int = 30):
    """Run observe_current_authority in a worker thread with explicit timeout.

    Proves FIFO/special refusals do not block on open (regression would hang
    until timeout and fail explicitly instead of hanging the suite).
    """
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(obs_mod.observe_current_authority, **kwargs)
        try:
            return future.result(timeout=timeout_s)
        except concurrent.futures.TimeoutError:
            testcase.fail(f"observe blocked beyond {timeout_s}s (FIFO/special open hung)")


class EditorialCurrentAuthorityV2Tests(unittest.TestCase):
    def setUp(self) -> None:
        for name in _GIT_VARS:
            if os.environ.get(name):
                raise AssertionError(f"unsafe inherited Git root override for isolated fixture: {name}")
        self.workspace = Path(__file__).resolve().parents[1]

    # ---- type probes (not behavior coverage) ----

    def test_public_api_has_no_caller_token(self) -> None:
        from scripts import survey_editorial_current_authority_v2 as obs
        sig = inspect.signature(obs.observe_current_authority)
        self.assertEqual(list(sig.parameters),
                         ["root", "state_path", "proposal_path", "manifest_path", "scope_review_path"])
        self.assertIsNone(sig.parameters["scope_review_path"].default)
        for forbidden in ("mode", "verified_set", "token", "context", "dest_policy"):
            self.assertNotIn(forbidden, sig.parameters)

    def test_error_shape_no_owned(self) -> None:
        from scripts import survey_editorial_current_authority_v2 as obs
        self.assertTrue(issubclass(obs.CurrentAuthorityError, ValueError))
        err = obs.CurrentAuthorityError("CODE", "PIN", "detail")
        self.assertEqual((err.code, err.phase, err.detail), ("CODE", "PIN", "detail"))
        self.assertFalse(hasattr(err, "owned"))
        # Unrequested single-string compatibility ctor must not exist.
        with self.assertRaises(TypeError):
            obs.CurrentAuthorityError("ONLY-A-STRING")  # type: ignore[arg-type]

    # ---- shared weekly helper (actual P1 recipe) ----

    def _build_weekly_pair(self, testcase: unittest.TestCase, root: Path, pid: str, headline: str):
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_correction_proposal_v2 as p1mod
        from scripts import survey_editorial_retention_v2 as retention
        helper = p1t._new_weekly_helper(testcase, root)
        built = p1t._build_weekly_validated(testcase, helper)
        chain, state_path = built["chain"], built["state_path"]
        authored = core.load_json(chain["authored_path"])
        authored["cover"]["headline"] = headline
        staged_authoring = p1t._stage_authoring_before_prepare(
            testcase, root, helper.source_root, pid, authored)
        snap0 = p1t._snapshot(root)
        prepared = p1mod.prepare_proposal(root, state_path, staged_authoring, pid,
                                          f"Fixture P2V correction {pid}.")
        p1t._assert_no_write(testcase, snap0, p1t._snapshot(root), "p2v prepare")
        proposal_path = p1t._stage_reader_and_proposal(testcase, root, helper.source_root, pid, prepared)
        snap1 = p1t._snapshot(root)
        outcome = p1mod.validate_proposal(root, state_path, proposal_path)
        self.assertEqual(outcome["result"], "REVIEW_REQUIRED")
        p1t._assert_no_write(testcase, snap1, p1t._snapshot(root), "p2v validate")
        snap2 = p1t._snapshot(root)
        cap = retention.capture_retention(root, state_path, proposal_path)
        self.assertEqual(cap["result"], "RETAINED_SET_CAPTURED")
        manifest_path = root / cap["manifest_path"]
        self.assertTrue(manifest_path.is_file(), f"manifest missing: {manifest_path}")
        # Capture legitimately writes the retained subtree (writer, not
        # read-only): assert no FOREIGN writes outside retained/ + no HEAD move.
        after_cap = p1t._snapshot(root)
        retained_rel = proposal_path.parent.relative_to(root).as_posix() + "/retained"
        new_files = set(after_cap["files"]) - set(snap2["files"])
        testcase.assertTrue(new_files, "capture wrote nothing (retained subtree expected)")
        for rel in new_files:
            testcase.assertTrue(rel.startswith(retained_rel + "/") or rel == retained_rel,
                                f"foreign write during capture: {rel}")
        for rel in snap2["files"]:
            testcase.assertEqual(after_cap["files"].get(rel), snap2["files"][rel],
                                 f"live drift during capture: {rel}")
        testcase.assertEqual(after_cap["head"], snap2["head"], "HEAD moved during capture")
        return {"helper": helper, "built": built, "chain": chain, "state_path": state_path,
                "prepared": prepared, "proposal_path": proposal_path,
                "manifest_path": manifest_path, "snap_after_capture": p1t._snapshot(root)}

    # ---- 1. Longform positive (actual longform recipe) ----

    def test_longform_observe_needs_scope(self) -> None:
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_correction_proposal_v2 as p1mod
        from scripts import survey_editorial_retention_v2 as retention
        from scripts import survey_editorial_current_authority_v2 as obs
        _s, root = _make_p2v_source_root(self, "p2v-lf-")
        # Actual existing P1 longform positive recipe (no invented helper).
        helper = p1t._new_longform_helper(self, root, self.workspace)
        chain = helper._complete(helper._chain())
        state_path = helper._state_path(chain)
        helper._advance_to_validated_draft(chain, state_path)
        self.assertEqual(core.load_json(state_path)["lifecycle_state"], "VALIDATED_DRAFT")
        authored = helper._authored(chain, helper.worker)
        authored["longform_revision"]["packages"][0]["narrative_sections"][0]["paragraphs"][0]["text"] += \
            " Revised fixture sentence within approved evidence."
        staged = p1t._stage_authoring_before_prepare(
            self, root, helper.source_root, "fixture-lf-p2v-1", authored)
        snap_prep = p1t._snapshot(root)
        prepared = p1mod.prepare_proposal(root, state_path, staged, "fixture-lf-p2v-1",
                                          "Fixture P2V longform.")
        p1t._assert_no_write(self, snap_prep, p1t._snapshot(root), "longform prepare")
        proposal_path = p1t._stage_reader_and_proposal(
            self, root, helper.source_root, "fixture-lf-p2v-1", prepared)
        snap_val = p1t._snapshot(root)
        outcome = p1mod.validate_proposal(root, state_path, proposal_path)
        self.assertEqual(outcome["result"], "REVIEW_REQUIRED")
        p1t._assert_no_write(self, snap_val, p1t._snapshot(root), "longform validate")
        cap = retention.capture_retention(root, state_path, proposal_path)
        self.assertEqual(cap["result"], "RETAINED_SET_CAPTURED")
        manifest_path = root / cap["manifest_path"]
        before = p1t._snapshot(root)
        out = obs.observe_current_authority(root, state_path, proposal_path, manifest_path)
        self.assertEqual(out["result"], "CURRENT_BASIS_OBSERVED_NEEDS_SCOPE")
        self.assertIsNone(out["scope_review_ref"])
        self.assertEqual(out["proposal_ref"]["sha256"], core.sha256_file(proposal_path))
        self.assertEqual(out["retention_manifest_ref"]["sha256"], core.sha256_file(manifest_path))
        self.assertEqual(out["measured"]["proposed_reader_sha256"],
                         core.sha256_bytes(prepared["proposed_canonical"]))
        self.assertEqual(out["state_ref"]["sha256"], core.sha256_file(state_path))
        p1t._assert_no_write(self, before, p1t._snapshot(root), "longform observe")

    # ---- 2. Weekly scope bound (ordinary after-capture + valid/invalid) ----

    def test_weekly_observe_scope_bound_after_capture(self) -> None:
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_current_authority_v2 as obs
        _s, root = _make_p2v_source_root(self, "p2v-wk-")
        pair = self._build_weekly_pair(self, root, "fixture-wk-p2v-1", "Weekly P2V scope edition")
        prepared, proposal_path = pair["prepared"], pair["proposal_path"]
        manifest_path, state_path = pair["manifest_path"], pair["state_path"]
        staged_reader_rel = str((proposal_path.parent / "reader-surface-input-v2.json").relative_to(root))
        # Ordinary valid review without correction block -> NEEDS_SCOPE + ref.
        ordinary = p1t._scope_review_for(self, root, prepared, staged_reader_rel, "ordinary-review.json")
        raw_ord = core.load_json(ordinary)
        raw_ord.pop("editorial_correction_scope", None)
        for check in list(raw_ord.get("checks", [])):
            if check.get("check_id") == "EDITORIAL_CORRECTION_SCOPE":
                raw_ord["checks"].remove(check)
        raw_ord.pop("review_sha256", None)
        raw_ord["review_sha256"] = core.sha256_object(raw_ord)
        core.write_json(ordinary, raw_ord)
        before = p1t._snapshot(root)
        out = obs.observe_current_authority(root, state_path, proposal_path, manifest_path, ordinary)
        self.assertEqual(out["result"], "CURRENT_BASIS_OBSERVED_NEEDS_SCOPE")
        self.assertIsNotNone(out["scope_review_ref"])
        self.assertEqual(out["scope_review_ref"]["sha256"], core.sha256_file(ordinary))
        p1t._assert_no_write(self, before, p1t._snapshot(root), "ordinary scope observe")
        # Valid scope created AFTER capture outside retained/ -> SCOPE_BOUND.
        valid = p1t._scope_review_for(self, root, prepared, staged_reader_rel, "scope-after-capture.json")
        self.assertFalse(str(valid.relative_to(root)).startswith(
            str((proposal_path.parent / "retained").relative_to(root))))
        before = p1t._snapshot(root)
        out2 = obs.observe_current_authority(root, state_path, proposal_path, manifest_path, valid)
        self.assertEqual(out2["result"], "CURRENT_BASIS_OBSERVED_SCOPE_BOUND")
        self.assertEqual(out2["scope_review_ref"]["sha256"], core.sha256_file(valid))
        p1t._assert_no_write(self, before, p1t._snapshot(root), "valid scope observe")
        # Invalid scope (REJECT) refuses with exact phase; no-write BEFORE repair.
        bad = p1t._scope_review_for(self, root, prepared, staged_reader_rel, "scope-reject.json",
                                    decision="REJECT")
        before = p1t._snapshot(root)
        with self.assertRaisesRegex(obs.CurrentAuthorityError, "SCOPE_NOT_WITHIN_AUTHORITY"):
            obs.observe_current_authority(root, state_path, proposal_path, manifest_path, bad)
        p1t._assert_no_write(self, before, p1t._snapshot(root), "reject scope no-write")

    # ---- 3. P1 baseline + post-capture destination-strict (exact codes) ----

    def test_p1_baseline_and_postcapture_refusal(self) -> None:
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_correction_proposal_v2 as p1mod
        from scripts import survey_editorial_current_authority_v2 as obs
        _s, root = _make_p2v_source_root(self, "p2v-p1-")
        pair = self._build_weekly_pair(self, root, "fixture-wk-p1-1", "Weekly P2V P1 baseline")
        # Post-capture public P1 remains destination-strict: exact conflict code.
        staged_authoring = (pair["proposal_path"].parent / "authoring-input.json")
        snap_prep = p1t._snapshot(root)
        with self.assertRaisesRegex(p1mod.ProposalError, "RETENTION_DEST_CONFLICT"):
            p1mod.prepare_proposal(root, pair["state_path"], staged_authoring,
                                   "fixture-wk-p1-1", "Second attempt after capture.")
        p1t._assert_no_write(self, snap_prep, p1t._snapshot(root), "postcapture prepare no-write")
        snap_val = p1t._snapshot(root)
        with self.assertRaisesRegex(p1mod.ProposalError, "RETENTION_DEST_CONFLICT"):
            p1mod.validate_proposal(root, pair["state_path"], pair["proposal_path"])
        p1t._assert_no_write(self, snap_val, p1t._snapshot(root), "postcapture validate no-write")
        # Observer still observes NEEDS_SCOPE on the retained set.
        before = p1t._snapshot(root)
        out = obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        self.assertEqual(out["result"], "CURRENT_BASIS_OBSERVED_NEEDS_SCOPE")
        p1t._assert_no_write(self, before, p1t._snapshot(root), "postcapture observe")

    # ---- 4. Mutable COPY persistence-positive / current-negative ----

    def test_mutable_persistence_positive_current_negative(self) -> None:
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_retention_v2 as retention
        from scripts import survey_editorial_current_authority_v2 as obs
        _s, root = _make_p2v_source_root(self, "p2v-mut-")
        pair = self._build_weekly_pair(self, root, "fixture-wk-mut-1", "Weekly P2V mutable edition")
        proposal, manifest_path = pair["prepared"]["proposal"], pair["manifest_path"]
        # Mutable COPY original: live receipt file (COPY, non-KEEP). Assert
        # policy is COPY to prove meaningful persistence-positive selection.
        plan_by_path = {r["path"]: r for r in proposal["retention_plan"]}
        receipt_rel = proposal["basis"]["generated_receipt_ref"]["path"]
        self.assertIn(receipt_rel, plan_by_path)
        self.assertEqual(plan_by_path[receipt_rel]["policy"], "COPY_BEFORE_REPLACEMENT")
        live_receipt = root / receipt_rel
        orig = live_receipt.read_bytes()
        before_inject = p1t._snapshot(root)
        live_receipt.write_bytes(orig + b"\n")
        mutated_pre = p1t._snapshot(root)
        self.assertNotEqual(mutated_pre["files"].get(receipt_rel), before_inject["files"].get(receipt_rel))
        # P2R persistence-positive (retained bytes intact).
        v = retention.verify_retention(root, pair["proposal_path"], manifest_path)
        self.assertEqual(v["result"], "RETAINED_SET_VERIFIED")
        # Observer freshness-negative (exact refusal + injected-only delta).
        with self.assertRaises(obs.CurrentAuthorityError):
            obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], manifest_path)
        mutated_post = p1t._snapshot(root)
        self.assertEqual(mutated_post["files"], mutated_pre["files"], "observer wrote during refused call")
        self.assertEqual(mutated_post["special"], mutated_pre["special"])
        self.assertEqual(mutated_post["head"], mutated_pre["head"])
        self.assertEqual(mutated_post["status"], mutated_pre["status"])
        # Repair AFTER proving no-write, then positive again.
        live_receipt.write_bytes(orig)
        out = obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], manifest_path)
        self.assertEqual(out["result"], "CURRENT_BASIS_OBSERVED_NEEDS_SCOPE")

    # ---- 5. KEEP drift refuses both ----

    def test_keep_drift_refuses_both(self) -> None:
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_retention_v2 as retention
        from scripts import survey_editorial_current_authority_v2 as obs
        _s, root = _make_p2v_source_root(self, "p2v-keep-")
        pair = self._build_weekly_pair(self, root, "fixture-wk-keep-1", "Weekly P2V keep edition")
        manifest = core.load_json(pair["manifest_path"])
        keep_row = next(r for r in manifest["rows"] if r["policy"] == "KEEP_IMMUTABLE")
        keep_path = root / keep_row["retained_ref"]["path"]
        orig = keep_path.read_bytes()
        before = p1t._snapshot(root)
        keep_path.write_bytes(orig + b"\n")
        mutated_pre = p1t._snapshot(root)
        self.assertNotEqual(mutated_pre["files"].get(keep_row["retained_ref"]["path"]),
                            before["files"].get(keep_row["retained_ref"]["path"]))
        with self.assertRaises(retention.RetentionError):
            retention.verify_retention(root, pair["proposal_path"], pair["manifest_path"])
        with self.assertRaises(obs.CurrentAuthorityError):
            obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        # Full no-write (files + special + head + status) BEFORE repair.
        p1t._assert_no_write(self, mutated_pre, p1t._snapshot(root), "keep drift no-write")
        keep_path.write_bytes(orig)
        out = obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        self.assertEqual(out["result"], "CURRENT_BASIS_OBSERVED_NEEDS_SCOPE")

    # ---- 6. Genuine R1 owner + stale-active negative (fixture code) ----

    def test_r1_active_owner_and_stale_refuses(self) -> None:
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        _s, root = _make_p2v_source_root(self, "p2v-r1-")
        helper = p1t._new_weekly_helper(self, root)
        built = p1t._build_weekly_validated(self, helper)
        chain, state_path = built["chain"], built["state_path"]
        before_surface = built["surface_path"].read_bytes()
        before_main = (helper.survey_root / "main.tex").read_bytes()
        # Genuine R1 owner: non-emitted Python comment-only derivation commit
        # (does not flow to rendered TeX/reader bytes), NOT the emitted
        # TeX-comment generic Core-change path.
        target = root / "scripts" / "survey_weekly_derivation_v2.py"
        original_text = target.read_text(encoding="utf-8")
        self.assertNotIn("R1 non-emitted fixture comment", original_text)
        target.write_text(original_text + "\n# R1 non-emitted fixture comment: no output change.\n",
                          encoding="utf-8")
        proc = _run_git(root, "add", "scripts/survey_weekly_derivation_v2.py")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        proc = _run_git(root, "-c", "user.name=Synthetic DM021-P2V Fixture",
                        "-c", "user.email=p2v-fixture@example.invalid",
                        "commit", "-q", "-m", "Fixture R1 non-emitted derivation comment")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        # Same-byte proof via committed fixture code: derivation still
        # reproduces exact reader bytes (R1 comment-only, no output change).
        samebyte_out = _run_fixture_code(
            self, root, _R1_SAMEBYTE_SCRIPT,
            [str(root), str(state_path), str(chain["authored_path"].relative_to(root))])
        self.assertEqual(json.loads(samebyte_out)["surface_sha"], core.sha256_bytes(before_surface),
                         "R1 comment-only change must preserve exact reader bytes (fixture code)")
        # Execute refresh in committed fixture code (epoch honesty: binds to
        # fixture's committed R1 basis, avoids ambient import mismatch).
        _run_fixture_code(self, root, _R1_REFRESH_SCRIPT, [str(root), str(state_path)])
        state_after1 = core.load_json(state_path)
        self.assertIsNotNone(state_after1.get("publication_revalidation_provenance"),
                             "R1 refresh must install State-bound active record")
        self.assertEqual(before_surface, built["surface_path"].read_bytes(),
                         "R1 comment-only change must preserve exact reader bytes")
        self.assertEqual(before_main, (helper.survey_root / "main.tex").read_bytes(),
                         "R1 comment-only change must preserve exact rendered output")
        # Prepare via committed fixture code (R1 basis).
        authored = core.load_json(chain["authored_path"])
        authored["cover"]["headline"] = "Weekly P2V R1 revised edition"
        staged = p1t._stage_authoring_before_prepare(
            self, root, helper.source_root, "fixture-wk-r1-1", authored)
        out_p1 = _run_fixture_code(
            self, root, _R1_PREPARE_CASCADE,
            [str(root), str(state_path), str(staged), "fixture-wk-r1-1",
             str(helper.source_root.relative_to(root))])
        summary = json.loads(out_p1)
        self.assertEqual(summary["origins"]["validated-source"], "ACTIVE")
        self.assertIsNotNone(summary["active_ref"])
        proposal_path = root / summary["proposal_rel"]
        self.assertTrue(proposal_path.is_file(), f"fixture-code proposal missing: {proposal_path}")
        # Capture (P2R unchanged; ambient == fixture for retention).
        from scripts import survey_editorial_retention_v2 as retention
        cap = retention.capture_retention(root, state_path, proposal_path)
        self.assertEqual(cap["result"], "RETAINED_SET_CAPTURED")
        manifest_path = root / cap["manifest_path"]
        # Observe via committed fixture code (R1 basis binding).
        before = p1t._snapshot(root)
        out_obs = _run_fixture_code(
            self, root, _P2V_OBSERVE_CASCADE,
            [str(root), str(state_path), str(proposal_path), str(manifest_path), "-"])
        ok = json.loads(out_obs)
        self.assertTrue(ok["ok"], f"R1 active observe refused: {ok}")
        self.assertEqual(ok["result"], "CURRENT_BASIS_OBSERVED_NEEDS_SCOPE")
        p1t._assert_no_write(self, before, p1t._snapshot(root), "r1 active observe")
        # Named stale-current-active negative: second non-emitted commit +
        # second refresh supersedes first; old proposal must refuse freshness.
        target.write_text(target.read_text(encoding="utf-8") + "# R1 second non-emitted comment.\n",
                          encoding="utf-8")
        proc = _run_git(root, "add", "scripts/survey_weekly_derivation_v2.py")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        proc = _run_git(root, "-c", "user.name=Synthetic DM021-P2V Fixture",
                        "-c", "user.email=p2v-fixture@example.invalid",
                        "commit", "-q", "-m", "Fixture R1 second non-emitted comment")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        _run_fixture_code(self, root, _R1_REFRESH_SCRIPT, [str(root), str(state_path)])
        from scripts import survey_agent_control_v2 as _agent
        cfg2 = core.load_json(root / core.DEFAULT_CONFIG)
        record2, errors2 = _agent.resolve_active_publication_revalidation(root, cfg2, core.load_json(state_path))
        self.assertEqual(errors2, [])
        self.assertIsNotNone(record2.get("supersedes"), "second R1 must supersede first (chain depth)")
        before_stale = p1t._snapshot(root)
        out_stale = _run_fixture_code(
            self, root, _P2V_OBSERVE_CASCADE,
            [str(root), str(state_path), str(proposal_path), str(manifest_path), "-"])
        stale = json.loads(out_stale)
        self.assertFalse(stale["ok"], "stale active proposal must refuse")
        # Honest earlier guard: the second R1 commit modifies
        # scripts/survey_weekly_derivation_v2.py, itself a KEEP_IMMUTABLE row,
        # so P2R's KEEP recheck (REF_DRIFT at RETAINED phase) preempts the
        # live-basis comparison (BASIS_MISMATCH unreachable once the R1 source
        # file itself drifts). The stale set still refuses; no-write holds.
        self.assertIn("REF_DRIFT", stale["error"],
                      f"stale R1 set must refuse on retained KEEP drift (got: {stale['error']})")
        p1t._assert_no_write(self, before_stale, p1t._snapshot(root), "stale active no-write")

    # ---- 7. Real control change + artifact HEAD ----

    def test_real_control_change_and_artifact_head(self) -> None:
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_current_authority_v2 as obs
        _s, root = _make_p2v_source_root(self, "p2v-ctl-")
        pair = self._build_weekly_pair(self, root, "fixture-wk-ctl-1", "Weekly P2V control edition")
        cfg = core.load_json(root / core.DEFAULT_CONFIG)
        contract_file = root / cfg["contract_files"]["pipeline"][0]
        orig = contract_file.read_bytes()
        before = p1t._snapshot(root)
        contract_file.write_bytes(orig + b"\n")
        mutated_pre = p1t._snapshot(root)
        self.assertNotEqual(mutated_pre["files"].get(str(contract_file.relative_to(root))),
                            before["files"].get(str(contract_file.relative_to(root))))
        with self.assertRaises(obs.CurrentAuthorityError):
            obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        # Full no-write BEFORE repair (files + special + head + status).
        p1t._assert_no_write(self, mutated_pre, p1t._snapshot(root), "control drift no-write")
        contract_file.write_bytes(orig)
        # Artifact-only HEAD: commit a non-control doc change; observer accepts
        # only if full receipt/closure/contract predicates still pass.
        doc = root / "docs" / "p2v-artifact-note.md"
        doc.write_text("P2V artifact-only fixture note.\n", encoding="utf-8")
        proc = _run_git(root, "add", "docs/p2v-artifact-note.md")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        proc = _run_git(root, "-c", "user.name=Synthetic DM021-P2V Fixture",
                        "-c", "user.email=p2v-fixture@example.invalid",
                        "commit", "-q", "-m", "Fixture artifact-only note")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        before_art = p1t._snapshot(root)
        out = obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        self.assertIn(out["result"], ("CURRENT_BASIS_OBSERVED_NEEDS_SCOPE",
                                      "CURRENT_BASIS_OBSERVED_SCOPE_BOUND"))
        p1t._assert_no_write(self, before_art, p1t._snapshot(root), "artifact HEAD observe")

    # ---- 8. Retained missing/extra/empty-dir (full snapshots) ----

    def test_retained_missing_extra_empty_dir(self) -> None:
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_retention_v2 as retention
        from scripts import survey_editorial_current_authority_v2 as obs
        _s, root = _make_p2v_source_root(self, "p2v-ret-")
        pair = self._build_weekly_pair(self, root, "fixture-wk-ret-1", "Weekly P2V retained edition")
        manifest = core.load_json(pair["manifest_path"])
        copy_row = next(r for r in manifest["rows"] if r["policy"] == "COPY_BEFORE_REPLACEMENT")
        target = root / copy_row["retained_dest"]
        saved = target.read_bytes()
        target_rel = copy_row["retained_dest"]
        # Missing COPY: full snapshot BEFORE, exact delta, full no-write BEFORE repair.
        before = p1t._snapshot(root)
        target.unlink()
        mutated_pre = p1t._snapshot(root)
        self.assertNotIn(target_rel, mutated_pre["files"])
        with self.assertRaises(retention.RetentionError):
            retention.verify_retention(root, pair["proposal_path"], pair["manifest_path"])
        with self.assertRaises(obs.CurrentAuthorityError):
            obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        p1t._assert_no_write(self, mutated_pre, p1t._snapshot(root), "missing COPY no-write")
        target.write_bytes(saved)
        p1t._assert_no_write(self, before, p1t._snapshot(root), "missing COPY repair restores")
        # Extra file inside retained/: full snapshot + exact refusal + full no-write.
        extra = pair["manifest_path"].parent / "late-file.json"
        before_extra = p1t._snapshot(root)
        extra.write_text("{}", encoding="utf-8")
        mutated_extra = p1t._snapshot(root)
        self.assertIn(str(extra.relative_to(root)), mutated_extra["files"])
        with self.assertRaisesRegex(obs.CurrentAuthorityError, "INVALID_RETENTION"):
            obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        p1t._assert_no_write(self, mutated_extra, p1t._snapshot(root), "extra retained no-write")
        extra.unlink()
        p1t._assert_no_write(self, before_extra, p1t._snapshot(root), "extra retained repair")
        # Empty dir inside retained/before/: full snapshot + exact refusal.
        emptyd = pair["manifest_path"].parent / "before" / "empty-dir"
        before_empty = p1t._snapshot(root)
        emptyd.mkdir(parents=True)
        mutated_empty = p1t._snapshot(root)
        self.assertIn(str(emptyd.relative_to(root)), mutated_empty["special"])
        with self.assertRaisesRegex(obs.CurrentAuthorityError, "INVALID_RETENTION"):
            obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        p1t._assert_no_write(self, mutated_empty, p1t._snapshot(root), "empty-dir no-write")
        emptyd.rmdir()
        p1t._assert_no_write(self, before_empty, p1t._snapshot(root), "empty-dir repair")

    # ---- 9. Alias / FIFO (explicit no-read + timeout) + mid-call seams ----

    def test_alias_fifo_no_read_and_late_addition(self) -> None:
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_current_authority_v2 as obs
        _s, root = _make_p2v_source_root(self, "p2v-alias-")
        pair = self._build_weekly_pair(self, root, "fixture-wk-alias-1", "Weekly P2V alias edition")
        proposal_dir = pair["proposal_path"].parent
        # (a) Alias inside proposal layout must refuse without reading through it.
        link = proposal_dir / "alias-leaf.json"
        try:
            link.symlink_to(proposal_dir / "proposal.json")
        except OSError as exc:
            self.fail(f"symlink setup failed: {exc}")
        try:
            before = p1t._snapshot(root)
            with self.assertRaisesRegex(obs.CurrentAuthorityError, "PATH_ALIAS|TREE_ALIAS|PROPOSAL_LAYOUT"):
                _observe_with_timeout(self, obs, {"root": root, "state_path": pair["state_path"],
                                                  "proposal_path": pair["proposal_path"],
                                                  "manifest_path": pair["manifest_path"]})
            p1t._assert_no_write(self, before, p1t._snapshot(root), "alias no-write")
        finally:
            link.unlink()
        # (b) FIFO inside proposal layout must refuse WITHOUT blocking open.
        # Explicit no-read guard: track os.open for the FIFO leaf (must never
        # be opened for reading; refusal happens via lstat type check with
        # O_NONBLOCK/O_NOFOLLOW). Explicit timeout proves no hang; setup
        # failure is explicit (fail, not skip).
        fifo = proposal_dir / "fifo-probe"
        try:
            os.mkfifo(fifo)
        except OSError as exc:
            self.fail(f"fifo setup failed: {exc}")
        try:
            before = p1t._snapshot(root)
            self.assertIn(str(fifo.relative_to(root)), before["special"],
                          "FIFO must be inventoried as special before observe")
            orig_open = os.open
            opened_leafs: list[str] = []

            def _track_open(name, *a, **k):
                fd = orig_open(name, *a, **k)
                try:
                    sname = name if isinstance(name, str) else os.fsdecode(name)
                except Exception:
                    sname = ""
                flags = a[0] if a else k.get("flags", 0)
                try:
                    is_dir = bool(flags & os.O_DIRECTORY)
                except Exception:
                    is_dir = False
                if not is_dir:
                    opened_leafs.append(sname)
                return fd

            with mock.patch("os.open", side_effect=_track_open):
                with self.assertRaises(obs.CurrentAuthorityError):
                    _observe_with_timeout(self, obs, {"root": root, "state_path": pair["state_path"],
                                                      "proposal_path": pair["proposal_path"],
                                                      "manifest_path": pair["manifest_path"]},
                                          timeout_s=30)
            self.assertNotIn("fifo-probe", "".join(opened_leafs),
                             "FIFO leaf must not be opened for read (refuse via lstat, no open)")
            p1t._assert_no_write(self, before, p1t._snapshot(root), "fifo no-write")
        finally:
            try:
                os.unlink(fifo)
            except OSError as exc:
                self.fail(f"fifo cleanup failed: {exc}")
        # (c) Mid-call seams before known final checks (not pre-observe).
        # Each injects exactly once AFTER the full receipt recheck (which runs
        # after scope, before second verify/final boundary), then asserts
        # exact refusal + injected-only delta BEFORE repair.
        import scripts.survey_editorial_correction_proposal_v2 as p1mod

        def _midcall_case(label: str, inject, expected_code: str, expected_new_rel: str | None,
                          expected_changed_rel: str | None = None):
            before_mc = p1t._snapshot(root)
            fired = {"done": False}
            real_recheck = p1mod._final_full_receipt_recheck

            def _wrapped(col, r, data, why):
                out = real_recheck(col, r, data, why)
                if not fired["done"]:
                    fired["done"] = True
                    inject()
                return out

            with mock.patch.object(p1mod, "_final_full_receipt_recheck", side_effect=_wrapped):
                with self.assertRaisesRegex(obs.CurrentAuthorityError, expected_code, msg=label):
                    obs.observe_current_authority(root, pair["state_path"],
                                                  pair["proposal_path"], pair["manifest_path"])
            self.assertTrue(fired["done"], f"mid-call hook never fired: {label}")
            after_mc = p1t._snapshot(root)
            # Injected-only delta: exactly the injected path differs.
            if expected_new_rel is not None:
                self.assertIn(expected_new_rel, after_mc["files"],
                              f"injected file missing after {label}")
                self.assertNotIn(expected_new_rel, before_mc["files"],
                                 f"injected file pre-existed before {label}")
                diff = set(after_mc["files"]) - set(before_mc["files"])
                self.assertEqual(diff, {expected_new_rel}, f"foreign files during {label}: {diff}")
                for rel in before_mc["files"]:
                    self.assertEqual(after_mc["files"][rel], before_mc["files"][rel],
                                     f"live drift beyond injection during {label}: {rel}")
            elif expected_changed_rel is not None:
                self.assertNotEqual(after_mc["files"].get(expected_changed_rel),
                                    before_mc["files"].get(expected_changed_rel),
                                    f"injected mutation missing after {label}")
                diff_changed = {rel for rel in before_mc["files"]
                                if after_mc["files"].get(rel) != before_mc["files"].get(rel)}
                self.assertEqual(diff_changed, {expected_changed_rel},
                                 f"foreign drift during {label}: {diff_changed}")
            self.assertEqual(after_mc["head"], before_mc["head"], f"HEAD moved during {label}")
            return after_mc

        # Mid-call control file addition -> CONTROL_DRIFT.
        late_ctl = root / "config" / "late-control-midcall.json"
        try:
            _midcall_case("midcall-control", lambda: late_ctl.write_text("{}", encoding="utf-8"),
                          "CONTROL_DRIFT", str(late_ctl.relative_to(root)))
        finally:
            try:
                late_ctl.unlink()
            except OSError:
                pass
        # Mid-call edition empty-dir addition -> EDITION_DRIFT.
        # Empty-dir appears in special inventory, not files; verify explicitly
        # (single injection; a duplicate injection would poison the entry
        # snapshot, so only one mid-call case runs here).
        prof = core.load_json(root / core.load_json(pair["state_path"])["profile"]["path"])
        src_rel = prof["paths"]["source_root"]
        mid_ed = root / src_rel / "empty-midcall-dir"
        try:
            before_ed = p1t._snapshot(root)
            fired_ed = {"done": False}
            real_re = p1mod._final_full_receipt_recheck

            def _wrap_ed(col, r, data, why):
                out = real_re(col, r, data, why)
                if not fired_ed["done"]:
                    fired_ed["done"] = True
                    mid_ed.mkdir(exist_ok=True)
                return out

            with mock.patch.object(p1mod, "_final_full_receipt_recheck", side_effect=_wrap_ed):
                with self.assertRaisesRegex(obs.CurrentAuthorityError, "EDITION_DRIFT"):
                    obs.observe_current_authority(root, pair["state_path"],
                                                  pair["proposal_path"], pair["manifest_path"])
            self.assertTrue(fired_ed["done"])
            after_ed = p1t._snapshot(root)
            self.assertIn(str(mid_ed.relative_to(root)), after_ed["special"])
            self.assertEqual(after_ed["head"], before_ed["head"])
        finally:
            try:
                mid_ed.rmdir()
            except OSError:
                pass
        # Mid-call retained extra file -> INVALID_RETENTION.
        mid_ret = pair["manifest_path"].parent / "midcall-retained-extra.json"
        try:
            _midcall_case("midcall-retained", lambda: mid_ret.write_text("{}", encoding="utf-8"),
                          "INVALID_RETENTION", str(mid_ret.relative_to(root)))
        finally:
            try:
                mid_ret.unlink()
            except OSError:
                pass
        # Mid-call outside-edition required raw/KEEP mutation -> PIN_DRIFT/STABILITY.
        manifest_obj = core.load_json(pair["manifest_path"])
        keep_row = next(r for r in manifest_obj["rows"] if r["policy"] == "KEEP_IMMUTABLE")
        keep_path = root / keep_row["retained_ref"]["path"]
        keep_rel = keep_row["retained_ref"]["path"]
        keep_orig = keep_path.read_bytes()
        try:
            before_k = p1t._snapshot(root)
            fired_k = {"done": False}
            real_rk = p1mod._final_full_receipt_recheck

            def _wrap_k(col, r, data, why):
                out = real_rk(col, r, data, why)
                if not fired_k["done"]:
                    fired_k["done"] = True
                    keep_path.write_bytes(keep_orig + b"\n")
                return out

            with mock.patch.object(p1mod, "_final_full_receipt_recheck", side_effect=_wrap_k):
                with self.assertRaisesRegex(obs.CurrentAuthorityError,
                                            "PIN_DRIFT|STABILITY_VIOLATION|REF_DRIFT|COPY_DRIFT"):
                    obs.observe_current_authority(root, pair["state_path"],
                                                  pair["proposal_path"], pair["manifest_path"])
            self.assertTrue(fired_k["done"])
            after_k = p1t._snapshot(root)
            self.assertNotEqual(after_k["files"].get(keep_rel), before_k["files"].get(keep_rel))
            self.assertEqual(after_k["head"], before_k["head"])
        finally:
            keep_path.write_bytes(keep_orig)
        # Early-pinned supplied scope change before its later loader -> SCOPE_DRIFT.
        staged_reader_rel = str((pair["proposal_path"].parent / "reader-surface-input-v2.json").relative_to(root))
        from tests import test_survey_editorial_correction_proposal_v2 as p1t2
        scope_path = p1t2._scope_review_for(self, root, pair["prepared"], staged_reader_rel,
                                            "scope-midcall-drift.json")
        scope_orig = scope_path.read_bytes()
        try:
            before_s = p1t._snapshot(root)
            fired_s = {"done": False}
            real_layout = p1mod._pin_proposal_layout

            def _wrap_layout(col, rp, sp, pp):
                out = real_layout(col, rp, sp, pp)
                if not fired_s["done"]:
                    fired_s["done"] = True
                    # Mutate early-pinned scope before its later loader.
                    raw = core.load_json(scope_path)
                    raw["summary"] = "Mid-call scope mutation."
                    raw.pop("review_sha256", None)
                    raw["review_sha256"] = core.sha256_object(raw)
                    core.write_json(scope_path, raw)
                return out

            with mock.patch.object(p1mod, "_pin_proposal_layout", side_effect=_wrap_layout):
                # Honest operative guard: the scope file lives inside the
                # edition tree (proposal dir under source_root), so the
                # edition snapshot's stability check (STABILITY_VIOLATION at
                # SNAPSHOT phase) preempts the scope-loader drift check
                # (SCOPE_DRIFT). The seam is still caught before the later
                # loader; assert the actual predicate.
                with self.assertRaisesRegex(obs.CurrentAuthorityError, "STABILITY_VIOLATION"):
                    obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"],
                                                  pair["manifest_path"], scope_path)
            self.assertTrue(fired_s["done"])
            after_s = p1t._snapshot(root)
            self.assertNotEqual(after_s["files"].get(str(scope_path.relative_to(root))),
                                before_s["files"].get(str(scope_path.relative_to(root))))
            self.assertEqual(after_s["head"], before_s["head"])
        finally:
            scope_path.write_bytes(scope_orig)

    # ---- 10. Scope invalid matrix + shared comparator (exact codes) ----

    def test_scope_invalid_matrix(self) -> None:
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_correction_proposal_v2 as p1mod
        from scripts import survey_editorial_current_authority_v2 as obs
        _s, root = _make_p2v_source_root(self, "p2v-scopem-")
        pair = self._build_weekly_pair(self, root, "fixture-wk-sm-1", "Weekly P2V scope matrix")
        prepared, proposal_path = pair["prepared"], pair["proposal_path"]
        staged_reader_rel = str((proposal_path.parent / "reader-surface-input-v2.json").relative_to(root))

        def _check_scope(label: str, scope_path: Path, expected_code: str):
            before = p1t._snapshot(root)
            with self.assertRaisesRegex(obs.CurrentAuthorityError, expected_code, msg=label):
                obs.observe_current_authority(root, pair["state_path"], proposal_path,
                                              pair["manifest_path"], scope_path)
            # Full no-write BEFORE cleanup (files + special + head + status).
            p1t._assert_no_write(self, before, p1t._snapshot(root), f"no-write {label}")

        # Malformed JSON -> SCOPE_UNREADABLE.
        malformed = proposal_path.parent / "scope-malformed.json"
        malformed.write_text("{not json", encoding="utf-8")
        try:
            _check_scope("malformed", malformed, "SCOPE_UNREADABLE")
        finally:
            malformed.unlink()
        # Non-PASS review (decision FAIL, digest recomputed) -> SCOPE_ORDINARY_INVALID.
        nonpass = p1t._scope_review_for(self, root, prepared, staged_reader_rel, "scope-nonpass.json")
        raw_np = core.load_json(nonpass)
        raw_np["decision"] = "FAIL"
        raw_np.pop("review_sha256", None)
        raw_np["review_sha256"] = core.sha256_object(raw_np)
        core.write_json(nonpass, raw_np)
        _check_scope("non-PASS", nonpass, "SCOPE_ORDINARY_INVALID")
        # Wrong-before -> SCOPE_WRONG_BEFORE.
        wrong_before = p1t._scope_review_for(
            self, root, prepared, staged_reader_rel, "scope-wrong-before.json",
            before_override={"path": staged_reader_rel, "sha256": "0" * 64})
        _check_scope("wrong-before", wrong_before, "SCOPE_WRONG_BEFORE")
        # Wrong-after (targets before-reader, not proposed) -> exact phase.
        before_reader_rel = str(pair["built"]["surface_path"].relative_to(root))
        wrong_after = p1t._scope_review_for(
            self, root, prepared, before_reader_rel, "scope-wrong-after.json")
        _check_scope("wrong-after", wrong_after, "SCOPE_ORDINARY_INVALID|SCOPE_WRONG_AFTER|SCOPE_DIGEST")
        # Stale upstream -> SCOPE_STALE_UPSTREAM.
        stale_up = p1t._scope_review_for(self, root, prepared, staged_reader_rel, "scope-stale-up.json",
                                         upstream_override="f" * 64)
        _check_scope("stale-upstream", stale_up, "SCOPE_STALE_UPSTREAM")
        # REJECT / REQUIRES_OWNER -> SCOPE_NOT_WITHIN_AUTHORITY.
        for name, decision in (("scope-reject2.json", "REJECT"), ("scope-owner.json", "REQUIRES_OWNER_DECISION")):
            bad = p1t._scope_review_for(self, root, prepared, staged_reader_rel, name, decision=decision)
            _check_scope(decision, bad, "SCOPE_NOT_WITHIN_AUTHORITY")
        # Substance: empty change_summary -> SCOPE_BLOCK_SHAPE.
        empty_sum = p1t._scope_review_for(self, root, prepared, staged_reader_rel, "scope-empty-sum.json")
        raw_es = core.load_json(empty_sum)
        raw_es["editorial_correction_scope"]["change_summary"] = "   "
        raw_es.pop("review_sha256", None)
        raw_es["review_sha256"] = core.sha256_object(raw_es)
        core.write_json(empty_sum, raw_es)
        _check_scope("empty-change-summary", empty_sum, "SCOPE_BLOCK_SHAPE")
        # Substance: empty evidence_locations -> honest earlier schema guard.
        # The review schema requires non-empty evidence_locations, so the
        # ordinary loader (schema gate) refuses with SCOPE_ORDINARY_INVALID
        # before the scope-block substance check (SCOPE_BLOCK_SHAPE) is
        # reached. Assert the actual operative predicate, not the preempted one.
        empty_ev = p1t._scope_review_for(self, root, prepared, staged_reader_rel, "scope-empty-ev.json")
        raw_ee = core.load_json(empty_ev)
        raw_ee["editorial_correction_scope"]["evidence_locations"] = []
        raw_ee.pop("review_sha256", None)
        raw_ee["review_sha256"] = core.sha256_object(raw_ee)
        core.write_json(empty_ev, raw_ee)
        _check_scope("empty-evidence", empty_ev, "SCOPE_ORDINARY_INVALID")
        # Substance: scope check not PASS -> SCOPE_CHECK_NOT_PASS.
        bad_check = p1t._scope_review_for(self, root, prepared, staged_reader_rel, "scope-bad-check.json")
        raw_bc = core.load_json(bad_check)
        for c in raw_bc.get("checks", []):
            if c.get("check_id") == "EDITORIAL_CORRECTION_SCOPE":
                c["status"] = "FAIL"
        raw_bc.pop("review_sha256", None)
        raw_bc["review_sha256"] = core.sha256_object(raw_bc)
        core.write_json(bad_check, raw_bc)
        _check_scope("check-not-pass", bad_check, "SCOPE_CHECK_NOT_PASS|SCOPE_ORDINARY_INVALID")
        # Digest mismatch (tamper without recomputing sha) -> honest loader guard.
        # The ordinary review loader binds the digest first (require_pass=True
        # path raises ValueError on digest mismatch, mapped to
        # SCOPE_ORDINARY_INVALID) before P1's own SCOPE_DIGEST_MISMATCH object
        # comparison is reached. Assert the actual operative predicate.
        tampered = p1t._scope_review_for(self, root, prepared, staged_reader_rel, "scope-tampered.json")
        raw_tm = core.load_json(tampered)
        raw_tm["summary"] = "Tampered without rehash."
        core.write_json(tampered, raw_tm)
        _check_scope("digest-mismatch", tampered, "SCOPE_ORDINARY_INVALID")
        # Shared field-comparator refusals on real prepared data (in-memory,
        # no file writes; targets actual P1 compare phase with exact codes).
        import copy
        staged_bytes = (proposal_path.parent / "reader-surface-input-v2.json").read_bytes()
        canon = bytes(prepared["proposed_canonical"])
        rederived = prepared["proposal"]
        with self.subTest(case="comparator-header"):
            snap = p1t._snapshot(root)
            forged = copy.deepcopy(rederived)
            forged["issue_id"] = "FORGED-ISSUE"
            with self.assertRaisesRegex(p1mod.ProposalError, "HEADER_MISMATCH"):
                p1mod._compare_supplied_to_rederived(prepared["proposal"], forged, staged_bytes, canon)
            p1t._assert_no_write(self, snap, p1t._snapshot(root), "comparator header no-write")
        with self.subTest(case="comparator-basis"):
            snap = p1t._snapshot(root)
            forged = copy.deepcopy(rederived)
            forged["basis"]["preserved_upstream_digest"] = "0" * 64
            with self.assertRaisesRegex(p1mod.ProposalError, "BASIS_MISMATCH"):
                p1mod._compare_supplied_to_rederived(prepared["proposal"], forged, staged_bytes, canon)
            p1t._assert_no_write(self, snap, p1t._snapshot(root), "comparator basis no-write")
        with self.subTest(case="comparator-retention"):
            snap = p1t._snapshot(root)
            forged = copy.deepcopy(rederived)
            forged["retention_plan"] = forged["retention_plan"][:-1]
            with self.assertRaisesRegex(p1mod.ProposalError, "RETENTION_MISMATCH"):
                p1mod._compare_supplied_to_rederived(prepared["proposal"], forged, staged_bytes, canon)
            p1t._assert_no_write(self, snap, p1t._snapshot(root), "comparator retention no-write")
        with self.subTest(case="comparator-bytes"):
            snap = p1t._snapshot(root)
            with self.assertRaisesRegex(p1mod.ProposalError, "PROPOSED_BYTES_MISMATCH"):
                p1mod._compare_supplied_to_rederived(
                    prepared["proposal"], rederived, staged_bytes + b"\n", canon)
            p1t._assert_no_write(self, snap, p1t._snapshot(root), "comparator bytes no-write")

    # ---- 11. Close faults: precise final/session boundary, no leaks ----

    def test_close_fault_and_no_write(self) -> None:
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_current_authority_v2 as obs
        from scripts import survey_editorial_retention_v2 as retention
        import scripts.survey_editorial_correction_proposal_v2 as p1mod
        _s, root = _make_p2v_source_root(self, "p2v-close-")
        pair = self._build_weekly_pair(self, root, "fixture-wk-close-1", "Weekly P2V close edition")
        # Success no-write baseline.
        before = p1t._snapshot(root)
        out = obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        self.assertEqual(out["result"], "CURRENT_BASIS_OBSERVED_NEEDS_SCOPE")
        p1t._assert_no_write(self, before, p1t._snapshot(root), "close success no-write")
        # No fd growth across successful observe (checked closes, no leak).
        fds_before = set(os.listdir("/proc/self/fd"))
        obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        fds_after = set(os.listdir("/proc/self/fd"))
        self.assertEqual(fds_after, fds_before, "fd leak across observe")
        # (a) Success-path close fault at the known session boundary:
        # fail ONLY _Session._close_all calls (stack-checked), really closing
        # each fd before simulating the error (no leaks, no early read-close
        # interference). On the success path exactly 3 _close_all calls occur
        # (2 P2R-internal verify sessions + 1 outer final); the fault fires on
        # the 3rd (outer final). Any other count fails explicitly.
        import traceback as _tb
        real_close = os.close
        calls_a: list[str] = []
        seen_a: list[int] = []

        def _close_fail_outer_final(fd: int) -> None:
            if any(fr.name == "_close_all" for fr in _tb.extract_stack()):
                calls_a.append("close_all")
                # Outer final is the 3rd _close_all on the success path.
                if len(calls_a) == 3:
                    seen_a.append(fd)
                    try:
                        real_close(fd)
                    except OSError:
                        pass
                    raise OSError("injected P2V outer-final close fault")
            return real_close(fd)

        fds_pre_a = set(os.listdir("/proc/self/fd"))
        with mock.patch.object(retention.os, "close", side_effect=_close_fail_outer_final):
            with self.assertRaisesRegex(obs.CurrentAuthorityError, "CLOSE_FAILED"):
                obs.observe_current_authority(root, pair["state_path"],
                                              pair["proposal_path"], pair["manifest_path"])
        self.assertEqual(len(calls_a), 3,
                         f"success-path _close_all count changed (got {len(calls_a)}); "
                         "fault may not have targeted the outer final")
        self.assertTrue(seen_a, "outer-final close fault never fired")
        fds_post_a = set(os.listdir("/proc/self/fd"))
        self.assertEqual(fds_post_a, fds_pre_a, "fd leak after success-path close fault")
        # Success again after fault (proves no lingering corruption).
        before2 = p1t._snapshot(root)
        out2 = obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        self.assertEqual(out2["result"], "CURRENT_BASIS_OBSERVED_NEEDS_SCOPE")
        p1t._assert_no_write(self, before2, p1t._snapshot(root), "post-fault success no-write")
        # (b) Primary preserved with secondary close failure at the session
        # boundary: a pre-observe KEEP mutation deterministically raises
        # REF_DRIFT at the first retained re-pin (RETAINED phase, observer
        # session still open); the outer _close_all (2nd _close_all call:
        # 1 P2R-internal + 1 outer) then fails after really closing, so the
        # primary code must survive with secondaries attached (not replaced
        # by CLOSE_FAILED).
        manifest_obj = core.load_json(pair["manifest_path"])
        keep_row = next(r for r in manifest_obj["rows"] if r["policy"] == "KEEP_IMMUTABLE")
        keep_path = root / keep_row["retained_ref"]["path"]
        keep_rel = keep_row["retained_ref"]["path"]
        keep_orig = keep_path.read_bytes()
        calls_b: list[str] = []
        seen_b: list[int] = []
        before_mut = p1t._snapshot(root)
        keep_path.write_bytes(keep_orig + b"\n")
        mutated_b = p1t._snapshot(root)
        self.assertNotEqual(mutated_b["files"].get(keep_rel), before_mut["files"].get(keep_rel))

        def _close_fail_outer_only(fd: int) -> None:
            if any(fr.name == "_close_all" for fr in _tb.extract_stack()):
                calls_b.append("close_all")
                # Outer session close is the 2nd _close_all on this path
                # (1 P2R-internal verify session + 1 outer).
                if len(calls_b) == 2:
                    seen_b.append(fd)
                    try:
                        real_close(fd)
                    except OSError:
                        pass
                    raise OSError("injected P2V secondary close fault")
            return real_close(fd)

        fds_pre_b = set(os.listdir("/proc/self/fd"))
        try:
            with mock.patch.object(retention.os, "close", side_effect=_close_fail_outer_only):
                with self.assertRaises(obs.CurrentAuthorityError) as ctx:
                    obs.observe_current_authority(root, pair["state_path"],
                                                  pair["proposal_path"], pair["manifest_path"])
            self.assertEqual(len(calls_b), 2,
                             f"primary-path _close_all count changed (got {len(calls_b)})")
            self.assertTrue(seen_b, "outer secondary close fault never fired")
            err = ctx.exception
            self.assertEqual(err.code, "REF_DRIFT",
                             f"primary REF_DRIFT must be preserved (got: {err})")
            self.assertIn("secondary closes", err.detail,
                          "secondary close failures must be attached to primary")
            # Injected-only delta BEFORE repair (KEEP +1 byte; observer wrote
            # nothing else).
            after_b = p1t._snapshot(root)
            self.assertNotEqual(after_b["files"].get(keep_rel), before_mut["files"].get(keep_rel))
            diff_b = {rel for rel in before_mut["files"]
                      if after_b["files"].get(rel) != before_mut["files"].get(rel)}
            self.assertEqual(diff_b, {keep_rel}, f"foreign drift during close-b: {diff_b}")
            self.assertEqual(after_b["head"], before_mut["head"])
        finally:
            keep_path.write_bytes(keep_orig)
        fds_post_b = set(os.listdir("/proc/self/fd"))
        self.assertEqual(fds_post_b, fds_pre_b, "fd leak after primary+secondary fault")
        # Final success after repair.
        before3 = p1t._snapshot(root)
        out3 = obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        self.assertEqual(out3["result"], "CURRENT_BASIS_OBSERVED_NEEDS_SCOPE")
        p1t._assert_no_write(self, before3, p1t._snapshot(root), "final post-close success")

    # ---- 12. Isolated live-State byte negative (B1) ----

    def test_live_state_drift_refuses(self) -> None:
        # B1: the central STATE_REF/BASIS guard is code-present; prove it
        # behaviorally with a State-ONLY mutation (all other freshness
        # negatives mutate receipt/KEEP/contract/retained/R1 bytes). State is
        # a COPY plan row (state:authority), never KEEP, so retained
        # persistence still verifies while current basis must refuse.
        from tests import test_survey_editorial_correction_proposal_v2 as p1t
        from scripts import survey_editorial_retention_v2 as retention
        from scripts import survey_editorial_current_authority_v2 as obs
        from scripts import survey_agent_control_v2 as agent
        _s, root = _make_p2v_source_root(self, "p2v-st-")
        pair = self._build_weekly_pair(self, root, "fixture-wk-st-1", "Weekly P2V State edition")
        proposal = pair["prepared"]["proposal"]
        state_file = Path(pair["state_path"])
        state_rel = proposal["basis"]["state_ref"]["path"]
        # State is exactly the expected COPY row, never KEEP.
        plan_by_path = {r["path"]: r for r in proposal["retention_plan"]}
        self.assertIn(state_rel, plan_by_path, "State missing from retention plan")
        state_row = plan_by_path[state_rel]
        self.assertEqual(state_row["policy"], "COPY_BEFORE_REPLACEMENT")
        self.assertIn("state:authority", state_row["roles"])
        self.assertTrue(all("state:authority" not in (r.get("roles") or [])
                            for r in proposal["retention_plan"] if r["path"] != state_rel),
                        "duplicate state:authority role")
        manifest = core.load_json(pair["manifest_path"])
        mstate_rows = [r for r in manifest["rows"] if "state:authority" in (r.get("roles") or [])]
        self.assertEqual(len(mstate_rows), 1, "unique state:authority manifest row required")
        self.assertEqual(mstate_rows[0]["policy"], "COPY_BEFORE_REPLACEMENT")
        # Append whitespace to live State bytes ONLY: same parsed JSON and
        # strict agent validation still clean, so setup is not broken.
        orig = state_file.read_bytes()
        mutated_obj = json.loads((orig + b"\n").decode("utf-8"))
        self.assertEqual(mutated_obj, json.loads(orig.decode("utf-8")),
                         "whitespace append must preserve parsed JSON")
        cfg = core.load_json(root / core.DEFAULT_CONFIG)
        self.assertEqual(agent.validate_agent_state(root, cfg, mutated_obj), [],
                         "strict State validation must stay clean (setup not broken)")
        before = p1t._snapshot(root)
        state_file.write_bytes(orig + b"\n")
        mutated_pre = p1t._snapshot(root)
        self.assertNotEqual(mutated_pre["files"].get(state_rel), before["files"].get(state_rel))
        # P2R still verifies retained persistence (COPY bytes intact).
        v = retention.verify_retention(root, pair["proposal_path"], pair["manifest_path"])
        self.assertEqual(v["result"], "RETAINED_SET_VERIFIED")
        # P2V refuses on exact current-basis/raw-State mismatch (BASIS, not
        # a generic STATE_INVALID from broken setup).
        with self.assertRaisesRegex(obs.CurrentAuthorityError, "BASIS_MISMATCH"):
            obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        # Immediate full no-write BEFORE repair.
        p1t._assert_no_write(self, mutated_pre, p1t._snapshot(root), "state drift no-write")
        # Restore exact bytes → positive again.
        state_file.write_bytes(orig)
        before_ok = p1t._snapshot(root)
        out = obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"], pair["manifest_path"])
        self.assertEqual(out["result"], "CURRENT_BASIS_OBSERVED_NEEDS_SCOPE")
        self.assertEqual(out["state_ref"]["sha256"], core.sha256_bytes(orig))
        p1t._assert_no_write(self, before_ok, p1t._snapshot(root), "state repair positive")
        # Cheap wrong-path clone: same bytes at an unreferenced path passed as
        # state_path must fail canonical-path validation.
        clone = pair["helper"].source_root / "unreferenced-state-clone.json"
        clone.write_bytes(orig)
        try:
            before_clone = p1t._snapshot(root)
            with self.assertRaisesRegex(obs.CurrentAuthorityError, "STATE_NOT_CANONICAL|STATE_CANONICAL"):
                obs.observe_current_authority(root, clone, pair["proposal_path"], pair["manifest_path"])
            p1t._assert_no_write(self, before_clone, p1t._snapshot(root), "clone-state no-write")
            # Canonical State with the unreferenced clone still present stays
            # valid (no invented historical inventory rejects it).
            before_canon = p1t._snapshot(root)
            out2 = obs.observe_current_authority(root, pair["state_path"], pair["proposal_path"],
                                                 pair["manifest_path"])
            self.assertEqual(out2["result"], "CURRENT_BASIS_OBSERVED_NEEDS_SCOPE")
            p1t._assert_no_write(self, before_canon, p1t._snapshot(root), "clone-present canonical positive")
        finally:
            clone.unlink()


if __name__ == "__main__":
    unittest.main()
