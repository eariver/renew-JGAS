#!/usr/bin/env python3
"""DM022 C-integration: DIRECT + DERIVED operation with real-HEAD chain (owner C).

Scope: owner-C exclusive (`tests/test_dm022*.py` namespace). Standalone
`unittest.TestCase` (no inherited suite bloat); reuses A2's REAL operation methods
(`_make_evidence_reviewed_state`, `_prepare_and_decide`, now bound on a helper A2
instance) with a real-HEAD chain built here. Real committed synthetic source BEFORE
initialize (no fake SHA threading, no State rewrites, no mocks). Process-scoped Git
identity only (no `git config`, no `--allow-empty`), inert example.invalid origin,
independent temp-tree DBs. Honest `SYNTHETIC_FIXTURE_*` labels; no genuine approval.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import unittest
from pathlib import Path


def _sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _sha_tree(root: Path, issue_id: str) -> dict:
    """Immediate SHA-bearing inventory of sources/<issue>: kind+sha/mode/dirs/symlinks."""
    base = root / "sources" / issue_id
    out = {}
    for p in sorted(base.rglob("*")):
        rel = str(p.relative_to(root))
        if p.is_symlink():
            out[rel] = {"kind": "symlink", "target": os.readlink(p)}
        elif p.is_file():
            out[rel] = {"kind": "file", "sha256": _sha_file(p),
                        "bytes": p.stat().st_size, "mode": oct(p.stat().st_mode & 0o777)}
        elif p.is_dir():
            out[rel] = {"kind": "dir"}
    return out


def _git_run(root: Path, *args: str, env: dict) -> str:
    res = subprocess.run(
        ["git", *args], cwd=str(root), capture_output=True, text=True,
        env=env, timeout=120,
    )
    if res.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {res.stderr}")
    return res.stdout.strip()


def _git_env(identity: str) -> dict:
    user = f"Synthetic {identity}"
    email = f"{identity}@example.invalid"
    return {
        **os.environ,
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": user,
        "GIT_AUTHOR_EMAIL": email,
        "GIT_COMMITTER_NAME": user,
        "GIT_COMMITTER_EMAIL": email,
    }


class Dm022CDirectOperationTests(unittest.TestCase):
    """Weekly DIRECT + DERIVED positives via real A2 operation methods."""

    maxDiff = None

    def _a2(self):
        from tests.test_dm022_prearchitecture_acceptance_v2 import (
            Dm022A2OperationTests as _A2,
        )
        inst = _A2("test_weekly_prepare_adopt_resume_readback")
        inst._testMethodName = "test_weekly_prepare_adopt_resume_readback"
        return inst

    def _chain_root_real_head(self, research_profile: str, extra_records=(), extra_decisions=None,
                                base_obligations=(), include_base_in_effective=True,
                                primary_did="target-source"):
        from scripts import survey_production_v2 as core
        from scripts import survey_screening_v2 as screening
        from scripts import survey_evidence_v2 as evidence
        from tests import test_survey_evidence_v2 as evidence_tests

        helper = evidence_tests.SurveyEvidenceV2Tests(
            methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        self.addCleanup(helper.tearDown if hasattr(helper, "tearDown") else lambda: None)
        temp, root, cfg = helper.sandbox()
        self.addCleanup(temp.cleanup)
        # Shared sandbox already holds the real committed fixture DB: use the
        # actual existing HEAD (no duplicate init/remote/commit, no empty commit).
        env = _git_env(f"dm022-c-direct-{os.getpid()}")
        head = _git_run(root, "rev-parse", "HEAD", env=env)

        if research_profile == "THEMATIC":
            profile = core.thematic_profile(
                root, cfg,
                {"issue_id": "SP001",
                 "question": "How did a model lineage and its competing branch develop?",
                 "temporal_mode": "OPEN_HISTORY_AS_OF",
                 "as_of": "2026-08-22T02:00:00+09:00",
                 "scope_dimensions": ["lineage", "competition"]},
            )
        else:
            profile = core.weekly_profile(
                root, cfg, core.parse_instant("2026-08-22T02:00:00+09:00"), "2026-W33")
        profile_path, state_path = core.initialize(
            root, cfg, profile, head, "ARCHITECTURE_REVIEW",
            core.parse_instant("2026-08-22T02:05:00+09:00"))
        issue_id = core.load_json(state_path)["issue_id"]

        rec = helper.discovery(issue_id, "target-source")
        if base_obligations:
            rec["provenance"] = dict(rec.get("provenance", {}),
                                     obligation_ids=list(base_obligations))
        records = ([rec, *extra_records] if include_base_in_effective
                   else list(extra_records))
        decisions = ({"target-source": "KEEP"} if include_base_in_effective else {})
        decisions.update(extra_decisions or {})
        discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        screening.write_jsonl(discovery_path, records)
        package_path = screening.prepare_package(
            root, state_path, discovery_path,
            root / "sources" / issue_id / "screening" / "v2" / "package", head)
        package = core.load_json(package_path)
        results_dir = package_path.parent / "results"
        results_dir.mkdir(parents=True)
        for batch in package["input"]["batches"]:
            batch_rows = screening.read_jsonl(package_path.parent / batch["path"])
            result = {
                "schema_version": "2.0-rc1", "issue_id": issue_id,
                "batch_id": batch["batch_id"],
                "basis": screening.expected_result_basis(root, package_path, package, batch),
                "decisions": [{
                    "discovery_id": row["discovery_id"], "decision": "KEEP",
                    "reason": "explicit test disposition", "scope_tags": ["lineage"],
                    "duplicate_group": None,
                    "verification_targets": ["subject identity"],
                    "confidence": "high"} for row in batch_rows],
            }
            core.write_json(results_dir / f"{batch['batch_id']}.json", result)
        screening_acceptance = screening.accept_results(
            root, package_path, results_dir,
            root / "sources" / issue_id / "screening" / "v2" / "runs", head)

        ev_package_path = evidence.prepare_evidence_package(
            root, state_path, discovery_path, screening_acceptance,
            root / "sources" / issue_id / "evidence" / "v2" / "package", head)
        ev_package = core.load_json(ev_package_path)
        ev_results = ev_package_path.parent / "results"
        ev_results.mkdir(parents=True)
        for meta in ev_package["tasks"]:
            card = helper.card_for_task(root, ev_package_path, meta, status="VERIFIED")
            core.write_json(ev_results / Path(meta["path"]).name, card)
        evidence_acceptance = evidence.accept_evidence_results(
            root, ev_package_path, ev_results,
            root / "sources" / issue_id / "evidence" / "v2" / "runs", head)

        profile_doc = core.load_json(profile_path)
        accepted = core.load_json(evidence_acceptance)
        views_dir = root / "views-input"
        views_dir.mkdir(parents=True, exist_ok=True)
        for row in accepted["results"]:
            if profile_doc["research_profile"] == "THEMATIC":
                annotations = {
                    "lineage_role": "CORE", "branch_ids": ["main"],
                    "transition_ids": [],
                    "inheritance_note": "directly relevant to the lineage question",
                    "historical_attribution_caveat": None}
            elif profile_doc["research_profile"] == "WEEKLY":
                annotations = {
                    "why_this_issue": "material within the completed editorial window",
                    "window_relation": "MAIN_EVENT", "carry_over": False}
            else:
                annotations = {"period_role": "chronology", "chronology_relevance": True}
            view = {
                "schema_version": "2.0-rc1", "issue_id": profile_doc["issue_id"],
                "research_profile": profile_doc["research_profile"],
                "evidence_task_id": row["evidence_task_id"],
                "evidence_sha256": row["sha256"],
                "materiality": {"status": "MATERIAL",
                               "rationale": "explicit edition-level significance"},
                "scope_dimensions": list(profile_doc["research_scope"]["scope_dimensions"][:1]),
                "profile_annotations": annotations,
            }
            core.write_json(views_dir / evidence.view_filename(row["evidence_task_id"]), view)
        views_acceptance = evidence.accept_edition_views(
            root, profile_path, evidence_acceptance, views_dir,
            root / "views-accepted", head)

        ledger = evidence.build_materiality_ledger(
            root, profile_path, discovery_path, screening_acceptance,
            evidence_acceptance, views_acceptance, head)
        source_root = root / profile_doc["paths"]["source_root"]
        source_root.mkdir(parents=True, exist_ok=True)
        ledger_path = source_root / "materiality-ledger-v2.json"
        evidence.write_materiality_ledger(ledger_path, ledger)
        initial = profile_doc["research_scope"]["initial_obligations"]
        obligations = [{
            "obligation_id": r["obligation_id"], "dimension": r["dimension"],
            "description": r["description"], "status": "SATISFIED",
            "discovery_ids": [primary_did],
            "evidence_task_ids": [core.load_json(evidence_acceptance)["results"][0]["evidence_task_id"]],
            "rationale": "fixture evidence satisfies the obligation"} for r in initial]
        completeness = {
            "schema_version": "2.0-rc1", "issue_id": issue_id,
            "research_profile": research_profile,
            "basis": {"production_profile_sha256": _sha_file(profile_path),
                      "materiality_ledger_sha256": _sha_file(ledger_path)},
            "overall_status": "READY", "obligations": obligations,
            "residual_limitations": [], "closure": None}
        completeness_path = source_root / "profile-completeness-v2.json"
        completeness_path.write_bytes(
            (json.dumps(completeness, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
        return {
            "helper": helper, "root": root, "cfg": cfg, "profile_path": profile_path,
            "state_path": state_path, "discovery_path": discovery_path,
            "screening_acceptance": screening_acceptance, "package_path": ev_package_path,
            "evidence_acceptance": evidence_acceptance, "views_acceptance": views_acceptance,
            "ledger_path": ledger_path, "completeness_path": completeness_path,
            "issue_id": issue_id, "research_profile": research_profile}

    def test_c_direct_weekly_prepare_adopt_readback(self) -> None:
        """ONE Weekly DIRECT positive: prepare → adopt → readback → checker."""
        from scripts import survey_research_authority_v2 as low
        from scripts import survey_prearchitecture_acceptance_v2 as high

        a2 = self._a2()
        chain = self._chain_root_real_head("WEEKLY")
        state_abs = a2._make_evidence_reviewed_state(chain)
        out, request_path, decision_path = a2._prepare_and_decide(
            chain, state_abs, "rev-c-direct-1", ["target-source"])
        root = chain["root"]
        rev_rel = out["revision_root"]
        adopted = high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
        self.assertEqual(adopted.get("status"), "ADOPTED")
        self.assertTrue(adopted.get("guard_released"))
        rb = high.readback_revision(root, state_abs, root / rev_rel)
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        self.assertTrue(rb["research_acceptance"]["triplet"])
        errs = low.check_supersession_record_from_paths(
            root, root / f"{rev_rel}/checkpoint/record.json",
            root / f"{rev_rel}/proof/supersession-report.json",
            root / f"{rev_rel}/retention/state-before.json")
        self.assertEqual(errs, [], f"checker must pass on DIRECT adopted record: {errs}")

    def test_c_thematic_direct_prepare_adopt_readback(self) -> None:
        """THEMATIC positive: second supported route + pure parentOID oracles.

        A request-level DERIVED row with `local:`-namespaced parents passes
        Discovery normalization but fails A's raw string-array loss compare,
        while raw parents fail normalization: the namespaced-vs-raw parent
        linkage contract needs an A/root ruling before a request-level R!=E
        positive is meaningful (finding returned; no mock, no hack). This test
        proves the THEMATIC route operation plus both directions of the real
        loss predicate on its documented raw shapes.
        """
        from scripts import survey_screening_v2 as screening
        from scripts import survey_research_authority_v2 as low
        from scripts import survey_prearchitecture_acceptance_v2 as high

        a2 = self._a2()
        chain = self._chain_root_real_head("THEMATIC")
        state_abs = a2._make_evidence_reviewed_state(chain)
        out, request_path, decision_path = a2._prepare_and_decide(
            chain, state_abs, "rev-c-thematic-1", ["target-source"])
        root = chain["root"]
        rev_rel = out["revision_root"]
        adopted = high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
        self.assertEqual(adopted.get("status"), "ADOPTED")
        rb = high.readback_revision(root, state_abs, root / rev_rel)
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        errs = low.check_supersession_record_from_paths(
            root, root / f"{rev_rel}/checkpoint/record.json",
            root / f"{rev_rel}/proof/supersession-report.json",
            root / f"{rev_rel}/retention/state-before.json")
        self.assertEqual(errs, [], f"checker must pass on THEMATIC adopted record: {errs}")
        # Pure loss oracles on documented raw shapes (A helper contract):
        # inheritance carrier passes; unrelated-parent-only carrier refuses.
        root_recs = [{"discovery_id": "target-source",
                      "provenance": {"obligation_ids": ["O-ROOT-1"], "parent_refs": []}},
                     {"discovery_id": "derived-source",
                      "provenance": {"obligation_ids": ["O-ROOT-1"],
                                     "parent_refs": ["target-source"]}}]
        self.assertEqual(screening.find_declaration_loss(root_recs, root_recs), [])
        self.assertEqual(
            screening.find_declaration_loss(
                [{"discovery_id": "target-source",
                  "provenance": {"obligation_ids": ["O-ROOT-1"], "parent_refs": []}}],
                [{"discovery_id": "derived-source",
                  "provenance": {"obligation_ids": ["O-ROOT-1"],
                                 "parent_refs": ["unrelated-parent"]}}]),
            [("target-source", "O-ROOT-1")])


    def test_c_derived_weekly_true_r_not_equal_e(self) -> None:
        """Weekly DERIVED: accepted root R vs Screening-derived E (raw parent refs).

        Root JSONL holds a valid BASE record with a named obligation → Discovery
        acceptance (DCP). The effective set holds ONLY the expansion child
        (exact raw root-DID parent ref, checked by `validate_discovery_expansion`;
        never re-submitted to the Discovery normalizer as R, never duplicating
        root DIDs). SCP flows the E-based Screening acceptance; request Discovery
        binds E. Proves public HIGH prepare/adopt/readback + LOW proof with
        genuine R!=E.
        """
        import json as _json
        from scripts import survey_production_v2 as core
        from scripts import survey_screening_v2 as screening
        from scripts import survey_research_authority_v2 as low
        from scripts import survey_prearchitecture_acceptance_v2 as high

        a2 = self._a2()
        from tests import test_survey_evidence_v2 as evidence_tests
        helper_probe = evidence_tests.SurveyEvidenceV2Tests(
            methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        base_rec = helper_probe.discovery("2026-W33", "target-source")
        base_rec["provenance"] = dict(
            base_rec.get("provenance", {}), obligation_ids=["O-ROOT-1"])
        # Child covers the parent OID (inheritance) plus its own new OID.
        # Child inherits the parent source identity exactly (expansion contract:
        # same (source_type, collector_id, collector_run_id, locator), Raw union
        # subset, obligations subset of the parent union — no invention) and
        # differs only by DID/pass/parentage: genuine Screening-derived E.
        child_rec = dict(base_rec)
        child_rec["discovery_id"] = "derived-source"
        child_rec["provenance"] = {
            "origin": "REFERENCE_EXPANSION", "research_pass": 1,
            "parent_refs": ["target-source"],
            "obligation_ids": ["O-ROOT-1"],
            "reason": "synthetic Screening-derived child for R!=E proof"}
        # Effective set holds ONLY the derived child (no root-DID reuse).
        chain = self._chain_root_real_head(
            "WEEKLY", extra_records=[child_rec],
            extra_decisions={"derived-source": "KEEP"},
            include_base_in_effective=False, primary_did="derived-source")
        root = chain["root"]
        # Root-only JSONL for the DCP-bound acceptance (BASE, named OIDs).
        root_jsonl = root / "sources" / chain["issue_id"] / "discovery" / "discovery-root.jsonl"
        screening.write_jsonl(root_jsonl, [base_rec])
        root_acc = a2._materialize_production_discovery_acceptance(chain, root_jsonl)
        state_abs = a2._make_evidence_reviewed_state(chain, root_acceptance_path=root_acc)
        profile_doc = _json.loads(chain["profile_path"].read_bytes())
        scope_dim = profile_doc["research_scope"]["scope_dimensions"][0]
        extra = [
            {"obligation_id": "O-ROOT-1", "dimension": scope_dim,
             "description": "Synthetic root obligation carried by derived-source",
             "status": "SATISFIED", "discovery_ids": ["derived-source"],
             "evidence_task_ids": [], "rationale": "synthetic derived fixture"}]
        out, request_path, decision_path = a2._prepare_and_decide(
            chain, state_abs, "rev-c-derived-1",
            ["derived-source"], extra_obligations=extra)
        rev_rel = out["revision_root"]
        adopted = high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
        self.assertEqual(adopted.get("status"), "ADOPTED")
        rb = high.readback_revision(root, state_abs, root / rev_rel)
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        errs = low.check_supersession_record_from_paths(
            root, root / f"{rev_rel}/checkpoint/record.json",
            root / f"{rev_rel}/proof/supersession-report.json",
            root / f"{rev_rel}/retention/state-before.json")
        self.assertEqual(errs, [], f"checker must pass on DERIVED adopted record: {errs}")
        # True R!=E oracle on the pinned COPY: root set is the single BASE DID,
        # effective set carries the derived child too.
        ctx = low.derive_ordinary_root_effective_context(
            root, request_path, root / f"{rev_rel}/retention/state-before.json")
        root_ids = sorted(r.get("discovery_id") for r in ctx["root_records"])
        eff_ids = sorted(r.get("discovery_id") for r in ctx["effective_records"])
        self.assertEqual(root_ids, ["target-source"])
        self.assertIn("derived-source", eff_ids)
        self.assertNotEqual(root_ids, eff_ids)
        # Second genuine correction with a NEW revision ID on the adopted state:
        # exercises repeat-correction operation (not same-id guard refusal).
        out2, request_path2, decision_path2 = a2._prepare_and_decide(
            chain, state_abs, "rev-c-derived-2",
            ["derived-source"], extra_obligations=extra)
        rev_rel2 = out2["revision_root"]
        self.assertNotEqual(rev_rel2, rev_rel)
        adopted2 = high.adopt_revision(root, state_abs, root / rev_rel2, decision_path2)
        self.assertEqual(adopted2.get("status"), "ADOPTED")
        # Downstream consumer: adopted State resolves PREARCH authority.
        auth = low.resolve_research_authority(root, state_abs)
        self.assertEqual(auth["family"], "PREARCH")
        # Guard/resume: completed revision reports ALREADY_ACTIVE (no writes).
        resumed = high.resume_revision(root, state_abs, root / rev_rel2)
        self.assertIn(resumed.get("status"),
                      ("ALREADY_ACTIVE", "RESUME_CLEARED", "RESUME_ADOPTED"))
        # Optional retention OUTSIDE the auto-cleaned TempDB (immutable revision
        # graph for final review). Enabled ONLY when the harness explicitly
        # supplies PROFILE_SUPPORT_RETAIN_ROOT; the path is normalized, jailed,
        # and each run gets a fresh exclusive directory (tempfile.mkdtemp) with
        # exclusive ("xb") file creation — never a hardcoded workspace path and
        # never a reused/overwritten filename within a retained run. Without the
        # variable the test stays an ordinary temp-fixture run (no retention).
        # In-temp operation outputs are asserted present either way.
        import os as _os
        import tempfile as _tempfile
        _retain_rels = [out["manifest_ref"]["path"],
                        f"{rev_rel}/checkpoint/record.json",
                        f"{rev_rel}/proof/supersession-report.json",
                        f"{rev_rel}/proof/proposed-graph-proof.json",
                        f"{rev_rel}/retention/state-before.json",
                        str(request_path.relative_to(root)),
                        str(decision_path.relative_to(root))]
        for _rel in _retain_rels:
            self.assertTrue((root / _rel).is_file(), f"operation output missing: {_rel}")
        _retain_root = _os.environ.get("PROFILE_SUPPORT_RETAIN_ROOT")
        if _retain_root is not None:
            _rb = Path(_retain_root).resolve()
            _rb.mkdir(parents=True, exist_ok=True)
            _run_dir = Path(_tempfile.mkdtemp(prefix="rev-c-derived-1-", dir=str(_rb)))
            _retained = {}
            for _rel in _retain_rels:
                _src = root / _rel
                _dst = _run_dir / Path(_rel).name
                with open(_dst, "xb") as _fh:
                    _fh.write(_src.read_bytes())
                _retained[Path(_rel).name] = {
                    "source": _rel, "sha256": _sha_file(_src),
                    "bytes": _src.stat().st_size,
                    "mode": oct(_src.stat().st_mode & 0o777)}
            with open(_run_dir / "manifest.json", "xb") as _fh:
                _fh.write((__import__("json").dumps(
                    {"revision": "rev-c-derived-1", "route": "WEEKLY_DERIVED_R_NOT_EQUAL_E",
                     "script": "tests/test_dm022_c_direct_operation_v2.py::"
                               "Dm022CDirectOperationTests::test_c_derived_weekly_true_r_not_equal_e",
                     "files": _retained},
                    ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
            self.assertEqual(len(_retained), 7)



    def test_c_negatives_profile_copy_retention_refuse_no_write(self) -> None:
        """Targeted negatives: exact mapped type+message, SHA inventories.

        N1 profile_ref SHA drift (AcceptanceError, pre-COPY, zero rev-dir
        writes); N2 tampered COPY (checker single-error list, inventory taken
        BEFORE byte restore); N3a pre-adopt double-prepare dir guard; N3b
        post-adopt stale reuse (exact staleness message, zero new files).
        """
        import copy as _copy
        import json as _json
        from scripts import survey_production_v2 as core
        from scripts import survey_research_authority_v2 as low
        from scripts import survey_prearchitecture_acceptance_v2 as high
        from scripts.survey_prearchitecture_acceptance_v2 import AcceptanceError

        a2 = self._a2()
        chain = self._chain_root_real_head("WEEKLY")
        root = chain["root"]
        state_abs = a2._make_evidence_reviewed_state(chain)
        issue_id = chain["issue_id"]

        # N1: tampered profile_ref SHA → HIGH prepare refuses (SizedRef binding),
        # before ANY revision dir appears.
        out0, req0, dec0 = a2._prepare_and_decide(chain, state_abs, "rev-c-neg-base", ["target-source"])
        before = _sha_tree(root, issue_id)
        bad_req = _copy.deepcopy(_json.loads(req0.read_bytes()))
        bad_req["revision_id"] = "rev-c-neg-n1"
        bad_req["profile_ref"]["sha256"] = "0" * 64
        bad_path = root / "sources" / issue_id / "request-rev-c-neg-n1.json"
        bad_path.write_bytes((_json.dumps(bad_req, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
        with self.assertRaises(AcceptanceError) as _cm:
            high.prepare_revision(root, state_abs, bad_path, "rev-c-neg-n1")
        self.assertEqual(
            str(_cm.exception),
            "HIGH current root/effective context refused before first COPY: "
            "request.profile_ref SHA drift: sources/2026-W33/production-profile.json")
        after = _sha_tree(root, issue_id)
        self.assertEqual(
            [k for k in after if k not in before and "revisions/rev-c-neg-n1" in k], [],
            f"N1 must write no revision dir before refusal: "
            f"{[k for k in after if k not in before]}")

        # N2: tampered retention COPY → detached checker returns the single
        # exact binding error; inventory captured BEFORE restoring COPY bytes.
        manifest = core.load_json(root / out0["manifest_ref"]["path"])
        rev_rel = out0["revision_root"]
        adopted0 = high.adopt_revision(root, state_abs, root / rev_rel, dec0)
        self.assertEqual(adopted0.get("status"), "ADOPTED")
        copy_rel = f"{rev_rel}/retention/state-before.json"
        raw = (root / copy_rel).read_bytes()
        (root / copy_rel).write_bytes(raw + b" ")
        try:
            errs = low.check_supersession_record_from_paths(
                root, root / f"{rev_rel}/checkpoint/record.json",
                root / f"{rev_rel}/proof/supersession-report.json",
                root / copy_rel)
            self.assertEqual(
                errs,
                ["adopted graph FULL validation failed: retained COPY does not match "
                 "checkpoint before_state sha"])
            _post_fault = _sha_tree(root, issue_id)
            self.assertNotEqual(_post_fault[copy_rel]["sha256"], before[copy_rel]["sha256"],
                                "tampered COPY must differ from healthy baseline")
        finally:
            (root / copy_rel).write_bytes(raw)

        # N3: same revision_id reuse → guard refuses (no overwrite, no repair).
        # N3a pre-adopt double-prepare: the first prepare owns the revision dir;
        # the second (fresh request, unchanged state) hits the dir guard.
        out_ok, req_ok, dec_ok = a2._prepare_and_decide(
            chain, state_abs, "rev-c-neg-n3", ["target-source"])
        with self.assertRaises(AcceptanceError) as _cm3a:
            high.prepare_revision(root, state_abs, req_ok, "rev-c-neg-n3")
        self.assertTrue(
            str(_cm3a.exception).startswith(
                "state-before COPY copy target already exists (no overwrite): "),
            f"N3a must hit the dir guard: {_cm3a.exception}")
        # N3b post-adopt reuse: the old request is stale (LIVE advanced) and
        # must refuse with no new revision writes either.
        adopted_ok = high.adopt_revision(root, state_abs, root / out_ok["revision_root"], dec_ok)
        self.assertEqual(adopted_ok.get("status"), "ADOPTED")
        snap_before = _sha_tree(root, issue_id)
        with self.assertRaises(AcceptanceError) as _cm3b:
            high.prepare_revision(root, state_abs, req_ok, "rev-c-neg-n3")
        self.assertEqual(
            str(_cm3b.exception),
            "LIVE state-before bytes != request.before_state.sha256")
        snap_after = _sha_tree(root, issue_id)
        self.assertEqual(set(snap_after) - set(snap_before), set(),
                         f"N3b reuse must write nothing: {sorted(set(snap_after) - set(snap_before))}")


    def test_c_binding_ref_mismatch(self) -> None:
        """Valid-control ref mismatches: exact type+message, SHA inventories.

        N4 SizedRef-valid alt Profile vs COPY profile; N5 canonical State-path
        mismatch; N6 discovery_ref path swapped to a SizedRef-valid non-effective
        file. Each mutates EXACTLY one binding on a healthy control; all refuse
        before first COPY with zero revision-dir writes.
        """
        import copy as _copy
        import json as _json
        from scripts import survey_prearchitecture_acceptance_v2 as high
        from scripts.survey_prearchitecture_acceptance_v2 import AcceptanceError

        a2 = self._a2()
        chain = self._chain_root_real_head("WEEKLY")
        root = chain["root"]
        issue_id = chain["issue_id"]
        state_abs = a2._make_evidence_reviewed_state(chain)
        profile_path = chain["profile_path"]

        # Healthy control first: prepare succeeds on this fixture.
        out_c, req_c, dec_c = a2._prepare_and_decide(chain, state_abs, "rev-c-bind-ok", ["target-source"])
        base_req = _json.loads(req_c.read_bytes())

        # N4: SizedRef-valid alternate Profile (real bytes) mismatching COPY profile.
        alt_profile = root / "sources" / issue_id / "profile-alt.json"
        alt_profile.write_bytes(profile_path.read_bytes())
        bad = _copy.deepcopy(base_req)
        bad["revision_id"] = "rev-c-bind-n4"
        bad["profile_ref"] = {"path": str(alt_profile.relative_to(root)),
                              "sha256": _sha_file(alt_profile),
                              "byte_count": alt_profile.stat().st_size}
        bad_path = root / "sources" / issue_id / "request-rev-c-bind-n4.json"
        bad_path.write_bytes((_json.dumps(bad, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
        before = _sha_tree(root, issue_id)
        with self.assertRaises(AcceptanceError) as _cm4:
            high.prepare_revision(root, state_abs, bad_path, "rev-c-bind-n4")
        self.assertEqual(
            str(_cm4.exception),
            "HIGH current root/effective context refused before first COPY: "
            "request Profile path/SHA must exactly match before_state.profile "
            "(path and hash, not just issue/research)")
        self.assertEqual([k for k in _sha_tree(root, issue_id) if k not in before
                          and "revisions/rev-c-bind-n4" in k], [])

        # N5: canonical State-path mismatch with otherwise-valid bound refs.
        bad5 = _copy.deepcopy(base_req)
        bad5["revision_id"] = "rev-c-bind-n5"
        bad5["before_state"] = dict(bad5["before_state"],
                                    path=f"sources/{issue_id}/elsewhere-state.json")
        bad5_path = root / "sources" / issue_id / "request-rev-c-bind-n5.json"
        bad5_path.write_bytes((_json.dumps(bad5, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
        before5 = _sha_tree(root, issue_id)
        with self.assertRaises(AcceptanceError) as _cm5:
            high.prepare_revision(root, state_abs, bad5_path, "rev-c-bind-n5")
        self.assertEqual(
            str(_cm5.exception),
            "request.before_state.path must be the canonical LIVE State path")
        self.assertEqual([k for k in _sha_tree(root, issue_id) if k not in before5
                          and "revisions/rev-c-bind-n5" in k], [])

        # N6: discovery_ref path swapped to the profile file (SizedRef-valid,
        # wrong target): refuses as non-effective path, not FileNotFound.
        prof_raw = profile_path.read_bytes()
        bad6 = _copy.deepcopy(base_req)
        bad6["revision_id"] = "rev-c-bind-n6"
        bad6["discovery_ref"] = {"path": str(profile_path.relative_to(root)),
                                 "sha256": __import__("hashlib").sha256(prof_raw).hexdigest(),
                                 "byte_count": len(prof_raw)}
        bad6_path = root / "sources" / issue_id / "request-rev-c-bind-n6.json"
        bad6_path.write_bytes((_json.dumps(bad6, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
        before6 = _sha_tree(root, issue_id)
        with self.assertRaises(AcceptanceError) as _cm6:
            high.prepare_revision(root, state_abs, bad6_path, "rev-c-bind-n6")
        self.assertEqual(
            str(_cm6.exception),
            "HIGH current root/effective context refused before first COPY: "
            "kernel request.discovery_ref.path does not resolve to the effective "
            "Discovery path")
        self.assertEqual([k for k in _sha_tree(root, issue_id) if k not in before6
                          and "revisions/rev-c-bind-n6" in k], [])

    def test_c_binding_integrity_drift(self) -> None:
        """Integrity/drift bindings: exact type+message, honest windows.

        N7 ghost DID refuses as RAW ResearchAuthorityError at exact non-DROP
        preflight AFTER the owned State COPY (retention/state-before.json +
        slot COPYs may exist) but BEFORE candidate package/cards construction
        (no candidate package/tasks/cards, no universal pre-write promise):
        canonical State bytes unchanged, no checkpoint/proof/guard writes.
        N8 flips an existing manifest snapshot row field (schema-valid) →
        prove row-inequality refusal. N9a labels the stored-request SHA drift
        honestly (integrity, not CURRENT proof). N9b tampers real fixture tool
        bytes post-prepare → strict public adopt refuses CURRENT drift with
        State unswitched (no authority rebinding to evade validation).
        """
        import copy as _copy
        import json as _json
        from scripts import survey_research_authority_v2 as low
        from scripts import survey_prearchitecture_acceptance_v2 as high
        from scripts.survey_prearchitecture_acceptance_v2 import AcceptanceError
        from scripts.survey_research_authority_v2 import ResearchAuthorityError

        a2 = self._a2()
        chain = self._chain_root_real_head("WEEKLY")
        root = chain["root"]
        issue_id = chain["issue_id"]
        state_abs = a2._make_evidence_reviewed_state(chain)

        # Healthy control first: prepare succeeds on this fixture.
        out_c, req_c, dec_c = a2._prepare_and_decide(chain, state_abs, "rev-c-bind-ok", ["target-source"])
        base_req = _json.loads(req_c.read_bytes())

        # N7: ghost record for an unknown DID. Refusal is at exact non-DROP
        # preflight AFTER the owned State COPY (retention/state-before.json +
        # slot COPYs may exist) but BEFORE candidate package/tasks/cards
        # construction; canonical State and all checkpoint/proof/guard outputs
        # stay untouched. No false universal zero-write claim.
        bad7 = _copy.deepcopy(base_req)
        bad7["revision_id"] = "rev-c-bind-n7"
        ghost = _copy.deepcopy(bad7["records"][0])
        ghost["discovery_id"] = "ghost-source"
        bad7["records"] = bad7["records"] + [ghost]
        bad7_path = root / "sources" / issue_id / "request-rev-c-bind-n7.json"
        bad7_path.write_bytes((_json.dumps(bad7, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
        state_pre = _sha_file(state_abs)
        before7 = _sha_tree(root, issue_id)
        with self.assertRaises(ResearchAuthorityError) as _cm7:
            high.prepare_revision(root, state_abs, bad7_path, "rev-c-bind-n7")
        self.assertEqual(
            str(_cm7.exception),
            "request.records must cover exact non-DROP Discovery IDs "
            "(no new/omitted/DROP/extra unused IDs allowed in same-State correction)")
        post7 = _sha_tree(root, issue_id)
        self.assertEqual(_sha_file(state_abs), state_pre,
                          "late ghost refusal must leave canonical State bytes unchanged")
        _ghost_new = {k: v for k, v in post7.items() if k not in before7
                      and k != str(bad7_path.relative_to(root))}
        self.assertFalse([k for k in _ghost_new if "/checkpoint/" in k or "/proof/" in k],
                          f"late ghost refusal must write no checkpoint/proof: {sorted(_ghost_new)}")
        # Timing: State COPY may exist (owned retention/state-before.json + slot
        # COPYs), but candidate package/cards must NOT yet be constructed (LOW
        # refuses before package derivation; HIGH never writes package/tasks).
        # No false universal zero-write claim.
        _prof7 = _json.loads(chain["profile_path"].read_bytes())
        _src_root7 = root / _prof7["paths"]["source_root"]
        _rev_root7 = _src_root7 / "research" / "v2" / "acceptance-revisions" / "rev-c-bind-n7"
        self.assertFalse((_rev_root7 / "candidate" / "package.json").exists(),
                         "ghost refusal must not construct candidate package (exact preflight before derivation)")
        self.assertFalse((_rev_root7 / "candidate" / "tasks").exists(),
                         "ghost refusal must not construct candidate tasks")
        self.assertFalse((_rev_root7 / "candidate" / "results").exists(),
                         "ghost refusal must not construct candidate cards")
        self.assertFalse((low.guard_path_for(_src_root7)).exists(),
                         "ghost refusal must claim no guard (no HIGH guard before package derivation)")

        # N8: manifest retention substitution on a schema-valid EXISTING field:
        # flip one stored snapshot row's present flag in place (finally
        # restored) → checker row-inequality refusal on the retained record.
        out8, req8, dec8 = a2._prepare_and_decide(chain, state_abs, "rev-c-bind-n8", ["target-source"])
        adopted8 = high.adopt_revision(root, state_abs, root / out8["revision_root"], dec8)
        self.assertEqual(adopted8.get("status"), "ADOPTED")
        man_path = root / out8["manifest_ref"]["path"]
        man_raw = man_path.read_bytes()
        man = _json.loads(man_raw)
        man_bad = _copy.deepcopy(man)
        _slot0 = man_bad["retention_snapshots"][0]["slot"]
        man_bad["retention_snapshots"][0] = dict(man_bad["retention_snapshots"][0], present=True)
        man_path.write_bytes((_json.dumps(man_bad, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
        try:
            _errs8 = low.check_supersession_record_from_paths(
                root, root / f"{out8['revision_root']}/checkpoint/record.json",
                root / f"{out8['revision_root']}/proof/supersession-report.json",
                root / f"{out8['revision_root']}/retention/state-before.json")
            self.assertEqual(
                _errs8,
                ["adopted graph FULL validation failed: checkpoint retention_plan "
                 f"inventory row != stored manifest snapshot for slot: {_slot0}"])
        finally:
            man_path.write_bytes(man_raw)

        # N9a: stored-request integrity (tool_shas tamper breaks the manifest's
        # request SHA binding) — labelled honestly, NOT CURRENT tool proof.
        out9, req9, dec9 = a2._prepare_and_decide(chain, state_abs, "rev-c-bind-n9", ["target-source"])
        tampered = _json.loads(req9.read_bytes())
        tampered["tool_pins"]["tool_shas"][0] = dict(tampered["tool_pins"]["tool_shas"][0], sha256="0" * 64)
        req9.write_bytes((_json.dumps(tampered, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
        with self.assertRaises(ResearchAuthorityError) as _cm9a:
            high.adopt_revision(root, state_abs, root / out9["revision_root"], dec9)
        self.assertEqual(
            str(_cm9a.exception),
            "manifest request SHA drift: sources/2026-W33/request-rev-c-bind-n9.json")

        # N9b: REAL current-source drift — tamper actual fixture tool bytes
        # post-prepare (no pin rebinding to evade validation) → strict public
        # adopt refuses CURRENT drift with State unswitched.
        outb, reqb, decb = a2._prepare_and_decide(chain, state_abs, "rev-c-bind-n9b", ["target-source"])
        state_pre_b = state_abs.read_bytes()
        tool_copy = root / "scripts" / "survey_research_authority_v2.py"
        tool_copy.write_bytes(tool_copy.read_bytes() + b"\n# synthetic CURRENT-drift probe\n")
        try:
            with self.assertRaises(AcceptanceError) as _cm9b:
                high.adopt_revision(root, state_abs, root / outb["revision_root"], decb)
            self.assertEqual(
                str(_cm9b.exception),
                "tool SHAs drift since prepare (refuse; NEW attempt required)")
        finally:
            pass
        self.assertEqual(state_abs.read_bytes(), state_pre_b,
                         "refused CURRENT-drift adopt must not switch State")

    def test_c_report_positive_control_extra_rows_pass(self) -> None:
        """Report predicates accept extra valid NamedRef + non-CORE review rows."""
        import hashlib as _hashlib
        import json as _json
        from scripts import survey_research_authority_v2 as low
        from scripts import survey_prearchitecture_acceptance_v2 as high

        a2 = self._a2()
        chain = self._chain_root_real_head("WEEKLY")
        root = chain["root"]
        # Extra valid NamedRef row: the real Discovery JSONL (not the acceptance
        # role) + an extra DETERMINISTIC non-CORE review over the same bytes.
        jsonl_rel = str(chain["discovery_path"].relative_to(root))
        jsonl_sha = _sha_file(chain["discovery_path"])
        extra_art = [{"name": "discovery-source-jsonl", "path": jsonl_rel, "sha256": jsonl_sha}]
        extra_rev = [{"check_id": "SUPPLEMENTAL_CONSISTENCY", "kind": "DETERMINISTIC",
                      "status": "PASS", "executor": "fixture", "evidence": "fixture",
                      "result": {"path": jsonl_rel, "sha256": jsonl_sha}}]
        state_abs = a2._make_evidence_reviewed_state(
            chain, extra_dcp_artifacts=extra_art, extra_dcp_reviews=extra_rev)
        out, req, dec = a2._prepare_and_decide(chain, state_abs, "rev-c-pc-1", ["target-source"])
        adopted = high.adopt_revision(root, state_abs, root / out["revision_root"], dec)
        self.assertEqual(adopted.get("status"), "ADOPTED")
        rb = high.readback_revision(root, state_abs, root / out["revision_root"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        errs = low.check_supersession_record_from_paths(
            root, root / f"{out['revision_root']}/checkpoint/record.json",
            root / f"{out['revision_root']}/proof/supersession-report.json",
            root / f"{out['revision_root']}/retention/state-before.json")
        self.assertEqual(errs, [], f"checker must pass with extra valid rows: {errs}")


if __name__ == "__main__":
    unittest.main()
