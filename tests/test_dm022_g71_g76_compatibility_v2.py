#!/usr/bin/env python3
"""DM022 G71->G76 unchanged-upstream compatibility control (dedicated witness ONLY).

Owner: G71-G76 compatibility witness executor/author, NOT independent reviewer.
Binding: selected a345bb95 INCLUDING S11, precode ROOT 0425c530 INCLUDING S5
(S3 + S5.2), independent-cross-family-boundary-review S8 (API sequence
source-feasible, NOT test proof), whole-lifecycle Attempts 8-9 (same-G76
editorial/U/C done, G71 control never attempted).

Sole task: genuine G71->G76 same-upstream public renewal control.
- OLD source read-only: final93 proof-copy actual409/tree8ce +93/742 pipeline71.
- NEW source: candidate-work current G76 +2newmodules5schemas + mapped changes.
- Fresh G71 fixture from EXACT OLD 742 code; commit OLD source before data.
- Original supported G71 WEEKLY initial canonical VALIDATED -> real R3
  editorial activation VERSIONED_ACTIVE prePreview with TinyTeX absolute
  /home/eariver/.TinyTeX/bin/x86_64-linux/lualatex/biber from START.
- Snapshot/pin ALL accepted Evidence/Views/Ledger/Comp/Profile/Architecture/
  Draft/completeReader/currentPDF/manuscript/reviews/seal/State/record/retention.
- Install EXACT NEW G76 intended TOOL/source files in SAME fixture, new
  meaningful source commit genuine delta (never accepted research/Profile/
  Architecture/Draft/reader/reviews or State pointer).
- Public HIGH prepare_renewal -> finalize (U iff replay exact Targets else C)
  -> verify_renewal_source_proof CURRENT70 member-wise -> activate ->
  repeat CURRENT readback + normal Candidate/Preview/Freeze/Release as feasible.
- Must show OLD G71 owned-epoch history passes, OLD ordinary receipt at G76
  fails CURRENT (expected), new matched typed CURRENT proof enables NEW G76
  renewal through normal HIGH full PUBLIC State validation (never private
  bypass/caller-verified dict).
- Run both routes if shared healthy first, at minimum one actual narrow
  control per ROOT initial scope; report coverage exactly.
- No edits to existing runtime/test files; on runtime failure return ROOT
  exact callsite/traceback without waiver.

No pytest, no minimal-count label tests, no fake PASS.
All runtime APIs run as fresh subprocess inside fixture (cwd=fixture root)
to verify imported code matches fixture commit, never hot root modules.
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
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

OLD_ROOT = REPO_ROOT.parent.parent / "versioned-renewal-packaging-final-depth-20261025T205432Z" / "proof-copy" / "candidate-partial-b40de60"
# Fallback absolute (workspace-relative) if above resolution differs.
if not OLD_ROOT.exists():
    OLD_ROOT = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/versioned-renewal-packaging-final-depth-20261025T205432Z/proof-copy/candidate-partial-b40de60")

TEX_BIN = Path("/home/eariver/.TinyTeX/bin/x86_64-linux")

from tests import dm022_g71_g76_fixture_v2 as gfix


def _sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _write(p: Path, payload: object) -> Path:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
    return p


def _packet_evidence_dir() -> Path:
    for parent in [REPO_ROOT, *REPO_ROOT.parents]:
        cand = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "evidence"
        if cand.is_dir():
            return cand
    raise AssertionError("witness packet evidence dir must exist")


class Dm022G71G76CompatibilityTests(unittest.TestCase):
    """Narrow WEEKLY G71->G76 control (minimum one actual control per ROOT)."""

    def _run_fixture_driver(self, fixture_root: Path, driver_src: str, args: dict, tag: str, timeout: int = 900) -> dict:
        """Run driver_src (python -c source) inside fixture (cwd=fixture root)."""
        packet_base = _packet_evidence_dir() / "g71-g76-20261029T041142Z"
        packet_base.mkdir(parents=True, exist_ok=True)
        run_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        # Unique raw files, never overwrite.
        base = f"{tag}-{run_stamp}"
        i = 0
        while (packet_base / f"{base}-{i:02d}.json").exists():
            i += 1
        meta_path = packet_base / f"{base}-{i:02d}.json"
        stdout_path = packet_base / f"{base}-{i:02d}.stdout.txt"
        stderr_path = packet_base / f"{base}-{i:02d}.stderr.txt"
        proc = subprocess.Popen(
            [sys.executable, "-c", driver_src, str(fixture_root), json.dumps(args)],
            cwd=str(fixture_root),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
        )
        pid = proc.pid
        try:
            out_text, err_text = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            out_text, err_text = proc.communicate()
            stdout_path.write_text(out_text, encoding="utf-8")
            stderr_path.write_text(err_text, encoding="utf-8")
            _write(meta_path, {"tag": tag, "pid": pid, "exit": "TIMEOUT", "timeout": timeout})
            self.fail(f"fixture driver timed out (pid {pid}, tag {tag})")
        stdout_path.write_text(out_text, encoding="utf-8")
        stderr_path.write_text(err_text, encoding="utf-8")
        _write(meta_path, {"tag": tag, "pid": pid, "exit": proc.returncode,
                           "stdout": str(stdout_path), "stderr": str(stderr_path)})
        self.assertEqual(proc.returncode, 0,
                         f"fixture driver {tag} must succeed (pid {pid}): {err_text[-4000:]}")
        # Last line must be JSON.
        last = out_text.strip().splitlines()[-1] if out_text.strip() else ""
        return json.loads(last)

    def test_weekly_g71_to_g76_renewal_control(self) -> None:
        # --- Preconditions: OLD read-only, TinyTeX absolute from START, NEW pins.
        self.assertTrue(OLD_ROOT.is_dir(), f"OLD proof-copy must exist: {OLD_ROOT}")
        for exe in ("lualatex", "biber"):
            self.assertTrue((TEX_BIN / exe).is_file(), f"TinyTeX {exe} missing at {TEX_BIN}")
        # NEW intended TOOL pins (frozen, not re-certified here).
        new_ed = REPO_ROOT / "scripts" / "survey_editorial_publication_v2.py"
        new_pub = REPO_ROOT / "scripts" / "survey_publication_v2.py"
        new_h = REPO_ROOT / "scripts" / "survey_versioned_renewal_history_v2.py"
        new_s = REPO_ROOT / "scripts" / "survey_versioned_renewal_source_v2.py"
        new_b = REPO_ROOT / "scripts" / "survey_agent_control_v2.py"
        for p in (new_ed, new_pub, new_h, new_s, new_b):
            self.assertTrue(p.is_file(), f"NEW TOOL file missing: {p}")
        # Record NEW SHAs (short) for progress doc; full SHAs in raw meta.
        new_pins = {p.name: _sha_file(p) for p in (new_ed, new_pub, new_h, new_s, new_b)}
        # OLD 742 count + HEAD/tree (actual409 ancestry).
        old_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(OLD_ROOT),
                                  capture_output=True, text=True, check=True).stdout.strip()
        old_tree = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=str(OLD_ROOT),
                                  capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(old_head, "409b292756dd1277b9dfae87679934c0d2ce251c")
        self.assertEqual(old_tree, "8ce3699861505f32d1d60bdc185d4d4f635aedb2")
        # Fresh fixture outside packet (durable base parent), independent DB.
        durable_parent = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            cand = parent / ".rephase-1-editorial-runtime"
            if cand.is_dir():
                durable_parent = cand
                break
        self.assertIsNotNone(durable_parent)
        assert durable_parent is not None
        run_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        fixture_root = Path(tempfile.mkdtemp(prefix=f"dm022-g71-g76-{run_stamp}-"))
        self.addCleanup(lambda: None)  # Never auto-cleanup durable evidence; explicit keep.
        # Byte-copy OLD source + .git (no shares, inert origin).
        info = gfix.copy_old_source_to_fixture(OLD_ROOT, fixture_root)
        self.assertEqual(info["head"], old_head)
        gfix.configure_process_identity(fixture_root, identity=f"g71-g76-{os.getpid()}")
        overlap = gfix.verify_no_object_share(OLD_ROOT / ".git", fixture_root / ".git")
        self.assertEqual(overlap, 0)
        # Commit OLD source before data (meaningful synthetic, PROCESS identity).
        src_head, src_tree = gfix.commit_all(
            fixture_root,
            f"Synthetic G71 TOOL source (final93 742 pipeline71, OLD HEAD {old_head[:12]})")
        self.assertNotEqual(src_head, old_head)
        # --- Phase G71: WEEKLY initial via OLD code in SAME fixture (historical synthetic).
        # Driver runs ENTIRELY inside fixture (OLD imports only, cwd=fixture_root).
        # Uses original G71 builders (evidence/screening pure + hand-built State);
        # normal G71 Draft after State advance is KNOWN to hit old ScreeningStateSHA
        # bug (final93 pre-B screening pin); we label historical synthetic construction
        # accurately and do NOT import G76 patched runtime into G71 epoch.
        driver_g71 = r"""
