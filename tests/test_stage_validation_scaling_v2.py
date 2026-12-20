#!/usr/bin/env python3
"""Stage validation scaling — bounded optimized PREARCH phase + report checks.

Genuine HIGH-adopted PREARCH Weekly/Thematic + 7 outputs, public validate ->
CORE report -> advance -> arch validate -> advance pending Human. Optimized
PREARCH EVIDENCE/SELECTION uses owner phase + shared cores; LEGACY/other keep
original path. Fault probes wrap ORIGINAL + actual write, must fire.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import stat as _stat
import subprocess
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
import sys
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import survey_production_v2 as core
from tests.test_prior_artifact_reader_repair_v2 import (
    _adopted_prearch_with_outputs,
    _legacy_with_outputs,
    _public_validate_selection,
    _advance_selection,
    _public_validate_and_advance_architecture,
    _write,
    _sha_file,
)


def _git_env(identity: str) -> dict:
    for _v in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR"):
        if os.environ.get(_v):
            raise AssertionError(f"unsafe inherited Git root override: {_v}")
    user = f"Synthetic {identity}-{os.getpid()}"
    email = f"{identity}-{os.getpid()}@example.invalid"
    return {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": user, "GIT_AUTHOR_EMAIL": email,
            "GIT_COMMITTER_NAME": user, "GIT_COMMITTER_EMAIL": email,
            "PYTHONDONTWRITEBYTECODE": "1", "GIT_NO_LAZY_FETCH": "1"}


def _phase_reached_probe(testcase, root, cfg, state_abs, source_root, tag):
    from scripts import survey_stage_validation_v2 as sv
    reached = {"phase": False, "orig": False}
    orig_from_phase = sv._validate_selection_complete_from_phase
    orig_sem = sv._validate_stage_semantics

    def _from_phase(*args, **kwargs):
        reached["phase"] = True
        return orig_from_phase(*args, **kwargs)

    def _sem(*args, **kwargs):
        reached["orig"] = True
        return orig_sem(*args, **kwargs)

    import unittest.mock as mock
    matrix = source_root / "candidate-matrix-v2.json"
    selection = source_root / "candidate-selection-v2.json"
    out = source_root / f"orchestration/v2/stage-validation/EVIDENCE-{tag}-probe.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_from_phase):
        with mock.patch.object(sv, "_validate_stage_semantics", side_effect=_sem):
            ret = sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": matrix, "candidate-selection": selection}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            testcase.assertEqual(Path(str(ret)), Path(str(out)))
    testcase.assertTrue(reached["orig"], "seam not reached")
    testcase.assertTrue(reached["phase"], "optimized phase not reached")
    return out


def _low_pin_labels(root, state_abs):
    from scripts import survey_research_authority_v2 as low
    rs = low._capture_selection_read_set(root, state_abs)
    labels = [lbl for lbl, _, _, _ in rs.pins]
    print(f"LOW_PINS:{','.join(sorted(set(labels)))}")
    return rs, labels


class TestScalingFullWeekly(unittest.TestCase):
    def test_weekly_optimized_full(self) -> None:
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sfull-w")
        cfg = chain["cfg"]
        out = _phase_reached_probe(self, root, cfg, state_abs, source_root, "sfull-w")
        _advance_selection(self, root, cfg, state_abs, source_root, out, "sfull-w")
        _public_validate_and_advance_architecture(self, root, cfg, state_abs, source_root, "sfull-w")


class TestScalingFullThematic(unittest.TestCase):
    def test_thematic_optimized_full(self) -> None:
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "THEMATIC", "sfull-t")
        cfg = chain["cfg"]
        out = _phase_reached_probe(self, root, cfg, state_abs, source_root, "sfull-t")
        _advance_selection(self, root, cfg, state_abs, source_root, out, "sfull-t")
        _public_validate_and_advance_architecture(self, root, cfg, state_abs, source_root, "sfull-t")


class TestScalingLegacySeparate(unittest.TestCase):
    def test_legacy_healthy_original_path(self) -> None:
        from scripts import survey_stage_validation_v2 as sv
        import unittest.mock as mock
        _, chain, state_abs, root, source_root, _ = _legacy_with_outputs(self, "WEEKLY", "sleg")
        cfg = chain["cfg"]
        reached = {"phase": False}
        orig = sv._validate_selection_complete_from_phase

        def _probe(*a, **k):
            reached["phase"] = True
            return orig(*a, **k)

        matrix = source_root / "candidate-matrix-v2.json"
        selection = source_root / "candidate-selection-v2.json"
        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-sleg.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_probe):
            ret = sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": matrix, "candidate-selection": selection}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertEqual(Path(str(ret)), Path(str(out)))
        self.assertFalse(reached["phase"], "LEGACY must not take optimized phase")


class TestScalingDiagnosticDefaults(unittest.TestCase):
    def test_typed_reader_and_direct_diagnostic_untouched(self) -> None:
        from scripts import survey_stage_validation_v2 as sv
        from scripts import survey_agent_control_v2 as agent
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sdiag")
        cfg = chain["cfg"]
        state = core.load_json(state_abs)
        ev_ref = dict(state["checkpoint_provenance"]["evidence"])
        self.assertEqual(agent._validate_checkpoint_record(root, cfg, state, "evidence", ev_ref, revalidation=None, pending_basis=None), [])
        prior = sv._prior_artifacts(root, cfg, state)
        self.assertIn("evidence-acceptance", prior)
        # Diagnostic _evidence_basis/_selection_basis defaults untouched (guard-free where guard-free is preserved by not requiring READY here? call with actual READY state).
        # _is_optimized must be True for genuine PREARCH EVIDENCE_REVIEWED, False for LEGACY.
        self.assertTrue(sv._is_optimized_prearch_stage(root, state))
        # LEGACY check via separate fixture below (no phase).
        _, lchain, lstate_abs, lroot, _, _ = _legacy_with_outputs(self, "WEEKLY", "sdiag-leg")
        lstate = core.load_json(lstate_abs)
        self.assertFalse(sv._is_optimized_prearch_stage(lroot, lstate))


class TestScalingPhaseCurrentArtifacts(unittest.TestCase):
    def _late_drift(self, tag, rel, mutate):
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", f"scur-{tag}")
        cfg = chain["cfg"]
        target = source_root / rel
        self.assertTrue(target.is_file(), f"missing current {rel}")
        print(f"CURRENT_SUBCASE:{rel}")
        before = target.read_bytes()
        fired = {"n": False}
        orig = sv._validate_selection_complete_from_phase

        def _wrap(*a, **k):
            r = orig(*a, **k)
            fired["n"] = True
            mutate(target)
            return r

        out = source_root / f"orchestration/v2/stage-validation/EVIDENCE-scur-{tag}.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
            with self.assertRaisesRegex(ValueError, "bytes changed|drift|differs|invalid|mismatch|changed"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"], f"probe did not fire {tag}")
        self.assertFalse(out.exists(), f"report must not exist {tag}")
        target.write_bytes(before)

    def test_matrix_drift_late_refuses(self) -> None:
        self._late_drift("matrix", "candidate-matrix-v2.json", lambda p: p.write_bytes(p.read_bytes() + b" "))

    def test_selection_drift_late_refuses(self) -> None:
        self._late_drift("selection", "candidate-selection-v2.json", lambda p: p.write_bytes(p.read_bytes() + b" "))

    def test_arch_summary_attention_late_refuse(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sarch")
        cfg = chain["cfg"]
        rep = _public_validate_selection(self, root, cfg, state_abs, source_root, "sarch")
        _advance_selection(self, root, cfg, state_abs, source_root, rep, "sarch")
        for rel in ("architecture-v2.json", "architecture-review-summary-v2.json", "architecture-review-attention-v2.json"):
            print(f"CURRENT_SUBCASE:{rel}")
            target = source_root / rel
            before = target.read_bytes()
            fired = {"n": False}
            orig = sv._validate_selection_complete_from_phase

            def _wrap(*a, _t=target, _b=before, **k):
                r = orig(*a, **k)
                fired["n"] = True
                _t.write_bytes(_b + b" ")
                return r

            out = source_root / f"orchestration/v2/stage-validation/SELECTION-sarch-{rel.replace('/', '_')}.json"
            with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
                with self.assertRaisesRegex(ValueError, "bytes changed|drift|differs|invalid|mismatch|changed"):
                    sv.validate_stage(root, cfg, state_abs, {"issue-architecture": source_root / "architecture-v2.json", "architecture-review-summary": source_root / "architecture-review-summary-v2.json", "architecture-review-attention": source_root / "architecture-review-attention-v2.json"}, out, datetime(2026, 10, 28, 5, 0, 0, tzinfo=timezone.utc))
            self.assertTrue(fired["n"], f"probe {rel} did not fire")
            self.assertFalse(out.exists())
            target.write_bytes(before)


class TestScalingPriorCPFileAndCoreReport(unittest.TestCase):
    def test_prior_cp_file_and_core_report_drift_refuse(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sprior")
        cfg = chain["cfg"]
        rep = _public_validate_selection(self, root, cfg, state_abs, source_root, "sprior")
        cp = _advance_selection(self, root, cfg, state_abs, source_root, rep, "sprior")
        # Prior Selection CP FILE itself must be pinned; drift it late.
        print(f"PRIOR_SUBCASE:selection-cp-file:{cp}")
        self.assertTrue(Path(cp).is_file())
        cp_before = Path(cp).read_bytes()
        # CORE report FILE is the prior validate report (rep).
        print(f"PRIOR_SUBCASE:core-report-file:{rep}")
        self.assertTrue(Path(rep).is_file())
        rep_before = Path(rep).read_bytes()
        # Subcase 1: CP file drift late.
        fired = {"n": False}
        orig = sv._validate_selection_complete_from_phase

        def _wrap_cp(*a, **k):
            r = orig(*a, **k)
            fired["n"] = True
            Path(cp).write_bytes(cp_before + b" ")
            return r

        out = source_root / "orchestration/v2/stage-validation/SELECTION-sprior-cpdrift.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap_cp):
            with self.assertRaisesRegex(ValueError, "bytes changed|drift|differs|invalid|mismatch"):
                sv.validate_stage(root, cfg, state_abs, {"issue-architecture": source_root / "architecture-v2.json", "architecture-review-summary": source_root / "architecture-review-summary-v2.json", "architecture-review-attention": source_root / "architecture-review-attention-v2.json"}, out, datetime(2026, 10, 28, 5, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"])
        self.assertFalse(out.exists())
        Path(cp).write_bytes(cp_before)
        # Subcase 2: CORE report drift late.
        fired2 = {"n": False}

        def _wrap_rep(*a, **k):
            r = orig(*a, **k)
            fired2["n"] = True
            Path(rep).write_bytes(rep_before + b" ")
            return r

        out2 = source_root / "orchestration/v2/stage-validation/SELECTION-sprior-repdrift.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap_rep):
            with self.assertRaisesRegex(ValueError, "bytes changed|drift|differs|invalid|mismatch"):
                sv.validate_stage(root, cfg, state_abs, {"issue-architecture": source_root / "architecture-v2.json", "architecture-review-summary": source_root / "architecture-review-summary-v2.json", "architecture-review-attention": source_root / "architecture-review-attention-v2.json"}, out2, datetime(2026, 10, 28, 5, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired2["n"])
        self.assertFalse(out2.exists())
        Path(rep).write_bytes(rep_before)


class TestScalingTaskCardView(unittest.TestCase):
    def test_task_card_view_late_refuses(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        from scripts import survey_research_authority_v2 as low
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "stcv")
        cfg = chain["cfg"]
        rs = low._capture_selection_read_set(root, state_abs)
        by_label = {lbl: (pp, ss, ll) for lbl, pp, ss, ll in rs.pins}
        def _first(prefix):
            for _lbl in by_label:
                if _lbl.startswith(prefix):
                    return _lbl
            raise AssertionError(f"missing required LOW pin prefix {prefix!r}")
        task_lbl = _first("evidence task ")
        card_lbl = _first("evidence card ")
        view_lbl = _first("edition view ")
        print(f"RAW_SUBCASES:{task_lbl},{card_lbl},{view_lbl}")
        for lbl in (task_lbl, card_lbl, view_lbl):
            self.assertIn(lbl, by_label)
        # Drift each late via public validate (must-fire, no report, restore immediate).
        for lbl in (task_lbl, card_lbl, view_lbl):
            pp, ss, ll = by_label[lbl]
            target = Path(pp)
            self.assertTrue(target.is_file(), f"missing {lbl} {target}")
            before = target.read_bytes()
            fired = {"n": False}
            orig = sv._validate_selection_complete_from_phase

            def _wrap(*a, _t=target, _b=before, **k):
                r = orig(*a, **k)
                fired["n"] = True
                _t.write_bytes(_b + b" ")
                return r

            out = source_root / f"orchestration/v2/stage-validation/EVIDENCE-stcv-{lbl.replace(' ', '_').replace('/', '_')}.json"
            with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
                with self.assertRaisesRegex(ValueError, "bytes changed|drift|differs|invalid|changed"):
                    sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertTrue(fired["n"], f"probe did not fire {lbl}")
            self.assertFalse(out.exists(), f"report must not exist {lbl}")
            target.write_bytes(before)


class TestScalingSupplementedRaw(unittest.TestCase):
    def test_discovery_x_supplement_raw_late_refuses(self) -> None:
        import unittest.mock as mock
        from tests.test_selection_scaling_repair_v2 import _build_synthetic_prearch_with_supplement_once
        from scripts import survey_stage_validation_v2 as sv
        from scripts import survey_research_authority_v2 as low
        _helper, chain, state_abs, root, source_root, input_path = _build_synthetic_prearch_with_supplement_once(self, "WEEKLY", "ssupp-raw")
        cfg = chain["cfg"]
        # Genuine full run to materialize matrix/selection/arch outputs in supplemented PREARCH (no stubs).
        from scripts import run_selection_architecture_v2_interactive as runmod
        out_run = runmod.run(root, state_abs, input_path)
        self.assertEqual(out_run.get("review_readiness"), "READY_FOR_ARCHITECTURE_REVIEW")
        self.assertTrue((source_root / "candidate-matrix-v2.json").is_file())
        self.assertTrue((source_root / "candidate-selection-v2.json").is_file())
        rs = low._capture_selection_read_set(root, state_abs)
        by_label = {lbl: (pp, ss, ll) for lbl, pp, ss, ll in rs.pins}
        def _first(prefix):
            for _lbl in by_label:
                if _lbl.startswith(prefix):
                    return _lbl
            raise AssertionError(f"missing required LOW pin prefix {prefix!r} (genuine supplemented fixture must have it)")
        disc_lbl = _first("Discovery Raw ")
        xraw_lbl = _first("X raw ")
        supp_lbl = _first("supplement Raw ")
        print(f"SUPP_RAW_SUBCASES:{disc_lbl},{xraw_lbl},{supp_lbl}")
        for lbl in (disc_lbl, xraw_lbl, supp_lbl):
            self.assertIn(lbl, by_label)
        for lbl in (disc_lbl, xraw_lbl, supp_lbl):
            pp, ss, ll = by_label[lbl]
            target = Path(pp)
            self.assertTrue(target.is_file(), f"missing {lbl}")
            before = target.read_bytes()
            fired = {"n": False}
            orig = sv._validate_selection_complete_from_phase

            def _wrap(*a, _t=target, _b=before, **k):
                r = orig(*a, **k)
                fired["n"] = True
                _t.write_bytes(_b + b" " if _b else b"x")
                return r

            out = source_root / f"orchestration/v2/stage-validation/EVIDENCE-ssupp-{lbl.replace(' ', '_').replace('/', '_')}.json"
            with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
                with self.assertRaisesRegex(ValueError, "bytes changed|drift|differs|invalid|changed"):
                    sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertTrue(fired["n"], f"probe did not fire {lbl}")
            self.assertFalse(out.exists())
            target.write_bytes(before)


class TestScalingOwnEpochRecheckBatched(unittest.TestCase):
    def test_request_manifest_proof_decision_copy_completion_recheck_refuses(self) -> None:
        from scripts import survey_stage_validation_v2 as sv
        from scripts import survey_research_authority_v2 as low
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sown")
        cfg = chain["cfg"]
        phase = sv._build_stage_validated_phase(root, state_abs, cfg, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, source_root / "orchestration/v2/stage-validation/EVIDENCE-sown-probe.json")
        try:
            # Genuine full factory reached (phase valid).
            self.assertTrue(getattr(phase, "_valid", False))
            by_label = {lbl: (pp, ss, ll, dd, ii) for lbl, pp, ss, ll, dd, ii in phase.stage_pins.pins}
            # LOW own-epoch labels live in read_set pins (4-tuple), not stage pins. Collect both.
            low_by = {lbl: (pp, ss, ll) for lbl, pp, ss, ll in phase.read_set.pins}
            print(f"OWNEPOCH_LOW:{','.join(sorted(low_by))}")
            print(f"OWNEPOCH_STAGE:{','.join(sorted(by_label))}")
            needs = ["checkpoint request", "stored revision manifest", "checkpoint proof", "checkpoint decision", "retained state-before COPY", "cleanup completion"]
            for need in needs:
                self.assertIn(need, low_by, f"missing required own-epoch pin {need}")
            for lbl in needs:
                pp, ss, ll = low_by[lbl]
                target = Path(pp)
                self.assertTrue(target.is_file(), f"missing {lbl}")
                before = target.read_bytes()
                # Actual write: flip first byte (preserve len).
                target.write_bytes(bytes([(before[0] ^ 0x01) if before else 0x00]) + before[1:] if before else b"x")
                try:
                    with self.assertRaisesRegex(ValueError, "bytes changed|drift|changed|mismatch|sha", msg=f"fault {lbl} must refuse"):
                        sv._recheck_stage_validated_phase(root, phase)
                finally:
                    target.write_bytes(before)
                # Restore must re-pass.
                sv._recheck_stage_validated_phase(root, phase)
                print(f"OWNEPOCH_SUBCASE_PASS:{lbl}")
        finally:
            try:
                phase._valid = False
            except (AttributeError, TypeError):
                pass


class TestScalingDirSetsBatched(unittest.TestCase):
    def test_dir_sets_missing_extra_symlink_refuses(self) -> None:
        from scripts import survey_stage_validation_v2 as sv
        from scripts import survey_research_authority_v2 as low
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sdir")
        cfg = chain["cfg"]
        phase = sv._build_stage_validated_phase(root, state_abs, cfg, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, source_root / "orchestration/v2/stage-validation/EVIDENCE-sdir-probe.json")
        try:
            self.assertTrue(getattr(phase, "_valid", False))
            rs = phase.read_set
            self.assertEqual(len(rs.dir_sets), 5, f"expected 5 exact dir_sets, got {len(rs.dir_sets)}")
            for label, dpath, exp_names in rs.dir_sets:
                print(f"DIRSET:{label}:{dpath}:{','.join(sorted(exp_names))}")
            for label, dpath, exp_names in list(rs.dir_sets):
                d = Path(dpath)
                self.assertTrue(d.is_dir(), f"missing dir {label}")
                # Extra file must refuse.
                extra = d / "__extra__.json"
                extra.write_text("{}", encoding="utf-8")
                try:
                    with self.assertRaises(Exception, msg=f"extra in {label} must refuse"):
                        sv._recheck_stage_validated_phase(root, phase)
                finally:
                    try:
                        extra.unlink()
                    except FileNotFoundError:
                        pass
                sv._recheck_stage_validated_phase(root, phase)
                print(f"DIRSET_EXTRA_PASS:{label}")
                # Missing (move aside, retain originals in new fixture, restore immediate).
                first = d / sorted(exp_names)[0]
                backup = d / (sorted(exp_names)[0] + ".bak-sdir")
                orig = first.read_bytes()
                first.rename(backup)
                try:
                    with self.assertRaises(Exception, msg=f"missing in {label} must refuse"):
                        sv._recheck_stage_validated_phase(root, phase)
                finally:
                    backup.rename(first)
                    self.assertEqual(first.read_bytes(), orig)
                sv._recheck_stage_validated_phase(root, phase)
                print(f"DIRSET_MISSING_PASS:{label}")
                # Symlink must refuse (never author DB, disposable only).
                link = d / "__link__.json"
                try:
                    link.symlink_to(first)
                except OSError as exc:
                    self.fail(f"symlink creation failed: {exc}")
                try:
                    with self.assertRaises(Exception, msg=f"symlink in {label} must refuse"):
                        sv._recheck_stage_validated_phase(root, phase)
                finally:
                    try:
                        link.unlink()
                    except FileNotFoundError:
                        pass
                sv._recheck_stage_validated_phase(root, phase)
                print(f"DIRSET_SYMLINK_PASS:{label}")
        finally:
            try:
                phase._valid = False
            except (AttributeError, TypeError):
                pass


class TestScalingStateCfgHeadCode(unittest.TestCase):
    def test_state_cfg_head_code_late(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sstate")
        cfg = chain["cfg"]
        # State drift late (public, must-fire, no report, restore immediate).
        print("STATE_SUBCASE:production-state")
        before_state = state_abs.read_bytes()
        fired = {"n": False}
        orig = sv._validate_selection_complete_from_phase

        def _wrap_state(*a, **k):
            r = orig(*a, **k)
            fired["n"] = True
            state_abs.write_bytes(before_state + b" ")
            return r

        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-sstate.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap_state):
            with self.assertRaisesRegex(ValueError, "bytes changed|drift|changed|invalid|State"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"])
        self.assertFalse(out.exists())
        state_abs.write_bytes(before_state)
        # CFG FILE drift late (actual config file in NEW fixture, HEAD same).
        cfg_path = root / "config/survey-production-v2.json"
        print(f"CFG_SUBCASE:{cfg_path}")
        self.assertTrue(cfg_path.is_file())
        before_cfg = cfg_path.read_bytes()
        fired_cfg = {"n": False}

        def _wrap_cfg(*a, **k):
            r = orig(*a, **k)
            fired_cfg["n"] = True
            cfg_path.write_bytes(before_cfg + b" ")
            return r

        out_cfg = source_root / "orchestration/v2/stage-validation/EVIDENCE-sstate-cfg.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap_cfg):
            with self.assertRaisesRegex(ValueError, "bytes changed|drift|changed|invalid|cfg|CFG"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out_cfg, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired_cfg["n"])
        self.assertFalse(out_cfg.exists())
        cfg_path.write_bytes(before_cfg)
        # Owner stage CODE drift late (HEAD same, file bytes changed).
        stage_path = root / "scripts/survey_stage_validation_v2.py"
        print(f"CODE_SUBCASE:{stage_path}")
        before_code = stage_path.read_bytes()
        fired2 = {"n": False}

        def _wrap_code(*a, **k):
            r = orig(*a, **k)
            fired2["n"] = True
            stage_path.write_bytes(before_code + b"# drift\n")
            return r

        out2 = source_root / "orchestration/v2/stage-validation/EVIDENCE-sstate-code.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap_code):
            with self.assertRaisesRegex(ValueError, "bytes changed|drift|HEAD|changed|moved"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out2, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired2["n"])
        self.assertFalse(out2.exists())
        stage_path.write_bytes(before_code)
        # HEAD move via meaningful artifact commit in NEW fixture (normal hooks, process identity, no empty/bypass/config).
        print("HEAD_SUBCASE:meaningful-commit")
        env = _git_env("head-drift")
        probe_rel = f"sources/{chain['issue_id']}/meaningful-head-probe-sstate.json"
        probe_abs = root / probe_rel
        probe_abs.write_bytes(core.json_bytes({"note": "meaningful HEAD drift probe", "tag": "sstate"}))
        def _run(*args):
            res = subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True, env=env, timeout=60)
            if res.returncode != 0:
                raise AssertionError(f"git {' '.join(args)} failed: {res.stderr}")
            return res.stdout.strip()
        _run("add", probe_rel)
        orig_head = _run("rev-parse", "HEAD")
        fired_h = {"n": False}

        def _wrap_head(*a, **k):
            r = orig(*a, **k)
            fired_h["n"] = True
            _run("commit", "-m", "meaningful HEAD drift probe sstate")
            return r

        out_h = source_root / "orchestration/v2/stage-validation/EVIDENCE-sstate-head.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap_head):
            with self.assertRaisesRegex(ValueError, "HEAD moved|moved|HEAD"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out_h, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired_h["n"])
        self.assertFalse(out_h.exists())
        new_head = _run("rev-parse", "HEAD")
        self.assertNotEqual(new_head, orig_head, "HEAD must have moved via meaningful commit")
        print(f"HEAD_MOVED:{orig_head[:12]}->{new_head[:12]}")


class TestScalingMissingExtraSymlink(unittest.TestCase):
    def test_missing_extra_symlink(self) -> None:
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "smiss")
        cfg = chain["cfg"]
        print("SUPPLIED_SUBCASE:missing-selection")
        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-smiss.json"
        with self.assertRaisesRegex(ValueError, "missing|required"):
            sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        print("SUPPLIED_SUBCASE:extra-x")
        with self.assertRaisesRegex(ValueError, "unexpected|extra"):
            sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json", "extra-x": source_root / "candidate-matrix-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        print("SUPPLIED_SUBCASE:symlink-late")
        import unittest.mock as mock
        target = source_root / "candidate-matrix-v2.json"
        before = target.read_bytes()
        backup = target.with_suffix(".bak")
        backup.write_bytes(before)
        fired = {"n": False}
        orig = sv._validate_selection_complete_from_phase

        def _wrap(*a, **k):
            r = orig(*a, **k)
            fired["n"] = True
            target.unlink()
            os.symlink(str(backup), str(target))
            return r

        out2 = source_root / "orchestration/v2/stage-validation/EVIDENCE-smiss-sym.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
            with self.assertRaisesRegex(ValueError, "symlink|changed|not regular|bytes changed|traverses|O_NOFOLLOW|open"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": target, "candidate-selection": source_root / "candidate-selection-v2.json"}, out2, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"])
        self.assertFalse(out2.exists())
        try:
            target.unlink()
        except FileNotFoundError:
            pass
        if target.is_symlink() or target.exists():
            try:
                target.unlink()
            except FileNotFoundError:
                pass
        target.write_bytes(before)
        try:
            backup.unlink()
        except FileNotFoundError:
            pass


class TestScalingReportOuterReturn(unittest.TestCase):
    def test_report_tamper_after_write_refuses_return_preserves(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "srep")
        cfg = chain["cfg"]
        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-srep.json"
        orig_excl = sv._exclusive_write_report
        fired = {"n": False}

        def _tamper_excl(output_lex, expected_bytes):
            created = orig_excl(output_lex, expected_bytes)
            if str(output_lex) == str(out):
                fired["n"] = True
                # Tamper after actual write (different bytes, same inode): append one byte.
                with open(output_lex, "ab") as fh:
                    fh.write(b" ")
            return created

        print("REPORT_SUBCASE:tamper-different-bytes")
        with mock.patch.object(sv, "_exclusive_write_report", side_effect=_tamper_excl):
            with self.assertRaisesRegex(ValueError, "report bytes changed"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"], "write probe did not fire")
        self.assertTrue(out.is_file(), "owned report must be preserved on return failure")

    def test_report_leaf_symlink_swap_after_write_refuses(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "srep-sym")
        cfg = chain["cfg"]
        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-srep-sym.json"
        print("REPORT_SUBCASE:same-byte-leaf-symlink-swap-after-write")
        # Wrap low-level os.open used for exclusive create? Simpler: wrap Path.write_bytes? Our code uses os.open, not Path.write_bytes.
        # Wrap sv._exclusive_write_report to swap after actual write.
        orig_excl = sv._exclusive_write_report
        fired = {"n": False}

        def _wrap_excl(output_lex, expected_bytes):
            created = orig_excl(output_lex, expected_bytes)
            fired["n"] = True
            # Same-byte leaf symlink swap-after-write: replace file with symlink to same-byte copy in NEW fixture (not real repo).
            backup = output_lex.with_suffix(".bak-sym")
            backup.write_bytes(expected_bytes)
            try:
                os.unlink(output_lex)
            except FileNotFoundError:
                pass
            os.symlink(str(backup), str(output_lex))
            return created

        with mock.patch.object(sv, "_exclusive_write_report", side_effect=_wrap_excl):
            with self.assertRaisesRegex(ValueError, "symlink|alias|replaced|same-byte"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"])
        # Owned evidence preserved (file or symlink exists, no cleanup/rollback); record preserved originals (backup holds same bytes).
        self.assertTrue(os.path.lexists(out), "swapped target must exist (no cleanup)")
        # Restore for fixture cleanup (unlink symlink, restore bytes from backup to keep fixture tidy, then remove backup).
        try:
            if os.path.islink(out):
                os.unlink(out)
        except FileNotFoundError:
            pass
        backup = out.with_suffix(".bak-sym")
        if backup.is_file():
            # Restore original bytes (same-byte) as regular file for tidy cleanup, then remove backup? Actually out should be regular file with expected bytes? We don't know expected bytes (report bytes). Use backup bytes.
            try:
                out.write_bytes(backup.read_bytes())
            except OSError:
                pass
            try:
                backup.unlink()
            except FileNotFoundError:
                pass

    def test_report_ancestor_replace_after_write_refuses(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "srep-anc")
        cfg = chain["cfg"]
        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-srep-anc.json"
        print("REPORT_SUBCASE:ancestor-replace-same-bytes-after-write")
        orig_excl = sv._exclusive_write_report
        fired = {"n": False}

        def _wrap_excl2(output_lex, expected_bytes):
            created = orig_excl(output_lex, expected_bytes)
            fired["n"] = True
            # Ancestor replace with same bytes: replace parent dir with new dir containing same files (same bytes, different inode).
            parent = output_lex.parent
            grand = parent.parent
            tmp_backup = grand / (parent.name + ".bak-anc")
            # Record preserved originals: copy parent to backup (same bytes).
            import shutil
            if tmp_backup.exists():
                shutil.rmtree(tmp_backup, ignore_errors=True)
            shutil.copytree(parent, tmp_backup, symlinks=False)
            # Replace parent with fresh dir containing same files (copy back with new inodes)? Simplest: rename parent aside, recreate parent with same files from backup (new inodes, same bytes).
            staged = grand / (parent.name + ".staged-anc")
            if staged.exists():
                shutil.rmtree(staged, ignore_errors=True)
            parent.rename(staged)
            try:
                parent.mkdir(parents=True, exist_ok=True)
                for child in tmp_backup.iterdir():
                    if child.is_file():
                        (parent / child.name).write_bytes(child.read_bytes())
                # Output file itself is now missing (since we recreated parent without it). Recreate output file with same bytes but new inode (same-byte ancestor+leaf replacement).
                (parent / output_lex.name).write_bytes(expected_bytes)
            except OSError:
                pass
            # Leave staged aside for restore after test (record preserved originals in new fixture).
            return created

        with mock.patch.object(sv, "_exclusive_write_report", side_effect=_wrap_excl2):
            with self.assertRaisesRegex(ValueError, "ancestor|replaced|same-byte|changed|recheck"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"])
        self.assertTrue(os.path.lexists(out), "output must exist (no cleanup)")
        # Restore original parent from backup (recorded preserved originals, NEW fixture only, not real repo).
        import shutil
        parent = out.parent
        grand = parent.parent
        staged = grand / (parent.name + ".staged-anc")
        tmp_backup = grand / (parent.name + ".bak-anc")
        try:
            if parent.exists():
                shutil.rmtree(parent, ignore_errors=True)
            if tmp_backup.exists():
                tmp_backup.rename(parent)
            if staged.exists():
                shutil.rmtree(staged, ignore_errors=True)
        except OSError:
            pass


class TestScalingCfgSuppliedMutation(unittest.TestCase):
    def test_external_nested_mutation_cannot_alter_admitted(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "smut")
        cfg = chain["cfg"]
        # Pass SAME dict to public (not dict(supplied) copy), mutate external objects while original runs.
        supplied = {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}
        orig_matrix_sha = _sha_file(supplied["candidate-matrix"])
        fired = {"n": False}
        orig = sv._validate_selection_complete_from_phase

        def _wrap(*a, **k):
            fired["n"] = True
            cfg["orchestration"]["stage_plan"]["EVIDENCE_REVIEWED"]["next_state"] = "MUTATED"
            supplied["candidate-matrix"] = source_root / "architecture-v2.json"
            return orig(*a, **k)

        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-smut.json"
        print("MUTATION_SUBCASE:same-dict-external-mutation")
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
            ret = sv.validate_stage(root, cfg, state_abs, supplied, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertEqual(Path(str(ret)), Path(str(out)))
        self.assertTrue(fired["n"])
        report = core.load_json(out)
        self.assertEqual(report.get("from_state"), "EVIDENCE_REVIEWED")
        self.assertEqual(report.get("to_state"), "SELECTION_COMPLETE")
        # Validate admitted matrix ref unchanged (still original matrix SHA, not mutated architecture file).
        arts = {r["name"]: r for r in report.get("artifacts", [])}
        self.assertIn("candidate-matrix", arts)
        self.assertEqual(arts["candidate-matrix"]["sha256"], orig_matrix_sha)


class TestScalingSeamForwarding(unittest.TestCase):
    def test_phase_kwarg_forwarded_not_linenumber(self) -> None:
        import unittest.mock as mock
        import inspect
        from scripts import survey_stage_validation_v2 as sv
        sig = inspect.signature(sv._validate_stage_semantics)
        self.assertIn("_phase", sig.parameters)
        self.assertEqual(sig.parameters["_phase"].kind, inspect.Parameter.KEYWORD_ONLY)
        self.assertIsNone(sig.parameters["_phase"].default)
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sseam")
        cfg = chain["cfg"]
        seen = {}
        orig = sv._validate_stage_semantics

        def _wrap(*a, **k):
            seen["phase"] = k.get("_phase", "missing")
            return orig(*a, **k)

        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-sseam.json"
        with mock.patch.object(sv, "_validate_stage_semantics", side_effect=_wrap):
            sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertIsNotNone(seen.get("phase"), "optimized must pass own phase")

    def test_phase_expiry_and_misbound_refuses(self) -> None:
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sexp")
        cfg = chain["cfg"]
        print("PHASE_SUBCASE:genuine-factory-then-private-expiry-misbound")
        phase = sv._build_stage_validated_phase(root, state_abs, cfg, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, source_root / "orchestration/v2/stage-validation/EVIDENCE-sexp-probe.json")
        try:
            self.assertTrue(getattr(phase, "_valid", False))
            # Misbound repo must refuse via intended private check.
            bad = copy.copy(phase)
            bad.repo_root = Path("/tmp")
            with self.assertRaisesRegex(ValueError, "repo/State|mismatch|expired|identity"):
                sv._validate_stage_semantics(root, phase.cfg_deep, phase.state_doc, phase.profile_path, phase.profile_doc, {**phase.prior_frozen, **phase.current_frozen}, phase.current_frozen, phase.current_impl, phase.state_path, _phase=bad)
            # Misbound maps (mutated current in phase, good current passed) must refuse.
            bad2 = copy.copy(phase)
            bad2.current_frozen = dict(phase.current_frozen)
            # Corrupt one entry in the phase (misbound map), but pass the original good maps.
            first_key = sorted(bad2.current_frozen.keys())[0]
            bad2.current_frozen[first_key] = Path("/tmp/nonexistent.json")
            with self.assertRaisesRegex(ValueError, "current map|mismatch|expired"):
                sv._validate_stage_semantics(root, phase.cfg_deep, phase.state_doc, phase.profile_path, phase.profile_doc, {**phase.prior_frozen, **phase.current_frozen}, phase.current_frozen, phase.current_impl, phase.state_path, _phase=bad2)
            # Expiry after genuine factory must refuse (private check), while public with no ctx still accepts (proven by full tests).
            phase._valid = False
            with self.assertRaisesRegex(ValueError, "expired"):
                sv._validate_selection_complete_from_phase(root, phase)
            with self.assertRaisesRegex(ValueError, "expired"):
                sv._validate_stage_semantics(root, phase.cfg_deep, phase.state_doc, phase.profile_path, phase.profile_doc, {**phase.prior_frozen, **phase.current_frozen}, phase.current_frozen, phase.current_impl, phase.state_path, _phase=phase)
        finally:
            try:
                phase._valid = False
            except (AttributeError, TypeError):
                pass

    def test_parent_prepublish_wrapper_forwards_phase(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        from scripts import survey_research_authority_v2 as low
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sparwrap")
        cfg = chain["cfg"]
        state = core.load_json(state_abs)
        profile = core.load_json(root / state["profile"]["path"])
        from pathlib import Path as _P
        source_root_real = root / profile["paths"]["source_root"]
        guard = low.guard_path_for(source_root_real)
        self.assertFalse(guard.exists())
        state_before = state_abs.read_bytes()
        print("PARENT_SEAM_SUBCASE:old-prior-artifact-wrapper-forwards-phase-then-guard")
        orig_sem = sv._validate_stage_semantics

        def _inject_then_return(*args, **kwargs):
            # Must forward _phase kwarg (original), not deadline line-N instrumentation.
            self.assertIn("_phase", kwargs, "_phase kwarg must be forwarded by parent wrapper")
            ret = orig_sem(*args, **kwargs)
            guard.parent.mkdir(parents=True, exist_ok=True)
            guard.write_text("late-guard", encoding="utf-8")
            return ret

        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-sparwrap-bad.json"
        with mock.patch.object(sv, "_validate_stage_semantics", side_effect=_inject_then_return):
            with self.assertRaisesRegex(ValueError, "DM022_TRANSITION_ACTIVE|guard"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertFalse(out.exists())
        self.assertEqual(state_abs.read_bytes(), state_before)
        self.assertTrue(guard.is_file())
        guard.unlink()
        self.assertFalse(guard.exists())


class TestScalingOtherBranchesNoNewRequirements(unittest.TestCase):
    def test_default_other_branches_no_prearch_requirements(self) -> None:
        from scripts import survey_stage_validation_v2 as sv
        import tempfile
        print("OTHER_BRANCH_SUBCASE:non-prearch-lifecycle-returns-False")
        # Other lifecycles must default unchanged (False, no new PREARCH current requirements).
        for lc in ("ISSUE_INITIALIZED", "DISCOVERY_COLLECTED", "CANDIDATES_NORMALIZED", "ARCHITECTURE_ESTABLISHED", "DRAFT_COMPLETE"):
            st = {"lifecycle_state": lc, "checkpoint_provenance": {}}
            with tempfile.TemporaryDirectory() as td:
                self.assertFalse(sv._is_optimized_prearch_stage(Path(td), st), f"{lc} must not take optimized branch")
        # Malformed PREARCH must propagate (fail-closed), not fallback False.
        print("OTHER_BRANCH_SUBCASE:malformed-prearch-propagates-not-fallback")
        with tempfile.TemporaryDirectory() as td:
            bad_state = {"lifecycle_state": "EVIDENCE_REVIEWED", "checkpoint_provenance": {"evidence": {"path": "nonexistent-checkpoint.json", "sha256": "00" * 32}}}
            with self.assertRaises(ValueError, msg="malformed PREARCH must propagate, not fallback False"):
                sv._is_optimized_prearch_stage(Path(td), bad_state)


class TestScalingPublicPathParity(unittest.TestCase):
    def test_cwd_relative_output_writes_cwd_returns_same_relative(self) -> None:
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "spath-cwd")
        cfg = chain["cfg"]
        self.assertTrue(root.is_absolute() and state_abs.is_absolute())
        with tempfile.TemporaryDirectory() as cwd_td:
            cwd_path = Path(cwd_td)
            old_cwd = Path(os.getcwd())
            os.chdir(cwd_path)
            try:
                # CWD != repo, output relative (CWD-anchored, not repo-rebased).
                self.assertNotEqual(Path(os.getcwd()).resolve(), Path(str(root)).resolve())
                rel_out = Path("rel-out-test1.json")
                print(f"PATHPARITY_SUBCASE:cwd-relative-output:{cwd_path}/{rel_out}")
                ret = sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, rel_out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
                # Return SAME relative Path value, not repo-bound absolute.
                self.assertEqual(Path(str(ret)), rel_out)
                self.assertFalse(Path(str(ret)).is_absolute())
                # Writes CWD/rel-out, not repo/rel-out.
                self.assertTrue((cwd_path / rel_out).is_file())
                self.assertFalse((root / rel_out).exists())
                rep = core.load_json(cwd_path / rel_out)
                self.assertEqual(rep.get("from_state"), "EVIDENCE_REVIEWED")
                self.assertEqual(rep.get("check_id"), "CORE_STAGE_CONTRACT")
                # Report State/Profile/current refs correct (pinned SHAs, not rebased).
                state = core.load_json(state_abs)
                self.assertEqual(rep.get("issue_id"), state.get("issue_id"))
                self.assertEqual(rep["production_state"]["sha256"], _sha_file(state_abs))
                prof_path = root / state["profile"]["path"]
                self.assertEqual(rep["production_profile"]["sha256"], _sha_file(prof_path))
                arts = {r["name"]: r for r in rep.get("artifacts", [])}
                self.assertIn("candidate-matrix", arts)
                self.assertEqual(arts["candidate-matrix"]["sha256"], _sha_file(source_root / "candidate-matrix-v2.json"))
                print("PATHPARITY_PASS:cwd-relative-output")
            finally:
                os.chdir(old_cwd)

    def test_outside_absolute_output_writes_outside_returns_same_abs(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "spath-out")
        cfg = chain["cfg"]
        with tempfile.TemporaryDirectory() as out_td:
            out_dir = Path(out_td)
            # Positive: outside absolute writes outside, returns same abs.
            out_abs = out_dir / "r-outside-test2.json"
            print(f"PATHPARITY_SUBCASE:outside-abs-positive:{out_abs}")
            ret = sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out_abs, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertEqual(Path(str(ret)), out_abs)
            self.assertTrue(out_abs.is_absolute())
            self.assertTrue(out_abs.is_file())
            rep = core.load_json(out_abs)
            self.assertEqual(rep.get("from_state"), "EVIDENCE_REVIEWED")
            print("PATHPARITY_PASS:outside-abs-positive")
            # Before-write alias refusal: planted symlink at outside target refuses, no overwrite.
            planted = out_dir / "r-planted-test2.json"
            same_src = source_root / "candidate-matrix-v2.json"
            if planted.exists() or os.path.lexists(planted):
                try:
                    if planted.is_symlink() or planted.exists():
                        planted.unlink()
                except FileNotFoundError:
                    pass
            os.symlink(str(same_src), str(planted))
            print(f"PATHPARITY_SUBCASE:outside-abs-planted-symlink-before:{planted}")
            with self.assertRaisesRegex(ValueError, "symlink|refusing to overwrite|overwrite|alias"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, planted, datetime(2026, 10, 28, 3, 1, 0, tzinfo=timezone.utc))
            self.assertTrue(os.path.islink(planted))
            try:
                planted.unlink()
            except FileNotFoundError:
                pass
            print("PATHPARITY_PASS:outside-planted-symlink-before")
            # After-write same-byte leaf swap (outside abs): must refuse, preserved.
            out_swap = out_dir / "r-swap-test2.json"
            orig_excl = sv._exclusive_write_report
            fired = {"n": False}

            def _wrap_swap(output_abs_inner, expected_bytes):
                created = orig_excl(output_abs_inner, expected_bytes)
                if str(output_abs_inner) == str(out_swap):
                    fired["n"] = True
                    backup = output_abs_inner.with_suffix(".bak-swap")
                    backup.write_bytes(expected_bytes)
                    try:
                        os.unlink(output_abs_inner)
                    except FileNotFoundError:
                        pass
                    os.symlink(str(backup), str(output_abs_inner))
                return created

            print(f"PATHPARITY_SUBCASE:outside-abs-leaf-swap-after:{out_swap}")
            with mock.patch.object(sv, "_exclusive_write_report", side_effect=_wrap_swap):
                with self.assertRaisesRegex(ValueError, "symlink|alias|replaced|same-byte"):
                    sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out_swap, datetime(2026, 10, 28, 3, 2, 0, tzinfo=timezone.utc))
            self.assertTrue(fired["n"])
            self.assertTrue(os.path.lexists(out_swap))
            try:
                if os.path.islink(out_swap):
                    os.unlink(out_swap)
            except FileNotFoundError:
                pass
            bk = out_swap.with_suffix(".bak-swap")
            if bk.is_file():
                try:
                    out_swap.write_bytes(bk.read_bytes())
                except OSError:
                    pass
                try:
                    bk.unlink()
                except FileNotFoundError:
                    pass
            print("PATHPARITY_PASS:outside-leaf-swap-after")
            # Optional dotdot-symlink captured before collapse: a/../r with a symlink refuses.
            link_a = out_dir / "a-dotdot-test2"
            try:
                if os.path.lexists(link_a):
                    if os.path.islink(link_a) or os.path.isfile(link_a):
                        os.unlink(link_a)
                    else:
                        import shutil
                        shutil.rmtree(link_a, ignore_errors=True)
            except FileNotFoundError:
                pass
            os.symlink("/tmp", str(link_a))
            dotdot_out = out_dir / "a-dotdot-test2/../r-dotdot-test2.json"
            print(f"PATHPARITY_SUBCASE:dotdot-symlink-before-collapse:{dotdot_out}")
            with self.assertRaisesRegex(ValueError, "symlink|traverses|pre-collapse|alias"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, dotdot_out, datetime(2026, 10, 28, 3, 3, 0, tzinfo=timezone.utc))
            # Must not have written the wrong normalized location.
            self.assertFalse((out_dir / "r-dotdot-test2.json").exists())
            try:
                os.unlink(link_a)
            except FileNotFoundError:
                pass
            print("PATHPARITY_PASS:dotdot-symlink-before-collapse")

    def test_relative_repo_and_state_cwd_interpretation_works(self) -> None:
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "spath-rel")
        cfg = chain["cfg"]
        from scripts import survey_stage_validation_v2 as sv
        with tempfile.TemporaryDirectory() as cwd_td:
            cwd_path = Path(cwd_td)
            old_cwd = Path(os.getcwd())
            # CWD sibling of fixture repo (both under /tmp, NEW owned CWD, no writes to CWD here).
            # repo_rel/state_rel contain .. (sibling), must resolve via CWD, not double-rebased via repo.
            repo_rel = Path(os.path.relpath(str(root), str(cwd_path)))
            state_rel = Path(os.path.relpath(str(state_abs), str(cwd_path)))
            print(f"PATHPARITY_SUBCASE:rel-repo-rel-state:{repo_rel} / {state_rel} @CWD={cwd_path}")
            self.assertFalse(repo_rel.is_absolute())
            self.assertFalse(state_rel.is_absolute())
            os.chdir(cwd_path)
            try:
                self.assertNotEqual(Path(os.getcwd()).resolve(), Path(str(root)).resolve())
                out_abs = source_root / "orchestration/v2/stage-validation/EVIDENCE-spath-rel.json"
                state_before = core.load_json(state_abs)
                lc_before = state_before.get("lifecycle_state")
                ret = sv.validate_stage(repo_rel, cfg, state_rel, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out_abs, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
                self.assertEqual(Path(str(ret)), out_abs)
                self.assertTrue(out_abs.is_file())
                state_after = core.load_json(state_abs)
                # Standard authority works, positive State lifecycle unchanged (validate does not advance).
                self.assertEqual(state_after.get("lifecycle_state"), lc_before)
                rep = core.load_json(out_abs)
                self.assertEqual(rep.get("from_state"), lc_before)
                self.assertEqual(rep.get("issue_id"), state_after.get("issue_id"))
                print("PATHPARITY_PASS:rel-repo-rel-state")
            finally:
                os.chdir(old_cwd)


if __name__ == "__main__":
    unittest.main()
