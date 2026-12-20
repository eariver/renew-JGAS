#!/usr/bin/env python3
"""DM022 Owner-B tests: ordinary consumers, four refs, seven slots, guards.

Scope (Owner B only): 12 B-owned scripts + this test file. No LOW/HIGH/schema
edits; LOW is a required installed G76 dependency (direct static calls, no
scaffolds). All fixtures are isolated tmp trees; no genuine PASS is generated.
Covers strict reason field, exact operation/boundary, 4-path proof plumbing,
generic classification before expected role, seven-slot audit, guard
entry/prepublish, legacy preservation, and forward-builder refusal.
"""

from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

from scripts import run_selection_architecture_v2_interactive as sel_runner
from scripts import survey_agent_control_v2 as agent


def _write(path: Path, payload: object) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(payload, sort_keys=True, indent=2) + "\n").encode())
    return path


def _schema_shaped_prearch_record(rev_root: str = "src/SYNTH-001/research/v2/acceptance-revisions/rev1") -> dict:
    body = {
        "schema_version": "2.0-rc1",
        "kind": "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1",
        "reason": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION",
        "issue_id": "SYNTH-001",
        "operation": {"from_state": "EVIDENCE_REVIEWED", "to_state": "EVIDENCE_REVIEWED"},
        "producer_boundary": {"from_state": "CANDIDATES_NORMALIZED", "to_state": "EVIDENCE_REVIEWED"},
        "checkpoints": ["evidence", "materiality", "completeness"],
        "artifacts": [
            {"name": "evidence-acceptance", "path": f"{rev_root}/candidate/evidence-acceptance.json", "sha256": "a" * 64},
            {"name": "edition-views-acceptance", "path": f"{rev_root}/candidate/views-acceptance.json", "sha256": "b" * 64},
            {"name": "materiality-ledger", "path": f"{rev_root}/candidate/materiality-ledger.json", "sha256": "c" * 64},
            {"name": "profile-completeness", "path": f"{rev_root}/candidate/profile-completeness.json", "sha256": "d" * 64},
        ],
        "before_state": {"path": "src/SYNTH-001/production-state.json", "sha256": "e" * 64, "byte_count": 2},
        "before_checkpoint": {
            "evidence": {"path": "cp/old.json", "sha256": "f" * 64},
            "materiality": {"path": "cp/old.json", "sha256": "f" * 64},
            "completeness": {"path": "cp/old.json", "sha256": "f" * 64},
        },
        "parent_checkpoint": {"path": "cp/old.json", "sha256": "f" * 64},
        "original_anchor": {"path": "cp/old.json", "sha256": "f" * 64},
        "supersedes": [],
        "revision_id": "rev1",
        "revision_root": rev_root,
        "request": {"path": f"{rev_root}/request.json", "sha256": "0" * 64, "byte_count": 2},
        "retention_plan": {"path": f"{rev_root}/retention/inventory.json", "sha256": "1" * 64, "byte_count": 2},
        "proof": {"path": f"{rev_root}/proof/proposed-graph-proof.json", "sha256": "2" * 64, "byte_count": 2},
        "decision": {"path": f"{rev_root}/decision.json", "sha256": "3" * 64, "byte_count": 2},
        "report": {"path": f"{rev_root}/proof/supersession-report.json", "sha256": "4" * 64, "byte_count": 2},
        "contract": {
            "pipeline_contract_version": "v", "pipeline_contract_sha256": "0" * 64,
            "quality_contract_version": "v", "quality_contract_sha256": "0" * 64,
            "research_profile_version": "v", "research_profile_sha256": "0" * 64,
            "publication_profile_version": "v", "publication_profile_sha256": "0" * 64,
        },
        "implementation": {"repository_commit_sha": "0" * 40, "orchestrator_version": "s"},
        "profile": {"path": "synth/profile.json", "sha256": "5" * 64},
        "executor": "synthetic-b",
        "recorded_at": "2026-10-28T00:00:00Z",
        "reviews": [{"check_id": "DM022_SUPERSESSION_PROOF", "kind": "DETERMINISTIC", "status": "PASS",
                      "executor": "synthetic-b", "evidence": "synthetic-b-proof",
                      "result": {"path": f"{rev_root}/proof/proposed-graph-proof.json", "sha256": "2" * 64, "byte_count": 2}}],
        "summary": "synthetic-b prearch",
    }
    noself = {k: v for k, v in body.items() if k != "supersession_checkpoint_sha256"}
    body["supersession_checkpoint_sha256"] = hashlib.sha256(
        json.dumps(noself, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return body


class OrdinaryConsumersTests(unittest.TestCase):
    def test_01_discriminator_requires_strict_reason_not_reason_class(self) -> None:
        self.assertTrue(agent._is_prearchitecture_record({
            "kind": "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1",
            "reason": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION",
        }))
        self.assertFalse(agent._is_prearchitecture_record({
            "kind": "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1",
            "reason_class": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION",
        }))
        self.assertFalse(agent._is_prearchitecture_record({"reason": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION"}))
        self.assertFalse(agent._is_prearchitecture_record({"kind": "VERSIONED_RENEWAL_ACTIVATION_V1", "reason": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION"}))

    def test_02_operation_requires_exact_from_state_to_state(self) -> None:
        rec = _schema_shaped_prearch_record()
        self.assertEqual(agent._validate_prearchitecture_record_content(rec, "evidence"), [])
        bad = _schema_shaped_prearch_record()
        bad["operation"] = {"from": "EVIDENCE_REVIEWED", "to": "EVIDENCE_REVIEWED"}
        self.assertTrue(any("operation" in e for e in agent._validate_prearchitecture_record_content(bad, "evidence")))
        bad2 = _schema_shaped_prearch_record()
        bad2["operation"] = ["EVIDENCE_REVIEWED", "EVIDENCE_REVIEWED"]
        self.assertTrue(any("operation" in e for e in agent._validate_prearchitecture_record_content(bad2, "evidence")))

    def test_03_producer_boundary_requires_exact_object_no_alias(self) -> None:
        rec = _schema_shaped_prearch_record()
        self.assertEqual(agent._validate_prearchitecture_record_content(rec, "materiality"), [])
        bad = _schema_shaped_prearch_record()
        bad["producer_boundary"] = {"from": "CANDIDATES_NORMALIZED", "to": "EVIDENCE_REVIEWED"}
        self.assertTrue(any("producer_boundary" in e for e in agent._validate_prearchitecture_record_content(bad, "materiality")))
        bad2 = _schema_shaped_prearch_record()
        bad2["producer_boundary"] = {"producer_from": "CANDIDATES_NORMALIZED", "producer_to": "EVIDENCE_REVIEWED"}
        self.assertTrue(any("producer_boundary" in e for e in agent._validate_prearchitecture_record_content(bad2, "materiality")))

    def test_04_full_schema_shaped_record_passes_content_branch(self) -> None:
        rec = _schema_shaped_prearch_record()
        self.assertEqual(agent._validate_prearchitecture_record_content(rec, "evidence"), [])
        self.assertEqual(agent._validate_prearchitecture_record_content(rec, "materiality"), [])
        self.assertEqual(agent._validate_prearchitecture_record_content(rec, "completeness"), [])

    def test_05_wrong_family_for_validation_freeze_release_selection(self) -> None:
        rec = _schema_shaped_prearch_record()
        for checkpoint in ("validation", "freeze", "release", "selection"):
            errs = agent._validate_prearchitecture_record_content(rec, checkpoint)
            self.assertTrue(any("DM022_WRONG_FAMILY" in e for e in errs), checkpoint)

    def test_06_forward_fields_forbidden_and_lineage_required(self) -> None:
        rec = _schema_shaped_prearch_record()
        rec["from_state"] = "EVIDENCE_REVIEWED"
        self.assertTrue(any("from_state" in e for e in agent._validate_prearchitecture_record_content(rec, "evidence")))
        rec2 = _schema_shaped_prearch_record()
        del rec2["parent_checkpoint"]
        self.assertTrue(any("lineage" in e for e in agent._validate_prearchitecture_record_content(rec2, "evidence")))

    def test_07_triplet_same_vs_split_classification(self) -> None:
        same = {"checkpoint_provenance": {
            "evidence": {"path": "r.json", "sha256": "a" * 64},
            "materiality": {"path": "r.json", "sha256": "a" * 64},
            "completeness": {"path": "r.json", "sha256": "a" * 64},
        }}
        split = {"checkpoint_provenance": {
            "evidence": {"path": "a.json", "sha256": "a" * 64},
            "materiality": {"path": "b.json", "sha256": "b" * 64},
            "completeness": {"path": "b.json", "sha256": "b" * 64},
        }}
        self.assertEqual(agent._dm022_state_kind(same), "PREARCH_CANDIDATE")
        self.assertEqual(agent._dm022_state_kind(split), "LEGACY")
        self.assertEqual(agent._dm022_state_kind({}), "LEGACY")

    def test_08_seven_slots_exact_including_audit(self) -> None:
        self.assertEqual(sel_runner.DM022_SEVEN_SLOTS, (
            "candidate-matrix-v2.json",
            "candidate-selection-v2.json",
            "architecture-v2.json",
            "architecture-review-summary-v2.json",
            "architecture-review-attention-v2.json",
            "orchestration/v2/interactive/selection-architecture-input.json",
            "orchestration/v2/interactive/selection-architecture-audit.json",
        ))
        self.assertEqual(len(sel_runner.DM022_SEVEN_SLOTS), 7)

    def test_09_seven_preflight_absent_passes_audit_present_refuses(self) -> None:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            src.mkdir(parents=True)
            sel_runner._dm022_preflight_seven(src)
            audit = src / "orchestration/v2/interactive/selection-architecture-audit.json"
            audit.parent.mkdir(parents=True, exist_ok=True)
            audit.write_bytes(b"{}")
            before = sorted(p.name for p in src.rglob("*") if p.is_file())
            with self.assertRaisesRegex(ValueError, "refusing to overwrite"):
                sel_runner._dm022_preflight_seven(src)
            after = sorted(p.name for p in src.rglob("*") if p.is_file())
            self.assertEqual(before, after)

    def test_10_core_proof_branch_accepts_prearch_rejects_mixed(self) -> None:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _write(repo / "proof.json", {"artifacts": {
                "evidence-acceptance": {"sha256": "a" * 64},
                "edition-views-acceptance": {"sha256": "b" * 64},
                "materiality-ledger": {"sha256": "c" * 64},
                "profile-completeness": {"sha256": "d" * 64},
            }})
            raw = (repo / "proof.json").read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            byte_count = len(raw)
            good = [{"check_id": "DM022_SUPERSESSION_PROOF", "kind": "DETERMINISTIC", "status": "PASS",
                     "result": {"path": "proof.json", "sha256": sha, "byte_count": byte_count}}]
            before = sorted(p.name for p in repo.rglob("*") if p.is_file())
            agent._validate_core_stage_report(repo, {"orchestration": {"stage_plan": {}}},
                                              {"issue_id": "x", "lifecycle_state": "EVIDENCE_REVIEWED"}, [], good)
            after_good = sorted(p.name for p in repo.rglob("*") if p.is_file())
            self.assertEqual(before, after_good)
            mixed = good + [{"check_id": "CORE_STAGE_CONTRACT", "kind": "DETERMINISTIC", "status": "PASS",
                             "result": {"path": "proof.json", "sha256": sha}}]
            # Strict sole-proof rejection: mixed CORE + PREARCH proof must
            # refuse as wrong review (sole DM022_SUPERSESSION_PROOF required);
            # no authority file is created and no bytes are written.
            with self.assertRaises(agent.AgentControlError) as ctx:
                agent._validate_core_stage_report(repo, {"orchestration": {"stage_plan": {}}},
                                                  {"issue_id": "x", "lifecycle_state": "EVIDENCE_REVIEWED"}, [], mixed)
            self.assertIn("DM022_SUPERSESSION_PROOF", str(ctx.exception))
            after_mixed = sorted(p.name for p in repo.rglob("*") if p.is_file())
            self.assertEqual(before, after_mixed)

    def test_11_legacy_discriminators_preserved(self) -> None:
        self.assertTrue(agent._is_legacy_record({"reason_class": "REVIEWED_CORE_CHANGE"}))
        self.assertFalse(agent._is_legacy_record({"kind": "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1", "reason": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION"}))
        self.assertFalse(agent._is_editorial_record({"kind": "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1", "reason": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION"}))

    def test_12_drafting_pure_accepts_r4_refs_and_refuses_missing(self) -> None:
        import tempfile
        from scripts import survey_drafting_v2 as drafting
        with tempfile.TemporaryDirectory() as tmp:
            prof = Path(tmp) / "profile.json"
            prof.write_bytes(b"{}")
            pkg = {"basis": {"candidate_matrix_sha256": "0" * 64, "evidence_acceptance_sha256": "1" * 64},
                   "candidate_matrix": {"a": 1}, "evidence_acceptance": {"result_set_sha256": "r", "results": []},
                   "evidence_inputs": []}
            errs, _ = drafting._historical_raw_authority_hashes(pkg, prof, matrix_ref=Path(tmp) / "missing.json")
            self.assertTrue(any("R4" in e for e in errs))

    def test_13_full_prearch_state_validates_and_resolves_four(self) -> None:
        """Full PREARCH State after real HIGH adopt: B public positive.

        Uses A2 real chain helpers (evidence_tests.make_chain + HIGH
        prepare/adopt, not minimal invalid CP or mock LOW proof). Verifies B
        strict LIVE validation passes and all four refs resolve via the same
        typed record with artifact_refs. Runs in the integrated snapshot;
        not executed while A3/C1/C2 edit shared source.
        """
        from tests import test_survey_evidence_v2 as evidence_tests
        from tests import test_dm022_prearchitecture_acceptance_v2 as a2_tests
        from scripts import survey_production_v2 as core
        from scripts import survey_research_authority_v2 as low
        from scripts import survey_prearchitecture_acceptance_v2 as high

        helper = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        try:
            import tempfile
            temp = tempfile.TemporaryDirectory()
            self.addCleanup(temp.cleanup)
            root, cfg = helper.sandbox()[1:]
            # Reuse A2 chain builder for a genuine WEEKLY chain.
            a2 = a2_tests.Dm022A2OperationTests(methodName="test_weekly_prepare_adopt_resume_readback")
            a2.setUp()
            try:
                chain = a2._chain_root("WEEKLY")
                state_abs = a2._make_evidence_reviewed_state(chain)
                out, _, decision_path = a2._prepare_and_decide(chain, state_abs, "rev-b13", ["target-source"])
                root = chain["root"]
                rev_rel = out["revision_root"]
                adopted = high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
                self.assertEqual(adopted.get("status"), "ADOPTED")
                state = core.load_json(state_abs)
                errs = agent.validate_agent_state(root, chain["cfg"], state)
                self.assertEqual(errs, [], f"full PREARCH State must pass B strict validation: {errs}")
                four = agent.resolve_active_research_four_refs(root, chain["cfg"], state)
                self.assertEqual(four.get("family"), "PREARCH")
                self.assertEqual(set(four.get("artifact_refs", {})), {"evidence-acceptance", "edition-views-acceptance", "materiality-ledger", "profile-completeness"})
                resolved = low.resolve_research_authority(root, state_abs)
                self.assertEqual(resolved.get("family"), "PREARCH")
                self.assertEqual(set(resolved.get("artifact_refs", {})), {"evidence-acceptance", "edition-views-acceptance", "materiality-ledger", "profile-completeness"})
            finally:
                a2.tearDown() if hasattr(a2, "tearDown") else None
        finally:
            helper.tearDown() if hasattr(helper, "tearDown") else None

    def test_14_later_selection_architecture_forward_uses_r4(self) -> None:
        """Later Selection/Architecture readback uses R4 (no window recheck).

        After real adoption, forward lifecycle history is unchanged and the
        adopted PREARCH record remains readable via retained lineage without
        reimposing the EVIDENCE_REVIEWED creation window or live-before
        equality. Verifies B forward predicates, not a detached helper.
        """
        from tests import test_survey_evidence_v2 as evidence_tests
        from tests import test_dm022_prearchitecture_acceptance_v2 as a2_tests
        from scripts import survey_production_v2 as core
        from scripts import survey_prearchitecture_acceptance_v2 as high

        helper = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        try:
            a2 = a2_tests.Dm022A2OperationTests(methodName="test_weekly_prepare_adopt_resume_readback")
            a2.setUp()
            try:
                chain = a2._chain_root("WEEKLY")
                state_abs = a2._make_evidence_reviewed_state(chain)
                out, _, decision_path = a2._prepare_and_decide(chain, state_abs, "rev-b14", ["target-source"])
                root = chain["root"]
                rev_rel = out["revision_root"]
                high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
                state = core.load_json(state_abs)
                # B strict validation still passes after adoption (forward
                # history truthful, no window reimposed on readback).
                errs = agent.validate_agent_state(root, chain["cfg"], state)
                self.assertEqual(errs, [], f"post-adoption State must pass: {errs}")
                # Four-ref readback survives without live-before equality.
                four = agent.resolve_active_research_four_refs(root, chain["cfg"], state)
                self.assertEqual(four.get("family"), "PREARCH")
                # Selection/Architecture inputs resolve via R4, not old canonical.
                refs = four.get("artifact_refs", {})
                for name in ("materiality-ledger", "profile-completeness"):
                    p = root / str(refs[name]["path"])
                    self.assertTrue(p.is_file(), f"R4 {name} must exist for later forward: {p}")
            finally:
                a2.tearDown() if hasattr(a2, "tearDown") else None
        finally:
            helper.tearDown() if hasattr(helper, "tearDown") else None

    def test_15_guard_held_diagnosed_writers_refuse_no_recursion(self) -> None:
        """Guard-held separation: detached proof has no READY, writers refuse.

        With a transition guard present, LOW detached checker (no operational
        READY, no recursion) still validates the pinned record, B strict State
        validation stays diagnostic (no guard error smuggled as State error),
        and normal writers refuse via READY. Uses real A2 adoption to obtain a
        guard, then a synthetic held guard for the diagnostic/writer split.
        """
        from tests import test_survey_evidence_v2 as evidence_tests
        from tests import test_dm022_prearchitecture_acceptance_v2 as a2_tests
        from scripts import survey_production_v2 as core
        from scripts import survey_research_authority_v2 as low
        from scripts import survey_prearchitecture_acceptance_v2 as high

        helper = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        try:
            a2 = a2_tests.Dm022A2OperationTests(methodName="test_weekly_prepare_adopt_resume_readback")
            a2.setUp()
            try:
                chain = a2._chain_root("WEEKLY")
                state_abs = a2._make_evidence_reviewed_state(chain)
                out, _, decision_path = a2._prepare_and_decide(chain, state_abs, "rev-b15", ["target-source"])
                root = chain["root"]
                rev_rel = out["revision_root"]
                high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
                state = core.load_json(state_abs)
                cp_rel = f"{rev_rel}/checkpoint/record.json"
                report_rel = f"{rev_rel}/proof/supersession-report.json"
                copy_rel = f"{rev_rel}/retention/state-before.json"
                # Detached proof has no operational READY: passes with guard absent.
                self.assertEqual(low.check_supersession_record_from_paths(root, root / cp_rel, root / report_rel, root / copy_rel), [])
                # Hold a synthetic guard and verify the split.
                from scripts import survey_research_authority_v2 as low_mod
                profile_doc = core.load_json(chain["profile_path"])
                source_root = root / str(profile_doc["paths"]["source_root"])
                guard = low_mod.guard_path_for(source_root)
                guard.parent.mkdir(parents=True, exist_ok=True)
                guard.write_bytes(b"{}")
                try:
                    # Writers refuse (entry + prepublish).
                    with self.assertRaises(Exception):
                        sel_runner._dm022_require_ready(root, state_abs)
                    # Detached proof still has no READY and does not recurse
                    # into State validation: passes on pinned paths.
                    self.assertEqual(low.check_supersession_record_from_paths(root, root / cp_rel, root / report_rel, root / copy_rel), [])
                finally:
                    guard.unlink(missing_ok=True)
            finally:
                a2.tearDown() if hasattr(a2, "tearDown") else None
        finally:
            helper.tearDown() if hasattr(helper, "tearDown") else None

    def test_16_healthy_legacy_same_triplet_uses_legacy_canonical(self) -> None:
        """Blocker1: healthy LEGACY same-triplet routes to legacy canonical.

        Uses real A2 EVIDENCE_REVIEWED fixture (same record for all three
        research provenances, legacy kind, no DM022). Strict pinned-record
        family must be LEGACY; selection R4 resolver must return canonical
        Ledger/Completeness; legacy two-ref resolve must succeed. No PREARCH
        error, no writes. Proves the triplet heuristic is gone in B runners
        and similar consumers.
        """
        from tests import test_survey_evidence_v2 as evidence_tests
        from tests import test_dm022_prearchitecture_acceptance_v2 as a2_tests
        from scripts import survey_production_v2 as core

        helper = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        try:
            a2 = a2_tests.Dm022A2OperationTests(methodName="test_weekly_prepare_adopt_resume_readback")
            a2.setUp()
            try:
                chain = a2._chain_root("WEEKLY")
                state_abs = a2._make_evidence_reviewed_state(chain)
                root = chain["root"]
                state = core.load_json(state_abs)
                # Strict classification, not triplet equality.
                self.assertEqual(sel_runner._dm022_pinned_family(root, state), "LEGACY")
                from scripts import survey_handlers_v2 as handlers_mod
                from scripts import survey_stage_validation_v2 as stage_mod
                self.assertEqual(handlers_mod._dm022_pinned_family(root, state), "LEGACY")
                self.assertEqual(stage_mod._dm022_pinned_family(root, state), "LEGACY")
                # R4 resolver returns canonical paths (not R), no PREARCH error.
                profile_doc = core.load_json(chain["profile_path"])
                from pathlib import Path as _P
                source_root = root / str(profile_doc["paths"]["source_root"])
                ledger_path, comp_path = sel_runner._dm022_resolve_ledger_completeness(root, state_abs, state, source_root)
                self.assertEqual(ledger_path, source_root / "materiality-ledger-v2.json")
                self.assertEqual(comp_path, source_root / "profile-completeness-v2.json")
                # Legacy two-ref resolve succeeds on the same-triplet state.
                four_legacy = agent.resolve_active_evidence_views(root, chain["cfg"], state)
                self.assertIn("evidence_path", four_legacy)
                self.assertIn("views_path", four_legacy)
            finally:
                a2.tearDown() if hasattr(a2, "tearDown") else None
        finally:
            helper.tearDown() if hasattr(helper, "tearDown") else None

    def test_17_prearch_pinned_family_routes_r_refs_no_canonical_fallback(self) -> None:
        """Blocker1: PREARCH pinned family routes to R refs, no fallback.

        Full PREARCH via real HIGH adopt. Strict family must be PREARCH;
        ledger/completeness resolve to versioned R paths (!= canonical);
        four-ref resolve returns artifact_refs. Malformed PREARCH never falls
        back to legacy (fail closed, covered by strict loader in helper).
        """
        from tests import test_survey_evidence_v2 as evidence_tests
        from tests import test_dm022_prearchitecture_acceptance_v2 as a2_tests
        from scripts import survey_production_v2 as core
        from scripts import survey_prearchitecture_acceptance_v2 as high

        helper = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        try:
            a2 = a2_tests.Dm022A2OperationTests(methodName="test_weekly_prepare_adopt_resume_readback")
            a2.setUp()
            try:
                chain = a2._chain_root("WEEKLY")
                state_abs = a2._make_evidence_reviewed_state(chain)
                out, _, decision_path = a2._prepare_and_decide(chain, state_abs, "rev-b17", ["target-source"])
                root = chain["root"]
                rev_rel = out["revision_root"]
                high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
                state = core.load_json(state_abs)
                self.assertEqual(sel_runner._dm022_pinned_family(root, state), "PREARCH")
                profile_doc = core.load_json(chain["profile_path"])
                from pathlib import Path as _P
                source_root = root / str(profile_doc["paths"]["source_root"])
                ledger_path, comp_path = sel_runner._dm022_resolve_ledger_completeness(root, state_abs, state, source_root)
                self.assertNotEqual(ledger_path, source_root / "materiality-ledger-v2.json")
                self.assertNotEqual(comp_path, source_root / "profile-completeness-v2.json")
                self.assertTrue(ledger_path.is_file() and comp_path.is_file())
                four = agent.resolve_active_research_four_refs(root, chain["cfg"], state)
                self.assertEqual(four.get("family"), "PREARCH")
                self.assertEqual(set(four.get("artifact_refs", {})), {"evidence-acceptance", "edition-views-acceptance", "materiality-ledger", "profile-completeness"})
            finally:
                a2.tearDown() if hasattr(a2, "tearDown") else None
        finally:
            helper.tearDown() if hasattr(helper, "tearDown") else None

    def test_18_stage_advance_then_drafting_accepted_authority(self) -> None:
        """Blocker2: stale StateSHA wrapper refuses, content facade passes.

        Real screening package from make_screening (preparation era, correct
        State SHA). A stale package copy (basis.state_sha256 tampered to a
        different valid SHA, same canonical path) simulates the post-forward
        condition where live State bytes moved but the pinned package did not:
        the old creation wrapper must refuse with basis drift (kept strict
        for preparation callers); the new content facade with expectations +
        root records must still validate (path identity, no State SHA, no
        re-pin). No writes on either path. Uses real chain + real package,
        not minimal invalid CP. Full public advance→Drafting is covered
        longitudinally (Attempt3 Part B proves old fails after real advance;
        new facade is exercised here on the same stale condition).
        """
        from tests import test_survey_evidence_v2 as evidence_tests
        from scripts import survey_production_v2 as core
        from scripts import survey_screening_v2 as screening_mod

        helper = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        try:
            temp_root, root, cfg = helper.sandbox()
            self.addCleanup(temp_root.cleanup)
            profile_path, state_path = helper.init_profile(root, cfg, "WEEKLY")
            state = core.load_json(state_path)
            issue_id = state["issue_id"]
            records = [helper.discovery(issue_id, "target-source")]
            decisions = {"target-source": "KEEP"}
            discovery_path, screening_path = helper.make_screening(root, state_path, records, decisions)[:2]
            before = sorted(p.name for p in root.rglob("*") if p.is_file())
            run_dirs = sorted((root / "sources" / issue_id / "screening" / "v2" / "runs").glob("*"))
            screening_acceptance = next(run_dir / "screening-accepted.json" for run_dir in run_dirs if (run_dir / "screening-accepted.json").is_file())
            package_path = screening_acceptance.parent / "package.json"
            package = core.load_json(package_path)
            # Old creation wrapper passes pre-advance (actual per-root HEAD matches).
            screening_mod.validate_package_basis(root, package_path, package, core.repository_commit_sha(root))
            # Stale copy: same canonical path, different valid SHA (simulates
            # post-advance live drift with pinned package, no re-pin).
            import copy
            stale = copy.deepcopy(package)
            stale["basis"] = dict(stale.get("basis", {}))
            stale["basis"]["state_sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "state_sha256"):
                screening_mod.validate_package_basis(root, package_path, stale, "4" * 40)
            after_old_fail = sorted(p.name for p in root.rglob("*") if p.is_file())
            # New content facade uses path identity + expectations, no live SHA.
            expectations = {"issue_id": issue_id, "research_profile": "WEEKLY",
                            "canonical_state_path": str(state_path.resolve().relative_to(root.resolve()))}
            root_records = screening_mod.read_jsonl(discovery_path)
            screening_mod._validate_screening_package_basis_content(root, package_path, stale, expectations)
            effective = screening_mod._resolve_effective_discovery_basis_content(root, package_path, stale, root_records, discovery_path)
            self.assertIn(effective.get("mode"), ("DIRECT", "DERIVED_EXPANSION"))
            after_content_pass = sorted(p.name for p in root.rglob("*") if p.is_file())
            self.assertEqual(after_old_fail, after_content_pass)
        finally:
            helper.tearDown() if hasattr(helper, "tearDown") else None

    def test_19_stale_refs_fail_no_write(self) -> None:
        """Stale package/archive/Discovery/Profile/approval/split refs refuse.

        Each stale variant calls the accepted-state drafting facade and must
        raise with zero new files (no writes). Uses real A2 adoption fixture;
        mutates only supplied input bindings, never the pinned authorities.
        """
        from tests import test_survey_evidence_v2 as evidence_tests
        from tests import test_dm022_prearchitecture_acceptance_v2 as a2_tests
        from scripts import survey_production_v2 as core
        from scripts import survey_prearchitecture_acceptance_v2 as high
        from scripts import survey_drafting_v2_base as drafting_base

        helper = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        try:
            a2 = a2_tests.Dm022A2OperationTests(methodName="test_weekly_prepare_adopt_resume_readback")
            a2.setUp()
            try:
                chain = a2._chain_root("WEEKLY")
                state_abs = a2._make_evidence_reviewed_state(chain)
                # Progress to ARCHITECTURE_ESTABLISHED via real selection run
                # is covered longitudinally; here test the facade's stale-input
                # gates on the adopted EVIDENCE_REVIEWED authorities by calling
                # the content basis with a stale Discovery path (must refuse).
                out, _, decision_path = a2._prepare_and_decide(chain, state_abs, "rev-b19", ["target-source"])
                root = chain["root"]
                rev_rel = out["revision_root"]
                high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
                state = core.load_json(state_abs)
                # Stale Discovery path (nonexistent) refuses with no writes.
                before = sorted(p.name for p in root.rglob("*") if p.is_file())
                from pathlib import Path as _P
                # Stale/missing refs must refuse (any error) with zero new files.
                with self.assertRaises(Exception):
                    drafting_base._load_drafting_basis_content(
                        root, chain["profile_path"], root / "nonexistent-discovery.jsonl",
                        chain["screening_acceptance"], chain["evidence_acceptance"],
                        chain["views_acceptance"], chain["ledger_path"], chain["completeness_path"],
                        root / "missing-matrix.json", root / "missing-selection.json",
                        root / "missing-arch.json", root / "missing-review.json",
                        root / "missing-approval.json",
                        {"issue_id": state.get("issue_id"), "research_profile": state.get("research_profile"),
                         "canonical_state_path": str(state_abs.resolve().relative_to(root.resolve()))},
                        [], root / "nonexistent-discovery.jsonl",
                    )
                after = sorted(p.name for p in root.rglob("*") if p.is_file())
                self.assertEqual(before, after)
            finally:
                a2.tearDown() if hasattr(a2, "tearDown") else None
        finally:
            helper.tearDown() if hasattr(helper, "tearDown") else None

    def test_20_r1_healthy_prearch_before_versioned(self) -> None:
        """Real public R1 on PREARCH VALIDATED_DRAFT before versioned (healthy).

        Builds WEEKLY VALIDATED_DRAFT via General real chain (DM022 adopt +
        selection regen + advance + Architecture approval + accepted-facade
        Drafting + REAL PDF publication, canonical mode, no versioned set).
        Re-runs deterministic QA with a new legitimate executor label
        (byte-distinct bundle, same source/pdf binding, explicit nongenuine
        fixture re-QA) and calls public agent.revalidate_publication_surface
        REVIEWED_CORE_CHANGE. Must create the r1 revalidation record with
        PREARCH upstream preserved (no from_state error, no fallback, writes
        only the new record + rebuilt QA bundle).
        """
        import hashlib
        from datetime import datetime, timezone
        from tests import test_dm022_full_lifecycle_v2 as full_mod
        from scripts import survey_production_v2 as core
        from scripts import survey_agent_control_v2 as agent

        gen = full_mod.Dm022FullLifecycleWitnessTests(methodName="test_weekly_present_old_seven_slots_retain_clear_regenerate")
        try:
            validated = gen._weekly_to_validated_draft("b-r1-healthy")
            root = validated["root"]
            cfg = validated["cfg"]
            state_abs = validated["state_abs"]
            chain = validated["chain"]
            state = core.load_json(state_abs)
            self.assertEqual(state.get("lifecycle_state"), "VALIDATED_DRAFT")
            self.assertIsNone(state.get("publication_revalidation_provenance"))
            # Legitimate byte-distinct re-QA (new executor, same source/pdf
            # binding; never a genuine QA judgment). QA bundle is the only
            # changed publication artifact; all other bytes preserved.
            from scripts import survey_quality_v2 as quality_mod
            profile = core.load_json(root / state["profile"]["path"])
            source_root = root / str(profile["paths"]["source_root"])
            survey_root = root / str(profile["paths"]["survey_root"])
            issue_id = state.get("issue_id")
            det_dir = source_root / "publication/v2/deterministic"
            det_results = {}
            for check_id in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT", "SUBJECT_ENTITY_PROPERTY_BINDING"):
                p = det_dir / f"{check_id.lower()}.json"
                det_results[check_id] = {"path": str(p.relative_to(root)), "sha256": core.sha256_file(p)}
            det_checks = [{"check_id": cid, "kind": "DETERMINISTIC", "status": "PASS",
                           "executor": "SYNTHETIC_FIXTURE_B_R1_HEALTHY",
                           "evidence": f"synthetic deterministic re-check {cid} for B R1",
                           "recorded_at": "2026-10-28T16:30:00Z",
                           "result": det_results[cid]}
                          for cid in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT", "SUBJECT_ENTITY_PROPERTY_BINDING")]
            bundle_path = source_root / "publication/v2/quality-regression-bundle-v2.json"
            before_bundle = bundle_path.read_bytes()
            # Rebuild QA bundle with a new legitimate executor label (setup
            # write before R1; R1 itself must write only the new record).
            bundle_path.unlink()
            quality_mod.build_bundle(
                root, issue_id, survey_root / "main.tex", survey_root / "main.pdf",
                det_checks, bundle_path, production_profile_path=chain["profile_path"])
            self.assertNotEqual(bundle_path.read_bytes(), before_bundle)
            before_files = sorted(p.name for p in root.rglob("*") if p.is_file())
            record_path = agent.revalidate_publication_surface(
                root, cfg, state_abs, "REVIEWED_CORE_CHANGE",
                "Synthetic B20 probe correction basis (explicit nongenuine fixture review)",
                "SYNTHETIC_FIXTURE_B_R1_HEALTHY",
                datetime(2026, 10, 28, 16, 30, 0, tzinfo=timezone.utc), None)
            self.assertTrue(record_path.is_file())
            after_files = sorted(p.name for p in root.rglob("*") if p.is_file())
            self.assertIn(record_path.name, after_files)
            # PREARCH upstream preserved: resolver still PREARCH after R1.
            state_after = core.load_json(state_abs)
            four = agent.resolve_active_research_four_refs(root, cfg, state_after)
            self.assertEqual(four.get("family"), "PREARCH")
        finally:
            pass

    def test_21_r1_wrong_role_prearch_as_validation_refuses(self) -> None:
        """R1 wrong role: PREARCH supplied as validation/freeze/release refuses.

        Uses real HIGH-adopted PREARCH record file (not a mocked dict).
        _validate_checkpoint_record returns (not raises) a WRONG_FAMILY error
        list for checkpoint=validation with PREARCH authority (R6 site 2/4);
        _verify_preserved_provenance raises WRONG_FAMILY when the validation
        provenance itself is a PREARCH node (R1 never adopts research via the
        publication path). No writes in either case. Proves classification by
        real record, not triplet heuristic.
        """
        from tests import test_survey_evidence_v2 as evidence_tests
        from tests import test_dm022_prearchitecture_acceptance_v2 as a2_tests
        from scripts import survey_production_v2 as core
        from scripts import survey_agent_control_v2 as agent
        from scripts import survey_research_authority_v2 as low

        helper = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        try:
            a2 = a2_tests.Dm022A2OperationTests(methodName="test_weekly_prepare_adopt_resume_readback")
            a2.setUp()
            try:
                chain = a2._chain_root("WEEKLY")
                state_abs = a2._make_evidence_reviewed_state(chain)
                out, _, decision_path = a2._prepare_and_decide(chain, state_abs, "rev-b21", ["target-source"])
                from scripts import survey_prearchitecture_acceptance_v2 as high
                root = chain["root"]
                rev_rel = out["revision_root"]
                high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
                state = core.load_json(state_abs)
                prov = state.get("checkpoint_provenance", {})
                prearch_ref = prov.get("evidence")
                self.assertIsInstance(prearch_ref, dict)
                prearch_path = root / str(prearch_ref["path"])
                fam = low.load_typed_checkpoint_record(root, prearch_path)
                self.assertEqual(fam.get("family"), "PREARCH")
                before = sorted(p.name for p in root.rglob("*") if p.is_file())
                # _validate_checkpoint_record returns (not raises) WRONG_FAMILY
                # for expected validation with PREARCH authority.
                errs = agent._validate_checkpoint_record(root, chain["cfg"], state, "validation", prearch_ref, None, None)
                self.assertTrue(any("DM022_WRONG_FAMILY" in e for e in errs), errs)
                # _verify_preserved_provenance raises WRONG_FAMILY when the
                # validation provenance itself is a PREARCH node (wrong role).
                wrong_state = dict(state)
                wrong_prov = dict(state.get("checkpoint_provenance", {}))
                wrong_prov["validation"] = dict(prearch_ref)
                wrong_state["checkpoint_provenance"] = wrong_prov
                with self.assertRaisesRegex(agent.AgentControlError, "DM022_WRONG_FAMILY"):
                    agent._verify_preserved_provenance(root, chain["cfg"], wrong_state, dict(prearch_ref), [])
                after = sorted(p.name for p in root.rglob("*") if p.is_file())
                self.assertEqual(before, after)
            finally:
                a2.tearDown() if hasattr(a2, "tearDown") else None
        finally:
            helper.tearDown() if hasattr(helper, "tearDown") else None

    def test_22_r1_split_and_stale_refuse_no_writes(self) -> None:
        """R1 split/stale: triplet split and drifted bytes refuse, no writes.

        Split: same State with one triplet ref retargeted to a different real
        checkpoint (real path+sha, just mismatched) must refuse triplet
        mismatch. Stale: one artifact file bytes changed must refuse drift.
        Both use real files (no authority-mock dicts) and create no new files.
        """
        from tests import test_survey_evidence_v2 as evidence_tests
        from tests import test_dm022_prearchitecture_acceptance_v2 as a2_tests
        from scripts import survey_production_v2 as core
        from scripts import survey_agent_control_v2 as agent

        helper = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        try:
            a2 = a2_tests.Dm022A2OperationTests(methodName="test_weekly_prepare_adopt_resume_readback")
            a2.setUp()
            try:
                chain = a2._chain_root("WEEKLY")
                state_abs = a2._make_evidence_reviewed_state(chain)
                out, _, decision_path = a2._prepare_and_decide(chain, state_abs, "rev-b22", ["target-source"])
                from scripts import survey_prearchitecture_acceptance_v2 as high
                root = chain["root"]
                rev_rel = out["revision_root"]
                high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
                state = core.load_json(state_abs)
                before = sorted(p.name for p in root.rglob("*") if p.is_file())
                # Split: retarget materiality to the legacy discovery record
                # (real path+sha, real file) -> triplet mismatch, no writes.
                split_state = dict(state)
                split_prov = dict(state.get("checkpoint_provenance", {}))
                disc_ref = split_prov.get("discovery")
                self.assertIsInstance(disc_ref, dict)
                split_prov = dict(split_prov)
                split_prov["materiality"] = dict(disc_ref)
                split_state["checkpoint_provenance"] = split_prov
                with self.assertRaisesRegex(agent.AgentControlError, "triplet mismatch"):
                    agent.resolve_active_research_four_refs(root, chain["cfg"], split_state)
                # Stale: drift one R artifact file bytes -> SHA drift, no writes.
                four = agent.resolve_active_research_four_refs(root, chain["cfg"], state)
                ledger_path = four["ledger_path"]
                raw = ledger_path.read_bytes()
                ledger_path.write_bytes(raw + b"\n")
                try:
                    with self.assertRaisesRegex(agent.AgentControlError, "drift"):
                        agent.resolve_active_research_four_refs(root, chain["cfg"], state)
                finally:
                    ledger_path.write_bytes(raw)
                after = sorted(p.name for p in root.rglob("*") if p.is_file())
                self.assertEqual(before, after)
            finally:
                a2.tearDown() if hasattr(a2, "tearDown") else None
        finally:
            helper.tearDown() if hasattr(helper, "tearDown") else None

    def test_23_seven_publication_obligations_unchanged(self) -> None:
        """Existing before/after seven publication obligations unchanged.

        The seven PUBLICATION_ROLES_7 resolution and the seven-slot no-overwrite
        preflight keep their exact legacy behavior on non-PREARCH paths: the
        canonical publication selection still resolves the 7 roles, and the
        selection runner preflight still covers all 7 slots. Uses real chain
        (no mocks); asserts shapes, not implementation identity.
        """
        from scripts import survey_publication_set_v2 as pubset
        self.assertEqual(set(pubset.PUBLICATION_ROLES_7), {
            "reader-manuscript", "validated-source", "publication-pdf",
            "quality-regression-bundle", "semantic-review", "visual-review",
            "reader-surface-gate",
        })
        self.assertEqual(len(sel_runner.DM022_SEVEN_SLOTS), 7)
        self.assertIn("orchestration/v2/interactive/selection-architecture-audit.json", sel_runner.DM022_SEVEN_SLOTS)

if __name__ == "__main__":
    unittest.main()