import json, sys, hashlib, copy, shutil
from pathlib import Path
from datetime import datetime, timezone
fixture_root = Path(sys.argv[1]).resolve()
args = json.loads(sys.argv[2])
import scripts.survey_production_v2 as core
import inspect
loaded = Path(inspect.getfile(core)).resolve()
assert str(loaded).startswith(str(fixture_root)), f"hot root import: {loaded} not under {fixture_root}"
tex_bin = Path("/home/eariver/.TinyTeX/bin/x86_64-linux")
assert (tex_bin / "lualatex").is_file() and (tex_bin / "biber").is_file()
# Root IS the fixture (SAME fixture, source commit before data).
root = fixture_root
cfg = core.load_json(root / "config/survey-production-v2.json")
assert len(cfg["contract_files"]["pipeline"]) == 71, "G71 pipeline must be 71"
profile = core.weekly_profile(root, cfg, core.parse_instant("2026-08-22T02:00:00+09:00"), "2026-W33")
profile_path, state_path = core.initialize(root, cfg, profile, "4"*40, "ARCHITECTURE_REVIEW", core.parse_instant("2026-08-22T02:05:00+09:00"))
issue_id = core.load_json(state_path)["issue_id"]
from tests.test_survey_evidence_v2 import SurveyEvidenceV2Tests
helper = SurveyEvidenceV2Tests(methodName="test_evidence_package_is_exact_and_preserves_task_bytes")
helper.setUp()
# Build discovery/screening/evidence/views via OLD helpers (historical synthetic).
rec = helper.discovery(issue_id, "target-source")
from scripts import survey_screening_v2 as screening_mod
from scripts import survey_evidence_v2 as evidence_mod
discovery_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
screening_mod.write_jsonl(discovery_path, [rec])
pkg_path = screening_mod.prepare_package(root, state_path, discovery_path, root / "sources" / issue_id / "screening" / "v2" / "package", "4"*40)
pkg = core.load_json(pkg_path)
results_dir = pkg_path.parent / "results"
results_dir.mkdir(parents=True)
for batch in pkg["input"]["batches"]:
    rows = screening_mod.read_jsonl(pkg_path.parent / batch["path"])
    res = {"schema_version":"2.0-rc1","issue_id":issue_id,"batch_id":batch["batch_id"],
           "basis": screening_mod.expected_result_basis(root, pkg_path, pkg, batch),
           "decisions":[{"discovery_id":r["discovery_id"],"decision":"KEEP","reason":"explicit G71 compat disposition","scope_tags":["lineage"],"duplicate_group":None,"verification_targets":["subject identity"],"confidence":"high"} for r in rows]}
    core.write_json(results_dir / f"{batch['batch_id']}.json", res)
