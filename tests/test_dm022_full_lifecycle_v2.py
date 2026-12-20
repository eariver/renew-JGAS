#!/usr/bin/env python3
"""DM022 whole-lifecycle witness (Owner General, NEW witness ONLY).

Scope (General witness only): NEW tests/test_dm022_full_lifecycle_v2.py +
NEW tests/dm022_lifecycle_fixture_v2.py. No edits to any existing
code/tests/helpers. Uses actual runtime authority (LOW/HIGH/agent/
selection runner/stage) with fresh durable independent fixture DBs
(meaningful contents, process-scoped identity, inert origin, no
fixture objects in reconstruct, no ordinary commits).

Covers, per route (WEEKLY + THEMATIC):
  prepare -> external synthetic decision -> adopt -> strict State
  validation/readback -> 7-slot retained/cleared inventory exact ->
  ordinary run_selection_architecture regeneration (new independent
  Selection input, audit no-overwrite) -> public stage advance
  (EVIDENCE_REVIEWED -> SELECTION_COMPLETE) -> Architecture stage
  path + genuine-type synthetic ArchitectureGate flow.
Also: repeat correction (second generation, anchor preserved),
wrong-role PREARCH publication pointer refusal, old canonical
Ledger/Completeness never reused after adopt.

Later lifecycle (initial publication REAL PDF via TinyTeX,
editorial + renewal Preview/Freeze/Release, G71->G76 control) is
attempted after the core witness; any blocker is preserved as
owner-code failure with exact raw/state/fixture (no foreign patch,
no downgrade, no Status-mutation fake advance).

No pytest, no toy-count folding, no genuine PASS generation:
supplied decisions/reviews are explicit synthetic nongenuine.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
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
from scripts import survey_prearchitecture_acceptance_v2 as high
from tests import dm022_lifecycle_fixture_v2 as fix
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


class Dm022FullLifecycleWitnessTests(unittest.TestCase):
    """Whole-operation witness for BOTH routes (unittest only)."""

    # ---- construction (own copy of A4 pattern with General identities) ----

    def _copy_publication_support_files(self, root: Path) -> None:
        """Copy the full runtime support trees into the fixture root.

        The evidence-helper sandbox only carries contract files; the ordinary
        publication path (derivation → render → receipt/QA/manuscript/gate →
        candidate → freeze → release) needs the complete schemas, prompts,
        style template and the exact weekly/longform G76 closure members
        (incl. dotfiles such as .latexmkrc and scripts). Test-only fixture
        material (never runtime authority); closure membership is imported
        from the runtime modules themselves (never a hardcoded parallel map),
        whole-tree copy is deterministic and complete by construction.
        """
        for rel in ("schemas", "config", "templates", "scripts", ".github"):
            src = REPO_ROOT / rel
            dst = root / rel
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst, symlinks=False)
        for dotfile in (".latexmkrc",):
            src = REPO_ROOT / dotfile
            dst = root / dotfile
            if src.is_file() and not dst.is_file():
                shutil.copy2(src, dst)
        from scripts import survey_weekly_derivation_v2 as weekly_mod
        from scripts import survey_longform_generated_v2 as longform_mod
        closure_paths = {p.as_posix() for p in weekly_mod.CURRENT_CLOSURE}
        closure_paths |= {p.as_posix() for p in longform_mod.CURRENT_CLOSURE}
        for rel in sorted(closure_paths):
            src = REPO_ROOT / rel
            dst = root / rel
            if dst.is_file():
                continue
            self.assertTrue(src.is_file(), f"closure member missing in source: {rel}")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    def _fixture_commit(self, root: Path, message: str) -> tuple[str, str]:
        return fix.fixture_commit(root, message)

    def _chain_root(self, research_profile: str, named_obligations=(),
                      discovery_id: str = "target-source"):
        helper = evidence_tests.SurveyEvidenceV2Tests(
            methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
        helper.setUp()
        self.addCleanup(helper.tearDown if hasattr(helper, "tearDown") else lambda: None)
        temp, root, cfg = helper.sandbox()
        self.addCleanup(temp.cleanup)
        self._copy_publication_support_files(root)
        profile_path, state_path = helper.init_profile(root, cfg, research_profile)
        issue_id = core.load_json(state_path)["issue_id"]
        rec = helper.discovery(issue_id, discovery_id)
        if re.search(r"-D\d{3}$", discovery_id):
            # -D### IDs are repository-internal: keep them out of any
            # reader-visible locator/URL (reader-surface scan refuses them).
            rec["source"]["locator"] = (
                "https://example.invalid/synthetic-lineage-model")
            rec["source"]["title"] = (
                f"Synthetic lineage model ({research_profile})")
        if named_obligations:
            rec["provenance"] = dict(rec.get("provenance", {}), obligation_ids=list(named_obligations))
        records = [rec]
        decisions = {discovery_id: "KEEP"}
        discovery_path, screening_acceptance = helper.make_screening(
            root, state_path, records, decisions)
        package_path, evidence_acceptance = helper.make_evidence(
            root, state_path, discovery_path, screening_acceptance)
        views_acceptance = helper.make_views(root, profile_path, evidence_acceptance)
        from scripts import survey_evidence_v2 as evidence_mod
        ledger = evidence_mod.build_materiality_ledger(
            root, profile_path, discovery_path, screening_acceptance,
            evidence_acceptance, views_acceptance, core.repository_commit_sha(root))
        issue = core.load_json(state_path)["issue_id"]
        profile_doc = core.load_json(profile_path)
        source_root = root / profile_doc["paths"]["source_root"]
        source_root.mkdir(parents=True, exist_ok=True)
        ledger_path = source_root / "materiality-ledger-v2.json"
        evidence_mod.write_materiality_ledger(ledger_path, ledger)
        discoveries = [helper.discovery(issue_id, discovery_id)]
        initial = profile_doc["research_scope"]["initial_obligations"]
        obligations = []
        for init_row in initial:
            obligations.append({
                "obligation_id": init_row["obligation_id"],
                "dimension": init_row["dimension"],
                "description": init_row["description"],
                "status": "SATISFIED",
                "discovery_ids": [discovery_id],
                "evidence_task_ids": [core.load_json(evidence_acceptance)["results"][0]["evidence_task_id"]],
                "rationale": "fixture evidence satisfies the obligation",
            })
        completeness = {
            "schema_version": "2.0-rc1",
            "issue_id": issue,
            "research_profile": research_profile,
            "basis": {"production_profile_sha256": _sha_file(profile_path),
                       "materiality_ledger_sha256": _sha_file(ledger_path)},
            "overall_status": "READY",
            "obligations": obligations,
            "residual_limitations": [],
            "closure": {"expansion_passes": 1, "final_pass_new_sources": 0,
                        "final_pass_new_material_obligations": 0,
                        "final_pass_new_material_obligations_open": 0,
                        "targeted_gap_fill_completed": True,
                        "open_material_obligations": 0,
                        "limitations": [], "status": "COMPLETE"} if research_profile == "THEMATIC" else None,
        }
        completeness_path = source_root / "profile-completeness-v2.json"
        _write(completeness_path, completeness)
        return {
            "helper": helper, "root": root, "cfg": cfg, "profile_path": profile_path,
            "state_path": state_path, "discovery_path": discovery_path,
            "screening_acceptance": screening_acceptance, "package_path": package_path,
            "evidence_acceptance": evidence_acceptance, "views_acceptance": views_acceptance,
            "ledger_path": ledger_path, "completeness_path": completeness_path,
            "issue_id": issue_id, "research_profile": research_profile,
            "discovery_id": discovery_id,
            "canonical_url": rec["source"]["locator"],
        }

    def _ensure_dm022_files(self, root: Path) -> None:
        src_root = REPO_ROOT
        for rel in [
            "scripts/survey_research_authority_v2.py",
            "scripts/survey_prearchitecture_acceptance_v2.py",
            "schemas/dm022-revision-request-v2.schema.json",
            "schemas/dm022-revision-manifest-v2.schema.json",
            "schemas/dm022-revision-proof-v2.schema.json",
            "schemas/dm022-preadoption-report-v2.schema.json",
            "schemas/dm022-supersession-checkpoint-v2.schema.json",
        ]:
            src = src_root / rel
            dst = root / rel
            if src.is_file() and not dst.is_file():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)

    def _git_init(self, root: Path) -> tuple[str, str]:
        return fix.init_independent_git(root, identity=f"dm022-full-v2-{os.getpid()}")

    def _source_root_of(self, chain: dict) -> Path:
        profile_doc = core.load_json(chain["profile_path"])
        return chain["root"] / profile_doc["paths"]["source_root"]

    def _make_evidence_reviewed_state(self, chain: dict) -> Path:
        from scripts import survey_agent_control_v2 as agent
        root: Path = chain["root"]
        cfg: dict = chain["cfg"]
        issue_id: str = chain["issue_id"]
        profile_path: Path = chain["profile_path"]
        self._ensure_dm022_files(root)
        # Production discovery acceptance FIRST: the discovery checkpoint's
        # discovery-acceptance artifact must be the acceptance (records with
        # source locators), never the raw JSONL. Real bytes via X manifest.
        discovery_acceptance_path = self._materialize_production_discovery_acceptance(chain)
        head, _ = self._git_init(root)
        contract = core.contract_identity(
            root, cfg, chain["research_profile"],
            "WEEKLY_MAGAZINE" if chain["research_profile"] == "WEEKLY" else "LONGFORM_SPECIAL")
        state_path = root / "sources" / issue_id / "production-state.json"
        init_state = core.load_json(chain["state_path"])
        def _report(state_dict: dict, from_s: str, to_s: str,
                    checkpoints: list[str], artifacts: list[dict]) -> dict:
            return {
                "schema_version": "2.0-rc1", "check_id": "CORE_STAGE_CONTRACT", "status": "PASS",
                "issue_id": issue_id, "from_state": from_s, "to_state": to_s,
                "production_state": {"path": str(state_path.relative_to(root)),
                                      "sha256": _sha_file(state_path)},
                "production_profile": {"path": str(profile_path.relative_to(root)),
                                        "sha256": _sha_file(profile_path)},
                "implementation_commit_sha": head, "contract": contract,
                "artifacts": artifacts, "recorded_at": "2026-10-28T00:00:00Z",
            }
        disc_rel = str(discovery_acceptance_path.relative_to(root))
        disc_artifacts = [{"name": "discovery-acceptance", "path": disc_rel,
                           "sha256": _sha_file(discovery_acceptance_path)}]
        disc_report = _report(init_state, "ISSUE_INITIALIZED", "DISCOVERY_COLLECTED",
                               ["discovery"], disc_artifacts)
        disc_report_path = root / "sources" / issue_id / "checkpoint-discovery-report.json"
        _write(disc_report_path, disc_report)
        disc_record = {
            "schema_version": "2.0-rc1", "issue_id": issue_id,
            "from_state": "ISSUE_INITIALIZED", "to_state": "DISCOVERY_COLLECTED",
            "checkpoints": ["discovery"], "recorded_at": "2026-10-28T00:00:00Z",
            "implementation": {"repository_commit_sha": head,
                               "orchestrator_version": cfg["orchestrator_version"]},
            "contract": contract, "artifacts": disc_artifacts,
            "reviews": [{"check_id": "CORE_STAGE_CONTRACT", "kind": "DETERMINISTIC",
                         "status": "PASS", "executor": "fixture", "evidence": "fixture",
                         "result": {"path": str(disc_report_path.relative_to(root)),
                                    "sha256": _sha_file(disc_report_path)}}],
            "summary": "fixture discovery checkpoint",
        }
        disc_record_path = root / "sources" / issue_id / "checkpoint-discovery.json"
        _write(disc_record_path, disc_record)
        scr_rel = str(chain["screening_acceptance"].relative_to(root))
        scr_artifacts = [{"name": "screening-acceptance", "path": scr_rel,
                          "sha256": _sha_file(chain["screening_acceptance"])}]
        scr_report = _report(init_state, "DISCOVERY_COLLECTED", "CANDIDATES_NORMALIZED",
                              ["screening"], scr_artifacts)
        scr_report_path = root / "sources" / issue_id / "checkpoint-screening-report.json"
        _write(scr_report_path, scr_report)
        scr_record = {
            "schema_version": "2.0-rc1", "issue_id": issue_id,
            "from_state": "DISCOVERY_COLLECTED", "to_state": "CANDIDATES_NORMALIZED",
            "checkpoints": ["screening"], "recorded_at": "2026-10-28T00:00:00Z",
            "implementation": {"repository_commit_sha": head,
                               "orchestrator_version": cfg["orchestrator_version"]},
            "contract": contract, "artifacts": scr_artifacts,
            "reviews": [{"check_id": "CORE_STAGE_CONTRACT", "kind": "DETERMINISTIC",
                         "status": "PASS", "executor": "fixture", "evidence": "fixture",
                         "result": {"path": str(scr_report_path.relative_to(root)),
                                    "sha256": _sha_file(scr_report_path)}}],
            "summary": "fixture screening checkpoint",
        }
        scr_record_path = root / "sources" / issue_id / "checkpoint-screening.json"
        _write(scr_record_path, scr_record)
        ev_rel = str(chain["evidence_acceptance"].relative_to(root))
        vw_rel = str(chain["views_acceptance"].relative_to(root))
        ld_rel = str(chain["ledger_path"].relative_to(root))
        cp_rel = str(chain["completeness_path"].relative_to(root))
        ev_artifacts = [
            {"name": "evidence-acceptance", "path": ev_rel,
             "sha256": _sha_file(chain["evidence_acceptance"])},
            {"name": "edition-views-acceptance", "path": vw_rel,
             "sha256": _sha_file(chain["views_acceptance"])},
            {"name": "materiality-ledger", "path": ld_rel,
             "sha256": _sha_file(chain["ledger_path"])},
            {"name": "profile-completeness", "path": cp_rel,
             "sha256": _sha_file(chain["completeness_path"])},
        ]
        ev_report = _report(init_state, "CANDIDATES_NORMALIZED", "EVIDENCE_REVIEWED",
                             ["evidence", "materiality", "completeness"], ev_artifacts)
        ev_report_path = root / "sources" / issue_id / "checkpoint-evidence-report.json"
        _write(ev_report_path, ev_report)
        ev_record = {
            "schema_version": "2.0-rc1", "issue_id": issue_id,
            "from_state": "CANDIDATES_NORMALIZED", "to_state": "EVIDENCE_REVIEWED",
            "checkpoints": ["evidence", "materiality", "completeness"],
            "recorded_at": "2026-10-28T00:00:00Z",
            "implementation": {"repository_commit_sha": head,
                               "orchestrator_version": cfg["orchestrator_version"]},
            "contract": contract, "artifacts": ev_artifacts,
            "reviews": [{"check_id": "CORE_STAGE_CONTRACT", "kind": "DETERMINISTIC",
                         "status": "PASS", "executor": "fixture", "evidence": "fixture",
                         "result": {"path": str(ev_report_path.relative_to(root)),
                                    "sha256": _sha_file(ev_report_path)}}],
            "summary": "fixture evidence checkpoint",
        }
        ev_record_path = root / "sources" / issue_id / "checkpoint-evidence.json"
        _write(ev_record_path, ev_record)
        profile_doc = core.load_json(profile_path)
        source_root_rel = profile_doc["paths"]["source_root"]
        canonical_state_rel = f"{source_root_rel}/production-state.json"
        new_state = copy.deepcopy(init_state)
        new_state["lifecycle_state"] = "EVIDENCE_REVIEWED"
        new_state["contract"] = contract
        new_state["implementation"] = {"repository_commit_sha": head,
                                       "orchestrator_version": cfg["orchestrator_version"]}
        new_state["machine_checkpoints"] = {
            "discovery": "passed", "screening": "passed", "evidence": "passed",
            "materiality": "passed", "completeness": "passed",
            "selection": "pending", "architecture": "pending", "draft": "pending",
            "validation": "pending", "publication_preview": "pending",
            "freeze": "pending", "release": "pending",
        }
        new_state["checkpoint_provenance"] = {
            "discovery": {"path": str(disc_record_path.relative_to(root)),
                          "sha256": _sha_file(disc_record_path)},
            "screening": {"path": str(scr_record_path.relative_to(root)),
                          "sha256": _sha_file(scr_record_path)},
            "evidence": {"path": str(ev_record_path.relative_to(root)),
                         "sha256": _sha_file(ev_record_path)},
            "materiality": {"path": str(ev_record_path.relative_to(root)),
                            "sha256": _sha_file(ev_record_path)},
            "completeness": {"path": str(ev_record_path.relative_to(root)),
                             "sha256": _sha_file(ev_record_path)},
            "selection": None, "architecture": None, "draft": None,
            "validation": None, "publication_preview": None,
            "freeze": None, "release": None,
        }
        new_state["human_gates"] = {"architecture_review": "pending", "publication_preview": "pending"}
        new_state["human_gate_provenance"] = {"architecture_review": None, "publication_preview": None}
        new_state["target_gate"] = "ARCHITECTURE_REVIEW"
        new_state["next_action"] = "stage:selection"
        new_state["terminal_reason"] = None
        new_state["exception_gate"] = {"status": "inactive", "reason": None}
        new_state["publication_revalidation_provenance"] = None
        new_state["history"] = [
            {"from": None, "to": "ISSUE_INITIALIZED", "recorded_at": "2026-10-28T00:00:00Z",
             "repository_commit_sha": head},
            {"from": "ISSUE_INITIALIZED", "to": "DISCOVERY_COLLECTED",
             "recorded_at": "2026-10-28T00:00:01Z", "repository_commit_sha": head},
            {"from": "DISCOVERY_COLLECTED", "to": "CANDIDATES_NORMALIZED",
             "recorded_at": "2026-10-28T00:00:02Z", "repository_commit_sha": head},
            {"from": "CANDIDATES_NORMALIZED", "to": "EVIDENCE_REVIEWED",
             "recorded_at": "2026-10-28T00:00:03Z", "repository_commit_sha": head},
        ]
        canonical_state_abs = root / canonical_state_rel
        canonical_state_abs.parent.mkdir(parents=True, exist_ok=True)
        _write(canonical_state_abs, new_state)
        errs = agent.validate_agent_state(root, cfg, core.load_json(canonical_state_abs))
        self.assertEqual(errs, [], f"fixture EVIDENCE_REVIEWED must pass: {errs}")
        return canonical_state_abs

    def _build_request_and_decision(self, chain: dict, state_abs: Path,
                                    revision_id: str, affected: list[str]):
        root: Path = chain["root"]
        cfg: dict = chain["cfg"]
        profile_path: Path = chain["profile_path"]
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root),
                              capture_output=True, text=True, check=True).stdout.strip()
        tree = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=str(root),
                              capture_output=True, text=True, check=True).stdout.strip()
        contract = core.contract_identity(
            root, cfg, chain["research_profile"],
            "WEEKLY_MAGAZINE" if chain["research_profile"] == "WEEKLY" else "LONGFORM_SPECIAL")
        tool_paths = [
            "scripts/survey_research_authority_v2.py",
            "scripts/survey_prearchitecture_acceptance_v2.py",
            "schemas/dm022-revision-request-v2.schema.json",
            "schemas/dm022-revision-manifest-v2.schema.json",
            "schemas/dm022-revision-proof-v2.schema.json",
            "schemas/dm022-preadoption-report-v2.schema.json",
            "schemas/dm022-supersession-checkpoint-v2.schema.json",
        ]
        tool_shas = [{"path": p, "sha256": _sha_file(root / p)} for p in tool_paths]
        state_doc = core.load_json(state_abs)
        state_rel = str(state_abs.relative_to(root))
        from scripts import survey_screening_v2 as screening_mod
        discoveries = screening_mod.read_jsonl(chain["discovery_path"])
        screening_doc = core.load_json(chain["screening_acceptance"])
        dec_map = {r["discovery_id"]: r["decision"] for r in screening_doc.get("decisions", [])}
        non_drop = [d["discovery_id"] for d in discoveries
                    if dec_map.get(d["discovery_id"]) in ("KEEP", "MAYBE", "INSPECT")]
        self.assertTrue(non_drop)
        profile_doc = core.load_json(profile_path)
        records = []
        for did in sorted(non_drop):
            is_affected = did in affected
            claim_text = (f"Synthetic revised claim for {did} ({revision_id})"
                          if is_affected else f"Synthetic preserved claim for {did}")
            rec: dict = {
                "discovery_id": did,
                "status": "VERIFIED",
                "entity": {"entity_id": f"ent-{did}",
                           "canonical_name": "Synthetic verified model",
                           "entity_type": "MODEL", "organization": "Synthetic Org",
                           "canonical_url": None},
                "artifact_type": "MODEL",
                "claims": [{"text": claim_text, "evidence_class": "PRIMARY_FACT", "context": None}],
                "limitations": [],
                "verification": [{"target": "subject identity", "status": "VERIFIED",
                                  "finding": "synthetic verification"}],
                "materiality": "MATERIAL",
                "materiality_rationale": (f"Synthetic revised rationale for {did}"
                                          if is_affected else f"Synthetic preserved rationale for {did}"),
                "scope_dimensions": list(profile_doc["research_scope"]["scope_dimensions"][:1]),
            }
            if chain["research_profile"] == "WEEKLY":
                rec.update({"window_relation": "MAIN_EVENT", "carry_over": False})
            else:
                rec.update({"lineage_role": "CORE", "branch_ids": ["b1"],
                            "transition_ids": ["t1"], "inheritance_note": None,
                            "historical_attribution_caveat": None})
            records.append(rec)
        initial = profile_doc["research_scope"]["initial_obligations"]
        obligations = []
        for init_row in initial:
            obligations.append({
                "obligation_id": init_row["obligation_id"],
                "dimension": init_row["dimension"],
                "description": init_row["description"],
                "status": "SATISFIED",
                "discovery_ids": sorted(non_drop)[:1],
                "evidence_task_ids": [],
                "rationale": f"Synthetic fixture satisfies {init_row['obligation_id']}",
            })
        raw_dir = root / "sources" / chain["issue_id"] / "raw-dm022"
        raw_dir.mkdir(parents=True, exist_ok=True)
        raw_refs = []
        for did in affected:
            raw_payload = (f"Synthetic raw bytes for {did} revision {revision_id}\n"
                           f"URL: https://example.invalid/{did}\n"
                           f"Claim: Synthetic revised claim for {did} ({revision_id})\n").encode()
            raw_path = raw_dir / f"{did}-{revision_id}.html"
            raw_path.write_bytes(raw_payload)
            rel = str(raw_path.relative_to(root))
            raw_refs.append({"path": rel, "sha256": hashlib.sha256(raw_payload).hexdigest(),
                             "byte_count": len(raw_payload)})
        prov = state_doc["checkpoint_provenance"]
        request = {
            "schema_version": "2.0-rc1",
            "issue_id": chain["issue_id"],
            "revision_id": revision_id,
            "research_profile": chain["research_profile"],
            "before_state": {"path": state_rel, "sha256": _sha_file(state_abs),
                             "byte_count": state_abs.stat().st_size},
            "before_checkpoint": {"evidence": prov["evidence"], "materiality": prov["materiality"],
                                  "completeness": prov["completeness"]},
            "profile_ref": {"path": str(profile_path.relative_to(root)),
                            "sha256": _sha_file(profile_path),
                            "byte_count": profile_path.stat().st_size},
            "discovery_ref": {"path": str(chain["discovery_path"].relative_to(root)),
                              "sha256": _sha_file(chain["discovery_path"]),
                              "byte_count": chain["discovery_path"].stat().st_size},
            "screening_ref": {"path": str(chain["screening_acceptance"].relative_to(root)),
                              "sha256": _sha_file(chain["screening_acceptance"]),
                              "byte_count": chain["screening_acceptance"].stat().st_size},
            "work": {"expected_head": head, "expected_tree": tree},
            "affected_ids": sorted(affected),
            "supplement_manifest": None,
            "records": records,
            "completeness": {"obligations": obligations, "residual_limitations": [],
                             "closure": {"expansion_passes": 1, "final_pass_new_sources": 0,
                                         "final_pass_new_material_obligations": 0,
                                         "final_pass_new_material_obligations_open": 0,
                                         "targeted_gap_fill_completed": True,
                                         "open_material_obligations": 0,
                                         "limitations": [], "status": "COMPLETE"}
                             if chain["research_profile"] == "THEMATIC" else None},
            "runner": {"provider": "SYNTHETIC_FIXTURE_PROVIDER",
                       "model": "SYNTHETIC_FIXTURE_MODEL_DM022_FULL_V2",
                       "invocation": f"SYNTHETIC_FIXTURE_INVOCATION_{revision_id}",
                       "generated_at": "2026-10-28T00:00:00Z"},
            "tool_pins": {"repository_commit_sha": head,
                          "orchestrator_version": cfg["orchestrator_version"],
                          "contract": contract, "tool_shas": tool_shas},
            "recorded_at": "2026-10-28T00:00:00Z",
            "executor": fix.SYNTHETIC_EXECUTOR,
        }
        request_path = root / "sources" / chain["issue_id"] / f"request-{revision_id}.json"
        _write(request_path, request)
        decision_path = root / "sources" / chain["issue_id"] / f"decision-{revision_id}.json"
        return request_path, decision_path

    def _prepare_and_decide(self, chain: dict, state_abs: Path,
                            revision_id: str, affected: list[str]):
        root: Path = chain["root"]
        request_path, decision_path = self._build_request_and_decision(
            chain, state_abs, revision_id, affected)
        out = high.prepare_revision(root, state_abs, request_path, revision_id)
        self.assertIn("manifest_ref", out)
        manifest = core.load_json(root / out["manifest_ref"]["path"])
        raw_dir = root / "sources" / chain["issue_id"] / "raw-dm022"
        raw_refs = []
        for did in affected:
            raw_path = raw_dir / f"{did}-{revision_id}.html"
            raw = raw_path.read_bytes()
            raw_refs.append({"path": str(raw_path.relative_to(root)),
                             "sha256": hashlib.sha256(raw).hexdigest(),
                             "byte_count": len(raw)})
        decision = {
            "schema_version": "2.0-rc1",
            "issue_id": chain["issue_id"],
            "revision_id": revision_id,
            "manifest_ref": {"path": out["manifest_ref"]["path"],
                             "sha256": out["manifest_ref"]["sha256"],
                             "byte_count": out["manifest_ref"]["byte_count"]},
            "before_state": manifest["before_state"],
            "before_checkpoint": manifest["before_checkpoint"],
            "affected_ids": sorted(affected),
            "raw_refs": raw_refs,
            "allowlist": {"allowed_ids": sorted(affected),
                          "basis": "Synthetic external research decision allows exactly the affected non-DROP IDs"},
            "assessment": {"interpretation": "Synthetic revised interpretation",
                           "event_semantics": "Synthetic event semantics with preserved provenance",
                           "provenance_check": "Synthetic raw bytes verified by SHA"},
            "reviewer": dict(fix.SYNTHETIC_REVIEWER),
            "recorded_at": "2026-10-28T00:00:00Z",
        }
        _write(decision_path, decision)
        return out, request_path, decision_path

    # ---- ordinary regeneration + stage helpers (own, independent input) ----

    def _build_selection_input(self, root: Path, issue_id: str,
                               discovery_ids: set[str], tag: str,
                               research_profile: str = "WEEKLY") -> Path:
        if research_profile == "THEMATIC":
            pub_ns, res_ns = "LONGFORM_SPECIAL:", "THEMATIC:"
        else:
            pub_ns, res_ns = "WEEKLY_MAGAZINE:", "WEEKLY:"
        assignments = []
        for did in sorted(discovery_ids):
            assignments.append({
                "discovery_id": did,
                "disposition": "SELECTED",
                "rationale": f"Synthetic independent reasoning for {did} ({tag}): revised MATERIAL claim verified",
                "architecture_usage": "PRIMARY",
                "publication_role": f"{pub_ns}core-finding",
                "architecture_role": f"{res_ns}core-package",
                "profile_extensions": {},
            })
        if research_profile == "THEMATIC":
            profile_ext = {"thematic_closing_summary": {
                "required": True, "source": "profile_synthesis.branch_transition_synthesis"}}
            publication_ext = {"closing_summary": {
                "required": True, "heading": f"Synthetic closing ({tag})",
                "placement": "after_body_before_references"}}
            section_label = f"Synthetic thematic section ({tag})"
        else:
            profile_ext = {"weekly_closing_summary": {
                "required": True, "source": "profile_synthesis.current_interpretation"}}
            publication_ext = {"closing_summary": {
                "required": True, "heading": f"Synthetic closing ({tag})",
                "placement": "after_body_before_references"}}
            section_label = f"Synthetic section ({tag})"
        doc = {
            "schema_version": "2.0-rc1",
            "issue_id": issue_id,
            "runner": {"provider": "SYNTHETIC_FIXTURE_PROVIDER",
                       "model": "SYNTHETIC_FIXTURE_MODEL_DM022_FULL_V2",
                       "invocation": f"SYNTHETIC_SELECTION_INPUT_{tag}",
                       "generated_at": "2026-10-28T00:00:00Z"},
            "assignments": assignments,
            "architecture": {
                "editorial_thesis": f"Synthetic independent thesis ({tag})",
                "architecture_goals": ["cover revised MATERIAL finding"],
                "page_plan": {"target_pages": 8, "max_pages": 12, "notes": None},
                "packages": [{
                    "package_id": "pkg-core",
                    "title": "Core package",
                    "purpose": "Carry revised MATERIAL finding",
                    "primary_discovery_ids": sorted(discovery_ids),
                    "supporting_discovery_ids": [],
                    "must_cover_requirements": [],
                    "boundaries": [],
                    "drafting_order": 1,
                    "profile_extensions": {},
                    "publication_extensions": {"section_label": section_label},
                }],
                "selected_exceptions": [],
                "profile_extensions": profile_ext,
                "publication_extensions": publication_ext,
            },
        }
        # New independent Selection input lives OUTSIDE source_root (caller input),
        # distinct from the generated archive inside source_root.
        input_path = root / f"selection-input-{tag}.json"
        _write(input_path, doc)
        return input_path

    def _stage_reviews_for(self, root: Path, cfg: dict, state_path: Path,
                           artifacts: dict[str, Path], name: str) -> Path:
        from scripts import survey_agent_control_v2 as agent  # noqa: F401 (readiness parity)
        state = core.load_json(state_path)
        profile_path = root / state["profile"]["path"]
        profile = core.load_json(profile_path)
        stage = cfg["orchestration"]["stage_plan"][state["lifecycle_state"]]
        artifact_rows = [{"name": k, "path": str(v.relative_to(root)),
                          "sha256": core.sha256_file(v)} for k, v in sorted(artifacts.items())]
        result_path = (root / profile["paths"]["source_root"] / "reviews" / f"{name}-core.json")
        result_path.parent.mkdir(parents=True, exist_ok=True)
        core.write_json(result_path, {
            "schema_version": "2.0-rc1", "check_id": "CORE_STAGE_CONTRACT", "status": "PASS",
            "issue_id": state["issue_id"], "from_state": state["lifecycle_state"],
            "to_state": stage["next_state"],
            "production_state": {"path": str(state_path.relative_to(root)),
                                 "sha256": core.sha256_file(state_path)},
            "production_profile": {"path": str(profile_path.relative_to(root)),
                                   "sha256": core.sha256_file(profile_path)},
            "implementation_commit_sha": core.repository_commit_sha(root),
            "contract": core.contract_identity(root, cfg, state["research_profile"],
                                               state["publication_profile"]),
            "artifacts": artifact_rows,
            "recorded_at": "2026-10-28T01:00:00Z",
        })
        reviews_path = (root / profile["paths"]["source_root"] / "reviews" / f"{name}-reviews.json")
        core.write_json(reviews_path, {"reviews": [{
            "check_id": "CORE_STAGE_CONTRACT", "kind": "DETERMINISTIC",
            "executor": "synthetic-full-lifecycle-fixture",
            "evidence": "reviewed the exact stage outputs and found the stage ready to advance",
            "result_path": str(result_path.relative_to(root)),
        }]})
        return reviews_path

    def _materialize_production_discovery_acceptance(self, chain: dict) -> Path:
        """Materialize source_root/discovery/discovery-accepted-v2.json truthfully.

        Uses the same Discovery JSONL bytes as the chain plus a real X manifest.
        WEEKLY (REQUIRED_BY_PROFILE) gets a real REQUIRED run + recorded Grok
        result binding the same raw bytes; THEMATIC (CHATGPT_DECIDES) uses
        NOT_REQUIRED. Raw file root/raw/source.json is created with real bytes
        (the chain's Discovery source.raw_paths). Never fabricated SHAs.
        """
        from scripts import survey_discovery_v2 as discovery_mod
        from scripts import survey_x_intake_v2 as x_mod
        root: Path = chain["root"]
        cfg: dict = chain["cfg"]
        profile_path: Path = chain["profile_path"]
        profile = core.load_json(profile_path)
        # Real Raw bytes for the chain's Discovery source.raw_paths.
        raw_path = root / "raw" / "source.json"
        if not raw_path.is_file():
            raw_path.parent.mkdir(parents=True, exist_ok=True)
            raw_path.write_bytes(b'{"synthetic": "full-lifecycle raw source", "locator": "https://example.invalid/target-source"}\n')
        source_root = root / profile["paths"]["source_root"]
        spec_path = source_root / "external" / "x" / "spec.json"
        spec_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path = source_root / "external" / "x" / "x-source-intake-v2.json"
        if profile["research_profile"] == "WEEKLY":
            if not spec_path.is_file():
                core.write_json(spec_path, {
                    "decision": "REQUIRED",
                    "rationale": "WEEKLY profile requires Grok/X Source Intake (synthetic fixture run)",
                    "series_context": None,
                    "runs": [{
                        "run_id": "run-001",
                        "purpose": "Synthetic fixture X observation for target-source",
                        "research_questions": ["What is the synthetic target finding?"],
                        "coverage_focus": ["synthetic target-source"],
                        "time_scope": "2026-08-22",
                        "expected_result_filename": "result-001.md",
                    }],
                })
            if not manifest_path.is_file():
                x_mod.build_manifest(root, cfg, profile_path,
                                     core.load_json(spec_path), manifest_path)
            # Record the Grok result binding the same raw bytes + target-source.
            manifest_doc = core.load_json(manifest_path)
            if manifest_doc.get("status") != "COMPLETE":
                grok_raw = source_root / "external" / "x" / "run-001" / "result-001-raw.json"
                grok_raw.parent.mkdir(parents=True, exist_ok=True)
                if not grok_raw.is_file():
                    grok_raw.write_bytes(raw_path.read_bytes())
                # Discovery must bind the imported Grok raw: ensure the chain
                # Discovery JSONL's raw_paths includes this grok raw path.
                # Our helper Discovery uses root-relative raw/source.json; point
                # the X result at that same file so binding holds.
                x_mod.record_result(
                    root, cfg, manifest_path, "run-001", raw_path,
                    "result-001.md", "2026-08-22T02:00:00+09:00",
                    "2026-08-22T02:05:00+09:00", "SUCCESS",
                    "DISCOVERY_RECORDED", ["target-source"],
                    "Synthetic fixture Grok observation binds target-source raw bytes")
        else:
            if not spec_path.is_file():
                core.write_json(spec_path, {
                    "decision": "NOT_REQUIRED",
                    "rationale": "full-lifecycle fixture does not require X intake",
                    "series_context": None,
                    "runs": [],
                })
            if not manifest_path.is_file():
                x_mod.build_manifest(root, cfg, profile_path,
                                     core.load_json(spec_path), manifest_path)
        acceptance_path = source_root / "discovery" / "discovery-accepted-v2.json"
        if not acceptance_path.is_file():
            acceptance_path.parent.mkdir(parents=True, exist_ok=True)
            discovery_mod.build_acceptance(
                root, chain["discovery_path"], manifest_path,
                chain["issue_id"], acceptance_path)
        # Validate immediately (real validator, not test boolean).
        discovery_mod.validate_acceptance(root, acceptance_path)
        return acceptance_path

    def _full_route_witness(self, research_profile: str, tag: str,
                              discovery_id: str = "target-source") -> dict:
        """Run DM022 adopt + 7-slot + regeneration + stage advance for one route."""
        from scripts import survey_agent_control_v2 as agent
        from scripts import run_selection_architecture_v2_interactive as sel_runner
        chain = self._chain_root(research_profile, discovery_id=discovery_id)
        state_abs = self._make_evidence_reviewed_state(chain)
        root: Path = chain["root"]
        cfg: dict = chain["cfg"]
        source_root = self._source_root_of(chain)
        # Record old canonical Ledger/Completeness bytes (must never be reused after adopt).
        old_ledger_sha = _sha_file(chain["ledger_path"])
        old_completeness_sha = _sha_file(chain["completeness_path"])
        revision_id = f"rev-full-{tag}"
        out, _, decision_path = self._prepare_and_decide(chain, state_abs, revision_id, [discovery_id])
        rev_rel = out["revision_root"]
        before_state_sha = _sha_file(state_abs)
        adopted = high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
        self.assertEqual(adopted.get("status"), "ADOPTED")
        self.assertTrue(adopted.get("guard_released"))
        # Seven-slot exact inventory: all absent_legitimate at adopt (fresh fixture
        # had no stale canonical outputs).
        seven_plan = adopted.get("seven_plan", [])
        self.assertEqual(len(seven_plan), 7, f"seven_plan must have 7 rows: {seven_plan}")
        for row in seven_plan:
            self.assertIn(row.get("slot"), tuple(sel_runner.DM022_SEVEN_SLOTS))
        self.assertEqual(set(r["slot"] for r in seven_plan), set(sel_runner.DM022_SEVEN_SLOTS))
        self.assertEqual(set(r["slot"] for r in seven_plan), set(low.SEVEN_SLOTS))
        # Strict LIVE State validation + readback + resolver + checker.
        state = core.load_json(state_abs)
        self.assertEqual(agent.validate_agent_state(root, cfg, state), [],
                         "adopted PREARCH State must pass strict LIVE validation")
        rb = high.readback_revision(root, state_abs, root / rev_rel)
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        self.assertTrue(rb["research_acceptance"]["triplet"])
        resolved = low.resolve_research_authority(root, state_abs)
        self.assertEqual(resolved["family"], "PREARCH")
        self.assertEqual(sorted(resolved["artifacts"]), sorted(low.DM022_ARTIFACT_NAMES))
        cp_rel = f"{rev_rel}/checkpoint/record.json"
        report_rel = f"{rev_rel}/proof/supersession-report.json"
        copy_rel = f"{rev_rel}/retention/state-before.json"
        self.assertEqual(low.check_supersession_record_from_paths(
            root, root / cp_rel, root / report_rel, root / copy_rel), [])
        low.require_completion_consistent(source_root, {
            "path": cp_rel, "sha256": _sha_file(root / cp_rel)})
        low.require_research_operation_ready(root, state_abs)
        # Old canonical paths are inactive: new active refs differ by bytes/SHA.
        four = agent.resolve_active_research_four_refs(root, cfg, state)
        self.assertEqual(four.get("family"), "PREARCH")
        new_ledger = root / four["artifact_refs"]["materiality-ledger"]["path"]
        new_completeness = root / four["artifact_refs"]["profile-completeness"]["path"]
        self.assertTrue(new_ledger.is_file() and new_completeness.is_file())
        self.assertNotEqual(_sha_file(new_ledger), old_ledger_sha,
                            "old canonical Ledger must never be reused after adopt")
        # Active refs must live under the owned revision namespace R, never the
        # old canonical source_root filenames.
        self.assertIn("/research/v2/acceptance-revisions/", str(
            four["artifact_refs"]["materiality-ledger"]["path"]))
        self.assertNotEqual(str(new_ledger.resolve()), str(chain["ledger_path"].resolve()),
                            "active Ledger path must be the revision R path, not old canonical")
        # Ordinary regeneration with NEW independent Selection input.
        # First materialize the production Discovery acceptance authority
        # (real X manifest + real Discovery bytes) required by the runner.
        self._materialize_production_discovery_acceptance(chain)
        from scripts import survey_screening_v2 as screening_mod
        discoveries = screening_mod.read_jsonl(chain["discovery_path"])
        screening_doc = core.load_json(chain["screening_acceptance"])
        dec_map = {r["discovery_id"]: r["decision"] for r in screening_doc.get("decisions", [])}
        expected_ids = {d["discovery_id"] for d in discoveries
                        if dec_map.get(d["discovery_id"]) in ("KEEP", "MAYBE", "INSPECT")}
        input_path = self._build_selection_input(
            root, chain["issue_id"], expected_ids, tag, research_profile)
        result = sel_runner.run(root, state_abs, input_path)
        self.assertEqual(result.get("review_readiness"), "READY_FOR_ARCHITECTURE_REVIEW")
        for rel in sel_runner.DM022_SEVEN_SLOTS:
            self.assertTrue((source_root / rel).is_file(), f"regenerated slot missing: {rel}")
        audit = core.load_json(source_root / "orchestration/v2/interactive/selection-architecture-audit.json")
        profile_doc_audit = core.load_json(chain["profile_path"])
        source_root_rel = profile_doc_audit["paths"]["source_root"]
        self.assertEqual(audit["interactive_input"]["path"],
                         f"{source_root_rel}/orchestration/v2/interactive/selection-architecture-input.json")
        # Archive provenance binds the generated copy inside source_root, not the
        # caller input path outside source_root (independent reasoning preserved).
        self.assertNotEqual(
            str(input_path.relative_to(root)),
            audit["interactive_input"]["path"])
        archived = root / audit["interactive_input"]["path"]
        self.assertTrue(archived.is_file())
        self.assertEqual(_sha_file(archived), audit["interactive_input"]["sha256"])
        # Copy semantics: archived bytes equal caller input bytes (provenance
        # distinction is via path, not byte divergence).
        self.assertEqual(archived.read_bytes(), input_path.read_bytes())
        # Audit no-overwrite: second regeneration refuses.
        with self.assertRaisesRegex(ValueError, "refusing to overwrite"):
            sel_runner.run(root, state_abs, input_path)
        # Public stage advance EVIDENCE_REVIEWED -> SELECTION_COMPLETE.
        matrix_path = source_root / "candidate-matrix-v2.json"
        selection_path = source_root / "candidate-selection-v2.json"
        reviews_path = self._stage_reviews_for(
            root, cfg, state_abs,
            {"candidate-matrix": matrix_path, "candidate-selection": selection_path},
            f"selection-{tag}")
        checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs,
            {"candidate-matrix": matrix_path, "candidate-selection": selection_path},
            reviews_path,
            f"Selection stage reviewed for {tag} (synthetic independent reasoning).",
            datetime(2026, 10, 28, 1, 0, 0, tzinfo=timezone.utc))
        updated = agent.advance_with_checkpoint(root, cfg, state_abs, checkpoint)
        self.assertEqual(updated["lifecycle_state"], "SELECTION_COMPLETE")
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        # Retained own-epoch/current tools: record pins for the packet.
        head_now = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root),
                                  capture_output=True, text=True, check=True).stdout.strip()
        return {"chain": chain, "state_abs": state_abs, "rev_rel": rev_rel,
                "seven_plan": seven_plan, "regeneration": result,
                "head": head_now, "before_state_sha": before_state_sha,
                "after_state_sha": _sha_file(state_abs)}

    def test_weekly_dm022_to_selection_stage(self) -> None:
        witness = self._full_route_witness("WEEKLY", "weekly-full-v2")
        self.assertEqual(witness["regeneration"]["selected_count"], 1)

    def test_thematic_dm022_to_selection_stage(self) -> None:
        witness = self._full_route_witness("THEMATIC", "thematic-full-v2")
        self.assertEqual(witness["regeneration"]["selected_count"], 1)

    def test_weekly_present_old_seven_slots_retain_clear_regenerate(self) -> None:
        """Present-old-7slots: ordinary regen BEFORE adopt, retained/cleared/verified, new regen.

        Runs the ordinary selection/architecture runner while State is still the
        unaccepted EVIDENCE_REVIEWED graph (no Human presentation anywhere),
        producing 7 old canonical outputs. The later DM022 prepare retains all 7
        exact bytes, adopt clears them after the State switch, and a NEW
        independent Selection input regenerates the 7 slots against the revised
        graph. An all-absent plan alone is not old-output coverage.
        """
        from scripts import survey_agent_control_v2 as agent
        from scripts import run_selection_architecture_v2_interactive as sel_runner
        chain = self._chain_root("WEEKLY")
        state_abs = self._make_evidence_reviewed_state(chain)
        root: Path = chain["root"]
        cfg: dict = chain["cfg"]
        source_root = self._source_root_of(chain)
        self._materialize_production_discovery_acceptance(chain)
        from scripts import survey_screening_v2 as screening_mod
        discoveries = screening_mod.read_jsonl(chain["discovery_path"])
        screening_doc = core.load_json(chain["screening_acceptance"])
        dec_map = {r["discovery_id"]: r["decision"] for r in screening_doc.get("decisions", [])}
        expected_ids = {d["discovery_id"] for d in discoveries
                        if dec_map.get(d["discovery_id"]) in ("KEEP", "MAYBE", "INSPECT")}
        # No Human presentation anywhere before old-output generation.
        state_before_old = core.load_json(state_abs)
        self.assertIsNone(state_before_old["human_gate_provenance"]["architecture_review"])
        self.assertEqual(state_before_old["human_gates"]["architecture_review"], "pending")
        # Ordinary runner BEFORE adopt: old accepted graph, old reasoning.
        old_input = self._build_selection_input(
            root, chain["issue_id"], expected_ids, "old-v2", "WEEKLY")
        old_result = sel_runner.run(root, state_abs, old_input)
        self.assertEqual(old_result.get("review_readiness"), "READY_FOR_ARCHITECTURE_REVIEW")
        old_shas = {}
        for rel in sel_runner.DM022_SEVEN_SLOTS:
            p = source_root / rel
            self.assertTrue(p.is_file(), f"old slot missing: {rel}")
            old_shas[rel] = _sha_file(p)
        # DM022 prepare retains all 7 exact old bytes (present, not absent).
        revision_id = "rev-full-oldslots-v2"
        out, _, decision_path = self._prepare_and_decide(chain, state_abs, revision_id, ["target-source"])
        rev_rel = out["revision_root"]
        manifest = core.load_json(root / out["manifest_ref"]["path"])
        self.assertEqual(len(manifest["retention_snapshots"]), 7)
        for row in manifest["retention_snapshots"]:
            self.assertTrue(row["present"], f"old slot must be retained as present: {row['slot']}")
            self.assertEqual(row["source_sha256"], old_shas[row["slot"]],
                             f"retained bytes must equal old slot bytes: {row['slot']}")
            copy_abs = root / row["copy_rel"]
            self.assertTrue(copy_abs.is_file())
            self.assertEqual(_sha_file(copy_abs), old_shas[row["slot"]])
            self.assertFalse(row["accepted_bound"])
            self.assertFalse(row["gate_bound"])
        # Adopt: triplet switch, then checked clearing of the exact old slots.
        adopted = high.adopt_revision(root, state_abs, root / rev_rel, decision_path)
        self.assertEqual(adopted.get("status"), "ADOPTED")
        self.assertTrue(adopted.get("guard_released"))
        seven_plan = adopted.get("seven_plan", [])
        self.assertEqual(len(seven_plan), 7)
        for row in seven_plan:
            self.assertEqual(row.get("disposition"), "cleared",
                             f"old present slot must be cleared: {row['slot']}")
            self.assertEqual(row.get("captured_sha"), old_shas[row["slot"]],
                             f"cleared slot must attest captured old bytes: {row['slot']}")
        for rel in sel_runner.DM022_SEVEN_SLOTS:
            self.assertFalse((source_root / rel).exists(), f"old slot not cleared: {rel}")
        state = core.load_json(state_abs)
        self.assertEqual(agent.validate_agent_state(root, cfg, state), [])
        # New independent reasoning regenerates the 7 slots on the revised graph.
        new_input = self._build_selection_input(
            root, chain["issue_id"], expected_ids, "new-v2", "WEEKLY")
        new_result = sel_runner.run(root, state_abs, new_input)
        self.assertEqual(new_result.get("review_readiness"), "READY_FOR_ARCHITECTURE_REVIEW")
        for rel in sel_runner.DM022_SEVEN_SLOTS:
            self.assertTrue((source_root / rel).is_file(), f"regenerated slot missing: {rel}")


    def test_weekly_full_to_architecture_approval(self) -> None:
        """Extend WEEKLY witness: SELECTION_COMPLETE→ARCHITECTURE_ESTABLISHED + synthetic Gate."""
        from scripts import survey_agent_control_v2 as agent
        witness = self._full_route_witness("WEEKLY", "weekly-full-arch-v2")
        root: Path = witness["chain"]["root"]
        cfg: dict = witness["chain"]["cfg"]
        state_abs: Path = witness["state_abs"]
        source_root = self._source_root_of(witness["chain"])
        arch_path = source_root / "architecture-v2.json"
        review_path = source_root / "architecture-review-summary-v2.json"
        attention_path = source_root / "architecture-review-attention-v2.json"
        for p in (arch_path, review_path, attention_path):
            self.assertTrue(p.is_file(), f"regenerated Architecture authority missing: {p}")
        reviews_path = self._stage_reviews_for(
            root, cfg, state_abs,
            {"issue-architecture": arch_path,
             "architecture-review-summary": review_path,
             "architecture-review-attention": attention_path},
            "architecture-weekly-full-arch-v2")
        checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs,
            {"issue-architecture": arch_path,
             "architecture-review-summary": review_path,
             "architecture-review-attention": attention_path},
            reviews_path,
            "Architecture stage reviewed (synthetic independent reasoning).",
            datetime(2026, 10, 28, 2, 0, 0, tzinfo=timezone.utc))
        updated = agent.advance_with_checkpoint(root, cfg, state_abs, checkpoint)
        self.assertEqual(updated["lifecycle_state"], "ARCHITECTURE_ESTABLISHED")
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        # Genuine-type synthetic ArchitectureGate (explicit nongenuine reviewer).
        approved = agent.approve_architecture(
            root, cfg, state_abs,
            "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc),
            "synthetic-full-v2-architecture-gate")
        self.assertEqual(approved["human_gates"]["architecture_review"], "approved")
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        # Adopted PREARCH remains readable after forward progress (no window reimposed).
        rb = high.readback_revision(root, state_abs, root / witness["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")

    def _approve_architecture_for(self, witness: dict, tag: str,
                                  hour: int = 3) -> dict:
        """Advance SELECTION_COMPLETE→ARCHITECTURE_ESTABLISHED + synthetic Gate."""
        from scripts import survey_agent_control_v2 as agent
        root: Path = witness["chain"]["root"]
        cfg: dict = witness["chain"]["cfg"]
        state_abs: Path = witness["state_abs"]
        source_root = self._source_root_of(witness["chain"])
        arch_path = source_root / "architecture-v2.json"
        review_path = source_root / "architecture-review-summary-v2.json"
        attention_path = source_root / "architecture-review-attention-v2.json"
        for p in (arch_path, review_path, attention_path):
            self.assertTrue(p.is_file(), f"regenerated Architecture authority missing: {p}")
        reviews_path = self._stage_reviews_for(
            root, cfg, state_abs,
            {"issue-architecture": arch_path,
             "architecture-review-summary": review_path,
             "architecture-review-attention": attention_path},
            f"architecture-{tag}")
        checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs,
            {"issue-architecture": arch_path,
             "architecture-review-summary": review_path,
             "architecture-review-attention": attention_path},
            reviews_path,
            f"Architecture stage reviewed for {tag} (synthetic independent reasoning).",
            datetime(2026, 10, 28, 2, 0, 0, tzinfo=timezone.utc))
        updated = agent.advance_with_checkpoint(root, cfg, state_abs, checkpoint)
        self.assertEqual(updated["lifecycle_state"], "ARCHITECTURE_ESTABLISHED")
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        approved = agent.approve_architecture(
            root, cfg, state_abs,
            "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            datetime(2026, 10, 28, hour, 0, 0, tzinfo=timezone.utc),
            f"synthetic-full-v2-architecture-gate-{tag}")
        self.assertEqual(approved["human_gates"]["architecture_review"], "approved")
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        rb = high.readback_revision(root, state_abs, root / witness["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        return {"root": root, "cfg": cfg, "state_abs": state_abs,
                "source_root": source_root, "witness": witness}

    def test_thematic_full_to_architecture_approval(self) -> None:
        """THEMATIC: same Architecture stage + synthetic Gate (both-route approval)."""
        witness = self._full_route_witness("THEMATIC", "thematic-full-arch-v2")
        self._approve_architecture_for(witness, "thematic-full-arch-v2")

    def _materialize_canonical_accepted_evidence_tree(self, root: Path, chain: dict,
                                                      state_abs: Path) -> Path:
        """Mirror the revised R4 Evidence bytes into the canonical accepted tree.

        Drafting's frozen raw-authority check (`_historical_raw_authority_hashes`)
        requires `source_root/evidence/v2/accepted/<result_set>/evidence-accepted.json`
        + `results/<filename>` cards with bytes parsed-equal to the package's
        embedded acceptance. This copies the exact revised R4 bytes (no
        re-serialization drift: byte copy); the Matrix file is already the
        canonical regenerated `source_root/candidate-matrix-v2.json`.
        """
        from scripts import survey_agent_control_v2 as agent
        state = core.load_json(state_abs)
        four = agent.resolve_active_research_four_refs(
            root, core.load_json(root / core.DEFAULT_CONFIG), state)
        self.assertEqual(four.get("family"), "PREARCH")
        refs = four["artifact_refs"]
        ev_abs = root / str(refs["evidence-acceptance"]["path"])
        acceptance = core.load_json(ev_abs)
        result_set = acceptance.get("result_set_sha256")
        self.assertTrue(isinstance(result_set, str) and result_set,
                        "revised Evidence acceptance must carry result_set_sha256")
        profile = core.load_json(chain["profile_path"])
        source_root = root / profile["paths"]["source_root"]
        dest_dir = source_root / "evidence" / "v2" / "accepted" / result_set
        dest_dir.mkdir(parents=True, exist_ok=True)
        (dest_dir / "evidence-accepted.json").write_bytes(ev_abs.read_bytes())
        (dest_dir / "results").mkdir(parents=True, exist_ok=True)
        for row in acceptance.get("results", []):
            filename = row.get("filename")
            self.assertTrue(isinstance(filename, str) and filename)
            src_card = ev_abs.parent / "results" / filename
            self.assertTrue(src_card.is_file(), f"R4 result card missing: {src_card}")
            (dest_dir / "results" / filename).write_bytes(src_card.read_bytes())
        return dest_dir

    def _build_drafting_input(self, root: Path, chain: dict, tag: str) -> Path:
        """Build independent Drafting semantic input from the real Architecture."""
        source_root = self._source_root_of(chain)
        arch = core.load_json(source_root / "architecture-v2.json")
        cfg = core.load_json(root / "config/survey-production-v2.json")
        profile = core.load_json(chain["profile_path"])
        research_reqs = cfg["research_profiles"][profile["research_profile"]]["synthesis_payload_required"]
        publication_reqs = cfg["publication_profiles"][profile["publication_profile"]]["synthesis_payload_required"]
        packages = []
        for plan_row in sorted(arch["packages"], key=lambda r: (r["drafting_order"], r["package_id"])):
            pid = plan_row["package_id"]
            primaries = list(plan_row.get("primary_candidate_ids", []))
            # Resolve one Discovery ID per package from the Matrix for deck refs.
            matrix = core.load_json(source_root / "candidate-matrix-v2.json")
            cand_to_dids = {row["candidate_id"]: list(row["discovery_ids"]) for row in matrix["rows"]}
            deck_dids: list[str] = []
            for cid in primaries:
                for did in cand_to_dids.get(cid, []):
                    if did not in deck_dids:
                        deck_dids.append(did)
            packages.append({
                "package_id": pid,
                "headline": f"Synthetic headline for {pid} ({tag}): revised MATERIAL finding carried",
                "deck": f"Synthetic deck for {pid} ({tag}): independent reasoning on the revised graph.",
                "deck_discovery_ids": deck_dids[:1],
                "blocks": [{
                    "block_id": f"{pid}-body",
                    "block_type": "PARAGRAPH",
                    "text": f"Synthetic body for {pid} ({tag}): the revised MATERIAL claim is preserved; no HOLD promotion, no fabricated fulfilment.",
                    "ref_mode": "NONE",
                    "discovery_ids": [],
                }],
            })
        doc = {
            "schema_version": "2.0-rc1",
            "issue_id": chain["issue_id"],
            "draft_version": f"draft-{tag}",
            "runner": {"provider": "SYNTHETIC_FIXTURE_PROVIDER",
                       "model": "SYNTHETIC_FIXTURE_MODEL_DM022_FULL_V2",
                       "invocation": f"SYNTHETIC_DRAFTING_INPUT_{tag}",
                       "generated_at": "2026-10-28T00:00:00Z",
                       "run_reference": None},
            "packages": packages,
            "synthesis": {
                "profile_payload": {k: f"Synthetic {k} for {tag}" for k in research_reqs},
                "publication_payload": {k: f"Synthetic {k} for {tag}" for k in publication_reqs},
            },
        }
        input_path = root / f"drafting-input-{tag}.json"
        _write(input_path, doc)
        return input_path

    def test_weekly_draft_synthesis_reader(self) -> None:
        """WEEKLY: ordinary Drafting synthesis runner on the revised graph + reader."""
        from scripts import survey_agent_control_v2 as agent
        witness = self._full_route_witness("WEEKLY", "weekly-full-draft-v2")
        approved = self._approve_architecture_for(witness, "weekly-full-draft-v2", hour=3)
        root: Path = approved["root"]
        state_abs: Path = approved["state_abs"]
        # Canonical accepted-Evidence tree must mirror the revised R4 bytes
        # before the drafting runner's frozen raw-authority check.
        self._materialize_canonical_accepted_evidence_tree(
            root, witness["chain"], state_abs)
        input_path = self._build_drafting_input(root, witness["chain"], "weekly-full-draft-v2")
        proc = subprocess.run(
            [sys.executable, "-m", "scripts.run_drafting_synthesis_v2_interactive",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--input", str(input_path.relative_to(root))],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, 0,
                         f"drafting runner must succeed: stdout={proc.stdout[-2000:]} stderr={proc.stderr[-2000:]}")
        source_root = approved["source_root"]
        for rel in ("draft/v2/profile-synthesis-input.json",
                    "draft/v2/profile-synthesis-result.json",
                    "draft/v2/interactive-drafting-synthesis-input.json"):
            self.assertTrue((source_root / rel).is_file(), f"draft synthesis output missing: {rel}")
        # Stage advance ARCHITECTURE_ESTABLISHED→DRAFT_COMPLETE via real checkpoint.
        # The checkpoint carries the draft authorities the stage validator
        # requires: synthesis-input/synthesis-result + paired
        # draft-package:<id>/draft-result:<id>.
        draft_pairs = sorted((source_root / "draft/v2/packages").glob("*/draft-package.json"))
        self.assertTrue(draft_pairs, "draft packages must exist")
        draft_artifacts: dict[str, Path] = {
            "synthesis-input": source_root / "draft/v2/profile-synthesis-input.json",
            "synthesis-result": source_root / "draft/v2/profile-synthesis-result.json",
        }
        for package_path in draft_pairs:
            pid = package_path.parent.name
            draft_artifacts[f"draft-package:{pid}"] = package_path
            result_path = package_path.parent / "draft-result.json"
            self.assertTrue(result_path.is_file(), f"draft result missing: {pid}")
            draft_artifacts[f"draft-result:{pid}"] = result_path
        cfg: dict = approved["cfg"]
        reviews_path = self._stage_reviews_for(
            root, cfg, state_abs, draft_artifacts, "draft-weekly-full-draft-v2")
        checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs, draft_artifacts, reviews_path,
            "Drafting synthesis reviewed (synthetic independent reasoning).",
            datetime(2026, 10, 28, 4, 0, 0, tzinfo=timezone.utc))
        updated = agent.advance_with_checkpoint(root, cfg, state_abs, checkpoint)
        self.assertEqual(updated["lifecycle_state"], "DRAFT_COMPLETE")
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])

    def _build_weekly_derivation_input(self, root: Path, chain: dict,
                                         arch: dict, tag: str) -> Path:
        """Independent reader-facing authorship input bound to approved synthesis."""
        source_root = self._source_root_of(chain)
        synthesis = core.load_json(
            source_root / "draft/v2/profile-synthesis-result.json")
        current = synthesis["profile_payload"]["current_interpretation"]
        heading = arch["publication_extensions"]["closing_summary"]["heading"]
        doc = {
            "schema_version": "2.0-rc1",
            "issue_id": chain["issue_id"],
            "runner": "WEEKLY_MAGAZINE",
            "cover": {
                "headline": f"Synthetic cover headline ({tag})",
                "deck": f"Synthetic cover deck ({tag}): revised MATERIAL finding carried.",
                "anchors": [f"synthetic-anchor-{tag}"],
            },
            "frontmatter": {
                "heading": f"Synthetic frontmatter ({tag})",
                "lede": f"Synthetic lede ({tag}): independent reasoning on the revised graph.",
                "scope_notes": [f"Synthetic scope note ({tag})"],
            },
            "final_summary": {
                "heading": heading,
                "paragraphs": [
                    current,
                    f"Synthetic supporting paragraph one ({tag}).",
                    f"Synthetic supporting paragraph two ({tag}).",
                ],
            },
        }
        input_path = root / f"weekly-derivation-input-{tag}.json"
        _write(input_path, doc)
        return input_path

    def _write_surface_semantic_review(self, root: Path, surface_path: Path,
                                       tag: str, issue_id: str | None = None,
                                       publication_profile: str = "WEEKLY_MAGAZINE") -> Path:
        """Explicit synthetic (nongenuine) pre-TeX semantic review binding the surface."""
        profile_rel = str(surface_path.relative_to(root))
        if issue_id is None:
            issue_id = core.load_json(surface_path)["issue_id"]
        base = {
            "schema_version": "2.0-rc1",
            "issue_id": issue_id,
            "publication_profile": publication_profile,
            "review_kind": "SEMANTIC_EDITORIAL",
            "reviewed_surface": {"path": profile_rel,
                                 "sha256": _sha_file(surface_path)},
            "checks": [{
                "check_id": "READER_PIPELINE_INDEPENDENCE",
                "status": "PASS",
                "detail": f"Synthetic fixture review ({tag}): prose is independently "
                          "understandable without internal pipeline knowledge. "
                          "EXPLICITLY NONGENUINE fixture judgment, never a genuine approval.",
                "evidence_locations": ["reader-surface-input-v2.json:cover"],
            }],
            "decision": "PASS",
            "reviewed_by": "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            "reviewed_at": "2026-10-28T06:00:00Z",
            "status": "PASSED",
            "findings": [],
            "summary": f"Synthetic pre-TeX semantic review ({tag}); explicitly nongenuine",
        }
        base["review_sha256"] = core.sha256_object(base)
        out = surface_path.parent / "reader-surface-semantic-review-v2.json"
        _write(out, base)
        return out

    def _author_inspect_pdf(self, root: Path, pdf_path: Path,
                              tag: str, out_dir: Path | None = None) -> dict:
        """Author-side PDF inspection loop (NOT independent visual review).

        Extracts per-page text with pypdf, records page count, per-page char
        counts and text digests plus a head excerpt. Explicitly labeled AUTHOR
        inspection; never a genuine approval and never a substitute for the
        independent all-page visual inspection (PDF artifacts are retained for
        that later pass).
        """
        from pypdf import PdfReader
        reader = PdfReader(str(pdf_path))
        pages = []
        for index, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            pages.append({"page": index + 1, "chars": len(text),
                          "text_sha256": hashlib.sha256(
                              text.encode("utf-8")).hexdigest(),
                          "head": text[:200]})
        record = {
            "schema_version": "2.0-rc1",
            "inspector": "AUTHOR_GENERAL_FULL_V2",
            "independent_visual": False,
            "pdf": {"path": str(pdf_path.relative_to(root)),
                    "sha256": _sha_file(pdf_path),
                    "byte_count": pdf_path.stat().st_size},
            "page_count": len(pages),
            "pages": pages,
            "summary": (f"Author inspection ({tag}): {len(pages)} pages, "
                        "explicitly not independent visual review."),
        }
        out = (out_dir if out_dir is not None else pdf_path.parent) / f"author-pdf-inspection-{tag}.json"
        _write(out, record)
        self.assertGreaterEqual(len(pages), 1)
        return record

    def _build_real_pdf_disposable(self, root: Path, survey_root: Path,
                                     tag: str,
                                     source_root: Path | None = None) -> dict:
        """REAL lualatex+biber PDF in an isolated disposable dir, then exact transfer.

        Copies the complete build inputs (main.tex, references.bib,
        jgaisurvey.sty) with digest snapshot, builds with the existing TinyTeX
        toolchain (no install/network), records every subprocess pid/exit/log
        tail, and transfers the exact PDF bytes to the canonical survey root.
        """
        import shutil as _shutil
        tex_bin = Path("/home/eariver/.TinyTeX/bin/x86_64-linux")
        for exe in ("lualatex", "biber"):
            self.assertTrue((tex_bin / exe).is_file(), f"TinyTeX {exe} missing")
        build_dir = Path(tempfile.mkdtemp(prefix=f"dm022-realpdf-{tag}-"))
        self.addCleanup(lambda: _shutil.rmtree(build_dir, ignore_errors=True))
        inputs = {}
        for name in ("main.tex", "references.bib", "jgaisurvey.sty"):
            src = survey_root / name
            self.assertTrue(src.is_file(), f"rendered build input missing: {name}")
            data = src.read_bytes()
            (build_dir / name).write_bytes(data)
            inputs[name] = {"sha256": hashlib.sha256(data).hexdigest(),
                            "byte_count": len(data)}
        env = {**os.environ, "PATH": f"{tex_bin}{os.pathsep}{os.environ.get('PATH', '')}",
               "TERM": "dumb"}
        log: list[str] = []
        full_log_paths: list[str] = []
        steps = [
            ["lualatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
            ["biber", "main"],
            ["lualatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
            ["lualatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
        ]
        tex_log_base = (source_root if source_root is not None
                          else survey_root.parent)
        tex_log_dir = tex_log_base / "publication" / "v2" / "tex-build-logs" / tag
        tex_log_dir.mkdir(parents=True, exist_ok=True)
        for index, argv in enumerate(steps):
            proc = subprocess.Popen(
                [str(tex_bin / argv[0])] + argv[1:], cwd=str(build_dir),
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, env=env)
            pid = proc.pid
            self.assertIsInstance(pid, int)
            try:
                out, _ = proc.communicate(timeout=600)
            except subprocess.TimeoutExpired:
                proc.kill()
                out, _ = proc.communicate()
                self.fail(f"TeX step timed out (pid {pid}): {' '.join(argv)}")
            step_log_path = tex_log_dir / f"{index:02d}-{argv[0]}-pid{pid}.log"
            step_log_path.write_text(
                f"cmd: {' '.join([str(tex_bin / argv[0])] + argv[1:])}\n"
                f"cwd: {build_dir} (isolated disposable; inputs byte-copied, SHAs in manifest)\n"
                f"pid: {pid}\nexit: {proc.returncode}\n--- full stdout+stderr ---\n{out}",
                encoding="utf-8")
            full_log_paths.append(str(step_log_path.relative_to(root)))
            log.append(f"pid={pid} exit={proc.returncode} cmd={' '.join(argv)} "
                       f"fulllog={step_log_path.relative_to(root)}\n"
                       f"tail={out[-1500:]}")
            self.assertEqual(proc.returncode, 0,
                             f"REAL TeX build step failed ({tag}): {' '.join(argv)}\n"
                             f"{out[-3000:]}")
        pdf_bytes = (build_dir / "main.pdf").read_bytes()
        self.assertTrue(pdf_bytes.startswith(b"%PDF"), "built artifact is not a PDF")
        from pypdf import PdfReader
        pages = len(PdfReader(build_dir / "main.pdf").pages)
        self.assertGreaterEqual(pages, 1)
        target = survey_root / "main.pdf"
        self.assertFalse(target.exists(), "refusing to overwrite existing canonical PDF")
        target.write_bytes(pdf_bytes)
        return {"pdf_sha256": hashlib.sha256(pdf_bytes).hexdigest(),
                "byte_count": len(pdf_bytes), "page_count": pages,
                "inputs": inputs, "build_log": log,
                "full_log_paths": full_log_paths,
                "build_dir_inputs_sha256": hashlib.sha256(
                    json.dumps(inputs, sort_keys=True).encode()).hexdigest()}

    def _retain_publication_artifacts(self, root: Path, survey_root: Path,
                                      source_root: Path, tag: str) -> Path:
        """Retain the real PDF + full build logs + admission JSONs for later inspection.

        Copies into the witness packet under a run-unique UTC directory (never
        overwrites prior runs). Independent all-page visual inspection happens
        later on exactly these bytes; the author inspect loop above is not it.
        Best-effort: if the packet tree is unreachable from this source copy,
        the test still passes (fixture evidence remains until cleanup).
        """
        packet_base: Path | None = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            candidate = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if candidate.is_dir():
                packet_base = candidate / "full-lifecycle-v2-retained"
                break
        if packet_base is None:
            return Path(".")
        run_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        dest = packet_base / f"{tag}-{run_stamp}"
        self.assertFalse(dest.exists(), f"retain dir must be run-unique, refusing overwrite: {dest}")
        dest.mkdir(parents=True)
        retained: dict[str, str] = {}
        for rel in ("main.pdf", "main.tex", "references.bib", "jgaisurvey.sty"):
            src = survey_root / rel
            if src.is_file():
                data = src.read_bytes()
                (dest / rel).write_bytes(data)
                retained[rel] = hashlib.sha256(data).hexdigest()
        pub = source_root / "publication" / "v2"
        for rel in ("reader-manuscript-v2.json", "validated-source-manifest.json",
                    "quality-regression-bundle-v2.json",
                    "semantic-editorial-review-v2.json", "visual-review-v2.json",
                    "reader-surface-gate-v2.json", "reader-surface-input-v2.json",
                    "reader-surface-semantic-review-v2.json",
                    "publication-candidate-v2.json",
                    f"author-pdf-inspection-{tag}.json"):
            src = pub / rel
            if src.is_file():
                (dest / rel.replace("/", "__")).write_bytes(src.read_bytes())
        logs_src = pub / "tex-build-logs" / tag
        if logs_src.is_dir():
            (dest / "tex-build-logs").mkdir()
            for log_file in sorted(logs_src.iterdir()):
                (dest / "tex-build-logs" / log_file.name).write_bytes(log_file.read_bytes())
        _write(dest / "retained-manifest.json", {
            "tag": tag, "run_stamp": run_stamp,
            "pdf_sha256": retained.get("main.pdf"),
            "files": sorted(p.name for p in dest.rglob("*") if p.is_file()),
        })
        return dest

    def _weekly_to_validated_draft(self, tag: str) -> dict:
        """WEEKLY: DRAFT_COMPLETE → derivation → REAL PDF → strict admission.

        Derivation input (new independent authorship) → surface-only
        materialization → explicit synthetic surface review → full render
        (main.tex/bib/sty/receipt) → REAL lualatex+biber PDF in an isolated
        disposable dir with exact transfer → manuscript manifest → deterministic
        QA bundle → semantic/visual reviews → reader-surface gate → stage
        checkpoint → VALIDATED_DRAFT. Reviews are explicit synthetic nongenuine.
        """
        from scripts import survey_agent_control_v2 as agent
        from scripts import survey_reader_publication_v2 as reader
        from scripts import survey_publication_v2 as publication
        from scripts import survey_quality_v2 as quality
        witness = self._full_route_witness("WEEKLY", tag)
        approved = self._approve_architecture_for(witness, tag, hour=3)
        root: Path = approved["root"]
        cfg: dict = approved["cfg"]
        state_abs: Path = approved["state_abs"]
        chain = witness["chain"]
        self._materialize_canonical_accepted_evidence_tree(root, chain, state_abs)
        input_path = self._build_drafting_input(root, chain, tag)
        proc = subprocess.run(
            [sys.executable, "-m", "scripts.run_drafting_synthesis_v2_interactive",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--input", str(input_path.relative_to(root))],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, 0, f"drafting must succeed: {proc.stderr[-2000:]}")
        source_root = approved["source_root"]
        profile = core.load_json(chain["profile_path"])
        survey_root = root / profile["paths"]["survey_root"]
        draft_pairs = sorted((source_root / "draft/v2/packages").glob("*/draft-package.json"))
        draft_artifacts: dict[str, Path] = {
            "synthesis-input": source_root / "draft/v2/profile-synthesis-input.json",
            "synthesis-result": source_root / "draft/v2/profile-synthesis-result.json",
        }
        for package_path in draft_pairs:
            pid = package_path.parent.name
            draft_artifacts[f"draft-package:{pid}"] = package_path
            draft_artifacts[f"draft-result:{pid}"] = package_path.parent / "draft-result.json"
        reviews_path = self._stage_reviews_for(
            root, cfg, state_abs, draft_artifacts, "draft-weekly-full-pub-v2")
        checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs, draft_artifacts, reviews_path,
            "Drafting synthesis reviewed (synthetic independent reasoning).",
            datetime(2026, 10, 28, 4, 0, 0, tzinfo=timezone.utc))
        updated = agent.advance_with_checkpoint(root, cfg, state_abs, checkpoint)
        self.assertEqual(updated["lifecycle_state"], "DRAFT_COMPLETE")
        # Reader-facing authorship input bound to the approved synthesis.
        arch = core.load_json(source_root / "architecture-v2.json")
        deriv_input = self._build_weekly_derivation_input(root, chain, arch, tag)
        # Surface-only materialization, then the explicit synthetic review.
        from scripts import survey_weekly_semantic_publication_v2 as weekly_pub
        r1 = subprocess.run(
            [sys.executable, "-m", "scripts.survey_weekly_semantic_publication_v2",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--input", str(deriv_input.relative_to(root)),
             "--materialize-surface-only"],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=300)
        self.assertEqual(r1.returncode, 0, f"surface materialization must succeed: {r1.stderr[-2000:]}")
        surface_path = source_root / "publication/v2/reader-surface-input-v2.json"
        self.assertTrue(surface_path.is_file())
        surface_review = self._write_surface_semantic_review(
            root, surface_path, tag, chain["issue_id"], "WEEKLY_MAGAZINE")
        r2 = subprocess.run(
            [sys.executable, "-m", "scripts.survey_weekly_semantic_publication_v2",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--input", str(deriv_input.relative_to(root)),
             "--semantic-review", str(surface_review.relative_to(root))],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=300)
        self.assertEqual(r2.returncode, 0, f"semantic render must succeed: {r2.stderr[-3000:]}")
        self.assertTrue((survey_root / "main.tex").is_file())
        # REAL PDF via isolated disposable TinyTeX build + exact transfer.
        pdf_info = self._build_real_pdf_disposable(root, survey_root, tag, source_root)
        author_inspection = self._author_inspect_pdf(
            root, survey_root / "main.pdf", tag,
            source_root / "publication" / "v2")
        self.assertEqual(author_inspection["page_count"], pdf_info["page_count"])
        # Manuscript manifest over the real rendered source.
        issue_id = chain["issue_id"]
        manuscript_path = source_root / "publication/v2/reader-manuscript-v2.json"
        reader.build_manuscript_manifest(
            root, issue_id, chain["profile_path"],
            source_root / "architecture-v2.json",
            root / core.load_json(state_abs)["human_gate_provenance"]["architecture_review"]["path"],
            survey_root / "main.tex",
            [{"role": "BIBLIOGRAPHY",
              "path": str((survey_root / "references.bib").relative_to(root))},
             {"role": "STYLE",
              "path": str((survey_root / "jgaisurvey.sty").relative_to(root))}],
            [],
            [{"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
              "reader_locations": ["main.tex"], "detail": "synthetic requirement"},
             {"requirement_id": "WEEKLY_COMMUNITY_MOVEMENT", "status": "FULFILLED",
              "reader_locations": ["main.tex"], "detail": "synthetic requirement"}],
            "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            datetime(2026, 10, 28, 7, 0, 0, tzinfo=timezone.utc),
            manuscript_path)
        # Deterministic QA bundle over the exact real source/PDF pair.
        det_dir = source_root / "publication/v2/deterministic"
        det_dir.mkdir(parents=True, exist_ok=True)
        det_results = {}
        for check_id in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT",
                         "SUBJECT_ENTITY_PROPERTY_BINDING"):
            p = det_dir / f"{check_id.lower()}.json"
            _write(p, {"check_id": check_id, "status": "PASS"})
            det_results[check_id] = {"path": str(p.relative_to(root)),
                                     "sha256": _sha_file(p)}
        det_checks = [{"check_id": cid, "kind": "DETERMINISTIC", "status": "PASS",
                       "executor": "SYNTHETIC_FIXTURE_GENERAL_FULL_V2",
                       "evidence": f"synthetic deterministic check {cid}",
                       "recorded_at": "2026-10-28T07:00:00Z",
                       "result": det_results[cid]}
                      for cid in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT",
                                  "SUBJECT_ENTITY_PROPERTY_BINDING")]
        bundle_path = source_root / "publication/v2/quality-regression-bundle-v2.json"
        quality.build_bundle(
            root, issue_id, survey_root / "main.tex", survey_root / "main.pdf",
            det_checks, bundle_path, production_profile_path=chain["profile_path"])
        # Explicit synthetic semantic + visual reviews (never genuine).
        expected_sem = sorted(
            [c for c, k in quality.expected_checks(cfg, "WEEKLY", "WEEKLY_MAGAZINE").items()
             if k == "AGENT_SEMANTIC"]
            + ["PUBLICATION_BOUNDARY", "ARCHITECTURE_CONTENT_FIDELITY",
               "FINAL_SYNTHESIS_QUALITY", "WEEKLY_COMMUNITY_MOVEMENT"])
        expected_vis = sorted(
            [c for c, k in quality.expected_checks(cfg, "WEEKLY", "WEEKLY_MAGAZINE").items()
             if k == "AGENT_VISUAL"] + ["EXACT_PDF_VISUAL_REVIEW"])
        sem_path = source_root / "publication/v2/semantic-editorial-review-v2.json"
        reader.build_review_record(
            root, manuscript_path, survey_root / "main.pdf", pdf_info["page_count"],
            "SEMANTIC_EDITORIAL",
            [{"check_id": cid, "status": "PASS",
              "detail": f"synthetic explicitly-nongenuine {cid}",
              "evidence_locations": ["main.tex"]} for cid in expected_sem],
            "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            datetime(2026, 10, 28, 7, 30, 0, tzinfo=timezone.utc), sem_path)
        vis_path = source_root / "publication/v2/visual-review-v2.json"
        reader.build_review_record(
            root, manuscript_path, survey_root / "main.pdf", pdf_info["page_count"],
            "VISUAL",
            [{"check_id": cid, "status": "PASS",
              "detail": f"synthetic explicitly-nongenuine {cid}",
              "evidence_locations": ["main.pdf"]} for cid in expected_vis],
            "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            datetime(2026, 10, 28, 7, 45, 0, tzinfo=timezone.utc), vis_path)
        gate_path = source_root / "publication/v2/reader-surface-gate-v2.json"
        reader.build_reader_surface_gate(
            root, manuscript_path, surface_review, output_path=gate_path,
            evaluated_by="SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            recorded_at=datetime(2026, 10, 28, 8, 0, 0, tzinfo=timezone.utc))
        # Strict admission checkpoint DRAFT_COMPLETE → VALIDATED_DRAFT.
        validation_artifacts = {
            "reader-manuscript": manuscript_path,
            "validated-source": survey_root / "main.tex",
            "publication-pdf": survey_root / "main.pdf",
            "quality-regression-bundle": bundle_path,
            "semantic-review": sem_path,
            "visual-review": vis_path,
            "reader-surface-gate": gate_path,
        }
        for name, p in validation_artifacts.items():
            self.assertTrue(p.is_file(), f"validation artifact missing: {name}")
        pub_reviews = self._stage_reviews_for(
            root, cfg, state_abs, validation_artifacts, "validation-weekly-full-pub-v2")
        pub_checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs, validation_artifacts, pub_reviews,
            "Reader publication validated (synthetic independent reasoning).",
            datetime(2026, 10, 28, 9, 0, 0, tzinfo=timezone.utc))
        pub_updated = agent.advance_with_checkpoint(root, cfg, state_abs, pub_checkpoint)
        self.assertEqual(pub_updated["lifecycle_state"], "VALIDATED_DRAFT")
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        rb = high.readback_revision(root, state_abs, root / witness["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        self._retain_publication_artifacts(root, survey_root, source_root, tag)
        return {"root": root, "cfg": cfg, "state_abs": state_abs, "chain": chain,
                "witness": witness, "source_root": source_root,
                "survey_root": survey_root, "manuscript_path": manuscript_path,
                "bundle_path": bundle_path, "sem_path": sem_path,
                "vis_path": vis_path, "gate_path": gate_path,
                "pdf_info": pdf_info}

    def test_weekly_publication_real_pdf_to_validated_draft(self) -> None:
        """WEEKLY: DRAFT_COMPLETE → derivation → REAL PDF → strict admission."""
        validated = self._weekly_to_validated_draft("weekly-full-pub-v2")
        self.assertEqual(
            core.load_json(validated["state_abs"])["lifecycle_state"], "VALIDATED_DRAFT")
        self.assertTrue(validated["pdf_info"]["page_count"] >= 1)

    def test_weekly_candidate_to_released(self) -> None:
        """WEEKLY: VALIDATED_DRAFT → Candidate → Preview → Freeze → Release.

        Publication candidate from the exact reviewed bytes, Preview approval
        (explicit synthetic nongenuine), freeze pair, merge verification and
        release record through the ordinary public stage APIs.
        """
        from scripts import survey_agent_control_v2 as agent
        from scripts import survey_publication_v2 as publication
        validated = self._weekly_to_validated_draft("weekly-full-rel-v2")
        root: Path = validated["root"]
        cfg: dict = validated["cfg"]
        state_abs: Path = validated["state_abs"]
        chain = validated["chain"]
        source_root: Path = validated["source_root"]
        survey_root: Path = validated["survey_root"]
        profile = core.load_json(chain["profile_path"])
        # Publication candidate from exact reviewed manuscript/source/PDF/QA.
        candidate_path = source_root / "publication/v2/publication-candidate-v2.json"
        publication.build_candidate(
            root, chain["issue_id"], profile["publication_profile"],
            validated["manuscript_path"], survey_root / "main.tex",
            survey_root / "main.pdf", validated["pdf_info"]["page_count"],
            validated["bundle_path"], validated["sem_path"], validated["vis_path"],
            candidate_path, state_path=state_abs)
        cand_reviews = self._stage_reviews_for(
            root, cfg, state_abs,
            {"publication-candidate": candidate_path}, "candidate-weekly-full-rel-v2")
        cand_checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs, {"publication-candidate": candidate_path},
            cand_reviews, "Publication candidate staged (synthetic independent reasoning).",
            datetime(2026, 10, 28, 10, 0, 0, tzinfo=timezone.utc))
        cand_updated = agent.advance_with_checkpoint(root, cfg, state_abs, cand_checkpoint)
        self.assertEqual(cand_updated["lifecycle_state"], "RELEASE_CANDIDATE")
        # Preview approval (explicit synthetic nongenuine, never genuine).
        preview_approval_path = (
            source_root / cfg["state_authority"]["publication_preview_approval_path"])
        agent.approve_publication_preview(
            root, cfg, state_abs, "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            datetime(2026, 10, 28, 11, 0, 0, tzinfo=timezone.utc),
            "synthetic-full-v2-publication-preview")
        state = core.load_json(state_abs)
        self.assertEqual(state["human_gates"]["publication_preview"], "approved")
        # Freeze pair from the approved candidate.
        freeze_path = source_root / "publication/v2/freeze-record-v2.json"
        manifest_path = source_root / "publication/v2/release-manifest-v2.json"
        publication.build_freeze(
            root, candidate_path, preview_approval_path,
            datetime(2026, 10, 28, 12, 0, 0, tzinfo=timezone.utc),
            freeze_path, manifest_path)
        freeze_reviews = self._stage_reviews_for(
            root, cfg, state_abs,
            {"freeze-record": freeze_path, "release-manifest": manifest_path,
             "visual-review-record": validated["vis_path"]},
            "freeze-weekly-full-rel-v2")
        freeze_checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs,
            {"freeze-record": freeze_path, "release-manifest": manifest_path,
             "visual-review-record": validated["vis_path"]},
            freeze_reviews, "Freeze staged (synthetic independent reasoning).",
            datetime(2026, 10, 28, 13, 0, 0, tzinfo=timezone.utc))
        freeze_updated = agent.advance_with_checkpoint(root, cfg, state_abs, freeze_checkpoint)
        self.assertEqual(freeze_updated["lifecycle_state"], "FROZEN")
        # Release: merge verification + release record through public APIs,
        # then the ordinary release-checkpoint CLI to RELEASED.
        merge_path = source_root / "publication/v2/merge-verification-v2.json"
        release_path = source_root / "publication/v2/release-record-v2.json"
        fixture_head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=str(root),
            capture_output=True, text=True, check=True).stdout.strip()
        publication.build_merge_verification(
            root, manifest_path, fixture_head,
            datetime(2026, 10, 28, 14, 0, 0, tzinfo=timezone.utc), merge_path)
        publication.build_release_record(
            root, manifest_path, merge_path,
            datetime(2026, 10, 28, 15, 0, 0, tzinfo=timezone.utc),
            "synthetic-full-v2-release", release_path)
        rel_proc = subprocess.Popen(
            [sys.executable, "-m", "scripts.survey_release_checkpoint_v2",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--merge-verification", str(merge_path.relative_to(root)),
             "--release-record", str(release_path.relative_to(root))],
            cwd=str(REPO_ROOT), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True)
        rel_pid = rel_proc.pid
        self.assertIsInstance(rel_pid, int)
        try:
            rel_out, rel_err = rel_proc.communicate(timeout=300)
        except subprocess.TimeoutExpired:
            rel_proc.kill()
            rel_out, rel_err = rel_proc.communicate()
            self.fail(f"release-checkpoint CLI timed out (pid {rel_pid})")
        self.assertEqual(rel_proc.returncode, 0,
                         f"release-checkpoint CLI must succeed (pid {rel_pid}): {rel_err[-2000:]}")
        self.assertEqual(core.load_json(state_abs)["lifecycle_state"], "RELEASED")
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        rb = high.readback_revision(root, state_abs, root / validated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")

    def test_thematic_draft_synthesis_reader(self) -> None:
        """THEMATIC: ordinary Drafting synthesis runner on the revised graph."""
        from scripts import survey_agent_control_v2 as agent
        witness = self._full_route_witness("THEMATIC", "thematic-full-draft-v2",
                                           discovery_id="ln-D001")
        approved = self._approve_architecture_for(witness, "thematic-full-draft-v2", hour=3)
        root: Path = approved["root"]
        state_abs: Path = approved["state_abs"]
        self._materialize_canonical_accepted_evidence_tree(
            root, witness["chain"], state_abs)
        input_path = self._build_drafting_input(root, witness["chain"], "thematic-full-draft-v2")
        proc = subprocess.run(
            [sys.executable, "-m", "scripts.run_drafting_synthesis_v2_interactive",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--input", str(input_path.relative_to(root))],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, 0,
                         f"thematic drafting runner must succeed: stdout={proc.stdout[-2000:]} stderr={proc.stderr[-2000:]}")
        source_root = approved["source_root"]
        draft_pairs = sorted((source_root / "draft/v2/packages").glob("*/draft-package.json"))
        self.assertTrue(draft_pairs, "thematic draft packages must exist")
        draft_artifacts: dict[str, Path] = {
            "synthesis-input": source_root / "draft/v2/profile-synthesis-input.json",
            "synthesis-result": source_root / "draft/v2/profile-synthesis-result.json",
        }
        for package_path in draft_pairs:
            pid = package_path.parent.name
            draft_artifacts[f"draft-package:{pid}"] = package_path
            draft_artifacts[f"draft-result:{pid}"] = package_path.parent / "draft-result.json"
        cfg: dict = approved["cfg"]
        reviews_path = self._stage_reviews_for(
            root, cfg, state_abs, draft_artifacts, "draft-thematic-full-draft-v2")
        checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs, draft_artifacts, reviews_path,
            "Thematic drafting synthesis reviewed (synthetic independent reasoning).",
            datetime(2026, 10, 28, 4, 0, 0, tzinfo=timezone.utc))
        updated = agent.advance_with_checkpoint(root, cfg, state_abs, checkpoint)
        self.assertEqual(updated["lifecycle_state"], "DRAFT_COMPLETE")
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        rb = high.readback_revision(root, state_abs, root / witness["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")

    def _write_longform_directive(self, root: Path, chain: dict, tag: str) -> Path:
        """Synthetic Architecture-review post-architecture directive (fixture input)."""
        source_root = self._source_root_of(chain)
        directive_path = source_root / "editorial" / "post-architecture-directives-v2.json"
        directive_path.parent.mkdir(parents=True, exist_ok=True)
        _write(directive_path, {
            "schema_version": "2.0-rc1",
            "issue_id": chain["issue_id"],
            "review_reference": f"synthetic-full-v2-architecture-gate-{tag}",
            "requirements": [{
                "kind": "FINAL_ISSUE_SUMMARY",
                "required": True,
                "placement": "END_OF_PUBLICATION_BEFORE_REFERENCES_OR_END_MATTER",
                "detail": f"Synthetic directive ({tag}): close with the approved final synthesis.",
            }],
        })
        return directive_path

    def _write_interactive_evidence_for_longform(self, root: Path, chain: dict,
                                                state_abs: Path, tag: str) -> Path:
        """Materialize the interactive-evidence input beside the revised R4 acceptance.

        The LONGFORM renderer reads `interactive-evidence.json` next to the active
        evidence acceptance for cited records (entity/sources/materiality/status).
        Contents mirror the revised accepted graph exactly (same IDs, verdicts,
        entity/sources bytes from the accepted cards); synthetic fixture input,
        explicitly not a genuine assessment.
        """
        from scripts import survey_agent_control_v2 as agent
        state = core.load_json(state_abs)
        four = agent.resolve_active_research_four_refs(
            root, core.load_json(root / core.DEFAULT_CONFIG), state)
        self.assertEqual(four.get("family"), "PREARCH")
        ev_abs = root / str(four["artifact_refs"]["evidence-acceptance"]["path"])
        acceptance = core.load_json(ev_abs)
        card_by_task: dict[str, dict] = {}
        for row in acceptance.get("results", []):
            card_path = ev_abs.parent / "results" / row["filename"]
            card_by_task[row["evidence_task_id"]] = core.load_json(card_path)
        task_by_did: dict[str, dict] = {}
        for row in acceptance.get("results", []):
            for did in row.get("discovery_ids", []):
                task_by_did[did] = row
        records = []
        for did in sorted(task_by_did):
            row = task_by_did[did]
            card = card_by_task[row["evidence_task_id"]]
            entity = (card.get("entities") or [{}])[0]
            records.append({
                "discovery_id": did,
                "status": row.get("status", "VERIFIED"),
                "materiality": "MATERIAL",
                "entity": {
                    "canonical_name": entity.get("canonical_name") or "Synthetic verified model",
                    "canonical_url": entity.get("canonical_url"),
                },
                "sources": card.get("sources", []),
            })
            self.assertTrue(records[-1]["entity"]["canonical_url"],
                            f"chain card must carry canonical_url: {did}")
            self.assertTrue(records[-1]["sources"], f"chain card must carry sources: {did}")
        out = ev_abs.parent / "interactive-evidence.json"
        _write(out, {
            "schema_version": "2.0-rc1",
            "issue_id": chain["issue_id"],
            "runner": {"provider": "SYNTHETIC_FIXTURE_PROVIDER",
                       "model": "SYNTHETIC_FIXTURE_MODEL_DM022_FULL_V2",
                       "invocation": f"SYNTHETIC_INTERACTIVE_EVIDENCE_{tag}",
                       "generated_at": "2026-10-28T00:00:00Z"},
            "records": records,
        })
        return out

    def _build_longform_derivation_input(self, root: Path, chain: dict,
                                         tag: str) -> Path:
        """Independent reader-facing longform authorship bound to approved synthesis."""
        did = chain["discovery_id"]
        doc = {
            "schema_version": "2.0-rc1",
            "issue_id": chain["issue_id"],
            "runner": "LONGFORM_SPECIAL",
            "cover": {
                "headline": f"Synthetic longform headline ({tag})",
                "deck": f"Synthetic longform deck ({tag}): revised lineage carried.",
                "anchors": [f"synthetic-longform-anchor-{tag}"],
            },
            "frontmatter": {
                "heading": f"Synthetic longform frontmatter ({tag})",
                "lede": f"Synthetic lede ({tag}): independent reasoning on the revised graph.",
                "scope_notes": [f"Synthetic longform scope note ({tag})"],
            },
            "final_summary": {
                "heading": "この号の総括",
                "paragraphs": [
                    f"Synthetic closing paragraph alpha ({tag}).",
                    f"Synthetic closing paragraph beta ({tag}).",
                    f"Synthetic closing paragraph gamma ({tag}).",
                ],
            },
            "longform_revision": {
                "review_reference": f"synthetic-full-v2-longform-{tag}",
                "new_external_evidence": False,
                "packages": [{
                    "package_id": "pkg-core",
                    "theme_at_a_glance": [
                        {"label": f"Glance alpha ({tag})",
                         "text": f"Synthetic glance alpha prose ({tag}).",
                         "discovery_ids": [did]},
                        {"label": f"Glance beta ({tag})",
                         "text": f"Synthetic glance beta prose ({tag}).",
                         "discovery_ids": [did]},
                    ],
                    "narrative_sections": [
                        {"heading": f"Synthetic narrative one ({tag})",
                         "paragraphs": [
                             {"text": f"Synthetic narrative one prose ({tag}).",
                              "discovery_ids": [did]},
                             {"text": f"Synthetic narrative one more prose ({tag}).",
                              "discovery_ids": [did]},
                         ]},
                        {"heading": f"Synthetic narrative two ({tag})",
                         "paragraphs": [
                             {"text": f"Synthetic narrative two prose ({tag}).",
                              "discovery_ids": [did]},
                             {"text": f"Synthetic narrative two more prose ({tag}).",
                              "discovery_ids": [did]},
                         ]},
                    ],
                    "timeline": [
                        {"label": f"Timeline alpha ({tag})",
                         "text": f"Synthetic timeline alpha prose ({tag}).",
                         "discovery_ids": [did]},
                        {"label": f"Timeline beta ({tag})",
                         "text": f"Synthetic timeline beta prose ({tag}).",
                         "discovery_ids": [did]},
                    ],
                    "synthesis": {
                        "heading": f"Synthetic package synthesis ({tag})",
                        "paragraphs": [
                            {"text": f"Synthetic synthesis prose ({tag}).",
                             "discovery_ids": [did]},
                        ],
                    },
                    "reader_claim_boundary": [
                        {"text": f"Synthetic boundary prose ({tag}).",
                         "discovery_ids": [did]},
                    ],
                    "technical_notes": [{
                        "title": f"Synthetic note ({tag})",
                        "discovery_id": did,
                        "chronology": f"Synthetic chronology ({tag}).",
                        "technical_points": [
                            f"Synthetic point one ({tag}).",
                            f"Synthetic point two ({tag}).",
                        ],
                        "limitation": f"Synthetic limitation ({tag}).",
                        "primary_url": chain["canonical_url"],
                    }],
                }],
                "cross_family_synthesis": {
                    "heading": f"Synthetic cross-family heading ({tag})",
                    "paragraphs": [
                        {"text": f"Synthetic cross prose alpha ({tag}).",
                         "discovery_ids": [did]},
                    ],
                    "comparison_rows": [
                        {"dimension": f"Synthetic dimension {n} ({tag})",
                         "glm": f"Synthetic glm note {n} ({tag}).",
                         "qwen": f"Synthetic qwen note {n} ({tag}).",
                         "deepseek": f"Synthetic deepseek note {n} ({tag}).",
                         "kimi": f"Synthetic kimi note {n} ({tag}).",
                         "discovery_ids": [did]}
                        for n in ("a", "b", "c")
                    ],
                },
            },
        }
        input_path = root / f"longform-derivation-input-{tag}.json"
        _write(input_path, doc)
        return input_path

    def _thematic_to_validated_draft(self, tag: str) -> dict:
        """THEMATIC: DRAFT_COMPLETE → longform render → REAL PDF → strict admission."""
        from scripts import survey_agent_control_v2 as agent
        from scripts import survey_reader_publication_v2 as reader
        from scripts import survey_publication_v2 as publication
        from scripts import survey_quality_v2 as quality
        witness = self._full_route_witness("THEMATIC", tag,
                                           discovery_id="ln-D001")
        approved = self._approve_architecture_for(witness, tag, hour=3)
        root: Path = approved["root"]
        cfg: dict = approved["cfg"]
        state_abs: Path = approved["state_abs"]
        chain = witness["chain"]
        did = chain["discovery_id"]
        self._materialize_canonical_accepted_evidence_tree(root, chain, state_abs)
        input_path = self._build_drafting_input(root, chain, tag)
        proc = subprocess.run(
            [sys.executable, "-m", "scripts.run_drafting_synthesis_v2_interactive",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--input", str(input_path.relative_to(root))],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, 0, f"thematic drafting must succeed: {proc.stderr[-2000:]}")
        source_root = approved["source_root"]
        profile = core.load_json(chain["profile_path"])
        survey_root = root / profile["paths"]["survey_root"]
        draft_pairs = sorted((source_root / "draft/v2/packages").glob("*/draft-package.json"))
        self.assertTrue(draft_pairs, "thematic draft packages must exist")
        draft_artifacts: dict[str, Path] = {
            "synthesis-input": source_root / "draft/v2/profile-synthesis-input.json",
            "synthesis-result": source_root / "draft/v2/profile-synthesis-result.json",
        }
        for package_path in draft_pairs:
            pid = package_path.parent.name
            draft_artifacts[f"draft-package:{pid}"] = package_path
            draft_artifacts[f"draft-result:{pid}"] = package_path.parent / "draft-result.json"
        reviews_path = self._stage_reviews_for(
            root, cfg, state_abs, draft_artifacts, "draft-thematic-full-pub-v2")
        checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs, draft_artifacts, reviews_path,
            "Thematic drafting synthesis reviewed (synthetic independent reasoning).",
            datetime(2026, 10, 28, 4, 0, 0, tzinfo=timezone.utc))
        updated = agent.advance_with_checkpoint(root, cfg, state_abs, checkpoint)
        self.assertEqual(updated["lifecycle_state"], "DRAFT_COMPLETE")
        # Longform fixtures: interactive evidence beside revised R4. No
        # post-architecture directive file: longform derivation refuses a
        # present-but-unbound directive before projection.
        self._write_interactive_evidence_for_longform(root, chain, state_abs, tag)
        deriv_input = self._build_longform_derivation_input(root, chain, tag)
        r1 = subprocess.run(
            [sys.executable, "-m", "scripts.survey_longform_semantic_publication_v2",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--input", str(deriv_input.relative_to(root)),
             "--materialize-surface-only"],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=300)
        self.assertEqual(r1.returncode, 0, f"thematic surface must succeed: {r1.stderr[-3000:]}")
        surface_path = source_root / "publication/v2/reader-surface-input-v2.json"
        self.assertTrue(surface_path.is_file())
        surface_review = self._write_surface_semantic_review(
            root, surface_path, tag, chain["issue_id"], "LONGFORM_SPECIAL")
        r2 = subprocess.run(
            [sys.executable, "-m", "scripts.survey_longform_semantic_publication_v2",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--input", str(deriv_input.relative_to(root)),
             "--semantic-review", str(surface_review.relative_to(root))],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=300)
        self.assertEqual(r2.returncode, 0, f"thematic render must succeed: {r2.stderr[-3000:]}")
        self.assertTrue((survey_root / "main.tex").is_file())
        pdf_info = self._build_real_pdf_disposable(root, survey_root, tag, source_root)
        author_inspection = self._author_inspect_pdf(
            root, survey_root / "main.pdf", tag,
            source_root / "publication" / "v2")
        self.assertEqual(author_inspection["page_count"], pdf_info["page_count"])
        # Manuscript with THEMATIC requirements: FINAL_SYNTHESIS must name an
        # exact TeX content block (parsed from the rendered source, not invented).
        from scripts import survey_reader_fidelity_v2 as fidelity
        _blocks, _by_location = fidelity.parse_longform_blocks(
            (survey_root / "main.tex").read_text(encoding="utf-8"))
        _final_block = None
        for _block in reversed(_blocks):
            if _block.kind == "SECTION" and _block.visible_chars >= 1:
                _final_block = _block
                break
        self.assertIsNotNone(_final_block, "rendered longform source must have a nonempty section")
        # Manuscript with THEMATIC requirements (FINAL_SYNTHESIS only).
        issue_id = chain["issue_id"]
        manuscript_path = source_root / "publication/v2/reader-manuscript-v2.json"
        reader.build_manuscript_manifest(
            root, issue_id, chain["profile_path"],
            source_root / "architecture-v2.json",
            root / core.load_json(state_abs)["human_gate_provenance"]["architecture_review"]["path"],
            survey_root / "main.tex",
            [{"role": "BIBLIOGRAPHY",
              "path": str((survey_root / "references.bib").relative_to(root))},
             {"role": "STYLE",
              "path": str((survey_root / "jgaisurvey.sty").relative_to(root))}],
            [],
            [{"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
              "reader_locations": [_final_block.canonical_location],
              "detail": "synthetic requirement"}],
            "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            datetime(2026, 10, 28, 7, 0, 0, tzinfo=timezone.utc),
            manuscript_path)
        det_dir = source_root / "publication/v2/deterministic"
        det_dir.mkdir(parents=True, exist_ok=True)
        det_ids = ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT",
                   "SUBJECT_ENTITY_PROPERTY_BINDING", "EMPTY_WRAPPER_SUPPRESSION")
        det_results = {}
        for check_id in det_ids:
            p = det_dir / f"{check_id.lower()}.json"
            _write(p, {"check_id": check_id, "status": "PASS"})
            det_results[check_id] = {"path": str(p.relative_to(root)),
                                     "sha256": _sha_file(p)}
        det_checks = [{"check_id": cid, "kind": "DETERMINISTIC", "status": "PASS",
                       "executor": "SYNTHETIC_FIXTURE_GENERAL_FULL_V2",
                       "evidence": f"synthetic deterministic check {cid}",
                       "recorded_at": "2026-10-28T07:00:00Z",
                       "result": det_results[cid]}
                      for cid in det_ids]
        bundle_path = source_root / "publication/v2/quality-regression-bundle-v2.json"
        quality.build_bundle(
            root, issue_id, survey_root / "main.tex", survey_root / "main.pdf",
            det_checks, bundle_path, production_profile_path=chain["profile_path"])
        expected_sem = reader._expected_review_checks(
            root, core.load_json(chain["profile_path"]), "SEMANTIC_EDITORIAL")
        expected_vis = reader._expected_review_checks(
            root, core.load_json(chain["profile_path"]), "VISUAL")
        package_markers = {"package:pkg-core"}
        final_loc = _final_block.canonical_location
        density_extra: set[str] = set()
        if pdf_info["page_count"] < 8:
            density_extra = {f"page-plan:{pdf_info['page_count']}/8",
                             "density-review:below-target-substantive"}
        sem_checks = []
        for check_id in sorted(expected_sem):
            if check_id == "ARCHITECTURE_CONTENT_FIDELITY":
                evidence = sorted(package_markers)
            elif check_id == "LONGFORM_TECHNICAL_DEPTH":
                evidence = sorted(package_markers | density_extra)
            elif check_id == "FINAL_SYNTHESIS_QUALITY":
                evidence = sorted({final_loc, "reader-role:final-synthesis",
                                   "package:pkg-core"})
            else:
                evidence = ["main.tex"]
            sem_checks.append({
                "check_id": check_id, "status": "PASS",
                "detail": f"synthetic explicitly-nongenuine {check_id}",
                "evidence_locations": evidence})
        vis_checks = []
        for check_id in sorted(expected_vis):
            if check_id == "LONGFORM_MIXED_LAYOUT":
                evidence = ["reader-layout:wide-surfaces-full-width",
                            "reader-layout:references-one-column",
                            "reader-layout:balanced-two-column-narrative"]
            else:
                evidence = ["main.pdf"]
            vis_checks.append({
                "check_id": check_id, "status": "PASS",
                "detail": f"synthetic explicitly-nongenuine {check_id}",
                "evidence_locations": evidence})
        sem_path = source_root / "publication/v2/semantic-editorial-review-v2.json"
        reader.build_review_record(
            root, manuscript_path, survey_root / "main.pdf", pdf_info["page_count"],
            "SEMANTIC_EDITORIAL", sem_checks,
            "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            datetime(2026, 10, 28, 7, 30, 0, tzinfo=timezone.utc), sem_path)
        vis_path = source_root / "publication/v2/visual-review-v2.json"
        reader.build_review_record(
            root, manuscript_path, survey_root / "main.pdf", pdf_info["page_count"],
            "VISUAL", vis_checks,
            "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            datetime(2026, 10, 28, 7, 45, 0, tzinfo=timezone.utc), vis_path)
        gate_path = source_root / "publication/v2/reader-surface-gate-v2.json"
        reader.build_reader_surface_gate(
            root, manuscript_path, surface_review,
            output_path=gate_path,
            evaluated_by="SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            recorded_at=datetime(2026, 10, 28, 8, 0, 0, tzinfo=timezone.utc))
        validation_artifacts = {
            "reader-manuscript": manuscript_path,
            "validated-source": survey_root / "main.tex",
            "publication-pdf": survey_root / "main.pdf",
            "quality-regression-bundle": bundle_path,
            "semantic-review": sem_path,
            "visual-review": vis_path,
            "reader-surface-gate": gate_path,
        }
        for name, p in validation_artifacts.items():
            self.assertTrue(p.is_file(), f"validation artifact missing: {name}")
        pub_reviews = self._stage_reviews_for(
            root, cfg, state_abs, validation_artifacts, "validation-thematic-full-pub-v2")
        pub_checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs, validation_artifacts, pub_reviews,
            "Thematic reader publication validated (synthetic independent reasoning).",
            datetime(2026, 10, 28, 9, 0, 0, tzinfo=timezone.utc))
        pub_updated = agent.advance_with_checkpoint(root, cfg, state_abs, pub_checkpoint)
        self.assertEqual(pub_updated["lifecycle_state"], "VALIDATED_DRAFT")
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        rb = high.readback_revision(root, state_abs, root / witness["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        rb = high.readback_revision(root, state_abs, root / witness["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        self._retain_publication_artifacts(root, survey_root, source_root, tag)
        return {"root": root, "cfg": cfg, "state_abs": state_abs, "chain": chain,
                "witness": witness, "source_root": source_root,
                "survey_root": survey_root, "manuscript_path": manuscript_path,
                "bundle_path": bundle_path, "sem_path": sem_path,
                "vis_path": vis_path, "gate_path": gate_path,
                "pdf_info": pdf_info}

    def test_thematic_publication_real_pdf_to_validated_draft(self) -> None:
        """THEMATIC: DRAFT_COMPLETE -> longform render -> REAL PDF -> strict admission."""
        validated = self._thematic_to_validated_draft("thematic-full-pub-v2")
        self.assertEqual(
            core.load_json(validated["state_abs"])["lifecycle_state"], "VALIDATED_DRAFT")
        self.assertTrue(validated["pdf_info"]["page_count"] >= 1)

    def test_thematic_candidate_to_released(self) -> None:
        """THEMATIC: VALIDATED_DRAFT -> Candidate -> Preview -> Freeze -> Release."""
        from scripts import survey_agent_control_v2 as agent
        from scripts import survey_publication_v2 as publication
        validated = self._thematic_to_validated_draft("thematic-full-rel-v2")
        root: Path = validated["root"]
        cfg: dict = validated["cfg"]
        state_abs: Path = validated["state_abs"]
        chain = validated["chain"]
        source_root: Path = validated["source_root"]
        survey_root: Path = validated["survey_root"]
        profile = core.load_json(chain["profile_path"])
        candidate_path = source_root / "publication/v2/publication-candidate-v2.json"
        publication.build_candidate(
            root, chain["issue_id"], profile["publication_profile"],
            validated["manuscript_path"], survey_root / "main.tex",
            survey_root / "main.pdf", validated["pdf_info"]["page_count"],
            validated["bundle_path"], validated["sem_path"], validated["vis_path"],
            candidate_path, state_path=state_abs)
        cand_reviews = self._stage_reviews_for(
            root, cfg, state_abs,
            {"publication-candidate": candidate_path}, "candidate-thematic-full-rel-v2")
        cand_checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs, {"publication-candidate": candidate_path},
            cand_reviews, "Publication candidate staged (synthetic independent reasoning).",
            datetime(2026, 10, 28, 10, 0, 0, tzinfo=timezone.utc))
        cand_updated = agent.advance_with_checkpoint(root, cfg, state_abs, cand_checkpoint)
        self.assertEqual(cand_updated["lifecycle_state"], "RELEASE_CANDIDATE")
        agent.approve_publication_preview(
            root, cfg, state_abs, "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            datetime(2026, 10, 28, 11, 0, 0, tzinfo=timezone.utc),
            "synthetic-full-v2-publication-preview-thematic")
        state = core.load_json(state_abs)
        self.assertEqual(state["human_gates"]["publication_preview"], "approved")
        freeze_path = source_root / "publication/v2/freeze-record-v2.json"
        manifest_path = source_root / "publication/v2/release-manifest-v2.json"
        publication.build_freeze(
            root, candidate_path,
            root / core.load_json(state_abs)["human_gate_provenance"]["publication_preview"]["path"],
            datetime(2026, 10, 28, 12, 0, 0, tzinfo=timezone.utc),
            freeze_path, manifest_path)
        freeze_reviews = self._stage_reviews_for(
            root, cfg, state_abs,
            {"freeze-record": freeze_path, "release-manifest": manifest_path,
             "visual-review-record": validated["vis_path"]},
            "freeze-thematic-full-rel-v2")
        freeze_checkpoint = agent.build_stage_checkpoint(
            root, cfg, state_abs,
            {"freeze-record": freeze_path, "release-manifest": manifest_path,
             "visual-review-record": validated["vis_path"]},
            freeze_reviews, "Freeze staged (synthetic independent reasoning).",
            datetime(2026, 10, 28, 13, 0, 0, tzinfo=timezone.utc))
        freeze_updated = agent.advance_with_checkpoint(root, cfg, state_abs, freeze_checkpoint)
        self.assertEqual(freeze_updated["lifecycle_state"], "FROZEN")
        merge_path = source_root / "publication/v2/merge-verification-v2.json"
        release_path = source_root / "publication/v2/release-record-v2.json"
        fixture_head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=str(root),
            capture_output=True, text=True, check=True).stdout.strip()
        publication.build_merge_verification(
            root, manifest_path, fixture_head,
            datetime(2026, 10, 28, 14, 0, 0, tzinfo=timezone.utc), merge_path)
        publication.build_release_record(
            root, manifest_path, merge_path,
            datetime(2026, 10, 28, 15, 0, 0, tzinfo=timezone.utc),
            "synthetic-full-v2-release-thematic", release_path)
        rel_proc = subprocess.Popen(
            [sys.executable, "-m", "scripts.survey_release_checkpoint_v2",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--merge-verification", str(merge_path.relative_to(root)),
             "--release-record", str(release_path.relative_to(root))],
            cwd=str(REPO_ROOT), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True)
        rel_pid = rel_proc.pid
        self.assertIsInstance(rel_pid, int)
        try:
            rel_out, rel_err = rel_proc.communicate(timeout=300)
        except subprocess.TimeoutExpired:
            rel_proc.kill()
            rel_out, rel_err = rel_proc.communicate()
            self.fail(f"release-checkpoint CLI timed out (pid {rel_pid})")
        self.assertEqual(rel_proc.returncode, 0,
                         f"release-checkpoint CLI must succeed (pid {rel_pid}): {rel_err[-2000:]}")
        self.assertEqual(core.load_json(state_abs)["lifecycle_state"], "RELEASED")
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        rb = high.readback_revision(root, state_abs, root / validated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")


    def test_expose_prepreview_fixture_manifest_both_routes(self) -> None:
        """Expose fresh prePreview fixture layout+metadata for C1 PhaseS pointers.

        Builds FRESH both-route VALIDATED_DRAFT fixtures by stopping the normal
        public initial path there (no RELEASED rewind, no old-State fake) with
        corrected PREARCH active. Writes a fixture manifest to the witness packet
        (unique run dir, never overwrite) describing construction entry points,
        canonical rel paths, key SHAs/lifecycle/refs and toolchain, so C1's
        PhaseS helpers can point at this construction after their own pointer
        update. No old artifact metadata is adopted.
        """
        weekly = self._weekly_to_validated_draft("weekly-fixture-expose-v2")
        thematic = self._thematic_to_validated_draft("thematic-fixture-expose-v2")

        def _describe(tag: str, validated: dict) -> dict:
            root: Path = validated["root"]
            chain = validated["chain"]
            state_abs: Path = validated["state_abs"]
            source_root: Path = validated["source_root"]
            survey_root: Path = validated["survey_root"]
            state = core.load_json(state_abs)
            profile = core.load_json(chain["profile_path"])
            cp = state["checkpoint_provenance"]
            four = validated.get("four_refs") or {}
            manifest = {
                "tag": tag,
                "construction": {
                    "module": "tests.test_dm022_full_lifecycle_v2",
                    "helper": ("_weekly_to_validated_draft" if tag.startswith("weekly")
                               else "_thematic_to_validated_draft"),
                    "research_profile": chain["research_profile"],
                    "discovery_id": chain["discovery_id"],
                    "canonical_url": chain["canonical_url"],
                    "note": ("Rebuild via the helper with the same tag; fixture "
                             "Git DBs are independent temp DBs (process identity, "
                             "inert origin, meaningful commits)."),
                },
                "fixture_root": str(root),
                "issue_id": chain["issue_id"],
                "research_profile": chain["research_profile"],
                "publication_profile": profile["publication_profile"],
                "state": {"path": str(state_abs.relative_to(root)),
                          "sha256": _sha_file(state_abs),
                          "lifecycle_state": state["lifecycle_state"],
                          "next_action": state.get("next_action")},
                "source_root": str(source_root.relative_to(root)),
                "survey_root": str(survey_root.relative_to(root)),
                "checkpoint_provenance": {
                    name: ({"path": ref["path"], "sha256": ref["sha256"]}
                           if isinstance(ref, dict) else None)
                    for name, ref in cp.items()},
                "prearch": {
                    "revision_root": validated["witness"]["rev_rel"],
                    "checkpoint_ref": cp["evidence"],
                    "triplet_same_record": (
                        cp["evidence"] == cp["materiality"] == cp["completeness"]),
                },
                "publication": {
                    "manuscript": {"path": str(validated["manuscript_path"].relative_to(root)),
                                   "sha256": _sha_file(validated["manuscript_path"])},
                    "validated_source": {"path": str((survey_root / "main.tex").relative_to(root)),
                                         "sha256": _sha_file(survey_root / "main.tex")},
                    "publication_pdf": {"path": str((survey_root / "main.pdf").relative_to(root)),
                                        "sha256": validated["pdf_info"]["pdf_sha256"],
                                        "byte_count": validated["pdf_info"]["byte_count"],
                                        "page_count": validated["pdf_info"]["page_count"]},
                    "toolchain": {
                        "lualatex": "/home/eariver/.TinyTeX/bin/x86_64-linux/lualatex",
                        "biber": "/home/eariver/.TinyTeX/bin/x86_64-linux/biber",
                    },
                    "reviews_synthetic_nongenuine": True,
                },
                "readback": {"family": "PREARCH"},
            }
            # Verify readback live (not just recorded).
            from scripts import survey_prearchitecture_acceptance_v2 as high
            rb = high.readback_revision(
                root, state_abs, root / validated["witness"]["rev_rel"])
            self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
            return manifest

        doc = {
            "schema_version": "2.0-rc1",
            "producer": "General whole-lifecycle witness (own 2 files only)",
            "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "fixtures": {
                "weekly": _describe("weekly-fixture-expose-v2", weekly),
                "thematic": _describe("thematic-fixture-expose-v2", thematic),
            },
        }
        packet_base: Path | None = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            candidate = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if candidate.is_dir():
                packet_base = candidate / "full-lifecycle-v2-fixture-manifests"
                break
        self.assertIsNotNone(packet_base, "witness packet evidence dir must exist")
        assert packet_base is not None
        run_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        dest_dir = packet_base / f"prepreview-both-routes-{run_stamp}"
        self.assertFalse(dest_dir.exists(), "manifest dir must be run-unique, never overwrite")
        dest_dir.mkdir(parents=True)
        _write(dest_dir / "fixture-manifest.json", doc)

    def test_expose_durable_versioned_fixture(self) -> None:
        """Expose DURABLE both-route prePreview VERSIONED_ACTIVE fixtures for C1.

        Copies fresh WEEKLY+THEMATIC VALIDATED_DRAFT (prePreview, no RELEASED rewind)
        and WEEKLY+THEMATIC editorial VERSIONED_ACTIVE (prePreview, no Preview) temp
        fixtures to stable paths under .rephase-1-editorial-runtime (NOT in
        packet, no GitDB in packet). Records actual existing root + source/db
        pins (HEAD/tree/file SHAs/lifecycle/refs/toolchain + final relevant PDF
        targets only, NOT 120+ intermediates) in packet manifest (unique dir,
        never overwrite). Temp paths deleted by cleanup; durable paths remain
        stable for C1 HighU2 use. Does NOT rewrite old toolchain records.
        Source is latest full source with C2 Freeze fix f0486c54 (fresh
        source-before-data fixtures, no old CURRENT proof reuse).
        """
        import shutil as _shutil
        validated_w = self._weekly_to_validated_draft("weekly-durable-validated-v2")
        activated_w = self._weekly_to_versioned_active("weekly-durable-versioned-v2")
        validated_t = self._thematic_to_validated_draft("thematic-durable-validated-v2")
        activated_t = self._thematic_to_versioned_active("thematic-durable-versioned-v2")
        run_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        # Durable stable bases (outside packet, with GitDB; packet gets pins only).
        durable_base: Path | None = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            cand = parent / ".rephase-1-editorial-runtime"
            if cand.is_dir():
                durable_base = cand
                break
        self.assertIsNotNone(durable_base, "durable base must exist")
        assert durable_base is not None

        def _copy_durable(src_root: Path, kind: str) -> dict:
            dest = durable_base / f"dm022-durable-{kind}-{run_stamp}"
            self.assertFalse(dest.exists(), "durable dir must be run-unique, never overwrite")
            _shutil.copytree(src_root, dest, symlinks=False,
                             ignore=_shutil.ignore_patterns("__pycache__"))
            # Verify durable copy: HEAD/tree, no alternates, inert origin.
            head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(dest),
                                  capture_output=True, text=True, check=True).stdout.strip()
            tree = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=str(dest),
                                  capture_output=True, text=True, check=True).stdout.strip()
            self.assertEqual(len(head), 40)
            self.assertFalse((dest / ".git" / "objects" / "info" / "alternates").exists())
            origin = subprocess.run(["git", "remote", "get-url", "origin"], cwd=str(dest),
                                    capture_output=True, text=True, check=True).stdout.strip()
            self.assertIn("example.invalid", origin)
            return {"durable_path": str(dest), "head": head, "tree": tree}

        val_w_info = _copy_durable(validated_w["root"], "validated-prepreview-weekly")
        act_w_info = _copy_durable(activated_w["root"], "versioned-active-prepreview-weekly")
        val_t_info = _copy_durable(validated_t["root"], "validated-prepreview-thematic")
        act_t_info = _copy_durable(activated_t["root"], "versioned-active-prepreview-thematic")
        # Packet manifest with actual pins (no GitDB in packet).
        packet_base: Path | None = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            candidate = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if candidate.is_dir():
                packet_base = candidate / "full-lifecycle-v2-fixture-manifests"
                break
        self.assertIsNotNone(packet_base, "packet evidence dir must exist")
        assert packet_base is not None
        dest_dir = packet_base / f"durable-versioned-{run_stamp}"
        self.assertFalse(dest_dir.exists())
        dest_dir.mkdir(parents=True)
        def _pdf_info(root: Path, rel: str) -> dict:
            _p = root / rel
            return {"path": rel, "sha256": _sha_file(_p), "byte_count": _p.stat().st_size} if _p.is_file() else {"path": rel, "missing": True}
        doc = {
            "schema_version": "2.0-rc1",
            "producer": "General whole-lifecycle witness (durable fixtures, new Freeze fix)",
            "recorded_at": run_stamp,
            "toolchain": {
                "lualatex": "/home/eariver/.TinyTeX/bin/x86_64-linux/lualatex",
                "biber": "/home/eariver/.TinyTeX/bin/x86_64-linux/biber",
                "python": "/usr/bin/python3",
            },
            "source_pins": {
                "candidate_HEAD": "409b292756dd1277b9dfae87679934c0d2ce251c",
                "C2_release_decoder": "b9433b9efeca0275c3cd6f8cf77fce0942eaa3208e44df65187f6fcfbee18296",
                "C2_publication": "705bcee32557a634c229acbbb58c42d8b34babd90d331f442c158ed59a67482d",
                "C2_refresh": "dd01fa01c974486690c9da9701b9ca7040371f6c4d10cb1aa9840126865b551e",
                "C2_editorial": "3a8721569d3cb1512501699ecf78d7c7e3679120cfb9b06504fa1471bfdee722",
                "H_history": "a9de2c97eb40e358cd06b59cedacc78f3880fab18bd6e6b281ca9e2f578156d9",
                "S_source": "b139f493f791cdcd2e3e2a298e97d92b379f62dff95a14c7412ecd63da2217ca",
                "B_agent": "b6506a8b334408bc99c5baff655afe0e5719817aa89bf4efd40429153b5f2638",
            },
            "weekly_validated_prepreview": {
                **val_w_info,
                "lifecycle": core.load_json(validated_w["state_abs"])["lifecycle_state"],
                "state_sha": _sha_file(validated_w["state_abs"]),
                "relevant_pdfs": {
                    "initial": _pdf_info(validated_w["root"], str((validated_w["survey_root"] / "main.pdf").relative_to(validated_w["root"]))),
                },
                "note": "WEEKLY VALIDATED_DRAFT prePreview, PREARCH active, REAL PDF, no RELEASED rewind",
            },
            "weekly_versioned_active_prepreview": {
                **act_w_info,
                "lifecycle": core.load_json(activated_w["state_abs"])["lifecycle_state"],
                "state_sha": _sha_file(activated_w["state_abs"]),
                "set_rel": activated_w["set_rel"],
                "relevant_pdfs": {
                    "editorial": _pdf_info(activated_w["root"], str((activated_w["staged"]["proposal_dir"] / "publication" / "build" / "main.pdf").relative_to(activated_w["root"]))),
                },
                "note": "WEEKLY editorial VERSIONED_ACTIVE prePreview (no Preview), PREARCH readback, REAL TinyTeX PDF",
            },
            "thematic_validated_prepreview": {
                **val_t_info,
                "lifecycle": core.load_json(validated_t["state_abs"])["lifecycle_state"],
                "state_sha": _sha_file(validated_t["state_abs"]),
                "relevant_pdfs": {
                    "initial": _pdf_info(validated_t["root"], str((validated_t["survey_root"] / "main.pdf").relative_to(validated_t["root"]))),
                },
                "note": "THEMATIC VALIDATED_DRAFT prePreview, PREARCH active, REAL PDF, no RELEASED rewind",
            },
            "thematic_versioned_active_prepreview": {
                **act_t_info,
                "lifecycle": core.load_json(activated_t["state_abs"])["lifecycle_state"],
                "state_sha": _sha_file(activated_t["state_abs"]),
                "set_rel": activated_t["set_rel"],
                "relevant_pdfs": {
                    "editorial": _pdf_info(activated_t["root"], str((activated_t["staged"]["proposal_dir"] / "publication" / "build" / "main.pdf").relative_to(activated_t["root"]))),
                },
                "note": "THEMATIC editorial VERSIONED_ACTIVE prePreview (no Preview), PREARCH readback, REAL TinyTeX PDF",
            },
            "c1_use": "Stable durable both-route paths above for C1 HighU2 (fresh VALIDATED_DRAFT + VERSIONED_ACTIVE with AVAILABLE TinyTeX + new Freeze fix f0486c54, NOT legacy absolute path). Relevant PDFs only (final initial/editorial per route); 120+ intermediates preserved in retained dirs, NOT required for visual inspection. Do NOT rewrite old toolchain records.",
        }
        _write(dest_dir / "durable-fixture-manifest.json", doc)

    def test_weekly_editorial_correction_proposal(self) -> None:
        """WEEKLY editorial correction proposal on adopted VALIDATED_DRAFT.

        Stages a genuinely revised reader authoring (real corrected deck scope,
        not a fake Core reason), runs public P1 prepare + validate. This is the
        entry to the later P2R/P2V/P3S → editorial publication → renewal chain.
        """
        from scripts import survey_editorial_correction_proposal_v2 as proposal_mod
        validated = self._weekly_to_validated_draft("weekly-full-edprop-v2")
        root: Path = validated["root"]
        state_abs: Path = validated["state_abs"]
        chain = validated["chain"]
        source_root = validated["source_root"]
        profile = core.load_json(chain["profile_path"])
        # Genuinely revised authoring: the archived derivation input with a real
        # corrected deck scope (reader-scope change, not a fake Core reason).
        archived_deriv = core.load_json(
            source_root / "publication" / "v2" / "interactive-semantic-publication-input.json")
        revised = copy.deepcopy(archived_deriv)
        revised["cover"] = dict(archived_deriv["cover"])
        revised["cover"]["deck"] = (archived_deriv["cover"]["deck"]
                                    + " Corrected: revised MATERIAL claim verified against retained Raw.")
        proposal_id = "ed-weekly-v2-01"
        proposal_dir = (source_root / "publication" / "v2"
                        / "editorial-corrections" / proposal_id)
        proposal_dir.mkdir(parents=True, exist_ok=True)
        authored_path = proposal_dir / "authoring-input.json"
        _write(authored_path, revised)
        prepared = proposal_mod.prepare_proposal(root, state_abs, authored_path, proposal_id)
        self.assertIn("proposal", prepared)
        # Persist the prepared proposal + proposed reader at canonical paths.
        _write(proposal_dir / "proposal.json", prepared["proposal"])
        proposed_reader = prepared.get("proposed_canonical") or prepared.get("proposed_reader")
        self.assertIsNotNone(proposed_reader, "prepare must return proposed reader bytes")
        if isinstance(proposed_reader, (bytes, bytearray)):
            (proposal_dir / "reader-surface-input-v2.json").write_bytes(bytes(proposed_reader))
        else:
            _write(proposal_dir / "reader-surface-input-v2.json", proposed_reader)
        outcome = proposal_mod.validate_proposal(
            root, state_abs, proposal_dir / "proposal.json")
        self.assertEqual(outcome.get("result"), "REVIEW_REQUIRED", outcome)

    def _write_editorial_scope_review(self, root: Path, chain: dict,
                                        prepared: dict, tag: str) -> Path:
        """Externally supplied synthetic scope review (explicit nongenuine)."""
        proposal = prepared["proposal"]
        basis = proposal["basis"]
        # Proposed reader lives at the canonical proposal path.
        prop_dir = (root / "sources" / chain["issue_id"] / "publication" / "v2"
                    / "editorial-corrections" / proposal["proposal_id"])
        staged_reader_rel = str(prop_dir.relative_to(root) / "reader-surface-input-v2.json")
        after_sha = _sha_file(prop_dir / "reader-surface-input-v2.json")
        block = {
            "version": "EDITORIAL_CORRECTION_SCOPE_V1",
            "decision": "WITHIN_APPROVED_AUTHORITY",
            "before_reader_input": basis["active_reader_input_ref"],
            "preserved_upstream_sha256": basis["preserved_upstream_digest"],
            "change_summary": (f"Synthetic scope judgment ({tag}): corrected deck wording "
                               "inside approved Architecture authority; no upstream change."),
            "evidence_locations": [f"synthetic-fixture:proposal-{tag}"],
        }
        review = {
            "schema_version": "2.0-rc1", "issue_id": chain["issue_id"],
            "publication_profile": proposal["publication_profile"],
            "review_kind": "SEMANTIC_EDITORIAL",
            "reviewed_surface": {"path": staged_reader_rel, "sha256": after_sha},
            "checks": [
                {"check_id": "READER_PIPELINE_INDEPENDENCE", "status": "PASS",
                 "detail": f"Synthetic scope reviewer ({tag}): proposed reader independently understandable.",
                 "evidence_locations": ["synthetic-fixture:proposed-reader"]},
                {"check_id": "EDITORIAL_CORRECTION_SCOPE", "status": "PASS",
                 "detail": f"Synthetic scope reviewer ({tag}): delta inside approved authority.",
                 "evidence_locations": [f"synthetic-fixture:proposal-{tag}"]},
            ],
            "decision": "PASS", "reviewed_by": "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            "reviewed_at": "2026-10-28T16:00:00Z", "recorded_at": "2026-10-28T16:00:00Z",
            "status": "PASSED", "findings": [],
            "summary": f"Synthetic scope PASS ({tag}); explicitly nongenuine.",
            "editorial_correction_scope": block,
        }
        review["review_sha256"] = core.sha256_object(
            {k: v for k, v in review.items() if k != "review_sha256"})
        out = prop_dir / "scope-review-v2.json"
        _write(out, review)
        return out

    def _run_fixture_p3s_materialize(self, root: Path, state_abs: Path,
                                         proposal_path: Path, manifest_path: Path,
                                         scope_path: Path, tag: str) -> dict:
        """Materialize P3S staged source in a fresh fixture-code subprocess.

        P3S pins the ACTUALLY LOADED runtime modules to fixture paths (no ambient
        stale code); the test runner's in-process imports bind the private copy,
        so this step runs `python -c` with cwd=fixture root (imports resolve to
        fixture code, matching C1's fresh fixture-code subprocess precedent —
        NOT an old saved runner). Unique raw transcript preserved in the packet
        (never overwritten); pid recorded before any duplicate check.
        """
        driver = (
            "import json, sys; from pathlib import Path; "
            "root = Path(sys.argv[1]).resolve(); "
            "state_path = Path(sys.argv[2]); proposal_path = Path(sys.argv[3]); "
            "manifest_path = Path(sys.argv[4]); scope_path = Path(sys.argv[5]); "
            "from scripts import survey_editorial_staged_source_v2 as staged; "
            "out = staged.materialize_staged_source(root, state_path, proposal_path, manifest_path, scope_path); "
            "print(json.dumps({'staged_manifest_ref': out.get('staged_manifest_ref'), 'result_keys': sorted(out.keys())}))"
        )
        proc = subprocess.Popen(
            [sys.executable, "-c", driver, str(root),
             str(state_abs.relative_to(root)), str(proposal_path.relative_to(root)),
             str(manifest_path.relative_to(root)), str(scope_path.relative_to(root))],
            cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        pid = proc.pid
        self.assertIsInstance(pid, int)
        try:
            out_text, err_text = proc.communicate(timeout=900)
        except subprocess.TimeoutExpired:
            proc.kill()
            out_text, err_text = proc.communicate()
            self.fail(f"P3S fixture subprocess timed out (pid {pid})")
        # Unique raw transcript in the packet (never overwrite prior runs).
        packet_base: Path | None = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            candidate = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if candidate.is_dir():
                packet_base = candidate / "full-lifecycle-v2-retained"
                break
        self.assertIsNotNone(packet_base, "packet evidence dir must exist")
        assert packet_base is not None
        run_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        dest = packet_base / f"{tag}-p3s-{run_stamp}"
        self.assertFalse(dest.exists(), "run dir must be run-unique")
        dest.mkdir(parents=True)
        (dest / "stdout.txt").write_text(out_text, encoding="utf-8")
        (dest / "stderr.txt").write_text(err_text, encoding="utf-8")
        (dest / "meta.json").write_text(json.dumps(
            {"pid": pid, "exit": proc.returncode, "argv": "P3S materialize_staged_source",
             "fixture_root": str(root)}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        self.assertEqual(proc.returncode, 0,
                         f"P3S materialize must succeed (pid {pid}): {err_text[-3000:]}")
        result = json.loads(out_text.strip().splitlines()[-1])
        staged_rel = result["staged_manifest_ref"]["path"]
        self.assertTrue((root / staged_rel).is_file())
        return {"staged_manifest_path": root / staged_rel, "raw_dir": dest}

    def _weekly_to_editorial_staged(self, tag: str) -> dict:
        """WEEKLY editorial: P1 proposal → P2R capture → P2V → P3S staged4."""
        from scripts import survey_editorial_correction_proposal_v2 as proposal_mod
        from scripts import survey_editorial_retention_v2 as retention_mod
        from scripts import survey_editorial_current_authority_v2 as authority_mod
        from scripts import survey_editorial_staged_source_v2 as staged_mod
        validated = self._weekly_to_validated_draft(tag)
        root: Path = validated["root"]
        cfg: dict = validated["cfg"]
        state_abs: Path = validated["state_abs"]
        chain = validated["chain"]
        source_root = validated["source_root"]
        archived_deriv = core.load_json(
            source_root / "publication" / "v2" / "interactive-semantic-publication-input.json")
        revised = copy.deepcopy(archived_deriv)
        revised["cover"] = dict(archived_deriv["cover"])
        revised["cover"]["deck"] = (archived_deriv["cover"]["deck"]
                                    + " Corrected: revised MATERIAL claim verified against retained Raw.")
        proposal_id = f"ed-{tag}"
        proposal_dir = (source_root / "publication" / "v2"
                        / "editorial-corrections" / proposal_id)
        proposal_dir.mkdir(parents=True, exist_ok=True)
        authored_path = proposal_dir / "authoring-input.json"
        _write(authored_path, revised)
        prepared = proposal_mod.prepare_proposal(root, state_abs, authored_path, proposal_id)
        _write(proposal_dir / "proposal.json", prepared["proposal"])
        proposed_reader = prepared.get("proposed_canonical") or prepared.get("proposed_reader")
        self.assertIsNotNone(proposed_reader)
        if isinstance(proposed_reader, (bytes, bytearray)):
            (proposal_dir / "reader-surface-input-v2.json").write_bytes(bytes(proposed_reader))
        else:
            _write(proposal_dir / "reader-surface-input-v2.json", proposed_reader)
        proposal_path = proposal_dir / "proposal.json"
        outcome = proposal_mod.validate_proposal(root, state_abs, proposal_path)
        self.assertEqual(outcome.get("result"), "REVIEW_REQUIRED", outcome)
        # P2R retention capture.
        captured = retention_mod.capture_retention(root, state_abs, proposal_path)
        self.assertEqual(captured.get("result"), "RETAINED_SET_CAPTURED", captured)
        manifest_path = root / captured["manifest_path"]
        self.assertTrue(manifest_path.is_file())
        # External scope review (explicit synthetic nongenuine).
        scope_path = self._write_editorial_scope_review(
            root, chain, prepared, tag)
        # P2V scope-bound observation.
        observed = authority_mod.observe_current_authority(
            root, state_abs, proposal_path, manifest_path, scope_path)
        self.assertEqual(observed.get("result"), "CURRENT_BASIS_OBSERVED_SCOPE_BOUND", observed)
        # P3S staged source via fresh fixture-code subprocess (runtime binding).
        staged = self._run_fixture_p3s_materialize(
            root, state_abs, proposal_path, manifest_path, scope_path,
            tag)
        staged_manifest_path = staged["staged_manifest_path"]
        self.assertTrue(staged_manifest_path.is_file())
        return {"root": root, "cfg": cfg, "state_abs": state_abs, "chain": chain,
                "validated": validated, "source_root": source_root,
                "proposal_id": proposal_id, "proposal_path": proposal_dir / "proposal.json",
                "proposal_dir": proposal_dir, "manifest_path": manifest_path,
                "scope_path": scope_path, "staged_manifest_path": staged_manifest_path,
                "staged_raw_dir": staged["raw_dir"], "prepared": prepared,
                "captured": captured, "observed": observed}


    def test_weekly_editorial_staged_full(self) -> None:
        """WEEKLY editorial: P1 proposal → P2R capture → P2V → P3S staged4."""
        staged = self._weekly_to_editorial_staged("weekly-full-edstaged-v2")
        self.assertTrue(staged["staged_manifest_path"].is_file())

    def _run_fixture_editorial(self, root: Path, op: str, payload: dict,
                                   tag: str) -> dict:
        """Run one editorial op in a fresh fixture-code subprocess (fixture binding).

        Same isolation rationale as P3S: staged/editorial verifiers pin the
        ACTUALLY LOADED runtime modules to fixture paths. Unique raw per call,
        pid recorded before duplicate check, never overwritten.
        """
        import json as _json
        driver_lines = [
            "import json, sys",
            "from pathlib import Path",
            "from datetime import datetime, timezone",
            "root = Path(sys.argv[1]).resolve()",
            "args = json.loads(sys.argv[2])",
            "op = args['op']",
            "from scripts import survey_editorial_publication_v2 as edpub",
            "from scripts import survey_editorial_retention_v2 as retention_mod",
            "from scripts import survey_editorial_current_authority_v2 as authority_mod",
            "from scripts import survey_publication_set_v2 as setmod",
            "from scripts import survey_production_v2 as core",
            "from scripts import survey_reader_publication_v2 as reader",
            "out = {}",
            "if op == 'prepare':",
            "    prep = edpub.prepare_publication(root, args['state'], args['proposal'], args['staged_manifest'], args['manuscript_spec'], args['toolchain_spec'], datetime.fromisoformat(args['recorded_at']))",
            "    out = {'manuscript': prep['manuscript'], 'receipt': prep['receipt'], 'build_record': prep['build_record']}",
            "elif op == 'reviews':",
            "    from pypdf import PdfReader as _PdfReader",
            "    _man_path = root / args['manuscript']",
            "    _pdf_path = root / args['pdf_rel']",
            "    _pages = len(_PdfReader(str(_pdf_path)).pages)",
            "    _det = args['det_checks']",
            "    import hashlib as _hl2, json as _jj",
            "    _det_path = root / args['det_path']",
            "    _det_path.write_text(_jj.dumps({'checks': _det}, indent=2, sort_keys=True) + chr(10), encoding='utf-8')",
            "    _sem_checks = [{'check_id': c, 'status': 'PASS', 'detail': 'synthetic explicitly-nongenuine editorial ' + c, 'evidence_locations': ['main.tex']} for c in sorted(args['expected_sem'])]",
            "    _vis_checks = [{'check_id': c, 'status': 'PASS', 'detail': 'synthetic explicitly-nongenuine editorial ' + c, 'evidence_locations': ['main.pdf']} for c in sorted(args['expected_vis'])]",
            "    reader.build_review_record(root, _man_path, _pdf_path, _pages, 'SEMANTIC_EDITORIAL', _sem_checks, args['reviewer'], datetime.fromisoformat(args['recorded_at']), root / args['sem_rel'])",
            "    reader.build_review_record(root, _man_path, _pdf_path, _pages, 'VISUAL', _vis_checks, args['reviewer'], datetime.fromisoformat(args['recorded_at']), root / args['vis_rel'])",
            "    out = {'sem': args['sem_rel'], 'vis': args['vis_rel'], 'det': args['det_path'], 'pages': _pages}",
            "elif op == 'reviews_explicit':",
            "    from pypdf import PdfReader as _PdfReader2",
            "    _man_path2 = root / args['manuscript']",
            "    _pdf_path2 = root / args['pdf_rel']",
            "    _pages2 = len(_PdfReader2(str(_pdf_path2)).pages)",
            "    import hashlib as _hl3, json as _jj3",
            "    _det_path2 = root / args['det_path']",
            "    _det_path2.write_text(_jj3.dumps({'checks': args['det_checks']}, indent=2, sort_keys=True) + chr(10), encoding='utf-8')",
            "    _rproof = None",
            "    _rp = args.get('renewal_proof')",
            "    import hashlib as _hl4",
            "    _rproof = {'path': _rp, 'sha256': _hl4.sha256((root / _rp).read_bytes()).hexdigest()} if isinstance(_rp, str) and _rp else None",
            "    reader.build_review_record(root, _man_path2, _pdf_path2, _pages2, 'SEMANTIC_EDITORIAL', args['sem_checks'], args['reviewer'], datetime.fromisoformat(args['recorded_at']), root / args['sem_rel'], renewal_source_proof_ref=_rproof)",
            "    reader.build_review_record(root, _man_path2, _pdf_path2, _pages2, 'VISUAL', args['vis_checks'], args['reviewer'], datetime.fromisoformat(args['recorded_at']), root / args['vis_rel'], renewal_source_proof_ref=_rproof)",
            "    out = {'sem': args['sem_rel'], 'vis': args['vis_rel'], 'det': args['det_path'], 'pages': _pages2}",
            "elif op == 'finalize_activate':",
            "    fin = edpub.finalize_publication(root, args['state'], args['proposal'], args['staged_manifest'], args['det'], args['sem'], args['vis'], datetime.fromisoformat(args['recorded_at']))",
            "    _set_rel_raw = fin['set_ref']",
            "    set_rel = _set_rel_raw if isinstance(_set_rel_raw, str) else _set_rel_raw['path']",
            "    import hashlib as _hl",
            "    _set_sha = _hl.sha256((root / set_rel).read_bytes()).hexdigest()",
            "    act = edpub.activate_publication(root, args['state'], set_rel, args['reason'], args['executor'], datetime.fromisoformat(args['activated_at']))",
            "    st = core.load_json(root / args['state'])",
            "    sel = setmod.resolve_publication_selection(root, core.load_json(root / core.DEFAULT_CONFIG), st)",
            "    vrfy = retention_mod.verify_retention(root, args['proposal'], args['retention_manifest'])",
                        "    from scripts import survey_prearchitecture_acceptance_v2 as high",
            "    rb = high.readback_revision(root, args['state'], root / args['rev_rel'])",
            "    out = {'set_ref': {'path': set_rel, 'sha256': _set_sha}, 'activate': act.get('status'), 'mode': sel.get('mode'), 'verify': vrfy.get('result'), 'family': rb['research_acceptance']['family']}",
            "else:",
            "    raise SystemExit('unknown editorial op')",
            "print(json.dumps(out))",
        ]
        proc = subprocess.Popen(
            [sys.executable, "-c", "\n".join(driver_lines), str(root),
             _json.dumps({"op": op, **payload})],
            cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        pid = proc.pid
        self.assertIsInstance(pid, int)
        try:
            out_text, err_text = proc.communicate(timeout=900)
        except subprocess.TimeoutExpired:
            proc.kill()
            out_text, err_text = proc.communicate()
            self.fail(f"editorial fixture subprocess timed out (pid {pid}, op {op})")
        packet_base: Path | None = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            candidate = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if candidate.is_dir():
                packet_base = candidate / "full-lifecycle-v2-retained"
                break
        self.assertIsNotNone(packet_base, "packet evidence dir must exist")
        assert packet_base is not None
        run_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        dest = packet_base / f"{tag}-ed-{op}-{run_stamp}"
        self.assertFalse(dest.exists(), "run dir must be run-unique")
        dest.mkdir(parents=True)
        (dest / "stdout.txt").write_text(out_text, encoding="utf-8")
        (dest / "stderr.txt").write_text(err_text, encoding="utf-8")
        (dest / "meta.json").write_text(_json.dumps(
            {"pid": pid, "exit": proc.returncode, "op": op}, indent=2, sort_keys=True) + "\n",
            encoding="utf-8")
        self.assertEqual(proc.returncode, 0,
                         f"editorial fixture op {op} must succeed (pid {pid}): {err_text[-3000:]}")
        import json as _json_out
        return _json_out.loads(out_text.strip().splitlines()[-1])

    def _weekly_to_versioned_active(self, tag: str) -> dict:
        """WEEKLY editorial: prepare (real TinyTeX build) → external reviews →
        finalize set → activate → VERSIONED_ACTIVE → public readback."""
        from scripts import survey_editorial_publication_v2 as edpub
        from scripts import survey_reader_publication_v2 as reader
        from scripts import survey_quality_v2 as quality
        from scripts import survey_publication_set_v2 as setmod
        staged = self._weekly_to_editorial_staged(tag)
        root: Path = staged["root"]
        cfg: dict = staged["cfg"]
        state_abs: Path = staged["state_abs"]
        chain = staged["chain"]
        source_root = staged["source_root"]
        profile = core.load_json(chain["profile_path"])
        proposal_path = staged["proposal_path"]
        proposal = core.load_json(proposal_path)
        staged_manifest_path = staged["staged_manifest_path"]
        staged_manifest = core.load_json(staged_manifest_path)
        # Manuscript + toolchain specs (authored, pinned; real TinyTeX toolchain).
        manuscript_spec_path = staged["proposal_dir"] / "manuscript-spec.json"
        _write(manuscript_spec_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(proposal_path.relative_to(root)),
                             "sha256": _sha_file(proposal_path)},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic editorial requirement"},
                {"requirement_id": "WEEKLY_COMMUNITY_MOVEMENT", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic editorial requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T16:00:00Z",
        })
        from scripts.survey_editorial_publication_v2 import EXPECTED_ARGV_LUALATEX_BIBER
        toolchain_spec_path = staged["proposal_dir"] / "toolchain-spec.json"
        _write(toolchain_spec_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_TOOLCHAIN_SPEC_V1",
            "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
            "absolute_executable": "/home/eariver/.TinyTeX/bin/x86_64-linux/lualatex",
            "recipe": "lualatex-biber-lualatex",
            "argv": list(EXPECTED_ARGV_LUALATEX_BIBER),
            "env": {},
            "recorded_at": "2026-10-28T16:00:00Z",
        })
        prep = self._run_fixture_editorial(
            root, "prepare",
            {"state": str(state_abs.relative_to(root)),
             "proposal": str(proposal_path.relative_to(root)),
             "staged_manifest": str(staged_manifest_path.relative_to(root)),
             "manuscript_spec": str(manuscript_spec_path.relative_to(root)),
             "toolchain_spec": str(toolchain_spec_path.relative_to(root)),
             "recorded_at": "2026-10-28T16:30:00+00:00"},
            tag)
        ed_pubdir = staged["proposal_dir"] / "publication"
        self.assertTrue((ed_pubdir / "build-record.json").is_file())
        ed_manuscript = root / prep["manuscript"]
        ed_pdf = ed_pubdir / "build" / "main.pdf"
        self.assertTrue(ed_manuscript.is_file())
        self.assertTrue(ed_pdf.is_file())
        # Author inspect the editorial PDF (explicit non-independent).
        ed_inspect = self._author_inspect_pdf(root, ed_pdf, tag, ed_pubdir)
        self.assertGreaterEqual(ed_inspect["page_count"], 1)
        # External synthetic postrender reviews (explicit nongenuine).
        det_dir = ed_pubdir / "deterministic"
        det_dir.mkdir(parents=True, exist_ok=True)
        det_results = {}
        for check_id in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT",
                         "SUBJECT_ENTITY_PROPERTY_BINDING"):
            p = det_dir / f"{check_id.lower()}.json"
            _write(p, {"check_id": check_id, "status": "PASS"})
            det_results[check_id] = {"path": str(p.relative_to(root)), "sha256": _sha_file(p)}
        det_checks = [{"check_id": cid, "kind": "DETERMINISTIC", "status": "PASS",
                       "executor": "SYNTHETIC_FIXTURE_GENERAL_FULL_V2",
                       "evidence": f"synthetic editorial deterministic check {cid}",
                       "recorded_at": "2026-10-28T17:00:00Z", "result": det_results[cid]}
                      for cid in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT",
                                  "SUBJECT_ENTITY_PROPERTY_BINDING")]
        det_checks_path = ed_pubdir / "deterministic-checks.json"
        _write(det_checks_path, {"checks": det_checks})
        expected_sem = sorted(reader._expected_review_checks(root, profile, "SEMANTIC_EDITORIAL"))
        expected_vis = sorted(reader._expected_review_checks(root, profile, "VISUAL"))
        sem_path = ed_pubdir / "semantic-editorial-review-v2.json"
        vis_path = ed_pubdir / "visual-review-v2.json"
        reved = self._run_fixture_editorial(
            root, "reviews",
            {"manuscript": str(ed_manuscript.relative_to(root)),
             "pdf_rel": str(ed_pdf.relative_to(root)),
             "sem_rel": str(sem_path.relative_to(root)),
             "vis_rel": str(vis_path.relative_to(root)),
             "det_checks": det_checks,
             "det_path": str(det_checks_path.relative_to(root)),
             "expected_sem": expected_sem, "expected_vis": expected_vis,
             "reviewer": "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T17:30:00+00:00"},
            tag)
        self.assertTrue(sem_path.is_file() and vis_path.is_file())
        self.assertGreaterEqual(reved.get("pages", 0), 1)
        fin = self._run_fixture_editorial(
            root, "finalize_activate",
            {"state": str(state_abs.relative_to(root)),
             "proposal": str(proposal_path.relative_to(root)),
             "staged_manifest": str(staged_manifest_path.relative_to(root)),
             "retention_manifest": str(staged["manifest_path"].relative_to(root)),
             "scope": str(staged["scope_path"].relative_to(root)),
             "det": str(det_checks_path.relative_to(root)),
             "sem": str(sem_path.relative_to(root)),
             "vis": str(vis_path.relative_to(root)),
             "rev_rel": str((root / staged["validated"]["witness"]["rev_rel"]).relative_to(root)),
             "recorded_at": "2026-10-28T18:00:00+00:00",
             "activated_at": "2026-10-28T19:00:00+00:00",
             "reason": "Synthetic editorial activation (explicit nongenuine fixture review)",
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2"},
            tag)
        self.assertEqual(fin.get("mode"), "VERSIONED_ACTIVE", fin)
        self.assertEqual(fin.get("family"), "PREARCH", fin)
        set_rel = fin.get("set_ref", {}).get("path")
        self.assertTrue(set_rel and (root / set_rel).is_file())
        # Retain editorial outputs for later independent review (unique dir).
        packet_base: Path | None = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            candidate = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if candidate.is_dir():
                packet_base = candidate / "full-lifecycle-v2-retained"
                break
        self.assertIsNotNone(packet_base)
        assert packet_base is not None
        from datetime import datetime as _dt, timezone as _tz
        ed_dest = packet_base / f"{tag}-{_dt.now(_tz.utc).strftime('%Y%m%dT%H%M%SZ')}"
        self.assertFalse(ed_dest.exists())
        ed_dest.mkdir(parents=True)
        for rel in (staged_manifest_path, proposal_path):
            (ed_dest / rel.name).write_bytes(rel.read_bytes())
        import shutil as _shutil
        _shutil.copytree(ed_pubdir, ed_dest / "publication")
        _write(ed_dest / "finalize-activate.json", fin)
        return {"root": root, "cfg": cfg, "state_abs": state_abs, "chain": chain,
                "witness": staged["validated"]["witness"],
                "staged": staged, "source_root": source_root,
                "proposal_path": proposal_path, "staged_manifest_path": staged_manifest_path,
                "set_rel": set_rel, "raw_dir": ed_dest, "fin": fin}

    def _thematic_to_editorial_staged(self, tag: str) -> dict:
        """THEMATIC editorial: P1 proposal → P2R capture → P2V → P3S staged4."""
        from scripts import survey_editorial_correction_proposal_v2 as proposal_mod
        from scripts import survey_editorial_retention_v2 as retention_mod
        from scripts import survey_editorial_current_authority_v2 as authority_mod
        validated = self._thematic_to_validated_draft(tag)
        root: Path = validated["root"]
        state_abs: Path = validated["state_abs"]
        chain = validated["chain"]
        source_root = validated["source_root"]
        archived_deriv = core.load_json(
            source_root / "publication" / "v2" / "interactive-semantic-publication-input.json")
        revised = copy.deepcopy(archived_deriv)
        revised["cover"] = dict(archived_deriv["cover"])
        revised["cover"]["deck"] = (archived_deriv["cover"]["deck"]
                                    + " Corrected: revised MATERIAL claim verified against retained Raw.")
        proposal_id = f"ed-{tag}"
        proposal_dir = (source_root / "publication" / "v2"
                        / "editorial-corrections" / proposal_id)
        proposal_dir.mkdir(parents=True, exist_ok=True)
        authored_path = proposal_dir / "authoring-input.json"
        _write(authored_path, revised)
        prepared = proposal_mod.prepare_proposal(root, state_abs, authored_path, proposal_id)
        _write(proposal_dir / "proposal.json", prepared["proposal"])
        proposed_reader = prepared.get("proposed_canonical") or prepared.get("proposed_reader")
        self.assertIsNotNone(proposed_reader)
        if isinstance(proposed_reader, (bytes, bytearray)):
            (proposal_dir / "reader-surface-input-v2.json").write_bytes(bytes(proposed_reader))
        else:
            _write(proposal_dir / "reader-surface-input-v2.json", proposed_reader)
        proposal_path = proposal_dir / "proposal.json"
        outcome = proposal_mod.validate_proposal(root, state_abs, proposal_path)
        self.assertEqual(outcome.get("result"), "REVIEW_REQUIRED", outcome)
        captured = retention_mod.capture_retention(root, state_abs, proposal_path)
        self.assertEqual(captured.get("result"), "RETAINED_SET_CAPTURED", captured)
        manifest_path = root / captured["manifest_path"]
        self.assertTrue(manifest_path.is_file())
        scope_path = self._write_editorial_scope_review(root, chain, prepared, tag)
        observed = authority_mod.observe_current_authority(
            root, state_abs, proposal_path, manifest_path, scope_path)
        self.assertEqual(observed.get("result"), "CURRENT_BASIS_OBSERVED_SCOPE_BOUND", observed)
        staged = self._run_fixture_p3s_materialize(
            root, state_abs, proposal_path, manifest_path, scope_path, tag)
        staged_manifest_path = staged["staged_manifest_path"]
        self.assertTrue(staged_manifest_path.is_file())
        return {"root": root, "cfg": validated["cfg"], "state_abs": state_abs, "chain": chain,
                "validated": validated, "source_root": source_root,
                "proposal_id": proposal_id, "proposal_path": proposal_dir / "proposal.json",
                "proposal_dir": proposal_dir, "manifest_path": manifest_path,
                "scope_path": scope_path, "staged_manifest_path": staged_manifest_path,
                "staged_raw_dir": staged["raw_dir"], "prepared": prepared,
                "captured": captured, "observed": observed}

    def _thematic_to_versioned_active(self, tag: str) -> dict:
        """THEMATIC editorial: prepare (real TinyTeX build) → reviews → finalize → VERSIONED_ACTIVE."""
        staged = self._thematic_to_editorial_staged(tag)
        root: Path = staged["root"]
        cfg: dict = staged["cfg"]
        state_abs: Path = staged["state_abs"]
        chain = staged["chain"]
        source_root = staged["source_root"]
        profile = core.load_json(chain["profile_path"])
        proposal_path = staged["proposal_path"]
        staged_manifest_path = staged["staged_manifest_path"]
        # THEMATIC requires exact section locations (not "main.tex"): derive from
        # the initial VALIDATED_DRAFT main.tex (same upstream sections preserved
        # by deck-only correction).
        from scripts import survey_reader_fidelity_v2 as fidelity
        _val_tex = (staged["validated"]["survey_root"] / "main.tex").read_text(encoding="utf-8")
        _blocks, _ = fidelity.parse_longform_blocks(_val_tex)
        _final_loc = None
        for _b in reversed(_blocks):
            if _b.kind == "SECTION" and _b.visible_chars >= 1:
                _final_loc = _b.canonical_location
                break
        self.assertIsNotNone(_final_loc, "validated main.tex must have nonempty section")
        manuscript_spec_path = staged["proposal_dir"] / "manuscript-spec.json"
        _write(manuscript_spec_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(proposal_path.relative_to(root)),
                             "sha256": _sha_file(proposal_path)},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": [_final_loc], "detail": "synthetic editorial requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T16:00:00Z",
        })
        from scripts.survey_editorial_publication_v2 import EXPECTED_ARGV_LUALATEX_BIBER
        toolchain_spec_path = staged["proposal_dir"] / "toolchain-spec.json"
        _write(toolchain_spec_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_TOOLCHAIN_SPEC_V1",
            "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
            "absolute_executable": "/home/eariver/.TinyTeX/bin/x86_64-linux/lualatex",
            "recipe": "lualatex-biber-lualatex",
            "argv": list(EXPECTED_ARGV_LUALATEX_BIBER),
            "env": {},
            "recorded_at": "2026-10-28T16:00:00Z",
        })
        prep = self._run_fixture_editorial(
            root, "prepare",
            {"state": str(state_abs.relative_to(root)),
             "proposal": str(proposal_path.relative_to(root)),
             "staged_manifest": str(staged_manifest_path.relative_to(root)),
             "manuscript_spec": str(manuscript_spec_path.relative_to(root)),
             "toolchain_spec": str(toolchain_spec_path.relative_to(root)),
             "recorded_at": "2026-10-28T16:30:00+00:00"},
            tag)
        ed_pubdir = staged["proposal_dir"] / "publication"
        ed_manuscript = root / prep["manuscript"]
        ed_pdf = ed_pubdir / "build" / "main.pdf"
        self.assertTrue(ed_manuscript.is_file())
        self.assertTrue(ed_pdf.is_file())
        ed_inspect = self._author_inspect_pdf(root, ed_pdf, tag, ed_pubdir)
        self.assertGreaterEqual(ed_inspect["page_count"], 1)
        det_dir = ed_pubdir / "deterministic"
        det_dir.mkdir(parents=True, exist_ok=True)
        det_results = {}
        for check_id in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT",
                         "SUBJECT_ENTITY_PROPERTY_BINDING", "EMPTY_WRAPPER_SUPPRESSION"):
            p = det_dir / f"{check_id.lower()}.json"
            _write(p, {"check_id": check_id, "status": "PASS"})
            det_results[check_id] = {"path": str(p.relative_to(root)), "sha256": _sha_file(p)}
        det_checks = [{"check_id": cid, "kind": "DETERMINISTIC", "status": "PASS",
                       "executor": "SYNTHETIC_FIXTURE_GENERAL_FULL_V2",
                       "evidence": f"synthetic editorial deterministic check {cid}",
                       "recorded_at": "2026-10-28T17:00:00Z", "result": det_results[cid]}
                      for cid in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT",
                                  "SUBJECT_ENTITY_PROPERTY_BINDING", "EMPTY_WRAPPER_SUPPRESSION")]
        det_checks_path = ed_pubdir / "deterministic-checks.json"
        _write(det_checks_path, {"checks": det_checks})
        from scripts import survey_reader_publication_v2 as reader
        expected_sem = sorted(reader._expected_review_checks(root, profile, "SEMANTIC_EDITORIAL"))
        expected_vis = sorted(reader._expected_review_checks(root, profile, "VISUAL"))
        sem_path = ed_pubdir / "semantic-editorial-review-v2.json"
        vis_path = ed_pubdir / "visual-review-v2.json"
        # LONGFORM evidence (same as validated_draft, NOT generic main.tex):
        # ARCHITECTURE_CONTENT_FIDELITY → package markers,
        # LONGFORM_TECHNICAL_DEPTH → package + density,
        # FINAL_SYNTHESIS_QUALITY → final_loc + role + package.
        _pkg = {"package:pkg-core"}
        _dens = set()
        if ed_inspect["page_count"] < 8:
            _dens = {f"page-plan:{ed_inspect['page_count']}/8",
                     "density-review:below-target-substantive"}
        _sem = []
        for _cid in expected_sem:
            if _cid == "ARCHITECTURE_CONTENT_FIDELITY":
                _ev = sorted(_pkg)
            elif _cid == "LONGFORM_TECHNICAL_DEPTH":
                _ev = sorted(_pkg | _dens)
            elif _cid == "FINAL_SYNTHESIS_QUALITY":
                _ev = sorted({_final_loc, "reader-role:final-synthesis", "package:pkg-core"})
            else:
                _ev = ["main.tex"]
            _sem.append({"check_id": _cid, "status": "PASS",
                         "detail": f"synthetic explicitly-nongenuine {_cid}",
                         "evidence_locations": _ev})
        _vis = []
        for _cid in expected_vis:
            if _cid == "LONGFORM_MIXED_LAYOUT":
                _evv = ["reader-layout:wide-surfaces-full-width",
                        "reader-layout:references-one-column",
                        "reader-layout:balanced-two-column-narrative"]
            else:
                _evv = ["main.pdf"]
            _vis.append({"check_id": _cid, "status": "PASS",
                         "detail": f"synthetic explicitly-nongenuine {_cid}",
                         "evidence_locations": _evv})
        reved = self._run_fixture_editorial(
            root, "reviews_explicit",
            {"manuscript": str(ed_manuscript.relative_to(root)),
             "pdf_rel": str(ed_pdf.relative_to(root)),
             "sem_rel": str(sem_path.relative_to(root)),
             "vis_rel": str(vis_path.relative_to(root)),
             "det_checks": det_checks,
             "det_path": str(det_checks_path.relative_to(root)),
             "sem_checks": _sem, "vis_checks": _vis,
             "reviewer": "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T17:30:00+00:00"},
            tag)
        self.assertTrue(sem_path.is_file() and vis_path.is_file())
        fin = self._run_fixture_editorial(
            root, "finalize_activate",
            {"state": str(state_abs.relative_to(root)),
             "proposal": str(proposal_path.relative_to(root)),
             "staged_manifest": str(staged_manifest_path.relative_to(root)),
             "retention_manifest": str(staged["manifest_path"].relative_to(root)),
             "scope": str(staged["scope_path"].relative_to(root)),
             "det": str(det_checks_path.relative_to(root)),
             "sem": str(sem_path.relative_to(root)),
             "vis": str(vis_path.relative_to(root)),
             "rev_rel": str((root / staged["validated"]["witness"]["rev_rel"]).relative_to(root)),
             "recorded_at": "2026-10-28T18:00:00+00:00",
             "activated_at": "2026-10-28T19:00:00+00:00",
             "reason": "Synthetic editorial activation (explicit nongenuine fixture review)",
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2"},
            tag)
        self.assertEqual(fin.get("mode"), "VERSIONED_ACTIVE", fin)
        self.assertEqual(fin.get("family"), "PREARCH", fin)
        set_rel = fin.get("set_ref", {}).get("path")
        self.assertTrue(set_rel and (root / set_rel).is_file())
        packet_base: Path | None = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            candidate = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if candidate.is_dir():
                packet_base = candidate / "full-lifecycle-v2-retained"
                break
        self.assertIsNotNone(packet_base)
        assert packet_base is not None
        from datetime import datetime as _dt2, timezone as _tz2
        ed_dest = packet_base / f"{tag}-{_dt2.now(_tz2.utc).strftime('%Y%m%dT%H%M%SZ')}"
        self.assertFalse(ed_dest.exists())
        ed_dest.mkdir(parents=True)
        import shutil as _shutil2
        _shutil2.copytree(ed_pubdir, ed_dest / "publication")
        _write(ed_dest / "finalize-activate.json", fin)
        return {"root": root, "cfg": cfg, "state_abs": state_abs, "chain": chain,
                "witness": staged["validated"]["witness"],
                "staged": staged, "source_root": source_root,
                "proposal_path": proposal_path, "staged_manifest_path": staged_manifest_path,
                "set_rel": set_rel, "raw_dir": ed_dest, "fin": fin}

    def test_weekly_editorial_finalize_activate(self) -> None:
        """WEEKLY editorial: prepare (real TinyTeX build) → external reviews →
        finalize set → activate → VERSIONED_ACTIVE → public readback."""
        activated = self._weekly_to_versioned_active("weekly-full-ed-pub-v2")
        self.assertTrue((activated["root"] / activated["set_rel"]).is_file())

    def test_weekly_renewal_u_reuse_targets(self) -> None:
        """WEEKLY renewal U: REUSE_TARGETS on VERSIONED_ACTIVE → normal release path."""
        from scripts import survey_versioned_renewal_v2 as renewal
        from scripts import survey_agent_control_v2 as agent
        activated = self._weekly_to_versioned_active("weekly-full-rel-u-v2")
        root: Path = activated["root"]
        cfg: dict = activated["cfg"]
        state_abs: Path = activated["state_abs"]
        chain = activated["chain"]
        out = renewal.prepare_renewal(
            root, state_abs, "ren-weekly-u-v2", "REUSE_TARGETS",
            None, None, "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
            datetime(2026, 10, 28, 20, 0, 0, tzinfo=timezone.utc))
        self.assertIn(out.get("result"), ("PREPARED", "ADOPTED", "U_PREPARED", "PREPARED_U"), out)

    def _run_fixture_renewal(self, root: Path, op: str, payload: dict,
                               tag: str) -> dict:
        """Run one renewal op in a fresh fixture-code subprocess (fixture binding)."""
        import json as _json
        driver_lines = [
            "import json, sys",
            "from pathlib import Path",
            "from datetime import datetime, timezone",
            "root = Path(sys.argv[1]).resolve()",
            "args = json.loads(sys.argv[2])",
            "op = args['op']",
            "from scripts import survey_versioned_renewal_v2 as high",
            "from scripts import survey_versioned_renewal_source_v2 as srcmod",
            "from scripts import survey_production_v2 as core",
            "from scripts import survey_publication_set_v2 as setmod",
            "out = {}",
            "if op == 'u_prepare_finalize':",
            "    prep = high.prepare_renewal(root, args['state'], args['renewal_id'], 'REUSE_TARGETS', args['manuscript_spec'], None, args['executor'], datetime.fromisoformat(args['recorded_at']))",
            "    basis_rel = prep['basis_path']",
            "    fin = high.finalize_renewal(root, args['state'], basis_rel, args['checks'], None, None, args['executor'], datetime.fromisoformat(args['finalized_at']))",
            "    proof_rel = basis_rel.replace('renewal-basis.json', 'renewal-source-proof.json')",
            "    out = {'basis': basis_rel, 'finalize': {k: fin[k] for k in ('receipt_path','build_record_path','bundle_path','gate_path','candidate_path','set_path','proof_path') if k in fin}, 'proof': proof_rel}",
            "elif op == 'u_activate':",
            "    act = high.activate_renewal(root, args['state'], args['set_path'], args['reason'], args['executor'], datetime.fromisoformat(args['recorded_at']))",
            "    st2 = core.load_json(root / args['state'])",
            "    sel2 = setmod.resolve_publication_selection(root, core.load_json(root / core.DEFAULT_CONFIG), st2)",
            "    out = {'activate': act, 'mode': sel2.get('mode')}",
            "elif op == 'u_verify':",
            "    out = srcmod.verify_renewal_source_proof(root, args['basis'], args['proof'])",
            "    out = {'CURRENT_PROOF_VALID': out.get('CURRENT_PROOF_VALID'), 'keys': sorted(out.keys())}",
            "elif op == 'c_prepare':",
            "    prep = high.prepare_renewal(root, args['state'], args['renewal_id'], 'RENDER_TARGETS', args['manuscript_spec'], args['toolchain_spec'], args['executor'], datetime.fromisoformat(args['recorded_at']))",
            "    out = {'basis': prep['basis_path']}",
            "elif op == 'c_targets':",
            "    tgt = high.prepare_renewal_targets(root, args['basis'], args['executor'], datetime.fromisoformat(args['recorded_at']))",
            "    out = {'proof': tgt['proof_path'], 'receipt': tgt['receipt_path'], 'build_record': tgt['build_record_path'], 'manuscript': tgt['manuscript_path'], 'trio': tgt['trio_paths']}",
            "elif op == 'c_finalize':",
            "    fin = high.finalize_renewal(root, args['state'], args['basis'], args['checks'], args['semantic'], args['visual'], args['executor'], datetime.fromisoformat(args['recorded_at']))",
            "    out = {'set': fin['set_path'], 'proof': fin['proof_path'], 'receipt': fin['receipt_path'], 'candidate': fin['candidate_path']}",
            "elif op == 'c_verify':",
            "    out = srcmod.verify_renewal_source_proof(root, args['basis'], args['proof'])",
            "    out = {'CURRENT_PROOF_VALID': out.get('CURRENT_PROOF_VALID'), 'keys': sorted(out.keys())}",
            "elif op == 'c_activate':",
            "    act = high.activate_renewal(root, args['state'], args['set_path'], args['reason'], args['executor'], datetime.fromisoformat(args['recorded_at']))",
            "    st2 = core.load_json(root / args['state'])",
            "    sel2 = setmod.resolve_publication_selection(root, core.load_json(root / core.DEFAULT_CONFIG), st2)",
            "    out = {'activate': act, 'mode': sel2.get('mode')}",
            "else:",
            "    raise SystemExit('unknown renewal op')",
            "print(json.dumps(out))",
        ]
        proc = subprocess.Popen(
            [sys.executable, "-c", "\n".join(driver_lines), str(root),
             _json.dumps({"op": op, **payload})],
            cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        pid = proc.pid
        self.assertIsInstance(pid, int)
        try:
            out_text, err_text = proc.communicate(timeout=900)
        except subprocess.TimeoutExpired:
            proc.kill()
            out_text, err_text = proc.communicate()
            self.fail(f"renewal fixture subprocess timed out (pid {pid}, op {op})")
        packet_base: Path | None = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            candidate = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if candidate.is_dir():
                packet_base = candidate / "full-lifecycle-v2-retained"
                break
        self.assertIsNotNone(packet_base, "packet evidence dir must exist")
        assert packet_base is not None
        run_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        dest = packet_base / f"{tag}-renew-{op}-{run_stamp}"
        self.assertFalse(dest.exists(), "run dir must be run-unique")
        dest.mkdir(parents=True)
        (dest / "stdout.txt").write_text(out_text, encoding="utf-8")
        (dest / "stderr.txt").write_text(err_text, encoding="utf-8")
        (dest / "meta.json").write_text(_json.dumps(
            {"pid": pid, "exit": proc.returncode, "op": op}, indent=2, sort_keys=True) + "\n",
            encoding="utf-8")
        self.assertEqual(proc.returncode, 0,
                         f"renewal fixture op {op} must succeed (pid {pid}): {err_text[-3000:]}")
        import json as _json_out
        return _json_out.loads(out_text.strip().splitlines()[-1])

    def _commit_new_tool_epoch(self, root: Path, tag: str, note: str) -> tuple[str, str]:
        """Commit a new meaningful fixture tool epoch (genuine SHA change).

        Writes a synthetic renewal-intent record (non-closure path, never a
        tool file) then commits ALL working-tree changes (including the
        editorial VERSIONED_ACTIVE State) with process-scoped identity.
        New HEAD differs from prior epoch, satisfying U REUSED_BUILD
        old != new while preserving G76 CURRENT closure (70 tool files
        untouched). No empty commits, no global Git config, no alternates.
        """
        from tests import dm022_lifecycle_fixture_v2 as fix
        intent_path = root / "sources" / f"renewal-tool-epoch-{tag}.json"
        _write(intent_path, {
            "schema_version": "2.0-rc1",
            "kind": "SYNTHETIC_RENEWAL_TOOL_EPOCH_INTENT_V1",
            "tag": tag,
            "note": note,
            "reviewer": "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
            "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
            "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "closure_preserved": "G76 70 tool files untouched",
        })
        old_head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=str(root),
            capture_output=True, text=True, timeout=120).stdout.strip()
        new_head, new_tree = fix.fixture_commit(
            root, f"Synthetic G76 renewal tool epoch ({tag}): {note}")
        self.assertNotEqual(new_head, old_head, "new tool epoch must differ (genuine SHA change)")
        self.assertEqual(len(new_head), 40)
        return new_head, new_tree

    def _run_fixture_renewal_release(self, root: Path, state_abs: Path,
                                     candidate_rel: str, tag: str) -> dict:
        """Run renewal Preview→Freeze→Release in fixture-code subprocess.

        All agent/publication validations (including renewal manuscript
        Layer-B readback with strict module-root binding) execute with
        fixture-bound modules (cwd=fixture root). Reviews are built
        inside the subprocess via the same CORE_STAGE_CONTRACT logic as
        _stage_reviews_for. Returns freeze/merge/release rel paths.
        """
        import json as _json
        driver_lines = [
            "import json, sys, subprocess",
            "from pathlib import Path",
            "from datetime import datetime, timezone",
            "root = Path(sys.argv[1]).resolve()",
            "args = json.loads(sys.argv[2])",
            "from scripts import survey_agent_control_v2 as agent",
            "from scripts import survey_publication_v2 as publication",
            "from scripts import survey_production_v2 as core",
            "state_rel = args['state']",
            "state_abs = root / state_rel",
            "cfg = core.load_json(root / core.DEFAULT_CONFIG)",
            "state = core.load_json(state_abs)",
            "profile_path = root / state['profile']['path']",
            "profile = core.load_json(profile_path)",
            "source_root = root / profile['paths']['source_root']",
            "cand_rel = args['candidate']",
            "cand_abs = root / cand_rel",
            "# candidate reviews (same CORE_STAGE_CONTRACT shape as helper)",
            "stage = cfg['orchestration']['stage_plan'][state['lifecycle_state']]",
            "art_rows = [{'name': 'publication-candidate', 'path': cand_rel, 'sha256': core.sha256_file(cand_abs)}]",
            "res_path = source_root / 'reviews' / (args['tag'] + '-candidate-core.json')",
            "res_path.parent.mkdir(parents=True, exist_ok=True)",
            "core.write_json(res_path, {'schema_version': '2.0-rc1', 'check_id': 'CORE_STAGE_CONTRACT', 'status': 'PASS', 'issue_id': state['issue_id'], 'from_state': state['lifecycle_state'], 'to_state': stage['next_state'], 'production_state': {'path': state_rel, 'sha256': core.sha256_file(state_abs)}, 'production_profile': {'path': str(profile_path.relative_to(root)), 'sha256': core.sha256_file(profile_path)}, 'implementation_commit_sha': core.repository_commit_sha(root), 'contract': core.contract_identity(root, cfg, state['research_profile'], state['publication_profile']), 'artifacts': art_rows, 'recorded_at': '2026-10-28T23:00:00Z'})",
            "revs_path = source_root / 'reviews' / (args['tag'] + '-candidate-reviews.json')",
            "core.write_json(revs_path, {'reviews': [{'check_id': 'CORE_STAGE_CONTRACT', 'kind': 'DETERMINISTIC', 'executor': 'synthetic-full-lifecycle-fixture', 'evidence': 'reviewed the exact stage outputs', 'result_path': str(res_path.relative_to(root))}]})",
            "cand_cp = agent.build_stage_checkpoint(root, cfg, state_abs, {'publication-candidate': cand_abs}, revs_path, 'Renewed candidate staged (synthetic independent reasoning).', datetime(2026,10,28,23,0,0,tzinfo=timezone.utc))",
            "cand_up = agent.advance_with_checkpoint(root, cfg, state_abs, cand_cp)",
            "assert cand_up['lifecycle_state'] == 'RELEASE_CANDIDATE', cand_up",
            "agent.approve_publication_preview(root, cfg, state_abs, 'SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2', datetime(2026,10,29,0,0,0,tzinfo=timezone.utc), 'synthetic-full-v2-renewal-preview')",
            "freeze_path = source_root / 'publication' / 'v2' / 'freeze-record-v2.json'",
            "manifest_path = source_root / 'publication' / 'v2' / 'release-manifest-v2.json'",
            "prev_path = core.load_json(state_abs)['human_gate_provenance']['publication_preview']['path']",
            "publication.build_freeze(root, cand_abs, root / prev_path, datetime(2026,10,29,1,0,0,tzinfo=timezone.utc), freeze_path, manifest_path)",
            "ren_cand = core.load_json(cand_abs)",
            "ren_vis_rel = ren_cand['visual_review']['path']",
            "ren_vis_abs = root / ren_vis_rel",
            "assert ren_vis_abs.is_file(), ren_vis_rel",
            "# freeze reviews",
            "state2 = core.load_json(state_abs)",
            "stage2 = cfg['orchestration']['stage_plan'][state2['lifecycle_state']]",
            "freeze_rows = [{'name': 'freeze-record', 'path': str(freeze_path.relative_to(root)), 'sha256': core.sha256_file(freeze_path)}, {'name': 'release-manifest', 'path': str(manifest_path.relative_to(root)), 'sha256': core.sha256_file(manifest_path)}, {'name': 'visual-review-record', 'path': ren_vis_rel, 'sha256': core.sha256_file(ren_vis_abs)}]",
            "fres_path = source_root / 'reviews' / (args['tag'] + '-freeze-core.json')",
            "core.write_json(fres_path, {'schema_version': '2.0-rc1', 'check_id': 'CORE_STAGE_CONTRACT', 'status': 'PASS', 'issue_id': state2['issue_id'], 'from_state': state2['lifecycle_state'], 'to_state': stage2['next_state'], 'production_state': {'path': state_rel, 'sha256': core.sha256_file(state_abs)}, 'production_profile': {'path': str(profile_path.relative_to(root)), 'sha256': core.sha256_file(profile_path)}, 'implementation_commit_sha': core.repository_commit_sha(root), 'contract': core.contract_identity(root, cfg, state2['research_profile'], state2['publication_profile']), 'artifacts': freeze_rows, 'recorded_at': '2026-10-29T02:00:00Z'})",
            "frevs_path = source_root / 'reviews' / (args['tag'] + '-freeze-reviews.json')",
            "core.write_json(frevs_path, {'reviews': [{'check_id': 'CORE_STAGE_CONTRACT', 'kind': 'DETERMINISTIC', 'executor': 'synthetic-full-lifecycle-fixture', 'evidence': 'reviewed freeze outputs', 'result_path': str(fres_path.relative_to(root))}]})",
            "freeze_cp = agent.build_stage_checkpoint(root, cfg, state_abs, {'freeze-record': freeze_path, 'release-manifest': manifest_path, 'visual-review-record': ren_vis_abs}, frevs_path, 'Renewed freeze staged (synthetic independent reasoning).', datetime(2026,10,29,2,0,0,tzinfo=timezone.utc))",
            "freeze_up = agent.advance_with_checkpoint(root, cfg, state_abs, freeze_cp)",
            "assert freeze_up['lifecycle_state'] == 'FROZEN', freeze_up",
            "merge_path = source_root / 'publication' / 'v2' / 'merge-verification-v2.json'",
            "release_path = source_root / 'publication' / 'v2' / 'release-record-v2.json'",
            "head = subprocess.run(['git','rev-parse','HEAD'], cwd=str(root), capture_output=True, text=True, check=True).stdout.strip()",
            "publication.build_merge_verification(root, manifest_path, head, datetime(2026,10,29,3,0,0,tzinfo=timezone.utc), merge_path)",
            "publication.build_release_record(root, manifest_path, merge_path, datetime(2026,10,29,4,0,0,tzinfo=timezone.utc), 'synthetic-full-v2-renewal-release', release_path)",
            "print(json.dumps({'freeze': str(freeze_path.relative_to(root)), 'manifest': str(manifest_path.relative_to(root)), 'merge': str(merge_path.relative_to(root)), 'release': str(release_path.relative_to(root)), 'lifecycle': core.load_json(state_abs)['lifecycle_state']}))",
        ]
        proc = subprocess.Popen(
            [sys.executable, "-c", "\n".join(driver_lines), str(root),
             _json.dumps({"state": str(state_abs.relative_to(root)),
                          "candidate": candidate_rel, "tag": tag})],
            cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        pid = proc.pid
        self.assertIsInstance(pid, int)
        try:
            out_text, err_text = proc.communicate(timeout=900)
        except subprocess.TimeoutExpired:
            proc.kill()
            out_text, err_text = proc.communicate()
            self.fail(f"renewal release fixture subprocess timed out (pid {pid})")
        packet_base: Path | None = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            candidate = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if candidate.is_dir():
                packet_base = candidate / "full-lifecycle-v2-retained"
                break
        self.assertIsNotNone(packet_base, "packet evidence dir must exist")
        assert packet_base is not None
        run_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        dest = packet_base / f"{tag}-renew-release-{run_stamp}"
        self.assertFalse(dest.exists(), "run dir must be run-unique")
        dest.mkdir(parents=True)
        (dest / "stdout.txt").write_text(out_text, encoding="utf-8")
        (dest / "stderr.txt").write_text(err_text, encoding="utf-8")
        (dest / "meta.json").write_text(_json.dumps(
            {"pid": pid, "exit": proc.returncode, "op": "renew_release"}, indent=2, sort_keys=True) + "\n",
            encoding="utf-8")
        self.assertEqual(proc.returncode, 0,
                         f"renewal release fixture op must succeed (pid {pid}): {err_text[-3000:]}")
        import json as _json_out
        return _json_out.loads(out_text.strip().splitlines()[-1])

    def _run_fixture_final_checks(self, root: Path, state_abs: Path,
                                  rev_rel: str, tag: str) -> dict:
        """Final RELEASED + PREARCH + wrong-role checks in fixture subprocess (module-root binding)."""
        import json as _json
        driver_lines = [
            "import json, sys",
            "from pathlib import Path",
            "root = Path(sys.argv[1]).resolve()",
            "args = json.loads(sys.argv[2])",
            "from scripts import survey_agent_control_v2 as agent",
            "from scripts import survey_production_v2 as core",
            "from scripts import survey_prearchitecture_acceptance_v2 as high",
            "from scripts import survey_publication_set_v2 as pubset",
            "import hashlib as _hl",
            "state_abs = root / args['state']",
            "st = core.load_json(state_abs)",
            "cfg = core.load_json(root / core.DEFAULT_CONFIG)",
            "errs = agent.validate_agent_state(root, cfg, st)",
            "rb = high.readback_revision(root, state_abs, root / args['rev'])",
            "fam = rb['research_acceptance']['family']",
            "_pp = root / args['rev'] / 'checkpoint' / 'record.json'",
            "_sha = _hl.sha256(_pp.read_bytes()).hexdigest()",
            "_wr1 = _wr2 = 'NOT_RAISED'",
            "try:",
            "    pubset.resolve_publication_mode(root, {}, {'publication_revalidation_provenance': {'path': str(_pp.relative_to(root)), 'sha256': _sha}})",
            "except ValueError as _e:",
            "    _wr1 = str(_e)",
            "try:",
            "    pubset.validate_activation_record(root, _pp.relative_to(root))",
            "except ValueError as _e:",
            "    _wr2 = str(_e)",
            "print(json.dumps({'lifecycle': st.get('lifecycle_state'), 'terminal': st.get('terminal_reason'), 'errors': errs, 'family': fam, 'wr1': _wr1, 'wr2': _wr2}))",
        ]
        proc = subprocess.Popen(
            [sys.executable, "-c", "\n".join(driver_lines), str(root),
             _json.dumps({"state": str(state_abs.relative_to(root)), "rev": rev_rel})],
            cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        pid = proc.pid
        self.assertIsInstance(pid, int)
        try:
            out_text, err_text = proc.communicate(timeout=300)
        except subprocess.TimeoutExpired:
            proc.kill()
            out_text, err_text = proc.communicate()
            self.fail(f"final checks fixture subprocess timed out (pid {pid})")
        packet_base: Path | None = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            candidate = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if candidate.is_dir():
                packet_base = candidate / "full-lifecycle-v2-retained"
                break
        self.assertIsNotNone(packet_base)
        assert packet_base is not None
        run_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        dest = packet_base / f"{tag}-final-checks-{run_stamp}"
        self.assertFalse(dest.exists())
        dest.mkdir(parents=True)
        (dest / "stdout.txt").write_text(out_text, encoding="utf-8")
        (dest / "stderr.txt").write_text(err_text, encoding="utf-8")
        (dest / "meta.json").write_text(_json.dumps(
            {"pid": pid, "exit": proc.returncode}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        self.assertEqual(proc.returncode, 0,
                         f"final checks fixture op must succeed (pid {pid}): {err_text[-3000:]}")
        import json as _json_out
        out = _json_out.loads(out_text.strip().splitlines()[-1])
        self.assertEqual(out.get("errors"), [], out)
        self.assertEqual(out.get("lifecycle"), "RELEASED", out)
        self.assertEqual(out.get("family"), "PREARCH", out)
        self.assertIn("DM022_WRONG_FAMILY", out.get("wr1", ""), out)
        self.assertIn("DM022_WRONG_FAMILY", out.get("wr2", ""), out)
        return out

    def test_weekly_renewal_u_reuse_targets(self) -> None:
        """WEEKLY renewal U on VERSIONED_ACTIVE: prepare → finalize → CURRENT proof."""
        from scripts import survey_versioned_renewal_v2 as renewal
        activated = self._weekly_to_versioned_active("weekly-full-ren-u-v2")
        root: Path = activated["root"]
        cfg: dict = activated["cfg"]
        state_abs: Path = activated["state_abs"]
        chain = activated["chain"]
        source_root: Path = activated["source_root"]
        # Renewal manuscript spec (pinned input; same editorial shape).
        ren_spec_path = activated["staged"]["proposal_dir"] / "renewal-manuscript-spec.json"
        _write(ren_spec_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(activated["staged"]["proposal_path"].relative_to(root)),
                             "sha256": _sha_file(activated["staged"]["proposal_path"])},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic renewal requirement"},
                {"requirement_id": "WEEKLY_COMMUNITY_MOVEMENT", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic renewal requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        # Fresh renewal checks: re-hash the live editorial QA result files
        # (same pattern as renewal U: exact clone bytes reinspected).
        ed_pubdir = activated["staged"]["proposal_dir"] / "publication"
        ed_det = core.load_json(ed_pubdir / "deterministic-checks.json")["checks"]
        ren_checks = []
        for row in ed_det:
            live = root / row["result"]["path"]
            self.assertTrue(live.is_file(), f"QA result file missing: {row['result']['path']}")
            ren_checks.append({
                "check_id": row["check_id"], "kind": "DETERMINISTIC", "status": "PASS",
                "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
                "evidence": f"Exact clone bytes reinspected: {row['result']['path']}",
                "recorded_at": "2026-10-28T20:30:00+00:00",
                "result": {"path": row["result"]["path"],
                           "sha256": hashlib.sha256(live.read_bytes()).hexdigest()}})
        ren_checks_path = ed_pubdir / "renewal-checks.json"
        _write(ren_checks_path, {"checks": ren_checks})
        # Genuine new tool epoch (same G76 closure, new meaningful commit):
        # U REUSED_BUILD requires old != new. Commit editorial
        # VERSIONED_ACTIVE + renewal intent as new fixture HEAD.
        new_head, _ = self._commit_new_tool_epoch(
            root, "weekly-full-ren-u-v2",
            "VERSIONED_ACTIVE editorial + U renewal intent, G76 closure preserved")
        prep = self._run_fixture_renewal(
            root, "u_prepare_finalize",
            {"state": str(state_abs.relative_to(root)),
             "renewal_id": "ren-weekly-u-v2",
             "manuscript_spec": str(ren_spec_path.relative_to(root)),
             "checks": str(ren_checks_path.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:00:00+00:00",
             "finalized_at": "2026-10-28T21:00:00+00:00"},
            "weekly-full-ren-u-v2")
        for key in ("receipt_path", "build_record_path", "bundle_path",
                    "gate_path", "candidate_path", "set_path", "proof_path"):
            self.assertIn(key, prep["finalize"], key)
            self.assertTrue((root / prep["finalize"][key]).is_file(), key)
        vrfy = self._run_fixture_renewal(
            root, "u_verify",
            {"basis": prep["basis"], "proof": prep["proof"]},
            "weekly-full-ren-u-v2")
        self.assertTrue(vrfy.get("CURRENT_PROOF_VALID"), vrfy)
        # Renewal activation → VERSIONED_ACTIVE with the renewal record.
        act = self._run_fixture_renewal(
            root, "u_activate",
            {"state": str(state_abs.relative_to(root)),
             "set_path": prep["finalize"]["set_path"],
             "reason": "Synthetic versioned renewal activation (explicit nongenuine fixture review)",
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T22:00:00+00:00"},
            "weekly-full-ren-u-v2")
        self.assertEqual(act.get("mode"), "VERSIONED_ACTIVE", act)
        # Normal Preview → Freeze → Release on the renewed active set
        # (fixture-bound subprocess for Layer-B module-root binding).
        rel_info = self._run_fixture_renewal_release(
            root, state_abs, prep["finalize"]["candidate_path"],
            "weekly-full-ren-u-v2")
        self.assertEqual(rel_info.get("lifecycle"), "FROZEN", rel_info)
        merge_path = root / rel_info["merge"]
        release_path = root / rel_info["release"]
        freeze_path = root / rel_info["freeze"]
        manifest_path = root / rel_info["manifest"]
        rel_proc = subprocess.Popen(
            [sys.executable, "-m", "scripts.survey_release_checkpoint_v2",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--merge-verification", str(merge_path.relative_to(root)),
             "--release-record", str(release_path.relative_to(root))],
            cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True)
        rel_pid = rel_proc.pid
        self.assertIsInstance(rel_pid, int)
        try:
            rel_out, rel_err = rel_proc.communicate(timeout=300)
        except subprocess.TimeoutExpired:
            rel_proc.kill()
            rel_out, rel_err = rel_proc.communicate()
            self.fail(f"release-checkpoint CLI timed out (pid {rel_pid}) after renewal U")
        self.assertEqual(rel_proc.returncode, 0,
                         f"release-checkpoint CLI must succeed post-renewal (pid {rel_pid}): {rel_err[-2000:]}")
        self.assertEqual(core.load_json(state_abs)["lifecycle_state"], "RELEASED")
        from scripts import survey_agent_control_v2 as agent
        self.assertEqual(agent.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        rb = high.readback_revision(root, state_abs, root / activated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")

    def test_thematic_editorial_finalize_activate(self) -> None:
        """THEMATIC editorial: prepare (real TinyTeX) → reviews → finalize → VERSIONED_ACTIVE (before Preview)."""
        activated = self._thematic_to_versioned_active("thematic-full-ed-pub-v2")
        self.assertTrue((activated["root"] / activated["set_rel"]).is_file())
        self.assertEqual(activated["fin"].get("mode"), "VERSIONED_ACTIVE")
        self.assertEqual(activated["fin"].get("family"), "PREARCH")

    def test_thematic_renewal_u_before_preview(self) -> None:
        """THEMATIC renewal U on VERSIONED_ACTIVE: prepare → finalize → CURRENT proof → activate (before Preview)."""
        activated = self._thematic_to_versioned_active("thematic-full-ren-u-v2")
        root: Path = activated["root"]
        state_abs: Path = activated["state_abs"]
        chain = activated["chain"]
        from scripts import survey_reader_fidelity_v2 as fidelity2
        _vtex2 = (activated["staged"]["validated"]["survey_root"] / "main.tex").read_text(encoding="utf-8")
        _blks2, _ = fidelity2.parse_longform_blocks(_vtex2)
        _floc2 = None
        for _b2 in reversed(_blks2):
            if _b2.kind == "SECTION" and _b2.visible_chars >= 1:
                _floc2 = _b2.canonical_location
                break
        self.assertIsNotNone(_floc2)
        ren_spec_path = activated["staged"]["proposal_dir"] / "renewal-manuscript-spec.json"
        _write(ren_spec_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(activated["staged"]["proposal_path"].relative_to(root)),
                             "sha256": _sha_file(activated["staged"]["proposal_path"])},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": [_floc2], "detail": "synthetic renewal requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        ed_pubdir = activated["staged"]["proposal_dir"] / "publication"
        ed_det = core.load_json(ed_pubdir / "deterministic-checks.json")["checks"]
        ren_checks = []
        for row in ed_det:
            live = root / row["result"]["path"]
            self.assertTrue(live.is_file())
            ren_checks.append({
                "check_id": row["check_id"], "kind": "DETERMINISTIC", "status": "PASS",
                "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
                "evidence": f"Exact clone bytes reinspected: {row['result']['path']}",
                "recorded_at": "2026-10-28T20:30:00+00:00",
                "result": {"path": row["result"]["path"],
                           "sha256": hashlib.sha256(live.read_bytes()).hexdigest()}})
        ren_checks_path = ed_pubdir / "renewal-checks.json"
        _write(ren_checks_path, {"checks": ren_checks})
        # Artifact HEAD advance (NOT genuine changed tool — documented as such;
        # genuine G71→G76 control is separate with real delta).
        new_head, _ = self._commit_new_tool_epoch(
            root, "thematic-full-ren-u-v2",
            "VERSIONED_ACTIVE editorial + U renewal intent, G76 closure preserved (artifact advance, NOT genuine tool change)")
        prep = self._run_fixture_renewal(
            root, "u_prepare_finalize",
            {"state": str(state_abs.relative_to(root)),
             "renewal_id": "ren-thematic-u-v2",
             "manuscript_spec": str(ren_spec_path.relative_to(root)),
             "checks": str(ren_checks_path.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:00:00+00:00",
             "finalized_at": "2026-10-28T21:00:00+00:00"},
            "thematic-full-ren-u-v2")
        vrfy = self._run_fixture_renewal(
            root, "u_verify",
            {"basis": prep["basis"], "proof": prep["proof"]},
            "thematic-full-ren-u-v2")
        self.assertTrue(vrfy.get("CURRENT_PROOF_VALID"), vrfy)
        act = self._run_fixture_renewal(
            root, "u_activate",
            {"state": str(state_abs.relative_to(root)),
             "set_path": prep["finalize"]["set_path"],
             "reason": "Synthetic versioned renewal activation (explicit nongenuine fixture review)",
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T22:00:00+00:00"},
            "thematic-full-ren-u-v2")
        self.assertEqual(act.get("mode"), "VERSIONED_ACTIVE", act)
        rb = high.readback_revision(root, state_abs, root / activated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")

    def test_weekly_renewal_c_before_preview(self) -> None:
        """WEEKLY renewal C on VERSIONED_ACTIVE: new build + new reviews (exact new paths) → CURRENT proof → activate (before Preview)."""
        activated = self._weekly_to_versioned_active("weekly-full-ren-c-v2")
        root: Path = activated["root"]
        state_abs: Path = activated["state_abs"]
        chain = activated["chain"]
        # Artifact HEAD advance (NOT genuine changed tool — documented as such).
        self._commit_new_tool_epoch(
            root, "weekly-full-ren-c-v2",
            "VERSIONED_ACTIVE editorial + C renewal intent, G76 closure preserved (artifact advance, NOT genuine tool change)")
        # Manuscript + toolchain specs for C (new build).
        ren_spec_path = activated["staged"]["proposal_dir"] / "renewal-c-manuscript-spec.json"
        _write(ren_spec_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(activated["staged"]["proposal_path"].relative_to(root)),
                             "sha256": _sha_file(activated["staged"]["proposal_path"])},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic renewal requirement"},
                {"requirement_id": "WEEKLY_COMMUNITY_MOVEMENT", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic renewal requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        from scripts.survey_editorial_publication_v2 import EXPECTED_ARGV_LUALATEX_BIBER
        toolchain_path = activated["staged"]["proposal_dir"] / "renewal-c-toolchain-spec.json"
        _write(toolchain_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_TOOLCHAIN_SPEC_V1",
            "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
            "absolute_executable": "/home/eariver/.TinyTeX/bin/x86_64-linux/lualatex",
            "recipe": "lualatex-biber-lualatex",
            "argv": list(EXPECTED_ARGV_LUALATEX_BIBER),
            "env": {},
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        prep = self._run_fixture_renewal(
            root, "c_prepare",
            {"state": str(state_abs.relative_to(root)),
             "renewal_id": "ren-weekly-c-v2",
             "manuscript_spec": str(ren_spec_path.relative_to(root)),
             "toolchain_spec": str(toolchain_path.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:00:00+00:00"},
            "weekly-full-ren-c-v2")
        tgt = self._run_fixture_renewal(
            root, "c_targets",
            {"basis": prep["basis"],
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:30:00+00:00"},
            "weekly-full-ren-c-v2")
        # New external reviews at exact new paths (NOT rebind old reviews even equal SHA).
        # New deterministic checks over new trio (generic WEEKLY, 3 checks).
        new_man = root / tgt["manuscript"]
        # Find new PDF: targets step builds PDF via disposable build; locate via receipt?
        # Use proof trio + manuscript to derive new PDF path via finalize? Instead,
        # create new reviews after finalize? No — C requires reviews BEFORE finalize.
        # For C, targets step already built PDF (in R paths); reviews must target
        # exact new manuscript/PDF (from tgt). Discover new PDF via build record?
        # Simplest: use tgt manuscript + new trio to build new det checks + reviews
        # in fixture subprocess (exact new paths, no old rebind).
        # Here we create new det checks + reviews in-process with exact new paths
        # (new files, never old paths), then finalize consumes them.
        import json as _jj
        new_pubdir = activated["staged"]["proposal_dir"] / "publication" / "renewal-c-v2"
        new_pubdir.mkdir(parents=True, exist_ok=True)
        # New det checks (new files, exact new paths).
        _det_new = []
        for _cid in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT", "SUBJECT_ENTITY_PROPERTY_BINDING"):
            _p = new_pubdir / f"{_cid.lower()}.json"
            _write(_p, {"check_id": _cid, "status": "PASS"})
            _det_new.append({"check_id": _cid, "kind": "DETERMINISTIC", "status": "PASS",
                             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
                             "evidence": f"Exact new clone bytes: {_cid}",
                             "recorded_at": "2026-10-28T20:40:00+00:00",
                             "result": {"path": str(_p.relative_to(root)), "sha256": _sha_file(_p)}})
        _checks_path = new_pubdir / "renewal-c-checks.json"
        _write(_checks_path, {"checks": _det_new})
        # New semantic/visual reviews (exact new paths, NOT old editorial review paths).
        # Use generic WEEKLY evidence (main.tex/main.pdf) with new file locations.
        # To avoid old rebind, write new review files at new_pubdir (never old ed_pubdir).
        _sem_path = new_pubdir / "semantic-renewal-c-review-v2.json"
        _vis_path = new_pubdir / "visual-renewal-c-review-v2.json"
        from scripts import survey_reader_publication_v2 as reader2
        _exp_sem = sorted(reader2._expected_review_checks(root, core.load_json(chain["profile_path"]), "SEMANTIC_EDITORIAL"))
        _exp_vis = sorted(reader2._expected_review_checks(root, core.load_json(chain["profile_path"]), "VISUAL"))
        # Build new reviews via fixture subprocess for module binding (exact new paths).
        # Reuse editorial reviews driver with explicit new manuscript/PDF?
        # For C, new manuscript/PDF are from tgt (new trio). Use tgt manuscript + new PDF
        # discovered via targets output (manuscript exists, PDF in R build?).
        # Targets step built PDF; find it via build record? Simpler: use tgt manuscript
        # + ed PDF? No — must be exact new PDF, not old. Discover new PDF path:
        # targets output includes build_record; read it to find PDF? Or use manuscript's
        # supporting files? For now, use new trio primary (main.tex) + new PDF via
        # targets' build? To keep honest, discover new PDF by scanning R dir for main.pdf.
        import glob as _glob
        _r_dir = root / f"sources/{chain['issue_id']}/publication/v2/editorial-corrections/ed-weekly-full-ren-c-v2/renewals/ren-weekly-c-v2"
        _pdfs = list(_r_dir.glob("**/main.pdf"))
        self.assertTrue(_pdfs, "C targets must have built new main.pdf")
        _new_pdf = _pdfs[0]
        _new_man = root / tgt["manuscript"]
        self.assertTrue(_new_man.is_file())
        # New reviews via fixture editorial reviews_explicit driver (exact new paths).
        _reved = self._run_fixture_editorial(
            root, "reviews_explicit",
            {"manuscript": str(_new_man.relative_to(root)),
             "pdf_rel": str(_new_pdf.relative_to(root)),
             "sem_rel": str(_sem_path.relative_to(root)),
             "vis_rel": str(_vis_path.relative_to(root)),
             "det_checks": _det_new,
             "det_path": str((new_pubdir / "deterministic-checks.json").relative_to(root)),
             "sem_checks": [{"check_id": c, "status": "PASS",
                             "detail": f"synthetic explicitly-nongenuine renewal C {c}",
                             "evidence_locations": ["main.tex"]} for c in _exp_sem],
             "vis_checks": [{"check_id": c, "status": "PASS",
                             "detail": f"synthetic explicitly-nongenuine renewal C {c}",
                             "evidence_locations": ["main.pdf"]} for c in _exp_vis],
             "renewal_proof": tgt["proof"],
             "reviewer": "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T21:00:00+00:00"},
            "weekly-full-ren-c-v2")
        fin = self._run_fixture_renewal(
            root, "c_finalize",
            {"state": str(state_abs.relative_to(root)),
             "basis": prep["basis"],
             "checks": str(_checks_path.relative_to(root)),
             "semantic": str(_sem_path.relative_to(root)),
             "visual": str(_vis_path.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T21:30:00+00:00"},
            "weekly-full-ren-c-v2")
        vrfy = self._run_fixture_renewal(
            root, "c_verify",
            {"basis": prep["basis"], "proof": fin["proof"]},
            "weekly-full-ren-c-v2")
        self.assertTrue(vrfy.get("CURRENT_PROOF_VALID"), vrfy)
        act = self._run_fixture_renewal(
            root, "c_activate",
            {"state": str(state_abs.relative_to(root)),
             "set_path": fin["set"],
             "reason": "Synthetic versioned renewal C activation (explicit nongenuine fixture review)",
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T22:00:00+00:00"},
            "weekly-full-ren-c-v2")
        self.assertEqual(act.get("mode"), "VERSIONED_ACTIVE", act)
        rb = high.readback_revision(root, state_abs, root / activated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        # Retain C outputs for independent visual (NEW unique packet retention, no GitDB, before Temp cleanup).
        import shutil as _shc
        _pkt = None
        for _par in [REPO_ROOT, *REPO_ROOT.parents]:
            _cand = _par / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if _cand.is_dir():
                _pkt = _cand / "full-lifecycle-v2-final-20261029T053058Z"
                break
        self.assertIsNotNone(_pkt)
        assert _pkt is not None
        _rdest = _pkt / f"c-visual-weekly-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
        self.assertFalse(_rdest.exists())
        _rdest.mkdir(parents=True)
        _rdir = root / f"sources/{chain['issue_id']}/publication/v2/editorial-corrections/ed-weekly-full-ren-c-v2/renewals/ren-weekly-c-v2"
        _shc.copytree(_rdir, _rdest / "renewal-c", symlinks=False, ignore=_shc.ignore_patterns("__pycache__"))
        _shc.copytree(new_pubdir, _rdest / "renewal-c-reviews", symlinks=False, ignore=_shc.ignore_patterns("__pycache__"))
        _man_c_path = root / tgt["manuscript"]
        (_rdest / "manuscript-sha.txt").write_text(f"{_sha_file(_man_c_path)}  {tgt['manuscript']}\n", encoding="utf-8")
        import json as _jjc
        (_rdest / "exact-original-target-paths.json").write_text(_jjc.dumps({
            "renewal_dir": str(_rdir.relative_to(root)),
            "manuscript": tgt["manuscript"], "trio": tgt["trio"],
            "proof": tgt["proof"], "receipt": tgt["receipt"] if "receipt" in tgt else tgt.get("receipt_path"),
            "build_record": tgt["build_record"] if "build_record" in tgt else tgt.get("build_record_path"),
            "reviews_dir": str(new_pubdir.relative_to(root)),
        }, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def test_thematic_renewal_c_before_preview(self) -> None:
        """THEMATIC renewal C: new build + new longform reviews (exact new paths) → CURRENT proof → activate (before Preview)."""
        activated = self._thematic_to_versioned_active("thematic-full-ren-c-v2")
        root: Path = activated["root"]
        state_abs: Path = activated["state_abs"]
        chain = activated["chain"]
        self._commit_new_tool_epoch(
            root, "thematic-full-ren-c-v2",
            "VERSIONED_ACTIVE editorial + C renewal intent, G76 closure preserved (artifact advance, NOT genuine tool change)")
        from scripts import survey_reader_fidelity_v2 as fidelity3
        _vtex3 = (activated["staged"]["validated"]["survey_root"] / "main.tex").read_text(encoding="utf-8")
        _blks3, _ = fidelity3.parse_longform_blocks(_vtex3)
        _floc3 = None
        for _b3 in reversed(_blks3):
            if _b3.kind == "SECTION" and _b3.visible_chars >= 1:
                _floc3 = _b3.canonical_location
                break
        self.assertIsNotNone(_floc3)
        ren_spec_path = activated["staged"]["proposal_dir"] / "renewal-c-manuscript-spec.json"
        _write(ren_spec_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(activated["staged"]["proposal_path"].relative_to(root)),
                             "sha256": _sha_file(activated["staged"]["proposal_path"])},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": [_floc3], "detail": "synthetic renewal requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        from scripts.survey_editorial_publication_v2 import EXPECTED_ARGV_LUALATEX_BIBER as _ARGV3
        toolchain_path = activated["staged"]["proposal_dir"] / "renewal-c-toolchain-spec.json"
        _write(toolchain_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_TOOLCHAIN_SPEC_V1",
            "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
            "absolute_executable": "/home/eariver/.TinyTeX/bin/x86_64-linux/lualatex",
            "recipe": "lualatex-biber-lualatex",
            "argv": list(_ARGV3),
            "env": {},
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        prep = self._run_fixture_renewal(
            root, "c_prepare",
            {"state": str(state_abs.relative_to(root)),
             "renewal_id": "ren-thematic-c-v2",
             "manuscript_spec": str(ren_spec_path.relative_to(root)),
             "toolchain_spec": str(toolchain_path.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:00:00+00:00"},
            "thematic-full-ren-c-v2")
        tgt = self._run_fixture_renewal(
            root, "c_targets",
            {"basis": prep["basis"],
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:30:00+00:00"},
            "thematic-full-ren-c-v2")
        new_pubdir = activated["staged"]["proposal_dir"] / "publication" / "renewal-c-v2"
        new_pubdir.mkdir(parents=True, exist_ok=True)
        _det_new = []
        for _cid in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT",
                     "SUBJECT_ENTITY_PROPERTY_BINDING", "EMPTY_WRAPPER_SUPPRESSION"):
            _p = new_pubdir / f"{_cid.lower()}.json"
            _write(_p, {"check_id": _cid, "status": "PASS"})
            _det_new.append({"check_id": _cid, "kind": "DETERMINISTIC", "status": "PASS",
                             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
                             "evidence": f"Exact new clone bytes: {_cid}",
                             "recorded_at": "2026-10-28T20:40:00+00:00",
                             "result": {"path": str(_p.relative_to(root)), "sha256": _sha_file(_p)}})
        _checks_path = new_pubdir / "renewal-c-checks.json"
        _write(_checks_path, {"checks": _det_new})
        _sem_path = new_pubdir / "semantic-renewal-c-review-v2.json"
        _vis_path = new_pubdir / "visual-renewal-c-review-v2.json"
        from scripts import survey_reader_publication_v2 as reader3
        _exp_sem = sorted(reader3._expected_review_checks(root, core.load_json(chain["profile_path"]), "SEMANTIC_EDITORIAL"))
        _exp_vis = sorted(reader3._expected_review_checks(root, core.load_json(chain["profile_path"]), "VISUAL"))
        import glob as _glob3
        _r_dir = root / f"sources/{chain['issue_id']}/publication/v2/editorial-corrections/ed-thematic-full-ren-c-v2/renewals/ren-thematic-c-v2"
        _pdfs = list(_r_dir.glob("**/main.pdf"))
        self.assertTrue(_pdfs, "C targets must have built new main.pdf")
        _new_pdf = _pdfs[0]
        _new_man = root / tgt["manuscript"]
        self.assertTrue(_new_man.is_file())
        # Longform evidence for new reviews (same as editorial, using validated final_loc).
        _pkg3 = {"package:pkg-core"}
        # Density from new PDF page count? Use validated final_loc + package for now;
        # density_extra requires page count <8 — compute from new PDF via pypdf in-process?
        from pypdf import PdfReader as _PR3
        _new_pages = len(_PR3(str(_new_pdf)).pages)
        _dens3 = set()
        if _new_pages < 8:
            _dens3 = {f"page-plan:{_new_pages}/8", "density-review:below-target-substantive"}
        _sem_c = []
        for _c in _exp_sem:
            if _c == "ARCHITECTURE_CONTENT_FIDELITY":
                _ev = sorted(_pkg3)
            elif _c == "LONGFORM_TECHNICAL_DEPTH":
                _ev = sorted(_pkg3 | _dens3)
            elif _c == "FINAL_SYNTHESIS_QUALITY":
                _ev = sorted({_floc3, "reader-role:final-synthesis", "package:pkg-core"})
            else:
                _ev = ["main.tex"]
            _sem_c.append({"check_id": _c, "status": "PASS",
                           "detail": f"synthetic explicitly-nongenuine renewal C {_c}",
                           "evidence_locations": _ev})
        _vis_c = []
        for _c in _exp_vis:
            if _c == "LONGFORM_MIXED_LAYOUT":
                _evv = ["reader-layout:wide-surfaces-full-width",
                        "reader-layout:references-one-column",
                        "reader-layout:balanced-two-column-narrative"]
            else:
                _evv = ["main.pdf"]
            _vis_c.append({"check_id": _c, "status": "PASS",
                           "detail": f"synthetic explicitly-nongenuine renewal C {_c}",
                           "evidence_locations": _evv})
        _reved = self._run_fixture_editorial(
            root, "reviews_explicit",
            {"manuscript": str(_new_man.relative_to(root)),
             "pdf_rel": str(_new_pdf.relative_to(root)),
             "sem_rel": str(_sem_path.relative_to(root)),
             "vis_rel": str(_vis_path.relative_to(root)),
             "det_checks": _det_new,
             "det_path": str((new_pubdir / "deterministic-checks.json").relative_to(root)),
             "sem_checks": _sem_c, "vis_checks": _vis_c,
             "renewal_proof": tgt["proof"],
             "reviewer": "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T21:00:00+00:00"},
            "thematic-full-ren-c-v2")
        fin = self._run_fixture_renewal(
            root, "c_finalize",
            {"state": str(state_abs.relative_to(root)),
             "basis": prep["basis"],
             "checks": str(_checks_path.relative_to(root)),
             "semantic": str(_sem_path.relative_to(root)),
             "visual": str(_vis_path.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T21:30:00+00:00"},
            "thematic-full-ren-c-v2")
        vrfy = self._run_fixture_renewal(
            root, "c_verify",
            {"basis": prep["basis"], "proof": fin["proof"]},
            "thematic-full-ren-c-v2")
        self.assertTrue(vrfy.get("CURRENT_PROOF_VALID"), vrfy)
        act = self._run_fixture_renewal(
            root, "c_activate",
            {"state": str(state_abs.relative_to(root)),
             "set_path": fin["set"],
             "reason": "Synthetic versioned renewal C activation (explicit nongenuine fixture review)",
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T22:00:00+00:00"},
            "thematic-full-ren-c-v2")
        self.assertEqual(act.get("mode"), "VERSIONED_ACTIVE", act)
        rb = high.readback_revision(root, state_abs, root / activated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH")
        import shutil as _shcT
        _pktT = None
        for _parT in [REPO_ROOT, *REPO_ROOT.parents]:
            _candT = _parT / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if _candT.is_dir():
                _pktT = _candT / "full-lifecycle-v2-final-20261029T053058Z"
                break
        self.assertIsNotNone(_pktT)
        assert _pktT is not None
        _rdestT = _pktT / f"c-visual-thematic-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
        self.assertFalse(_rdestT.exists())
        _rdestT.mkdir(parents=True)
        _rdirT = root / f"sources/{chain['issue_id']}/publication/v2/editorial-corrections/ed-thematic-full-ren-c-v2/renewals/ren-thematic-c-v2"
        _shcT.copytree(_rdirT, _rdestT / "renewal-c", symlinks=False, ignore=_shcT.ignore_patterns("__pycache__"))
        _shcT.copytree(new_pubdir, _rdestT / "renewal-c-reviews", symlinks=False, ignore=_shcT.ignore_patterns("__pycache__"))
        _man_cT = root / tgt["manuscript"]
        (_rdestT / "manuscript-sha.txt").write_text(f"{_sha_file(_man_cT)}  {tgt['manuscript']}\n", encoding="utf-8")
        import json as _jjcT
        (_rdestT / "exact-original-target-paths.json").write_text(_jjcT.dumps({
            "renewal_dir": str(_rdirT.relative_to(root)),
            "manuscript": tgt["manuscript"], "trio": tgt["trio"],
            "proof": tgt["proof"], "receipt": tgt.get("receipt", tgt.get("receipt_path")),
            "build_record": tgt.get("build_record", tgt.get("build_record_path")),
            "reviews_dir": str(new_pubdir.relative_to(root)),
        }, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def test_weekly_renewal_c_u_u_release(self) -> None:
        """WEEKLY C→U→U same fixture + Preview/Freeze/Release to RELEASED (new Freeze fix, CURRENT every readback)."""
        # Editorial to VERSIONED_ACTIVE (fresh fixture from new source with C2 Freeze fix).
        activated = self._weekly_to_versioned_active("weekly-full-cuu-rel-v2")
        root: Path = activated["root"]
        state_abs: Path = activated["state_abs"]
        chain = activated["chain"]
        cfg: dict = activated["cfg"]
        # --- C (new build, exact new reviews, no old rebind) ---
        self._commit_new_tool_epoch(
            root, "weekly-full-cuu-c-v2",
            "VERSIONED_ACTIVE editorial + C intent (artifact advance, NOT genuine tool change)")
        ren_c_spec = activated["staged"]["proposal_dir"] / "renewal-cuu-c-spec.json"
        _write(ren_c_spec, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(activated["staged"]["proposal_path"].relative_to(root)),
                             "sha256": _sha_file(activated["staged"]["proposal_path"])},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic renewal requirement"},
                {"requirement_id": "WEEKLY_COMMUNITY_MOVEMENT", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic renewal requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        from scripts.survey_editorial_publication_v2 import EXPECTED_ARGV_LUALATEX_BIBER as _EAB
        tc_path = activated["staged"]["proposal_dir"] / "renewal-cuu-c-toolchain.json"
        _write(tc_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_TOOLCHAIN_SPEC_V1",
            "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
            "absolute_executable": "/home/eariver/.TinyTeX/bin/x86_64-linux/lualatex",
            "recipe": "lualatex-biber-lualatex", "argv": list(_EAB), "env": {},
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        c_prep = self._run_fixture_renewal(
            root, "c_prepare",
            {"state": str(state_abs.relative_to(root)), "renewal_id": "ren-weekly-cuu-c-v2",
             "manuscript_spec": str(ren_c_spec.relative_to(root)),
             "toolchain_spec": str(tc_path.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:00:00+00:00"}, "weekly-full-cuu-c-v2")
        c_tgt = self._run_fixture_renewal(
            root, "c_targets",
            {"basis": c_prep["basis"],
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:30:00+00:00"}, "weekly-full-cuu-c-v2")
        # New C reviews at exact new paths (no old rebind), with renewal proof.
        import glob as _g
        _rdir_c = root / f"sources/{chain['issue_id']}/publication/v2/editorial-corrections/ed-weekly-full-cuu-rel-v2/renewals/ren-weekly-cuu-c-v2"
        _pdfs_c = list(_rdir_c.glob("**/main.pdf"))
        self.assertTrue(_pdfs_c, "C must build new main.pdf")
        _pdf_c = _pdfs_c[0]
        _man_c = root / c_tgt["manuscript"]
        _npub_c = activated["staged"]["proposal_dir"] / "publication" / "renewal-cuu-c-v2"
        _npub_c.mkdir(parents=True, exist_ok=True)
        _det_c = []
        for _cid in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT", "SUBJECT_ENTITY_PROPERTY_BINDING"):
            _p = _npub_c / f"{_cid.lower()}.json"
            _write(_p, {"check_id": _cid, "status": "PASS"})
            _det_c.append({"check_id": _cid, "kind": "DETERMINISTIC", "status": "PASS",
                           "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
                           "evidence": f"Exact new clone: {_cid}",
                           "recorded_at": "2026-10-28T20:40:00+00:00",
                           "result": {"path": str(_p.relative_to(root)), "sha256": _sha_file(_p)}})
        _chk_c = _npub_c / "renewal-c-checks.json"
        _write(_chk_c, {"checks": _det_c})
        _sem_c_p = _npub_c / "semantic-renewal-c-review-v2.json"
        _vis_c_p = _npub_c / "visual-renewal-c-review-v2.json"
        from scripts import survey_reader_publication_v2 as _rp
        _esem = sorted(_rp._expected_review_checks(root, core.load_json(chain["profile_path"]), "SEMANTIC_EDITORIAL"))
        _evis = sorted(_rp._expected_review_checks(root, core.load_json(chain["profile_path"]), "VISUAL"))
        self._run_fixture_editorial(
            root, "reviews_explicit",
            {"manuscript": str(_man_c.relative_to(root)), "pdf_rel": str(_pdf_c.relative_to(root)),
             "sem_rel": str(_sem_c_p.relative_to(root)), "vis_rel": str(_vis_c_p.relative_to(root)),
             "det_checks": _det_c, "det_path": str((_npub_c / "deterministic-checks.json").relative_to(root)),
             "sem_checks": [{"check_id": c, "status": "PASS",
                             "detail": f"synthetic renewal C {c}",
                             "evidence_locations": ["main.tex"]} for c in _esem],
             "vis_checks": [{"check_id": c, "status": "PASS",
                             "detail": f"synthetic renewal C {c}",
                             "evidence_locations": ["main.pdf"]} for c in _evis],
             "renewal_proof": c_tgt["proof"],
             "reviewer": "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T21:00:00+00:00"}, "weekly-full-cuu-c-v2")
        c_fin = self._run_fixture_renewal(
            root, "c_finalize",
            {"state": str(state_abs.relative_to(root)), "basis": c_prep["basis"],
             "checks": str(_chk_c.relative_to(root)),
             "semantic": str(_sem_c_p.relative_to(root)), "visual": str(_vis_c_p.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T21:30:00+00:00"}, "weekly-full-cuu-c-v2")
        c_vrfy = self._run_fixture_renewal(
            root, "c_verify", {"basis": c_prep["basis"], "proof": c_fin["proof"]},
            "weekly-full-cuu-c-v2")
        self.assertTrue(c_vrfy.get("CURRENT_PROOF_VALID"), c_vrfy)
        c_act = self._run_fixture_renewal(
            root, "c_activate",
            {"state": str(state_abs.relative_to(root)), "set_path": c_fin["set"],
             "reason": "Synthetic C activation (nongenuine)", "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T22:00:00+00:00"}, "weekly-full-cuu-c-v2")
        self.assertEqual(c_act.get("mode"), "VERSIONED_ACTIVE", c_act)
        rb = high.readback_revision(root, state_abs, root / activated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH", rb)
        # --- U1 (reuse C EXECUTED terminal, new artifact epoch, exact C targets) ---
        self._commit_new_tool_epoch(
            root, "weekly-full-cuu-u1-v2",
            "C EXECUTED + U1 intent (artifact advance, NOT genuine; preserves C terminal)")
        # U1 checks: re-hash C det files (exact clone, same trio as C).
        _u1_checks = []
        for _row in _det_c:
            _live = root / _row["result"]["path"]
            self.assertTrue(_live.is_file())
            _u1_checks.append({"check_id": _row["check_id"], "kind": "DETERMINISTIC", "status": "PASS",
                               "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
                               "evidence": f"Exact clone reinspected: {_row['result']['path']}",
                               "recorded_at": "2026-10-28T20:30:00+00:00",
                               "result": {"path": _row["result"]["path"],
                                          "sha256": hashlib.sha256(_live.read_bytes()).hexdigest()}})
        _u1_chk_path = _npub_c / "renewal-u1-checks.json"
        _write(_u1_chk_path, {"checks": _u1_checks})
        _u1_spec = activated["staged"]["proposal_dir"] / "renewal-cuu-u1-spec.json"
        _write(_u1_spec, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(activated["staged"]["proposal_path"].relative_to(root)),
                             "sha256": _sha_file(activated["staged"]["proposal_path"])},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic renewal requirement"},
                {"requirement_id": "WEEKLY_COMMUNITY_MOVEMENT", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic renewal requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        u1_prep = self._run_fixture_renewal(
            root, "u_prepare_finalize",
            {"state": str(state_abs.relative_to(root)), "renewal_id": "ren-weekly-cuu-u1-v2",
             "manuscript_spec": str(_u1_spec.relative_to(root)),
             "checks": str(_u1_chk_path.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:00:00+00:00",
             "finalized_at": "2026-10-28T21:00:00+00:00"}, "weekly-full-cuu-u1-v2")
        u1_vrfy = self._run_fixture_renewal(
            root, "u_verify", {"basis": u1_prep["basis"], "proof": u1_prep["proof"]},
            "weekly-full-cuu-u1-v2")
        self.assertTrue(u1_vrfy.get("CURRENT_PROOF_VALID"), u1_vrfy)
        u1_act = self._run_fixture_renewal(
            root, "u_activate",
            {"state": str(state_abs.relative_to(root)), "set_path": u1_prep["finalize"]["set_path"],
             "reason": "Synthetic U1 activation (nongenuine, terminal C EXECUTED)",
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T22:00:00+00:00"}, "weekly-full-cuu-u1-v2")
        self.assertEqual(u1_act.get("mode"), "VERSIONED_ACTIVE", u1_act)
        rb = high.readback_revision(root, state_abs, root / activated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH", rb)
        # --- U2 (reuse C EXECUTED skipping U1 REUSED, new artifact epoch) ---
        self._commit_new_tool_epoch(
            root, "weekly-full-cuu-u2-v2",
            "U1 REUSED + U2 intent (artifact advance, NOT genuine; terminal still C EXECUTED)")
        _u2_checks = []
        for _row in _det_c:
            _live2 = root / _row["result"]["path"]
            _u2_checks.append({"check_id": _row["check_id"], "kind": "DETERMINISTIC", "status": "PASS",
                               "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
                               "evidence": f"Exact clone reinspected: {_row['result']['path']}",
                               "recorded_at": "2026-10-28T20:30:00+00:00",
                               "result": {"path": _row["result"]["path"],
                                          "sha256": hashlib.sha256(_live2.read_bytes()).hexdigest()}})
        _u2_chk_path = _npub_c / "renewal-u2-checks.json"
        _write(_u2_chk_path, {"checks": _u2_checks})
        _u2_spec = activated["staged"]["proposal_dir"] / "renewal-cuu-u2-spec.json"
        _write(_u2_spec, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(activated["staged"]["proposal_path"].relative_to(root)),
                             "sha256": _sha_file(activated["staged"]["proposal_path"])},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic renewal requirement"},
                {"requirement_id": "WEEKLY_COMMUNITY_MOVEMENT", "status": "FULFILLED",
                 "reader_locations": ["main.tex"], "detail": "synthetic renewal requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        u2_prep = self._run_fixture_renewal(
            root, "u_prepare_finalize",
            {"state": str(state_abs.relative_to(root)), "renewal_id": "ren-weekly-cuu-u2-v2",
             "manuscript_spec": str(_u2_spec.relative_to(root)),
             "checks": str(_u2_chk_path.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:00:00+00:00",
             "finalized_at": "2026-10-28T21:00:00+00:00"}, "weekly-full-cuu-u2-v2")
        u2_vrfy = self._run_fixture_renewal(
            root, "u_verify", {"basis": u2_prep["basis"], "proof": u2_prep["proof"]},
            "weekly-full-cuu-u2-v2")
        self.assertTrue(u2_vrfy.get("CURRENT_PROOF_VALID"), u2_vrfy)
        u2_act = self._run_fixture_renewal(
            root, "u_activate",
            {"state": str(state_abs.relative_to(root)), "set_path": u2_prep["finalize"]["set_path"],
             "reason": "Synthetic U2 activation (nongenuine, terminal C EXECUTED skipping U1)",
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T22:00:00+00:00"}, "weekly-full-cuu-u2-v2")
        self.assertEqual(u2_act.get("mode"), "VERSIONED_ACTIVE", u2_act)
        rb = high.readback_revision(root, state_abs, root / activated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH", rb)
        # --- Normal Preview/Freeze/Release to RELEASED (new Freeze fix, CURRENT every readback) ---
        rel_info = self._run_fixture_renewal_release(
            root, state_abs, u2_prep["finalize"]["candidate_path"], "weekly-full-cuu-rel-v2")
        self.assertEqual(rel_info.get("lifecycle"), "FROZEN", rel_info)
        merge_path = root / rel_info["merge"]
        release_path = root / rel_info["release"]
        rel_proc = subprocess.Popen(
            [sys.executable, "-m", "scripts.survey_release_checkpoint_v2",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--merge-verification", str(merge_path.relative_to(root)),
             "--release-record", str(release_path.relative_to(root))],
            cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        rel_pid = rel_proc.pid
        self.assertIsInstance(rel_pid, int)
        try:
            rel_out, rel_err = rel_proc.communicate(timeout=300)
        except subprocess.TimeoutExpired:
            rel_proc.kill()
            rel_out, rel_err = rel_proc.communicate()
            self.fail(f"release CLI timed out (pid {rel_pid}) after C→U→U")
        # Save full release CLI output (unique, never overwrite) for foreign-blocker diagnosis.
        _pkt_base = None
        for _par in [REPO_ROOT, *REPO_ROOT.parents]:
            _cand = _par / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if _cand.is_dir():
                _pkt_base = _cand / "full-lifecycle-v2-retained"
                break
        self.assertIsNotNone(_pkt_base, "packet evidence dir must exist")
        assert _pkt_base is not None
        _rdest = _pkt_base / f"weekly-full-cuu-rel-cli-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
        self.assertFalse(_rdest.exists())
        _rdest.mkdir(parents=True)
        # Pre-release State snapshot: validation/freeze/release refs + file kinds (to locate VERSIONED unknown kind).
        _st_pre = core.load_json(state_abs)
        _prov_pre = _st_pre.get("checkpoint_provenance", {}) if isinstance(_st_pre, dict) else {}
        _snap = {}
        for _rk in ("validation", "freeze", "release", "evidence", "materiality", "completeness",
                     "selection", "architecture", "draft", "publication_preview"):
            _ref = _prov_pre.get(_rk)
            if not isinstance(_ref, dict):
                _snap[_rk] = {"ref": None}
                continue
            _rp = _ref.get("path")
            try:
                _doc = core.load_json(root / _rp) if isinstance(_rp, str) else None
                _kind = _doc.get("kind") if isinstance(_doc, dict) else None
            except Exception as _e:
                _kind = f"load-failed: {_e}"
            _snap[_rk] = {"ref": _ref, "kind": _kind}
        _snap["publication_revalidation_provenance"] = _st_pre.get("publication_revalidation_provenance")
        _snap["lifecycle_state"] = _st_pre.get("lifecycle_state")
        import json as _jsnap
        (_rdest / "pre-release-state-snapshot.json").write_text(
            _jsnap.dumps(_snap, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (_rdest / "stdout.txt").write_text(rel_out, encoding="utf-8")
        (_rdest / "stderr.txt").write_text(rel_err, encoding="utf-8")
        (_rdest / "meta.json").write_text(
            __import__("json").dumps({"pid": rel_pid, "exit": rel_proc.returncode}, indent=2, sort_keys=True) + "\n",
            encoding="utf-8")
        self.assertEqual(rel_proc.returncode, 0,
                         f"release CLI must succeed post C→U→U (pid {rel_pid}): {rel_err[-2000:]}")
        # Final checks in fixture subprocess for Layer-B module-root binding
        # (in-process frozen modules would refuse fixture renewal proof).
        _fin = self._run_fixture_final_checks(
            root, state_abs, str((root / activated["witness"]["rev_rel"]).relative_to(root)),
            "weekly-full-cuu-final-v2")
        self.assertEqual(_fin.get("lifecycle"), "RELEASED", _fin)
        self.assertEqual(_fin.get("family"), "PREARCH", _fin)

    def test_thematic_renewal_c_u_u_release(self) -> None:
        """THEMATIC C→U→U same fixture + Preview/Freeze/Release to RELEASED (new source, CURRENT every readback, longform evidence)."""
        activated = self._thematic_to_versioned_active("thematic-full-cuu-rel-v2")
        root: Path = activated["root"]
        state_abs: Path = activated["state_abs"]
        chain = activated["chain"]
        cfg: dict = activated["cfg"]
        from scripts import survey_reader_fidelity_v2 as _fid0
        _v0 = (activated["staged"]["validated"]["survey_root"] / "main.tex").read_text(encoding="utf-8")
        _b0, _ = _fid0.parse_longform_blocks(_v0)
        _fl0 = None
        for _bb in reversed(_b0):
            if _bb.kind == "SECTION" and _bb.visible_chars >= 1:
                _fl0 = _bb.canonical_location
                break
        self.assertIsNotNone(_fl0)
        # C (new build, exact new paths, renewal proof, longform evidence).
        self._commit_new_tool_epoch(root, "thematic-full-cuu-c-v2",
            "VERSIONED_ACTIVE editorial + C intent (artifact advance, NOT genuine)")
        ren_c_spec = activated["staged"]["proposal_dir"] / "renewal-cuu-c-spec.json"
        _write(ren_c_spec, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(activated["staged"]["proposal_path"].relative_to(root)),
                             "sha256": _sha_file(activated["staged"]["proposal_path"])},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": [_fl0], "detail": "synthetic renewal requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        from scripts.survey_editorial_publication_v2 import EXPECTED_ARGV_LUALATEX_BIBER as _EABT
        tc_path = activated["staged"]["proposal_dir"] / "renewal-cuu-c-toolchain.json"
        _write(tc_path, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_TOOLCHAIN_SPEC_V1",
            "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
            "absolute_executable": "/home/eariver/.TinyTeX/bin/x86_64-linux/lualatex",
            "recipe": "lualatex-biber-lualatex", "argv": list(_EABT), "env": {},
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        c_prep = self._run_fixture_renewal(
            root, "c_prepare",
            {"state": str(state_abs.relative_to(root)), "renewal_id": "ren-thematic-cuu-c-v2",
             "manuscript_spec": str(ren_c_spec.relative_to(root)),
             "toolchain_spec": str(tc_path.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:00:00+00:00"}, "thematic-full-cuu-c-v2")
        c_tgt = self._run_fixture_renewal(
            root, "c_targets",
            {"basis": c_prep["basis"], "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:30:00+00:00"}, "thematic-full-cuu-c-v2")
        import glob as _gT
        _rdir_c = root / f"sources/{chain['issue_id']}/publication/v2/editorial-corrections/ed-thematic-full-cuu-rel-v2/renewals/ren-thematic-cuu-c-v2"
        _pdfs_c = list(_rdir_c.glob("**/main.pdf"))
        self.assertTrue(_pdfs_c, "C must build new main.pdf")
        _pdf_c = _pdfs_c[0]
        _man_c = root / c_tgt["manuscript"]
        _npub_c = activated["staged"]["proposal_dir"] / "publication" / "renewal-cuu-c-v2"
        _npub_c.mkdir(parents=True, exist_ok=True)
        _det_c = []
        for _cid in ("IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT",
                     "SUBJECT_ENTITY_PROPERTY_BINDING", "EMPTY_WRAPPER_SUPPRESSION"):
            _p = _npub_c / f"{_cid.lower()}.json"
            _write(_p, {"check_id": _cid, "status": "PASS"})
            _det_c.append({"check_id": _cid, "kind": "DETERMINISTIC", "status": "PASS",
                           "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
                           "evidence": f"Exact new clone: {_cid}",
                           "recorded_at": "2026-10-28T20:40:00+00:00",
                           "result": {"path": str(_p.relative_to(root)), "sha256": _sha_file(_p)}})
        _chk_c = _npub_c / "renewal-c-checks.json"
        _write(_chk_c, {"checks": _det_c})
        _sem_c_p = _npub_c / "semantic-renewal-c-review-v2.json"
        _vis_c_p = _npub_c / "visual-renewal-c-review-v2.json"
        from scripts import survey_reader_publication_v2 as _rpT
        _esem = sorted(_rpT._expected_review_checks(root, core.load_json(chain["profile_path"]), "SEMANTIC_EDITORIAL"))
        _evis = sorted(_rpT._expected_review_checks(root, core.load_json(chain["profile_path"]), "VISUAL"))
        from pypdf import PdfReader as _PRT
        _new_pages = len(_PRT(str(_pdf_c)).pages)
        _densT = set()
        if _new_pages < 8:
            _densT = {f"page-plan:{_new_pages}/8", "density-review:below-target-substantive"}
        _pkgT = {"package:pkg-core"}
        _sem_c = []
        for _c in _esem:
            if _c == "ARCHITECTURE_CONTENT_FIDELITY":
                _ev = sorted(_pkgT)
            elif _c == "LONGFORM_TECHNICAL_DEPTH":
                _ev = sorted(_pkgT | _densT)
            elif _c == "FINAL_SYNTHESIS_QUALITY":
                _ev = sorted({_fl0, "reader-role:final-synthesis", "package:pkg-core"})
            else:
                _ev = ["main.tex"]
            _sem_c.append({"check_id": _c, "status": "PASS",
                           "detail": f"synthetic renewal C {_c}", "evidence_locations": _ev})
        _vis_c = []
        for _c in _evis:
            if _c == "LONGFORM_MIXED_LAYOUT":
                _evv = ["reader-layout:wide-surfaces-full-width",
                        "reader-layout:references-one-column",
                        "reader-layout:balanced-two-column-narrative"]
            else:
                _evv = ["main.pdf"]
            _vis_c.append({"check_id": _c, "status": "PASS",
                           "detail": f"synthetic renewal C {_c}", "evidence_locations": _evv})
        self._run_fixture_editorial(
            root, "reviews_explicit",
            {"manuscript": str(_man_c.relative_to(root)), "pdf_rel": str(_pdf_c.relative_to(root)),
             "sem_rel": str(_sem_c_p.relative_to(root)), "vis_rel": str(_vis_c_p.relative_to(root)),
             "det_checks": _det_c, "det_path": str((_npub_c / "deterministic-checks.json").relative_to(root)),
             "sem_checks": _sem_c, "vis_checks": _vis_c, "renewal_proof": c_tgt["proof"],
             "reviewer": "SYNTHETIC_FIXTURE_REVIEWER_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T21:00:00+00:00"}, "thematic-full-cuu-c-v2")
        c_fin = self._run_fixture_renewal(
            root, "c_finalize",
            {"state": str(state_abs.relative_to(root)), "basis": c_prep["basis"],
             "checks": str(_chk_c.relative_to(root)),
             "semantic": str(_sem_c_p.relative_to(root)), "visual": str(_vis_c_p.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T21:30:00+00:00"}, "thematic-full-cuu-c-v2")
        c_vrfy = self._run_fixture_renewal(
            root, "c_verify", {"basis": c_prep["basis"], "proof": c_fin["proof"]},
            "thematic-full-cuu-c-v2")
        self.assertTrue(c_vrfy.get("CURRENT_PROOF_VALID"), c_vrfy)
        c_act = self._run_fixture_renewal(
            root, "c_activate",
            {"state": str(state_abs.relative_to(root)), "set_path": c_fin["set"],
             "reason": "Synthetic C activation (nongenuine)", "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T22:00:00+00:00"}, "thematic-full-cuu-c-v2")
        self.assertEqual(c_act.get("mode"), "VERSIONED_ACTIVE", c_act)
        rb = high.readback_revision(root, state_abs, root / activated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH", rb)
        # U1 (reuse C, artifact epoch, exact C targets).
        self._commit_new_tool_epoch(root, "thematic-full-cuu-u1-v2",
            "C EXECUTED + U1 intent (artifact advance, NOT genuine; terminal C)")
        _u1_checks = []
        for _row in _det_c:
            _live = root / _row["result"]["path"]
            _u1_checks.append({"check_id": _row["check_id"], "kind": "DETERMINISTIC", "status": "PASS",
                               "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
                               "evidence": f"Exact clone: {_row['result']['path']}",
                               "recorded_at": "2026-10-28T20:30:00+00:00",
                               "result": {"path": _row["result"]["path"],
                                          "sha256": hashlib.sha256(_live.read_bytes()).hexdigest()}})
        _u1_chk = _npub_c / "renewal-u1-checks.json"
        _write(_u1_chk, {"checks": _u1_checks})
        _u1_spec = activated["staged"]["proposal_dir"] / "renewal-cuu-u1-spec.json"
        _write(_u1_spec, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(activated["staged"]["proposal_path"].relative_to(root)),
                             "sha256": _sha_file(activated["staged"]["proposal_path"])},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": [_fl0], "detail": "synthetic renewal requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        u1_prep = self._run_fixture_renewal(
            root, "u_prepare_finalize",
            {"state": str(state_abs.relative_to(root)), "renewal_id": "ren-thematic-cuu-u1-v2",
             "manuscript_spec": str(_u1_spec.relative_to(root)),
             "checks": str(_u1_chk.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:00:00+00:00",
             "finalized_at": "2026-10-28T21:00:00+00:00"}, "thematic-full-cuu-u1-v2")
        u1_vrfy = self._run_fixture_renewal(
            root, "u_verify", {"basis": u1_prep["basis"], "proof": u1_prep["proof"]},
            "thematic-full-cuu-u1-v2")
        self.assertTrue(u1_vrfy.get("CURRENT_PROOF_VALID"), u1_vrfy)
        u1_act = self._run_fixture_renewal(
            root, "u_activate",
            {"state": str(state_abs.relative_to(root)), "set_path": u1_prep["finalize"]["set_path"],
             "reason": "Synthetic U1 (nongenuine, terminal C)", "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T22:00:00+00:00"}, "thematic-full-cuu-u1-v2")
        self.assertEqual(u1_act.get("mode"), "VERSIONED_ACTIVE", u1_act)
        rb = high.readback_revision(root, state_abs, root / activated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH", rb)
        # U2 (reuse C skipping U1, artifact epoch).
        self._commit_new_tool_epoch(root, "thematic-full-cuu-u2-v2",
            "U1 REUSED + U2 intent (artifact advance, NOT genuine; terminal still C)")
        _u2_checks = []
        for _row in _det_c:
            _live2 = root / _row["result"]["path"]
            _u2_checks.append({"check_id": _row["check_id"], "kind": "DETERMINISTIC", "status": "PASS",
                               "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
                               "evidence": f"Exact clone: {_row['result']['path']}",
                               "recorded_at": "2026-10-28T20:30:00+00:00",
                               "result": {"path": _row["result"]["path"],
                                          "sha256": hashlib.sha256(_live2.read_bytes()).hexdigest()}})
        _u2_chk = _npub_c / "renewal-u2-checks.json"
        _write(_u2_chk, {"checks": _u2_checks})
        _u2_spec = activated["staged"]["proposal_dir"] / "renewal-cuu-u2-spec.json"
        _write(_u2_spec, {
            "schema_version": "2.0-rc1", "kind": "EDITORIAL_MANUSCRIPT_SPEC_V1",
            "issue_id": chain["issue_id"],
            "proposal_ref": {"path": str(activated["staged"]["proposal_path"].relative_to(root)),
                             "sha256": _sha_file(activated["staged"]["proposal_path"])},
            "architecture_coverage": [],
            "reader_requirements": [
                {"requirement_id": "FINAL_SYNTHESIS", "status": "FULFILLED",
                 "reader_locations": [_fl0], "detail": "synthetic renewal requirement"}],
            "authored_by": "SYNTHETIC_FIXTURE_AUTHOR_GENERAL_FULL_V2",
            "recorded_at": "2026-10-28T20:00:00Z",
        })
        u2_prep = self._run_fixture_renewal(
            root, "u_prepare_finalize",
            {"state": str(state_abs.relative_to(root)), "renewal_id": "ren-thematic-cuu-u2-v2",
             "manuscript_spec": str(_u2_spec.relative_to(root)),
             "checks": str(_u2_chk.relative_to(root)),
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T20:00:00+00:00",
             "finalized_at": "2026-10-28T21:00:00+00:00"}, "thematic-full-cuu-u2-v2")
        u2_vrfy = self._run_fixture_renewal(
            root, "u_verify", {"basis": u2_prep["basis"], "proof": u2_prep["proof"]},
            "thematic-full-cuu-u2-v2")
        self.assertTrue(u2_vrfy.get("CURRENT_PROOF_VALID"), u2_vrfy)
        u2_act = self._run_fixture_renewal(
            root, "u_activate",
            {"state": str(state_abs.relative_to(root)), "set_path": u2_prep["finalize"]["set_path"],
             "reason": "Synthetic U2 (nongenuine, terminal C skipping U1)",
             "executor": "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2",
             "recorded_at": "2026-10-28T22:00:00+00:00"}, "thematic-full-cuu-u2-v2")
        self.assertEqual(u2_act.get("mode"), "VERSIONED_ACTIVE", u2_act)
        rb = high.readback_revision(root, state_abs, root / activated["witness"]["rev_rel"])
        self.assertEqual(rb["research_acceptance"]["family"], "PREARCH", rb)
        # Preview/Freeze/Release to RELEASED (new Freeze + Release fixes, CURRENT every readback).
        rel_info = self._run_fixture_renewal_release(
            root, state_abs, u2_prep["finalize"]["candidate_path"], "thematic-full-cuu-rel-v2")
        self.assertEqual(rel_info.get("lifecycle"), "FROZEN", rel_info)
        merge_path = root / rel_info["merge"]
        release_path = root / rel_info["release"]
        rel_proc = subprocess.Popen(
            [sys.executable, "-m", "scripts.survey_release_checkpoint_v2",
             "--repo-root", str(root),
             "--state", str(state_abs.relative_to(root)),
             "--merge-verification", str(merge_path.relative_to(root)),
             "--release-record", str(release_path.relative_to(root))],
            cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        rel_pid = rel_proc.pid
        self.assertIsInstance(rel_pid, int)
        try:
            rel_out, rel_err = rel_proc.communicate(timeout=300)
        except subprocess.TimeoutExpired:
            rel_proc.kill()
            rel_out, rel_err = rel_proc.communicate()
            self.fail(f"release CLI timed out (pid {rel_pid}) after THEMATIC C→U→U")
        _pkt_base = None
        for _par in [REPO_ROOT, *REPO_ROOT.parents]:
            _cand = _par / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
            if _cand.is_dir():
                _pkt_base = _cand / "full-lifecycle-v2-retained"
                break
        self.assertIsNotNone(_pkt_base)
        assert _pkt_base is not None
        _rdest = _pkt_base / f"thematic-full-cuu-rel-cli-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
        self.assertFalse(_rdest.exists())
        _rdest.mkdir(parents=True)
        (_rdest / "stdout.txt").write_text(rel_out, encoding="utf-8")
        (_rdest / "stderr.txt").write_text(rel_err, encoding="utf-8")
        (_rdest / "meta.json").write_text(
            __import__("json").dumps({"pid": rel_pid, "exit": rel_proc.returncode}, indent=2, sort_keys=True) + "\n",
            encoding="utf-8")
        self.assertEqual(rel_proc.returncode, 0,
                         f"release CLI must succeed post THEMATIC C→U→U (pid {rel_pid}): {rel_err[-2000:]}")
        _fin = self._run_fixture_final_checks(
            root, state_abs, str((root / activated["witness"]["rev_rel"]).relative_to(root)),
            "thematic-full-cuu-final-v2")
        self.assertEqual(_fin.get("lifecycle"), "RELEASED", _fin)
        self.assertEqual(_fin.get("family"), "PREARCH", _fin)

    def test_repeat_correction_preserves_anchor_and_wrong_role_refuses(self) -> None:
        from scripts import survey_agent_control_v2 as agent
        from scripts import survey_publication_set_v2 as pubset
        chain = self._chain_root("WEEKLY")
        state_abs = self._make_evidence_reviewed_state(chain)
        root: Path = chain["root"]
        out1, _, dec1 = self._prepare_and_decide(chain, state_abs, "rev-full-r1-v2", ["target-source"])
        rev1 = out1["revision_root"]
        self.assertEqual(high.adopt_revision(root, state_abs, root / rev1, dec1).get("status"), "ADOPTED")
        cp1 = core.load_json(root / rev1 / "checkpoint" / "record.json")
        out2, _, dec2 = self._prepare_and_decide(chain, state_abs, "rev-full-r2-v2", ["target-source"])
        rev2 = out2["revision_root"]
        adopted2 = high.adopt_revision(root, state_abs, root / rev2, dec2)
        self.assertEqual(adopted2.get("status"), "ADOPTED")
        cp2 = core.load_json(root / rev2 / "checkpoint" / "record.json")
        rev1_file_sha = _sha_file(root / rev1 / "checkpoint" / "record.json")
        self.assertEqual(cp2["parent_checkpoint"],
                         {"path": f"{rev1}/checkpoint/record.json", "sha256": rev1_file_sha})
        self.assertEqual(cp2["original_anchor"], cp1["original_anchor"])
        # Wrong-role PREARCH publication pointer refuses (never CANONICAL).
        prearch_ref_path = root / rev2 / "checkpoint" / "record.json"
        sha = _sha_file(prearch_ref_path)
        with self.assertRaisesRegex(ValueError, "DM022_WRONG_FAMILY"):
            pubset.resolve_publication_mode(
                root, {}, {"publication_revalidation_provenance": {
                    "path": str(prearch_ref_path.relative_to(root)), "sha256": sha}})
        with self.assertRaisesRegex(ValueError, "DM022_WRONG_FAMILY"):
            pubset.validate_activation_record(root, prearch_ref_path.relative_to(root))


if __name__ == "__main__":
    unittest.main()
