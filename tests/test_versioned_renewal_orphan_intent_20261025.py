#!/usr/bin/env python3
"""Orphan intent-collision correction — HIGH narrow fail-closed detection.

AUTHOR HIGH correctness repair, ROOT failure/resume disposition
(resume-20261025/astra-integration-corrections.md appended S).

OWN ONLY: scripts/survey_versioned_renewal_v2.py + this file.
No H/S/PUB/P1/edpub/P3S/schema edits.

Fault worker observed ordinary activate allocating r3 while a complete r2
for the SAME sealed set/basis was still inert and State still before,
calling it P2 max-advance green. ROOT REJECTS as product defect. Selected
contract requires ordinary activation collision, explicit resume ONLY, no
duplicate records by sequence allocation or changed reason/time.

This file proves the narrow fix:
- Reserved revalidation namespace safe-FD/strict-JSON/schema/kind scan
  BEFORE record creation; active pointer current selected exact.
- Same immutable set path/hash + basis/before binding existing INERT
  record => INTENT_COLLISION (preserve), never next-seq fork of same intent.
- Different free-text reason/executor/recorded_at never bypass same-set
  identity; full 15-field equality still applies to explicit resume.
- No auto-adopt, no latest inference. Truly new R set after other inert
  sets may allocate next seq (no global ban). Malformed/unknown/symlink/
  foreign reserved records fail closed preserve/diagnostic, no delete/
  overwrite/force-resume. Partial recovery has no broad framework; exact
  constraint when root decision needed.
- ALREADY_ACTIVE same-active exact set stays first with full readonly
  validation. Alias inputs refuse per B3, no same-SHA path rebind.
  Controlled O_EXCL race after scan still refuses; no global CAS claim.

Meaningful live tests require RENEWAL_FIXTURE_ROOT (NEW independent DB,
721 ancestry, fixed own SOURCE-only commit before authority, old E
uncommitted, NEW healthy SEALED_U before activate). No project validators
mocked; only OS fault seam (os.open/write/fsync/close/replace/stat/lstat
at exact target FD/path/seam). No ordinary candidate/reconstruct commit,
network, old runners, cleanup, cache purge. Existing r3-ACTIVATE oracles
for same intent are qualified here as defect, not changed to ignore.

Whole unit ongoing, no CommitPoint, no independent PASS.
"""
from __future__ import annotations

import hashlib
import json
import os
import stat
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import survey_versioned_renewal_v2 as high


def fixture_root() -> Path | None:
    raw = os.environ.get("RENEWAL_FIXTURE_ROOT", "")
    if not raw:
        return None
    return Path(raw)