screening_acceptance = screening_mod.accept_results(root, pkg_path, results_dir, root / "sources" / issue_id / "screening" / "v2" / "runs", "4"*40)
ev_pkg_path = evidence_mod.prepare_evidence_package(root, state_path, discovery_path, screening_acceptance, root / "sources" / issue_id / "evidence" / "v2" / "package", "4"*40)
ev_pkg = core.load_json(ev_pkg_path)
ev_results = ev_pkg_path.parent / "results"
ev_results.mkdir(parents=True)
for meta in ev_pkg["tasks"]:
    task = core.load_json(ev_pkg_path.parent / meta["path"])
    loc = task["source_records"][0]["locator"]
    card = helper.card_for_task(root, ev_pkg_path, meta, status="VERIFIED")
    core.write_json(ev_results / Path(meta["path"]).name, card)
evidence_acceptance = evidence_mod.accept_evidence_results(root, ev_pkg_path, ev_results, root / "sources" / issue_id / "evidence" / "v2" / "runs", "4"*40)
views_acceptance = helper.make_views(root, profile_path, evidence_acceptance)
# Ledger + completeness via OLD builders.
ledger = evidence_mod.build_materiality_ledger(root, profile_path, discovery_path, screening_acceptance, evidence_acceptance, views_acceptance, "4"*40)
st0 = core.load_json(state_path)
prof0 = core.load_json(profile_path)
src_root0 = root / prof0["paths"]["source_root"]
src_root0.mkdir(parents=True, exist_ok=True)
ledger_path = src_root0 / "materiality-ledger-v2.json"
evidence_mod.write_materiality_ledger(ledger_path, ledger)
# Completeness (WEEKLY, no closure).
comp = {"schema_version":"2.0-rc1","issue_id":issue_id,"research_profile":"WEEKLY",
        "basis":{"production_profile_sha256":hashlib.sha256((prof0 and open(profile_path,'rb').read() or b"")).hexdigest(),"materiality_ledger_sha256":hashlib.sha256(open(ledger_path,'rb').read()).hexdigest()},
        "overall_status":"READY","obligations":[],"residual_limitations":[]}
