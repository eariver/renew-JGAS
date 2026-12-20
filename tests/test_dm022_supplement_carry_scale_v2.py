#!/usr/bin/env python3
"""DM022 supplement-carry full-size structural witnesses (synthetic, not publisher semantic).

Two isolated synthetic fixtures exercising normal HIGH prepare->adopt/readback
with unchanged + replaced supplement authority at full task counts:

- W34-scale (WEEKLY): 409 tasks, 401 supplement-bound, 428 supplement entries
  (374x1 + 27x2 multi-source), 428 unique Raw files (selected shape: no
  duplicates; real 428/425 duplicate shape documented as not replicated).
  Affected 4 + unaffected 397 supp-bound + 8 Discovery-only.
- SP-scale (THEMATIC): 160 tasks, 28 supplement-bound, 30 entries (26x1 + 2x2
  multi-source), 30 unique Raw files. Affected 4 + unaffected 24 supp-bound +
  132 Discovery-only.

Synthetic DIDs/claims/Raw (example.invalid, SYNTHETIC_FIXTURE_*), no real
publisher semantics, no manual package patch/token echo/stub proof/edited
accepted history. Preserves ALL unaffected record fields exact (prior records
deepcopy), inspects views/cards/ledger rows/task identities, rows_checked +
mechanical allowlist. Structural full-size witnesses, not semantic acceptance
of real W34/SP material and not WEEKLY DERIVED/Special route proofs (those
remain in test_dm022_supplement_carry_v2).
"""

from __future__ import annotations

import copy as _copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import survey_production_v2 as core
from scripts import survey_research_authority_v2 as low
from scripts import survey_prearchitecture_acceptance_v2 as high
from tests import dm022_prearchitecture_fixtures_v2 as fix
from tests import test_survey_evidence_v2 as evidence_tests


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


def _git_env(ident: str) -> dict:
    user = f"Synthetic {ident}-{os.getpid()}"
    email = f"{ident}-{os.getpid()}@example.invalid"
    return {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": user, "GIT_AUTHOR_EMAIL": email,
            "GIT_COMMITTER_NAME": user, "GIT_COMMITTER_EMAIL": email}


def _git_run(root: Path, *args: str, env: dict) -> str:
    return subprocess.run(["git", *args], cwd=str(root), check=True,
                          capture_output=True, text=True, env=env, timeout=120).stdout.strip()


