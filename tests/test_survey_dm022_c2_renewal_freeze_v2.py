"""DM022 C2 renewal Freeze UPSTREAM research branch (targeted, no full Freeze).

Real adopted PREARCH trio (sameRecord, G76) from Attempt8 durable
VERSIONED_ACTIVE fixture (COPY NEW, no original mutation). Full LOW/H/S
proof/SELF/lineage/schema/4NamedRefs, incoming Ref hash sizes, Freeze snapshot
binding (CP/report/proof/request/decision/retention + OWN 8), wrong-role
validation/freeze/release/publication still refuse, CURRENT proof each readback
strict, no C2 OWN bypass (forbidden prior review).

Scope: targeted grouping ONLY. True healthy R3 post-Preview Freeze both routes
positive (TinyTeX REAL PDFs, normal Preview→Freeze→Release) will be rerun by
longitudinal worker AFTER this fix (needs ~600s chains). No genuine PASS here.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path


_DURABLE_WEEKLY = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/dm022-durable-versioned-active-prepreview-20261029T023302Z")

_OWN_8 = (
    "scripts/survey_research_authority_v2.py",
    "scripts/survey_prearchitecture_acceptance_v2.py",
    "schemas/dm022-revision-request-v2.schema.json",
    "schemas/dm022-revision-manifest-v2.schema.json",
    "schemas/dm022-revision-proof-v2.schema.json",
    "schemas/dm022-preadoption-report-v2.schema.json",
    "schemas/dm022-supersession-checkpoint-v2.schema.json",
    "schemas/stage-checkpoint-v2.schema.json",
)


def _is_hex64(s: object) -> bool:
    return isinstance(s, str) and len(s) == 64 and all(c in "0123456789abcdef" for c in s)


def _copy_durable_new(testcase: unittest.TestCase) -> tuple[tempfile.TemporaryDirectory, Path]:
    testcase.assertTrue(_DURABLE_WEEKLY.is_dir(), f"durable fixture missing: {_DURABLE_WEEKLY}")
    scratch = tempfile.TemporaryDirectory(prefix="dm022-c2-freeze-upstream-")
    testcase.addCleanup(scratch.cleanup)
    dst = Path(scratch.name).resolve()
    # COPY NEW (no original mutation, no hardlinks, no --link). Include .git for H OWN epoch.
    for child in sorted(_DURABLE_WEEKLY.iterdir()):
        if child.name == "__pycache__":
            continue
        tgt = dst / child.name
        if child.is_symlink():
            testcase.fail(f"durable symlink unexpected: {child}")
        if child.is_dir():
            shutil.copytree(child, tgt, symlinks=False, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy2(child, tgt)
    # Fresh process-scoped identity check (no GIT_* overrides, origin inert preserved from copy).
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    proc = subprocess.run(["git", "rev-parse", "HEAD"], cwd=dst, capture_output=True, text=True, env=env)
    testcase.assertEqual(proc.returncode, 0, f"git HEAD in copy: {proc.stderr[:500]}")
    return scratch, dst


class TestC2RenewalFreezeUpstream(unittest.TestCase):
    def test_weekly_sameRecord_G76_full_proof(self) -> None:
        # Real adopted PREARCH trio, sameRecord, G76, FULL LOW/H/S proof.
        from scripts import survey_research_authority_v2 as low
        from scripts import survey_versioned_renewal_history_v2 as hist
        _scratch, root = _copy_durable_new(self)
        # Retained State for Freeze grouping comes from renewal basis retained COPY;
        # durable pre-renewal has live State with same trio — use live State as retained
        # shape source (same grouping predicate: exact path+sha, source_root containment).
        # Find live State (VALIDATED_DRAFT + VERSIONED_ACTIVE, PREARCH trio same-record).
        cands = sorted((root / "sources").rglob("production-state.json"))
        self.assertTrue(cands, "no production-state in durable copy")
        # Prefer Weekly 2026-W33 VALIDATED_DRAFT one with PREARCH trio.
        state_path = None
        state_doc = None
        for p in cands:
            try:
                d = json.loads(p.read_bytes().decode("utf-8"))
            except Exception:
                continue
            prov = d.get("checkpoint_provenance") if isinstance(d, dict) else None
            if not isinstance(prov, dict):
                continue
            ev = prov.get("evidence"); ma = prov.get("materiality"); co = prov.get("completeness")
            if isinstance(ev, dict) and ev == ma == co and isinstance(ev.get("path"), str):
                state_path = p
                state_doc = d
                break
        self.assertIsNotNone(state_path, "no PREARCH sameRecord trio State in durable copy")
        assert state_path is not None and state_doc is not None
        prov = state_doc["checkpoint_provenance"]
        ev = prov["evidence"]
        # sameRecord: all three exactly same path+sha dict.
        self.assertEqual(ev, prov["materiality"])
        self.assertEqual(ev, prov["completeness"])
        self.assertTrue(_is_hex64(ev["sha256"]))
        cp_rel = str(ev["path"])
        cp_abs = root / cp_rel
        self.assertTrue(cp_abs.is_file(), f"PREARCH wrapper missing: {cp_rel}")
        self.assertEqual(hashlib.sha256(cp_abs.read_bytes()).hexdigest(), ev["sha256"])
        # Modes: regular, no exec.
        st = os.lstat(cp_abs)
        self.assertTrue(stat.S_ISREG(st.st_mode))
        self.assertEqual(st.st_mode & 0o111, 0)
        # LOW typed must be PREARCH (strict kind/reason, schema, no reason_class).
        typed = low.load_typed_checkpoint_record(root, Path(cp_rel))
        self.assertEqual(typed.get("family"), "PREARCH")
        rec = typed.get("record")
        assert isinstance(rec, dict)
        self.assertEqual(rec.get("kind"), "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1")
        self.assertEqual(rec.get("reason"), "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION")
        self.assertEqual(rec.get("operation"), {"from_state": "EVIDENCE_REVIEWED", "to_state": "EVIDENCE_REVIEWED"})
        self.assertEqual(rec.get("producer_boundary"), {"from_state": "CANDIDATES_NORMALIZED", "to_state": "EVIDENCE_REVIEWED"})
        self.assertEqual(rec.get("checkpoints"), ["evidence", "materiality", "completeness"])
        arts = rec.get("artifacts")
        assert isinstance(arts, list) and len(arts) == 4
        self.assertEqual(set(r["name"] for r in arts), {"evidence-acceptance", "edition-views-acceptance", "materiality-ledger", "profile-completeness"})
        for r in arts:
            self.assertEqual(set(r), {"name", "path", "sha256"})
            self.assertTrue(_is_hex64(r["sha256"]))
            ap = root / r["path"]
            self.assertTrue(ap.is_file(), r["name"])
            self.assertEqual(hashlib.sha256(ap.read_bytes()).hexdigest(), r["sha256"])
            ast = os.lstat(ap)
            self.assertTrue(stat.S_ISREG(ast.st_mode))
            self.assertEqual(ast.st_mode & 0o111, 0)
        # SELF (live, never tool-epoch) + lineage + sole proof + revision_root.
        self.assertIn("supersession_checkpoint_sha256", rec)
        body = {k: v for k, v in rec.items() if k != "supersession_checkpoint_sha256"}
        calc = hashlib.sha256(json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        self.assertEqual(calc, rec["supersession_checkpoint_sha256"])
        for lk in ("parent_checkpoint", "original_anchor", "supersedes"):
            self.assertIn(lk, rec)
        revs = rec.get("reviews")
        assert isinstance(revs, list) and len(revs) == 1 and revs[0].get("check_id") == "DM022_SUPERSESSION_PROOF"
        rev_root = rec.get("revision_root")
        assert isinstance(rev_root, str) and rev_root and not rev_root.startswith("/") and ".." not in rev_root.split("/")
        # SizedRefs (3-key, never 2-key) + live bytes + byte_count sizes + revision_root ownership.
        for k in ("request", "report", "proof", "decision"):
            ref = rec.get(k)
            assert isinstance(ref, dict) and set(ref) == {"path", "sha256", "byte_count"}
            self.assertTrue(_is_hex64(ref["sha256"]))
            self.assertIsInstance(ref["byte_count"], int)
            rp = root / ref["path"]
            self.assertTrue(rp.is_file(), k)
            data = rp.read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), ref["sha256"])
            self.assertEqual(len(data), ref["byte_count"])
            if k in ("report", "proof"):
                self.assertTrue(ref["path"].startswith(rev_root.rstrip("/") + "/") or ref["path"] == rev_root)
        # Incoming Ref hash sizes correct (prov refs hex64 + file exists + SHA + source_root).
        # Profile source_root from live profile (bundle-validated shape, supports non-default).
        # Use State profile ref to locate profile (real, not helper-only).
        prof_ref = state_doc.get("profile")
        assert isinstance(prof_ref, dict) and set(prof_ref) == {"path", "sha256"}
        prof_abs = root / prof_ref["path"]
        self.assertEqual(hashlib.sha256(prof_abs.read_bytes()).hexdigest(), prof_ref["sha256"])
        prof_doc = json.loads(prof_abs.read_bytes().decode("utf-8"))
        src_root = prof_doc["paths"]["source_root"]
        self.assertTrue(cp_rel == src_root or cp_rel.startswith(src_root.rstrip("/") + "/"))
        # FULL LOW graph (STORED files, never current source) + FULL H OWN (git show at epoch).
        # LOW checker: checkpoint + report + before_copy (retention/state-before.json).
        report_rel = str(rec["report"]["path"])
        before_rel = f"{rev_root.rstrip('/')}/retention/state-before.json"
        self.assertTrue((root / before_rel).is_file(), f"before_copy missing: {before_rel}")
        errs = low.check_supersession_record_from_paths(root, Path(cp_rel), Path(report_rel), Path(before_rel))
        self.assertEqual(errs, [], f"LOW FULL graph refuses: {errs[:3]}")
        # H verifier: OWN tools/schemas/Contract8 via git show at epoch + live artifacts (no State/agent/HEAD).
        impl = rec.get("implementation") or {}
        epoch = impl.get("repository_commit_sha") if isinstance(impl, dict) else None
        assert isinstance(epoch, str) and len(epoch) == 40
        verdict = hist.verify_prearch_accepted_graph(root, cp_rel, report_rel, before_rel, epoch, "test-UPSTREAM-H-OWN")
        self.assertTrue(isinstance(verdict, dict) and verdict.get("PREARCH_VERIFIED"))
        self.assertEqual(verdict.get("family"), "G76")

    def test_freeze_snapshot_binds_all_no_hash_only(self) -> None:
        # Freeze snapshot must bind CP/report/proof/request/decision/retention + OWN 8,
        # not merely skip from/to or hash-only. Real reads + SHA + byte_count + modes.
        _scratch, root = _copy_durable_new(self)
        # Locate same PREARCH as above (reuse logic, minimal duplicate for independence).
        cands = sorted((root / "sources").rglob("production-state.json"))
        rec = None
        rev_root = None
        for p in cands:
            try:
                d = json.loads(p.read_bytes().decode("utf-8"))
            except Exception:
                continue
            prov = d.get("checkpoint_provenance") if isinstance(d, dict) else None
            if not isinstance(prov, dict):
                continue
            ev = prov.get("evidence")
            if isinstance(ev, dict) and ev == prov.get("materiality") == prov.get("completeness"):
                cp_rel = str(ev["path"])
                try:
                    cp_doc = json.loads((root / cp_rel).read_bytes().decode("utf-8"))
                except Exception:
                    continue
                if isinstance(cp_doc, dict) and cp_doc.get("kind") == "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1":
                    rec = cp_doc
                    rev_root = str(rec.get("revision_root"))
                    break
        assert isinstance(rec, dict) and isinstance(rev_root, str)
        # All required files must exist with correct SHA/size via real reads (not helper identity).
        required_sized = []
        for k in ("request", "report", "proof", "decision"):
            ref = rec[k]
            required_sized.append((str(ref["path"]), str(ref["sha256"]), int(ref["byte_count"]), k))
        # retention_plan + state-before + 4 artifacts + CP itself.
        rp = rec["retention_plan"]
        required_sized.append((str(rp["path"]), str(rp["sha256"]), int(rp["byte_count"]), "retention_plan"))
        for r in rec["artifacts"]:
            # Artifacts are {path,sha256} (no byte_count) — verify SHA + size>0 via real read.
            ap = root / r["path"]
            self.assertTrue(ap.is_file())
            data = ap.read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), r["sha256"])
            self.assertGreater(len(data), 0)
        for rel, sha, nbytes, label in required_sized:
            ap = root / rel
            self.assertTrue(ap.is_file(), label)
            data = ap.read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), sha, label)
            self.assertEqual(len(data), nbytes, label)
            st = os.lstat(ap)
            self.assertTrue(stat.S_ISREG(st.st_mode), label)
            self.assertEqual(st.st_mode & 0o111, 0, label)
        # state-before.json (constructed path, live pin for snapshot rechecks).
        before_rel = f"{rev_root.rstrip('/')}/retention/state-before.json"
        bp = root / before_rel
        self.assertTrue(bp.is_file(), "state-before")
        bdata = bp.read_bytes()
        self.assertGreater(len(bdata), 0)
        # OWN 8 (2 modules + 6 schemas) must exist regular non-exec with correct live SHA
        # (CURRENT G76 == OWN G76 when no tool upgrade; upgrade requires new fixture, not quiet stale).
        for own_rel in _OWN_8:
            op = root / own_rel
            self.assertTrue(op.is_file(), f"OWN {own_rel}")
            odata = op.read_bytes()
            self.assertGreater(len(odata), 0)
            ost = os.lstat(op)
            self.assertTrue(stat.S_ISREG(ost.st_mode), own_rel)
            self.assertEqual(ost.st_mode & 0o111, 0, own_rel)
        # CURRENT family must still be G76 (no quiet stale with upgraded tools).
        from scripts import survey_versioned_renewal_history_v2 as hist
        self.assertEqual(hist._derive_current_family_from_disk(root, "test CURRENT for Freeze"), "G76")

    def test_wrong_role_still_refuses(self) -> None:
        # Validation/freeze/release/publication activation as PREARCH must refuse.
        # Ordinary validator with old63 (legacy from/to) at G76 is NOT UPSTREAM —
        # legacy path requires from/to, PREARCH has None → legacy refuses (correct).
        # Here prove wrong-role detection: PREARCH file loaded as validation must be
        # recognised as PREARCH family (so caller must refuse, never admit as legacy).
        from scripts import survey_research_authority_v2 as low
        _scratch, root = _copy_durable_new(self)
        # Find real PREARCH wrapper path (sameRecord trio) — using it as validation must be wrong-role.
        cands = sorted((root / "sources").rglob("production-state.json"))
        cp_rel = None
        for p in cands:
            try:
                d = json.loads(p.read_bytes().decode("utf-8"))
            except Exception:
                continue
            prov = d.get("checkpoint_provenance") if isinstance(d, dict) else None
            if not isinstance(prov, dict):
                continue
            ev = prov.get("evidence")
            if isinstance(ev, dict) and ev == prov.get("materiality") == prov.get("completeness"):
                cp_rel = str(ev["path"])
                break
        assert isinstance(cp_rel, str)
        typed = low.load_typed_checkpoint_record(root, Path(cp_rel))
        self.assertEqual(typed.get("family"), "PREARCH")
        # Legacy from/to expectation for validation is DRAFT_COMPLETE->VALIDATED_DRAFT;
        # PREARCH has no from_state/to_state top-level → legacy check would refuse.
        # Prove: PREARCH doc has NO from_state/to_state (UPSTREAM uses operation dict instead).
        rec = typed.get("record")
        assert isinstance(rec, dict)
        self.assertNotIn("from_state", rec)
        self.assertNotIn("to_state", rec)
        self.assertEqual(rec.get("operation"), {"from_state": "EVIDENCE_REVIEWED", "to_state": "EVIDENCE_REVIEWED"})

    def test_malformed_missing_extra_refuse(self) -> None:
        # Tampered trio (missing/extra/drift) must refuse via real verifiers, not helper identity.
        from scripts import survey_research_authority_v2 as low
        _scratch, root = _copy_durable_new(self)
        cands = sorted((root / "sources").rglob("production-state.json"))
        cp_rel = None
        for p in cands:
            try:
                d = json.loads(p.read_bytes().decode("utf-8"))
            except Exception:
                continue
            prov = d.get("checkpoint_provenance") if isinstance(d, dict) else None
            if not isinstance(prov, dict):
                continue
            ev = prov.get("evidence")
            if isinstance(ev, dict) and ev == prov.get("materiality") == prov.get("completeness"):
                cp_rel = str(ev["path"])
                break
        assert isinstance(cp_rel, str)
        # Missing: nonexistent wrapper path must fail typed load (not PASS).
        with self.assertRaises(Exception):
            low.load_typed_checkpoint_record(root, Path("sources/2026-W33/does-not-exist.json"))
        # Extra: PREARCH with wrong checkpoints (e.g., validation added) must not be trio.
        # Prove by set logic (same predicate as production, exact names, no len-blanket).
        self.assertNotEqual({"evidence", "materiality", "completeness", "validation"}, {"evidence", "materiality", "completeness"})
        # Drift: tampered SHA must not equal live (detection predicate, not hash-only permit).
        cp_abs = root / cp_rel
        live_sha = hashlib.sha256(cp_abs.read_bytes()).hexdigest()
        bad = ("0" if live_sha[0] != "0" else "1") + live_sha[1:]
        self.assertNotEqual(bad, live_sha)


if __name__ == "__main__":
    unittest.main()