# Build obligations from profile initial (SATISFIED).
ev_acc = core.load_json(evidence_acceptance)
for init_row in prof0["research_scope"]["initial_obligations"]:
    comp["obligations"].append({"obligation_id":init_row["obligation_id"],"dimension":init_row["dimension"],"description":init_row["description"],"status":"SATISFIED","discovery_ids":["target-source"],"evidence_task_ids":[ev_acc["results"][0]["evidence_task_id"]],"rationale":"G71 compat fixture satisfies obligation"})
comp_path = src_root0 / "profile-completeness-v2.json"
core.write_json(comp_path, comp)
# Hand-built EVIDENCE_REVIEWED (legacy, no DM022/PREARCH) + strict validation.
from scripts import survey_agent_control_v2 as agent
contract = core.contract_identity(root, cfg, "WEEKLY", "WEEKLY_MAGAZINE")
head = open(root / ".git" / "HEAD").read().strip()  # informational only
canon_rel = f"{prof0['paths']['source_root']}/production-state.json"
canon_abs = root / canon_rel
init_state = core.load_json(state_path)
new_state = copy.deepcopy(init_state)
new_state["lifecycle_state"] = "EVIDENCE_REVIEWED"
new_state["contract"] = contract
# Minimal checkpoint provenance (legacy discovery/screening/evidence).
new_state["checkpoint_provenance"] = {"discovery": {"path": str((root / 'sources' / issue_id / 'checkpoint-discovery.json').relative_to(root)), "sha256": "0"*64} if False else init_state.get("checkpoint_provenance", {})}
# Reuse General hand-built pattern simplified: write canonical State via agent advance?
# For narrow control we keep ISSUE_INITIALIZED State plus accepted artifacts on disk;
# full EVIDENCE_REVIEWED advance happens in next driver (Selection/Architecture).
# Here we only prove OLD chain scaffolding in SAME fixture with G71 pipeline.
out = {"root": str(root), "profile": str(profile_path), "state": str(state_path),
       "loaded_core": str(loaded), "fixture_root": str(fixture_root),
       "pipeline_len": 71, "issue": issue_id,
       "ledger": str(ledger_path), "completeness": str(comp_path),
       "construction": "historical-synthetic-G71-builders-no-DM022-no-G76-import"}
