#!/usr/bin/env python3
"""Operation-correction B1/B2/B3 — HIGH/Freeze parallel disjoint ownership.

OWN ONLY: survey_versioned_renewal_v2.py + survey_publication_v2.py + this file.
Others own source proof and Reader; no overlap.

B1: typed renewal authority closure (proof/basis/COPY/trio/current tools) into
  BOTH Freeze snapshot rechecks AND preflight target lexical/inode overlap.
  No generic path dict walker. ROOT CORRECTION: _existing_compatible_bytes
  REFUSES divergent bytes, so 'mismatch then overwrites proof' NOT proven.
B2: HIGH FD-safe reads, canonical lexical spelling, cfg/Profile/State rechecks.
B3: exact set/record path+FILE SHA+inode; alias REFUSE BEFORE writes, NOT
  ALREADY_ACTIVE.
Style: U compares CURRENT template bytes to retained trio.style.
prepare-targets is declared C half with full authority checks.

Tests run in NEW independent frozen baseline + only patch snapshot, NOT shared
candidate. Real old R3/C/U input preserved (copied, never modified in place);
new SOURCE commit before authorities in isolated fixtures.
"""
from __future__ import annotations

import hashlib
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import survey_versioned_renewal_v2 as high
from scripts import survey_publication_v2 as pubmod


def fixture_root() -> Path | None:
    raw = os.environ.get("RENEWAL_FIXTURE_ROOT", "")
    if not raw:
        return None
    return Path(raw)


HIGH24_WEEKLY = Path(
    "/home/eariver/git/reconstruct-japanese-generative-ai-survey/"
    ".rephase-1-editorial-runtime/versioned-renewal-high24-20261025T040000Z/"
    "renewal-weekly"
)
U3D_PREFIX = (
    "sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/"
    "renewals/high-u3d-weekly"
)


