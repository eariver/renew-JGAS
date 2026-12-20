#!/usr/bin/env python3
"""Reader F4 isolated fixture oracles — C serialized renewal_source required (v6).

7 actual methods, no skips, no hardcoded foreign epoch repo:
- PASS: canonical no-field healthy, correct-C-own at own epoch, U-editorial
  stored-old + current-external healthy, U-after-C stored-ancestor + current-U healthy.
- REFUSE (F4, not drift): canonical+renewal context, C-delete-embedded+rehash
  without stored proof, wrong foreign/sibling proof even with equal bytes.
- Isolation: each case clones repo DB with history (--no-hardlinks, inert
  origin, no alternates) + untracked/ignored E independently (no .git-missing
  minimal archive), keeps original immutable (HEAD verified pre/post, no
  checkout in original), runs public validate_manuscript_manifest in a fresh
  child python with cwd/PYTHONPATH=fixture clone so modules load FROM fixture
  (not parent test source). Reader fixed 098a2c82 present at all used epochs.
- Fixtures: genuine weekly/longform integration snapshots (previous G1/G2
  lineage, real C build fixed TL2026 recipe, synthetic reviews labelled not
  genuine, no stub HIGH/S/mocked validators/fake epochs). Epochs derived from
  recorded basis current_tool_epoch (no checkout of original):
  U1 G1, C1 G2, U3 G4 (weekly). Canonical uses U1 epoch. Mutations only NEW
  owned clones/unique owned files with exact repair (original SHA unchanged).
- Env overrides (metadata/env-specified, no foreign default):
  READER_F4_WEEKLY_SRC, READER_F4_LONGFORM_SRC (defaults to weekly/longform
  integration fixtures, never foreign). READER_F4_SCRATCH_PARENT optional.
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


READER_FIXED_SHA = "098a2c8222f15f693c524139f2678be008a7ec9fafca275fc831ede9aa13bf1c"

WEEKLY_REL = ".rephase-1-editorial-runtime/versioned-renewal-weekly-20261025T052132Z/renewal-weekly"
LONGFORM_REL = ".rephase-1-editorial-runtime/versioned-renewal-longform-20261025T060000Z/renewal-longform"

# Weekly renewal rels (genuine fixtures, real C build, synthetic reviews).
CANONICAL_REL = "sources/2026-W37/publication/v2/reader-manuscript-v2.json"
EDITORIAL_MAN_REL = "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/publication/reader-manuscript-v2.json"
C_MAN_REL = "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/renewals/high-c1-weekly/reader-manuscript-v2.json"
C_PROOF_REL = "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/renewals/high-c1-weekly/renewal-source-proof.json"
C_BASIS_REL = "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/renewals/high-c1-weekly/renewal-basis.json"
U1_PROOF_REL = "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/renewals/high-u1-weekly/renewal-source-proof.json"
U1_BASIS_REL = "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/renewals/high-u1-weekly/renewal-basis.json"
U3_PROOF_REL = "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/renewals/high-u3-weekly/renewal-source-proof.json"
U3_BASIS_REL = "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/renewals/high-u3-weekly/renewal-basis.json"


def _reconstruct_root() -> Path:
    cur = Path(__file__).resolve()
    for parent in [cur.parent, *cur.parents]:
        if (parent / ".rephase-1-editorial-runtime").is_dir():
            return parent
    raise RuntimeError("cannot locate reconstruct root (.rephase-1-editorial-runtime missing)")


def _fixture_src(kind: str) -> Path:
    root = _reconstruct_root()
    if kind == "weekly":
        override = os.environ.get("READER_F4_WEEKLY_SRC", "")
        p = Path(override) if override else (root / WEEKLY_REL)
    else:
        override = os.environ.get("READER_F4_LONGFORM_SRC", "")
        p = Path(override) if override else (root / LONGFORM_REL)
    # Fail-closed: never allow foreign pre-fix epoch repo (would be tool drift).
    lowered = str(p).lower()
    if "high24" in lowered or "040000z" in lowered:
        raise RuntimeError(f"refusing foreign fixture src: {p}")
    if not p.is_dir() or not (p / ".git").is_dir():
        raise RuntimeError(f"fixture src missing or not a repo DB: {p}")
    return p


def _scratch_parent() -> Path:
    override = os.environ.get("READER_F4_SCRATCH_PARENT", "")
    if override:
        parent = Path(override)
    else:
        parent = _reconstruct_root() / ".rephase-1-editorial-runtime" / "reader-f4-v6-scratch"
    parent.mkdir(parents=True, exist_ok=True)
    return parent


def _sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _sha256_object(value) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _base_for_digest(payload: dict) -> dict:
    base_keys = ["schema_version", "issue_id", "research_profile", "publication_profile",
                 "status", "production_profile", "architecture", "architecture_approval",
                 "primary_source", "supporting_files", "architecture_coverage",
                 "reader_requirements", "authored_by", "recorded_at"]
    if "editorial_source" in payload:
        base_keys.append("editorial_source")
    if "renewal_source" in payload:
        base_keys.append("renewal_source")
    return {k: payload[k] for k in base_keys}


def _git_run(repo: Path, args: list[str], label: str) -> subprocess.CompletedProcess[str]:
    if os.environ.get("GIT_DIR") or os.environ.get("GIT_WORK_TREE") or os.environ.get("GIT_INDEX_FILE"):
        raise RuntimeError(f"refusing with inherited GIT_* for {label}")
    env = dict(os.environ)
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=30, env=env)


def _read_epoch(src: Path, basis_rel: str) -> str:
    data = json.loads((src / basis_rel).read_text(encoding="utf-8"))
    epoch = (((data.get("current_tool_epoch") or {}).get("repository_commit_sha")) or "")
    if not isinstance(epoch, str) or len(epoch) != 40 or any(c not in "0123456789abcdef" for c in epoch):
        raise RuntimeError(f"invalid epoch in {basis_rel}: {epoch!r}")
    return epoch


def _clone_at_epoch(src: Path, epoch: str) -> tuple[Path, Path]:
    """Clone src DB + untracked/ignored E to workspace-local scratch, checkout epoch in clone only."""
    if "high24" in str(src).lower():
        raise RuntimeError("refusing foreign src")
    pre_head = _git_run(src, ["rev-parse", "HEAD"], "src head pre").stdout.strip()
    parent = Path(tempfile.mkdtemp(prefix="reader-f4-", dir=str(_scratch_parent())))
    dst = parent / "clone"
    try:
        # Byte-independent clone, no hardlinks.
        proc = subprocess.run(["git", "clone", "--no-hardlinks", str(src), str(dst)],
                              capture_output=True, text=True, timeout=120,
                              env={**os.environ, "GIT_OPTIONAL_LOCKS": "0",
                                    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"})
        if proc.returncode != 0 or not (dst / ".git").is_dir():
            raise RuntimeError(f"clone failed: {proc.stderr[:500]}")
        _git_run(dst, ["remote", "set-url", "origin", "https://example.invalid/reader-f4-test.git"], "inert origin")
        _git_run(dst, ["config", "user.name", "rephase-fixture"], "cfg name")
        _git_run(dst, ["config", "user.email", "fixture@example.invalid"], "cfg email")
        _git_run(dst, ["config", "commit.gpgsign", "false"], "cfg sign")
        if (dst / ".git" / "objects" / "info" / "alternates").exists():
            raise RuntimeError("clone has alternates (not independent)")
        # Copy untracked + ignored E independently (excluding pycache/pyc), verify bytes.
        p1 = _git_run(src, ["status", "--porcelain=v1", "--untracked-files=all"], "src untracked")
        untracked = [l[3:].strip().strip('"') for l in p1.stdout.splitlines() if l.startswith("?? ")]
        p2 = _git_run(src, ["ls-files", "--others", "--ignored", "--exclude-standard"], "src ignored")
        ignored = [l.strip() for l in p2.stdout.splitlines() if l.strip()]
        for rel in sorted(set(untracked + ignored)):
            if "__pycache__" in Path(rel).parts or rel.endswith(".pyc"):
                continue
            s = src / rel
            d = dst / rel
            if s.is_file():
                d.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(s, d)
                if _sha_file(s) != _sha_file(d):
                    raise RuntimeError(f"E copy mismatch: {rel}")
        # Checkout epoch in clone only (original untouched).
        chk = _git_run(dst, ["checkout", epoch], "checkout epoch")
        if chk.returncode != 0:
            raise RuntimeError(f"checkout {epoch[:12]} failed: {chk.stderr[:500]}")
        head = _git_run(dst, ["rev-parse", "HEAD"], "dst head").stdout.strip()
        if head != epoch:
            raise RuntimeError(f"clone HEAD {head[:12]} != epoch {epoch[:12]}")
        # Reader fixed 098 must be present as recorded tools.
        reader_sha = _sha_file(dst / "scripts" / "survey_reader_publication_v2.py")
        if reader_sha != READER_FIXED_SHA:
            raise RuntimeError(f"Reader fixed 098 missing in clone (got {reader_sha[:12]})")
        # Original immutable: HEAD unchanged.
        post_head = _git_run(src, ["rev-parse", "HEAD"], "src head post").stdout.strip()
        if post_head != pre_head:
            raise RuntimeError("original src HEAD changed (must stay immutable)")
        return parent, dst
    except Exception:
        shutil.rmtree(parent, ignore_errors=True)
        raise


_CHILD_CODE = r"""
import sys, json, hashlib
from pathlib import Path
repo = Path.cwd()
man_rel = sys.argv[1]
proof_json = sys.argv[2] if len(sys.argv) > 2 else ""
man_path = repo / man_rel
proof_ref = json.loads(proof_json) if proof_json else None
# Fresh-root guard: modules must load FROM fixture clone, not parent test source.
try:
    from scripts import survey_reader_publication_v2 as reader