class SupplementCarryScaleTests(unittest.TestCase):
    def _a2(self):
        from tests import test_dm022_prearchitecture_acceptance_v2 as a2mod
        return a2mod.Dm022A2OperationTests(methodName="test_weekly_prepare_adopt_resume_readback")

    def _build_chain(self, research_profile: str, dids: list[str]):
        helper = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        self.addCleanup(helper.tearDown if hasattr(helper, "tearDown") else lambda: None)
        temp, root, cfg = helper.sandbox()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = helper.init_profile(root, cfg, research_profile)
        issue_id = core.load_json(state_path)["issue_id"]
        records = [helper.discovery(issue_id, d) for d in dids]
        decisions = {d: "KEEP" for d in dids}
        discovery_path, screening_acceptance = helper.make_screening(root, state_path, records, decisions)
        package_path, evidence_acceptance = helper.make_evidence(root, state_path, discovery_path, screening_acceptance)
        views_acceptance = helper.make_views(root, profile_path, evidence_acceptance)
        from scripts import survey_evidence_v2 as evidence_mod
        ledger = evidence_mod.build_materiality_ledger(root, profile_path, discovery_path, screening_acceptance,
                                                       evidence_acceptance, views_acceptance, core.repository_commit_sha(root))
        profile_doc = core.load_json(profile_path)
        source_root = root / profile_doc["paths"]["source_root"]
        source_root.mkdir(parents=True, exist_ok=True)
        ledger_path = source_root / "materiality-ledger-v2.json"
        evidence_mod.write_materiality_ledger(ledger_path, ledger)
        initial = profile_doc["research_scope"]["initial_obligations"]
        obligations = [{"obligation_id": r["obligation_id"], "dimension": r["dimension"], "description": r["description"],
                        "status": "SATISFIED", "discovery_ids": [dids[0]],
                        "evidence_task_ids": [core.load_json(evidence_acceptance)["results"][0]["evidence_task_id"]],
                        "rationale": "fixture satisfies"} for r in initial]
        completeness = {"schema_version": "2.0-rc1", "issue_id": issue_id, "research_profile": research_profile,
                        "basis": {"production_profile_sha256": _sha_file(profile_path), "materiality_ledger_sha256": _sha_file(ledger_path)},
                        "overall_status": "READY", "obligations": obligations, "residual_limitations": [],
                        "closure": {"expansion_passes": 1, "final_pass_new_sources": 0, "final_pass_new_material_obligations": 0,
                                    "final_pass_new_material_obligations_open": 0, "targeted_gap_fill_completed": True,
                                    "open_material_obligations": 0, "limitations": [], "status": "COMPLETE"} if research_profile == "THEMATIC" else None}
        completeness_path = source_root / "profile-completeness-v2.json"
        _write(completeness_path, completeness)
        return {"helper": helper, "root": root, "cfg": cfg, "profile_path": profile_path, "state_path": state_path,
                "discovery_path": discovery_path, "screening_acceptance": screening_acceptance, "package_path": package_path,
                "evidence_acceptance": evidence_acceptance, "views_acceptance": views_acceptance,
                "ledger_path": ledger_path, "completeness_path": completeness_path,
                "issue_id": issue_id, "research_profile": research_profile, "dids": dids}

    def _build_supplement_scale(self, chain: dict, supp_map: dict[str, int], output_name: str, replaced_dids: set[str] | None = None) -> tuple[Path, dict[str, list[str]]]:
        """Build supplement manifest with per-DID entry counts (multi-source). Returns (manifest, sid_by_did list)."""
        from scripts import survey_evidence_v2 as evidence_mod
        root: Path = chain["root"]
        issue_id: str = chain["issue_id"]
        issue_root = root / "sources" / issue_id
        replaced = replaced_dids or set()
        sources = []
        sid_by_did: dict[str, list[str]] = {}
        idx = 1
        for did in sorted(supp_map):
            for k in range(supp_map[did]):
                if did in replaced and k == 0:
                    rp = issue_root / f"raw/auth-{did}-r2.html"
                else:
                    rp = issue_root / f"raw/auth-{did}-{k}.html" if supp_map[did] > 1 else issue_root / f"raw/auth-{did}.html"
                rp.parent.mkdir(parents=True, exist_ok=True)
                tag = "-r2" if (did in replaced and k == 0) else ""
                rp.write_bytes(f"scale supplement {did} {k}{tag}\n".encode() * 4)
                sid = f"supplement-src-{idx:016x}"
                idx += 1
                sources.append({"supplement_source_id": sid, "discovery_id": did,
                                "evidence_task_id": evidence_mod.stable_task_id(issue_id, did),
                                "locator": f"https://example.invalid/{did}-authority-{k}",
                                "source_type": "paper", "source_class": "PRIMARY_PAPER",
                                "title": f"Authority {did} {k}", "published_at": "2026-08-22T00:00:00Z",
                                "accessed_at": "2026-08-23T00:00:00Z",
                                "raw_path": rp.relative_to(root).as_posix(),
                                "raw_sha256": _sha_file(rp), "byte_count": rp.stat().st_size,
                                "relation": "scale supplement authority"})
                sid_by_did.setdefault(did, []).append(sid)
        head = core.repository_commit_sha(root)
        manifest_path = evidence_mod.build_evidence_authority_supplement(
            root, issue_id, issue_root, chain["discovery_path"], chain["screening_acceptance"], sources,
            root / "sources" / issue_id / output_name,
            supplement_id=f"supplement-scale-{output_name}", implementation_sha=head)
        return manifest_path, sid_by_did

    def _build_request_scale(self, a2, chain: dict, state_abs: Path, revision_id: str, affected: list[str],
                             supp_manifest: Path | None, sid_by_did: dict[str, list[str]],
                             prior_records_by_did: dict[str, dict] | None = None,
                             extra_obligations: list[dict] | None = None) -> tuple[Path, Path]:
        import copy as _copy_mod
        root: Path = chain["root"]
        cfg: dict = chain["cfg"]
        profile_path: Path = chain["profile_path"]
        head = _git_run(root, "rev-parse", "HEAD", env=_git_env(f"dm022-scale-{os.getpid()}"))
        tree = _git_run(root, "rev-parse", "HEAD^{tree}", env=_git_env(f"dm022-scale-{os.getpid()}"))
        contract = core.contract_identity(root, cfg, chain["research_profile"],
                                          "WEEKLY_MAGAZINE" if chain["research_profile"] == "WEEKLY" else "LONGFORM_SPECIAL")
        tool_paths = ["scripts/survey_research_authority_v2.py", "scripts/survey_prearchitecture_acceptance_v2.py",
                      "schemas/dm022-revision-request-v2.schema.json", "schemas/dm022-revision-manifest-v2.schema.json",
                      "schemas/dm022-revision-proof-v2.schema.json", "schemas/dm022-preadoption-report-v2.schema.json",
                      "schemas/dm022-supersession-checkpoint-v2.schema.json"]
        tool_shas = [{"path": p, "sha256": _sha_file(root / p)} for p in tool_paths]
        state_doc = core.load_json(state_abs)
        state_rel = str(state_abs.relative_to(root))
        from scripts import survey_screening_v2 as screening_mod
        discoveries = screening_mod.read_jsonl(chain["discovery_path"])
        screening_doc = core.load_json(chain["screening_acceptance"])
        dec_map = {r["discovery_id"]: r["decision"] for r in screening_doc.get("decisions", [])}
        non_drop = [d["discovery_id"] for d in discoveries if dec_map.get(d["discovery_id"]) in ("KEEP", "MAYBE", "INSPECT")]
        profile_doc = core.load_json(profile_path)
        records = []
        for did in sorted(non_drop):
            if prior_records_by_did is not None and did not in affected and did in prior_records_by_did:
                rec = _copy_mod.deepcopy(prior_records_by_did[did])
                if did in sid_by_did:
                    rec["source_bindings"] = list(sid_by_did[did])
                else:
                    rec.pop("source_bindings", None)
                records.append(rec)
                continue
            is_affected = did in affected
            claim_text = f"Synthetic scale revised claim for {did} ({revision_id})" if is_affected else f"Synthetic scale preserved claim for {did}"
            rec: dict[str, Any] = {"discovery_id": did, "status": "VERIFIED",
                "entity": {"entity_id": f"ent-{did}", "canonical_name": f"Entity {did}", "entity_type": "MODEL",
                           "organization": "Synthetic Org", "canonical_url": None},
                "artifact_type": "MODEL",
                "claims": [{"text": claim_text, "evidence_class": "PRIMARY_FACT", "context": None}],
                "limitations": [],
                "verification": [{"target": "subject identity", "status": "VERIFIED", "finding": "synthetic verification"}],
                "materiality": "MATERIAL", "materiality_rationale": f"Synthetic scale rationale for {did} {revision_id}",
                "scope_dimensions": list(profile_doc["research_scope"]["scope_dimensions"][:1])}
            if chain["research_profile"] == "WEEKLY":
                rec.update({"window_relation": "MAIN_EVENT", "carry_over": False})
            else:
                rec.update({"lineage_role": "CORE", "branch_ids": ["b1"], "transition_ids": ["t1"],
                            "inheritance_note": None, "historical_attribution_caveat": None})
            if did in sid_by_did:
                rec["source_bindings"] = list(sid_by_did[did])
            records.append(rec)
        initial = profile_doc["research_scope"]["initial_obligations"]
        obligations = [{"obligation_id": r["obligation_id"], "dimension": r["dimension"], "description": r["description"],
                        "status": "SATISFIED", "discovery_ids": sorted(non_drop)[:1], "evidence_task_ids": [],
                        "rationale": "synthetic"} for r in initial]
        for extra in extra_obligations or []:
            obligations.append(dict(extra))
        raw_dir = root / "sources" / chain["issue_id"] / "raw-dm022"
        raw_dir.mkdir(parents=True, exist_ok=True)
        for did in affected:
            claim = next(r["claims"][0]["text"] for r in records if r["discovery_id"] == did)
            raw_payload = (f"Synthetic scale raw for {did} {revision_id}\nClaim: {claim}\n").encode()
            (raw_dir / f"{did}-{revision_id}.html").write_bytes(raw_payload)
        supp_ref = None
        if supp_manifest is not None:
            raw = supp_manifest.read_bytes()
            supp_ref = {"path": str(supp_manifest.relative_to(root)), "sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)}
        prov = state_doc["checkpoint_provenance"]
        request = {"schema_version": "2.0-rc1", "issue_id": chain["issue_id"], "revision_id": revision_id,
                   "research_profile": chain["research_profile"],
                   "before_state": {"path": state_rel, "sha256": _sha_file(state_abs), "byte_count": state_abs.stat().st_size},
                   "before_checkpoint": {"evidence": prov["evidence"], "materiality": prov["materiality"], "completeness": prov["completeness"]},
                   "profile_ref": {"path": str(profile_path.relative_to(root)), "sha256": _sha_file(profile_path), "byte_count": profile_path.stat().st_size},
                   "discovery_ref": {"path": str(chain["discovery_path"].relative_to(root)), "sha256": _sha_file(chain["discovery_path"]), "byte_count": chain["discovery_path"].stat().st_size},
                   "screening_ref": {"path": str(chain["screening_acceptance"].relative_to(root)), "sha256": _sha_file(chain["screening_acceptance"]), "byte_count": chain["screening_acceptance"].stat().st_size},
                   "work": {"expected_head": head, "expected_tree": tree}, "affected_ids": sorted(affected),
                   "supplement_manifest": supp_ref, "records": records,
                   "completeness": {"obligations": obligations, "residual_limitations": [],
                                     "closure": {"expansion_passes": 1, "final_pass_new_sources": 0, "final_pass_new_material_obligations": 0,
                                                 "final_pass_new_material_obligations_open": 0, "targeted_gap_fill_completed": True,
                                                 "open_material_obligations": 0, "limitations": [], "status": "COMPLETE"} if chain["research_profile"] == "THEMATIC" else None},
                   "runner": {"provider": "SYNTHETIC_FIXTURE_PROVIDER", "model": "SYNTHETIC_FIXTURE_MODEL_DM022_SCALE",
                              "invocation": f"SYNTHETIC_FIXTURE_INVOCATION_{revision_id}", "generated_at": "2026-10-28T00:00:00Z"},
                   "tool_pins": {"repository_commit_sha": head, "orchestrator_version": cfg["orchestrator_version"],
                                 "contract": contract, "tool_shas": tool_shas},
                   "recorded_at": "2026-10-28T00:00:00Z", "executor": fix.SYNTHETIC_EXECUTOR}
        request_path = root / "sources" / chain["issue_id"] / f"request-{revision_id}.json"
        _write(request_path, request)
        return request_path, root / "sources" / chain["issue_id"] / f"decision-{revision_id}.json"

    def _prepare_and_decide_scale(self, chain: dict, state_abs: Path, revision_id: str, affected: list[str],
                                  supp_manifest: Path | None, sid_by_did: dict[str, list[str]],
                                  prior_records_by_did: dict[str, dict] | None = None):
        root: Path = chain["root"]
        request_path, decision_path = self._build_request_scale(None, chain, state_abs, revision_id, affected, supp_manifest, sid_by_did, prior_records_by_did, None)
        out = high.prepare_revision(root, state_abs, request_path, revision_id)
        manifest = core.load_json(root / out["manifest_ref"]["path"])
        decision = {"schema_version": "2.0-rc1", "issue_id": chain["issue_id"], "revision_id": revision_id,
                    "manifest_ref": {"path": out["manifest_ref"]["path"], "sha256": out["manifest_ref"]["sha256"], "byte_count": out["manifest_ref"]["byte_count"]},
                    "before_state": manifest["before_state"], "before_checkpoint": manifest["before_checkpoint"],
                    "affected_ids": sorted(affected), "raw_refs": [],
                    "allowlist": {"allowed_ids": sorted(affected), "basis": "Synthetic scale decision"},
                    "assessment": {"interpretation": "Synthetic", "event_semantics": "Synthetic", "provenance_check": "Synthetic"},
                    "reviewer": dict(fix.SYNTHETIC_REVIEWER), "recorded_at": "2026-10-28T00:00:00Z"}
        raw_dir = root / "sources" / chain["issue_id"] / "raw-dm022"
        for did in affected:
            rp = raw_dir / f"{did}-{revision_id}.html"
            raw = rp.read_bytes()
            decision["raw_refs"].append({"path": str(rp.relative_to(root)), "sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)})
        _write(decision_path, decision)
        return out, request_path, decision_path

    def _assert_scale_unaffected(self, chain: dict, out_old: dict, out_new: dict, unaffected_dids: list[str]) -> None:
        from scripts import survey_evidence_v2 as evidence_mod
        root: Path = chain["root"]
        self.assertTrue(len(unaffected_dids) > 0)
        pkg_old = core.load_json(root / f"{out_old['revision_root']}/candidate/package.json")
        pkg_new = core.load_json(root / f"{out_new['revision_root']}/candidate/package.json")
        self.assertEqual(sorted([m["evidence_task_id"] for m in pkg_old["tasks"]]),
                         sorted([m["evidence_task_id"] for m in pkg_new["tasks"]]))
        def _dm(pkg: dict) -> dict[str, str]:
            m: dict[str, str] = {}
            for meta in pkg.get("tasks", []):
                for did in meta.get("discovery_ids", []):
                    m[did] = meta["evidence_task_id"]
            return m
        self.assertEqual(_dm(pkg_old), _dm(pkg_new))
        for did in unaffected_dids:
            tid = evidence_mod.stable_task_id(chain["issue_id"], did)
            m_old = next(m for m in pkg_old["tasks"] if m["evidence_task_id"] == tid)
            m_new = next(m for m in pkg_new["tasks"] if m["evidence_task_id"] == tid)
            c_old = (root / f"{out_old['revision_root']}/candidate/results" / Path(m_old["path"]).name).read_bytes()
            c_new = (root / f"{out_new['revision_root']}/candidate/results" / Path(m_new["path"]).name).read_bytes()
            self.assertEqual(c_old, c_new, f"unaffected card must be identical: {did}")
            v_old = (root / f"{out_old['revision_root']}/candidate/views" / evidence_mod.view_filename(tid)).read_bytes()
            v_new = (root / f"{out_new['revision_root']}/candidate/views" / evidence_mod.view_filename(tid)).read_bytes()
            self.assertEqual(v_old, v_new, f"unaffected view must be identical: {did}")
        led_old = core.load_json(root / f"{out_old['revision_root']}/candidate/materiality-ledger.json")
        led_new = core.load_json(root / f"{out_new['revision_root']}/candidate/materiality-ledger.json")
        old_rows = {r["discovery_id"]: r for r in led_old.get("rows", [])}
        new_rows = {r["discovery_id"]: r for r in led_new.get("rows", [])}
        self.assertEqual(set(old_rows), set(new_rows))
        for did in unaffected_dids:
            self.assertEqual(old_rows[did], new_rows[did])
        proof_new = core.load_json(root / f"{out_new['revision_root']}/proof/proposed-graph-proof.json")
        self.assertEqual(proof_new["unaffected_comparison"]["rows_checked"], len(_dm(pkg_new)) + len(new_rows))
        allowed = {"evidence-package.sha256", "evidence-acceptance.package_sha256", "evidence-acceptance.result_set_sha256",
                   "edition-views-acceptance.view_set_sha256", "materiality-ledger.basis.evidence_acceptance_sha256",
                   "materiality-ledger.basis.edition_views_acceptance_sha256", "materiality-ledger.basis.evidence_set_sha256",
                   "materiality-ledger.basis.edition_view_set_sha256", "profile-completeness.basis.materiality_ledger_sha256"}
        for proj in proof_new["unaffected_comparison"]["mechanical_projections"]:
            self.assertIn(proj["field_path"], allowed)

    def test_w34_scale_409_unchanged_and_replaced(self) -> None:
        """W34-scale structural witness: 409 tasks, 401 supp-bound, 428 entries, affected 4."""
        a2 = self._a2()
        n_total, n_supp = 409, 401
        # Include target-source for WEEKLY X REQUIRED run (helper hardcodes it); rest synthetic.
        dids = ["target-source"] + [f"w34-scale-{i:04d}" for i in range(2, n_total + 1)]
        self.assertEqual(len(dids), n_total)
        supp_dids = dids[:n_supp]
        # 428 entries: 374x1 + 27x2 (27 multi-source tasks).
        supp_map: dict[str, int] = {}
        for i, did in enumerate(supp_dids):
            supp_map[did] = 2 if i < 27 else 1
        self.assertEqual(sum(supp_map.values()), 428)
        chain = self._build_chain("WEEKLY", dids)
        supp_a, sid_a = self._build_supplement_scale(chain, supp_map, "evidence-authority-supplement.json")
        # Replaced B BEFORE State (same screening basis HEAD, distinct Raw for one DID).
        supp_b, sid_b = self._build_supplement_scale(chain, supp_map, "evidence-authority-supplement-r2.json", replaced_dids={dids[0]})
        state_abs = a2._make_evidence_reviewed_state(chain)
        affected4 = dids[:4]
        rev1 = "rev-w34-scale-1"
        out1, req1, dec1 = self._prepare_and_decide_scale(chain, state_abs, rev1, dids, supp_a, sid_a)
        pkg1 = core.load_json(chain["root"] / f"{out1['revision_root']}/candidate/package.json")
        self.assertEqual(len(pkg1["tasks"]), 409)
        self.assertEqual(sum(1 for m in pkg1["tasks"] if "authority_supplement_source_ids" in m), 401)
        adopted1 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out1["revision_root"], dec1)
        self.assertEqual(adopted1.get("status"), "ADOPTED")
        prior1 = {r["discovery_id"]: r for r in core.load_json(req1)["records"]}
        unaffected = [d for d in dids if d not in affected4]
        self.assertTrue(len([d for d in unaffected if d in supp_dids]) > 0)
        self.assertTrue(len([d for d in unaffected if d not in supp_dids]) > 0)
        rev2 = "rev-w34-scale-2"
        out2, req2, dec2 = self._prepare_and_decide_scale(chain, state_abs, rev2, affected4, supp_a, sid_a, prior1)
        adopted2 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out2["revision_root"], dec2)
        self.assertEqual(adopted2.get("status"), "ADOPTED")
        self._assert_scale_unaffected(chain, out1, out2, unaffected)
        # Replaced B already built before State (same basis HEAD).
        rev3 = "rev-w34-scale-3"
        prior2 = {r["discovery_id"]: r for r in core.load_json(req2)["records"]}
        out3, req3, dec3 = self._prepare_and_decide_scale(chain, state_abs, rev3, affected4, supp_b, sid_b, prior2)
        adopted3 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out3["revision_root"], dec3)
        self.assertEqual(adopted3.get("status"), "ADOPTED")
        # Full unaffected check on all unaffected (405 = 397 supp-bound + 8 Discovery-only).
        self._assert_scale_unaffected(chain, out2, out3, unaffected)
        rb = high.readback_revision(chain["root"], state_abs, chain["root"] / out3["revision_root"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")

    def test_sp_scale_160_unchanged_and_replaced(self) -> None:
        """SP-scale structural witness: 160 tasks, 28 supp-bound, 30 entries, affected 4."""
        a2 = self._a2()
        n_total = 160
        dids = [f"sp-scale-{i:04d}" for i in range(1, n_total + 1)]
        supp_dids = dids[:28]
        supp_map: dict[str, int] = {}
        for i, did in enumerate(supp_dids):
            supp_map[did] = 2 if i < 2 else 1
        self.assertEqual(sum(supp_map.values()), 30)
        chain = self._build_chain("THEMATIC", dids)
        supp_a, sid_a = self._build_supplement_scale(chain, supp_map, "evidence-authority-supplement.json")
        # Replaced B BEFORE State (same basis HEAD).
        supp_b, sid_b = self._build_supplement_scale(chain, supp_map, "evidence-authority-supplement-r2.json", replaced_dids={dids[0]})
        state_abs = a2._make_evidence_reviewed_state(chain)
        affected4 = dids[:4]
        rev1 = "rev-sp-scale-1"
        out1, req1, dec1 = self._prepare_and_decide_scale(chain, state_abs, rev1, dids, supp_a, sid_a)
        pkg1 = core.load_json(chain["root"] / f"{out1['revision_root']}/candidate/package.json")
        self.assertEqual(len(pkg1["tasks"]), 160)
        self.assertEqual(sum(1 for m in pkg1["tasks"] if "authority_supplement_source_ids" in m), 28)
        adopted1 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out1["revision_root"], dec1)
        self.assertEqual(adopted1.get("status"), "ADOPTED")
        prior1 = {r["discovery_id"]: r for r in core.load_json(req1)["records"]}
        unaffected = [d for d in dids if d not in affected4]
        rev2 = "rev-sp-scale-2"
        out2, req2, dec2 = self._prepare_and_decide_scale(chain, state_abs, rev2, affected4, supp_a, sid_a, prior1)
        adopted2 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out2["revision_root"], dec2)
        self.assertEqual(adopted2.get("status"), "ADOPTED")
        self._assert_scale_unaffected(chain, out1, out2, unaffected)
        # (supp_b built before State above.)
        rev3 = "rev-sp-scale-3"
        prior2 = {r["discovery_id"]: r for r in core.load_json(req2)["records"]}
        out3, req3, dec3 = self._prepare_and_decide_scale(chain, state_abs, rev3, affected4, supp_b, sid_b, prior2)
        adopted3 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out3["revision_root"], dec3)
        self.assertEqual(adopted3.get("status"), "ADOPTED")
        self._assert_scale_unaffected(chain, out2, out3, unaffected)
        rb = high.readback_revision(chain["root"], state_abs, chain["root"] / out3["revision_root"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")


if __name__ == "__main__":
    unittest.main()