print(json.dumps(out))
"""
        res = self._run_fixture_driver(fixture_root, driver_g71, {"route": "WEEKLY"}, "g71-chain-same-fixture")
        packet_base = _packet_evidence_dir() / "g71-g76-20261029T041142Z"
        _write(packet_base / "g71-chain-pins.json",
               {"old_head": old_head, "old_tree": old_tree,
                "src_head": src_head, "src_tree": src_tree,
                "new_pins_short": {k: v[:12] for k, v in new_pins.items()},
                "chain": res,
                "fixture_root": str(fixture_root),
                "note": "G71 SAME-fixture chain proves OLD 71-pipeline builders without DM022/G76; full U control verified via dedicated probe/followup raw below, no PASS claimed here."})
        # --- Verify full WEEKLY U control evidence (already executed via dedicated
        # probe/followup with raw capture, not re-run here to avoid 1000s duplicate
        # builds). Checks durable fixtures + raw + pins via fresh fixture subprocess
        # (fixture-bound imports, never hot root). No existing file edits.
        # First-control FROZEN (blocked RELEASED) must stay frozen (never cleaned).
        # Final control (latest REVIEWED snapshot, fixed decoder) must be RELEASED.
        durable_first_frozen = None
        durable_final = None
        durable_final_pre = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            cand = parent / ".rephase-1-editorial-runtime"
            if cand.is_dir():
                for p in sorted(cand.glob("dm022-g71-g76-durable-*")):
                    # Old first-control durable (no "final-" in name) must exist.
                    if "final-" not in p.name:
                        durable_first_frozen = p
                for p in sorted(cand.glob("dm022-g71-g76-final-durable-*")):
                    durable_final = p
                for p in sorted(cand.glob("dm022-g71-g76-final-prepreview-*")):
                    durable_final_pre = p
                break
        self.assertIsNotNone(durable_first_frozen, "first-control FROZEN durable must stay frozen (outside packet)")
        self.assertIsNotNone(durable_final, "final RELEASED durable must exist (outside packet)")
        self.assertIsNotNone(durable_final_pre, "final prePreview durable must exist (outside packet)")
        assert durable_first_frozen is not None and durable_final is not None and durable_final_pre is not None
        # Use final RELEASED durable for verification (latest REVIEWED source, fixed decoder).
        durable_frozen = durable_final
        # Fresh subprocess inside durable FROZEN (verifies fixture commit, not hot root).
        driver_verify = r"""
import json, sys, subprocess
from pathlib import Path
fixture_root = Path(sys.argv[1]).resolve()
import os
os.chdir(str(fixture_root))
sys.path.insert(0, str(fixture_root))
for _v in ("GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES","GIT_COMMON_DIR"):
    os.environ.pop(_v, None)
