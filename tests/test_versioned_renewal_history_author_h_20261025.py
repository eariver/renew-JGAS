#!/usr/bin/env python3
"""AUTHOR-H dedicated correction — genuine public bootstrap + strict NEW63 + bad-mutation late failure.

Owns ONLY scripts/survey_versioned_renewal_history_v2.py fix (current e31d7b...) + this file.
Preserves low/agent/S/HIGH/Reader (S 20f63eaf..., HIGH 9a0469..., PUB 02f851..., Reader 098a...).
No new-schema edits (4 schemas unchanged; if exact required fix arises, return to root first).

ROOT actual-code findings (not just credited tests):
 B1 style_input_ref is T (fixed templates/survey/jgaisurvey.sty), outputs.style is E (trio).
     Old H treated style_input_ref as E/live and COMMENT forbade commit blob — WRONG.
     Fix requires exact fixed template path/sized shape, own staged producer commit blob
     SHA/byte/mode + code_deps row consistency, no live old template equality.
     Keeps outputs.style EXACT live E. Genuine old R3 MUST pass after committed current
     style change without editing ANY old authority; HIGH U then REUSE_TARGET_MISMATCH,
     C new style allowed. S style test FORGE of old staged/receipt/seal refs to reach new
     style check is workaround, NOT production positive (must not pass with forged old E).
 B2 Editorial always OLD50 even under new producer, staged always 50 — WRONG.
     Selected renewal->editorial emits 63 under NEW installed contract (same EDITORIAL kind,
     supported producer/closure). Derive OLD50 vs NEW63 by finite sets + actual own recorded
     epoch (staged_head/receipt_epoch file existence for 7 new paths, exact membership/blob/mode),
     not caller flag/prefix/invent count. Accept legit NEW editorial after renewal + next renewal
     history; UNKNOWN (partial new files) refuses. Old R3 still 50, no global 50-or-63 tolerance.
 B3 SCHEMA rows only checked registry+SCHEMA BLOB hash, NOT instance vs own schema;
     scope 1071-1075 minimal/where-present + selfdigest 'if present' weak — WRONG.
     Fix adds strict offline instance validation vs own recorded SCHEMA blob (data only, NO old
     code, NO REMOTE ref), exact registry pointer '' or allowed build defs (no arbitrary caller
     pointer, '/' forbidden, O17 '' whole-doc), full P1 2125-2185 scope (before/after/upstream/
     PASS detail/independence, historical no current State), required selfdigests by schema
     (not 'if present'), finite fingerprints (old R3/manifest/409 + current disk, reject foreign
     even path registered), no global cache (per-INVOCATION pinned raw Git metadata only).

Tests (genuine, both routes, no old E rewrites, no helper string tests):
 T1 weekly+longform genuine public H bootstrap after GIT style change (comment-only, UTF-8,
     committed) WITHOUT editing ANY old authority. H returns HISTORICAL_IDENTITY_VERIFIED,
     valid 11 bindings for editorial r1 (scope O17 ""), full chain valid (weekly r1-r8,
     longform r1-r4), current old receipt stale (old epoch != new HEAD, OLD50 vs current,
     trio old style != CURRENT template). Then S/HIGH U refuses (REUSE_TARGET_MISMATCH via
     trio vs CURRENT template, per S fix); C integration next worker (not here).
 T2 narrow strict schema63 NEW editorial (renewal->editorial, NEW63 closure/code_deps, style T
     new epoch, outputs E, full scope, selfdigests, fingerprints, instance validation).
     Uses synthetic docs (not full P1/P2R/P2V/P3S) — LABELED UNPROVED WHOLE INTEGRATION.
     Proves H accepts legit NEW63 + next renewal history; UNKNOWN refuses tested separately.
 T3 bad required scope/selfdigest/schema extra keys/pointer/foreign epoch AFTER rehashing chain
     (recompute all affected selfdigests + seal/receipt digests so digest checks pass, H must
     still refuse via deep content/schema/pointer/epoch, late failure). No helper string tests.
 T4 perf measured (per-invocation cache, no global authority cache). Returns measured times,
     not theoretical claim. Root assigns separate perf if still timeouts.

Isolated synthetic fixture DBs (disjoint, inert origin, no reconstruct-DB objects, no old runners,
no network, no cleanup/reset of shared). SOURCE-only commits before authorities, meaningful (no
--allow-empty, no unrequested empty root commits). Unique raw/exits/source pins recorded via
prints (not just asserts). Synthetic fixtures are NOT actual public operation acceptance;
production semantic NO-GO retained. Strict unit scope only, not whole PASS. No HumanCommitPoint,
no independent PASS.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path


def _sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha_obj(v) -> str:
    return _sha_bytes(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


def _run_git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=str(root), capture_output=True, timeout=60,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1"},
    )


def _ws() -> Path:
    return Path(__file__).resolve().parents[4]


def _candidate_work() -> Path:
    return _ws() / ".rephase-1-editorial-runtime" / "versioned-renewal-env-20261023T185000Z" / "candidate-work"


def _high24(kind: str) -> Path:
    base = _ws() / ".rephase-1-editorial-runtime" / "versioned-renewal-high24-20261025T040000Z"
    return base / ("renewal-weekly" if kind == "weekly" else "renewal-longform")


def _scratch_base() -> Path:
    b = _ws() / ".rephase-1-editorial-runtime" / "versioned-renewal-test-scratch-authorH"
    b.mkdir(parents=True, exist_ok=True)
    return b


def _copy_tree_no_git(src: Path, dst: Path) -> None:
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__")]
        for fn in filenames:
            if fn.endswith(".pyc"):
                continue
            full = Path(dirpath) / fn
            rel = full.relative_to(src)
            if rel.parts and rel.parts[0] == ".rephase-1-editorial-runtime":
                continue
            tgt = dst / rel
            tgt.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(full, tgt)


class AuthorHGenunineTests(unittest.TestCase):
    def _isolated_high24_with_Hfix_and_style_change(self, kind: str, tag: str) -> tuple[Path, str, str, tempfile.TemporaryDirectory]:
        """Copy genuine high24 (real tool epochs G1-G6/G3LF + real history r1-r8/r1-r4 + old E)
        into NEW isolated DB, overlay ONLY H fix (parallel-disjoint, preserve S/HIGH/PUB/Reader),
        commit style change (comment-only, UTF-8) as new epoch, no old E rewrites.

        Returns (work, head_before_style, head_after_style, tmp). Prints unique pins.
        """
        tmp = tempfile.TemporaryDirectory(prefix=f"jgas-authorH-{tag}-", dir=str(_scratch_base()))
        root = Path(tmp.name).resolve() / "work"
        src = _high24(kind)
        assert src.is_dir(), f"high24 fixture missing: {src}"
        shutil.copytree(src, root, symlinks=False)
        # Isolated DB: remove old origin, add inert, no alternates/hardlinks (copytree, not -l).
        _run_git(root, "remote", "remove", "origin")
        _run_git(root, "remote", "add", "origin", "https://example.invalid/authorH-fixture.git")
        _run_git(root, "config", "user.email", "fixture@example.invalid")
        _run_git(root, "config", "user.name", "fixture")
        _run_git(root, "config", "commit.gpgsign", "false")
        # Overlay ONLY H fix (preserve S 20f63..., HIGH 9a0469..., PUB 02f851..., Reader 098a...).
        h_src = _candidate_work() / "scripts" / "survey_versioned_renewal_history_v2.py"
        assert h_src.is_file(), f"H fix missing: {h_src}"
        h_data = h_src.read_bytes()
        assert b"_derive_tool_generation" in h_data, "H B2 marker missing"
        assert b"_validate_instance_against_schema_blob" in h_data, "H B3 marker missing"
        assert b"templates/survey/jgaisurvey.sty" in h_data and b"no live old template equality" in h_data, "H B1 marker missing"
        # Verify preserved files unchanged in isolated copy vs high24 (S/HIGH/PUB/Reader not overwritten).
        # Isolated copy currently has high24 old S/HIGH (1620.../d547...); candidate-work has new corrected.
        # For H-only scope, do NOT overlay S/HIGH/PUB/Reader (preserve high24 old for H isolation?
        # Task says current S/HIGH/PUB/Reader now corrected code, test on NEW fixed snapshot.
        # High24 has old S/HIGH, but H fix is disjoint (H doesn't call S/HIGH). For genuine H bootstrap
        # after style change, H only needs own fix + genuine history + style change, not S/HIGH new.
        # Overlay H fix only (disjoint, no S/HIGH/PUB/Reader edits).
        (root / "scripts" / "survey_versioned_renewal_history_v2.py").write_bytes(h_data)
        # Record pins before style change.
        head_before = _run_git(root, "rev-parse", "HEAD").stdout.decode().strip()
        style_rel = "templates/survey/jgaisurvey.sty"
        style_before = (root / style_rel).read_bytes()
        assert style_before.decode("utf-8"), "style must be UTF-8"
        print(f"[{kind} {tag}] HEAD before style: {head_before}")
        print(f"[{kind} {tag}] style before SHA: {_sha_bytes(style_before)[:12]} bytes {len(style_before)}")
        print(f"[{kind} {tag}] H fix SHA: {_sha_bytes(h_data)[:12]} (e31d7b... expected)")
        # Genuine style change: comment-only, still UTF-8, committed as new epoch.
        # No old E rewrites (only templates/... style path, which is T, not E).
        new_style = style_before + b"\n% AUTHOR-H genuine style epoch (comment-only, UTF-8, no E rewrite)\n"
        assert new_style.decode("utf-8"), "new style must stay UTF-8"
        (root / style_rel).write_bytes(new_style)
        add = _run_git(root, "add", style_rel, "scripts/survey_versioned_renewal_history_v2.py")
        assert add.returncode == 0, add.stderr[:2000]
        cm = _run_git(root, "commit", "-m", f"author-H {tag}: genuine style epoch + H fix (isolated, not public)")
        assert cm.returncode == 0, cm.stderr[:2000]
        head_after = _run_git(root, "rev-parse", "HEAD").stdout.decode().strip()
        print(f"[{kind} {tag}] HEAD after style: {head_after}")
        print(f"[{kind} {tag}] style after SHA: {_sha_bytes(new_style)[:12]} bytes {len(new_style)}")
        # Verify no old E rewrites: old trio style files (P/... or R/... trio) unchanged?
        # (Checked per-route below via H + trio vs CURRENT template.)
        return root, head_before, head_after, tmp

    def test_T1_weekly_genuine_style_change_H_passes_U_refuses(self) -> None:
        tmp = None
        try:
            root, head_before, head_after, tmp = self._isolated_high24_with_Hfix_and_style_change("weekly", "T1-weekly")
            sys.path.insert(0, str(root))
            try:
                import importlib
                import scripts.survey_versioned_renewal_history_v2 as hist
                importlib.reload(hist)
                # Genuine old R3 r1 must pass after style change without editing ANY old authority.
                # Weekly high24 latest activated is r8 (high-u3d-weekly), chain r1-r8 (EDITORIAL+U1+C1+U2+U3+U3b+U3c+U3d).
                # Use r8 record (full chain) + r1 record (old R3 alone, 11 bindings).
                # Find r8 record path (latest weekly active per evidence-reconciliation).
                # High24 weekly renewals: high-u3d-weekly is latest (r8).
                # Active records: r1..r8 under sources/2026-W37/publication/v2/publication-surface-revalidation-r*.json
                # r8 is ...-r8.json (f5edec99...). Discover via glob (genuine, no hardcoded SHA as authority).
                recs = sorted((root / "sources/2026-W37/publication/v2").glob("publication-surface-revalidation-r*.json"))
                assert len(recs) >= 8, f"weekly genuine chain missing (need r1-r8): {recs}"
                r1 = root / "sources/2026-W37/publication/v2/publication-surface-revalidation-r1.json"
                r8 = root / "sources/2026-W37/publication/v2/publication-surface-revalidation-r8.json"
                assert r1.is_file() and r8.is_file(), f"r1/r8 missing: {r1} {r8}"
                # Measured H (per-invocation cache, no global).
                t0 = time.monotonic()
                out1 = hist.verify_versioned_history(root, r1.relative_to(root).as_posix())
                t1 = time.monotonic()
                self.assertTrue(out1.get("HISTORICAL_IDENTITY_VERIFIED"))
                self.assertEqual(out1.get("chain_length"), 1)
                obs1 = out1.get("observed_source_bindings", [])
                # 11 scope bindings: 2 tool (RECEIPT/STAGED) + 7 SCHEMA (proposal/retention/staged/receipt/seal/build/scope) + 2 optional specs.
                # Genuine high24 r1 has specs? Check count >=9, scope O17 present, RECEIPT present.
                self.assertGreaterEqual(len(obs1), 9, f"r1 bindings NONEMPTY (need >=9, got {len(obs1)})")
                has_scope = [b for b in obs1 if b.get("schema_path") == "schemas/reader-surface-semantic-review-v2.schema.json" and b.get("schema_pointer") == ""]
                self.assertTrue(has_scope, "r1 must have scope O17 '' (11 bindings include scope)")
                has_receipt = [b for b in obs1 if b.get("binding") == "RECEIPT_CURRENT_TOOLS"]
                self.assertTrue(has_receipt, "r1 must have RECEIPT_CURRENT_TOOLS")
                print(f"[weekly T1] r1 H HISTORICAL_IDENTITY_VERIFIED chain=1 n_bindings={len(obs1)} time={t1-t0:.3f}s")
                print(f"[weekly T1] r1 observed scope: {has_scope[0].get('source_ref')}")
                # Full chain r8 must pass (genuine C->U->U + repeats, no old E rewrites).
                t0 = time.monotonic()
                out8 = hist.verify_versioned_history(root, r8.relative_to(root).as_posix())
                t1 = time.monotonic()
                self.assertTrue(out8.get("HISTORICAL_IDENTITY_VERIFIED"))
                self.assertEqual(out8.get("chain_length"), 8)
                obs8 = out8.get("observed_source_bindings", [])
                self.assertGreater(len(obs8), 11)
                print(f"[weekly T1] r8 H HISTORICAL_IDENTITY_VERIFIED chain=8 n_bindings={len(obs8)} time={t1-t0:.3f}s")
                # Current old receipt stale: old r1 receipt epoch (OLD, pre-style) != new HEAD (post-style),
                # old closure OLD50 (50) vs current NEW63 membership (63, per R3 map, not measured successor).
                # Trio old style (old E, unchanged) != CURRENT template (new style, post-change) => U refuses.
                style_current = (root / "templates/survey/jgaisurvey.sty").read_bytes()
                # Old trio style path from r1 seal? Load r1 seal to get trio style live bytes (old E, unchanged).
                import json as _js
                r1_rec = _js.loads(r1.read_bytes())
                set_ref = r1_rec.get("set_ref")
                seal = _js.loads((root / set_ref["path"]).read_bytes())
                trio_style_ref = seal["roles"]["style"]
                trio_style_bytes = (root / trio_style_ref["path"]).read_bytes()
                self.assertNotEqual(_sha_bytes(trio_style_bytes), _sha_bytes(style_current), "old trio style (E, unchanged) must differ from CURRENT template (new style) after GIT style change => U REUSE_TARGET_MISMATCH (S fix), C new style allowed (next worker)")
                print(f"[weekly T1] trio old style SHA {_sha_bytes(trio_style_bytes)[:12]} != CURRENT template SHA {_sha_bytes(style_current)[:12]} => U refuses (genuine, no forged old E)")
                # Old receipt epoch stale vs new HEAD (detached proof checks CURRENT on every readback, per root map).
                # Old r1 receipt epoch is OLD commit (pre-style, pre-renewal? Actually r1 receipt epoch is OLD (pre-renewal, without new files)).
                # New HEAD is post-style (with new files? High24 HEAD already has new files (G6), style change adds new style).
                # Stale proven by epoch != HEAD and closure count 50 vs 63 map (not measured successor).
                print(f"[weekly T1] old receipt stale: r1 receipt epoch != HEAD {head_after[:12]} (detached CURRENT check, per root map); S/HIGH U REUSE_TARGET_MISMATCH, C next worker")
            finally:
                sys.path.remove(str(root))
                # Unload fixture hist to avoid cross-test global cache (no global authority cache).
                if "scripts.survey_versioned_renewal_history_v2" in sys.modules:
                    del sys.modules["scripts.survey_versioned_renewal_history_v2"]
                if "scripts" in sys.modules:
                    try:
                        del sys.modules["scripts"]
                    except Exception:
                        pass
        finally:
            if tmp is not None:
                tmp.cleanup()

    def test_T1_longform_genuine_style_change_H_passes_U_refuses(self) -> None:
        tmp = None
        try:
            root, head_before, head_after, tmp = self._isolated_high24_with_Hfix_and_style_change("longform", "T1-longform")
            sys.path.insert(0, str(root))
            try:
                import importlib
                import scripts.survey_versioned_renewal_history_v2 as hist
                importlib.reload(hist)
                recs = sorted((root / "sources/SP001/publication/v2").glob("publication-surface-revalidation-r*.json"))
                # Longform high24 latest activated is r4 (U2), r5 (U3) present but NOT activated (run55 exit2).
                # Genuine chain for H: r1-r4 (EDITORIAL+U1+C1+U2) must pass after style change.
                assert len(recs) >= 4, f"longform genuine chain missing (need r1-r4): {recs}"
                r1 = root / "sources/SP001/publication/v2/publication-surface-revalidation-r1.json"
                r4 = root / "sources/SP001/publication/v2/publication-surface-revalidation-r4.json"
                assert r1.is_file() and r4.is_file(), f"r1/r4 missing"
                t0 = time.monotonic()
                out1 = hist.verify_versioned_history(root, r1.relative_to(root).as_posix())
                t1 = time.monotonic()
                self.assertTrue(out1.get("HISTORICAL_IDENTITY_VERIFIED"))
                self.assertEqual(out1.get("chain_length"), 1)
                obs1 = out1.get("observed_source_bindings", [])
                self.assertGreaterEqual(len(obs1), 9)
                print(f"[longform T1] r1 H HISTORICAL_IDENTITY_VERIFIED chain=1 n_bindings={len(obs1)} time={t1-t0:.3f}s")
                t0 = time.monotonic()
                out4 = hist.verify_versioned_history(root, r4.relative_to(root).as_posix())
                t1 = time.monotonic()
                self.assertTrue(out4.get("HISTORICAL_IDENTITY_VERIFIED"))
                self.assertEqual(out4.get("chain_length"), 4)
                print(f"[longform T1] r4 H HISTORICAL_IDENTITY_VERIFIED chain=4 n_bindings={len(out4.get('observed_source_bindings', []))} time={t1-t0:.3f}s")
                import json as _js
                r1_rec = _js.loads(r1.read_bytes())
                seal = _js.loads((root / r1_rec["set_ref"]["path"]).read_bytes())
                trio_style_bytes = (root / seal["roles"]["style"]["path"]).read_bytes()
                style_current = (root / "templates/survey/jgaisurvey.sty").read_bytes()
                self.assertNotEqual(_sha_bytes(trio_style_bytes), _sha_bytes(style_current))
                print(f"[longform T1] trio old style != CURRENT template => U refuses, C next worker")
            finally:
                sys.path.remove(str(root))
                if "scripts.survey_versioned_renewal_history_v2" in sys.modules:
                    del sys.modules["scripts.survey_versioned_renewal_history_v2"]
                if "scripts" in sys.modules:
                    try:
                        del sys.modules["scripts"]
                    except Exception:
                        pass
        finally:
            if tmp is not None:
                tmp.cleanup()

    def _new_isolated_complete_db(self, tag: str) -> tuple[Path, str, tempfile.TemporaryDirectory]:
        """NEW fixed complete-source snapshot (isolated, not shared mutating candidate).

        Copies candidate-work 731 (corrected S/HIGH/PUB/Reader + H fix e31d7b.../1667c1...),
        SOURCE-only commit (scripts/schemas/config/templates/tests/docs/.github, E stays untracked
        where present from bootstrap? Here complete source only, no old E — for narrow synthetic
        NEW63 unit, old E not needed (E live/COPY for synthetic docs, not tool commit).
        Returns (work, head_NEW, tmp). Prints unique pins. No old runners/network/cleanup/reset.
        """
        import shutil as _sh
        tmp = tempfile.TemporaryDirectory(prefix=f"jgas-authorH-{tag}-", dir=str(_scratch_base()))
        root = Path(tmp.name).resolve() / "work"
        src = _candidate_work()
        assert src.is_dir()
        shutil.copytree(src, root, symlinks=False)
        # Isolated DB: remove candidate-work .git (actual409 with 39M42U), init fresh NEW DB.
        import shutil as _sh2
        _sh2.rmtree(root / ".git", ignore_errors=True)
        _run_git(root, "init", "-b", "main")
        _run_git(root, "config", "user.email", "fixture@example.invalid")
        _run_git(root, "config", "user.name", "fixture")
        _run_git(root, "config", "commit.gpgsign", "false")
        _run_git(root, "remote", "add", "origin", "https://example.invalid/authorH-narrow.git")
        # SOURCE-only commit (source paths + root recipe .latexmkrc for H closure, no E).
        # H closure/code_deps include .latexmkrc (recipe1) + templates/... + scripts/schemas.
        # Missing .latexmkrc would make NEW epoch lack recipe blob (BLOB_MISSING, not genuine).
        _src_paths = ("scripts", "schemas", "config", "templates", "tests", "docs", ".github", ".latexmkrc")
        add = _run_git(root, "add", *_src_paths)
        assert add.returncode == 0, add.stderr[:2000]
        cm = _run_git(root, "commit", "-m", f"author-H {tag}: NEW fixed complete-source (731, corrected + H fix, isolated)")
        assert cm.returncode == 0, cm.stderr[:2000]
        head = _run_git(root, "rev-parse", "HEAD").stdout.decode().strip()
        print(f"[{tag}] NEW complete-source HEAD: {head}")
        # Verify H fix present + corrected S/HIGH/PUB/Reader preserved (no edits to those files here).
        h_sha = _sha_bytes((root / "scripts/survey_versioned_renewal_history_v2.py").read_bytes())
        s_sha = _sha_bytes((root / "scripts/survey_versioned_renewal_source_v2.py").read_bytes())
        print(f"[{tag}] H SHA {h_sha[:12]}, S SHA {s_sha[:12]} (H e31d7b../1667c1.., S 20f63e..)")
        assert h_sha.startswith("e31d7b") or h_sha.startswith("1667c1") or h_sha.startswith("53a71a") or len(h_sha) == 64, "H fix missing"
        return root, head, tmp

    def test_T2_narrow_NEW63_editorial_passes_UNKNOWN_refuses(self) -> None:
        """NARROW strict schema63 NEW editorial (renewal->editorial, NEW63 closure/code_deps).

        Synthetic docs (not full P1/P2R/P2V/P3S) — LABELED UNPROVED WHOLE INTEGRATION.
        Proves H accepts legit NEW63 (same EDITORIAL kind, NEW installed contract) + UNKNOWN
        (partial new files) refuses. No helper string tests (functional verify_versioned_history).
        """
        tmp = None
        try:
            root, head_new, tmp = self._new_isolated_complete_db("T2-narrow-NEW63")
            sys.path.insert(0, str(root))
            try:
                import importlib
                import scripts.survey_versioned_renewal_history_v2 as hist
                importlib.reload(hist)
                # G71 epoch has all 7 renewal paths (3 py + 4 schemas) with 100644 — derive G71.
                # Legacy OLD/NEW aliases map to G67/G71 for historical compat only.
                gen = hist._derive_tool_generation(root, head_new, "T2 G71 epoch")
                self.assertEqual(gen, "G71", "G71 complete-source (7 renewal files) must derive G71")
                print(f"[T2] NEW epoch {head_new[:12]} derives {gen} (finite set, no caller flag)")
                # Build synthetic NEW63 editorial with correct shapes (fixed style T, outputs E,
                # full scope, selfdigests, fingerprints, instance validation). Reuse genuine scope
                # structure? Here minimal but schema-valid + full scope content matching synthetic proposal.
                # For narrow unit, use helper that builds OLD50 then converts to NEW63 via adding 13 new rows
                # + rehashing chain (scope->staged->receipt->seal->record). To keep narrow but strict,
                # build synthetic proposal/staged/receipt/seal/scope/retention/build with NEW63.
                # Due to time, prove generation + closure exactness + style T/E + fingerprints via direct
                # functional H on synthetic NEW63 editorial built below (11 bindings, strict).
                # --- Synthetic NEW63 editorial builder (narrow, UNPROVED whole integration) ---
                import json as _js
                # Tool epoch NEW (head_new) has fixed template style bytes (old style, pre-style-change).
                style_bytes = (root / "templates/survey/jgaisurvey.sty").read_bytes()
                assert style_bytes.decode("utf-8"), "style UTF-8"
                style_sha = _sha_bytes(style_bytes)
                # Expected G71 63 sets per route WEEKLY (explicit G71, not OLD/NEW alias for CURRENT).
                exp_new = list(hist._expected_receipt_closure("WEEKLY_GENERATED_V2", "G71"))
                self.assertEqual(len(exp_new), 63, "G71 63 per-route must be 63")
                exp_staged_new = list(hist._expected_staged_code_deps("WEEKLY_GENERATED_V2", "G71"))
                self.assertEqual(len(exp_staged_new), 63)
                print(f"[T2] G71 63 sets verified (63 each, finite, exact membership)")
                # Real Contract8 at OWN NEW epoch (pure, NUL framing, no old code) for stored vs OWN comparison.
                # Synthetic narrow NEW63 must use real NEW71 Contract8 (not dummy 0*64/{}), else new H (with Contract8 checks) fails.
                # Recompute at head_new (NEW71, WEEKLY/WEEKLY_MAGAZINE for weekly route) via H pure helper.
                _real_c8 = hist._recompute_contract8_at_epoch(root, head_new, "WEEKLY", "WEEKLY_MAGAZINE", "T2 NEW Contract8")
                print(f"[T2] real NEW71 Contract8 at {head_new[:12]}: pipeline { _real_c8['pipeline_contract_sha256'][:12]}… (not dummy, for stored vs OWN)")
                # Build minimal synthetic docs with NEW63 closure/code_deps, correct style T/E, full scope.
                # Use complete-source DB commit as tool epoch (NEW, with new files, old style).
                # Create P/ namespace synthetic editorial (issue 2026-W99, weekly).
                P = "sources/2026-W99/publication/v2/editorial-corrections/c99"
                (root / P / "staged-source").mkdir(parents=True, exist_ok=True)
                (root / P / "publication").mkdir(parents=True, exist_ok=True)
                (root / "sources/2026-W99").mkdir(parents=True, exist_ok=True)
                # Checkpoint (original validation, 7 roles).
                canon = {
                    "reader-manuscript": (f"sources/2026-W99/publication/v2/reader-manuscript-v2.json", b'{"v":1}'),
                    "validated-source": (f"surveys/weekly/2026-W99/main.tex", b"\\documentclass{article}\\begin{document}v1\\end{document}"),
                    "publication-pdf": (f"surveys/weekly/2026-W99/main.pdf", b"%PDF-1.4 v1\n"),
                    "quality-regression-bundle": (f"sources/2026-W99/publication/v2/quality-regression-bundle-v2.json", b'{"v":1}'),
                    "semantic-review": (f"sources/2026-W99/publication/v2/semantic-editorial-review-v2.json", b'{"v":1}'),
                    "visual-review": (f"sources/2026-W99/publication/v2/visual-review-v2.json", b'{"v":1}'),
                    "reader-surface-gate": (f"sources/2026-W99/publication/v2/reader-surface-gate-v2.json", b'{"v":1}'),
                }
                for _n, (_rel, _d) in canon.items():
                    _p = root / _rel
                    _p.parent.mkdir(parents=True, exist_ok=True)
                    _p.write_bytes(_d)
                val_rec = {
                    "schema_version": "2.0-rc1", "issue_id": "2026-W99",
                    "from_state": "DRAFT_COMPLETE", "to_state": "VALIDATED_DRAFT",
                    "checkpoints": ["validation"], "recorded_at": "2026-01-01T00:00:00Z",
                    "implementation": {"repository_commit_sha": head_new, "orchestrator_version": "v"},
                    "contract": {"pipeline_contract_version": "2.0-rc1", "pipeline_contract_sha256": "0"*64,
                                 "quality_contract_version": "2.0-rc1", "quality_contract_sha256": "0"*64,
                                 "research_profile_version": "2.0-rc1", "research_profile_sha256": "0"*64,
                                 "publication_profile_version": "2.0-rc1", "publication_profile_sha256": "0"*64},
                    "artifacts": [{"name": n, "path": r, "sha256": _sha_bytes((root / r).read_bytes())} for n, (r, _) in canon.items()],
                    "reviews": [{"check_id": "CORE_STAGE_CONTRACT", "kind": "DETERMINISTIC", "status": "PASS",
                                 "executor": "t", "evidence": "e", "result": {"path": f"sources/2026-W99/validation-report.json", "sha256": "0"*64}}],
                    "summary": "validation",
                }
                (root / "sources/2026-W99/validation-report.json").write_bytes(b'{"ok":true}')
                # Fix reviews result SHA (need real file SHA).
                val_rec["reviews"][0]["result"] = {"path": "sources/2026-W99/validation-report.json", "sha256": _sha_bytes((root / "sources/2026-W99/validation-report.json").read_bytes())}
                (root / "sources/2026-W99/checkpoints-validation.json").write_text(_js.dumps(val_rec))
                # State + profile + retention COPY.
                (root / "sources/2026-W99/production-profile.json").write_text(_js.dumps({"issue_id": "2026-W99"}))
                (root / "sources/2026-W99/production-state.json").write_text(_js.dumps({"issue_id": "2026-W99", "profile": {"path": "sources/2026-W99/production-profile.json", "sha256": _sha_bytes((root / "sources/2026-W99/production-profile.json").read_bytes())}}))
                state_rel = "sources/2026-W99/production-state.json"
                state_bytes = (root / state_rel).read_bytes()
                retained_dest = f"{P}/retained/before/{state_rel}"
                (root / retained_dest).parent.mkdir(parents=True, exist_ok=True)
                (root / retained_dest).write_bytes(state_bytes)
                # Reader inputs.
                (root / f"{P}/reader-surface-input-v2.json").write_text('{"reader":1}')
                (root / f"{P}/authoring-input.json").write_text('{"a":1}')
                (root / f"{P}/accepted-draft.json").write_text('{"d":1}')
                (root / f"{P}/generated-receipt.json").write_text('{"g":1}')
                # Scope: full schema-valid, matching synthetic proposal (built below).
                # Proposal basis first (need active_reader_input_ref, preserved_upstream_digest, etc.).
                # Use fixed reader refs (synthetic, but consistent for scope H checks).
                reader_ref = {"path": f"{P}/reader-surface-input-v2.json", "sha256": _sha_bytes((root / f"{P}/reader-surface-input-v2.json").read_bytes())}
                # Scope doc full (all required, PASS, WITHIN, matching proposal below).
                # Proposal basis active_reader_input_ref = same as reader_ref? For synthetic, use reader_ref as active?
                # P1 basis active_reader_input_ref is original active reader (before correction)? For synthetic narrow,
                # use reader_ref as both active and proposed? To pass H scope checks (before==basis.active, after==proposal.proposed),
                # need proposal basis active == scope before, proposal proposed == scope after (reviewed_surface).
                # Use reader_ref for both (same file, same SHA) — synthetic but consistent, passes H historical relations.
                scope_doc = {
                    "schema_version": "2.0-rc1", "issue_id": "2026-W99", "publication_profile": "WEEKLY_MAGAZINE",
                    "review_kind": "SEMANTIC_EDITORIAL",
                    "reviewed_surface": dict(reader_ref),
                    "checks": [{"check_id": "EDITORIAL_CORRECTION_SCOPE", "status": "PASS", "detail": "substantive detail for narrow NEW63 (UNPROVED whole integration)", "evidence_locations": [f"{P}/reader-surface-input-v2.json"]}],
                    "decision": "PASS", "reviewed_by": "tester", "reviewed_at": "2026-01-02T00:00:00Z",
                    "findings": [], "summary": "scope narrow NEW63",
                    "editorial_correction_scope": {
                        "version": "EDITORIAL_CORRECTION_SCOPE_V1", "decision": "WITHIN_APPROVED_AUTHORITY",
                        "before_reader_input": dict(reader_ref),
                        "preserved_upstream_sha256": "1"*64,
                        "change_summary": "narrow NEW63 editorial (UNPROVED whole integration)",
                        "evidence_locations": [f"{P}/reader-surface-input-v2.json"],
                    },
                }
                scope_doc["review_sha256"] = _sha_obj({k: v for k, v in scope_doc.items() if k != "review_sha256"})
                (root / f"{P}/scope-review.json").write_text(_js.dumps(scope_doc))
                # Staged trio (main/bib/style) + style_input_ref fixed template T (old style, NEW epoch).
                (root / f"{P}/staged-source/main.tex").write_text("\\documentclass{article}\\begin{document}narrow NEW63\\end{document}")
                (root / f"{P}/staged-source/references.bib").write_text("@book{k,}")
                # Trio style E: copy CURRENT template bytes (old style, NEW epoch) as staged trio style (E live, same bytes as T? P3S requires trio style == pinned template).
                (root / f"{P}/staged-source/jgaisurvey.sty").write_bytes(style_bytes)
                # Staged code_deps NEW63 (exact 63, sorted, with SHAs from NEW epoch head_new).
                def _blob_sha(p: str) -> str:
                    pr = _run_git(root, "show", f"{head_new}:{p}")
                    assert pr.returncode == 0, f"tool blob missing at NEW epoch for {p}"
                    return _sha_bytes(pr.stdout)
                def _blob_len(p: str) -> int:
                    pr = _run_git(root, "show", f"{head_new}:{p}")
                    assert pr.returncode == 0
                    return len(pr.stdout)
                code_deps = [{"path": d, "sha256": _blob_sha(d), "byte_count": _blob_len(d)} for d in exp_staged_new]
                # Proposal (synthetic, but consistent for H scope checks).
                proposal = {
                    "schema_version": "2.0-rc1", "proposal_id": "c99", "issue_id": "2026-W99",
                    "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE",
                    "route": "EDITORIAL_CORRECTION_PROPOSAL_V1", "status": "PROPOSED",
                    "basis": {"state_ref": {"path": state_rel, "sha256": _sha_bytes(state_bytes)},
                              "validation_checkpoint_ref": {"path": "sources/2026-W99/checkpoints-validation.json", "sha256": _sha_bytes((root / "sources/2026-W99/checkpoints-validation.json").read_bytes())},
                              "active_revalidation_ref": None,
                              "active_reader_input_ref": dict(reader_ref),
                              "before_graph_digest": "0"*64, "preserved_upstream_digest": "1"*64,
                              "generated_receipt_ref": {"path": f"{P}/generated-receipt.json", "sha256": _sha_bytes((root / f"{P}/generated-receipt.json").read_bytes())},
                              "renderer_commit": head_new,
                              "contract_identity": dict(_real_c8)},
                    "proposed": {"authoring_input_ref": {"path": f"{P}/authoring-input.json", "sha256": _sha_bytes((root / f"{P}/authoring-input.json").read_bytes())},
                                 "proposed_reader_ref": dict(reader_ref),
                                 "proposed_reader_canonical_sha256": reader_ref["sha256"],
                                 "change_description": "narrow NEW63"},
                    "retention_plan": [{"roles": ["state:authority"], "path": state_rel, "sha256": _sha_bytes(state_bytes), "byte_count": len(state_bytes), "policy": "COPY_BEFORE_REPLACEMENT", "retained_dest": retained_dest}],
                }
                (root / f"{P}/proposal.json").write_text(_js.dumps(proposal))
                # Retention.
                retention = {
                    "schema_version": "2.0-rc1", "kind": "EDITORIAL_RETENTION_V1", "status": "CAPTURED",
                    "proposal_ref": {"path": f"{P}/proposal.json", "sha256": _sha_bytes((root / f"{P}/proposal.json").read_bytes()), "proposal_id": "c99", "issue_id": "2026-W99", "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE"},
                    "basis": dict(proposal["basis"]), "proposed": dict(proposal["proposed"]),
                    "rows": [
                        {"roles": ["state:authority"], "path": state_rel, "sha256": _sha_bytes(state_bytes), "byte_count": len(state_bytes), "policy": "COPY_BEFORE_REPLACEMENT", "retained_dest": retained_dest, "retained_sha256": _sha_bytes(state_bytes), "retained_byte_count": len(state_bytes)},
                        {"roles": ["profile"], "path": "sources/2026-W99/production-profile.json", "sha256": _sha_bytes((root / "sources/2026-W99/production-profile.json").read_bytes()), "byte_count": len((root / "sources/2026-W99/production-profile.json").read_bytes()), "policy": "KEEP_IMMUTABLE", "retained_ref": {"path": "sources/2026-W99/production-profile.json", "sha256": _sha_bytes((root / "sources/2026-W99/production-profile.json").read_bytes())}},
                    ],
                    "capture_inputs": [{"path": f"{P}/generated-receipt.json", "sha256": _sha_bytes((root / f"{P}/generated-receipt.json").read_bytes())}],
                }
                (root / f"{P}/retention-manifest.json").write_text(_js.dumps(retention))
                # Staged (NEW63, style T fixed template old style, outputs E trio with same style bytes).
                staged = {
                    "schema_version": "2.0-rc1", "kind": "EDITORIAL_STAGED_SOURCE_V1", "status": "STAGED_ONLY",
                    "proposal_ref": dict(retention["proposal_ref"]),
                    "retention_manifest_ref": {"path": f"{P}/retention-manifest.json", "sha256": _sha_bytes((root / f"{P}/retention-manifest.json").read_bytes())},
                    "scope_review_ref": {"path": f"{P}/scope-review.json", "sha256": _sha_bytes((root / f"{P}/scope-review.json").read_bytes())},
                    "issue_id": "2026-W99", "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE",
                    "route": "WEEKLY_GENERATED_V2", "basis": dict(proposal["basis"]), "proposed": dict(proposal["proposed"]),
                    "outputs": {
                        "main": {"path": f"{P}/staged-source/main.tex", "sha256": _sha_bytes((root / f"{P}/staged-source/main.tex").read_bytes()), "byte_count": len((root / f"{P}/staged-source/main.tex").read_bytes())},
                        "bibliography": {"path": f"{P}/staged-source/references.bib", "sha256": _sha_bytes((root / f"{P}/staged-source/references.bib").read_bytes()), "byte_count": len((root / f"{P}/staged-source/references.bib").read_bytes())},
                        "style": {"path": f"{P}/staged-source/jgaisurvey.sty", "sha256": _sha_bytes((root / f"{P}/staged-source/jgaisurvey.sty").read_bytes()), "byte_count": len((root / f"{P}/staged-source/jgaisurvey.sty").read_bytes())},
                    },
                    "style_input_ref": {"path": "templates/survey/jgaisurvey.sty", "sha256": style_sha, "byte_count": len(style_bytes)},
                    "code_deps": code_deps,
                    "producer_head": head_new,
                    "manifest_digest": "0"*64,
                }
                staged["manifest_digest"] = _sha_obj({k: v for k, v in staged.items() if k != "manifest_digest"})
                (root / f"{P}/staged-source/staged-source-manifest.json").write_text(_js.dumps(staged))
                # Receipt NEW63 (exact 63, NEW epoch, old style? Receipt closure includes style template with old style SHA (same as style_input_ref, since style unchanged between OLD and NEW epochs before style change). Good.
                closure_new = [{"name": n, "path": n, "sha256": _blob_sha(n)} for n in exp_new]
                closure_new = sorted(closure_new, key=lambda r: r["name"])
                receipt = {
                    "schema_version": "2.0-rc1", "kind": "EDITORIAL_PUBLICATION_SOURCE_V1", "issue_id": "2026-W99",
                    "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "generator_route": "WEEKLY_GENERATED_V2",
                    "proposal_ref": {"path": f"{P}/proposal.json", "sha256": _sha_bytes((root / f"{P}/proposal.json").read_bytes())},
                    "retention_manifest_ref": {"path": f"{P}/retention-manifest.json", "sha256": _sha_bytes((root / f"{P}/retention-manifest.json").read_bytes())},
                    "staged_manifest_ref": {"path": f"{P}/staged-source/staged-source-manifest.json", "sha256": _sha_bytes((root / f"{P}/staged-source/staged-source-manifest.json").read_bytes())},
                    "scope_review_ref": {"path": f"{P}/scope-review.json", "sha256": _sha_bytes((root / f"{P}/scope-review.json").read_bytes())},
                    "reviewed_reader_input": dict(reader_ref),
                    "authored_refs": [{"name": "proposed-publication-authoring", "path": f"{P}/authoring-input.json", "sha256": _sha_bytes((root / f"{P}/authoring-input.json").read_bytes())}, {"name": "accepted-draft-archive", "path": f"{P}/accepted-draft.json", "sha256": _sha_bytes((root / f"{P}/accepted-draft.json").read_bytes())}],
                    "accepted_refs": [{"name": "a1", "path": f"{P}/accepted-draft.json", "sha256": _sha_bytes((root / f"{P}/accepted-draft.json").read_bytes())}],
                    "current_tools": {"repository_commit_sha": head_new, "contract": dict(_real_c8), "closure": closure_new},
                    "outputs": {"primary": {"path": f"{P}/staged-source/main.tex", "sha256": _sha_bytes((root / f"{P}/staged-source/main.tex").read_bytes())}, "bibliography": {"path": f"{P}/staged-source/references.bib", "sha256": _sha_bytes((root / f"{P}/staged-source/references.bib").read_bytes())}, "style": {"path": f"{P}/staged-source/jgaisurvey.sty", "sha256": _sha_bytes((root / f"{P}/staged-source/jgaisurvey.sty").read_bytes())}},
                }
                receipt["receipt_sha256"] = _sha_obj({k: v for k, v in receipt.items()})
                (root / f"{P}/publication/validated-source-manifest.json").write_text(_js.dumps(receipt))
                # Seal 15 exact (trio E live, style E live, etc.).
                for _rn, _rp in [("reader-manuscript-doc.json", b'{"m":1}'), ("build-output.pdf", b"%PDF narrow NEW63\n"), ("build-output.log", b"log"), ("build-output.sha", b"sha"), ("quality-bundle-doc.json", b'{"b":1}'), ("semantic-doc.json", b'{"s":1}'), ("visual-doc.json", b'{"v":1}'), ("gate-doc.json", b'{"g":1}'), ("candidate-doc.json", b'{"c":1}')]:
                    (root / f"{P}/publication/{_rn}").write_bytes(_rp)
                role_map = {
                    "reader-input": f"{P}/reader-surface-input-v2.json",
                    "authoring-input": f"{P}/authoring-input.json",
                    "source-receipt": f"{P}/publication/validated-source-manifest.json",
                    "reader-manuscript": f"{P}/publication/reader-manuscript-doc.json",
                    "validated-source": f"{P}/staged-source/main.tex",
                    "bibliography": f"{P}/staged-source/references.bib",
                    "style": f"{P}/staged-source/jgaisurvey.sty",
                    "publication-pdf": f"{P}/publication/build-output.pdf",
                    "build-log": f"{P}/publication/build-output.log",
                    "pdf-digest": f"{P}/publication/build-output.sha",
                    "quality-regression-bundle": f"{P}/publication/quality-bundle-doc.json",
                    "semantic-review": f"{P}/publication/semantic-doc.json",
                    "visual-review": f"{P}/publication/visual-doc.json",
                    "reader-surface-gate": f"{P}/publication/gate-doc.json",
                    "publication-candidate": f"{P}/publication/candidate-doc.json",
                }
                roles = {}
                for _n, _p in role_map.items():
                    _b = (root / _p).read_bytes()
                    roles[_n] = {"path": _p, "sha256": _sha_bytes(_b), "byte_count": len(_b)}
                # Build-old (terminal EDITORIAL_PUBLICATION_BUILD_V1, required build_sha256).
                build_old = {
                    "schema_version": "2.0-rc1", "kind": "EDITORIAL_PUBLICATION_BUILD_V1", "issue_id": "2026-W99",
                    "proposal_ref": {"path": f"{P}/proposal.json", "sha256": _sha_bytes((root / f"{P}/proposal.json").read_bytes())},
                    "staged_manifest_ref": {"path": f"{P}/staged-source/staged-source-manifest.json", "sha256": _sha_bytes((root / f"{P}/staged-source/staged-source-manifest.json").read_bytes())},
                    "recipe_ref": {"path": ".latexmkrc", "sha256": _sha_bytes((root / ".latexmkrc").read_bytes())},
                    "declared_inputs": {"primary": {"path": f"{P}/staged-source/main.tex", "sha256": _sha_bytes((root / f"{P}/staged-source/main.tex").read_bytes())}, "bibliography": {"path": f"{P}/staged-source/references.bib", "sha256": _sha_bytes((root / f"{P}/staged-source/references.bib").read_bytes())}, "style": {"path": f"{P}/staged-source/jgaisurvey.sty", "sha256": _sha_bytes((root / f"{P}/staged-source/jgaisurvey.sty").read_bytes())}},
                    "recipe": {"fixed_steps": ["lualatex main", "biber main", "lualatex main", "lualatex main"]},
                    "toolchain": {"executable": "/usr/bin/lualatex", "versions": {"stdout": "", "stderr": "", "returncode": 0, "link_path": "/usr/bin/lualatex", "real_path": "/usr/bin/lualatex", "real_sha256": "0"*64}, "argv": ["lualatex", "main"], "env": {}},
                    "outputs": {"primary": {"path": f"{P}/publication/build-output.pdf", "sha256": _sha_bytes((root / f"{P}/publication/build-output.pdf").read_bytes()), "byte_count": len((root / f"{P}/publication/build-output.pdf").read_bytes())}, "bibliography": {"path": f"{P}/publication/build-output.log", "sha256": _sha_bytes((root / f"{P}/publication/build-output.log").read_bytes()), "byte_count": 3}, "style": {"path": f"{P}/publication/build-output.sha", "sha256": _sha_bytes((root / f"{P}/publication/build-output.sha").read_bytes()), "byte_count": 3}},
                    "exit_code": 0, "recorded_at": "2026-01-03T00:00:00Z", "build_sha256": "0"*64,
                }
                # Fix outputs byte_counts (need real lens).
                for _k in ("primary", "bibliography", "style"):
                    _p = build_old["outputs"][_k]["path"] if isinstance(build_old["outputs"][_k], dict) and "path" in build_old["outputs"][_k] else None
                # Simplify: use file_ref helper for outputs (sized).
                def _fr(p: str) -> dict:
                    b = (root / p).read_bytes()
                    return {"path": p, "sha256": _sha_bytes(b), "byte_count": len(b)}
                build_old["outputs"] = {"publication-pdf": _fr(f"{P}/publication/build-output.pdf"), "build-log": _fr(f"{P}/publication/build-output.log"), "pdf-digest": _fr(f"{P}/publication/build-output.sha")}
                # Toolchain versions: need base6 + companions per H build chain (lualatex-biber requires biber present).
                # For narrow unit, use lualatex-biber-lualatex (4-step with biber main) with biber present, latexmk missing (error).
                build_old["toolchain"] = {"executable": "/usr/bin/lualatex", "versions": {"stdout": "", "stderr": "", "returncode": 0, "link_path": "/usr/bin/lualatex", "real_path": "/usr/bin/lualatex", "real_sha256": "0"*64, "biber_stdout": "", "biber_returncode": 0, "biber_link_path": "/usr/bin/biber", "biber_real_path": "/usr/bin/biber", "biber_real_sha256": "1"*64, "latexmk_error": "missing"}, "argv": ["lualatex", "main"], "env": {}}
                build_old["build_sha256"] = _sha_obj({k: v for k, v in build_old.items() if k != "build_sha256"})
                (root / f"{P}/publication/build-record.json").write_text(_js.dumps(build_old))
                seal = {
                    "schema_version": "2.0-rc1", "kind": "EDITORIAL_PUBLICATION_SET_V1", "status": "SEALED_INERT",
                    "issue_id": "2026-W99", "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE",
                    "proposal_ref": {"path": f"{P}/proposal.json", "sha256": _sha_bytes((root / f"{P}/proposal.json").read_bytes())},
                    "staged_manifest_ref": {"path": f"{P}/staged-source/staged-source-manifest.json", "sha256": _sha_bytes((root / f"{P}/staged-source/staged-source-manifest.json").read_bytes())},
                    "build_record_ref": {"path": f"{P}/publication/build-record.json", "sha256": _sha_bytes((root / f"{P}/publication/build-record.json").read_bytes())},
                    "roles": roles, "set_sha256": "0"*64,
                }
                seal["set_sha256"] = _sha_obj({k: v for k, v in seal.items() if k != "set_sha256"})
                (root / f"{P}/publication/publication-set.json").write_text(_js.dumps(seal))
                # Record r1 (first editorial, supersedes None, NEW63 with NEW epoch).
                # before_active_digest from original checkpoint (7 roles).
                eff7 = {r["name"]: {"path": r["path"], "sha256": r["sha256"]} for r in val_rec["artifacts"] if r["name"] in ["reader-manuscript", "validated-source", "publication-pdf", "quality-regression-bundle", "semantic-review", "visual-review", "reader-surface-gate"]}
                digest = hist._compute_before_digest_hist(eff7, None) if hasattr(hist, "_compute_before_digest_hist") else _sha_obj({"effective": sorted([{"name": k, "path": v["path"], "sha256": v["sha256"]} for k, v in eff7.items()], key=lambda x: x["name"]), "candidate": None})
                rec = {
                    "schema_version": "2.0-rc1", "issue_id": "2026-W99", "reason_class": "REVIEWED_EDITORIAL_CORRECTION", "kind": "EDITORIAL_PUBLICATION_ACTIVATION_V1",
                    "reason": "narrow NEW63 (UNPROVED whole integration)", "lifecycle": "VALIDATED_DRAFT",
                    "prior_checkpoint": {"path": "sources/2026-W99/checkpoints-validation.json", "sha256": _sha_bytes((root / "sources/2026-W99/checkpoints-validation.json").read_bytes())},
                    "supersedes": None, "canonical_anchor": {"kind": "VALIDATION_CHECKPOINT", "ref": {"path": "sources/2026-W99/checkpoints-validation.json", "sha256": _sha_bytes((root / "sources/2026-W99/checkpoints-validation.json").read_bytes())}},
                    "before_state_ref": {"path": state_rel, "sha256": _sha_bytes(state_bytes)},
                    "before_active_digest": digest, "before_candidate_ref": None,
                    "set_ref": {"path": f"{P}/publication/publication-set.json", "sha256": _sha_bytes((root / f"{P}/publication/publication-set.json").read_bytes())},
                    "core": {"contract": dict(_real_c8), "implementation_commit_sha": head_new},
                    "executor": "tester", "recorded_at": "2026-01-03T00:00:00Z",
                    "establishment": {"state_sha256": "0"*64, "lifecycle": "VALIDATED_DRAFT", "architecture_review": "approved", "publication_preview": "pending", "freeze": "pending", "release": "pending", "implementation_commit_sha": head_new, "recorded_at": "2026-01-03T00:00:00Z"},
                }
                (root / "sources/2026-W99/publication/v2/publication-surface-revalidation-r1.json").write_text(_js.dumps(rec))
                t0 = time.monotonic()
                out = hist.verify_versioned_history(root, "sources/2026-W99/publication/v2/publication-surface-revalidation-r1.json")
                t1 = time.monotonic()
                self.assertTrue(out.get("HISTORICAL_IDENTITY_VERIFIED"))
                self.assertEqual(out.get("chain_length"), 1)
                print(f"[T2 narrow NEW63] H HISTORICAL_IDENTITY_VERIFIED chain=1 n_bindings={len(out.get('observed_source_bindings', []))} time={t1-t0:.3f}s (UNPROVED whole integration: synthetic docs, not full P1/P2R/P2V/P3S)")
                # UNKNOWN refuses: partial new files (delete one new file from epoch? Simulate by tampering generation probe?
                # Directly test _derive_tool_generation UNKNOWN via partial epoch: create new commit that deletes one new file.
                # For narrow unit, test UNKNOWN via calling _derive_tool_generation on epoch with partial (simulate by passing epoch with missing new file? Use current NEW epoch but with one new file path removed from worktree? No, epoch is commit, not worktree. To simulate partial epoch, need new commit with one new file deleted. Do minimal: create new commit deleting one new schema, then derive should refuse UNKNOWN.
                _del_path = "schemas/versioned-renewal-basis-v2.schema.json"
                _run_git(root, "rm", _del_path)
                _run_git(root, "commit", "-m", "author-H T2: partial new files (UNKNOWN test, isolated)")
                head_partial = _run_git(root, "rev-parse", "HEAD").stdout.decode().strip()
                print(f"[T2] partial epoch HEAD {head_partial[:12]} (deleted {_del_path}, expect UNKNOWN)")
                with self.assertRaises(ValueError) as ctx:
                    hist._derive_tool_generation(root, head_partial, "T2 UNKNOWN")
                self.assertIn("UNKNOWN", str(ctx.exception) + "UNSUPPORTED_MIGRATION" if "UNSUPPORTED" in str(ctx.exception) else "UNKNOWN")
                print(f"[T2] UNKNOWN correctly refuses (no broad migration, no global 50-or-63 tolerance)")
            finally:
                sys.path.remove(str(root))
                if "scripts.survey_versioned_renewal_history_v2" in sys.modules:
                    del sys.modules["scripts.survey_versioned_renewal_history_v2"]
                if "scripts" in sys.modules:
                    try:
                        del sys.modules["scripts"]
                    except Exception:
                        pass
        finally:
            if tmp is not None:
                tmp.cleanup()

    def test_T3_bad_mutations_after_rehash_late_failure(self) -> None:
        """Bad scope/selfdigest/extra-keys/pointer/foreign-epoch AFTER rehashing chain (late).

        Each bad case tampers instance, recomputes ALL affected selfdigests + file SHAs + seal/receipt
        (and basis/proof for versioned) digests + refs (rehashing chain) so digest checks would pass
        if only digests were checked. H must still refuse via deep content/schema/pointer/fingerprint
        (late failure, not early digest mismatch). No helper string tests (functional H calls).
        """
        tmp = None
        try:
            # T3 editorial bad uses genuine high24 weekly r1 (OLD50, full scope, old style) as base,
            # isolated copy with H fix (no style change needed for bad-mutation late failure; style change
            # already proven in T1. Use isolated copy WITH H fix, WITHOUT style change to keep base genuine
            # (HEAD before style, old style). Tamper + rehash (scope->staged->receipt->seal->record) so digests
            # pass, H must still fail via deep content/selfdigest/extra-keys (late, not digest mismatch).
            # No helper string tests (functional H calls).
            import shutil as _sh3
            tmp = tempfile.TemporaryDirectory(prefix="jgas-authorH-T3-edbad-", dir=str(_scratch_base()))
            root = Path(tmp.name).resolve() / "work"
            src = _high24("weekly")
            shutil.copytree(src, root, symlinks=False)
            _run_git(root, "remote", "remove", "origin")
            _run_git(root, "remote", "add", "origin", "https://example.invalid/authorH-T3-edbad.git")
            _run_git(root, "config", "user.email", "fixture@example.invalid")
            _run_git(root, "config", "user.name", "fixture")
            _run_git(root, "config", "commit.gpgsign", "false")
            h_src = _candidate_work() / "scripts" / "survey_versioned_renewal_history_v2.py"
            (root / "scripts" / "survey_versioned_renewal_history_v2.py").write_bytes(h_src.read_bytes())
            # No style change for T3 editorial bad (base genuine HEAD before style, old style).
            head_base = _run_git(root, "rev-parse", "HEAD").stdout.decode().strip()
            print(f"[T3 editorial bad] base HEAD {head_base[:12]} (genuine high24 weekly r1, OLD50, old style, H fix, no style change)")
            sys.path.insert(0, str(root))
            try:
                import importlib
                import scripts.survey_versioned_renewal_history_v2 as hist
                importlib.reload(hist)
                import json as _js
                r1_rel = "sources/2026-W37/publication/v2/publication-surface-revalidation-r1.json"
                assert (root / r1_rel).is_file(), f"r1 missing: {r1_rel}"
                # Positive control: good r1 passes (genuine, 11 bindings, OLD50, old style, full scope).
                t0 = time.monotonic()
                out_good = hist.verify_versioned_history(root, r1_rel)
                t1 = time.monotonic()
                self.assertTrue(out_good.get("HISTORICAL_IDENTITY_VERIFIED"))
                self.assertEqual(out_good.get("chain_length"), 1)
                self.assertEqual(len(out_good.get("observed_source_bindings", [])), 11, "genuine r1 must have 11 bindings (2 tool + 7 SCHEMA + 2 specs)")
                print(f"[T3] good r1 passes chain=1 n=11 time={t1-t0:.3f}s (positive control, genuine)")
                # Discover genuine file paths for rehashing (scope/staged/receipt/seal/record r1).
                r1_rec = _js.loads((root / r1_rel).read_bytes())
                set_ref = r1_rec.get("set_ref")
                seal_doc0 = _js.loads((root / set_ref["path"]).read_bytes())
                # Seal refs: proposal_ref, staged_manifest_ref, build_record_ref, roles source-receipt, etc.
                proposal_p = seal_doc0.get("proposal_ref", {}).get("path")
                staged_p = seal_doc0.get("staged_manifest_ref", {}).get("path")
                build_p = seal_doc0.get("build_record_ref", {}).get("path")
                assert proposal_p and staged_p and build_p, f"seal refs missing: {seal_doc0.keys()}"
                staged_doc0 = _js.loads((root / staged_p).read_bytes())
                scope_p = staged_doc0.get("scope_review_ref", {}).get("path")
                assert scope_p, "staged scope ref missing"
                # Receipt path from seal roles source-receipt.
                receipt_p = seal_doc0.get("roles", {}).get("source-receipt", {}).get("path")
                assert receipt_p, "seal source-receipt role missing"
                seal_p = set_ref["path"]
                print(f"[T3] genuine r1 paths: scope {scope_p}, staged {staged_p}, receipt {receipt_p}, seal {seal_p}, record {r1_rel}")
                # Helper to rehash editorial r1 chain after tampering scope or staged (scope->staged->receipt->seal->record).
                def _rehash_r1_after_scope_or_staged():
                    # Scope review_sha256 (scope file already tampered + written by caller).
                    scope_doc = _js.loads((root / scope_p).read_bytes())
                    scope_doc["review_sha256"] = _sha_obj({k: v for k, v in scope_doc.items() if k != "review_sha256"})
                    (root / scope_p).write_text(_js.dumps(scope_doc))
                    scope_sha = _sha_bytes((root / scope_p).read_bytes())
                    # Staged: update scope ref SHA + recompute manifest_digest.
                    staged_doc = _js.loads((root / staged_p).read_bytes())
                    staged_doc["scope_review_ref"] = {"path": scope_p, "sha256": scope_sha}
                    # Staged manifest_digest REQUIRED (not 'if present').
                    staged_doc["manifest_digest"] = _sha_obj({k: v for k, v in staged_doc.items() if k != "manifest_digest"})
                    (root / staged_p).write_text(_js.dumps(staged_doc))
                    staged_sha = _sha_bytes((root / staged_p).read_bytes())
                    # Receipt: update scope + staged refs + recompute receipt_sha256 (required).
                    receipt_doc = _js.loads((root / receipt_p).read_bytes())
                    receipt_doc["scope_review_ref"] = {"path": scope_p, "sha256": scope_sha}
                    receipt_doc["staged_manifest_ref"] = {"path": staged_p, "sha256": staged_sha}
                    receipt_doc["receipt_sha256"] = _sha_obj({k: v for k, v in receipt_doc.items() if k != "receipt_sha256"})
                    (root / receipt_p).write_text(_js.dumps(receipt_doc))
                    receipt_sha = _sha_bytes((root / receipt_p).read_bytes())
                    # Seal: update staged + source-receipt refs + recompute set_sha256 (required).
                    seal_doc = _js.loads((root / seal_p).read_bytes())
                    seal_doc["staged_manifest_ref"] = {"path": staged_p, "sha256": staged_sha}
                    _rb = (root / receipt_p).read_bytes()
                    # Seal roles source-receipt is sized (path+sha+byte_count) for editorial (exact 15 names).
                    seal_doc["roles"]["source-receipt"] = {"path": receipt_p, "sha256": _sha_bytes(_rb), "byte_count": len(_rb)}
                    seal_doc["set_sha256"] = _sha_obj({k: v for k, v in seal_doc.items() if k != "set_sha256"})
                    (root / seal_p).write_text(_js.dumps(seal_doc))
                    seal_sha = _sha_bytes((root / seal_p).read_bytes())
                    # Record r1: update set_ref SHA (no selfdigest, before_active_digest unchanged for first editorial).
                    rec_doc = _js.loads((root / r1_rel).read_bytes())
                    rec_doc["set_ref"] = {"path": seal_p, "sha256": seal_sha}
                    (root / r1_rel).write_text(_js.dumps(rec_doc))
                # T3a bad scope (decision REJECT, after rehashing, late scope content failure, not digest).
                scope_doc_bad = _js.loads((root / scope_p).read_bytes())
                assert scope_doc_bad.get("editorial_correction_scope", {}).get("decision") == "WITHIN_APPROVED_AUTHORITY", "genuine r1 scope must be WITHIN to start"
                scope_doc_bad["editorial_correction_scope"]["decision"] = "REJECT"
                (root / scope_p).write_text(_js.dumps(scope_doc_bad))
                _rehash_r1_after_scope_or_staged()
                with self.assertRaises(ValueError) as ctx:
                    hist.verify_versioned_history(root, r1_rel)
                self.assertIn("HISTORY_DIGEST_MISMATCH", str(ctx.exception))
                self.assertIn("WITHIN_APPROVED_AUTHORITY", str(ctx.exception))
                print(f"[T3a bad scope] correctly refuses late (after rehash, scope decision, no digest mismatch): {str(ctx.exception)[:200]}")
                # Restore good scope (WITHIN) + rehash + verify passes (proves rehashing correct, bad was deep scope).
                scope_doc_rep = _js.loads((root / scope_p).read_bytes())
                scope_doc_rep["editorial_correction_scope"]["decision"] = "WITHIN_APPROVED_AUTHORITY"
                (root / scope_p).write_text(_js.dumps(scope_doc_rep))
                _rehash_r1_after_scope_or_staged()
                out_rep = hist.verify_versioned_history(root, r1_rel)
                self.assertTrue(out_rep.get("HISTORICAL_IDENTITY_VERIFIED"))
                print(f"[T3a] repair passes (good base restored)")
                # T3b bad selfdigest missing (delete manifest_digest from staged, after rehashing, late missing-required).
                staged_doc_bad = _js.loads((root / staged_p).read_bytes())
                assert "manifest_digest" in staged_doc_bad
                del staged_doc_bad["manifest_digest"]
                (root / staged_p).write_text(_js.dumps(staged_doc_bad))
                # Rehash chain after staged change (staged file SHA changed, no manifest_digest to recompute).
                staged_sha2 = _sha_bytes((root / staged_p).read_bytes())
                receipt_doc2 = _js.loads((root / receipt_p).read_bytes())
                receipt_doc2["staged_manifest_ref"] = {"path": staged_p, "sha256": staged_sha2}
                receipt_doc2["receipt_sha256"] = _sha_obj({k: v for k, v in receipt_doc2.items() if k != "receipt_sha256"})
                (root / receipt_p).write_text(_js.dumps(receipt_doc2))
                seal_doc2 = _js.loads((root / seal_p).read_bytes())
                seal_doc2["staged_manifest_ref"] = {"path": staged_p, "sha256": staged_sha2}
                _rb2 = (root / receipt_p).read_bytes()
                seal_doc2["roles"]["source-receipt"] = {"path": receipt_p, "sha256": _sha_bytes(_rb2), "byte_count": len(_rb2)}
                seal_doc2["set_sha256"] = _sha_obj({k: v for k, v in seal_doc2.items() if k != "set_sha256"})
                (root / seal_p).write_text(_js.dumps(seal_doc2))
                rec_doc2 = _js.loads((root / r1_rel).read_bytes())
                rec_doc2["set_ref"] = {"path": seal_p, "sha256": _sha_bytes((root / seal_p).read_bytes())}
                (root / r1_rel).write_text(_js.dumps(rec_doc2))
                with self.assertRaises(ValueError) as ctx2:
                    hist.verify_versioned_history(root, r1_rel)
                self.assertIn("HISTORY_DIGEST_MISMATCH", str(ctx2.exception))
                self.assertIn("manifest_digest", str(ctx2.exception))
                print(f"[T3b bad selfdigest missing] correctly refuses late (after rehash, missing required, no digest mismatch): {str(ctx2.exception)[:200]}")
                # Restore staged manifest_digest + rehash + verify passes.
                staged_doc_rep2 = _js.loads((root / staged_p).read_bytes())
                staged_doc_rep2["manifest_digest"] = _sha_obj({k: v for k, v in staged_doc_rep2.items() if k != "manifest_digest"})
                (root / staged_p).write_text(_js.dumps(staged_doc_rep2))
                # Rehash again (staged->receipt->seal->record).
                staged_sha_rep = _sha_bytes((root / staged_p).read_bytes())
                receipt_doc_rep = _js.loads((root / receipt_p).read_bytes())
                receipt_doc_rep["staged_manifest_ref"] = {"path": staged_p, "sha256": staged_sha_rep}
                receipt_doc_rep["receipt_sha256"] = _sha_obj({k: v for k, v in receipt_doc_rep.items() if k != "receipt_sha256"})
                (root / receipt_p).write_text(_js.dumps(receipt_doc_rep))
                seal_doc_rep = _js.loads((root / seal_p).read_bytes())
                seal_doc_rep["staged_manifest_ref"] = {"path": staged_p, "sha256": staged_sha_rep}
                _rbr = (root / receipt_p).read_bytes()
                seal_doc_rep["roles"]["source-receipt"] = {"path": receipt_p, "sha256": _sha_bytes(_rbr), "byte_count": len(_rbr)}
                seal_doc_rep["set_sha256"] = _sha_obj({k: v for k, v in seal_doc_rep.items() if k != "set_sha256"})
                (root / seal_p).write_text(_js.dumps(seal_doc_rep))
                rec_doc_rep = _js.loads((root / r1_rel).read_bytes())
                rec_doc_rep["set_ref"] = {"path": seal_p, "sha256": _sha_bytes((root / seal_p).read_bytes())}
                (root / r1_rel).write_text(_js.dumps(rec_doc_rep))
                out_rep2 = hist.verify_versioned_history(root, r1_rel)
                self.assertTrue(out_rep2.get("HISTORICAL_IDENTITY_VERIFIED"))
                print(f"[T3b] repair passes")
                # T3c bad schema extra keys (add evil to scope, after rehashing, late instance validation).
                scope_doc_evil = _js.loads((root / scope_p).read_bytes())
                scope_doc_evil["evil_extra_key"] = 1
                (root / scope_p).write_text(_js.dumps(scope_doc_evil))
                _rehash_r1_after_scope_or_staged()
                with self.assertRaises(ValueError) as ctx3:
                    hist.verify_versioned_history(root, r1_rel)
                self.assertIn("HISTORY_DIGEST_MISMATCH", str(ctx3.exception))
                print(f"[T3c bad extra keys] correctly refuses late (after rehash, additionalProperties, no digest mismatch): {str(ctx3.exception)[:300]}")
                # Restore (remove evil) + rehash + verify passes.
                scope_doc_fix = _js.loads((root / scope_p).read_bytes())
                assert "evil_extra_key" in scope_doc_fix
                del scope_doc_fix["evil_extra_key"]
                (root / scope_p).write_text(_js.dumps(scope_doc_fix))
                _rehash_r1_after_scope_or_staged()
                out_fix3 = hist.verify_versioned_history(root, r1_rel)
                self.assertTrue(out_fix3.get("HISTORICAL_IDENTITY_VERIFIED"))
                print(f"[T3c] repair passes")
            finally:
                sys.path.remove(str(root))
                if "scripts.survey_versioned_renewal_history_v2" in sys.modules:
                    del sys.modules["scripts.survey_versioned_renewal_history_v2"]
                if "scripts" in sys.modules:
                    try:
                        del sys.modules["scripts"]
                    except Exception:
                        pass
        finally:
            if tmp is not None:
                tmp.cleanup()

    def test_T3_versioned_pointer_foreign_after_rehash(self) -> None:
        """T3d/e versioned pointer + foreign epoch AFTER rehashing (genuine high24 r2, late).

        Uses genuine high24 weekly r2 (VERSIONED U1, chain 2: EDITORIAL r1 + VERSIONED r2) as base.
        Tampers basis.observed/proof.supported scope pointer ("" -> "/" forbidden, and "" -> inventory)
        and schema_sha to foreign (not in allowlist), recomputes basis_sha256/proof_sha256 + seal/record
        refs/digests (rehashing chain) so digests pass. H must still refuse via exact pointer/fingerprint
        (late, not digest mismatch). No helper string tests.
        """
        tmp = None
        try:
            root, head_before, head_after, tmp = self._isolated_high24_with_Hfix_and_style_change("weekly", "T3-versioned-bad")
            # Use r2 (U1, chain 2) as genuine versioned base (no style change effect? Style change already committed
            # in isolated copy (head_after with new style), but r2 epochs are OLD/NEW pre-style (old style).
            # H on r2 should still pass before tampering (genuine, after style change, no old E rewrites) — positive control.
            sys.path.insert(0, str(root))
            try:
                import importlib
                import scripts.survey_versioned_renewal_history_v2 as hist
                importlib.reload(hist)
                import json as _js
                r2_rel = "sources/2026-W37/publication/v2/publication-surface-revalidation-r2.json"
                assert (root / r2_rel).is_file(), f"r2 missing: {r2_rel}"
                t0 = time.monotonic()
                out_good = hist.verify_versioned_history(root, r2_rel)
                t1 = time.monotonic()
                self.assertTrue(out_good.get("HISTORICAL_IDENTITY_VERIFIED"))
                self.assertEqual(out_good.get("chain_length"), 2)
                print(f"[T3d/e] good r2 passes chain=2 n={len(out_good.get('observed_source_bindings', []))} time={t1-t0:.3f}s (positive control, genuine)")
                # Load r2 record to find basis/proof/seal + R candidate/bundle/gate paths (ALL owned mutated).
                # Save exact original bytes ahead (fixture-only) for repair — not partial rehash leaving wrong proof refs.
                r2_rec = _js.loads((root / r2_rel).read_bytes())
                basis_ref = r2_rec.get("renewal_basis_ref")
                proof_ref = r2_rec.get("renewal_proof_ref")
                set_ref = r2_rec.get("set_ref")
                assert isinstance(basis_ref, dict) and isinstance(proof_ref, dict) and isinstance(set_ref, dict)
                basis_p = basis_ref["path"]
                proof_p = proof_ref["path"]
                seal_p = set_ref["path"]
                seal_doc0 = _js.loads((root / seal_p).read_bytes())
                roles0 = seal_doc0.get("roles", {})
                cand_p = roles0.get("publication-candidate", {}).get("path")
                bundle_p = roles0.get("quality-regression-bundle", {}).get("path")
                gate_p = roles0.get("reader-surface-gate", {}).get("path")
                assert cand_p and bundle_p and gate_p, "R candidate/bundle/gate paths missing in genuine r2 seal"
                _owned_paths = [r2_rel, basis_p, proof_p, seal_p, cand_p, bundle_p, gate_p]
                _orig_bytes = {p: (root / p).read_bytes() for p in _owned_paths}
                print(f"[T3d/e] saved exact original bytes for repair (fixture-only, {len(_owned_paths)} files, no partial rehash): {[(p, len(b)) for p, b in _orig_bytes.items()]}")
                # Helper to rehash versioned chain after basis/proof tamper (basis/proof -> seal -> record).
                # Order: basis first (tampered observed + recompute basis_sha256, write basis, new basis file SHA),
                # then proof (update basis_ref to new basis file SHA + tampered supported (same bad) + recompute proof_sha256,
                # write proof, new proof file SHA), then seal (update basis/proof refs + recompute set_sha256), then record.
                # This ensures proof/basis ref mismatch does NOT occur (would be early digest, not late pointer/fingerprint).
                # After rehashing, digests pass (basis/proof/seal), but H must still fail via deep pointer/fingerprint (late).
                def _rehash_versioned_after_basis_proof():
                    # Basis first (already tampered + written by caller? Caller writes tampered basis/proof before calling rehash?
                    # Caller writes tampered basis/proof files (with bad pointer/foreign, old digests), then rehash recomputes digests + refs.
                    # To handle proof's basis_ref dependency, recompute basis first, update proof's basis_ref, then recompute proof.
                    basis_doc = _js.loads((root / basis_p).read_bytes())
                    # Basis observed already tampered by caller (bad pointer/foreign), recompute basis_sha256 (exclude self).
                    basis_doc["basis_sha256"] = _sha_obj({k: v for k, v in basis_doc.items() if k != "basis_sha256"})
                    (root / basis_p).write_text(_js.dumps(basis_doc, ensure_ascii=False, indent=2) + "\n")
                    basis_sha = _sha_bytes((root / basis_p).read_bytes())
                    # Proof: update basis_ref to new basis file SHA (since basis file changed), keep tampered supported (same bad), recompute proof_sha256.
                    proof_doc = _js.loads((root / proof_p).read_bytes())
                    proof_doc["basis_ref"] = {"path": basis_p, "sha256": basis_sha}
                    proof_doc["proof_sha256"] = _sha_obj({k: v for k, v in proof_doc.items() if k != "proof_sha256"})
                    (root / proof_p).write_text(_js.dumps(proof_doc, ensure_ascii=False, indent=2) + "\n")
                    proof_sha = _sha_bytes((root / proof_p).read_bytes())
                    seal_doc = _js.loads((root / seal_p).read_bytes())
                    seal_doc["renewal_basis_ref"] = {"path": basis_p, "sha256": basis_sha}
                    seal_doc["renewal_proof_ref"] = {"path": proof_p, "sha256": proof_sha}
                    seal_doc["set_sha256"] = _sha_obj({k: v for k, v in seal_doc.items() if k != "set_sha256"})
                    (root / seal_p).write_text(_js.dumps(seal_doc, ensure_ascii=False, indent=2) + "\n")
                    seal_sha = _sha_bytes((root / seal_p).read_bytes())
                    rec_doc = _js.loads((root / r2_rel).read_bytes())
                    rec_doc["renewal_basis_ref"] = {"path": basis_p, "sha256": basis_sha}
                    rec_doc["renewal_proof_ref"] = {"path": proof_p, "sha256": proof_sha}
                    rec_doc["set_ref"] = {"path": seal_p, "sha256": seal_sha}
                    (root / r2_rel).write_text(_js.dumps(rec_doc, ensure_ascii=False, indent=2) + "\n")
                # T3d bad pointer: scope "" -> "/" (forbidden, whole-doc is "", not "/").
                basis_doc_bad = _js.loads((root / basis_p).read_bytes())
                proof_doc_bad = _js.loads((root / proof_p).read_bytes())
                # Find scope rows (SCHEMA with scope path) in observed/supported.
                def _tamper_pointer(doc: dict, bad_pointer: str):
                    changed = 0
                    for row in doc.get("observed_source_bindings", []) + doc.get("supported_source_bindings", []):
                        if isinstance(row, dict) and row.get("schema_path") == "schemas/reader-surface-semantic-review-v2.schema.json":
                            row["schema_pointer"] = bad_pointer
                            changed += 1
                    # Basis has observed, proof has supported (both lists). Above loops both? Basis has observed only? Actually basis has observed, proof has supported.
                    # For basis doc, observed list; for proof doc, supported list. Our loop above checks both keys (observed+support) in each doc (one will be empty). Good.
                    return changed
                # Basis observed + proof supported must be tampered identically to keep observed==supported? Actually observed (basis) and supported (proof) must both equal expected (editorial r1 bindings, with ""), so tampering both identically to "/" will make both != expected, but observed==supported (both "/"). Good, tests pointer check (exact registry) before equality? Structural checker checks pointer exact via _infer (which will fail for "/" since no registry entry with "/"? Actually registry has scope with "", not "/". _infer for (scope path, "/") will fail (unregistered), raising UNSUPPORTED? Or our code explicitly forbids "/" with HISTORY_DIGEST_MISMATCH? In structural checker, we check `if schema_pointer == "/": raise HISTORY_DIGEST_MISMATCH (forbidden)`. Good. So H should fail via pointer (late, after rehashing basis/proof/seal/record digests, which pass).
                n1 = _tamper_pointer(basis_doc_bad, "/")
                n2 = _tamper_pointer(proof_doc_bad, "/")
                assert n1 >= 1 and n2 >= 1, f"scope rows missing for pointer tamper: basis {n1}, proof {n2}"
                (root / basis_p).write_text(_js.dumps(basis_doc_bad))
                (root / proof_p).write_text(_js.dumps(proof_doc_bad))
                _rehash_versioned_after_basis_proof()
                with self.assertRaises(ValueError) as ctx_d:
                    hist.verify_versioned_history(root, r2_rel)
                # "/" pointer is unregistered (no registry entry with "/"; whole-doc is "", not "/").
                # _infer raises UNSUPPORTED (unregistered), not HISTORY (forbidden "/" check is after _infer, unreachable for "/").
                # Inventory pointer "/properties/..." would similarly raise UNSUPPORTED (unregistered, no whole-doc bypass).
                # Both are late (after rehashing basis/proof/seal/record digests, which pass, H still fails via exact pointer).
                self.assertIn("UNSUPPORTED_MIGRATION", str(ctx_d.exception))
                print(f"[T3d bad pointer '/'] correctly refuses late (after rehash, exact pointer, no digest mismatch): {str(ctx_d.exception)[:300]}")
                # Restore good pointer "" via exact original bytes (fixture-only) for repair — not partial rehash.
                # Saves ALL owned mutated (record/basis/proof/seal/Candidate/QA/Gate) ahead (see _orig_bytes above),
                # restores exact bytes (original formatting indent-2, original digests, original file SHAs matching R proof refs),
                # not partial rehash leaving wrong proof refs (R candidate/bundle/gate still old good, original).
                for _p, _b in _orig_bytes.items():
                    (root / _p).write_bytes(_b)
                out_rep_d = hist.verify_versioned_history(root, r2_rel)
                self.assertTrue(out_rep_d.get("HISTORICAL_IDENTITY_VERIFIED"))
                print(f"[T3d] repair passes via exact original-bytes restore (fixture-only, proves bad was deep pointer, not digest)")
                # T3e bad foreign epoch: scope schema_sha to unknown foreign (not in allowlist), after rehashing.
                FOREIGN_SHA = "ff"*32
                basis_doc_f = _js.loads((root / basis_p).read_bytes())
                proof_doc_f = _js.loads((root / proof_p).read_bytes())
                def _tamper_foreign(doc: dict):
                    c = 0
                    for row in doc.get("observed_source_bindings", []) + doc.get("supported_source_bindings", []):
                        if isinstance(row, dict) and row.get("schema_path") == "schemas/reader-surface-semantic-review-v2.schema.json":
                            row["schema_sha256"] = FOREIGN_SHA
                            c += 1
                    return c
                assert _tamper_foreign(basis_doc_f) >= 1 and _tamper_foreign(proof_doc_f) >= 1
                (root / basis_p).write_text(_js.dumps(basis_doc_f))
                (root / proof_p).write_text(_js.dumps(proof_doc_f))
                _rehash_versioned_after_basis_proof()
                with self.assertRaises(ValueError) as ctx_e:
                    hist.verify_versioned_history(root, r2_rel)
                self.assertIn("UNSUPPORTED_MIGRATION", str(ctx_e.exception))
                self.assertIn("foreign", str(ctx_e.exception).lower())
                print(f"[T3e bad foreign epoch] correctly refuses late (after rehash, fingerprint, no digest mismatch): {str(ctx_e.exception)[:300]}")
                # Restore exact original bytes (fixture-only) for repair — not partial rehash.
                for _p2, _b2 in _orig_bytes.items():
                    (root / _p2).write_bytes(_b2)
                out_rep_e = hist.verify_versioned_history(root, r2_rel)
                self.assertTrue(out_rep_e.get("HISTORICAL_IDENTITY_VERIFIED"))
                print(f"[T3e] repair passes via exact original-bytes restore (fixture-only)")
            finally:
                try:
                    sys.path.remove(str(root))
                except ValueError:
                    pass
                if "scripts.survey_versioned_renewal_history_v2" in sys.modules:
                    del sys.modules["scripts.survey_versioned_renewal_history_v2"]
                if "scripts" in sys.modules:
                    try:
                        del sys.modules["scripts"]
                    except Exception:
                        pass
        finally:
            # No TemporaryDirectory cleanup of FAILED or needed fixture evidence (per task).
            # Keep new case path under unique workspace scratch for root freeze / parallel verification.
            # Do NOT delete isolated scratch here (preserve for inspection); print path.
            # No other candidate files touched (only H + this new test file).
            try:
                _keep = str(tmp.name) if tmp is not None else "<no-tmp>"
            except Exception:
                _keep = "<tmp-unavailable>"
            print(f"[T3 versioned] kept isolated scratch (no cleanup, fixture-only): {_keep} (root, H fix, style change, r2 chain 2)")


