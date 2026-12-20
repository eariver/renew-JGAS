#!/usr/bin/env python3
"""Prior-artifact typed reader repair — focused public-path verification.

Selected fix only: survey_stage_validation_v2._prior_artifacts typed dispatch
via agent._validate_checkpoint_record PREARCH branch (no LIVE resolve_active).
Uses genuine HIGH-adopted PREARCH EVIDENCE_REVIEWED + 7 writer outputs, then
public validate_stage -> CORE report -> build/advance Selection -> validate Arch
-> build/advance Arch pending Human. Weekly + Thematic in new synth DBs (own
epoch, no 480 literal reuse, no State repin). No manual CORE report, no fake
validators (unittest.mock allowed only as non-authority fault-injection probe
wrapping ORIGINAL, never replacing validators with PASS).
Old code would refuse public Selection with 'from_state' required property.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import survey_production_v2 as core
from scripts import survey_research_authority_v2 as low


def _sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(core.json_bytes(payload))


def _adopted_prearch_with_outputs(testcase: unittest.TestCase, research_profile: str, tag: str):
    """Genuine HIGH adopt + 7 writer outputs via inspected DM022 helpers."""
    from tests import test_dm022_full_lifecycle_v2 as full_mod
    from scripts import survey_prearchitecture_acceptance_v2 as high
    helper = full_mod.Dm022FullLifecycleWitnessTests(methodName="test_weekly_dm022_to_selection_stage")
    testcase.addCleanup(helper.doCleanups)
    chain = helper._chain_root(research_profile)
    helper._materialize_production_discovery_acceptance(chain)
    state_abs = helper._make_evidence_reviewed_state(chain)
    root = chain["root"]
    cfg = chain["cfg"]
    discovery_id = chain.get("discovery_id", "target-source")
    revision_id = f"rev-priorfix-{tag}-{research_profile.lower()}"
    out, _, decision_path = helper._prepare_and_decide(chain, state_abs, revision_id, [discovery_id])
    rev_rel = out["revision_root"]
    adopted = high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
    testcase.assertEqual(adopted.get("status"), "ADOPTED")
    four = low.resolve_research_authority(root, state_abs)
    testcase.assertEqual(four.get("family"), "PREARCH")
    from scripts import survey_screening_v2 as scm
    disc_records = scm.read_jsonl(chain["discovery_path"])
    dids = {r["discovery_id"] for r in disc_records}
    input_path = helper._build_selection_input(root, chain["issue_id"], dids, f"priorfix-{tag}", research_profile)
    source_root = helper._source_root_of(chain)
    from scripts import run_selection_architecture_v2_interactive as runmod
    result = runmod.run(root, state_abs, input_path)
    testcase.assertEqual(result.get("review_readiness"), "READY_FOR_ARCHITECTURE_REVIEW")
    for rel in ("candidate-matrix-v2.json", "candidate-selection-v2.json", "architecture-v2.json",
                "architecture-review-summary-v2.json", "architecture-review-attention-v2.json",
                "orchestration/v2/interactive/selection-architecture-input.json",
                "orchestration/v2/interactive/selection-architecture-audit.json"):
        testcase.assertTrue((source_root / rel).is_file(), f"missing output {rel}")
    return helper, chain, state_abs, root, source_root, input_path


def _legacy_with_outputs(testcase: unittest.TestCase, research_profile: str, tag: str):
    from tests import test_dm022_full_lifecycle_v2 as full_mod
    helper = full_mod.Dm022FullLifecycleWitnessTests(methodName="test_weekly_dm022_to_selection_stage")
    testcase.addCleanup(helper.doCleanups)
    chain = helper._chain_root(research_profile)
    helper._materialize_production_discovery_acceptance(chain)
    state_abs = helper._make_evidence_reviewed_state(chain)
    root = chain["root"]
    four = low.resolve_research_authority(root, state_abs)
    testcase.assertEqual(four.get("family"), "LEGACY")
    from scripts import survey_screening_v2 as scm
    disc_records = scm.read_jsonl(chain["discovery_path"])
    dids = {r["discovery_id"] for r in disc_records}
    input_path = helper._build_selection_input(root, chain["issue_id"], dids, f"priorfix-leg-{tag}", research_profile)
    source_root = helper._source_root_of(chain)
    from scripts import run_selection_architecture_v2_interactive as runmod
    result = runmod.run(root, state_abs, input_path)
    testcase.assertEqual(result.get("review_readiness"), "READY_FOR_ARCHITECTURE_REVIEW")
    return helper, chain, state_abs, root, source_root, input_path


def _public_validate_selection(testcase: unittest.TestCase, root: Path, cfg: dict, state_abs: Path, source_root: Path, tag: str) -> Path:
    from scripts import survey_stage_validation_v2 as stage_validation
    matrix = source_root / "candidate-matrix-v2.json"
    selection = source_root / "candidate-selection-v2.json"
    out = source_root / f"orchestration/v2/stage-validation/EVIDENCE-{tag}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    ret = stage_validation.validate_stage(
        root, cfg, state_abs,
        {"candidate-matrix": matrix, "candidate-selection": selection},
        out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
    testcase.assertEqual(ret, out)
    testcase.assertTrue(out.is_file())
    report = core.load_json(out)
    testcase.assertEqual(report.get("check_id"), "CORE_STAGE_CONTRACT")
    testcase.assertEqual(report.get("status"), "PASS")
    state = core.load_json(state_abs)
    testcase.assertEqual(report.get("from_state"), "EVIDENCE_REVIEWED")
    testcase.assertEqual(report.get("to_state"), "SELECTION_COMPLETE")
    testcase.assertEqual(report.get("issue_id"), state.get("issue_id"))
    for key in ("production_state", "production_profile", "implementation_commit_sha", "contract", "artifacts", "recorded_at"):
        testcase.assertIn(key, report)
    testcase.assertEqual(report.get("implementation_commit_sha"), core.repository_commit_sha(root))
    # No-overwrite on rerun proves report write guard.
    with testcase.assertRaisesRegex(ValueError, "refusing to overwrite"):
        stage_validation.validate_stage(
            root, cfg, state_abs,
            {"candidate-matrix": matrix, "candidate-selection": selection},
            out, datetime(2026, 10, 28, 3, 1, 0, tzinfo=timezone.utc))
    return out


def _advance_selection(testcase: unittest.TestCase, root: Path, cfg: dict, state_abs: Path, source_root: Path, report_path: Path, tag: str):
    from scripts import survey_agent_control_v2 as agent
    reviews_path = source_root / f"orchestration/v2/stage-reviews/EVIDENCE-{tag}-reviews.json"
    reviews_path.parent.mkdir(parents=True, exist_ok=True)
    core.write_json(reviews_path, {"reviews": [{
        "check_id": "CORE_STAGE_CONTRACT", "kind": "DETERMINISTIC",
        "executor": "synthetic-priorfix-fixture",
        "evidence": f"genuine public Selection validation {tag}",
        "result_path": str(report_path.relative_to(root))}]})
    matrix = source_root / "candidate-matrix-v2.json"
    selection = source_root / "candidate-selection-v2.json"
    cp = agent.build_stage_checkpoint(
        root, cfg, state_abs,
        {"candidate-matrix": matrix, "candidate-selection": selection},
        reviews_path, f"Selection complete {tag} (synthetic independent reasoning).",
        datetime(2026, 10, 28, 4, 0, 0, tzinfo=timezone.utc))
    updated = agent.advance_with_checkpoint(root, cfg, state_abs, cp)
    testcase.assertEqual(updated.get("lifecycle_state"), "SELECTION_COMPLETE")
    testcase.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
    return cp


def _public_validate_and_advance_architecture(testcase: unittest.TestCase, root: Path, cfg: dict, state_abs: Path, source_root: Path, tag: str):
    from scripts import survey_stage_validation_v2 as stage_validation
    from scripts import survey_agent_control_v2 as agent
    arch = source_root / "architecture-v2.json"
    summary = source_root / "architecture-review-summary-v2.json"
    attention = source_root / "architecture-review-attention-v2.json"
    for p in (arch, summary, attention):
        testcase.assertTrue(p.is_file())
    out = source_root / f"orchestration/v2/stage-validation/SELECTION-{tag}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    ret = stage_validation.validate_stage(
        root, cfg, state_abs,
        {"issue-architecture": arch, "architecture-review-summary": summary, "architecture-review-attention": attention},
        out, datetime(2026, 10, 28, 5, 0, 0, tzinfo=timezone.utc))
    testcase.assertEqual(ret, out)
    report = core.load_json(out)
    testcase.assertEqual(report.get("from_state"), "SELECTION_COMPLETE")
    testcase.assertEqual(report.get("to_state"), "ARCHITECTURE_ESTABLISHED")
    reviews_path = source_root / f"orchestration/v2/stage-reviews/SELECTION-{tag}-reviews.json"
    core.write_json(reviews_path, {"reviews": [{
        "check_id": "CORE_STAGE_CONTRACT", "kind": "DETERMINISTIC",
        "executor": "synthetic-priorfix-fixture",
        "evidence": f"genuine public Architecture validation {tag}",
        "result_path": str(out.relative_to(root))}]})
    cp = agent.build_stage_checkpoint(
        root, cfg, state_abs,
        {"issue-architecture": arch, "architecture-review-summary": summary, "architecture-review-attention": attention},
        reviews_path, f"Architecture complete {tag}.",
        datetime(2026, 10, 28, 6, 0, 0, tzinfo=timezone.utc))
    updated = agent.advance_with_checkpoint(root, cfg, state_abs, cp)
    testcase.assertEqual(updated.get("lifecycle_state"), "ARCHITECTURE_ESTABLISHED")
    st = core.load_json(state_abs)
    testcase.assertEqual(st.get("human_gates", {}).get("architecture_review"), "pending")
    testcase.assertIsNone(st.get("human_gate_provenance", {}).get("architecture_review"))


class TestPriorArtifactPublicRouteWeekly(unittest.TestCase):
    def test_weekly_prearch_public_validate_advance_full(self) -> None:
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "wfull")
        cfg = chain["cfg"]
        report = _public_validate_selection(self, root, cfg, state_abs, source_root, "wfull")
        _advance_selection(self, root, cfg, state_abs, source_root, report, "wfull")
        _public_validate_and_advance_architecture(self, root, cfg, state_abs, source_root, "wfull")


class TestPriorArtifactPublicRouteThematic(unittest.TestCase):
    def test_thematic_prearch_public_validate_advance_full(self) -> None:
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "THEMATIC", "tfull")
        cfg = chain["cfg"]
        report = _public_validate_selection(self, root, cfg, state_abs, source_root, "tfull")
        _advance_selection(self, root, cfg, state_abs, source_root, report, "tfull")
        _public_validate_and_advance_architecture(self, root, cfg, state_abs, source_root, "tfull")


class TestPriorArtifactLegacyPositive(unittest.TestCase):
    def test_legacy_same_record_public_validate(self) -> None:
        _, chain, state_abs, root, source_root, _ = _legacy_with_outputs(self, "WEEKLY", "legpos")
        cfg = chain["cfg"]
        # Healthy LEGACY same-triplet stays LEGACY and passes public path.
        from scripts import survey_stage_validation_v2 as stage_validation
        self.assertEqual(stage_validation._dm022_pinned_family(root, core.load_json(state_abs)), "LEGACY")
        _public_validate_selection(self, root, cfg, state_abs, source_root, "legpos")


class TestPriorArtifactNegatives(unittest.TestCase):
    def _adopted(self, tag: str):
        return _adopted_prearch_with_outputs(self, "WEEKLY", tag)

    def test_wrong_family_alias_after_seen_refuses(self) -> None:
        from scripts import survey_stage_validation_v2 as stage_validation
        _, chain, state_abs, root, source_root, _ = self._adopted("alias")
        cfg = chain["cfg"]
        state = core.load_json(state_abs)
        ev_ref = dict(state["checkpoint_provenance"]["evidence"])
        # Alias same PREARCH path under selection (pending role). _prior_artifacts
        # must refuse DM022_WRONG_FAMILY even though rel already seen via evidence.
        bad_state = copy.deepcopy(state)
        bad_state["checkpoint_provenance"]["selection"] = dict(ev_ref)
        # Direct read-helper proves role-before-dedup (no report, specific error).
        with self.assertRaisesRegex(ValueError, "DM022_WRONG_FAMILY"):
            stage_validation._prior_artifacts(root, cfg, bad_state)
        # Public path also fail-closed (State gate rejects pending provenance first).
        tmp_state = root / "sources" / chain["issue_id"] / "production-state-alias.json"
        _write(tmp_state, bad_state)
        matrix = source_root / "candidate-matrix-v2.json"
        selection = source_root / "candidate-selection-v2.json"
        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-alias-bad.json"
        with self.assertRaisesRegex(ValueError, "DM022_WRONG_FAMILY|pending checkpoint must not carry provenance"):
            stage_validation.validate_stage(root, cfg, tmp_state,
                {"candidate-matrix": matrix, "candidate-selection": selection},
                out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertFalse(out.exists())

    def test_unknown_kind_refuses_no_report(self) -> None:
        from scripts import survey_stage_validation_v2 as stage_validation
        _, chain, state_abs, root, source_root, _ = self._adopted("unknown")
        cfg = chain["cfg"]
        state = core.load_json(state_abs)
        cp_rel = state["checkpoint_provenance"]["evidence"]["path"]
        cp_abs = root / cp_rel
        raw = cp_abs.read_bytes()
        doc = json.loads(raw.decode())
        doc["kind"] = "UNKNOWN_KIND_X"
        mutated = json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True).encode() + b"\n"
        cp_abs.write_bytes(mutated)
        new_sha = hashlib.sha256(mutated).hexdigest()
        bad_state = copy.deepcopy(state)
        for k in ("evidence", "materiality", "completeness"):
            bad_state["checkpoint_provenance"][k] = {"path": cp_rel, "sha256": new_sha}
        tmp_state = root / "sources" / chain["issue_id"] / "production-state-unknown-bad.json"
        _write(tmp_state, bad_state)
        try:
            matrix = source_root / "candidate-matrix-v2.json"
            selection = source_root / "candidate-selection-v2.json"
            out = source_root / "orchestration/v2/stage-validation/EVIDENCE-unknown-bad.json"
            with self.assertRaisesRegex(ValueError, "unknown checkpoint kind|UNKNOWN"):
                stage_validation.validate_stage(root, cfg, tmp_state,
                    {"candidate-matrix": matrix, "candidate-selection": selection},
                    out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertFalse(out.exists())
        finally:
            cp_abs.write_bytes(raw)
            try:
                tmp_state.unlink()
            except OSError:
                pass
        # Restore passes again (fault was temporary, no rollback of State).
        out2 = source_root / "orchestration/v2/stage-validation/EVIDENCE-unknown-restore.json"
        stage_validation.validate_stage(root, cfg, state_abs,
            {"candidate-matrix": source_root / "candidate-matrix-v2.json",
             "candidate-selection": source_root / "candidate-selection-v2.json"},
            out2, datetime(2026, 10, 28, 3, 2, 0, tzinfo=timezone.utc))
        self.assertTrue(out2.is_file())

    def test_malformed_self_digest_and_split_sha_refuse(self) -> None:
        from scripts import survey_stage_validation_v2 as stage_validation
        _, chain, state_abs, root, source_root, _ = self._adopted("selfsplit")
        cfg = chain["cfg"]
        state = core.load_json(state_abs)
        cp_rel = state["checkpoint_provenance"]["evidence"]["path"]
        cp_abs = root / cp_rel
        raw = cp_abs.read_bytes()
        # Malformed SELF digest (provenance updated so entry passes, SELF check fails).
        doc = json.loads(raw.decode())
        doc["supersession_checkpoint_sha256"] = "00" * 32
        mutated = json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True).encode() + b"\n"
        cp_abs.write_bytes(mutated)
        new_sha = hashlib.sha256(mutated).hexdigest()
        bad_state = copy.deepcopy(state)
        for k in ("evidence", "materiality", "completeness"):
            bad_state["checkpoint_provenance"][k] = {"path": cp_rel, "sha256": new_sha}
        tmp_state = root / "sources" / chain["issue_id"] / "production-state-self-bad.json"
        _write(tmp_state, bad_state)
        try:
            out = source_root / "orchestration/v2/stage-validation/EVIDENCE-self-bad.json"
            with self.assertRaisesRegex(ValueError, "SELF|supersession_checkpoint_sha256|digest|sha"):
                stage_validation.validate_stage(root, cfg, tmp_state,
                    {"candidate-matrix": source_root / "candidate-matrix-v2.json",
                     "candidate-selection": source_root / "candidate-selection-v2.json"},
                    out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertFalse(out.exists())
        finally:
            cp_abs.write_bytes(raw)
            try:
                tmp_state.unlink()
            except OSError:
                pass
        # Split SHA: same path, different sha in materiality provenance copy.
        bad_state = copy.deepcopy(core.load_json(state_abs))
        bad_state["checkpoint_provenance"]["materiality"] = {
            "path": bad_state["checkpoint_provenance"]["materiality"]["path"],
            "sha256": "11" * 32}
        with self.assertRaisesRegex(ValueError, "SHA drift|triplet|provenance"):
            stage_validation._prior_artifacts(root, cfg, bad_state)

    def test_artifact_drift_missing_collision(self) -> None:
        from scripts import survey_stage_validation_v2 as stage_validation
        _, chain, state_abs, root, source_root, _ = self._adopted("drift")
        cfg = chain["cfg"]
        state = core.load_json(state_abs)
        cp_doc = core.load_json(root / state["checkpoint_provenance"]["evidence"]["path"])
        art_rel = [r for r in cp_doc["artifacts"] if r["name"] == "evidence-acceptance"][0]["path"]
        art_abs = root / art_rel
        orig = art_abs.read_bytes()
        # Drift one byte.
        art_abs.write_bytes(bytes([orig[0] ^ 0x01]) + orig[1:] if orig else b"x")
        try:
            out = source_root / "orchestration/v2/stage-validation/EVIDENCE-drift-bad.json"
            with self.assertRaisesRegex(ValueError, "drift|SHA"):
                stage_validation.validate_stage(root, cfg, state_abs,
                    {"candidate-matrix": source_root / "candidate-matrix-v2.json",
                     "candidate-selection": source_root / "candidate-selection-v2.json"},
                    out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertFalse(out.exists())
        finally:
            art_abs.write_bytes(orig)
        # Missing: move aside briefly.
        backup = orig
        art_abs.unlink()
        try:
            out2 = source_root / "orchestration/v2/stage-validation/EVIDENCE-missing-bad.json"
            with self.assertRaisesRegex(ValueError, "missing|unreadable|drift|authority"):
                stage_validation.validate_stage(root, cfg, state_abs,
                    {"candidate-matrix": source_root / "candidate-matrix-v2.json",
                     "candidate-selection": source_root / "candidate-selection-v2.json"},
                    out2, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertFalse(out2.exists())
        finally:
            art_abs.write_bytes(backup)
        # Collision via _merge_artifacts replace-refusal (genuine prior map).
        prior = stage_validation._prior_artifacts(root, cfg, core.load_json(state_abs))
        with tempfile.TemporaryDirectory() as td:
            other = Path(td) / "other-evidence.json"
            other.write_bytes(b'{"different": true}\n')
            with self.assertRaisesRegex(ValueError, "replace accepted upstream"):
                stage_validation._merge_artifacts(prior, {"evidence-acceptance": other})

    def test_guard_history_vs_mutator_and_late_ready(self) -> None:
        from scripts import survey_stage_validation_v2 as stage_validation
        from scripts import survey_research_authority_v2 as low
        _, chain, state_abs, root, source_root, _ = self._adopted("guard")
        cfg = chain["cfg"]
        state = core.load_json(state_abs)
        profile = core.load_json(root / state["profile"]["path"])
        source_root_real = root / profile["paths"]["source_root"]
        guard = low.guard_path_for(source_root_real)
        # Detached history read allows guard; public mutator refuses.
        guard.parent.mkdir(parents=True, exist_ok=True)
        guard.write_text("x", encoding="utf-8")
        try:
            # Read helper has no operational guard.
            prior = stage_validation._prior_artifacts(root, cfg, state)
            self.assertIn("evidence-acceptance", prior)
            out = source_root / "orchestration/v2/stage-validation/EVIDENCE-guard-bad.json"
            with self.assertRaisesRegex(ValueError, "DM022_TRANSITION_ACTIVE|guard"):
                stage_validation.validate_stage(root, cfg, state_abs,
                    {"candidate-matrix": source_root / "candidate-matrix-v2.json",
                     "candidate-selection": source_root / "candidate-selection-v2.json"},
                    out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertFalse(out.exists())
        finally:
            guard.unlink()
        # After guard release, public path passes again.
        out2 = source_root / "orchestration/v2/stage-validation/EVIDENCE-guard-restore.json"
        stage_validation.validate_stage(root, cfg, state_abs,
            {"candidate-matrix": source_root / "candidate-matrix-v2.json",
             "candidate-selection": source_root / "candidate-selection-v2.json"},
            out2, datetime(2026, 10, 28, 3, 2, 0, tzinfo=timezone.utc))
        self.assertTrue(out2.is_file())


class TestPriorArtifactLateGuardPrepublish(unittest.TestCase):
    """Actual PREARCH late (post-semantics/prepublish) guard — TEST-ONLY supplement.

    Genuine tiny HIGH adopt +7 outputs; wraps ORIGINAL _validate_stage_semantics
    then injects owned guard right before return (never replacing with PASS).
    unittest.mock is non-authority probe only, not a fake validator.
    """

    def test_prearch_late_guard_refuses_prepublish_no_report(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as stage_validation
        from scripts import survey_research_authority_v2 as low
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "late")
        cfg = chain["cfg"]
        state = core.load_json(state_abs)
        profile = core.load_json(root / state["profile"]["path"])
        source_root_real = root / profile["paths"]["source_root"]
        guard = low.guard_path_for(source_root_real)
        self.assertFalse(guard.exists())
        state_before = state_abs.read_bytes()
        matrix_before = (source_root / "candidate-matrix-v2.json").read_bytes()
        selection_before = (source_root / "candidate-selection-v2.json").read_bytes()
        orig_semantics = stage_validation._validate_stage_semantics

        def _inject_then_return(*args, **kwargs):
            ret = orig_semantics(*args, **kwargs)
            guard.parent.mkdir(parents=True, exist_ok=True)
            guard.write_text("late-guard", encoding="utf-8")
            return ret

        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-late-bad.json"
        with mock.patch.object(stage_validation, "_validate_stage_semantics", side_effect=_inject_then_return):
            with self.assertRaisesRegex(ValueError, "DM022_TRANSITION_ACTIVE|guard"):
                stage_validation.validate_stage(root, cfg, state_abs,
                    {"candidate-matrix": source_root / "candidate-matrix-v2.json",
                     "candidate-selection": source_root / "candidate-selection-v2.json"},
                    out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertFalse(out.exists())
        # State/artifacts immediate unchanged except intentional guard.
        self.assertEqual(state_abs.read_bytes(), state_before)
        self.assertEqual((source_root / "candidate-matrix-v2.json").read_bytes(), matrix_before)
        self.assertEqual((source_root / "candidate-selection-v2.json").read_bytes(), selection_before)
        self.assertTrue(guard.is_file())
        # Restore own fault; recovery run is separate, not immediate proof of refusal.
        guard.unlink()
        self.assertFalse(guard.exists())
        out2 = source_root / "orchestration/v2/stage-validation/EVIDENCE-late-restore.json"
        stage_validation.validate_stage(root, cfg, state_abs,
            {"candidate-matrix": source_root / "candidate-matrix-v2.json",
             "candidate-selection": source_root / "candidate-selection-v2.json"},
            out2, datetime(2026, 10, 28, 3, 2, 0, tzinfo=timezone.utc))
        self.assertTrue(out2.is_file())


class TestPriorArtifactDirectCollisionPrearchMerge(unittest.TestCase):
    """Direct _prior_artifacts collision in PREARCH merge — TEST-ONLY supplement.

    Direct helper negative (fault State argument copy only), not a genuine
    accepted malformed State. Reuses actual LEGACY screening checkpoint as
    genuine-prior-shaped base, copies record+report to disposable files, adds
    deliberate contradictory evidence-acceptance row (different path) so LEGACY
    merges first then PREARCH merge hits disagree. PREARCH record/proof stay
    valid, role triplet kept, no real/shipping config modified.
    Old _merge_artifacts temp-file probe remains different coverage.
    """

    def test_direct_prior_collision_hits_prearch_merge_disagree(self) -> None:
        from scripts import survey_stage_validation_v2 as stage_validation
        from scripts import survey_agent_control_v2 as agent
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "collide")
        cfg = chain["cfg"]
        state = core.load_json(state_abs)
        # PREARCH stays valid: triplet + proof pass before fault.
        ev_ref = dict(state["checkpoint_provenance"]["evidence"])
        self.assertEqual(agent._validate_checkpoint_record(root, cfg, state, "evidence", ev_ref, revalidation=None, pending_basis=None), [])
        precord = core.load_json(root / ev_ref["path"])
        pre_ev = [r for r in precord["artifacts"] if r["name"] == "evidence-acceptance"][0]
        # Genuine LEGACY base: screening checkpoint + report.
        scr_ref = dict(state["checkpoint_provenance"]["screening"])
        scr_abs = root / scr_ref["path"]
        scr_doc = core.load_json(scr_abs)
        scr_review = [r for r in scr_doc["reviews"] if r.get("check_id") == "CORE_STAGE_CONTRACT"][0]
        rep_abs = root / scr_review["result"]["path"]
        rep_doc = core.load_json(rep_abs)
        # Contradictory path: screening-acceptance file, different from PREARCH evidence path.
        other_rel = scr_doc["artifacts"][0]["path"]
        other_abs = root / other_rel
        self.assertNotEqual(other_abs.resolve(), (root / pre_ev["path"]).resolve())
        other_sha = core.sha256_file(other_abs)
        # Disposable copies inside independent DB (chain root temp DB).
        disp_rec = root / "sources" / chain["issue_id"] / "disposable-screening-collision.json"
        disp_rep = root / "sources" / chain["issue_id"] / "disposable-screening-collision-report.json"
        new_rec = copy.deepcopy(scr_doc)
        new_rep = copy.deepcopy(rep_doc)
        extra = {"name": "evidence-acceptance", "path": other_rel, "sha256": other_sha}
        new_rec["artifacts"] = list(new_rec["artifacts"]) + [extra]
        new_rep["artifacts"] = list(new_rep["artifacts"]) + [extra]
        _write(disp_rep, new_rep)
        new_rec["reviews"] = [dict(scr_review, result={"path": str(disp_rep.relative_to(root)), "sha256": _sha_file(disp_rep)})]
        _write(disp_rec, new_rec)
        new_sha = _sha_file(disp_rec)
        bad_state = copy.deepcopy(state)
        bad_state["checkpoint_provenance"]["screening"] = {"path": str(disp_rec.relative_to(root)), "sha256": new_sha}
        # LEGACY disposable part itself validates (so failure is merge, not early schema).
        self.assertEqual(agent._validate_checkpoint_record(root, cfg, bad_state, "screening", bad_state["checkpoint_provenance"]["screening"], revalidation=None, pending_basis=None), [])
        # PREARCH evidence still validates alone.
        self.assertEqual(agent._validate_checkpoint_record(root, cfg, bad_state, "evidence", ev_ref, revalidation=None, pending_basis=None), [])
        # Direct helper must hit PREARCH merge disagree, not early failure.
        with self.assertRaisesRegex(ValueError, "prior Stage Checkpoints disagree on artifact name: evidence-acceptance"):
            stage_validation._prior_artifacts(root, cfg, bad_state)


if __name__ == "__main__":
    unittest.main()
