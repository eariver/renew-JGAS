#!/usr/bin/env python3
"""DM022 supplement-carry focused tests — bounded implementation first return.

Covers genuine HIGH prepare->adopt/resume/readback with supplement carry,
not manual supp-candidate assembly, no stubs, no token echo.

- WEEKLY genuine DERIVED (R!=E) novel addition then unchanged carry (3 tasks:
  affected supplement-bound + unaffected supplement-bound + Discovery-only).
- THEMATIC direct novel addition then unchanged carry (same 3-task pattern).
- Red control: null manifest + supplement bindings refuses at actual card build.
- Decoy: request manifest != package authority / manifest field mismatch refuses.

Fixtures use real sandbox/screening/evidence/views/ledger/completeness/DCP/SCP/
EVIDENCE_REVIEWED State via existing helpers + real supplement builder.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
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
from scripts import survey_schema_v2 as schema_gate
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


class SupplementCarryFocusedTests(unittest.TestCase):
    def _a2(self):
        from tests import test_dm022_prearchitecture_acceptance_v2 as a2mod
        return a2mod.Dm022A2OperationTests(methodName="test_weekly_prepare_adopt_resume_readback")

    def _c(self):
        from tests import test_dm022_c_direct_operation_v2 as cmod
        return cmod.Dm022CDirectOperationTests(methodName="test_c_direct_weekly_prepare_adopt_readback")

    def _build_3did_direct_chain(self, research_profile: str):
        helper = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        self.addCleanup(helper.tearDown if hasattr(helper, "tearDown") else lambda: None)
        temp, root, cfg = helper.sandbox()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = helper.init_profile(root, cfg, research_profile)
        issue_id = core.load_json(state_path)["issue_id"]
        # Include target-source to satisfy WEEKLY X REQUIRED run (helper hardcodes it).
        dids = ["target-source", "beta-source", "gamma-source"]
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
        obligations = []
        for init_row in initial:
            obligations.append({"obligation_id": init_row["obligation_id"], "dimension": init_row["dimension"],
                                "description": init_row["description"], "status": "SATISFIED",
                                "discovery_ids": [dids[0]],
                                "evidence_task_ids": [core.load_json(evidence_acceptance)["results"][0]["evidence_task_id"]],
                                "rationale": "fixture evidence satisfies the obligation"})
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

    def _build_supplement(self, chain: dict, supp_dids: list[str], output_name: str = "evidence-authority-supplement.json", raw_tag: str = "", replaced_dids: set[str] | None = None) -> tuple[Path, dict[str, str]]:
        from scripts import survey_evidence_v2 as evidence_mod
        root: Path = chain["root"]
        issue_id: str = chain["issue_id"]
        issue_root = root / "sources" / issue_id
        sources = []
        sid_by_did: dict[str, str] = {}
        replaced = replaced_dids or set()
        for i, did in enumerate(supp_dids, start=1):
            # For replaced DIDs, use a distinct Raw path to avoid invalidating the original manifest's Raw SHA.
            if did in replaced:
                rp = issue_root / f"raw/auth-{did}-r2.html"
            else:
                rp = issue_root / f"raw/auth-{did}.html"
            rp.parent.mkdir(parents=True, exist_ok=True)
            tag = "-r2" if did in replaced else raw_tag
            rp.write_bytes(f"supplement authority {did}{tag}\n".encode() * 4)
            # hex-compatible 16-char suffix (decimal digits are valid hex)
            sid = f"supplement-src-{i:016d}"
            sources.append({"supplement_source_id": sid, "discovery_id": did,
                            "evidence_task_id": evidence_mod.stable_task_id(issue_id, did),
                            "locator": f"https://example.invalid/{did}-authority",
                            "source_type": "paper", "source_class": "PRIMARY_PAPER",
                            "title": f"Authority {did}", "published_at": "2026-08-22T00:00:00Z",
                            "accessed_at": "2026-08-23T00:00:00Z",
                            "raw_path": rp.relative_to(root).as_posix(),
                            "raw_sha256": _sha_file(rp), "byte_count": rp.stat().st_size,
                            "relation": "supplement carry authority"})
            sid_by_did[did] = sid
        head = core.repository_commit_sha(root)
        manifest_path = evidence_mod.build_evidence_authority_supplement(
            root, issue_id, issue_root, chain["discovery_path"], chain["screening_acceptance"], sources,
            root / "sources" / issue_id / output_name,
            supplement_id=f"supplement-carry-{output_name}", implementation_sha=head)
        return manifest_path, sid_by_did

    def _build_request(self, a2, chain: dict, state_abs: Path, revision_id: str, affected: list[str],
                       supp_manifest: Path | None, sid_by_did: dict[str, str],
                       claim_map: dict[str, str] | None = None, extra_obligations: list[dict] | None = None,
                       prior_records_by_did: dict[str, dict] | None = None) -> tuple[Path, Path]:
        root: Path = chain["root"]
        cfg: dict = chain["cfg"]
        profile_path: Path = chain["profile_path"]
        head = _git_run(root, "rev-parse", "HEAD", env=_git_env(f"dm022-supp-{os.getpid()}"))
        tree = _git_run(root, "rev-parse", "HEAD^{tree}", env=_git_env(f"dm022-supp-{os.getpid()}"))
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
        import copy as _copy_mod
        records = []
        for did in sorted(non_drop):
            is_affected = did in affected
            if prior_records_by_did is not None and (not is_affected) and did in prior_records_by_did:
                # Preserve ALL unaffected record fields from prior revision (not only claims),
                # including materiality_rationale and view-bearing annotations, so unaffected
                # views/cards/ledger remain byte-identical.
                rec = _copy_mod.deepcopy(prior_records_by_did[did])
                # Ensure supplement bindings still match current manifest (same IDs by design).
                if did in sid_by_did:
                    rec["source_bindings"] = [sid_by_did[did]]
                elif "source_bindings" in rec and did not in sid_by_did:
                    # Discovery-only stays without bindings (defensive, should already match).
                    rec.pop("source_bindings", None)
                records.append(rec)
                continue
            if claim_map is not None and did in claim_map:
                claim_text = claim_map[did]
            else:
                claim_text = f"Synthetic revised claim for {did} ({revision_id})" if is_affected else f"Synthetic preserved claim for {did} (carry-r1)"
            rec: dict[str, Any] = {"discovery_id": did, "status": "VERIFIED",
                "entity": {"entity_id": f"ent-{did}", "canonical_name": f"Entity {did}", "entity_type": "MODEL",
                           "organization": "Synthetic Org", "canonical_url": None},
                "artifact_type": "MODEL",
                "claims": [{"text": claim_text, "evidence_class": "PRIMARY_FACT", "context": None}],
                "limitations": [],
                "verification": [{"target": "subject identity", "status": "VERIFIED", "finding": "synthetic verification"}],
                "materiality": "MATERIAL", "materiality_rationale": f"Synthetic rationale for {did} {revision_id}",
                "scope_dimensions": list(profile_doc["research_scope"]["scope_dimensions"][:1])}
            if chain["research_profile"] == "WEEKLY":
                rec.update({"window_relation": "MAIN_EVENT", "carry_over": False})
            else:
                rec.update({"lineage_role": "CORE", "branch_ids": ["b1"], "transition_ids": ["t1"],
                            "inheritance_note": None, "historical_attribution_caveat": None})
            if did in sid_by_did:
                rec["source_bindings"] = [sid_by_did[did]]
            records.append(rec)
        initial = profile_doc["research_scope"]["initial_obligations"]
        obligations = [{"obligation_id": r["obligation_id"], "dimension": r["dimension"], "description": r["description"],
                        "status": "SATISFIED", "discovery_ids": sorted(non_drop)[:1], "evidence_task_ids": [],
                        "rationale": f"Synthetic fixture satisfies {r['obligation_id']}"} for r in initial]
        for extra in extra_obligations or []:
            obligations.append(dict(extra))
        raw_dir = root / "sources" / chain["issue_id"] / "raw-dm022"
        raw_dir.mkdir(parents=True, exist_ok=True)
        for did in affected:
            # Raw must carry the NEW card's first claim text (prove binds by content).
            claim = next(r["claims"][0]["text"] for r in records if r["discovery_id"] == did)
            raw_payload = (f"Synthetic raw bytes for {did} revision {revision_id}\nURL: https://example.invalid/{did}\nClaim: {claim}\n").encode()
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
                   "runner": {"provider": "SYNTHETIC_FIXTURE_PROVIDER", "model": "SYNTHETIC_FIXTURE_MODEL_DM022_SUPP",
                              "invocation": f"SYNTHETIC_FIXTURE_INVOCATION_{revision_id}", "generated_at": "2026-10-28T00:00:00Z"},
                   "tool_pins": {"repository_commit_sha": head, "orchestrator_version": cfg["orchestrator_version"],
                                 "contract": contract, "tool_shas": tool_shas},
                   "recorded_at": "2026-10-28T00:00:00Z", "executor": fix.SYNTHETIC_EXECUTOR}
        request_path = root / "sources" / chain["issue_id"] / f"request-{revision_id}.json"
        _write(request_path, request)
        decision_path = root / "sources" / chain["issue_id"] / f"decision-{revision_id}.json"
        return request_path, decision_path

    def _prepare_and_decide(self, chain: dict, state_abs: Path, revision_id: str, affected: list[str],
                            supp_manifest: Path | None, sid_by_did: dict[str, str],
                            claim_map: dict[str, str] | None = None, extra_obligations: list[dict] | None = None,
                            prior_records_by_did: dict[str, dict] | None = None):
        root: Path = chain["root"]
        a2 = self._a2()
        request_path, decision_path = self._build_request(a2, chain, state_abs, revision_id, affected, supp_manifest, sid_by_did, claim_map, extra_obligations, prior_records_by_did)
        out = high.prepare_revision(root, state_abs, request_path, revision_id)
        manifest = core.load_json(root / out["manifest_ref"]["path"])
        state_doc = core.load_json(state_abs)
        decision = {"schema_version": "2.0-rc1", "issue_id": chain["issue_id"], "revision_id": revision_id,
                    "manifest_ref": {"path": out["manifest_ref"]["path"], "sha256": out["manifest_ref"]["sha256"], "byte_count": out["manifest_ref"]["byte_count"]},
                    "before_state": manifest["before_state"], "before_checkpoint": manifest["before_checkpoint"],
                    "affected_ids": sorted(affected), "raw_refs": [],
                    "allowlist": {"allowed_ids": sorted(affected), "basis": "Synthetic external decision allows exactly affected non-DROP IDs"},
                    "assessment": {"interpretation": "Synthetic revised interpretation", "event_semantics": "Synthetic event semantics", "provenance_check": "Synthetic raw verified"},
                    "reviewer": dict(fix.SYNTHETIC_REVIEWER), "recorded_at": "2026-10-28T00:00:00Z"}
        raw_dir = root / "sources" / chain["issue_id"] / "raw-dm022"
        for did in affected:
            rp = raw_dir / f"{did}-{revision_id}.html"
            raw = rp.read_bytes()
            decision["raw_refs"].append({"path": str(rp.relative_to(root)), "sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)})
        _write(decision_path, decision)
        return out, request_path, decision_path

    def _assert_carry(self, chain: dict, rev_rel: str, sid_by_did: dict[str, str], supp_manifest: Path):
        from scripts import survey_evidence_v2 as evidence_mod
        root: Path = chain["root"]
        pkg = core.load_json(root / f"{rev_rel}/candidate/package.json")
        self.assertEqual(pkg.get("authority_supplement"), {"path": str(supp_manifest.relative_to(root)), "sha256": _sha_file(supp_manifest)})
        self.assertIn("supplement", pkg.get("contracts", {}))
        task_ids = {m["evidence_task_id"]: m for m in pkg.get("tasks", [])}
        for did, sid in sid_by_did.items():
            tid = evidence_mod.stable_task_id(chain["issue_id"], did)
            self.assertIn(tid, task_ids)
            self.assertIn(sid, task_ids[tid].get("authority_supplement_source_ids", []))
        # Cards name task-bound supplement sources; Discovery-only defaults src-1.
        # Load actual card from results dir (HIGH writes results before runs).
        for did in chain["dids"]:
            tid = evidence_mod.stable_task_id(chain["issue_id"], did)
            meta = next(m for m in pkg["tasks"] if m["evidence_task_id"] == tid)
            card = core.load_json(root / f"{rev_rel}/candidate/results" / Path(meta["path"]).name)
            src_ids = [s["source_id"] for s in card.get("sources", [])]
            if did in sid_by_did:
                self.assertIn(sid_by_did[did], src_ids)
            else:
                self.assertEqual(src_ids, ["src-1"])

    def test_weekly_derived_novel_then_unchanged_carry(self) -> None:
        """WEEKLY DERIVED 3-task novel addition then unchanged carry + adopt/readback."""
        c = self._c()
        a2 = self._a2()
        from tests import test_survey_evidence_v2 as evidence_tests
        helper_probe = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        base_dids = ["target-source", "base-beta", "base-gamma"]
        base_recs = []
        for did in base_dids:
            r = helper_probe.discovery("2026-W33", did)
            r["provenance"] = dict(r.get("provenance", {}), obligation_ids=["O-ROOT-1"])
            base_recs.append(r)
        # Children inherit parent source identity exactly (expansion contract).
        child_dids = ["derived-alpha", "derived-beta", "derived-gamma"]
        child_recs = []
        for base, child in zip(base_dids, child_dids):
            b = next(r for r in base_recs if r["discovery_id"] == base)
            ch = dict(b)
            ch["discovery_id"] = child
            ch["provenance"] = {"origin": "REFERENCE_EXPANSION", "research_pass": 1, "parent_refs": [base],
                                "obligation_ids": ["O-ROOT-1"], "reason": "synthetic derived child"}
            child_recs.append(ch)
        extra_decisions = {d: "KEEP" for d in child_dids}
        chain = c._chain_root_real_head("WEEKLY", extra_records=child_recs, extra_decisions=extra_decisions,
                                        include_base_in_effective=False, primary_did="derived-alpha")
        # Override chain DIDs to derived set for assertions/records.
        chain["dids"] = child_dids
        # Supplement before EVIDENCE_REVIEWED State commit (matches screening basis HEAD).
        supp_dids = ["derived-alpha", "derived-beta"]
        supp_manifest, sid_by_did = self._build_supplement(chain, supp_dids)
        from scripts import survey_screening_v2 as screening
        root_jsonl = chain["root"] / "sources" / chain["issue_id"] / "discovery" / "discovery-root.jsonl"
        screening.write_jsonl(root_jsonl, base_recs)
        root_acc = a2._materialize_production_discovery_acceptance(chain, root_jsonl)
        state_abs = a2._make_evidence_reviewed_state(chain, root_acceptance_path=root_acc)
        # Rev1 novel addition: affected = all 3 (OLD unsupplemented builders differ).
        profile_doc_dbg = core.load_json(chain["profile_path"])
        scope_dim_dbg = profile_doc_dbg["research_scope"]["scope_dimensions"][0]
        extra_dbg = [{"obligation_id": "O-ROOT-1", "dimension": scope_dim_dbg,
                      "description": "Synthetic root obligation carried by derived", "status": "SATISFIED",
                      "discovery_ids": ["derived-alpha"], "evidence_task_ids": [],
                      "rationale": "synthetic derived fixture"}]
        rev1 = "rev-supp-weekly-1"
        out1, req1, dec1 = self._prepare_and_decide(chain, state_abs, rev1, child_dids, supp_manifest, sid_by_did, None, extra_dbg)
        self._assert_carry(chain, out1["revision_root"], sid_by_did, supp_manifest)
        adopted1 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out1["revision_root"], dec1)
        self.assertEqual(adopted1.get("status"), "ADOPTED")
        # Rev2 unchanged carry: affected = derived-alpha only (new claim + new Raw);
        # beta/gamma preserved byte-identical from rev1 (ALL fields, not only claims).
        rev1_claims = {did: f"Synthetic revised claim for {did} ({rev1})" for did in child_dids}
        rev2 = "rev-supp-weekly-2"
        claim_map = {"derived-alpha": f"Synthetic revised claim for derived-alpha ({rev2})",
                     "derived-beta": rev1_claims["derived-beta"], "derived-gamma": rev1_claims["derived-gamma"]}
        prior_records = {r["discovery_id"]: r for r in core.load_json(req1)["records"]}
        out2, req2, dec2 = self._prepare_and_decide(chain, state_abs, rev2, ["derived-alpha"], supp_manifest, sid_by_did, claim_map, extra_dbg, prior_records)
        self._assert_carry(chain, out2["revision_root"], sid_by_did, supp_manifest)
        # Unaffected cards byte-identical rev1 vs rev2 (supplement + Discovery-only).
        from scripts import survey_evidence_v2 as evidence_mod
        pkg2 = core.load_json(chain["root"] / f"{out2['revision_root']}/candidate/package.json")
        for did in ["derived-beta", "derived-gamma"]:
            tid = evidence_mod.stable_task_id(chain["issue_id"], did)
            m1 = next(m for m in core.load_json(chain["root"] / f"{out1['revision_root']}/candidate/package.json")["tasks"] if m["evidence_task_id"] == tid)
            m2 = next(m for m in pkg2["tasks"] if m["evidence_task_id"] == tid)
            c1 = (chain["root"] / f"{out1['revision_root']}/candidate/results" / Path(m1["path"]).name).read_bytes()
            c2 = (chain["root"] / f"{out2['revision_root']}/candidate/results" / Path(m2["path"]).name).read_bytes()
            self.assertEqual(c1, c2, f"unaffected card must be byte-identical: {did}")
        adopted2 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out2["revision_root"], dec2)
        self.assertEqual(adopted2.get("status"), "ADOPTED")
        rb = high.readback_revision(chain["root"], state_abs, chain["root"] / out2["revision_root"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        resumed = high.resume_revision(chain["root"], state_abs, chain["root"] / out2["revision_root"])
        self.assertIn(resumed.get("status"), ("ALREADY_ACTIVE", "RESUME_CLEARED", "RESUME_ADOPTED"))
        # True R!=E oracle on pinned COPY.
        ctx = low.derive_ordinary_root_effective_context(chain["root"], req2, chain["root"] / f"{out2['revision_root']}/retention/state-before.json")
        self.assertNotEqual(sorted(r.get("discovery_id") for r in ctx["root_records"]),
                            sorted(r.get("discovery_id") for r in ctx["effective_records"]))

    def test_thematic_direct_novel_then_unchanged_carry(self) -> None:
        """THEMATIC direct 3-task novel addition then unchanged carry + adopt/readback."""
        a2 = self._a2()
        chain = self._build_3did_direct_chain("THEMATIC")
        # Supplement before EVIDENCE_REVIEWED State commit (matches screening basis HEAD).
        supp_dids = ["target-source", "beta-source"]
        supp_manifest, sid_by_did = self._build_supplement(chain, supp_dids)
        state_abs = a2._make_evidence_reviewed_state(chain)
        rev1 = "rev-supp-thematic-1"
        out1, req1, dec1 = self._prepare_and_decide(chain, state_abs, rev1, chain["dids"], supp_manifest, sid_by_did)
        self._assert_carry(chain, out1["revision_root"], sid_by_did, supp_manifest)
        adopted1 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out1["revision_root"], dec1)
        self.assertEqual(adopted1.get("status"), "ADOPTED")
        rev1_claims = {did: f"Synthetic revised claim for {did} ({rev1})" for did in chain["dids"]}
        rev2 = "rev-supp-thematic-2"
        claim_map = {"target-source": f"Synthetic revised claim for target-source ({rev2})",
                     "beta-source": rev1_claims["beta-source"], "gamma-source": rev1_claims["gamma-source"]}
        prior_records = {r["discovery_id"]: r for r in core.load_json(req1)["records"]}
        out2, req2, dec2 = self._prepare_and_decide(chain, state_abs, rev2, ["target-source"], supp_manifest, sid_by_did, claim_map, None, prior_records)
        self._assert_carry(chain, out2["revision_root"], sid_by_did, supp_manifest)
        from scripts import survey_evidence_v2 as evidence_mod
        pkg2 = core.load_json(chain["root"] / f"{out2['revision_root']}/candidate/package.json")
        for did in ["beta-source", "gamma-source"]:
            tid = evidence_mod.stable_task_id(chain["issue_id"], did)
            m1 = next(m for m in core.load_json(chain["root"] / f"{out1['revision_root']}/candidate/package.json")["tasks"] if m["evidence_task_id"] == tid)
            m2 = next(m for m in pkg2["tasks"] if m["evidence_task_id"] == tid)
            c1 = (chain["root"] / f"{out1['revision_root']}/candidate/results" / Path(m1["path"]).name).read_bytes()
            c2 = (chain["root"] / f"{out2['revision_root']}/candidate/results" / Path(m2["path"]).name).read_bytes()
            self.assertEqual(c1, c2, f"unaffected card must be byte-identical: {did}")
        adopted2 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out2["revision_root"], dec2)
        self.assertEqual(adopted2.get("status"), "ADOPTED")
        rb = high.readback_revision(chain["root"], state_abs, chain["root"] / out2["revision_root"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")

    def test_red_control_null_manifest_with_supplement_bindings_refuses_at_card(self) -> None:
        """Parent red control: null manifest + supplement bindings fails at actual card build, not token."""
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        # Supplement on disk before State (matches screening basis HEAD); request uses null.
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        # Build a real supplement on disk but request null manifest while binding its IDs.
        fake_sid = sid_by_did["target-source"]
        # Craft request with null manifest but source_bindings naming supplement-src-*.
        root: Path = chain["root"]
        from scripts import survey_screening_v2 as screening_mod
        discoveries = screening_mod.read_jsonl(chain["discovery_path"])
        screening_doc = core.load_json(chain["screening_acceptance"])
        dec_map = {r["discovery_id"]: r["decision"] for r in screening_doc.get("decisions", [])}
        non_drop = [d["discovery_id"] for d in discoveries if dec_map.get(d["discovery_id"]) in ("KEEP", "MAYBE", "INSPECT")]
        # Use helper to build a null-manifest request then inject the bad binding.
        req_path, _ = self._build_request(a2, chain, state_abs, "rev-red-null-1", non_drop, None, {}, None)
        req = core.load_json(req_path)
        for rec in req["records"]:
            if rec["discovery_id"] == "target-source":
                rec["source_bindings"] = [fake_sid]
        _write(req_path, req)
        with self.assertRaises(Exception) as cm:
            high.prepare_revision(root, state_abs, req_path, "rev-red-null-1")
        msg = str(cm.exception)
        self.assertIn("source_bindings must explicitly select task-bound sources", msg)
        self.assertNotIn("candidate_outputs.supplement_manifest", msg)

    def test_null_and_unknown_supplement_refuses(self) -> None:
        """Null/unknown supplement refuses (legacy mislabeled decoy name corrected, logic preserved)."""
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        out, req_path, dec_path = self._prepare_and_decide(chain, state_abs, "rev-decoy-1", chain["dids"], supp_manifest, sid_by_did)
        from scripts import survey_research_authority_v2 as lowmod
        req = core.load_json(req_path)
        # OLD-supplemented + NEW null must fail fast in builder (direct helper check).
        req_null = dict(req, supplement_manifest=None)
        ds = lowmod.derive_ordinary_root_effective_context(chain["root"], req_path, chain["root"] / f"{out['revision_root']}/retention/state-before.json")
        old_pkg = core.load_json(chain["root"] / f"{out['revision_root']}/candidate/package.json")
        with self.assertRaises(Exception) as cm:
            lowmod._bind_selected_supplement_for_revision(chain["root"], req_null, ds, old_pkg)
        self.assertIn("OLD supplemented + NEW supplement_manifest null refused", str(cm.exception))
        # Unknown-DID supplement file to a distinct path must refuse (no overwrite).
        from scripts import survey_evidence_v2 as evidence_mod
        root = chain["root"]
        bad_rp = root / "sources" / chain["issue_id"] / "raw/auth-unknown.html"
        bad_rp.parent.mkdir(parents=True, exist_ok=True)
        bad_rp.write_bytes(b"bad raw\n")
        bad_sources = [{"supplement_source_id": "supplement-src-000000000000000f", "discovery_id": "unknown-did",
                        "evidence_task_id": evidence_mod.stable_task_id(chain["issue_id"], "unknown-did"),
                        "locator": "https://example.invalid/unknown", "source_type": "paper", "source_class": "PRIMARY_PAPER",
                        "title": "Bad", "published_at": "2026-08-22T00:00:00Z", "accessed_at": "2026-08-23T00:00:00Z",
                        "raw_path": bad_rp.relative_to(root).as_posix(), "raw_sha256": _sha_file(bad_rp),
                        "byte_count": bad_rp.stat().st_size, "relation": "bad"}]
        bad_path = root / "sources" / chain["issue_id"] / "evidence-authority-supplement-bad.json"
        with self.assertRaises(Exception):
            evidence_mod.build_evidence_authority_supplement(
                root, chain["issue_id"], root / "sources" / chain["issue_id"],
                chain["discovery_path"], chain["screening_acceptance"], bad_sources, bad_path,
                supplement_id="bad", implementation_sha=core.repository_commit_sha(root))

    def _assert_full_unaffected(self, chain: dict, out_old: dict, out_new: dict, unaffected_dids: list[str]) -> None:
        """Exact task identity + full unaffected card/view/ledger + rows_checked + mechanical allowlist."""
        from scripts import survey_evidence_v2 as evidence_mod
        root: Path = chain["root"]
        pkg_old = core.load_json(root / f"{out_old['revision_root']}/candidate/package.json")
        pkg_new = core.load_json(root / f"{out_new['revision_root']}/candidate/package.json")
        # Task identity + Discovery->task binding identical.
        old_ids = sorted([m["evidence_task_id"] for m in pkg_old["tasks"]])
        new_ids = sorted([m["evidence_task_id"] for m in pkg_new["tasks"]])
        self.assertEqual(old_ids, new_ids)
        def _disc_map(pkg: dict) -> dict[str, str]:
            m: dict[str, str] = {}
            for meta in pkg.get("tasks", []):
                for did in meta.get("discovery_ids", []):
                    m[did] = meta["evidence_task_id"]
            return m
        self.assertEqual(_disc_map(pkg_old), _disc_map(pkg_new))
        self.assertTrue(len(unaffected_dids) > 0, "unaffected set must be nonempty")
        # Unaffected cards + views byte-identical (full semantics, no ignored fields);
        # ledger rows identical for unaffected.
        for did in unaffected_dids:
            tid = evidence_mod.stable_task_id(chain["issue_id"], did)
            m_old = next(m for m in pkg_old["tasks"] if m["evidence_task_id"] == tid)
            m_new = next(m for m in pkg_new["tasks"] if m["evidence_task_id"] == tid)
            c_old = (root / f"{out_old['revision_root']}/candidate/results" / Path(m_old["path"]).name).read_bytes()
            c_new = (root / f"{out_new['revision_root']}/candidate/results" / Path(m_new["path"]).name).read_bytes()
            self.assertEqual(c_old, c_new, f"unaffected card must be byte-identical: {did}")
            v_old = (root / f"{out_old['revision_root']}/candidate/views" / evidence_mod.view_filename(tid)).read_bytes()
            v_new = (root / f"{out_new['revision_root']}/candidate/views" / evidence_mod.view_filename(tid)).read_bytes()
            self.assertEqual(v_old, v_new, f"unaffected view must be byte-identical: {did}")
        led_old = core.load_json(root / f"{out_old['revision_root']}/candidate/materiality-ledger.json")
        led_new = core.load_json(root / f"{out_new['revision_root']}/candidate/materiality-ledger.json")
        old_rows = {r["discovery_id"]: r for r in led_old.get("rows", [])}
        new_rows = {r["discovery_id"]: r for r in led_new.get("rows", [])}
        self.assertEqual(set(old_rows), set(new_rows))
        for did in unaffected_dids:
            self.assertEqual(old_rows[did], new_rows[did], f"unaffected ledger row must be identical: {did}")
        # Proof rows_checked + mechanical allowlist (actual proof narrowly allowed projections).
        proof_new = core.load_json(root / f"{out_new['revision_root']}/proof/proposed-graph-proof.json")
        rows_checked = proof_new.get("unaffected_comparison", {}).get("rows_checked")
        self.assertEqual(rows_checked, len(_disc_map(pkg_new)) + len(new_rows))
        allowed = {"evidence-package.sha256", "evidence-acceptance.package_sha256", "evidence-acceptance.result_set_sha256",
                   "edition-views-acceptance.view_set_sha256", "materiality-ledger.basis.evidence_acceptance_sha256",
                   "materiality-ledger.basis.edition_views_acceptance_sha256", "materiality-ledger.basis.evidence_set_sha256",
                   "materiality-ledger.basis.edition_view_set_sha256", "profile-completeness.basis.materiality_ledger_sha256"}
        for proj in proof_new.get("unaffected_comparison", {}).get("mechanical_projections", []):
            self.assertIn(proj.get("field_path"), allowed)

    def test_weekly_derived_replaced_manifest(self) -> None:
        """Weekly DERIVED replaced carry (27+3 pattern): same + replaced Raw, unaffected preserved."""
        c = self._c()
        a2 = self._a2()
        from tests import test_survey_evidence_v2 as evidence_tests
        helper_probe = evidence_tests.SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        base_dids = ["target-source", "base-beta", "base-gamma"]
        base_recs = []
        for did in base_dids:
            r = helper_probe.discovery("2026-W33", did)
            r["provenance"] = dict(r.get("provenance", {}), obligation_ids=["O-ROOT-1"])
            base_recs.append(r)
        child_dids = ["derived-alpha", "derived-beta", "derived-gamma"]
        child_recs = []
        for base, child in zip(base_dids, child_dids):
            b = next(r for r in base_recs if r["discovery_id"] == base)
            ch = dict(b)
            ch["discovery_id"] = child
            ch["provenance"] = {"origin": "REFERENCE_EXPANSION", "research_pass": 1, "parent_refs": [base],
                                "obligation_ids": ["O-ROOT-1"], "reason": "synthetic derived child"}
            child_recs.append(ch)
        chain = c._chain_root_real_head("WEEKLY", extra_records=child_recs,
                                        extra_decisions={d: "KEEP" for d in child_dids},
                                        include_base_in_effective=False, primary_did="derived-alpha")
        chain["dids"] = child_dids
        supp_a, sid_a = self._build_supplement(chain, ["derived-alpha", "derived-beta"], output_name="evidence-authority-supplement.json")
        # Replaced manifest B BEFORE State (same screening basis HEAD, distinct Raw paths, no invalidation of A).
        supp_b, sid_b = self._build_supplement(chain, ["derived-alpha", "derived-beta"],
                                              output_name="evidence-authority-supplement-r2.json",
                                              replaced_dids={"derived-alpha"})
        from scripts import survey_screening_v2 as screening
        root_jsonl = chain["root"] / "sources" / chain["issue_id"] / "discovery" / "discovery-root.jsonl"
        screening.write_jsonl(root_jsonl, base_recs)
        root_acc = a2._materialize_production_discovery_acceptance(chain, root_jsonl)
        state_abs = a2._make_evidence_reviewed_state(chain, root_acceptance_path=root_acc)
        profile_doc = core.load_json(chain["profile_path"])
        scope_dim = profile_doc["research_scope"]["scope_dimensions"][0]
        extra = [{"obligation_id": "O-ROOT-1", "dimension": scope_dim, "description": "Synthetic root",
                  "status": "SATISFIED", "discovery_ids": ["derived-alpha"], "evidence_task_ids": [],
                  "rationale": "synthetic"}]
        rev1 = "rev-supp-weekly-rep-1"
        out1, req1, dec1 = self._prepare_and_decide(chain, state_abs, rev1, child_dids, supp_a, sid_a, None, extra)
        adopted1 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out1["revision_root"], dec1)
        self.assertEqual(adopted1.get("status"), "ADOPTED")
        # Replaced manifest B: beta same Raw, alpha new Raw (different bytes, same DID).
        # (supp_b built before State above to match screening basis HEAD.)
        # Source IDs deterministic by index, so sid_b == sid_a for same order.
        self.assertEqual(sid_a, sid_b)
        rev1_claims = {did: f"Synthetic revised claim for {did} ({rev1})" for did in child_dids}
        rev2 = "rev-supp-weekly-rep-2"
        claim_map = {"derived-alpha": f"Synthetic replaced claim for derived-alpha ({rev2})",
                     "derived-beta": rev1_claims["derived-beta"], "derived-gamma": rev1_claims["derived-gamma"]}
        prior_records = {r["discovery_id"]: r for r in core.load_json(req1)["records"]}
        out2, req2, dec2 = self._prepare_and_decide(chain, state_abs, rev2, ["derived-alpha"], supp_b, sid_b, claim_map, extra, prior_records)
        self._assert_carry(chain, out2["revision_root"], sid_b, supp_b)
        adopted2 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out2["revision_root"], dec2)
        self.assertEqual(adopted2.get("status"), "ADOPTED")
        self._assert_full_unaffected(chain, out1, out2, ["derived-beta", "derived-gamma"])

    def test_thematic_replaced_manifest(self) -> None:
        """Special replaced carry: same + replaced Raw, unaffected preserved + full rows."""
        a2 = self._a2()
        chain = self._build_3did_direct_chain("THEMATIC")
        supp_a, sid_a = self._build_supplement(chain, ["target-source", "beta-source"],
                                              output_name="evidence-authority-supplement.json")
        # Replaced B BEFORE State (same basis HEAD, distinct Raw paths).
        supp_b, sid_b = self._build_supplement(chain, ["target-source", "beta-source"],
                                              output_name="evidence-authority-supplement-r2.json",
                                              replaced_dids={"target-source"})
        state_abs = a2._make_evidence_reviewed_state(chain)
        rev1 = "rev-supp-them-rep-1"
        out1, req1, dec1 = self._prepare_and_decide(chain, state_abs, rev1, chain["dids"], supp_a, sid_a)
        adopted1 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out1["revision_root"], dec1)
        self.assertEqual(adopted1.get("status"), "ADOPTED")
        # (supp_b built before State above to match screening basis HEAD.)
        self.assertEqual(sid_a, sid_b)
        rev1_claims = {did: f"Synthetic revised claim for {did} ({rev1})" for did in chain["dids"]}
        rev2 = "rev-supp-them-rep-2"
        claim_map = {"target-source": f"Synthetic replaced claim for target-source ({rev2})",
                     "beta-source": rev1_claims["beta-source"], "gamma-source": rev1_claims["gamma-source"]}
        prior_records = {r["discovery_id"]: r for r in core.load_json(req1)["records"]}
        out2, req2, dec2 = self._prepare_and_decide(chain, state_abs, rev2, ["target-source"], supp_b, sid_b, claim_map, None, prior_records)
        self._assert_carry(chain, out2["revision_root"], sid_b, supp_b)
        adopted2 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out2["revision_root"], dec2)
        self.assertEqual(adopted2.get("status"), "ADOPTED")
        self._assert_full_unaffected(chain, out1, out2, ["beta-source", "gamma-source"])

    def test_request_decoy_unrelated_file_refuses_prepare(self) -> None:
        """Real decoy (a): request manifest SizedRef to unrelated valid file refuses at prepare."""
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        # Decoy: unrelated existing file with correct SizedRef shape (passes schema, fails supplement content).
        root = chain["root"]
        decoy_path = root / "sources" / chain["issue_id"] / "raw" / "decoy.txt"
        decoy_path.parent.mkdir(parents=True, exist_ok=True)
        decoy_path.write_bytes(b"decoy unrelated bytes\n")
        # Build request with decoy manifest but supplement bindings (real triangle, not null control).
        req_path, _ = self._build_request(a2, chain, state_abs, "rev-decoy-a-1", ["target-source"], None, {}, None)
        req = core.load_json(req_path)
        req["supplement_manifest"] = {"path": str(decoy_path.relative_to(root)), "sha256": _sha_file(decoy_path), "byte_count": decoy_path.stat().st_size}
        for rec in req["records"]:
            if rec["discovery_id"] == "target-source":
                rec["source_bindings"] = ["supplement-src-0000000000000001"]
        _write(req_path, req)
        state_before = state_abs.read_bytes()
        with self.assertRaises(Exception) as cm:
            high.prepare_revision(root, state_abs, req_path, "rev-decoy-a-1")
        self.assertNotIn("candidate_outputs.supplement_manifest", str(cm.exception))
        # No State/guard writes; inert R/retention partials allowed (state_copy + slot COPYs may exist).
        self.assertEqual(state_abs.read_bytes(), state_before)
        from scripts import survey_research_authority_v2 as lowmod
        profile_doc = core.load_json(chain["profile_path"])
        guard_abs = root / profile_doc["paths"]["source_root"] / lowmod.DM022_GUARD_REL
        self.assertFalse(guard_abs.exists())

    def test_manifest_field_swapped_to_decoy_refuses_prove(self) -> None:
        """Real decoy (b): manifest candidate_outputs.supplement_manifest swapped to decoy refuses prove."""
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        out, req_path, dec_path = self._prepare_and_decide(chain, state_abs, "rev-decoy-b-1", chain["dids"], supp_manifest, sid_by_did)
        root = chain["root"]
        # Decoy file: existing Raw with valid SizedRef.
        decoy_src = root / "sources" / chain["issue_id"] / "raw-auth-decoy.html"
        decoy_src.write_bytes(b"decoy\n")
        decoy_ref = {"path": str(decoy_src.relative_to(root)), "sha256": _sha_file(decoy_src), "byte_count": decoy_src.stat().st_size}
        man_path = root / out["manifest_ref"]["path"]
        man = core.load_json(man_path)
        man["candidate_outputs"]["supplement_manifest"] = decoy_ref
        _write(man_path, man)
        # Rebind decision to tampered manifest (so manifest_ref binds, triangle check is what refuses).
        dec = core.load_json(dec_path)
        dec["manifest_ref"] = {"path": out["manifest_ref"]["path"], "sha256": _sha_file(man_path), "byte_count": man_path.stat().st_size}
        _write(dec_path, dec)
        from scripts import survey_research_authority_v2 as lowmod
        with self.assertRaises(Exception) as cm:
            lowmod.prove_revision_from_paths(root, man_path, dec_path, root / f"{out['revision_root']}/retention/state-before.json")
        self.assertIn("manifest candidate_outputs.supplement_manifest must equal request supplement_manifest", str(cm.exception))

    def test_late_request_drift_before_manifest_refuses(self) -> None:
        """Late mutation: request file changed after LOW builder but before HIGH manifest write refuses."""
        import unittest.mock as mock
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        req_path, _ = self._build_request(a2, chain, state_abs, "rev-late-req-1", chain["dids"], supp_manifest, sid_by_did, None)
        root = chain["root"]
        state_before = state_abs.read_bytes()
        from scripts import survey_research_authority_v2 as lowmod
        orig_build = lowmod.build_revision_package_from_paths

        def _mutating_build(*args: Any, **kwargs: Any) -> dict[str, Any]:
            result = orig_build(*args, **kwargs)
            # Seam fault only: valid-JSON edit to request file after LOW loads but before HIGH manifest.
            # Keeps JSON valid so HIGH reaches late-bytes recheck (not request parse).
            req_doc = core.load_json(req_path)
            req_doc["recorded_at"] = "2026-10-29T00:00:00Z"
            _write(req_path, req_doc)
            return result

        with mock.patch.object(lowmod, "build_revision_package_from_paths", side_effect=_mutating_build):
            # Import HIGH fresh to bind patched LOW (same module object, patch affects HIGH's low reference).
            from scripts import survey_prearchitecture_acceptance_v2 as highmod
            with self.assertRaises(Exception) as cm:
                highmod.prepare_revision(root, state_abs, req_path, "rev-late-req-1")
        self.assertIn("request file bytes changed between entry and manifest", str(cm.exception))
        self.assertEqual(state_abs.read_bytes(), state_before)
        profile_doc = core.load_json(chain["profile_path"])
        guard_abs = root / profile_doc["paths"]["source_root"] / lowmod.DM022_GUARD_REL
        self.assertFalse(guard_abs.exists())

    def test_late_raw_drift_before_return_refuses(self) -> None:
        """Late mutation: Raw changed after supplement context capture but before LOW return refuses."""
        import unittest.mock as mock
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        req_path, _ = self._build_request(a2, chain, state_abs, "rev-late-raw-1", chain["dids"], supp_manifest, sid_by_did, None)
        root = chain["root"]
        from scripts import survey_evidence_v2 as evidence_mod
        orig_check = evidence_mod._check_evidence_package_fields_content
        raw_to_mutate = root / "sources" / chain["issue_id"] / "raw/auth-target-source.html"

        def _mutating_check(package: dict[str, Any]) -> None:
            result = orig_check(package)
            with open(raw_to_mutate, "ab") as fh:
                fh.write(b"late raw drift\n")
            return result

        from scripts import survey_research_authority_v2 as lowmod
        with mock.patch.object(evidence_mod, "_check_evidence_package_fields_content", side_effect=_mutating_check):
            copy_path = root / "tmp-retained-copy-late.json"
            copy_path.write_bytes(state_abs.read_bytes())
            with self.assertRaises(Exception) as cm:
                lowmod.build_revision_package_from_paths(root, req_path, copy_path, root / "tmp-out-late-raw")
        # Accept either pin recheck or supplement recheck refusal (both prove pin discipline, no reseal).
        msg = str(cm.exception)
        self.assertTrue("bytes changed" in msg or "Raw" in msg or "recheck" in msg or "supplement" in msg)

    def test_unaffected_view_field_only_change_refuses_prove_adopt(self) -> None:
        """Genuine negative: unaffected view-bearing field changes while cards/ledger same => prove/adopt refuses."""
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        rev1 = "rev-view-neg-1"
        out1, req1, dec1 = self._prepare_and_decide(chain, state_abs, rev1, chain["dids"], supp_manifest, sid_by_did)
        adopted1 = high.adopt_revision(chain["root"], state_abs, chain["root"] / out1["revision_root"], dec1)
        self.assertEqual(adopted1.get("status"), "ADOPTED")
        # Rev2: same supplement, same claims (cards identical), but change only view-bearing
        # materiality_rationale for beta (unaffected). Cards/ledger stay same, views drift.
        prior_records = {r["discovery_id"]: r for r in core.load_json(req1)["records"]}
        mutated_prior = {did: dict(rec) for did, rec in prior_records.items()}
        mutated_prior["beta-source"] = dict(mutated_prior["beta-source"])
        mutated_prior["beta-source"]["materiality_rationale"] = "Synthetic MUTATED rationale for view-only drift"
        rev2 = "rev-view-neg-2"
        out2, req2, dec2 = self._prepare_and_decide(chain, state_abs, rev2, ["target-source"], supp_manifest, sid_by_did, None, None, mutated_prior)
        # Cards for beta must still be identical (rationale not in cards); ledger identical.
        from scripts import survey_evidence_v2 as evidence_mod
        pkg1 = core.load_json(chain["root"] / f"{out1['revision_root']}/candidate/package.json")
        pkg2 = core.load_json(chain["root"] / f"{out2['revision_root']}/candidate/package.json")
        tid_beta = evidence_mod.stable_task_id(chain["issue_id"], "beta-source")
        m1 = next(m for m in pkg1["tasks"] if m["evidence_task_id"] == tid_beta)
        m2 = next(m for m in pkg2["tasks"] if m["evidence_task_id"] == tid_beta)
        c1 = (chain["root"] / f"{out1['revision_root']}/candidate/results" / Path(m1["path"]).name).read_bytes()
        c2 = (chain["root"] / f"{out2['revision_root']}/candidate/results" / Path(m2["path"]).name).read_bytes()
        self.assertEqual(c1, c2, "view-only change must keep cards identical")
        # Prove must refuse on unaffected view drift (not cards/ledger).
        root = chain["root"]
        state_before = state_abs.read_bytes()
        with self.assertRaises(Exception) as cm:
            high.adopt_revision(root, state_abs, root / out2["revision_root"], dec2)
        self.assertIn("unaffected Discovery beta-source view semantic drift", str(cm.exception))
        self.assertEqual(state_abs.read_bytes(), state_before)
        profile_doc = core.load_json(chain["profile_path"])
        from scripts import survey_research_authority_v2 as lowmod
        guard_abs = root / profile_doc["paths"]["source_root"] / lowmod.DM022_GUARD_REL
        self.assertFalse(guard_abs.exists())

    def test_late_copy_drift_before_return_refuses(self) -> None:
        """Late COPY mutated during builder => pin recheck refuses, no reseal."""
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        req_path, _ = self._build_request(a2, chain, state_abs, "rev-late-copy-1", chain["dids"], supp_manifest, sid_by_did, None)
        # Mutate the retained COPY file (not LIVE State) during builder via seam.
        import unittest.mock as mock
        root = chain["root"]
        from scripts import survey_evidence_v2 as evidence_mod
        from scripts import survey_research_authority_v2 as lowmod
        orig_check = evidence_mod._check_evidence_package_fields_content
        copy_path = root / "tmp-retained-copy-late-copy.json"
        copy_path.write_bytes(state_abs.read_bytes())

        def _mutating_check(package: dict[str, Any]) -> None:
            result = orig_check(package)
            with open(copy_path, "ab") as fh:
                fh.write(b"late copy drift\n")
            return result

        with mock.patch.object(evidence_mod, "_check_evidence_package_fields_content", side_effect=_mutating_check):
            with self.assertRaises(Exception) as cm:
                lowmod.build_revision_package_from_paths(root, req_path, copy_path, root / "tmp-out-late-copy")
        self.assertTrue("bytes changed" in str(cm.exception) or "COPY" in str(cm.exception) or "recheck" in str(cm.exception))

    def test_late_basis_discovery_drift_before_return_refuses(self) -> None:
        """Late Discovery basis mutated during builder => pin recheck refuses."""
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        req_path, _ = self._build_request(a2, chain, state_abs, "rev-late-basis-1", chain["dids"], supp_manifest, sid_by_did, None)
        import unittest.mock as mock
        root = chain["root"]
        from scripts import survey_evidence_v2 as evidence_mod
        from scripts import survey_research_authority_v2 as lowmod
        orig_check = evidence_mod._check_evidence_package_fields_content
        disc_rel = core.load_json(req_path)["discovery_ref"]["path"]
        disc_abs = root / disc_rel

        def _mutating_check(package: dict[str, Any]) -> None:
            result = orig_check(package)
            with open(disc_abs, "ab") as fh:
                fh.write(b"\nlate discovery drift\n")
            return result

        with mock.patch.object(evidence_mod, "_check_evidence_package_fields_content", side_effect=_mutating_check):
            copy_path = root / "tmp-retained-copy-late-basis.json"
            copy_path.write_bytes(state_abs.read_bytes())
            with self.assertRaises(Exception) as cm:
                lowmod.build_revision_package_from_paths(root, req_path, copy_path, root / "tmp-out-late-basis")
        self.assertTrue("bytes changed" in str(cm.exception) or "Discovery" in str(cm.exception) or "recheck" in str(cm.exception) or "basis" in str(cm.exception))

    def test_late_supplement_manifest_drift_before_return_refuses(self) -> None:
        """Late supplement manifest mutated during builder => recheck refuses, no reseal."""
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        req_path, _ = self._build_request(a2, chain, state_abs, "rev-late-supp-1", chain["dids"], supp_manifest, sid_by_did, None)
        import unittest.mock as mock
        root = chain["root"]
        from scripts import survey_evidence_v2 as evidence_mod
        from scripts import survey_research_authority_v2 as lowmod
        orig_check = evidence_mod._check_evidence_package_fields_content

        def _mutating_check(package: dict[str, Any]) -> None:
            result = orig_check(package)
            with open(supp_manifest, "ab") as fh:
                fh.write(b"late supplement drift\n")
            return result

        with mock.patch.object(evidence_mod, "_check_evidence_package_fields_content", side_effect=_mutating_check):
            copy_path = root / "tmp-retained-copy-late-supp.json"
            copy_path.write_bytes(state_abs.read_bytes())
            with self.assertRaises(Exception) as cm:
                lowmod.build_revision_package_from_paths(root, req_path, copy_path, root / "tmp-out-late-supp")
        msg = str(cm.exception)
        self.assertTrue("bytes changed" in msg or "supplement" in msg.lower() or "recheck" in msg or "Raw" in msg)


    def test_duplicate_record_same_did_refuses_before_publication(self) -> None:
        """Duplicate same-DID record (identical body) refuses before candidate publication."""
        import copy as _copy
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        root = chain["root"]
        req_path, _ = self._build_request(a2, chain, state_abs, "rev-dup-1", ["target-source", "beta-source", "gamma-source"], supp_manifest, sid_by_did, None)
        req = core.load_json(req_path)
        dup = _copy.deepcopy(next(r for r in req["records"] if r["discovery_id"] == "beta-source"))
        req["records"] = req["records"] + [dup]
        _write(req_path, req)
        state_before = state_abs.read_bytes()
        with self.assertRaises(Exception) as cm:
            high.prepare_revision(root, state_abs, req_path, "rev-dup-1")
        self.assertIn("request.records must cover exact non-DROP Discovery IDs", str(cm.exception))
        self.assertEqual(state_abs.read_bytes(), state_before)
        from scripts import survey_research_authority_v2 as lowmod
        profile_doc = core.load_json(chain["profile_path"])
        guard_abs = root / profile_doc["paths"]["source_root"] / lowmod.DM022_GUARD_REL
        self.assertFalse(guard_abs.exists())
        # No candidate package/cards (inert COPY allowed precise).
        import re as _re
        self.assertTrue(_re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", "rev-dup-1"))
        _src_root = root / profile_doc["paths"]["source_root"]
        _rev_root = _src_root / "research" / "v2" / "acceptance-revisions" / "rev-dup-1"
        self.assertFalse((_rev_root / "candidate" / "package.json").exists())
        self.assertFalse((_rev_root / "candidate" / "tasks").exists())

    def test_duplicate_record_conflicting_body_refuses_before_publication(self) -> None:
        """Duplicate same-DID with conflicting claim/authority refuses; no normalization/drop."""
        import copy as _copy
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        root = chain["root"]
        req_path, _ = self._build_request(a2, chain, state_abs, "rev-dup-conf-1", ["target-source", "beta-source", "gamma-source"], supp_manifest, sid_by_did, None)
        req = core.load_json(req_path)
        dup = _copy.deepcopy(next(r for r in req["records"] if r["discovery_id"] == "beta-source"))
        dup["claims"] = [{"text": "Conflicting claim for beta-source", "evidence_class": "PRIMARY_FACT", "context": None}]
        dup["materiality_rationale"] = "Conflicting rationale"
        dup["source_bindings"] = ["supplement-src-0000000000000002"]
        req["records"] = req["records"] + [dup]
        _write(req_path, req)
        state_before = state_abs.read_bytes()
        with self.assertRaises(Exception) as cm:
            high.prepare_revision(root, state_abs, req_path, "rev-dup-conf-1")
        self.assertIn("request.records must cover exact non-DROP Discovery IDs", str(cm.exception))
        self.assertEqual(state_abs.read_bytes(), state_before)

    def test_prove_duplicate_records_refuses_admission(self) -> None:
        """Direct proof admission: duplicate records in bound request refuses (no decoy)."""
        a2 = self._a2()
        chain = self._build_3did_direct_chain("WEEKLY")
        supp_manifest, sid_by_did = self._build_supplement(chain, ["target-source", "beta-source"])
        state_abs = a2._make_evidence_reviewed_state(chain)
        out, req_path, dec_path = self._prepare_and_decide(chain, state_abs, "rev-prove-dup-1", chain["dids"], supp_manifest, sid_by_did)
        root = chain["root"]
        # Tamper bound request file to add duplicate (valid schema, duplicate DID),
        # rebind manifest.request + decision to tampered bytes (so SHA bindings hold,
        # duplicate predicate is what refuses, not SHA drift).
        man_path = root / out["manifest_ref"]["path"]
        man = core.load_json(man_path)
        import copy as _copy
        req = core.load_json(req_path)
        dup = _copy.deepcopy(next(r for r in req["records"] if r["discovery_id"] == "beta-source"))
        req["records"] = req["records"] + [dup]
        _write(req_path, req)
        man["request"] = {"path": str(req_path.relative_to(root)), "sha256": _sha_file(req_path), "byte_count": req_path.stat().st_size}
        _write(man_path, man)
        dec = core.load_json(dec_path)
        dec["manifest_ref"] = {"path": out["manifest_ref"]["path"], "sha256": _sha_file(man_path), "byte_count": man_path.stat().st_size}
        # Decision before_state must still match manifest (unchanged).
        _write(dec_path, dec)
        from scripts import survey_research_authority_v2 as lowmod
        with self.assertRaises(Exception) as cm:
            lowmod.prove_revision_from_paths(root, man_path, dec_path, root / f"{out['revision_root']}/retention/state-before.json")
        self.assertIn("request.records must cover exact non-DROP Discovery IDs", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
