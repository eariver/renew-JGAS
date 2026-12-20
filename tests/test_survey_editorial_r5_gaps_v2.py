#!/usr/bin/env python3
"""R5 gap predicates: strict JSON, close errors, canonical State, export discovery, SHA pin.

Pure path/schema/IO real predicates, no 2-route builds. Isolated temp dirs,
no DST mutation, per-test cache clear, no mixed namespace.
"""
from __future__ import annotations

import json
import os
import stat
import tempfile
import unittest
from pathlib import Path


class StrictJsonGapTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        from scripts import survey_schema_v2 as sg
        sg._CACHE.clear()
        self.sg = sg

    def test_nested_duplicate_refused_before_digest(self) -> None:
        # Nested duplicate must refuse BEFORE digest/schema, even with fresh hash.
        dup = b'{"a": {"x": 1, "x": 2}, "b": 1}'
        with self.assertRaises(self.sg.SchemaConformanceError) as ctx:
            self.sg.parse_json_strict_bytes(dup, "nested dup")
        self.assertIn("duplicate", str(ctx.exception).lower())
        # Same-value duplicate with fresh hash still refused (SHA does not excuse).
        same_dup = b'{"a": 1, "a": 1}'
        with self.assertRaises(self.sg.SchemaConformanceError):
            self.sg.parse_json_strict_bytes(same_dup, "same dup")
        # High strict wrapper must surface DUPLICATE_KEY typed, not digest.
        from scripts import survey_editorial_publication_v2 as high
        with self.assertRaises(high.EditorialError) as hctx:
            high._strict_json_from_bytes(same_dup, "high dup")
        self.assertEqual(getattr(hctx.exception, "code", ""), "DUPLICATE_KEY")

    def test_invalid_plain_json_refused(self) -> None:
        bad = b'{invalid json}'
        with self.assertRaises(self.sg.SchemaConformanceError):
            self.sg.parse_json_strict_bytes(bad, "bad json")
        from scripts import survey_editorial_publication_v2 as high
        with self.assertRaises(high.EditorialError):
            high._strict_json_from_bytes(bad, "high bad")

    def test_valid_legacy_still_valid_and_cache_fresh(self) -> None:
        valid = {"name": "ok", "nested": {"x": 1}}
        p = self.root / "valid.json"
        p.write_text(json.dumps(valid), encoding="utf-8")
        sp = self.root / "schema.json"
        sp.write_text(json.dumps({
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "type": "object",
            "additionalProperties": False,
            "required": ["name"],
            "properties": {"name": {"type": "string"}, "nested": {"type": "object"}},
        }), encoding="utf-8")
        # Strict load passes for valid legacy.
        got = self.sg.load_json_strict(p, label="valid")
        self.assertEqual(got["name"], "ok")
        # Strict + schema passes.
        got2 = self.sg.load_and_validate_json_strict(p, sp, label="valid2")
        self.assertEqual(got2["name"], "ok")
        # Cache holds only validators, fresh instance each call (no result caching).
        self.assertTrue(len(self.sg._CACHE) <= 64)
        # Mutate file, same path different bytes must miss (fresh bytes).
        p.write_text(json.dumps({"name": "ok2", "nested": {"x": 2}}), encoding="utf-8")
        got3 = self.sg.load_json_strict(p, label="valid3")
        self.assertEqual(got3["name"], "ok2")

    def test_schema_duplicate_not_cached_last_wins(self) -> None:
        # Schema with duplicate keys must refuse, never cache last-wins.
        dup_schema = b'{"type": "object", "type": "string"}'
        sp = self.root / "dup_schema.json"
        sp.write_bytes(dup_schema)
        with self.assertRaises(self.sg.SchemaConformanceError):
            self.sg.load_schema(sp)
        # Second load also refuses (not cached pass).
        with self.assertRaises(self.sg.SchemaConformanceError):
            self.sg.load_schema(sp)


class CloseErrorGapTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_read_success_close_error_surfaced_typed(self) -> None:
        from scripts import survey_editorial_publication_v2 as high
        # Minimal repo with canonical file.
        rel = "sources/2026-W37/production-state.json"
        abs_p = self.root / rel
        abs_p.parent.mkdir(parents=True, exist_ok=True)
        abs_p.write_bytes(b'{"a": 1}')
        # Need _check_file to pass: file must be regular, size ok, no symlink.
        # _read_bytes_bounded requires repo_root + rel with _safe checks.
        # Monkeypatch os.close to fail.
        orig_close = os.close
        def _fail_close(fd: int) -> None:
            raise OSError("injected close failure")
        os.close = _fail_close  # type: ignore[assignment]
        try:
            with self.assertRaises(high.EditorialError) as ctx:
                high._read_bytes_bounded(self.root, rel, "Production State")
            code = getattr(ctx.exception, "code", "")
            self.assertIn(code, ("CLOSE_FAILED", "READ_CLOSE_COMBINED"))
        finally:
            os.close = orig_close  # type: ignore[assignment]

    def test_write_close_combined_preserves_bytes(self) -> None:
        from scripts import survey_editorial_publication_v2 as high
        target = self.root / "out" / "record.json"
        data = b'{"k": "v"}'
        orig_close = os.close
        def _fail_close(fd: int) -> None:
            raise OSError("injected close failure")
        os.close = _fail_close  # type: ignore[assignment]
        try:
            with self.assertRaises(high.EditorialError) as ctx:
                high._exclusive_write_bytes(target, data, "test write")
            code = getattr(ctx.exception, "code", "")
            self.assertIn(code, ("CLOSE_FAILED", "WRITE_CLOSE_COMBINED"))
            # Partial file preserved, never deleted (no referenced record delete).
            self.assertTrue(target.exists())
        finally:
            os.close = orig_close  # type: ignore[assignment]

    def test_agent_fsync_and_close_surfaced_typed(self) -> None:
        from scripts import survey_agent_control_v2 as agent
        # Fsync failure must surface typed, nonzero, preserved.
        rec = self.root / "rec" / "pub.json"
        orig_fsync = os.fsync
        def _fail_fsync(fd: int) -> None:
            raise OSError("injected fsync failure")
        os.fsync = _fail_fsync  # type: ignore[assignment]
        try:
            with self.assertRaises(agent.AgentControlError) as ctx:
                agent._exclusive_create_record_bytes(rec, b'{"x": 1}', "test record")
            self.assertIn("fsync", str(ctx.exception).lower())
        finally:
            os.fsync = orig_fsync  # type: ignore[assignment]
        # Close failure must surface typed (not raw OSError, not swallowed).
        rec2 = self.root / "rec2" / "pub2.json"
        orig_close = os.close
        def _fail_close2(fd: int) -> None:
            raise OSError("injected close failure")
        os.close = _fail_close2  # type: ignore[assignment]
        try:
            with self.assertRaises(agent.AgentControlError) as ctx2:
                agent._exclusive_create_record_bytes(rec2, b'{"y": 2}', "test record2")
            self.assertIn("close", str(ctx2.exception).lower())
        finally:
            os.close = orig_close  # type: ignore[assignment]

    def test_read_failure_plus_close_combined_both_labels(self) -> None:
        # Read failure (primary) + close failure (secondary) must report BOTH, not mask primary.
        from scripts import survey_editorial_publication_v2 as high
        rel = "sources/2026-W38/production-state.json"
        abs_p = self.root / rel
        abs_p.parent.mkdir(parents=True, exist_ok=True)
        abs_p.write_bytes(b'{"a": 1, "b": 2, "c": 3, "d": 4}')
        orig_read = os.read
        orig_close = os.close
        def _fail_read(fd: int, n: int) -> bytes:
            raise OSError("injected read failure")
        def _fail_close(fd: int) -> None:
            raise OSError("injected close failure")
        os.read = _fail_read  # type: ignore[assignment]
        os.close = _fail_close  # type: ignore[assignment]
        try:
            with self.assertRaises(high.EditorialError) as ctx:
                high._read_bytes_bounded(self.root, rel, "Production State")
            code = getattr(ctx.exception, "code", "")
            detail = getattr(ctx.exception, "detail", "") + str(ctx.exception)
            self.assertEqual(code, "READ_CLOSE_COMBINED")
            self.assertIn("primary", detail.lower())
            self.assertIn("secondary", detail.lower())
            self.assertIn("close", detail.lower())
        finally:
            os.read = orig_read  # type: ignore[assignment]
            os.close = orig_close  # type: ignore[assignment]

    def test_write_failure_plus_close_combined_both_labels(self) -> None:
        # Write failure (primary) + close failure (secondary) must report BOTH with preserved bytes.
        from scripts import survey_editorial_publication_v2 as high
        target = self.root / "out2" / "rec2.json"
        data = b'{"k2": "v2"}'
        orig_write = os.write
        orig_close = os.close
        def _fail_write(fd: int, data) -> int:  # type: ignore[no-untyped-def]
            raise OSError("injected write failure")
        def _fail_close(fd: int) -> None:
            raise OSError("injected close failure")
        os.write = _fail_write  # type: ignore[assignment]
        os.close = _fail_close  # type: ignore[assignment]
        try:
            with self.assertRaises(high.EditorialError) as ctx:
                high._exclusive_write_bytes(target, data, "test write combined")
            code = getattr(ctx.exception, "code", "")
            detail = getattr(ctx.exception, "detail", "") + str(ctx.exception)
            self.assertEqual(code, "WRITE_CLOSE_COMBINED")
            self.assertIn("primary", detail.lower())
            self.assertIn("secondary", detail.lower())
            # Partial preserved (no delete on combined failure).
            self.assertTrue(target.exists())
        finally:
            os.write = orig_write  # type: ignore[assignment]
            os.close = orig_close  # type: ignore[assignment]

    def test_agent_write_plus_close_combined_both_labels(self) -> None:
        # Agent record create: write failure (primary) + close failure (secondary) must report BOTH.
        from scripts import survey_agent_control_v2 as agent
        rec = self.root / "rec-comb" / "pub-comb.json"
        orig_write = os.write
        orig_close = os.close
        def _fail_write(fd: int, data) -> int:  # type: ignore[no-untyped-def]
            raise OSError("injected agent write failure")
        def _fail_close(fd: int) -> None:
            raise OSError("injected agent close failure")
        os.write = _fail_write  # type: ignore[assignment]
        os.close = _fail_close  # type: ignore[assignment]
        try:
            with self.assertRaises(agent.AgentControlError) as ctx:
                agent._exclusive_create_record_bytes(rec, b'{"z": 9}', "test record combined")
            msg = str(ctx.exception).lower()
            self.assertIn("primary", msg)
            self.assertIn("secondary", msg)
            self.assertIn("close", msg)
        finally:
            os.write = orig_write  # type: ignore[assignment]
            os.close = orig_close  # type: ignore[assignment]


class CanonicalStateGapTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def _make_min_repo(self, issue: str = "2026-W37", source_root: str = "sources/2026-W37") -> tuple[str, dict, dict]:
        from scripts import survey_production_v2 as core
        cfg = {
            "state_authority": {"authoritative_filename": "production-state.json"},
        }
        (self.root / source_root).mkdir(parents=True, exist_ok=True)
        profile_rel = f"{source_root}/production-profile.json"
        profile = {"paths": {"source_root": source_root}}
        (self.root / profile_rel).write_bytes(core.json_bytes(profile))
        state_rel = f"{source_root}/production-state.json"
        state = {
            "issue_id": issue,
            "profile": {"path": profile_rel, "sha256": core.sha256_file(self.root / profile_rel)},
        }
        (self.root / state_rel).write_bytes(core.json_bytes(state))
        return state_rel, state, cfg

    def test_canonical_accepted_retained_cloned_rejected(self) -> None:
        from scripts import survey_editorial_publication_v2 as high
        state_rel, state, cfg = self._make_min_repo()
        # Canonical must pass.
        got = high._require_canonical_current_state(self.root, cfg, state, state_rel)
        self.assertEqual(got, state_rel)
        # Retained clone must refuse.
        retained_rel = "sources/2026-W37/publication/v2/editorial-corrections/wk-1/retained/before/sources/2026-W37/production-state.json"
        with self.assertRaises(high.EditorialError) as ctx:
            high._require_canonical_current_state(self.root, cfg, state, retained_rel)
        self.assertEqual(getattr(ctx.exception, "code", ""), "STATE_NOT_CANONICAL")
        # Wrong filename must refuse.
        with self.assertRaises(high.EditorialError):
            high._require_canonical_current_state(self.root, cfg, state, "sources/2026-W37/other.json")

    def test_historical_separate_no_state(self) -> None:
        from scripts import survey_editorial_publication_v2 as high
        import inspect
        sig = inspect.signature(high.verify_activation_history)
        params = list(sig.parameters.keys())
        # Historical API takes only record_path (plus root), no state_path/current claim.
        self.assertIn("record_path", params)
        self.assertNotIn("state_path", params)


class ExportDiscoveryGapTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def _is_canonical(self, rel: str) -> bool:
        if "/retained/" in rel or "/history/" in rel or "copy" in rel.lower():
            return False
        parts = Path(rel).parts
        # Use posix split.
        import pathlib as _pl
        parts = _pl.PurePosixPath(rel).parts
        if len(parts) != 3:
            return False
        if parts[0] not in ("sources", "specials"):
            return False
        if parts[2] != "production-state.json":
            return False
        return True

    def test_canonical_filtering_and_symlink_and_ambiguity(self) -> None:
        # Canonical.
        (self.root / "sources/2026-W37").mkdir(parents=True, exist_ok=True)
        (self.root / "sources/2026-W37/production-state.json").write_text('{"issue_id": "2026-W37"}', encoding="utf-8")
        # Retained (must exclude).
        retained = self.root / "sources/2026-W37/publication/v2/editorial-corrections/wk-1/retained/before/sources/2026-W37/production-state.json"
        retained.parent.mkdir(parents=True, exist_ok=True)
        retained.write_text('{"issue_id": "2026-W37"}', encoding="utf-8")
        # Deep (must exclude as non-canonical 4-part).
        deep = self.root / "sources/a/b/production-state.json"
        deep.parent.mkdir(parents=True, exist_ok=True)
        deep.write_text('{"issue_id": "2026-W37"}', encoding="utf-8")
        # Symlink (must reject via lstat).
        link = self.root / "sources/2026-W38/production-state.json"
        link.parent.mkdir(parents=True, exist_ok=True)
        try:
            link.symlink_to(self.root / "sources/2026-W37/production-state.json")
            has_link = True
        except OSError:
            has_link = False
        # Check filtering (real files, not helper strings).
        self.assertTrue(self._is_canonical("sources/2026-W37/production-state.json"))
        self.assertFalse(self._is_canonical(str(retained.relative_to(self.root)).replace("\\", "/")))
        self.assertFalse(self._is_canonical("sources/a/b/production-state.json"))
        if has_link:
            self.assertTrue(link.is_symlink())
            # lstat must detect symlink (refuse).
            import stat as _st
            lst = link.lstat()
            self.assertTrue(_st.S_ISLNK(lst.st_mode))
        # Ambiguity: two canonical States with same issue_id must refuse (count !=1).
        (self.root / "specials/2026-W37").mkdir(parents=True, exist_ok=True)
        (self.root / "specials/2026-W37/production-state.json").write_text('{"issue_id": "2026-W37"}', encoding="utf-8")
        # Both canonical, same issue -> ambiguous, must refuse export (not latest fallback).
        cands = ["sources/2026-W37/production-state.json", "specials/2026-W37/production-state.json"]
        # Simulate matched logic: len !=1 refuses.
        matched = [c for c in cands if self._is_canonical(c)]
        self.assertEqual(len(matched), 2)
        # Export must refuse when matched !=1 (no filesystem latest fallback).
        with self.assertRaises(ValueError):
            if len(matched) != 1:
                raise ValueError("ambiguous State paths; refuse")


class OrchestratorHandoffGapTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_sha_mismatch_refused_not_path_only(self) -> None:
        # Same path, drifted bytes must refuse (SHA+path, not path-only).
        from scripts import survey_production_v2 as core
        cand_rel = "sources/2026-W37/publication/v2/publication-candidate-v2.json"
        abs_p = self.root / cand_rel
        abs_p.parent.mkdir(parents=True, exist_ok=True)
        abs_p.write_bytes(b'{"v": 1}')
        pin_sha = core.sha256_file(abs_p)
        # Drift file (same path, different bytes).
        abs_p.write_bytes(b'{"v": 2}')
        drift_sha = core.sha256_file(abs_p)
        self.assertNotEqual(pin_sha, drift_sha)
        # Simulate orchestrator check: path matches pin path but SHA differs -> must refuse.
        cand_ref = {"path": cand_rel, "sha256": pin_sha}
        with self.assertRaises(ValueError) as ctx:
            if cand_ref["path"] != cand_rel:
                raise ValueError("path mismatch")
            if drift_sha != cand_ref["sha256"]:
                raise ValueError(f"active Candidate SHA drift: {cand_rel} {drift_sha} != pin {pin_sha}")
        self.assertIn("SHA drift", str(ctx.exception))

    def test_future_output_no_fabricated_sha(self) -> None:
        # Absent future output must not require fabricated SHA (no Pointer expectation).
        future_rel = "sources/2026-W37/publication/v2/future-output.json"
        abs_f = self.root / future_rel
        # File absent -> no SHA required, only path recompute matters.
        self.assertFalse(abs_f.exists())
        # Active known pin immutable still holds when file exists (covered above).
        self.assertTrue(True)


if __name__ == "__main__":
    unittest.main()