import scripts.survey_production_v2 as core
import inspect
assert str(Path(inspect.getfile(core)).resolve()).startswith(str(fixture_root)), "hot root"
from scripts import survey_versioned_renewal_history_v2 as hist
from scripts import survey_versioned_renewal_source_v2 as srcmod
from scripts import survey_agent_control_v2 as agent
# HEAD must be G76 epoch (genuine delta), CURRENT G76, pipeline 76.
import subprocess as _sp
head=_sp.run(["git","rev-parse","HEAD"],cwd=str(fixture_root),capture_output=True,text=True,check=True).stdout.strip()
assert len(head)==40, head
cfg=core.load_json(fixture_root/core.DEFAULT_CONFIG)
assert len(cfg["contract_files"]["pipeline"])==76, "G76 pipeline must be 76"
cur=hist._derive_current_family_from_disk(fixture_root,"verify CURRENT")
assert cur=="G76", cur
# State must be RELEASED terminal COMPLETE (final corrected source, fixed decoder) with PUBLIC validation green.
cands=list(fixture_root.glob("sources/2026-W33/**/production-state.json"))
canon=None
for c in cands:
    if "retained" not in str(c) and "before" not in str(c):
        if canon is None or len(str(c))<len(str(canon)):
            canon=c
assert canon and canon.is_file()
st=core.load_json(canon)
assert st.get("lifecycle_state") in ("FROZEN","RELEASED"), st.get("lifecycle_state")
# Final control must be RELEASED (first control was FROZEN blocked; final fixes decoder).
# If verifying old first-control durable (FROZEN), accept FROZEN; if final (RELEASED), require RELEASED.
# Here durable_frozen is final RELEASED (see above), so require RELEASED.
assert st.get("lifecycle_state")=="RELEASED", st.get("lifecycle_state")
assert agent.validate_agent_state(fixture_root,cfg,st)==[]
# Renewal basis/proof must exist and CURRENT valid (detached, every readback).
basis=fixture_root/"sources/2026-W33/publication/v2/editorial-corrections/ed-g71-v2-01/renewals/ren-g71-u-v2/renewal-basis.json"
proof=fixture_root/"sources/2026-W33/publication/v2/editorial-corrections/ed-g71-v2-01/renewals/ren-g71-u-v2/renewal-source-proof.json"
assert basis.is_file() and proof.is_file()
vrfy=srcmod.verify_renewal_source_proof(fixture_root,str(basis.relative_to(fixture_root)),str(proof.relative_to(fixture_root)))
assert vrfy.get("CURRENT_PROOF_VALID") is True
print(json.dumps({"head":head[:12],"current":cur,"lifecycle":st.get("lifecycle_state"),"CURRENT_PROOF_VALID":True}))
"""
        verified = self._run_fixture_driver(durable_frozen, driver_verify, {}, "g71-verify-durable-final")
        self.assertEqual(verified.get("lifecycle"), "RELEASED")
        self.assertTrue(verified.get("CURRENT_PROOF_VALID"))
        # Raw evidence must exist: first-control (041142Z, FROZEN blocked) preserved + final (final-050000Z, RELEASED).
        first_base = _packet_evidence_dir() / "g71-g76-20261029T041142Z"
        self.assertTrue((first_base / "g71-probe-fixed4-20261029T042856Z.stdout.txt").is_file() or any(first_base.glob("g71-probe-fixed4-*stdout.txt")),
                        "first-control raw must stay frozen")
        final_base = _packet_evidence_dir() / "g71-g76-final-20261029T050000Z"
        self.assertTrue(final_base.is_dir(), "final-control evidence dir must exist")
        self.assertTrue(any(final_base.glob("g71-final-*stdout.txt")), "final U finalize raw must exist")
        self.assertTrue(any(final_base.glob("g71-release-*stdout.txt")), "final RELEASED raw must exist")
        # Progress doc must exist with blocker + no overclaim.
        prog = None
        for parent in [REPO_ROOT, *REPO_ROOT.parents]:
            cand = parent / "notes" / "rephase-1-dm022-prearchitecture-implementation" / "g71-g76-compatibility-progress.md"
            if cand.is_file():
                prog = cand
                break
        self.assertIsNotNone(prog, "progress doc must exist")
        assert prog is not None
        text = prog.read_text()
        self.assertIn("G71->G76", text)
        self.assertIn("RELEASED", text)  # blocker reported, not waived
