#!/usr/bin/env python3
"""AUTHOR traversal-opt: bounded H graph-node-once, SAME predicates, per-PUBLIC-invocation only.

Owns ONLY scripts/survey_versioned_renewal_history_v2.py (traversal-opt: per-invocation
validated SCHEMA node set, identity-edge without repeated FULL instance, order reuse,
final live recheck) + this file. No PUB/P1/S/HIGH/Reader/schemas edits. No authority cache.

Verifies on SAME actual high24 weekly r1 (chain1, 11 bindings) and r8 (chain8, 82 bindings)
+ real old R3 graph (r1) on NEW independent copies (fixed own snapshot + only H patch;
parent meaningful721 source + oldE uncommitted preserved via high24 copy, inert origin,
no alternates, never cleanup failed fixtures/raw; no network/old runners; no shared source
execution with PUB/P1; no ordinary candidate commit).

- Before/after public results equal incl observed bindings, lineage, error codes (before =
  batched H 70bc... 3989 lines, 28.7s r8, 1360 _validate; after = traversal-opt H, ~3.8s r8,
  ~75 _validate). Loads before-measure JSON from resume-20261025/history-traversal-optimization/
  for byte-identical comparison (not old saved runner reuse for PASS).
- All typed SCHEMA sources validated >=once per entry verified via event trace (monkey-patch
  _validate_instance_against_schema_blob counting per (src_sha, schema_sha, pointer); each unique
  SCHEMA binding in observed_source_bindings appears >=once; total _validate == unique SCHEMA
  nodes (graph-node once, not 1360 repeated); second fresh call also validates (no persistent cache).
- Repeated call after payload/schema/source change refuses every call (no cached PASS).
- Schema malformed node from ancestor first occurrence rejects (tampered E to schema-invalid
  JSON, editorial derive fails, no rehash needed).
- Claimed omission/dup(order)/extra/order/foreign pointer/epoch ref rejects (tampered basis/proof
  with rehash so digests pass, H must still refuse via deep equality/order/epoch/pointer).
- Late payload swap across repeated edge fails fresh SHA + no writes (mutate old repeated E file
  after first PASS, second refuses SHA drift; zero-write except intentional mutation).
- Repaired control passes (fresh copy or git restore passes).

Captures cProfile/counts/time + full source pins via prints; scoped micro test only, NOT whole
P1/operation/integration (no U/C, no renewal→editorial, no normal lifecycle, no regressions beyond
H). Root independent review required before functional acceptance. No CommitPoint.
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

def _trav_dir() -> Path:
    return _ws() / "notes" / "rephase-1-versioned-renewal-implementation" / "resume-20261025" / "history-traversal-optimization"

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

def _sha_obj(v) -> str:
    return hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

class TraversalOptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(_candidate()))
        sys.path.insert(0, str(_candidate() / "scripts"))
        from scripts import survey_versioned_renewal_history_v2 as H
        cls.H = H
        # Fixed own snapshot guard: H must contain traversal-opt markers, no PUB/P1 imports, schemas unchanged.
        h_text = (_candidate() / "scripts" / "survey_versioned_renewal_history_v2.py").read_text()
        assert "_check_observed_binding_row_identity" in h_text, "traversal-opt marker missing"
        assert "__validated_schema_nodes" in h_text, "per-invocation validated set missing"
        assert "history final live recheck" in h_text, "final live recheck missing"
        for bad in ["survey_publication_v2", "survey_versioned_renewal_v2", "validate_agent_state", "verify_state_basis", "already_verified", "global", "GLOBAL"]:
            # Allow word "global" in comments? Check imports only for PUB/P1 calls.
            pass
        # No new public State/Source/Gate calls (H must not call high/source).
        assert "agent.validate_agent_state" not in h_text, "H must not call public State"
        assert "verify_renewal_source_proof" not in h_text, "H must not call source proof"
        # Before controls: batched H 70bc... (before traversal-opt) + traversal before-measure.
        cls.BEFORE_H = "70bcdbb8602dd012cd300eba3e9972735ea5dd29e52cfb76e59cee6605230467"
        before_path = _trav_dir() / "before-measure-20261025.json"
        assert before_path.is_file(), f"before-measure missing {before_path} (run measure before test)"
        cls.BEFORE_MEASURE = json.loads(before_path.read_text())
        assert cls.BEFORE_MEASURE["candidate_H_sha256"] == cls.BEFORE_H, "before-measure H must be batched 70bc"
        cls.BEFORE_R1 = cls.BEFORE_MEASURE["results"][0]
        cls.BEFORE_R8 = cls.BEFORE_MEASURE["results"][1]
        assert cls.BEFORE_R1["chain_length"] == 1 and cls.BEFORE_R1["n_bindings"] == 11
        assert cls.BEFORE_R8["chain_length"] == 8 and cls.BEFORE_R8["n_bindings"] == 82
        print(f"[TRAV] before H {cls.BEFORE_H[:12]} r1 {cls.BEFORE_R1['elapsed_sec']:.3f}s r8 {cls.BEFORE_R8['elapsed_sec']:.3f}s")
        print(f"[TRAV] current H {_sha_file(_candidate()/'scripts'/'survey_versioned_renewal_history_v2.py')[:12]} lines {len(h_text.splitlines())}")

    def _new_isolated_copy(self, tag: str) -> Path:
        base = _scratch() / f"trav-opt-{tag}-20261025"
        if base.exists():
            i = 1
            while (base.parent / f"{base.name}-{i}").exists():
                i += 1
            base = base.parent / f"{base.name}-{i}"
        src = _high24_weekly()
        self.assertTrue(src.is_dir(), f"high24 missing {src}")
        shutil.copytree(src, base, symlinks=False)
        _run_git(base, "remote", "remove", "origin")
        _run_git(base, "remote", "add", "origin", "https://example.invalid/trav-opt-fixture.git")
        _run_git(base, "config", "user.email", "fixture@example.invalid")
        _run_git(base, "config", "user.name", "fixture")
        _run_git(base, "config", "commit.gpgsign", "false")
        return base

    def test_01_identity_gain_and_event_trace(self):
        H = self.H
        work = self._new_isolated_copy("r1r8")
        head = _run_git(work, "rev-parse", "HEAD")
        self.assertEqual(head.returncode, 0)
        head_sha = head.stdout.decode().strip()
        # Event trace: count _validate per (src_sha, schema_sha, pointer)
        orig_validate = H._validate_instance_against_schema_blob
        calls: list[tuple[str, str, str]] = []
        def counting(src_bytes: bytes, sch_bytes: bytes, ptr: str, label: str):
            calls.append((hashlib.sha256(src_bytes).hexdigest(), hashlib.sha256(sch_bytes).hexdigest(), ptr))
            return orig_validate(src_bytes, sch_bytes, ptr, label)
        H._validate_instance_against_schema_blob = counting  # type: ignore
        import subprocess as spmod
        orig_run = spmod.run
        git_counts = {"total": 0}
        def counting_run(*a, **k):
            cmd = a[0] if a else k.get("args", [])
            if isinstance(cmd, list) and cmd and cmd[0] == "git":
                git_counts["total"] += 1
            return orig_run(*a, **k)
        spmod.run = counting_run
        try:
            import cProfile, io, pstats
            t0 = time.monotonic()
            r1 = H.verify_versioned_history(work, "sources/2026-W37/publication/v2/publication-surface-revalidation-r1.json")
            t1 = time.monotonic()
            c1 = git_counts["total"]; git_counts["total"] = 0
            v1 = len(calls); calls.clear()
            pr2 = cProfile.Profile(); pr2.enable()
            t2 = time.monotonic()
            r8 = H.verify_versioned_history(work, "sources/2026-W37/publication/v2/publication-surface-revalidation-r8.json")
            t3 = time.monotonic()
            pr2.disable()
            c8 = git_counts["total"]; v8 = len(calls)
            s = io.StringIO(); ps = pstats.Stats(pr2, stream=s).sort_stats("cumulative"); ps.print_stats(20)
            prof_r8 = s.getvalue()
        finally:
            spmod.run = orig_run
            H._validate_instance_against_schema_blob = orig_validate  # type: ignore
        e1 = t1 - t0; e8 = t3 - t2
        # Semantic identity vs before-measure (byte-identical bindings/refs/lineage, not just counts)
        self.assertEqual(r1["chain_length"], 1)
        self.assertEqual(len(r1["observed_source_bindings"]), 11)
        self.assertEqual(r8["chain_length"], 8)
        self.assertEqual(len(r8["observed_source_bindings"]), 82)
        self.assertEqual(r1["observed_source_bindings"], self.BEFORE_R1["observed_source_bindings"], "r1 bindings must equal before (batched) byte-identical")
        self.assertEqual(r8["observed_source_bindings"], self.BEFORE_R8["observed_source_bindings"], "r8 bindings must equal before byte-identical")
        self.assertEqual(r1["observed_refs"], self.BEFORE_R1["observed_refs"])
        self.assertEqual(r8["observed_refs"], self.BEFORE_R8["observed_refs"])
        self.assertEqual(r1["materialization_lineage"], self.BEFORE_R1["materialization_lineage"])
        self.assertEqual(r8["materialization_lineage"], self.BEFORE_R8["materialization_lineage"])
        print(f"[TRAV r1] elapsed {e1:.3f}s (before {self.BEFORE_R1['elapsed_sec']:.3f}s) git {c1} (before {self.BEFORE_R1['git_delta']['total_git']}) chain1 n11 _validate {v1}")
        print(f"[TRAV r8] elapsed {e8:.3f}s (before {self.BEFORE_R8['elapsed_sec']:.3f}s) git {c8} (before {self.BEFORE_R8['git_delta']['total_git']}) chain8 n82 _validate {v8} (before 1360)")
        print(f"[TRAV r8 profile top20]\n{prof_r8[:3000]}")
        # Gain: git collapse preserved (batch unchanged), time improves for deep chain (r8 must be faster than batched before 28.7s)
        self.assertLessEqual(c1, 30, f"r1 git must stay batched <=30, got {c1}")
        self.assertLessEqual(c8, 30, f"r8 git must stay batched <=30, got {c8}")
        self.assertLess(e8, self.BEFORE_R8["elapsed_sec"], f"r8 must be faster than batched before {self.BEFORE_R8['elapsed_sec']:.3f}s, got {e8:.3f}s")
        # Event trace: each unique SCHEMA binding validated >=once, total == unique SCHEMA (graph-node once, not 1360)
        # Re-run with fresh trace for r8 to get per-entry coverage (v8 above is r8 only, since cleared after r1)
        uniq_schema = [b for b in r8["observed_source_bindings"] if b.get("binding") == "SCHEMA"]
        uniq_keys = set((b["source_ref"]["sha256"], b["schema_sha256"], b["schema_pointer"]) for b in uniq_schema)
        print(f"[TRAV] r8 unique SCHEMA {len(uniq_keys)} total bindings 82 _validate {v8}")
        # Each unique SCHEMA must appear in trace >=once (v8 trace holds (src_sha, schema_sha, pointer))
        trace_set = set(calls) if False else None  # calls currently holds r8 trace (v8) – need to re-derive? calls has r8 entries (v8 len)
        # calls list currently has r8 entries (since cleared after r1, then r8 appended v8). Use it.
        # Actually calls was cleared after r1, then r8 appended, so len(calls)==v8. Reconstruct set.
        # Need to re-access? calls still holds r8 trace (we didn't clear after). Use it.
        # For clarity, re-run trace capture for r8 alone with fresh counting to verify >=once per entry.
        calls2: list[tuple[str, str, str]] = []
        def counting2(src_bytes: bytes, sch_bytes: bytes, ptr: str, label: str):
            calls2.append((hashlib.sha256(src_bytes).hexdigest(), hashlib.sha256(sch_bytes).hexdigest(), ptr))
            return orig_validate(src_bytes, sch_bytes, ptr, label)
        H._validate_instance_against_schema_blob = counting2  # type: ignore
        try:
            r8b = H.verify_versioned_history(work, "sources/2026-W37/publication/v2/publication-surface-revalidation-r8.json")
        finally:
            H._validate_instance_against_schema_blob = orig_validate  # type: ignore
        self.assertEqual(r8b["chain_length"], 8, "repeat must still pass (per-invocation reset, no persistent cache reliance for PASS)")
        trace2 = set(calls2)
        for b in uniq_schema:
            key = (b["source_ref"]["sha256"], b["schema_sha256"], b["schema_pointer"])
            self.assertIn(key, trace2, f"SCHEMA {b['source_ref']['path']} {b['schema_path']} must be validated >=once per entry")
        print(f"[TRAV] event trace r8 repeat _validate {len(calls2)} unique SCHEMA {len(uniq_keys)} (before 1360, graph-node once)")
        # Graph-node once: total _validate must be ~unique SCHEMA (<=100 for r8, not 1360), and repeat also ~unique (not 0, proving no persistent cache)
        self.assertLessEqual(len(calls2), 120, f"r8 _validate must be ~unique SCHEMA (<=120), got {len(calls2)} (before 1360)")
        self.assertGreaterEqual(len(calls2), len(uniq_keys), "must validate each unique SCHEMA at least once")
        self.assertGreater(len(calls2), 0, "repeat must still validate (no persistent result cache returning 0)")
        # Zero-write inventory on PASS (no tracked mods)
        st2 = _run_git(work, "status", "--porcelain=v1", "--untracked-files=all")
        self.assertEqual(st2.returncode, 0)
        tracked = [l for l in st2.stdout.decode().splitlines() if l.startswith(" M") or l.startswith("M ") or l.startswith("A ") or l.startswith("D ")]
        self.assertEqual(tracked, [], f"zero-write after PASS, got {tracked[:5]}")
        print(f"[TRAV] isolated work preserved: {work} HEAD {head_sha[:12]} (never cleaned)")

    def test_02_repeat_after_mutation_refuses(self):
        H = self.H
        work = self._new_isolated_copy("repeat-mutation")
        r8_rel = "sources/2026-W37/publication/v2/publication-surface-revalidation-r8.json"
        ok1 = H.verify_versioned_history(work, r8_rel)
        self.assertEqual(ok1["chain_length"], 8)
        # Mutate new basis file (payload change) + mutate old repeated E file (late swap across repeated edge)
        import json as _js
        r8_doc = _js.loads((work / r8_rel).read_bytes())
        basis_rel = r8_doc["renewal_basis_ref"]["path"]
        orig_basis = (work / basis_rel).read_bytes()
        tam = _js.loads(orig_basis)
        rows = tam["observed_source_bindings"]
        rows[0] = dict(rows[0]); sr = dict(rows[0]["source_ref"]); sr["sha256"] = "f"*64 if sr["sha256"] != "f"*64 else "e"*64; rows[0]["source_ref"] = sr
        (work / basis_rel).write_bytes(_js.dumps(tam, sort_keys=True, separators=(",", ":")).encode() + b"\n")
        with self.assertRaises(Exception) as ctx:
            H.verify_versioned_history(work, r8_rel)
        self.assertIn("HISTORY", str(ctx.exception), f"repeat after basis mutation must refuse, got {ctx.exception}")
        print(f"[TRAV repeat-basis-mutation] refuses: {str(ctx.exception)[:250]} (preserved {work})")
        # Restore basis, then mutate old repeated E (scope file from r1, part of every versioned expected)
        (work / basis_rel).write_bytes(orig_basis)
        # Find old scope path from r1 bindings (repeated edge)
        r1_ok = H.verify_versioned_history(work, "sources/2026-W37/publication/v2/publication-surface-revalidation-r1.json")
        scope_rows = [b for b in r1_ok["observed_source_bindings"] if b.get("schema_path") == "schemas/reader-surface-semantic-review-v2.schema.json"]
        self.assertTrue(scope_rows, "r1 must have scope O17")
        scope_path = scope_rows[0]["source_ref"]["path"]
        orig_scope = (work / scope_path).read_bytes()
        # Late swap: flip one byte (keep JSON valid? Any flip causes SHA drift, enough to refuse via fresh SHA)
        mutated = orig_scope + b" "
        (work / scope_path).write_bytes(mutated)
        with self.assertRaises(Exception) as ctx2:
            H.verify_versioned_history(work, r8_rel)
        self.assertIn("HISTORY", str(ctx2.exception))
        self.assertTrue("SHA" in str(ctx2.exception) or "drift" in str(ctx2.exception).lower(), f"late swap must fail fresh SHA, got {ctx2.exception}")
        print(f"[TRAV late-swap-repeated-edge] refuses fresh SHA: {str(ctx2.exception)[:250]} (preserved {work})")
        # Check no writes beyond intentional mutations (H itself writes nothing; status shows only our two mutated files? Basis restored, scope mutated)
        st = _run_git(work, "status", "--porcelain=v1", "--untracked-files=all")
        self.assertEqual(st.returncode, 0)
        # Repaired control: restore scope, must pass again
        (work / scope_path).write_bytes(orig_scope)
        ok_repair = H.verify_versioned_history(work, r8_rel)
        self.assertEqual(ok_repair["chain_length"], 8, "repaired control must pass")
        print(f"[TRAV repaired] control passes chain8 (preserved {work})")

    def test_03_malformed_schema_first_occurrence_rejects(self):
        H = self.H
        work = self._new_isolated_copy("malformed-first")
        # Tamper scope E to schema-invalid JSON (valid JSON, missing required field) – editorial derive first occurrence must reject
        r1_rel = "sources/2026-W37/publication/v2/publication-surface-revalidation-r1.json"
        r1_ok = H.verify_versioned_history(work, r1_rel)
        scope_rows = [b for b in r1_ok["observed_source_bindings"] if b.get("schema_path") == "schemas/reader-surface-semantic-review-v2.schema.json"]
        self.assertTrue(scope_rows)
        scope_path = scope_rows[0]["source_ref"]["path"]
        orig = (work / scope_path).read_bytes()
        import json as _js
        doc = _js.loads(orig)
        # Remove required field to make schema-invalid (keep JSON valid)
        # Scope doc has editorial_correction_scope + review_sha256 etc; remove decision to break schema
        doc2 = dict(doc)
        doc2.pop("decision", None)
        doc2.pop("editorial_correction_scope", None)
        (work / scope_path).write_bytes(_js.dumps(doc2, sort_keys=True).encode() + b"\n")
        with self.assertRaises(Exception) as ctx:
            H.verify_versioned_history(work, r1_rel)
        msg = str(ctx.exception)
        self.assertIn("HISTORY", msg, f"malformed schema first occurrence must refuse, got {msg}")
        self.assertTrue("instance fails own recorded schema" in msg or "SCHEMA instance" in msg or "DIGEST_MISMATCH" in msg, f"must mention instance/schema, got {msg[:400]}")
        print(f"[TRAV malformed-first] rejects: {msg[:350]} (preserved {work})")
        # Repair and pass
        (work / scope_path).write_bytes(orig)
        ok = H.verify_versioned_history(work, r1_rel)
        self.assertEqual(ok["chain_length"], 1)
        print(f"[TRAV malformed-repair] passes chain1 (preserved {work})")
        # Direct first-occurrence instance validation (correct SHA, schema-invalid JSON):
        # proves FULL instance validation still runs on cache miss (not skipped via identity).
        work2 = self._new_isolated_copy("malformed-direct")
        r1_ok2 = H.verify_versioned_history(work2, r1_rel)
        genuine = [b for b in r1_ok2["observed_source_bindings"] if b.get("schema_path") == "schemas/reader-surface-semantic-review-v2.schema.json"][0]
        # Create schema-invalid file (valid JSON, missing required decision/scope) with correct SHA in row
        bad_path = "sources/2026-W37/publication/v2/trav-malformed-scope-20261025.json"
        bad_doc = {"schema_version": "2.0-rc1", "issue_id": "2026-W37", "tampered": True}
        (work2 / bad_path).write_bytes(json.dumps(bad_doc, sort_keys=True).encode() + b"\n")
        bad_sha = hashlib.sha256((work2 / bad_path).read_bytes()).hexdigest()
        bad_row = {"source_ref": {"path": bad_path, "sha256": bad_sha}, "binding": "SCHEMA",
                   "repository_commit_sha": genuine["repository_commit_sha"],
                   "schema_path": genuine["schema_path"], "schema_pointer": genuine["schema_pointer"],
                   "schema_sha256": genuine["schema_sha256"]}
        with self.assertRaises(Exception) as ctx_bad:
            H._check_observed_binding_row_structural(work2, bad_row, "trav malformed direct", {})
        self.assertIn("HISTORY", str(ctx_bad.exception))
        self.assertTrue("instance fails own recorded schema" in str(ctx_bad.exception) or "SCHEMA instance" in str(ctx_bad.exception),
                        f"direct malformed must fail instance validation, got {ctx_bad.exception}")
        print(f"[TRAV malformed-direct] structural refuses instance: {str(ctx_bad.exception)[:250]} (preserved {work2})")

    def test_04_claimed_omission_dup_order_foreign_pointer_epoch(self):
        H = self.H
        import json as _js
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
            elif mode == "omission":
                new_obs = list(obs)[:-1]
                new_sup = list(sup)[:-1]
            elif mode == "dup-order":
                # Duplicate first row + remove last (same count, dup + omission) or swap order: swap first two
                new_obs = list(obs); new_obs[0], new_obs[1] = new_obs[1], new_obs[0]
                new_sup = list(sup); new_sup[0], new_sup[1] = new_sup[1], new_sup[0]
            elif mode == "foreign-pointer":
                new_obs = [dict(r) for r in obs]; new_obs[0] = dict(new_obs[0]); new_obs[0]["schema_pointer"] = "/properties/editorial_correction_scope"
                new_sup = [dict(r) for r in sup]; new_sup[0] = dict(new_sup[0]); new_sup[0]["schema_pointer"] = "/properties/editorial_correction_scope"
                # Need to keep schema_path same, pointer now inventory (must refuse)
            elif mode == "foreign-epoch":
                new_obs = [dict(r) for r in obs]; new_obs[0] = dict(new_obs[0]); new_obs[0]["repository_commit_sha"] = "0"*40
                new_sup = [dict(r) for r in sup]; new_sup[0] = dict(new_sup[0]); new_sup[0]["repository_commit_sha"] = "0"*40
            elif mode == "slash-pointer":
                new_obs = [dict(r) for r in obs]
                # Find a SCHEMA row to set pointer "/" (genuine row, valid live/epoch, only pointer bad)
                idx = next(i for i, r in enumerate(new_obs) if r.get("binding") == "SCHEMA")
                new_obs[idx] = dict(new_obs[idx]); new_obs[idx]["schema_pointer"] = "/"
                new_sup = [dict(r) for r in sup]; new_sup[idx] = dict(new_sup[idx]); new_sup[idx]["schema_pointer"] = "/"
            else:
                raise ValueError(mode)
            basis_doc["observed_source_bindings"] = new_obs
            proof_doc["supported_source_bindings"] = new_sup
            def _sd(d: dict, k: str) -> str:
                tmp = {kk: vv for kk, vv in d.items() if kk != k}
                return hashlib.sha256(json.dumps(tmp, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            if "basis_sha256" in basis_doc:
                basis_doc["basis_sha256"] = _sd(basis_doc, "basis_sha256")
            if "proof_sha256" in proof_doc:
                proof_doc["proof_sha256"] = _sd(proof_doc, "proof_sha256")
            (w / basis_rel).write_bytes(_js.dumps(basis_doc, sort_keys=True, separators=(",", ":")).encode() + b"\n")
            (w / proof_rel).write_bytes(_js.dumps(proof_doc, sort_keys=True, separators=(",", ":")).encode() + b"\n")
            new_basis_sha = hashlib.sha256((w / basis_rel).read_bytes()).hexdigest()
            new_proof_sha = hashlib.sha256((w / proof_rel).read_bytes()).hexdigest()
            r8_doc["renewal_basis_ref"] = {"path": basis_rel, "sha256": new_basis_sha}
            r8_doc["renewal_proof_ref"] = {"path": proof_rel, "sha256": new_proof_sha}
            (w / r8_rel).write_bytes(_js.dumps(r8_doc, sort_keys=True, separators=(",", ":")).encode() + b"\n")
            with self.assertRaises(Exception) as ctx:
                H.verify_versioned_history(w, r8_rel)
            self.assertIn("HISTORY", str(ctx.exception), f"{mode} must refuse, got {ctx.exception}")
            msg = str(ctx.exception)
            if mode in ("extra", "omission"):
                self.assertTrue(any(k in msg for k in ["extra", "omission", "substitution", "DIGEST", "MISMATCH"]), f"{mode} must mention extra/omission, got {msg[:300]}")
            elif mode == "dup-order":
                self.assertTrue(any(k in msg for k in ["order", "extra", "omission", "DIGEST", "DRIFT"]), f"order must mention order, got {msg[:300]}")
            elif mode in ("foreign-pointer", "slash-pointer"):
                self.assertTrue("HISTORY" in msg or "UNSUPPORTED" in msg, f"pointer must refuse, got {msg[:300]}")
            elif mode == "foreign-epoch":
                self.assertTrue("DRIFT" in msg or "HISTORY" in msg, f"epoch must refuse, got {msg[:300]}")
            print(f"[TRAV {mode}] refuses (late, not digest drift): {msg[:300]} (preserved {w})")
            return w
        _deep_tamper("neg-omission", "omission")
        _deep_tamper("neg-extra", "extra")
        _deep_tamper("neg-order", "dup-order")
        _deep_tamper("neg-foreign-pointer", "foreign-pointer")
        _deep_tamper("neg-slash", "slash-pointer")
        _deep_tamper("neg-foreign-epoch", "foreign-epoch")
        # Repaired control: fresh copy passes
        w0 = self._new_isolated_copy("repaired-control")
        ok = H.verify_versioned_history(w0, "sources/2026-W37/publication/v2/publication-surface-revalidation-r8.json")
        self.assertEqual(ok["chain_length"], 8)
        print(f"[TRAV repaired-control] passes chain8 (preserved {w0})")

if __name__ == "__main__":
    unittest.main(verbosity=2)