except Exception as exc:
    print(f"ERROR: import failed: {exc}")
    sys.exit(1)
try:
    rf = Path(getattr(reader, "__file__", "")).resolve()
    if not str(rf).startswith(str(repo.resolve())):
        print(f"ERROR: BASIS_CURRENT_TOOL_DRIFT loaded reader wrong root: {rf}")
        sys.exit(3)
except Exception as exc:
    print(f"ERROR: root guard failed: {exc}")
    sys.exit(3)
try:
    payload = reader.validate_manuscript_manifest(repo, man_path, renewal_source_proof_ref=proof_ref)
    print("PASS")
    sys.exit(0)
except ValueError as exc:
    print(f"REFUSE:{exc}")
    sys.exit(2)
except Exception as exc:
    print(f"ERROR:{type(exc).__name__}:{exc}")
    sys.exit(1)
"""


def _run_child(clone: Path, manuscript_rel: str, proof_ref: dict | None) -> tuple[int, str, str]:
    env = dict(os.environ)
    # Fresh import root: fixture first, no parent test source leakage.
    env["PYTHONPATH"] = str(clone)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(k, None)
    args = [sys.executable, "-c", _CHILD_CODE, manuscript_rel, json.dumps(proof_ref) if proof_ref else ""]
    proc = subprocess.run(args, cwd=str(clone), capture_output=True, text=True, timeout=300, env=env)
    return proc.returncode, (proc.stdout or "").strip(), (proc.stderr or "").strip()


def _proof_ref_for(clone: Path, rel: str) -> dict:
    return {"path": rel, "sha256": _sha_file(clone / rel)}


class TestReaderF4Isolated(unittest.TestCase):
    def test_f4_canonical_neither_without_proof_passes(self) -> None:
        src = _fixture_src("weekly")
        epoch = _read_epoch(src, U1_BASIS_REL)
        parent, clone = _clone_at_epoch(src, epoch)
        try:
            orig_sha = _sha_file(clone / CANONICAL_REL)
            rc, out, err = _run_child(clone, CANONICAL_REL, None)
            self.assertEqual(rc, 0, f"canonical healthy must PASS in child (rc={rc} out={out} err={err[:500]})")
            self.assertIn("PASS", out)
            self.assertNotIn("BASIS_CURRENT_TOOL_DRIFT", out + err)
            self.assertEqual(_sha_file(clone / CANONICAL_REL), orig_sha)
        finally:
            shutil.rmtree(parent, ignore_errors=True)

    def test_f4_canonical_neither_with_proof_refuses(self) -> None:
        src = _fixture_src("weekly")
        epoch = _read_epoch(src, U1_BASIS_REL)
        parent, clone = _clone_at_epoch(src, epoch)
        try:
            ref = _proof_ref_for(clone, U1_PROOF_REL)
            rc, out, err = _run_child(clone, CANONICAL_REL, ref)
            self.assertEqual(rc, 2, f"canonical+proof must REFUSE F4 (rc={rc} out={out} err={err[:500]})")
            self.assertIn("REVIEW_TARGET_MISMATCH", out)
            self.assertNotIn("BASIS_CURRENT_TOOL_DRIFT", out + err)
        finally:
            shutil.rmtree(parent, ignore_errors=True)

    def test_f4_correct_c_passes_at_own_epoch(self) -> None:
        src = _fixture_src("weekly")
        epoch = _read_epoch(src, C_BASIS_REL)
        parent, clone = _clone_at_epoch(src, epoch)
        try:
            c_payload = json.loads((clone / C_MAN_REL).read_text(encoding="utf-8"))
            emb = c_payload.get("renewal_source")
            self.assertIsInstance(emb, dict)
            ref = _proof_ref_for(clone, C_PROOF_REL)
            self.assertEqual(emb.get("path"), ref["path"])
            self.assertEqual(emb.get("sha256"), ref["sha256"])
            rc, out, err = _run_child(clone, C_MAN_REL, ref)
            self.assertEqual(rc, 0, f"C-own at own epoch must PASS (rc={rc} out={out} err={err[:500]})")
            self.assertIn("PASS", out)
            self.assertNotIn("BASIS_CURRENT_TOOL_DRIFT", out + err)
        finally:
            shutil.rmtree(parent, ignore_errors=True)

    def test_f4_neither_with_outer_proof_refuses(self) -> None:
        src = _fixture_src("weekly")
        epoch = _read_epoch(src, C_BASIS_REL)
        parent, clone = _clone_at_epoch(src, epoch)
        tmp_rel = "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/renewals/high-c1-weekly/reader-manuscript-f4-neither-tmp.json"
        tmp_path = clone / tmp_rel
        self.assertFalse(tmp_path.exists())
        c_path = clone / C_MAN_REL
        orig_sha = _sha_file(c_path)
        try:
            payload = json.loads(c_path.read_text(encoding="utf-8"))
            # C1 trio sanity: primary must equal new proof trio (else test is vacuous).
            proof = json.loads((clone / C_PROOF_REL).read_text(encoding="utf-8"))
            self.assertEqual(payload["primary_source"], proof["output_trio_refs"]["primary"])
            del payload["renewal_source"]
            payload["manifest_sha256"] = _sha256_object(_base_for_digest(payload))
            tmp_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
            ref = _proof_ref_for(clone, C_PROOF_REL)
            rc, out, err = _run_child(clone, tmp_rel, ref)
            self.assertEqual(rc, 2, f"C-delete-embedded must REFUSE F4 (rc={rc} out={out} err={err[:500]})")
            self.assertIn("REVIEW_TARGET_MISMATCH", out)
            self.assertNotIn("BASIS_CURRENT_TOOL_DRIFT", out + err)
        finally:
            if tmp_path.exists():
                tmp_path.unlink()
            shutil.rmtree(parent, ignore_errors=True)
        # Original immutable check via fresh src read (clone removed, src untouched verified in helper).

    def test_f4_wrong_embedded_sibling_refuses_even_equal_sha(self) -> None:
        src = _fixture_src("weekly")
        epoch = _read_epoch(src, U3_BASIS_REL)
        parent, clone = _clone_at_epoch(src, epoch)
        sib_rel = "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/renewals/high-c1-weekly/renewal-source-proof-f4-sibling-tmp.json"
        tmp_rel = "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/renewals/high-c1-weekly/reader-manuscript-f4-sibling-tmp.json"
        sib_path = clone / sib_rel
        tmp_path = clone / tmp_rel
        self.assertFalse(sib_path.exists())
        self.assertFalse(tmp_path.exists())
        try:
            proof_bytes = (clone / C_PROOF_REL).read_bytes()
            proof_sha = hashlib.sha256(proof_bytes).hexdigest()
            sib_path.write_bytes(proof_bytes)
            self.assertEqual(_sha_file(sib_path), proof_sha)
            c_payload = json.loads((clone / C_MAN_REL).read_text(encoding="utf-8"))
            c_payload["renewal_source"] = {"path": sib_rel, "sha256": proof_sha}
            c_payload["manifest_sha256"] = _sha256_object(_base_for_digest(c_payload))
            tmp_path.write_text(json.dumps(c_payload, indent=2) + "\n", encoding="utf-8")
            u3_ref = _proof_ref_for(clone, U3_PROOF_REL)
            u3_proof = json.loads((clone / U3_PROOF_REL).read_text(encoding="utf-8"))
            # Trio sanity: C primary must equal current U3 trio (U-after-C lineage context).
            self.assertEqual(c_payload["primary_source"], u3_proof["output_trio_refs"]["primary"])
            rc, out, err = _run_child(clone, tmp_rel, u3_ref)
            self.assertEqual(rc, 2, f"sibling equal-bytes must REFUSE (rc={rc} out={out} err={err[:500]})")
            self.assertNotIn("BASIS_CURRENT_TOOL_DRIFT", out + err)
            self.assertTrue(("lineage-reachable" in out) or ("REVIEW_TARGET_MISMATCH" in out) or ("stored prior" in out),
                            f"expected lineage refusal, got: {out[:500]}")
        finally:
            if tmp_path.exists():
                tmp_path.unlink()
            if sib_path.exists():
                sib_path.unlink()
            shutil.rmtree(parent, ignore_errors=True)

    def test_f4_u_editorial_unchanged_passes_at_own_epoch(self) -> None:
        src = _fixture_src("weekly")
        epoch = _read_epoch(src, U1_BASIS_REL)
        parent, clone = _clone_at_epoch(src, epoch)
        try:
            ed_payload = json.loads((clone / EDITORIAL_MAN_REL).read_text(encoding="utf-8"))
            self.assertIn("editorial_source", ed_payload)
            self.assertNotIn("renewal_source", ed_payload)
            ref = _proof_ref_for(clone, U1_PROOF_REL)
            rc, out, err = _run_child(clone, EDITORIAL_MAN_REL, ref)
            self.assertEqual(rc, 0, f"U-editorial stored-old + current-external must PASS (rc={rc} out={out} err={err[:500]})")
            self.assertIn("PASS", out)
            self.assertNotIn("BASIS_CURRENT_TOOL_DRIFT", out + err)
        finally:
            shutil.rmtree(parent, ignore_errors=True)

    def test_f4_u_after_c_ancestor_passes_current(self) -> None:
        src = _fixture_src("weekly")
        epoch = _read_epoch(src, U3_BASIS_REL)
        parent, clone = _clone_at_epoch(src, epoch)
        try:
            c_payload = json.loads((clone / C_MAN_REL).read_text(encoding="utf-8"))
            embedded = c_payload.get("renewal_source")
            self.assertIsInstance(embedded, dict)
            u3_ref = _proof_ref_for(clone, U3_PROOF_REL)
            self.assertNotEqual(embedded.get("path"), u3_ref["path"])
            u3_proof = json.loads((clone / U3_PROOF_REL).read_text(encoding="utf-8"))
            self.assertEqual(c_payload["primary_source"], u3_proof["output_trio_refs"]["primary"])
            rc, out, err = _run_child(clone, C_MAN_REL, u3_ref)
            self.assertEqual(rc, 0, f"U-after-C stored-ancestor + current-U must PASS (rc={rc} out={out} err={err[:500]})")
            self.assertIn("PASS", out)
            self.assertNotIn("BASIS_CURRENT_TOOL_DRIFT", out + err)
            self.assertEqual(c_payload.get("renewal_source"), embedded)
        finally:
            shutil.rmtree(parent, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
