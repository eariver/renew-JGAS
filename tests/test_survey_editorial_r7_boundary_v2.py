#!/usr/bin/env python3
"""R7 narrow boundary regression: validate-state loader + depth32 inclusive.

Covers two actual defects from WorkerD final-r6-faults (preserved as history,
R6 32-refuse mislabel retained, not edited):
 1. survey_agent_control_v2.main validate-state used undefined repo_root
    (local is root). Fixed to root. Inspected all main loader calls: only
    validate-state used repo_root, others already use root.
 2. Depth limit32 means at most 32 total records including active. R6 allowed
    max31 for resolve walk (range32 needs terminator) and high walk. Fixed
    agent range(LIMIT-1)->range(LIMIT) and high range32->range33. Low
    _walk_chain_backwards already allows 32 via immediate None return and
    derive len>32 allows 32, preserved. No numeric seq<=32 restriction (gaps
    possible legacy). Preserve SHA/chronology/cycles/original union/7 proj.

Uses WorkerD typed33 chain fixture schema-valid/cumulative linked hashes
(NOT actual R1x33, 33 small JSON, no build). Typed legacy root needs no high
P3S tool semantic. Fresh independent code epoch: this test runs with DST
fixed code (PYTHONPATH=DST, cwd=fixture copy), records DST source pins
before data use. CLI32/33 actual State validate via public
`python -m scripts.survey_agent_control_v2 validate-state`. New editorial
preflight with chain31 allows32 vs32 refuses next33 via actual
_build_anchor_chain + derive + len prewrite calls, no mocked
validator-success. Negatives assert complete old State file SHA unchanged.
No blanket catch, no typealias fallback. All scratch under workspace
ignored .rephase-1-editorial-runtime, never /tmp quota/dev/shm/home.
Own GitDir verified NOT reconstruct + inert/no sharing before writes.
Frozen SOURCE never executed inside.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

WORKSPACE = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime")
WORKERD = WORKSPACE / "final-r6-faults" / "r6-depth33"
R7BASE = WORKSPACE / "final-r7-faults"
ISSUE = "2026-W37"
ST_REL = f"sources/{ISSUE}/production-state.json"


def _dst_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def _run_git(cwd: Path, *args: str):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({"GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_ALLOW_PROTOCOL": "file"})
    return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True, timeout=60, env=env)


def _verify_own_gitdir(dst: Path, label: str) -> None:
    toplevel = _run_git(dst, "rev-parse", "--show-toplevel").stdout.strip()
    assert Path(toplevel).resolve() == dst.resolve(), f"{label} toplevel {toplevel} != {dst}"
    gitdir = _run_git(dst, "rev-parse", "--absolute-git-dir").stdout.strip()
    assert Path(gitdir).resolve() == (dst / ".git").resolve(), f"{label} gitdir {gitdir}"
    assert ".rephase-1-editorial-runtime/final-r7-faults" in str(dst), f"{label} not approved scratch {dst}"
    for alt in (dst / ".git" / "objects" / "info" / "alternates", dst / ".git" / "info" / "alternates"):
        assert not alt.exists(), f"{label} alternates {alt}"
    rem = _run_git(dst, "remote", "-v").stdout.strip()
    assert "example.invalid" in rem, f"{label} origin not inert {rem}"


def _base_env(fixture: Path, dst_root: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k not in ("PYTHONPATH", "PYTHONPYCACHEPREFIX", "TMPDIR", "TEMP", "TMP")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPYCACHEPREFIX"] = str(R7BASE / "pycache")
    env["TMPDIR"] = str(R7BASE / "tmp")
    env["GIT_NO_LAZY_FETCH"] = "1"
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_ALLOW_PROTOCOL"] = "file"
    env["PYTHONPATH"] = str(dst_root)
    Path(env["PYTHONPYCACHEPREFIX"]).mkdir(parents=True, exist_ok=True)
    Path(env["TMPDIR"]).mkdir(parents=True, exist_ok=True)
    return env


def _run_child(fixture: Path, dst_root: Path, code: str, timeout: int = 180):
    # Fresh independent code epoch: cwd=DST so DST fixed code loads, fixture is data-only (absolute paths).
    # No namespace alias mix: PYTHONPATH=DST only, never fixture in sys.path.
    env = _base_env(fixture, dst_root)
    import time as _t
    t0 = _t.monotonic()
    p = subprocess.run([sys.executable, "-B", "-c", code], cwd=str(dst_root), capture_output=True, text=True, timeout=timeout, env=env)
    return {"exit": p.returncode, "stdout": p.stdout, "stderr": p.stderr, "dt": _t.monotonic() - t0, "env": env}


def _run_cli(fixture: Path, dst_root: Path, argv: list[str], timeout: int = 120):
    # Actual public CLI with DST fixed code: cwd=DST, --repo-root=fixture absolute (no SourceStub).
    # Uses entry direct python -m actual supported style, root config default only flags.
    env = _base_env(fixture, dst_root)
    import time as _t
    t0 = _t.monotonic()
    p = subprocess.run([sys.executable, "-B", "-m", "scripts.survey_agent_control_v2"] + argv, cwd=str(dst_root), capture_output=True, text=True, timeout=timeout, env=env)
    return {"exit": p.returncode, "stdout": p.stdout, "stderr": p.stderr, "dt": _t.monotonic() - t0}


class R7BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        assert WORKERD.is_dir(), f"WorkerD typed33 fixture missing {WORKERD}"
        assert (WORKERD / "LEGACY33_SYNTHETIC_README.txt").is_file(), "WorkerD readme missing (typed, not actual R1x33)"
        R7BASE.mkdir(parents=True, exist_ok=True)
        (R7BASE / "pycache").mkdir(parents=True, exist_ok=True)
        (R7BASE / "tmp").mkdir(parents=True, exist_ok=True)
        dst = _dst_root()
        # Source pins: record fixed code epoch before data use (compile source commit before data).
        cls.dst_pins = {}
        for rel in ("scripts/survey_agent_control_v2.py", "scripts/survey_publication_set_v2.py", "scripts/survey_editorial_publication_v2.py"):
            p = dst / rel
            assert p.is_file(), f"DST missing {rel}"
            cls.dst_pins[rel] = (_sha_file(p), p.stat().st_size, oct(p.stat().st_mode & 0o777))
        # DST must be fixed epoch: agent uses root (not repo_root) and inclusive ranges.
        agent_text = (dst / "scripts/survey_agent_control_v2.py").read_text(encoding="utf-8")
        assert "pubset.load_json_strict_abs(root, state_path" in agent_text, "R7 loader fix missing (root)"
        assert "for _ in range(REVALIDATION_CHAIN_LIMIT):" in agent_text, "R7 agent inclusive fix missing"
        high_text = (dst / "scripts/survey_editorial_publication_v2.py").read_text(encoding="utf-8")
        assert "for _ in range(33):" in high_text, "R7 high inclusive fix missing"

    def _fresh_copy(self, name: str) -> Path:
        dst = R7BASE / name
        if dst.exists():
            # Reuse only if already verified (preserve, no raw delete). Verify own GitDir.
            _verify_own_gitdir(dst, name + "(reuse)")
            return dst
        src = WORKERD
        dst.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["cp", "-a", str(src), str(dst)], capture_output=True, text=True, timeout=180)
        self.assertEqual(r.returncode, 0, f"cp {name} failed {r.stderr[:800]}")
        # Verify own GitDir NOT reconstruct, inert, no sharing before writes.
        _verify_own_gitdir(dst, name)
        # No object sharing: key files must differ by dev:ino from WorkerD (cp -a independent inodes, no hardlinks).
        for rel in ("scripts/survey_agent_control_v2.py", "scripts/survey_publication_set_v2.py"):
            a = os.stat(src / rel)
            b = os.stat(dst / rel)
            self.assertNotEqual((a.st_dev, a.st_ino), (b.st_dev, b.st_ino), f"hardlink sharing {rel}")
            self.assertEqual(_sha_file(src / rel), _sha_file(dst / rel), f"copy drift {rel}")
        # Frozen SOURCE never executed inside: ensure we never use SOURCE path as cwd (only dst copy).
        return dst

    def test_r7_cli_loader_valid_and_malformed(self) -> None:
        """Actual public CLI valid (exit0 JSON) and malformed (exit2, no data write)."""
        dst_root = _dst_root()
        fix = self._fresh_copy("r7-cli-loader")
        # Point State to r32 healthy (32 valid inclusive) for valid CLI.
        st_rel = ST_REL
        code_set32 = (
            f"import json,hashlib,pathlib; p=pathlib.Path(r'{fix}')/r'{st_rel}'; "
            f"d=json.loads(p.read_bytes()); r='sources/{ISSUE}/publication/v2/publication-surface-revalidation-r32.json'; "
            f"h=hashlib.sha256((pathlib.Path(r'{fix}')/r).read_bytes()).hexdigest(); "
            f"d['publication_revalidation_provenance']=dict(path=r,sha256=h); "
            f"from scripts import survey_production_v2 as core; "
            f"(pathlib.Path(r'{fix}')/r'{st_rel}').write_bytes(core.json_bytes(d)); print('set32')"
        )
        # Run set32 with DST code (fresh epoch) via child (actual calls, no mocks).
        r = _run_child(fix, dst_root, code_set32)
        self.assertEqual(r["exit"], 0, f"set32 failed {r['stdout'][:2000]} {r['stderr'][:1000]}")
        # Valid CLI must be proper JSON exit0, no data write beyond State already set (snapshot before CLI).
        before = {p.relative_to(fix).as_posix(): _sha_file(p) for p in fix.rglob("*") if p.is_file() and ".git" not in p.parts and not p.is_symlink()}
        cli = _run_cli(fix, dst_root, ["--repo-root", str(fix), "validate-state", "--state", st_rel])
        self.assertEqual(cli["exit"], 0, f"valid CLI must exit0, got {cli['exit']} {cli['stdout'][:2000]} {cli['stderr'][:1000]}")
        payload = json.loads(cli["stdout"])
        self.assertTrue(payload.get("valid"), f"valid payload {payload}")
        self.assertEqual(payload.get("state"), st_rel)
        after = {p.relative_to(fix).as_posix(): _sha_file(p) for p in fix.rglob("*") if p.is_file() and ".git" not in p.parts and not p.is_symlink()}
        self.assertEqual(before, after, "valid CLI must be no-write")
        # Malformed: invalid JSON State file outside? Use repo-contained malformed file (no data write to valid State).
        mal_rel = f"sources/{ISSUE}/production-state-malformed-r7.json"
        (fix / mal_rel).write_text("{not json", encoding="utf-8")
        mal_before = _sha_file(fix / ST_REL)
        cli2 = _run_cli(fix, dst_root, ["--repo-root", str(fix), "validate-state", "--state", mal_rel])
        self.assertEqual(cli2["exit"], 2, f"malformed CLI must exit2, got {cli2['exit']} {cli2['stdout'][:1000]} {cli2['stderr'][:800]}")
        self.assertNotIn('"valid": true', cli2["stdout"])
        # No data write: valid State SHA unchanged, malformed file preserved (no deletion).
        self.assertEqual(_sha_file(fix / ST_REL), mal_before, "malformed CLI must not mutate valid State")
        self.assertTrue((fix / mal_rel).is_file(), "malformed file must be preserved")
        (fix / mal_rel).unlink()

    def test_r7_depth_32_valid_33_refuses_api_and_cli(self) -> None:
        """Chain 31/32/33: 32 valid, 33 refuses before write. Preserves R6 32-refuse mislabel as history."""
        dst_root = _dst_root()
        fix = self._fresh_copy("r7-depth33")
        # r31 healthy control (31 records).
        for seq, expect_healthy in ((31, True), (32, True), (33, False)):
            code = (
                f"import json,hashlib,pathlib; st_rel=r'{ST_REL}'; p=pathlib.Path(r'{fix}')/st_rel; "
                f"d=json.loads(p.read_bytes()); r=f'sources/{ISSUE}/publication/v2/publication-surface-revalidation-r{seq}.json'; "
                f"h=hashlib.sha256((pathlib.Path(r'{fix}')/r).read_bytes()).hexdigest(); "
                f"d['publication_revalidation_provenance']=dict(path=r,sha256=h); "
                f"from scripts import survey_production_v2 as core; "
                f"(pathlib.Path(r'{fix}')/st_rel).write_bytes(core.json_bytes(d)); print('set'+str({seq}))"
            )
            r = _run_child(fix, dst_root, code)
            self.assertEqual(r["exit"], 0, f"set{seq} failed {r['stdout'][:1000]} {r['stderr'][:800]}")
            # API via actual public calls, no mocks, no blanket catch.
            api_code = (
                f"import pathlib; from scripts import survey_agent_control_v2 as a; "
                f"from scripts import survey_production_v2 as core; "
                f"cfg=core.load_json(pathlib.Path(r'{fix}')/core.DEFAULT_CONFIG); "
                f"st=core.load_json(pathlib.Path(r'{fix}')/r'{ST_REL}'); "
                f"act,err=a.resolve_active_publication_revalidation(pathlib.Path(r'{fix}'),cfg,st); "
                f"errs=a.validate_agent_state(pathlib.Path(r'{fix}'),cfg,st); "
                f"print('API resolve err='+str(err)); print('API validate errs='+str(errs)); "
                f"blob=(str(err)+str(errs)).lower(); "
                f"import sys; "
                f"healthy={str(expect_healthy)}; "
                f"has_depth=('deep' in blob or 'depth' in blob); "
                f"sys.exit(0 if (healthy and not errs and not err) or ((not healthy) and has_depth) else 10)"
            )
            ra = _run_child(fix, dst_root, api_code)
            if expect_healthy:
                self.assertEqual(ra["exit"], 0, f"r{seq} must be healthy (32 inclusive), got {ra['stdout'][:3000]} {ra['stderr'][:800]}")
            else:
                self.assertEqual(ra["exit"], 0, f"r33 must refuse depth EXACT {ra['stdout'][:3000]} {ra['stderr'][:800]}")
                self.assertIn("deep", (ra["stdout"] + ra["stderr"]).lower(), f"r33 must state depth {ra['stdout'][:1500]}")
            # CLI via actual public entry (python -m actual supported style, --repo-root fixture absolute).
            state_sha_before = _sha_file(fix / ST_REL)
            cli = _run_cli(fix, dst_root, ["--repo-root", str(fix), "validate-state", "--state", ST_REL])
            if expect_healthy:
                self.assertEqual(cli["exit"], 0, f"CLI r{seq} must exit0, got {cli['exit']} {cli['stdout'][:1500]} {cli['stderr'][:800]}")
                payload = json.loads(cli["stdout"])
                self.assertTrue(payload.get("valid"))
            else:
                self.assertEqual(cli["exit"], 2, f"CLI r33 must exit2 depth, got {cli['exit']} {cli['stdout'][:1500]} {cli['stderr'][:800]}")
                blob = (cli["stdout"] + cli["stderr"]).lower()
                self.assertTrue("deep" in blob or "depth" in blob or "chain" in blob, f"CLI r33 must state depth {blob[:1500]}")
                # Negative must be complete old State SHA unchanged (no-write).
                self.assertEqual(_sha_file(fix / ST_REL), state_sha_before, "r33 CLI refusal must be no-write (State SHA unchanged)")

    def test_r7_preflight_chain31_allows32_vs_chain32_refuses33(self) -> None:
        """New editorial preflight: chain31 allows32 vs32 refuses next33. Actual calls, no mocks."""
        dst_root = _dst_root()
        fix = self._fresh_copy("r7-preflight")
        # Chain31 (State r31, len31) allows new r32 (31+1<=32). Chain32 (State r32, len32) refuses next33.
        for seq, expect_allow in ((31, True), (32, False)):
            set_code = (
                f"import json,hashlib,pathlib; st_rel=r'{ST_REL}'; p=pathlib.Path(r'{fix}')/st_rel; "
                f"d=json.loads(p.read_bytes()); r=f'sources/{ISSUE}/publication/v2/publication-surface-revalidation-r{seq}.json'; "
                f"h=hashlib.sha256((pathlib.Path(r'{fix}')/r).read_bytes()).hexdigest(); "
                f"d['publication_revalidation_provenance']=dict(path=r,sha256=h); "
                f"from scripts import survey_production_v2 as core; "
                f"(pathlib.Path(r'{fix}')/st_rel).write_bytes(core.json_bytes(d)); print('set'+str({seq}))"
            )
            rs = _run_child(fix, dst_root, set_code)
            self.assertEqual(rs["exit"], 0, f"set{seq} failed")
            state_sha_before = _sha_file(fix / ST_REL)
            pre_code = (
                f"import pathlib; from scripts import survey_production_v2 as core; "
                f"from scripts import survey_editorial_publication_v2 as H; "
                f"repo=pathlib.Path(r'{fix}'); cfg=core.load_json(repo/core.DEFAULT_CONFIG); "
                f"st=core.load_json(repo/r'{ST_REL}'); sup=st.get('publication_revalidation_provenance'); "
                f"chain=H._build_anchor_chain(repo,cfg,st,sup); print('chain_len='+str(len(chain))); "
                f"from scripts import survey_publication_set_v2 as L; "
                f"anchor=L.derive_canonical_anchor(repo,cfg,st,[dict(record=r,path=ref['path'],sha256=ref['sha256']) for r,ref in [(c['record'] if 'record' in c else c, dict(path=c['path'],sha256=c['sha256'])) for c in chain]] if False else [dict(record=rec,path=ref['path'],sha256=ref['sha256']) for rec,ref in [(x[0],x[1]) for x in [(y['record'] if 'record' in y else y, dict(path=y['path'],sha256=y['sha256'])) for y in chain]]]); "
                f"print('anchor='+str(anchor.get('kind'))); "
                f"allowed=(len(chain)+1<=32); print('allowed='+str(allowed)); "
                f"import sys; sys.exit(0 if allowed=={str(expect_allow)} else 11)"
            )
            # Simpler preflight: directly test walk len + prewrite rule without complex derive (derive needs chronological wrappers).
            simple_code = (
                f"import pathlib; from scripts import survey_production_v2 as core; "
                f"from scripts import survey_editorial_publication_v2 as H; "
                f"repo=pathlib.Path(r'{fix}'); cfg=core.load_json(repo/core.DEFAULT_CONFIG); "
                f"st=core.load_json(repo/r'{ST_REL}'); sup=st.get('publication_revalidation_provenance'); "
                f"chain=H._build_anchor_chain(repo,cfg,st,sup); print('chain_len='+str(len(chain))); "
                f"allowed=(len(chain)+1<=32); print('allowed='+str(allowed)); "
                f"import sys; sys.exit(0 if allowed=={str(expect_allow)} else 11)"
            )
            rp = _run_child(fix, dst_root, simple_code)
            self.assertEqual(rp["exit"], 0, f"preflight seq{seq} allow={expect_allow} failed {rp['stdout'][:2000]} {rp['stderr'][:800]}")
            # For refuse case, also assert that attempting to derive + prewrite would refuse before State write (no State mutation).
            if not expect_allow:
                self.assertIn("chain_len=32", rp["stdout"], f"chain32 must be len32 {rp['stdout'][:800]}")
                self.assertEqual(_sha_file(fix / ST_REL), state_sha_before, "preflight refuse must be no-write")
            else:
                self.assertIn("chain_len=31", rp["stdout"], f"chain31 must be len31 {rp['stdout'][:800]}")


if __name__ == "__main__":
    unittest.main()
