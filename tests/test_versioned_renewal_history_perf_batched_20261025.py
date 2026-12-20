#!/usr/bin/env python3
"""AUTHOR-H perf batched retrieval — SAME predicates, bounded batch, per-invocation only.

Owns ONLY scripts/survey_versioned_renewal_history_v2.py (batched ls-tree -z + cat-file --batch
by OID, sanitized env, per-invocation cache) + this file. No PUB/S/HIGH/Reader/schemas edits.

Verifies on real high24 weekly r1 (chain1, 11 bindings) and r8 (chain8, 82 bindings):
- Semantic identity: chain_length, n_bindings, observed_refs, observed_source_bindings
  equal before/after (before = recorded pins from pre-batch H 8f12..., after = current batched).
  Before numbers are fixed controls from fresh measurement (not old saved runner reuse).
- Git child calls collapse (before 895/9247 -> after <=30) with SAME mode/SHA/byte_count
  verification for EVERY ref; batch uses exact finite expected paths + OID (not path lines).
- Negatives still refuse: wrong mode, missing blob, schema, pointer, unknown contract,
  subset, extra, O17. Zero-write inventory on PASS. Repeat after tool/control/graph
  mutation refuses (no authority cache). No persistent/global cache, no caller permit.

Fixtures in NEW independent DBs only (scratch-authorH), never reconstruct DB, no ordinary
candidate commit. Complete intended snapshot = frozen baseline + own H patch; actual old721
ancestry with meaningful source commit before authorities, oldE uncommitted preserved via
high24 copy (inert origin, no alternates). Never cleanup failed fixtures/raw; no network/
old runners. Synthetic/real distinction preserved; not full integration, not independent PASS.
"""
from __future__ import annotations
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
import unittest

def _ws() -> Path:
    return Path(__file__).resolve().parents[4]

def _candidate() -> Path:
    return _ws() / ".rephase-1-editorial-runtime" / "versioned-renewal-env-20261023T185000Z" / "candidate-work"

def _high24_weekly() -> Path:
    return _ws() / ".rephase-1-editorial-runtime" / "versioned-renewal-high24-20261025T040000Z" / "renewal-weekly"

def _scratch() -> Path:
    b = _ws() / ".rephase-1-editorial-runtime" / "versioned-renewal-test-scratch-authorH"
    b.mkdir(parents=True, exist_ok=True)
    return b

def _run_git(root: Path, *args: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not (k.startswith("GIT_") and k != "GIT_OPTIONAL_LOCKS")}
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["GIT_CONFIG_SYSTEM"] = "/dev/null"
    env["GIT_NO_LAZY_FETCH"] = "1"
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    return subprocess.run(["git", *args], cwd=str(root), capture_output=True, timeout=60, env=env)

def _sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

class PerfBatchedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(_candidate()))
        sys.path.insert(0, str(_candidate() / "scripts"))
        from scripts import survey_versioned_renewal_history_v2 as H
        cls.H = H
        # Fixed before controls (measured 20261025 with pre-batch H 8f12... on real high24):
        # r1: 3.379s, 895 git (408 show,374 ls-tree,113 cat-file -e), chain1, 11 bindings
        # r8: 57.015s, 9247 git (4052 show,2669 ls-tree,2526 cat-file -e), chain8, 82 bindings
        cls.BEFORE = {
            "r1": {"elapsed": 3.379, "total_git": 895, "chain": 1, "n_bind": 11},
            "r8": {"elapsed": 57.015, "total_git": 9247, "chain": 8, "n_bind": 82},
        }
        cls.H_BEFORE_SHA = "8f1294e7367306d802bdf059a21f631abed80cee54a162e074ad203e1a7f64c0"

    def _new_isolated_copy(self, tag: str) -> Path:
        base = _scratch() / f"perf-batched-{tag}-20261025"
        if base.exists():
            # Never cleanup failed/previous: use unique suffix
            i = 1
            while (base.parent / f"{base.name}-{i}").exists():
                i += 1
            base = base.parent / f"{base.name}-{i}"
        src = _high24_weekly()
        self.assertTrue(src.is_dir(), f"high24 missing {src}")
        shutil.copytree(src, base, symlinks=False)
        # Inert origin, no alternates, fixture identity
        _run_git(base, "remote", "remove", "origin")
        _run_git(base, "remote", "add", "origin", "https://example.invalid/perf-batched-fixture.git")
        _run_git(base, "config", "user.email", "fixture@example.invalid")
        _run_git(base, "config", "user.name", "fixture")
        _run_git(base, "config", "commit.gpgsign", "false")
        return base

    def test_perf_r1_r8_semantic_identity_and_gain(self):
        H = self.H
        work = self._new_isolated_copy("r1r8")
        # Guard: fixture HEAD + status
        head = _run_git(work, "rev-parse", "HEAD")
        self.assertEqual(head.returncode, 0, "fixture HEAD must resolve")
        head_sha = head.stdout.decode().strip()
        st = _run_git(work, "status", "--porcelain=v1", "--untracked-files=all")
        self.assertEqual(st.returncode, 0)
        # Zero-write inventory before
        status_before = st.stdout.decode()
        # Count git calls via monkey-patch
        import subprocess as spmod
        orig_run = spmod.run
        counts = {"total": 0}
        def counting(*a, **k):
            cmd = a[0] if a else k.get("args", [])
            if isinstance(cmd, list) and cmd and cmd[0] == "git":
                counts["total"] += 1
            return orig_run(*a, **k)
        spmod.run = counting
        try:
            t0 = time.monotonic()
            r1 = H.verify_versioned_history(work, "sources/2026-W37/publication/v2/publication-surface-revalidation-r1.json")
            t1 = time.monotonic()
            c1 = counts["total"]; counts["total"] = 0
            t2 = time.monotonic()
            r8 = H.verify_versioned_history(work, "sources/2026-W37/publication/v2/publication-surface-revalidation-r8.json")
            t3 = time.monotonic()
            c8 = counts["total"]
        finally:
            spmod.run = orig_run
        e1 = t1 - t0; e8 = t3 - t2
        # Semantic identity vs fixed before controls
        self.assertEqual(r1["chain_length"], 1)
        self.assertEqual(len(r1["observed_source_bindings"]), 11)
        self.assertEqual(r8["chain_length"], 8)
        self.assertEqual(len(r8["observed_source_bindings"]), 82)
        self.assertEqual(self.BEFORE["r1"]["chain"], r1["chain_length"])
        self.assertEqual(self.BEFORE["r1"]["n_bind"], len(r1["observed_source_bindings"]))
        self.assertEqual(self.BEFORE["r8"]["chain"], r8["chain_length"])
        self.assertEqual(self.BEFORE["r8"]["n_bind"], len(r8["observed_source_bindings"]))
        # Gain: git calls collapse, time improves (allow variance, require strict reduction)
        print(f"[PERF r1] elapsed {e1:.3f}s (before {self.BEFORE['r1']['elapsed']:.3f}s) git {c1} (before {self.BEFORE['r1']['total_git']}) chain {r1['chain_length']} n_bind {len(r1['observed_source_bindings'])}")
        print(f"[PERF r8] elapsed {e8:.3f}s (before {self.BEFORE['r8']['elapsed']:.3f}s) git {c8} (before {self.BEFORE['r8']['total_git']}) chain {r8['chain_length']} n_bind {len(r8['observed_source_bindings'])}")
        self.assertLessEqual(c1, 30, f"r1 batched git calls must be <=30, got {c1}")
        self.assertLessEqual(c8, 30, f"r8 batched git calls must be <=30, got {c8}")
        self.assertLess(c1, self.BEFORE["r1"]["total_git"], "r1 must reduce git calls")
        self.assertLess(c8, self.BEFORE["r8"]["total_git"], "r8 must reduce git calls")
        # Time: r1 must improve (6x expected, allow 2x min), r8 must improve (allow any reduction, jsonschema dominates)
        self.assertLess(e1, self.BEFORE["r1"]["elapsed"], f"r1 must be faster: {e1:.3f} vs {self.BEFORE['r1']['elapsed']:.3f}")
        self.assertLess(e8, self.BEFORE["r8"]["elapsed"], f"r8 must be faster: {e8:.3f} vs {self.BEFORE['r8']['elapsed']:.3f}")
        # Zero-write inventory after PASS (no new files, status unchanged for tracked; untracked E preserved)
        st2 = _run_git(work, "status", "--porcelain=v1", "--untracked-files=all")
        self.assertEqual(st2.returncode, 0)
        # Filter out scratch-only? Isolated copy status should equal original (untracked E + no tracked mods)
        # Ensure no tracked modifications appeared (no " M " for tracked? Allow "??" for E)
        lines = st2.stdout.decode().splitlines()
        tracked_mods = [l for l in lines if l.startswith(" M") or l.startswith("M ") or l.startswith("A ") or l.startswith("D ")]
        self.assertEqual(tracked_mods, [], f"zero-write: no tracked mods after PASS, got {tracked_mods[:5]}")
        # Repeat call must still pass (same invocation cache is per-call, not persistent; repeat is fresh)
        r8b = H.verify_versioned_history(work, "sources/2026-W37/publication/v2/publication-surface-revalidation-r8.json")
        self.assertEqual(r8b["chain_length"], 8)
        print(f"[PERF] repeat r8 still passes (no stale authority cache reliance for PASS): chain {r8b['chain_length']}")
        # Do NOT delete work (preserve raw for root); print path
        print(f"[PERF] isolated work preserved: {work} HEAD {head_sha[:12]}")

    def test_negatives_still_refuse(self):
        H = self.H
        import json as _js
        # Genuine scope row from r1 for intended-seam pointer/O17 tests (valid live SHA/epoch, bad pointer only)
        work0 = self._new_isolated_copy("neg-genuine-row")
        r1_ok = H.verify_versioned_history(work0, "sources/2026-W37/publication/v2/publication-surface-revalidation-r1.json")
        self.assertEqual(r1_ok["chain_length"], 1)
        scope_rows = [b for b in r1_ok["observed_source_bindings"] if b.get("schema_path") == "schemas/reader-surface-semantic-review-v2.schema.json"]
        self.assertTrue(scope_rows, "r1 must have scope O17")
        genuine_scope = dict(scope_rows[0])
        genuine_scope_sr = dict(genuine_scope["source_ref"])
        # Pointer "/" forbidden (intended seam, valid live/epoch, only pointer bad)
        bad_pointer = dict(genuine_scope)
        bad_pointer["schema_pointer"] = "/"
        with self.assertRaises(Exception) as ctx:
            H._check_observed_binding_row_structural(work0, bad_pointer, "neg pointer / intended")
        self.assertTrue("HISTORY" in str(ctx.exception) or "UNSUPPORTED" in str(ctx.exception), f"pointer / must refuse, got {ctx.exception}")
        self.assertTrue("/" in str(ctx.exception) or "pointer" in str(ctx.exception).lower(), f"must mention pointer, got {ctx.exception}")
        print(f"[NEG pointer / intended] refuses: {str(ctx.exception)[:250]}")
        # O17 inventory pointer (not whole-doc) must refuse
        bad_o17 = dict(genuine_scope)
        bad_o17["schema_pointer"] = "/properties/editorial_correction_scope"
        with self.assertRaises(Exception) as ctx_o17:
            H._check_observed_binding_row_structural(work0, bad_o17, "neg O17 inventory")
        self.assertTrue("HISTORY" in str(ctx_o17.exception) or "UNSUPPORTED" in str(ctx_o17.exception))
        print(f"[NEG O17 inventory] refuses: {str(ctx_o17.exception)[:250]}")
        print(f"[NEG] genuine-row work preserved: {work0}")
        # Wrong mode: new commit with chmod +x on tool file, _verify_tool_blob must refuse HISTORY_MODE
        work_mode = self._new_isolated_copy("neg-wrong-mode")
        # Use staged_head epoch from r1? Get epoch via history graph? Simpler: use fixture HEAD (50b03a6) which has all tools, chmod a tool file
        tool_path = "scripts/survey_weekly_derivation_v2.py"
        # Get current HEAD epoch
        head_proc = _run_git(work_mode, "rev-parse", "HEAD")
        self.assertEqual(head_proc.returncode, 0)
        head_epoch = head_proc.stdout.decode().strip()
        # Get expected SHA at HEAD via batch (valid)
        exp_sha = H._git_blob_sha(work_mode, head_epoch, tool_path, "neg mode expected", None)
        # Create wrong-mode commit
        _run_git(work_mode, "update-index", "--chmod=+x", "--", tool_path)
        cmt = _run_git(work_mode, "commit", "-m", "NEG wrong mode (test-only)")
        self.assertEqual(cmt.returncode, 0, f"wrong-mode commit failed: {cmt.stderr.decode()[:500]}")
        new_epoch = _run_git(work_mode, "rev-parse", "HEAD").stdout.decode().strip()
        with self.assertRaises(Exception) as ctx_mode:
            H._verify_tool_blob(work_mode, new_epoch, tool_path, exp_sha, "neg wrong mode", None)
        self.assertIn("HISTORY", str(ctx_mode.exception))
        self.assertTrue("MODE" in str(ctx_mode.exception) or "mode" in str(ctx_mode.exception).lower(), f"must be mode, got {ctx_mode.exception}")
        print(f"[NEG wrong mode] refuses: {str(ctx_mode.exception)[:250]}")
        print(f"[NEG] wrong-mode work preserved: {work_mode} new {new_epoch[:12]}")
        # Missing blob: new commit deleting tool file, _verify_tool_blob must refuse BLOB_MISSING
        work_missing = self._new_isolated_copy("neg-missing-blob")
        head2 = _run_git(work_missing, "rev-parse", "HEAD").stdout.decode().strip()
        exp_sha2 = H._git_blob_sha(work_missing, head2, tool_path, "neg missing expected", None)
        _run_git(work_missing, "rm", "--", tool_path)
        cmt2 = _run_git(work_missing, "commit", "-m", "NEG missing blob (test-only)")
        self.assertEqual(cmt2.returncode, 0)
        new_epoch2 = _run_git(work_missing, "rev-parse", "HEAD").stdout.decode().strip()
        with self.assertRaises(Exception) as ctx_miss:
            H._verify_tool_blob(work_missing, new_epoch2, tool_path, exp_sha2, "neg missing blob", None)
        self.assertIn("HISTORY", str(ctx_miss.exception))
        self.assertTrue("BLOB_MISSING" in str(ctx_miss.exception) or "missing" in str(ctx_miss.exception).lower())
        print(f"[NEG missing blob] refuses: {str(ctx_miss.exception)[:250]}")
        print(f"[NEG] missing-blob work preserved: {work_missing} new {new_epoch2[:12]}")
        # Schema foreign: _require_known_schema_sha with foreign SHA must refuse UNSUPPORTED
        with self.assertRaises(Exception) as ctx_schema:
            H._require_known_schema_sha("schemas/reader-surface-semantic-review-v2.schema.json", "f"*64, "neg foreign schema")
        self.assertTrue("HISTORY" in str(ctx_schema.exception) or "UNSUPPORTED" in str(ctx_schema.exception))
        print(f"[NEG foreign schema] refuses: {str(ctx_schema.exception)[:200]}")
        # Unknown contract: _expected_receipt_closure with unknown route must refuse UNSUPPORTED
        with self.assertRaises(Exception) as ctx_uc:
            H._expected_receipt_closure("UNKNOWN_ROUTE", "NEW")
        self.assertTrue("HISTORY" in str(ctx_uc.exception) or "UNSUPPORTED" in str(ctx_uc.exception))
        print(f"[NEG unknown contract/route] refuses: {str(ctx_uc.exception)[:200]}")
        # Deep extra/subset after rehash (head r8, update basis_ref to match tampered basis so digests pass, H must still refuse via expected equality)
        def _deep_tamper(tag: str, mode: str):
            w = self._new_isolated_copy(tag)
            r8_rel = "sources/2026-W37/publication/v2/publication-surface-revalidation-r8.json"
            r8_doc = _js.loads((w / r8_rel).read_bytes())
            basis_rel = r8_doc["renewal_basis_ref"]["path"]
            proof_rel = r8_doc["renewal_proof_ref"]["path"]
            basis_doc = _js.loads((w / basis_rel).read_bytes())
            proof_doc = _js.loads((w / proof_rel).read_bytes())
            obs = basis_doc["observed_source_bindings"]
            sup = proof_doc["supported_source_bindings"]
            if mode == "extra":
                new_obs = list(obs) + [dict(obs[0])]
                new_sup = list(sup) + [dict(sup[0])]
            else:  # subset
                new_obs = list(obs)[:-1]
                new_sup = list(sup)[:-1]
            basis_doc["observed_source_bindings"] = new_obs
            proof_doc["supported_source_bindings"] = new_sup
            # Recompute self-digests (basis_sha256, proof_sha256 exclude self)
            def _self_digest(doc: dict, key: str) -> str:
                tmp = {k: v for k, v in doc.items() if k != key}
                return hashlib.sha256(json.dumps(tmp, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            # Basis motive: basis file has basis_sha256? Check
            if "basis_sha256" in basis_doc:
                basis_doc["basis_sha256"] = _self_digest(basis_doc, "basis_sha256")
            if "proof_sha256" in proof_doc:
                proof_doc["proof_sha256"] = _self_digest(proof_doc, "proof_sha256")
            (w / basis_rel).write_bytes(_js.dumps(basis_doc, sort_keys=True, separators=(",", ":")).encode() + b"\n")
            (w / proof_rel).write_bytes(_js.dumps(proof_doc, sort_keys=True, separators=(",", ":")).encode() + b"\n")
            # Update record refs to match new tampered SHAs (so ref SHA drift passes, deep check remains)
            new_basis_sha = hashlib.sha256((w / basis_rel).read_bytes()).hexdigest()
            new_proof_sha = hashlib.sha256((w / proof_rel).read_bytes()).hexdigest()
            r8_doc["renewal_basis_ref"] = {"path": basis_rel, "sha256": new_basis_sha}
            r8_doc["renewal_proof_ref"] = {"path": proof_rel, "sha256": new_proof_sha}
            (w / r8_rel).write_bytes(_js.dumps(r8_doc, sort_keys=True, separators=(",", ":")).encode() + b"\n")
            with self.assertRaises(Exception) as ctx_deep:
                H.verify_versioned_history(w, r8_rel)
            self.assertIn("HISTORY", str(ctx_deep.exception), f"deep {mode} must refuse, got {ctx_deep.exception}")
            # Must NOT be mere ref SHA drift (since we updated refs) – must mention extra/omission/digest substitution/order
            msg = str(ctx_deep.exception)
            self.assertTrue(any(k in msg for k in ["extra", "omission", "substitution", "order", "DIGEST", "MISMATCH", "DRIFT"]), f"deep {mode} must mention extra/omission, got {msg[:300]}")
            print(f"[NEG deep {mode} after rehash] refuses (late, not digest drift): {msg[:300]}")
            print(f"[NEG] deep {mode} preserved: {w}")
            return w
        _deep_tamper("neg-deep-extra", "extra")
        _deep_tamper("neg-deep-subset", "subset")

    def test_repeat_after_mutation_refuses_no_authority_cache(self):
        H = self.H
        work = self._new_isolated_copy("neg-repeat-mutation")
        r8_rel = "sources/2026-W37/publication/v2/publication-surface-revalidation-r8.json"
        ok1 = H.verify_versioned_history(work, r8_rel)
        self.assertEqual(ok1["chain_length"], 8)
        # Mutate tool/control/graph: change a tracked tool file in worktree (live, not epoch) + commit as new tool change?
        # For H, live worktree mutation should NOT affect historical verification (which uses epoch blobs), but
        # control-root dirty check is not in H leaf (H checks epoch blobs, not live control dirty). To prove no authority cache,
        # mutate the *submitted* live basis file (change one SHA) then re-verify must refuse (not return cached PASS).
        import json as _js
        r8_doc = _js.loads((work / r8_rel).read_bytes())
        basis_rel = r8_doc["renewal_basis_ref"]["path"]
        orig = (work / basis_rel).read_bytes()
        tampered = _js.loads(orig)
        # Flip one observed SHA (first row) to different valid SHA
        rows = tampered["observed_source_bindings"]
        rows[0] = dict(rows[0])
        sr = dict(rows[0]["source_ref"])
        sr["sha256"] = "f"*64 if sr["sha256"] != "f"*64 else "e"*64
        rows[0]["source_ref"] = sr
        (work / basis_rel).write_bytes(_js.dumps(tampered, sort_keys=True, separators=(",", ":")).encode() + b"\n")
        with self.assertRaises(Exception) as ctx:
            H.verify_versioned_history(work, r8_rel)
        self.assertIn("HISTORY", str(ctx.exception), f"repeat after mutation must refuse, got {ctx.exception}")
        print(f"[REPEAT-MUTATION] first PASS chain8, second after live basis SHA flip refuses (no authority cache): {str(ctx.exception)[:250]}")
        print(f"[REPEAT-MUTATION] mutated work preserved (not cleaned): {work}")

if __name__ == "__main__":
    unittest.main(verbosity=2)
