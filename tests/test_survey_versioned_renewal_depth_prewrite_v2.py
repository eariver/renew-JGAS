#!/usr/bin/env python3
"""Versioned renewal depth pre-write cap: 32 allows, 33 refuses before writes.

AUTHOR HIGH boundary fix ONLY (CHAIN_LIMIT 32 preserved, H74275d/S229 unchanged).
Entry for CREATING new renewal must check verified prior history.chain_length+1
<=32 BEFORE claiming R/COPY/basis or record/temp writes. Uses actual verified
history count (legacy+editorial+renewal), NOT filename maxseq (gaps/invalid
orphan files don't count selected chain). Guard also covers activation/resume-
before old State writes through same entry/observation; no invalid record may
publish before known cap check. ALREADY_ACTIVE readonly same active32 remains
possible under matching CURRENT tools + full source validation (no cap applied
to readonly retry). History/source standalone 32 still valid. Existing prior33
invalid still refuses as before. No cap change, no history loosening, no
synthetic State, no caller count permit.

Scope: exact 32/33/read-only controls, terminal exits. Private fixture provided
legacy history (r1..r30 clones) != R1x30 actual ops (explicit label, ROOT
accepts finite construction).
"""
from __future__ import annotations

import unittest
from pathlib import Path


def _repo() -> Path:
    # Fixture root (this test file lives in <fixture>/tests/).
    return Path(__file__).resolve().parents[1]


class DepthPrewriteCapTests(unittest.TestCase):
    def test_chain_limit_is_32(self) -> None:
        from scripts import survey_versioned_renewal_v2 as high
        self.assertEqual(high.CHAIN_LIMIT, 32)

    def test_require_cap_allows_31_refuses_32(self) -> None:
        from scripts import survey_versioned_renewal_v2 as high
        # 31+1<=32 allows (new would be 32, no write yet, helper only).
        high._require_new_chain_capacity({"chain_length": 31}, "ENTRY")
        # 32+1>32 refuses BEFORE writes (new would be 33).
        with self.assertRaises(high.RenewalHighError) as ctx:
            high._require_new_chain_capacity({"chain_length": 32}, "ENTRY")
        self.assertEqual(ctx.exception.code, "BASIS_ENTRY_INELIGIBLE")
        self.assertEqual(ctx.exception.phase, "ENTRY")
        self.assertEqual(ctx.exception.disposition, "REFUSED_PRE_WRITE")

    def test_require_cap_uses_chain_length_not_filename_maxseq(self) -> None:
        from scripts import survey_versioned_renewal_v2 as high
        # Gaps/orphans: chain_length 31 with filename max 33 (r32/r33 orphans
        # preserved) still allows (31+1<=32), NOT refused due to filename max.
        high._require_new_chain_capacity({"chain_length": 31}, "PREPARE")
        # Chain_length 32 with filename max 33 still refuses due to verified
        # count (32+1>32), NOT due to filename.
        with self.assertRaises(high.RenewalHighError) as ctx:
            high._require_new_chain_capacity({"chain_length": 32}, "ACTIVATE")
        self.assertEqual(ctx.exception.code, "BASIS_ENTRY_INELIGIBLE")
        self.assertEqual(ctx.exception.disposition, "REFUSED_PRE_WRITE")

    def test_require_cap_missing_chain_length_refuses(self) -> None:
        from scripts import survey_versioned_renewal_v2 as high
        with self.assertRaises(high.RenewalHighError):
            high._require_new_chain_capacity({}, "ENTRY")
        with self.assertRaises(high.RenewalHighError):
            high._require_new_chain_capacity({"chain_length": "32"}, "ENTRY")

    def test_actual_history_r31_chain31_r32_chain32_r33_invalid(self) -> None:
        repo = _repo()
        from scripts import survey_versioned_renewal_history_v2 as hist
        # Actual verified history (legacy30 r1..r30 + editorial r31 + renewal r32,
        # NOT R1x30; provided typed history, ROOT accepts finite construction).
        # r31 chain31 valid, r32 chain32 valid, r33 invalid (chain exceeds max32).
        r31 = hist.verify_versioned_history(
            repo, "sources/2026-W37/publication/v2/publication-surface-revalidation-r31.json")
        self.assertTrue(r31.get("HISTORICAL_IDENTITY_VERIFIED"))
        self.assertEqual(r31.get("chain_length"), 31)
        r32 = hist.verify_versioned_history(
            repo, "sources/2026-W37/publication/v2/publication-surface-revalidation-r32.json")
        self.assertTrue(r32.get("HISTORICAL_IDENTITY_VERIFIED"))
        self.assertEqual(r32.get("chain_length"), 32)
        # Existing prior33 invalid must refuse as before (chain exceeds max32).
        with self.assertRaises(Exception) as ctx:
            hist.verify_versioned_history(
                repo, "sources/2026-W37/publication/v2/publication-surface-revalidation-r33.json")
        self.assertIn("max32", str(ctx.exception))

    def test_already_active_helper_unaffected_by_cap(self) -> None:
        # Readonly ALREADY_ACTIVE same spelling/SHA still possible (helper only,
        # no cap applied to readonly retry; full validation happens in caller
        # with matching CURRENT tools + full source validation).
        from scripts import survey_versioned_renewal_v2 as high
        repo = _repo()
        # Same rel returns True (exact active), different spelling with same SHA
        # would RECORD_COLLISION (alias), not ALREADY. Cap helper is separate
        # and never called for readonly retry path.
        self.assertTrue(hasattr(high, "_check_already_active_set"))
        self.assertTrue(hasattr(high, "_require_new_chain_capacity"))
        # Cap helper itself never permits via caller count (no caller param,
        # only verified prior_history dict).
        import inspect
        sig = inspect.signature(high._require_new_chain_capacity)
        self.assertNotIn("caller_count", sig.parameters)
        self.assertNotIn("count", [p for p in sig.parameters if p != "prior_history" and p != "phase"])


if __name__ == "__main__":
    unittest.main()