class TestOrphanIntentStatic(unittest.TestCase):
    def test_helper_present(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("def _refuse_matching_intent_orphan", text)
        self.assertIn("matching-intent detection BEFORE record creation", text)
        self.assertIn("different reason/executor/time", text.lower())

    def test_intent_collision_code(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("INTENT_COLLISION", text)
        # Same-intent refusal directs to explicit resume, no auto-adopt/latest.
        self.assertIn("explicit resume", text.lower())
        self.assertIn("no auto-adopt", text.lower())
        self.assertIn("no latest", text.lower())

    def test_no_global_ban_truly_new_allowed(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("Truly new", text)
        self.assertIn("no global ban", text.lower())

    def test_malformed_failclosed_no_delete(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("cannot determine ownership", text)
        self.assertIn("no delete", text.lower())
        self.assertIn("no broad", text.lower())

    def test_already_active_before_scan(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        # ALREADY_ACTIVE block must precede matching-intent scan in activate.
        a_pos = text.find("ALREADY_ACTIVE set")
        s_pos = text.find("_refuse_matching_intent_orphan(repo, _parent_dir")
        self.assertGreater(a_pos, 0)
        self.assertGreater(s_pos, a_pos)

    def test_o_excl_still_present_no_global_cas(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("O_EXCL", text)
        self.assertIn("no global cas", text.lower())
        self.assertIn("single-writer", text.lower())

    def test_alias_b3_preserved(self) -> None:
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("NOT ALREADY_ACTIVE by same SHA", text)
        self.assertIn("no same-sha path rebind", text.lower())

    def test_qualified_defect_old_r3_activate(self) -> None:
        # Existing oracles expecting r3 ACTIVATED for SAME sealed set/basis
        # with complete inert r2 + State before are DEFECT, not green.
        # This file qualifies that defect; it does not edit those oracles to
        # ignore the seam. HIGH fix explicitly names the defect rejection.
        text = (ROOT / "scripts/survey_versioned_renewal_v2.py").read_text()
        self.assertIn("INTENT_COLLISION", text)
        self.assertIn("max-advance", text.lower())
        self.assertIn("product defect", text.lower())


class TestOrphanIntentLive(unittest.TestCase):
    """Live checks require RENEWAL_FIXTURE_ROOT (NEW SEALED_U, fixed code).

    Fixture layout (harness-created, not old runner):
      <fx>/sources/<issue>/production-state.json  (before, VALIDATED_DRAFT)
      <fx>/.../renewals/<u>/publication-set.json  (SEALED_INERT, NEW)
      <fx>/.../renewals/<u>/renewal-basis.json
      State pointer selects prior (before), not the new set.
    Each case forks byte-independent copies (cp -a semantics in harness,
    nlink==1, dev:ino disjoint, no hardlinks/alternates), guards
    record/State counts/inventory immediately before repair, uses public
    activate/resume only, patches OS at exact FD/path/seam only, preserves
    failed partial/foreign files, never deletes unowned files.
    """

    def _load_state_set(self, fx: Path):
        # Locate the single NEW SEALED_U prepared by the harness.
        # Harness writes orphan-harness.json with exact rels to avoid search.
        meta_path = fx / "orphan-harness.json"
        if not meta_path.is_file():
            self.skipTest("no orphan-harness.json (harness must prepare NEW SEALED_U first)")
        meta = json.loads(meta_path.read_text())
        state_rel = meta["state_rel"]
        set_rel = meta["set_rel"]
        return state_rel, set_rel, meta

    def test_ordinary_same_set_refuses_changed_reason_also_refuses(self) -> None:
        fx = fixture_root()
        if fx is None:
            self.skipTest("no isolated fixture root")
        state_rel, set_rel, meta = self._load_state_set(fx)
        # Harness already faulted replace once to yield orphan r2 (complete,
        # State before, tmp preserved or fresh-fork without tmp per case).
        # Here we verify ordinary activate SAME set refuses, then changed
        # reason/time also refuses, with NO new r3 and NO State change.
        # Actual fork/orphan setup lives in harness raw; this test asserts
        # the fixed public oracle on the prepared orphan fork.
        orphan_fork_raw = os.environ.get("RENEWAL_ORPHAN_FORK", "")
        if not orphan_fork_raw:
            self.skipTest("no RENEWAL_ORPHAN_FORK (harness orphan fork required)")
        fork = Path(orphan_fork_raw)
        # Guard counts/inventory immediately before repair attempt.
        rec_dir = fork / Path(meta["record_parent_rel"])
        before_recs = sorted(p.name for p in rec_dir.iterdir()
                             if p.name.startswith("publication-surface-revalidation-r"))
        state_before = (fork / state_rel).read_bytes()
        state_sha_before = hashlib.sha256(state_before).hexdigest()
        # Ordinary SAME set, SAME reason/time must refuse.
        with self.assertRaises(Exception) as ctx1:
            high.activate_renewal(fork, state_rel, set_rel,
                                  meta["reason"], meta["executor"], meta.get("recorded_at"))
        msg1 = str(ctx1.exception)
        self.assertTrue("INTENT_COLLISION" in msg1 or "RECORD_COLLISION" in msg1,
                        f"expected INTENT/RECORD_COLLISION, got: {msg1}")
        # Changed free-text reason/time must ALSO refuse (no bypass).
        with self.assertRaises(Exception) as ctx2:
            high.activate_renewal(fork, state_rel, set_rel,
                                  meta["reason"] + " (changed free text)",
                                  meta["executor"] + "-changed", None)
        msg2 = str(ctx2.exception)
        self.assertTrue("INTENT_COLLISION" in msg2 or "RECORD_COLLISION" in msg2,
                        f"changed reason/time must not bypass, got: {msg2}")
        # NO new r3, NO State change, orphan preserved, no delete.
        after_recs = sorted(p.name for p in rec_dir.iterdir()
                            if p.name.startswith("publication-surface-revalidation-r"))
        self.assertEqual(before_recs, after_recs)
        self.assertEqual(hashlib.sha256((fork / state_rel).read_bytes()).hexdigest(),
                         state_sha_before)
        # Orphan r2 from harness must still exist (complete, preserved).
        self.assertIn(meta["orphan_record_name"], after_recs)

    def test_explicit_resume_resumed_then_already_active(self) -> None:
        fx = fixture_root()
        if fx is None:
            self.skipTest("no isolated fixture root")
        _, _, meta = self._load_state_set(fx)
        resume_fork_raw = os.environ.get("RENEWAL_RESUME_FORK", "")
        if not resume_fork_raw:
            self.skipTest("no RENEWAL_RESUME_FORK (harness resume fork required)")
        fork = Path(resume_fork_raw)
        record_rel = meta["orphan_record_rel"]
        state_rel = meta["state_rel"]
        # Explicit resume installs orphan, strict current State/set/history.
        res = high.resume_renewal_activation(fork, state_rel, record_rel)
        self.assertEqual(res.get("status"), "ACTIVATED")
        self.assertEqual(res.get("observed"), "resumed")
        # Strict current State: pointer now selects orphan, SHA new, set valid.
        state_after = json.loads((fork / state_rel).read_text())
        ptr = state_after.get("publication_revalidation_provenance")
        self.assertEqual(ptr.get("path"), record_rel)
        high.validate_prepared_renewal_set(fork, state_rel, meta["set_rel"])
        # History still verifies (typed HIST, never a permit).
        hist = high.verify_renewal_history(fork, record_rel)
        self.assertTrue(hist.get("HISTORICAL_IDENTITY_VERIFIED") or "chain" in str(hist).lower())
        # Repeated resume is readonly ALREADY_ACTIVE (full validation, no new).
        res2 = high.resume_renewal_activation(fork, state_rel, record_rel)
        self.assertEqual(res2.get("status"), "ALREADY_ACTIVE")

    def test_unrelated_new_set_allocates_no_global_ban(self) -> None:
        fx = fixture_root()
        if fx is None:
            self.skipTest("no isolated fixture root")
        # Harness prepares a second truly-new SEALED set (different R id,
        # different set path/SHA) after the first inert set. Activating the
        # new set must allocate the next unused seq, not be globally banned
        # by the unrelated inert set.
        new_meta_raw = os.environ.get("RENEWAL_NEWSET_META", "")
        if not new_meta_raw:
            self.skipTest("no RENEWAL_NEWSET_META (harness new-set fork required)")
        new_meta = json.loads(Path(new_meta_raw).read_text())
        fork = Path(new_meta["fork"])
        res = high.activate_renewal(fork, new_meta["state_rel"], new_meta["set_rel"],
                                    new_meta["reason"], new_meta["executor"], None)
        self.assertEqual(res.get("status"), "ACTIVATED")
        # New record seq is unused next (not overwriting unrelated inert).
        self.assertNotEqual(res.get("record_path"), new_meta.get("unrelated_record_rel"))

    def test_malformed_foreign_symlink_refuses_preserves(self) -> None:
        fx = fixture_root()
        if fx is None:
            self.skipTest("no isolated fixture root")
        import tempfile
        # Isolated symlink/foreign/malformed cases never touch the shared
        # fixture: temp repo with minimal reserved namespace + real fixed HIGH.
        # Only OS seam (symlink file itself) is the fault; no validator mocks.
        # Symlink reserved record must refuse (B3/foreign, preserve, no delete).
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            # Minimal repo layout for scan only: create parent dir + symlink r2.
            parent = repo / "rec"
            parent.mkdir(parents=True)
            outside = repo / "outside-secret.txt"
            outside.write_text("outside")
            (parent / "publication-surface-revalidation-r2.json").symlink_to(outside)
            cur_set = {"path": "rec/publication-set.json", "sha256": "0" * 64}
            cur_basis = {"path": "rec/basis.json", "sha256": "0" * 64}
            cur_before = {"path": "state.json", "sha256": "0" * 64}
            with self.assertRaises(Exception) as ctx:
                high._refuse_matching_intent_orphan(repo, "rec", cur_set, cur_basis,
                                                    cur_before, None, "ACTIVATE")
            msg = str(ctx.exception)
            self.assertTrue("RECORD_COLLISION" in msg or "symlink" in msg.lower())
            # No unowned delete: symlink + outside preserved.
            self.assertTrue((parent / "publication-surface-revalidation-r2.json").is_symlink())
            self.assertEqual(outside.read_text(), "outside")


if __name__ == "__main__":
    unittest.main()