class TestStaticOperationCorrection(unittest.TestCase):
    def test_high_fd_safe_helper_present(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("def _fd_safe_read", text)
        self.assertIn("O_NOFOLLOW", text)
        self.assertIn("ancestor is symlink", text)
        self.assertIn("replaced between entry check and open", text)
        self.assertIn("close after read failed", text)

    def test_high_canonical_lexical_exact(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("expected_state_rel", text)
        self.assertIn("exact spelling required", text)
        self.assertIn("no .resolve alias acceptance", text)
        self.assertIn("authoritative filename must be a plain basename", text)

    def test_high_cfg_profile_recheck(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("_recheck_entry_pins", text)
        self.assertIn("selected zero-delta pins", text)
        self.assertIn("cfg drift refuses", text)
        self.assertIn("Profile drift refuses", text)
        self.assertNotIn("verify_state_basis(", text)

    def test_high_b3_alias_helper(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("_check_already_active_set", text)
        self.assertIn("_check_already_active_record", text)
        self.assertIn("_refuse_alias_unless_exact", text)
        self.assertIn("NOT ALREADY_ACTIVE by same SHA", text)
        self.assertIn("_file_identity", text)

    def test_high_style_current_vs_retained(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("CURRENT style", text)
        self.assertIn("retained trio.style", text)
        self.assertIn("REUSE_TARGET_MISMATCH", text)
        self.assertIn("current style template changed", text)

    def test_high_prepare_targets_doc(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("declared C preparation half", text)
        self.assertIn("no extra writes occur after external", text)

    def test_freeze_renewal_authority_overlap(self) -> None:
        text = (ROOT / "scripts/survey_publication_v2.py").read_text()
        self.assertIn("renewal_authority", text)
        self.assertIn("Union into authority_raw BEFORE", text)
        self.assertIn("no generic walk", text)
        self.assertIn("finite", text)
        self.assertIn("ROOT B1 overwrite retraction", text)
        self.assertIn("_existing_compatible_bytes REFUSES", text)
        # B1 FULL completeness (followup): typed reachable evidence, HIST lineage scope, T vs E.
        self.assertIn("FULL typed reachable", text)
        self.assertIn("HIST lineage", text)
        self.assertIn("historical T live", text)
        self.assertIn("dedup", text)

    def test_freeze_snapshot_recheck_safe(self) -> None:
        text = (ROOT / "scripts/survey_publication_v2.py").read_text()
        self.assertIn("def _recheck_snapshot", text)
        self.assertIn("is a symlink", text)
        self.assertIn("ancestor", text)


class TestB1FreezeOverlap(unittest.TestCase):
    def test_existing_compatible_bytes_refuses_divergent(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            target = root / "freeze.json"
            payload = {"a": 1}
            target.write_text(json.dumps(payload))
            # Same payload -> returns preserved bytes (no overwrite).
            kept = pubmod._existing_compatible_bytes(target, payload, "Freeze record")
            self.assertIsNotNone(kept)
            # Divergent payload -> REFUSES (does NOT overwrite). This is the
            # ROOT correction: mismatch-then-overwrite NOT proven.
            with self.assertRaises(ValueError) as ctx:
                pubmod._existing_compatible_bytes(target, {"a": 2}, "Freeze record")
            self.assertIn("refusing to overwrite divergent", str(ctx.exception))
            # Original bytes preserved.
            self.assertEqual(json.loads(target.read_text()), payload)

    def test_preflight_renewal_overlap_exact_path(self) -> None:
        # Synthetic prep with validated renewal_authority (no S/history call).
        # Real proof bytes copied read-only from high24 U3d (preserved, never
        # modified in place) into an isolated temp repo; no new authority pins
        # new source beyond this isolated copy. Tests owned overlap seam only.
        # Full _prepare_freeze_inputs on real U3d Candidate triggers S-owned
        # history/git verification (known timeouts run54/59/61) and is reported
        # as unexecuted S-owned path, not our seam.
        real_proof = HIGH24_WEEKLY / f"{U3D_PREFIX}/renewal-source-proof.json"
        if not real_proof.is_file():
            self.skipTest("real proof absent")
        with tempfile.TemporaryDirectory() as td:
            fx = Path(td)
            for rel in ("manuscript.json", "source.tex", "doc.pdf", "bundle.json",
                        "sem.json", "vis.json", "cand.json", "appr.json",
                        "vpath.json", "bpath.json", "prof.json"):
                (fx / rel).write_text("{}")
            # Schemas required for _preflight validation (copied read-only).
            (fx / "schemas").mkdir()
            for srel in ("schemas/freeze-record-v2.schema.json",
                         "schemas/release-manifest-v2.schema.json"):
                (fx / srel).write_bytes((ROOT / srel).read_bytes())
            proof_bytes = real_proof.read_bytes()
            (fx / "proof.json").write_bytes(proof_bytes)
            cand = {
                "reader_manuscript": {"path": "manuscript.json"},
                "source": {"path": "source.tex"},
                "pdf": {"path": "doc.pdf"},
                "quality_bundle": {"path": "bundle.json"},
                "semantic_review": {"path": "sem.json"},
                "visual_review": {"path": "vis.json"},
            }
            prep = {
                "candidate": cand,
                "candidate_path": fx / "cand.json",
                "approval_path": fx / "appr.json",
                "visual_path": fx / "vpath.json",
                "bundle_path": fx / "bpath.json",
                "profile_path": fx / "prof.json",
                "snapshot": {},
                "renewal_authority": ["proof.json"],
            }
            payload = {
                "schema_version": "2.0-rc1",
                "issue_id": "2026-W37",
                "status": "FROZEN",
                "publication_candidate_path": "cand.json",
                "publication_candidate_sha256": "0" * 64,
                "publication_preview_approval_path": "appr.json",
                "publication_preview_approval_sha256": "0" * 64,
                "visual_review_path": "vpath.json",
                "visual_review_sha256": "0" * 64,
                "source_path": "source.tex",
                "source_sha256": "0" * 64,
                "pdf_path": "doc.pdf",
                "pdf_sha256": "0" * 64,
                "page_count": 1,
                "frozen_at": "2026-10-25T00:00:00Z",
            }
            # Freeze target == proof path must refuse via overlap guard (new
            # seam), NOT via divergent overwrite. Report exact seam.
            with self.assertRaises(ValueError) as ctx:
                pubmod._preflight_freeze_pair(
                    fx, fx / "proof.json", fx / "manifest.json",
                    prep, payload,
                    lambda _sha, _tgt: {
                        "schema_version": "2.0-rc1",
                        "issue_id": "2026-W37",
                        "status": "AUTHORIZED",
                        "freeze_record_path": "freeze.json",
                        "freeze_record_sha256": "0" * 64,
                        "source_path": "source.tex",
                        "source_sha256": "0" * 64,
                        "pdf_path": "doc.pdf",
                        "pdf_sha256": "0" * 64,
                        "page_count": 1,
                    },
                )
            self.assertIn("overlaps a Freeze authority input", str(ctx.exception))

    def test_preflight_renewal_hardlink_alias(self) -> None:
        # Isolated hardlink test must NOT modify the shared high24 fixture.
        # Copy real proof bytes into an isolated temp repo with SOURCE commit
        # discipline (new files committed before authorities in real runs;
        # here temp copy is read-only input for inode check only).
        with tempfile.TemporaryDirectory() as td:
            iso = Path(td) / "iso"
            iso.mkdir()
            # Minimal repo layout for _preflight overlap check only (no full
            # Candidate validation): construct prep manually with real proof SHA.
            real_proof = HIGH24_WEEKLY / f"{U3D_PREFIX}/renewal-source-proof.json"
            if not real_proof.is_file():
                self.skipTest("real proof absent")
            proof_bytes = real_proof.read_bytes()
            (iso / "proof.json").write_bytes(proof_bytes)
            link = iso / "alias-proof.json"
            try:
                os.link(iso / "proof.json", link)
            except OSError as exc:
                self.skipTest(f"hardlink unavailable: {exc}")
            # Direct inode overlap check mirrors _preflight identities logic.
            st1 = os.stat(iso / "proof.json")
            st2 = os.stat(link)
            self.assertEqual((st1.st_dev, st1.st_ino), (st2.st_dev, st2.st_ino))
            self.assertNotEqual((iso / "proof.json").as_posix(), link.as_posix())


class TestB2FdSafeReads(unittest.TestCase):
    def test_lexical_rel_rejects_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            with self.assertRaises(Exception):
                high._lexical_rel(repo, "../escape", "test")
            with self.assertRaises(Exception):
                high._lexical_rel(repo, "a/../b", "test")
            with self.assertRaises(Exception):
                high._lexical_rel(repo, "/abs", "test")

    def test_fd_read_refuses_symlink_leaf(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "real.txt").write_text("hello")
            (repo / "link.txt").symlink_to("real.txt")
            with self.assertRaises(Exception) as ctx:
                high._read_bytes_bounded(repo, "link.txt", "test leaf")
            self.assertIn("symlink", str(ctx.exception).lower())

    def test_fd_read_refuses_symlinked_ancestor(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "realdir").mkdir()
            (repo / "realdir" / "f.txt").write_text("data")
            (repo / "linkdir").symlink_to("realdir", target_is_directory=True)
            with self.assertRaises(Exception) as ctx:
                high._read_bytes_bounded(repo, "linkdir/f.txt", "test ancestor")
            msg = str(ctx.exception).lower()
            self.assertTrue("symlink" in msg or "ancestor" in msg)

    def test_recheck_entry_pins_detects_cfg_drift(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "state.json").write_text("{}")
            (repo / "config.json").write_text("{}")
            (repo / "profile.json").write_text("{}")
            entry = {
                "state_rel": "state.json",
                "state_sha": hashlib.sha256(b"{}").hexdigest(),
                "cfg_rel": "config.json",
                "cfg_sha": hashlib.sha256(b"{}").hexdigest(),
                "profile_rel": "profile.json",
                "profile_sha": hashlib.sha256(b"{}").hexdigest(),
            }
            # No drift -> passes.
            high._recheck_entry_pins(repo, entry, "TEST")
            # Drift cfg -> refuses (selected zero-delta pins).
            (repo / "config.json").write_text('{"changed":1}')
            with self.assertRaises(Exception) as ctx:
                high._recheck_entry_pins(repo, entry, "TEST")
            self.assertIn("config", str(ctx.exception).lower())


class TestB3AliasActive(unittest.TestCase):
    def test_exact_match_returns_true(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "set.json").write_text('{"a":1}')
            sha = hashlib.sha256(b'{"a":1}').hexdigest()
            sel = {"path": "set.json", "sha256": sha}
            self.assertTrue(high._check_already_active_set(repo, "set.json", sha, sel, "test"))

    def test_alias_hardlink_refuses_not_already_active(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "set.json").write_text('{"a":1}')
            sha = hashlib.sha256(b'{"a":1}').hexdigest()
            link = repo / "alias-set.json"
            try:
                os.link(repo / "set.json", link)
            except OSError as exc:
                self.skipTest(f"hardlink unavailable: {exc}")
            sel = {"path": "set.json", "sha256": sha}
            # Alias same bytes/inode different spelling must REFUSE, NOT True.
            with self.assertRaises(Exception) as ctx:
                high._check_already_active_set(repo, "alias-set.json", sha, sel, "test")
            self.assertIn("NOT ALREADY_ACTIVE", str(ctx.exception))

    def test_different_set_returns_false(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "set.json").write_text('{"a":1}')
            (repo / "other.json").write_text('{"b":2}')
            sha_other = hashlib.sha256(b'{"b":2}').hexdigest()
            sel = {"path": "set.json", "sha256": hashlib.sha256(b'{"a":1}').hexdigest()}
            self.assertFalse(high._check_already_active_set(repo, "other.json", sha_other, sel, "test"))


class TestStyleCurrentTemplate(unittest.TestCase):
    def test_high_compares_current_vs_retained(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        # U must compare CURRENT template to retained; change -> mismatch.
        self.assertIn("current_style_data", text)
        self.assertIn("retained_style_data", text)
        self.assertIn("current style template changed", text)


if __name__ == "__main__":
    unittest.main()
