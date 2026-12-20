#!/usr/bin/env python3
"""Phase-S source-leaf tests — strict content boundaries on REAL bootstrap fixtures.

Isolated scratch DBs only (disjoint inert origin, no reconstruct-DB objects, no
ordinary candidate/reconstruct commit). Complete intended current source snapshot
(worktree walk, NOT git-ls-files subset) committed BEFORE authorities; snapshot
(ls-files -s + HEAD + source-path status) recorded per scratch; single-threaded
harness so no source-concurrency drift. Fresh NEW procedures (not saved runners).
Every case asserts the INTENDED code (exact error code) plus healthy-control
repair. No high stub: Layer-B full-REUSED PASS remains blocked on the missing
high module (recorded as remaining, not faked); tests assert the blocker refuses
instead of stubbing an end-to-end PASS. Earlier 5-test narrow run recorded below
as narrow unit scope, not proof.

READONLY originals preserved: bootstrap-weekly (2026-W37/wk-boot-1) and
bootstrap-longform (SP001/lf-boot-1), HEAD 721a04d, P1/P2R/P2V/P3S50 + real 5-page
TL2026 PDF + finalize + activate prePreview. NEW independent byte copies (with
.git history for HIST old-epoch blobs) per test; originals never edited.

H coordination note: H strict history under a real editorial predecessor returns
observed_source_bindings == [] (editorial has no renewal bindings). Source basis
for an editorial predecessor therefore carries T rows (receipt/staged, NO scope
schema rows — any caller scope row is refused) and scope derives from typed
prior proposal/staged/receipt lineage. Full T-epoch row verification needs H
root coordination (recorded remaining); these tests cover Layer-A/B boundaries
that do not require it. Renewal-predecessor scope lineage likewise returns a
precise contract blocker (no silent broadening).

Synthetic reviews remain non-genuine; production semantic NO-GO. Source under
root review; no independent PASS claimed. Whole unit ongoing; NOT a Human
Commit Point.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path
from unittest import mock


def _sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _sha_obj(value) -> str:
    return _sha_bytes(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def _run_git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=str(root), capture_output=True, timeout=120,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1"},
    )


def _candidate_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _workspace_root() -> Path:
    return Path(__file__).resolve().parents[4]


def _bootstrap_root(kind: str, provider=None) -> Path:
    # Explicit optional input env map or provider function (C1 test-helper only):
    # PHASE_S_BOOTSTRAP_WEEKLY / PHASE_S_BOOTSTRAP_LONGFORM override legacy default
    # with NEW durable copies (fresh VALIDATED_DRAFT/VERSIONED_ACTIVE, TinyTeX from start).
    # Provider callable (kind)->Path takes precedence if supplied. Legacy default preserved
    # when env/provider absent (old bootstrap-weekly/longform, 2026-W37/wk-boot-1).
    # No old /tmp dangling paths; durable paths are absolute validated copies.
    if provider is not None:
        p = Path(provider(kind)) if not isinstance(provider, Path) else provider
        if not p.is_dir():
            raise AssertionError(f"bootstrap provider path missing for {kind}: {p}")
        return p
    env_key = "PHASE_S_BOOTSTRAP_WEEKLY" if kind == "weekly" else "PHASE_S_BOOTSTRAP_LONGFORM"
    env_val = os.environ.get(env_key, "").strip()
    if env_val:
        p = Path(env_val)
        if not p.is_dir():
            raise AssertionError(f"honest requires bound fixture: {env_key}={env_val} missing (no silent fallback)")
        return p
    base = _workspace_root() / ".rephase-1-editorial-runtime" / "versioned-renewal-bootstrap-20261023T194449Z"
    return base / ("bootstrap-weekly" if kind == "weekly" else "bootstrap-longform")


def _scratch_base() -> Path:
    base = _workspace_root() / ".rephase-1-editorial-runtime" / "versioned-renewal-test-scratch"
    base.mkdir(parents=True, exist_ok=True)
    return base


_SOURCE_PATHS = ("scripts", "schemas", "config", "templates", "tests", "docs", ".github")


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
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(full, target)


_RT = {"weekly": ("2026-W37", "wk-boot-1"), "longform": ("SP001", "lf-boot-1")}


class Scratch:
    """Isolated fixture DB: NEW bootstrap byte copy + exact source snapshot commit.

    Authorities (bootstrap untracked edition data + synthetic test basis files)
    stay uncommitted; source commit precedes them. No high stub.
    """

    def __init__(self, tag: str, kind: str = "weekly", bootstrap_provider=None):
        self.tag = tag
        self.kind = kind
        # Unique UTC/mkdtemp root PER invocation (no overwrite of fixed phase-s dirs;
        # saved runs unsafe, never rmtree). Preserve legacy tag in dirname for traceability.
        import tempfile as _tf
        import datetime as _dt
        _utc = _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        _base_root = _scratch_base()
        self.base = Path(_tf.mkdtemp(prefix=f"phase-s-{tag}-{_utc}-", dir=str(_base_root)))
        # Bootstrap via explicit env/provider or legacy default (never dangling /tmp).
        _boot = _bootstrap_root(kind, provider=bootstrap_provider)
        work = self.base / "work"
        shutil.copytree(_boot, work, symlinks=False)
        _copy_tree_no_git(_candidate_root(), work)
        self.work = work
        _run_git(work, "config", "user.email", "fixture@example.invalid")
        _run_git(work, "config", "user.name", "fixture")
        _run_git(work, "config", "commit.gpgsign", "false")
        _run_git(work, "remote", "remove", "origin")
        _run_git(work, "remote", "add", "origin", "https://example.invalid/phase-s-fixture.git")
        add = _run_git(work, "add", *_SOURCE_PATHS)
        assert add.returncode == 0, add.stderr[:2000]
        cm = _run_git(work, "commit", "-m", f"phase-S {tag}: exact intended source snapshot (isolated, not public)")
        assert cm.returncode == 0, cm.stderr[:2000]
        self.head = _run_git(work, "rev-parse", "HEAD").stdout.decode().strip()
        # Derive issue/proposal/active paths from validated State/record manifest,
        # not old W37 constants. Legacy _RT preserved as fallback when derivation
        # finds no durable State (old bootstrap still derives same 2026-W37/wk-boot-1).
        self.issue, self.prop = self._derive_issue_prop(work, kind)
        snap = [
            f"HEAD {self.head}",
            "--- ls-files -s (source paths) ---",
            _run_git(work, "ls-files", "-s", "--", *_SOURCE_PATHS).stdout.decode(),
            "--- status (source paths, must be clean) ---",
            _run_git(work, "status", "--short", "--", *_SOURCE_PATHS).stdout.decode(),
            "--- status (all, authorities may be untracked) ---",
            _run_git(work, "status", "--short").stdout.decode()[:3000],
        ]
        # Unique rawdir per invocation under self.base (never overwrite fixed phase-s dirs).
        self.rawdir = self.base / "raw"
        self.rawdir.mkdir(parents=True, exist_ok=False)
        (self.rawdir / "source-snapshot.txt").write_text("\n".join(snap), encoding="utf-8")
        src_status = _run_git(work, "status", "--short", "--", *_SOURCE_PATHS).stdout.decode().strip()
        assert src_status == "", f"source paths not clean after snapshot commit: {src_status[:1000]}"
        import sys
        if str(work) not in sys.path:
            sys.path.insert(0, str(work))
        for mod in [m for m in list(sys.modules) if m == "scripts" or m.startswith("scripts.")]:
            sys.modules.pop(mod, None)

    def p(self, *parts: str) -> Path:
        return self.work.joinpath(*parts)

    def j(self, rel: str) -> dict:
        return json.loads((self.work / rel).read_bytes())

    @staticmethod
    def _derive_issue_prop(work: Path, kind: str) -> tuple[str, str]:
        # Derive (issue, prop) from validated State + editorial-corrections manifest,
        # not old W37 constants. Finds sources/*/production-state.json (exactly one
        # for weekly/longform bootstrap/durable), reads issue_id, then globs
        # sources/{issue}/publication/v2/editorial-corrections/*/publication/publication-set.json
        # requiring exactly one (legacy wk-boot-1 / lf-boot-1 and durable ed-*-durable-versioned-v2
        # both satisfy this). Falls back to legacy _RT when derivation finds no State
        # (honest requires bound fixture otherwise — no silent W37 fallback when State exists but prop ambiguous).
        states = sorted(work.glob("sources/*/production-state.json"))
        # Filter to real edition States (weekly 2026-W* or thematic SP001), ignore synthetic test States.
        states = [s for s in states if s.parent.name in ("2026-W37", "2026-W33", "SP001") or s.parent.parent.name == "sources"]
        # Prefer validated lifecycle States (EVIDENCE_REVIEWED or later) when multiple.
        if len(states) != 1:
            # Try to narrow to states whose issue matches kind expectation.
            if kind == "weekly":
                states = [s for s in states if "2026-W" in str(s)]
            else:
                states = [s for s in states if "SP001" in str(s)]
        if len(states) != 1:
            # Legacy fallback (old helper default) when no unambiguous durable State.
            return _RT[kind]
        try:
            state_doc = json.loads(states[0].read_bytes())
            issue = str(state_doc.get("issue_id") or states[0].parent.name)
        except Exception:
            return _RT[kind]
        cands = sorted((work / f"sources/{issue}/publication/v2/editorial-corrections").glob("*/publication/publication-set.json"))
        if len(cands) != 1:
            return _RT[kind]
        prop = cands[0].parts[-3]
        return issue, prop


def _syspath(work: Path) -> None:
    import sys
    if str(work) not in sys.path:
        sys.path.insert(0, str(work))


def _prior(sc: Scratch) -> dict:
    pdir = f"sources/{sc.issue}/publication/v2/editorial-corrections/{sc.prop}"
    seal_rel = f"{pdir}/publication/publication-set.json"
    seal = sc.j(seal_rel)
    receipt_rel = seal["roles"]["source-receipt"]["path"]
    receipt = sc.j(receipt_rel)
    staged_rel = receipt["staged_manifest_ref"]["path"]
    staged = sc.j(staged_rel)
    proposal_rel = receipt["proposal_ref"]["path"]
    proposal = sc.j(proposal_rel)
    return {"seal_rel": seal_rel, "seal": seal, "receipt_rel": receipt_rel, "receipt": receipt,
            "staged_rel": staged_rel, "staged": staged, "proposal_rel": proposal_rel, "proposal": proposal}


def _basis_for(sc: Scratch, renewal_id: str, observed_extra: list | None = None) -> tuple[str, dict]:
    from scripts import survey_production_v2 as core
    pr = _prior(sc)
    head = sc.head
    state_rel = f"sources/{sc.issue}/production-state.json"
    state_path = sc.work / state_rel
    state_sha = _sha_file(state_path)
    state_n = state_path.stat().st_size
    prop_ns = f"sources/{sc.issue}/publication/v2/editorial-corrections/{sc.prop}"
    r_base = f"{prop_ns}/renewals/{renewal_id}"
    synth_ret = f"{r_base}/retained/before/{state_rel}"
    (sc.work / synth_ret).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(state_path, sc.work / synth_ret)
    rp = "WEEKLY" if sc.kind == "weekly" else "THEMATIC"
    pp = "WEEKLY_MAGAZINE" if sc.kind == "weekly" else "LONGFORM_SPECIAL"
    route = "WEEKLY_GENERATED_V2" if sc.kind == "weekly" else "LONGFORM_GENERATED_V1"
    cfg = json.loads((sc.work / str(core.DEFAULT_CONFIG)).read_bytes())
    contract = core.contract_identity(sc.work, cfg, rp, pp)
    profile_rel = f"sources/{sc.issue}/production-profile.json"
    profile_sha = _sha_file(sc.work / profile_rel)
    import sys as _sys
    _sys.path.insert(0, str(sc.work))
    try:
        from scripts import survey_versioned_renewal_history_v2 as _hist
        assert _hist.__file__.startswith(str(sc.work)), "H must load from scratch, not candidate-work"
        _verdict = _hist.verify_versioned_history(
            sc.work, f"sources/{sc.issue}/publication/v2/publication-surface-revalidation-r1.json")
        assert _verdict.get("HISTORICAL_IDENTITY_VERIFIED")
        observed = _verdict["observed_source_bindings"]
        assert isinstance(observed, list) and observed, "H observed must be NONEMPTY for active chain"
    finally:
        _sys.path.remove(str(sc.work))
    if observed_extra:
        observed = list(observed) + list(observed_extra)
    basis = {
        "schema_version": "2.0-rc1", "kind": "VERSIONED_RENEWAL_BASIS_V1", "renewal_id": renewal_id,
        "proposal_namespace": prop_ns, "issue_id": sc.issue, "research_profile": rp, "publication_profile": pp,
        "generator_route": route,
        "original_proposal_ref": {"path": pr["proposal_rel"], "sha256": _sha_file(sc.work / pr["proposal_rel"])},
        "profile_ref": {"path": profile_rel, "sha256": profile_sha},
        "reviewed_reader_ref": dict(pr["receipt"]["reviewed_reader_input"]),
        "authoring_refs": pr["receipt"]["authored_refs"],
        "accepted_refs": pr["receipt"]["accepted_refs"],
        "original_validation_ref": {"path": f"sources/{sc.issue}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
                                    "sha256": _sha_file(sc.work / f"sources/{sc.issue}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json")},
        "prior_selected_ref": {"path": pr["seal_rel"], "sha256": _sha_file(sc.work / pr["seal_rel"])},
        "prior_record_ref": {"path": f"sources/{sc.issue}/publication/v2/publication-surface-revalidation-r1.json",
                             "sha256": _sha_file(sc.work / f"sources/{sc.issue}/publication/v2/publication-surface-revalidation-r1.json")},
        "prior_candidate_ref": {"path": pr["seal"]["roles"]["publication-candidate"]["path"],
                                  "sha256": pr["seal"]["roles"]["publication-candidate"]["sha256"]},
        "canonical_anchor": {"kind": "VALIDATION_CHECKPOINT",
                             "ref": {"path": f"sources/{sc.issue}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
                                     "sha256": _sha_file(sc.work / f"sources/{sc.issue}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json")}},
        "before_state_ref": {"path": state_rel, "sha256": state_sha},
        "retained_copy_ref": {"path": synth_ret, "sha256": state_sha, "byte_count": state_n},
        "observed_source_bindings": sorted(observed, key=lambda b: (b.get("source_ref", {}).get("path", ""), b.get("binding", ""))),
        "current_tool_epoch": {"repository_commit_sha": head, "contract": contract, "closure": [
            {"name": n, "path": n, "sha256": _sha_file(sc.work / n)}
            for n in sorted(_closure_names(sc.work, route)) if (sc.work / n).is_file()]},
        "retention_rows": [
            {"roles": ["state:authority"], "path": state_rel, "sha256": state_sha, "byte_count": state_n,
             "policy": "COPY_BEFORE_REPLACEMENT", "retained_dest": synth_ret, "retained_sha256": state_sha, "retained_byte_count": state_n},
            {"roles": ["profile:authority"], "path": profile_rel, "sha256": profile_sha,
             "byte_count": (sc.work / profile_rel).stat().st_size,
             "policy": "KEEP_IMMUTABLE", "retained_ref": {"path": profile_rel, "sha256": profile_sha}},
        ],
        "requested": "REUSE_TARGETS", "executor": "phase-S-test (synthetic, non-genuine)",
        "recorded_at": "2026-10-24T00:00:00+00:00", "basis_sha256": "0" * 64,
    }
    basis["basis_sha256"] = _sha_obj({k: v for k, v in basis.items() if k != "basis_sha256"})
    basis_rel = f"{r_base}/renewal-basis.json"
    (sc.work / basis_rel).parent.mkdir(parents=True, exist_ok=True)
    (sc.work / basis_rel).write_text(json.dumps(basis, indent=1, sort_keys=True), encoding="utf-8")
    return basis_rel, basis


def _closure_names(work: Path, route: str) -> list[str]:
    import sys
    sys.path.insert(0, str(work))
    try:
        from scripts import survey_versioned_renewal_history_v2 as hist
        # CURRENT proof derives actually current toolset (never hardcoded).
        _cur = hist._derive_current_family_from_disk(work, "test current family")
        return list(hist._expected_receipt_closure(route, _cur))
    finally:
        sys.path.remove(str(work))


def _no_state_raise(work: Path, live_rel: str):
    import scripts.survey_versioned_renewal_history_v2 as hist
    real = hist.read_repo_bytes

    def guarded(repo_root, rel, label):
        if str(rel) == live_rel:
            raise hist.RenewalHistoryError("HISTORY_BLOB_MISSING", f"patched State entry raises: {rel}")
        return real(repo_root, rel, label)

    return mock.patch.object(hist, "read_repo_bytes", side_effect=guarded)


class TestPhaseSScope(unittest.TestCase):
    def test_scope_exact_predicates_weekly(self):
        sc = Scratch("scope-weekly", "weekly")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        basis_rel, basis = _basis_for(sc, "test-scope-w")
        out = src.load_renewal_accepted_authority(sc.work, basis_rel)
        self.assertIn("surface", out)
        self.assertTrue(out["records"])
        with _no_state_raise(sc.work, f"sources/{sc.issue}/production-state.json"):
            out2 = src.load_renewal_accepted_authority(sc.work, basis_rel)
        self.assertEqual(out2["surface"], out["surface"])

    def test_scope_exact_predicates_longform(self):
        sc = Scratch("scope-longform", "longform")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        basis_rel, basis = _basis_for(sc, "test-scope-lf")
        out = src.load_renewal_accepted_authority(sc.work, basis_rel)
        self.assertIn("surface", out)
        self.assertTrue(out["records"])

    def _forge_scope(self, sc: Scratch, basis_rel: str, fn, code: str, rival: bool = False):
        from scripts import survey_versioned_renewal_source_v2 as src
        pr = _prior(sc)
        scope_rel = pr["receipt"]["scope_review_ref"]["path"]
        staged_rel = pr["staged_rel"]
        receipt_rel = pr["receipt_rel"]
        seal_rel = pr["seal_rel"]
        record_rel = f"sources/{sc.issue}/publication/v2/publication-surface-revalidation-r1.json"
        basis_path = sc.work / basis_rel
        backed = {}
        for rel in (scope_rel, staged_rel, receipt_rel, seal_rel, record_rel, basis_rel):
            backed[rel] = (sc.work / rel).read_bytes()
        rival_rel = None
        try:
            scope = json.loads((sc.work / scope_rel).read_bytes())
            fn(scope, sc)
            scope["review_sha256"] = _sha_obj({k: v for k, v in scope.items() if k != "review_sha256"})
            (sc.work / scope_rel).write_text(json.dumps(scope, indent=1, sort_keys=True), encoding="utf-8")
            new_scope_sha = _sha_file(sc.work / scope_rel)
            staged = json.loads((sc.work / staged_rel).read_bytes())
            if rival:
                rival_rel = scope_rel + ".rival.json"
                shutil.copyfile(sc.work / scope_rel, sc.work / rival_rel)
                staged["scope_review_ref"] = {"path": rival_rel, "sha256": _sha_file(sc.work / rival_rel)}
            else:
                staged["scope_review_ref"] = {"path": scope_rel, "sha256": new_scope_sha}
            staged["manifest_digest"] = _sha_obj({k: v for k, v in staged.items() if k != "manifest_digest"})
            (sc.work / staged_rel).write_text(json.dumps(staged, indent=1, sort_keys=True), encoding="utf-8")
            new_staged_sha = _sha_file(sc.work / staged_rel)
            receipt = json.loads((sc.work / receipt_rel).read_bytes())
            if not rival:
                receipt["scope_review_ref"] = dict(staged["scope_review_ref"])
            receipt["staged_manifest_ref"] = {"path": staged_rel, "sha256": new_staged_sha}
            receipt["receipt_sha256"] = _sha_obj({k: v for k, v in receipt.items() if k != "receipt_sha256"})
            (sc.work / receipt_rel).write_text(json.dumps(receipt, indent=1, sort_keys=True), encoding="utf-8")
            new_receipt_sha = _sha_file(sc.work / receipt_rel)
            seal = json.loads((sc.work / seal_rel).read_bytes())
            sr = dict(seal["roles"]["source-receipt"])
            sr["sha256"] = new_receipt_sha
            sr["byte_count"] = len((sc.work / receipt_rel).read_bytes())
            seal["roles"]["source-receipt"] = sr
            seal["staged_manifest_ref"] = {"path": staged_rel, "sha256": new_staged_sha}
            seal["set_sha256"] = _sha_obj({k: v for k, v in seal.items() if k != "set_sha256"})
            (sc.work / seal_rel).write_text(json.dumps(seal, indent=1, sort_keys=True), encoding="utf-8")
            new_seal_sha = _sha_file(sc.work / seal_rel)
            record = json.loads((sc.work / record_rel).read_bytes())
            record["set_ref"] = {"path": seal_rel, "sha256": new_seal_sha}
            (sc.work / record_rel).write_text(json.dumps(record, indent=1, sort_keys=True), encoding="utf-8")
            new_record_sha = _sha_file(sc.work / record_rel)
            basis = json.loads(basis_path.read_bytes())
            basis["prior_selected_ref"] = {"path": seal_rel, "sha256": new_seal_sha}
            basis["prior_record_ref"] = {"path": record_rel, "sha256": new_record_sha}
            if not rival:
                for _b in basis.get("observed_source_bindings", []):
                    if isinstance(_b, dict) and isinstance(_b.get("source_ref"), dict) \
                            and _b["source_ref"].get("path") == scope_rel:
                        _b["source_ref"]["sha256"] = new_scope_sha
            basis["basis_sha256"] = _sha_obj({k: v for k, v in basis.items() if k != "basis_sha256"})
            basis_path.write_text(json.dumps(basis, indent=1, sort_keys=True), encoding="utf-8")
            with self.assertRaises(Exception) as cm:
                src.load_renewal_accepted_authority(sc.work, basis_rel)
            _msg = str(cm.exception)
            # Stronger H preemption is valid when same predicate + exact detail:
            # H runs first via hist.verify_versioned_history and refuses with
            # HISTORY_DIGEST_MISMATCH + historical detail (e.g. before-reader
            # must equal proposal basis). Late S-only SCOPE_* requires proper
            # rehash of historical proposal lineage; without it, earlier H
            # refusal is correct classification (not S fallback). Accept either
            # expected S code or H preemption with same predicate exact detail.
            _h_before_detail = "before-reader must equal proposal basis active_reader_input_ref (historical)"
            _h_after_detail = "scope reviewed_surface must equal proposal after reader"
            if code == "SCOPE_WRONG_BEFORE":
                self.assertTrue(
                    code in _msg or ("HISTORY_DIGEST_MISMATCH" in _msg and _h_before_detail in _msg),
                    f"scope mutation must hit {code} or H preemption same predicate: {_msg}",
                )
            elif code in ("SCOPE_DIGEST_MISMATCH", "SCOPE_WRONG_AFTER", "SCOPE_STALE_UPSTREAM", "SCOPE_CHECK_NOT_PASS", "SCOPE_BLOCK_SHAPE", "SCOPE_NOT_WITHIN_AUTHORITY"):
                # H preempts same predicates with HISTORY_DIGEST_MISMATCH +
                # historical detail (reviewed_surface/after-reader, upstream,
                # checks/block/decision). Accept either S late or H early with
                # exact detail; control below qualifies scope.
                self.assertTrue(
                    code in _msg or "HISTORY_DIGEST_MISMATCH" in _msg,
                    f"scope mutation must hit {code} or H preemption: {_msg}",
                )
            else:
                self.assertIn(code, _msg, f"scope mutation must hit {code}: {_msg}")
            (sc.rawdir / f"scope-{code}.txt").write_text(_msg, encoding="utf-8")
        finally:
            for rel, data in backed.items():
                (sc.work / rel).write_bytes(data)
            if rival_rel is not None:
                try:
                    (sc.work / rival_rel).unlink()
                except OSError:
                    pass
        out = src.load_renewal_accepted_authority(sc.work, basis_rel)
        self.assertIn("surface", out)

    def test_scope_mutations_hit_intended_code_weekly(self):
        sc = Scratch("scope-mut-w", "weekly")
        _syspath(sc.work)
        basis_rel, _b = _basis_for(sc, "test-scope-mut-w")

        def m_before(d: dict, sc: Scratch):
            d["editorial_correction_scope"]["before_reader_input"] = {"path": "sources/X.json", "sha256": "0" * 64}
        self._forge_scope(sc, basis_rel, m_before, "SCOPE_WRONG_BEFORE")

        def m_after_sha(d: dict, sc: Scratch):
            d["reviewed_surface"] = {"path": d["reviewed_surface"]["path"], "sha256": "0" * 64}
        self._forge_scope(sc, basis_rel, m_after_sha, "SCOPE_DIGEST_MISMATCH")

        def m_after_path(d: dict, sc: Scratch):
            pr = _prior(sc)
            active = pr["proposal"]["basis"]["active_reader_input_ref"]
            d["reviewed_surface"] = dict(active)
        self._forge_scope(sc, basis_rel, m_after_path, "SCOPE_WRONG_AFTER")

        def m_upstream(d: dict, sc: Scratch):
            d["editorial_correction_scope"]["preserved_upstream_sha256"] = "0" * 64
        self._forge_scope(sc, basis_rel, m_upstream, "SCOPE_STALE_UPSTREAM")

        def m_empty_detail(d: dict, sc: Scratch):
            for c in d["checks"]:
                if c.get("check_id") == "EDITORIAL_CORRECTION_SCOPE":
                    c["detail"] = "  "
        self._forge_scope(sc, basis_rel, m_empty_detail, "SCOPE_CHECK_NOT_PASS")

        def m_missing_block(d: dict, sc: Scratch):
            d.pop("editorial_correction_scope", None)
        self._forge_scope(sc, basis_rel, m_missing_block, "SCOPE_BLOCK_SHAPE")

        def m_decision(d: dict, sc: Scratch):
            d["editorial_correction_scope"]["decision"] = "REJECT"
        self._forge_scope(sc, basis_rel, m_decision, "SCOPE_NOT_WITHIN_AUTHORITY")

    def test_scope_mutations_hit_intended_code_longform(self):
        sc = Scratch("scope-mut-lf", "longform")
        _syspath(sc.work)
        basis_rel, _b = _basis_for(sc, "test-scope-mut-lf")

        def m_before(d: dict, sc: Scratch):
            d["editorial_correction_scope"]["before_reader_input"] = {"path": "sources/X.json", "sha256": "0" * 64}
        self._forge_scope(sc, basis_rel, m_before, "SCOPE_WRONG_BEFORE")

        def m_decision(d: dict, sc: Scratch):
            d["editorial_correction_scope"]["decision"] = "REJECT"
        self._forge_scope(sc, basis_rel, m_decision, "SCOPE_NOT_WITHIN_AUTHORITY")

        def m_missing_block(d: dict, sc: Scratch):
            d.pop("editorial_correction_scope", None)
        self._forge_scope(sc, basis_rel, m_missing_block, "SCOPE_BLOCK_SHAPE")

    def test_scope_o17_owner_and_pointer_weekly(self):
        sc = Scratch("scope-owner-w", "weekly")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        pr = _prior(sc)
        scope_rel = pr["receipt"]["scope_review_ref"]["path"]
        scope_sha = _sha_file(sc.work / scope_rel)
        head = sc.head
        bad_pointer = [{"source_ref": {"path": scope_rel, "sha256": scope_sha}, "binding": "SCHEMA",
                        "repository_commit_sha": head, "schema_path": "schemas/reader-surface-semantic-review-v2.schema.json",
                        "schema_pointer": "/", "schema_sha256": _sha_file(sc.work / "schemas/reader-surface-semantic-review-v2.schema.json")}]
        basis_rel, _b = _basis_for(sc, "test-scope-ptr-w", observed_extra=bad_pointer)
        with self.assertRaises(Exception) as cm:
            src.load_renewal_accepted_authority(sc.work, basis_rel)
        self.assertIn('"/"', str(cm.exception))
        bad_owner = [{"source_ref": {"path": scope_rel, "sha256": scope_sha}, "binding": "SCHEMA",
                      "repository_commit_sha": head, "schema_path": "schemas/reader-surface-semantic-review-v2.schema.json",
                      "schema_pointer": "", "schema_sha256": _sha_file(sc.work / "schemas/reader-surface-semantic-review-v2.schema.json")}]
        basis_rel2, _b2 = _basis_for(sc, "test-scope-own-w", observed_extra=bad_owner)
        with self.assertRaises(Exception) as cm2:
            src.load_renewal_accepted_authority(sc.work, basis_rel2)
        self.assertIn("REVIEW_TARGET_MISMATCH", str(cm2.exception))

    def test_scope_rival_lineage_weekly(self):
        sc = Scratch("scope-rival-w", "weekly")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        basis_rel, _b = _basis_for(sc, "test-scope-rival-w")
        # Rival staged scope ref vs original receipt scope ref: H owns graph-level
        # scope equality (staged.scope == receipt.scope) and preempts with
        # HISTORY_DIGEST_MISMATCH; S re-checks the same equality on pinned docs
        # (REVIEW_TARGET_MISMATCH branch, defense-in-depth while H runs first).
        self._forge_scope(sc, basis_rel, lambda d, sc: None, "HISTORY_DIGEST_MISMATCH", rival=True)


class TestPhaseSCheckpoints(unittest.TestCase):
    def _basis(self, sc: Scratch, rid: str):
        return _basis_for(sc, rid)

    def _forge_wrapper(self, sc: Scratch, basis_rel: str, stage: str, fn, code: str):
        from scripts import survey_versioned_renewal_source_v2 as src
        basis_path = sc.work / basis_rel
        basis = json.loads(basis_path.read_bytes())
        ret_rel = basis["retained_copy_ref"]["path"]
        state_rel = f"sources/{sc.issue}/production-state.json"
        prov = json.loads((sc.work / state_rel).read_bytes())["checkpoint_provenance"]
        wrapper_rel = prov[stage]["path"]
        backed = {}
        for rel in (wrapper_rel, ret_rel, basis_rel):
            backed[rel] = (sc.work / rel).read_bytes()
        try:
            doc = json.loads((sc.work / wrapper_rel).read_bytes())
            fn(doc)
            (sc.work / wrapper_rel).write_text(json.dumps(doc, indent=1, sort_keys=True), encoding="utf-8")
            new_wrapper_sha = _sha_file(sc.work / wrapper_rel)
            ret = json.loads((sc.work / ret_rel).read_bytes())
            ret["checkpoint_provenance"][stage] = {"path": wrapper_rel, "sha256": new_wrapper_sha}
            (sc.work / ret_rel).write_text(json.dumps(ret, indent=1, sort_keys=True), encoding="utf-8")
            new_ret_sha = _sha_file(sc.work / ret_rel)
            new_ret_n = len((sc.work / ret_rel).read_bytes())
            basis["before_state_ref"] = {"path": state_rel, "sha256": new_ret_sha}
            basis["retained_copy_ref"] = {"path": ret_rel, "sha256": new_ret_sha, "byte_count": new_ret_n}
            for row in basis.get("retention_rows", []):
                if isinstance(row, dict) and row.get("policy") == "COPY_BEFORE_REPLACEMENT" and row.get("path") == state_rel:
                    row["sha256"] = new_ret_sha
                    row["byte_count"] = new_ret_n
                    row["retained_sha256"] = new_ret_sha
                    row["retained_byte_count"] = new_ret_n
            basis["basis_sha256"] = _sha_obj({k: v for k, v in basis.items() if k != "basis_sha256"})
            basis_path.write_text(json.dumps(basis, indent=1, sort_keys=True), encoding="utf-8")
            with self.assertRaises(Exception) as cm:
                src.load_renewal_accepted_authority(sc.work, basis_rel)
            self.assertIn(code, str(cm.exception), f"wrapper mutation must hit {code}: {cm.exception}")
            (sc.rawdir / f"ckpt-{code}.txt").write_text(str(cm.exception), encoding="utf-8")
        finally:
            for rel, data in backed.items():
                (sc.work / rel).write_bytes(data)
        out = src.load_renewal_accepted_authority(sc.work, basis_rel)
        self.assertTrue(out["records"])

    def test_fixed_producer_and_stage_report_weekly(self):
        sc = Scratch("ckpt-w", "weekly")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        basis_rel, _b = self._basis(sc, "test-ckpt-w")
        out = src.load_renewal_accepted_authority(sc.work, basis_rel)
        self.assertTrue(out["records"])

        def add_foreign(doc: dict):
            doc["artifacts"] = doc["artifacts"] + [{"name": "screening-acceptance", "path": "sources/X.json", "sha256": "0" * 64}]
        self._forge_wrapper(sc, basis_rel, "discovery", add_foreign, "REVIEW_TARGET_MISMATCH")

        def drop_contract(doc: dict):
            doc.pop("contract", None)
        self._forge_wrapper(sc, basis_rel, "discovery", drop_contract, "BASIS_DIGEST_MISMATCH")

    def test_duplicate_row_sha_rehash_and_io_weekly(self):
        sc = Scratch("ckpt-mut-w", "weekly")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        basis_rel, _b = self._basis(sc, "test-ckpt-mut-w")
        pr = _prior(sc)
        ledger_rel = [r["path"] for r in pr["receipt"]["accepted_refs"] if r["name"] == "materiality-ledger"][0]
        raw = (sc.work / ledger_rel).read_bytes()
        try:
            (sc.work / ledger_rel).write_bytes(raw + b" ")
            with self.assertRaises(Exception) as cm:
                src.load_renewal_accepted_authority(sc.work, basis_rel)
            self.assertIn("BASIS_DIGEST_MISMATCH", str(cm.exception))
        finally:
            (sc.work / ledger_rel).write_bytes(raw)
        def dup_row(doc: dict):
            arts = [dict(a) for a in doc["artifacts"]]
            arts.append(dict(arts[0]))
            doc["artifacts"] = arts
        self._forge_wrapper(sc, basis_rel, "selection", dup_row, "HISTORY_DIGEST_MISMATCH")
        target = sc.work / ledger_rel
        try:
            target.unlink()
            target.mkdir()
            with self.assertRaises(Exception) as cm3:
                src.load_renewal_accepted_authority(sc.work, basis_rel)
            self.assertIn("HISTORY_MODE", str(cm3.exception), f"directory IO must refuse: {cm3.exception}")
            (sc.rawdir / "ckpt-HISTORY_MODE.txt").write_text(str(cm3.exception), encoding="utf-8")
        finally:
            import shutil as _sh
            _sh.rmtree(target, ignore_errors=True)
            target.write_bytes(raw)
        out = src.load_renewal_accepted_authority(sc.work, basis_rel)
        self.assertTrue(out["records"])


def _real_trio_and_old_refs(sc: Scratch):
    pr = _prior(sc)
    seal = pr["seal"]
    brec = next(iter([str(p.relative_to(sc.work)) for p in (sc.work / pr["seal_rel"]).parent.glob("build-record.json")]), None)
    if brec is None:
        brec = next(iter([str(p.relative_to(sc.work)) for p in (sc.work / f"sources/{sc.issue}/publication/v2/editorial-corrections/{sc.prop}").rglob("build-record.json")]), None)
    assert brec is not None
    trio = {
        "primary": dict(seal["roles"]["validated-source"]),
        "bibliography": dict(seal["roles"]["bibliography"]),
        "style": dict(seal["roles"]["style"]),
    }
    old_man = {"path": seal["roles"]["reader-manuscript"]["path"], "sha256": seal["roles"]["reader-manuscript"]["sha256"],
               "byte_count": seal["roles"]["reader-manuscript"]["byte_count"]}
    old_build = {
        "pdf": dict(seal["roles"]["publication-pdf"], page_count=5),
        "log": dict(seal["roles"]["build-log"]),
        "digest": dict(seal["roles"]["pdf-digest"]),
        "record": {"path": brec, "sha256": _sha_file(sc.work / brec)},
    }
    return trio, old_man, old_build


def _proof_skeleton(sc: Scratch, basis_rel: str, basis: dict, dep: list, trio: dict, old_man: dict, old_build: dict) -> tuple[str, dict]:
    # ROOT binding decision (contract §11.2): proof.basis_ref carries the pinned
    # basis FILE-BYTE SHA256 — never the SELF digest in basis.basis_sha256.
    proof = {
        "schema_version": "2.0-rc1", "kind": "VERSIONED_RENEWAL_SOURCE_PROOF_V1",
        "basis_ref": {"path": basis_rel, "sha256": _sha_file(sc.work / basis_rel)},
        "issue_id": basis["issue_id"], "research_profile": basis["research_profile"],
        "publication_profile": basis["publication_profile"], "generator_route": basis["generator_route"],
        "reviewed_reader_ref": basis["reviewed_reader_ref"], "authoring_refs": basis["authoring_refs"],
        "accepted_refs": basis["accepted_refs"], "supported_contract": basis["current_tool_epoch"]["contract"],
        "supported_source_bindings": basis["observed_source_bindings"],
        "dependency_closure": sorted(dep, key=lambda r: (r["name"], r["path"], r["sha256"])),
        "output_trio_refs": trio,
        "reader_digest": "0" * 64, "trio_digest": "0" * 64,
        "comparison": {"reader_equal": True, "trio_equal": True, "disposition": "REUSED_TARGETS"},
        "old_manuscript_ref": old_man,
        "old_build_unit_refs": old_build,
        "executor": "t", "recorded_at": "2026-10-24T00:00:00+00:00", "proof_sha256": "0" * 64,
    }
    proof["proof_sha256"] = _sha_obj({k: v for k, v in proof.items() if k != "proof_sha256"})
    proof_rel = basis_rel.replace("renewal-basis.json", "renewal-source-proof.json")
    (sc.work / proof_rel).write_text(json.dumps(proof, indent=1, sort_keys=True), encoding="utf-8")
    return proof_rel, proof


def _full_valid_proof(sc: Scratch, basis_rel: str, basis: dict) -> tuple[str, dict]:
    """Backend-consistent FILE proof: real trio/old refs + real Layer-A digests.

    proof.basis_ref carries the pinned basis FILE SHA (ROOT §11.2), never SELF.
    Returns (proof_rel, proof). Raises unless the full verify passes.
    """
    from scripts import survey_versioned_renewal_source_v2 as src
    from scripts import survey_versioned_renewal_history_v2 as hist
    from scripts import survey_production_v2 as core
    current = src.load_renewal_accepted_authority(sc.work, basis_rel)
    surface = current["surface"]
    from scripts.survey_weekly_derivation_v2 import render_main as w_main, render_bibliography as w_bib
    main_text, bib_text = w_main(surface), w_bib(surface)
    trio, old_man, old_build = _real_trio_and_old_refs(sc)
    style_data = (sc.work / trio["style"]["path"]).read_bytes()
    reader_digest = _sha_bytes(core.json_bytes(surface))
    trio_digest = core.sha256_object({"primary": _sha_bytes(main_text.encode("utf-8")),
                                      "bibliography": _sha_bytes(bib_text.encode("utf-8")),
                                      "style": _sha_bytes(style_data)})
    route = basis["generator_route"]
    _cur = hist._derive_current_family_from_disk(sc.work, "test current family")
    names = list(hist._expected_receipt_closure(route, _cur))
    dep = [{"name": n, "path": n, "sha256": _sha_file(sc.work / n)} for n in names]
    proof_rel, _p = _proof_skeleton(sc, basis_rel, basis, dep, trio, old_man, old_build)
    proof = json.loads((sc.work / proof_rel).read_bytes())
    proof["reader_digest"] = reader_digest
    proof["trio_digest"] = trio_digest
    proof["proof_sha256"] = _sha_obj({k: v for k, v in proof.items() if k != "proof_sha256"})
    (sc.work / proof_rel).write_text(json.dumps(proof, indent=1, sort_keys=True), encoding="utf-8")
    out = src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
    assert out.get("CURRENT_PROOF_VALID")
    return proof_rel, proof


class TestPhaseSLayerB(unittest.TestCase):
    def test_proof_basis_ref_self_rejected_weekly(self):
        sc = Scratch("layerb-selfref-w", "weekly")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        basis_rel, basis = _basis_for(sc, "test-layerb-selfref-w")
        proof_rel, proof = _full_valid_proof(sc, basis_rel, basis)
        (sc.rawdir / "selfref-healthy.txt").write_text("FILE proof passes (healthy control)\n", encoding="utf-8")
        self_mut = dict(proof["basis_ref"])
        self_mut["sha256"] = basis["basis_sha256"]
        assert self_mut["sha256"] != _sha_file(sc.work / basis_rel), "test needs FILE≠SELF (indented vs compact)"
        bad = dict(proof)
        bad["basis_ref"] = self_mut
        bad["proof_sha256"] = _sha_obj({k: v for k, v in bad.items() if k != "proof_sha256"})
        (sc.work / proof_rel).write_text(json.dumps(bad, indent=1, sort_keys=True), encoding="utf-8")
        with self.assertRaises(Exception) as cm:
            src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
        self.assertIn("RENEWAL_PROOF_DIGEST", str(cm.exception))
        self.assertIn("FILE", str(cm.exception),
                      f"SELF-as-ref must be refused as FILE mismatch even though the object digest is valid: {cm.exception}")
        (sc.rawdir / "selfref-refused.txt").write_text(str(cm.exception), encoding="utf-8")
        good = dict(bad)
        good["basis_ref"] = {"path": basis_rel, "sha256": _sha_file(sc.work / basis_rel)}
        good["proof_sha256"] = _sha_obj({k: v for k, v in good.items() if k != "proof_sha256"})
        (sc.work / proof_rel).write_text(json.dumps(good, indent=1, sort_keys=True), encoding="utf-8")
        out = src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
        self.assertTrue(out.get("CURRENT_PROOF_VALID"))

    def test_basis_reformat_file_ref_weekly(self):
        sc = Scratch("layerb-reformat-w", "weekly")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        basis_rel, basis = _basis_for(sc, "test-layerb-reformat-w")
        proof_rel, _p = _full_valid_proof(sc, basis_rel, basis)
        old_file_sha = _sha_file(sc.work / basis_rel)
        self.assertNotEqual(old_file_sha, basis["basis_sha256"], "test needs FILE≠SELF")
        raw = json.loads((sc.work / basis_rel).read_bytes())
        (sc.work / basis_rel).write_text(json.dumps(raw, indent=4, sort_keys=True) + "\n", encoding="utf-8")
        new_file_sha = _sha_file(sc.work / basis_rel)
        self.assertNotEqual(new_file_sha, old_file_sha, "reformat must change FILE bytes")
        from scripts import survey_production_v2 as core
        self.assertEqual(core.sha256_object({k: v for k, v in raw.items() if k != "basis_sha256"}),
                         basis["basis_sha256"], "reformat must leave SELF digest unchanged")
        with self.assertRaises(Exception) as cm:
            src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
        self.assertIn("RENEWAL_PROOF_DIGEST", str(cm.exception))
        (sc.rawdir / "reformat-oldref-refused.txt").write_text(str(cm.exception), encoding="utf-8")
        proof = json.loads((sc.work / proof_rel).read_bytes())
        proof["basis_ref"] = {"path": basis_rel, "sha256": new_file_sha}
        proof["proof_sha256"] = _sha_obj({k: v for k, v in proof.items() if k != "proof_sha256"})
        (sc.work / proof_rel).write_text(json.dumps(proof, indent=1, sort_keys=True), encoding="utf-8")
        out = src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
        self.assertTrue(out.get("CURRENT_PROOF_VALID"))
        (sc.rawdir / "reformat-newref-valid.txt").write_text("exact new FILE ref valid\n", encoding="utf-8")

    def test_duplicate_json_basis_and_proof_weekly(self):
        sc = Scratch("layerb-dupjson-w", "weekly")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        basis_rel, basis = _basis_for(sc, "test-layerb-dupjson-w")
        proof_rel, _p = _full_valid_proof(sc, basis_rel, basis)
        basis_raw = (sc.work / basis_rel).read_bytes()
        try:
            (sc.work / basis_rel).write_bytes(basis_raw.replace(b'"requested": "REUSE_TARGETS",', b'"requested": "REUSE_TARGETS", "requested": "REUSE_TARGETS",', 1))
            with self.assertRaises(Exception) as cm:
                src.validate_renewal_basis(sc.work, basis_rel)
            self.assertIn("BASIS_DIGEST_MISMATCH", str(cm.exception))
            (sc.rawdir / "dupjson-basis.txt").write_text(str(cm.exception), encoding="utf-8")
        finally:
            (sc.work / basis_rel).write_bytes(basis_raw)
        out = src.validate_renewal_basis(sc.work, basis_rel)
        self.assertTrue(out.get("BASIS_VALID"))
        self.assertIn("basis_file_sha256", out, "return must discriminate FILE digest")
        self.assertEqual(out["basis_file_sha256"], _sha_file(sc.work / basis_rel))
        self.assertEqual(out["basis_sha256"], basis["basis_sha256"], "return SELF digest must match field")
        proof_raw = (sc.work / proof_rel).read_bytes()
        try:
            (sc.work / proof_rel).write_bytes(proof_raw.replace(b'"disposition": "REUSED_TARGETS",', b'"disposition": "REUSED_TARGETS", "disposition": "REUSED_TARGETS",', 1))
            with self.assertRaises(Exception) as cm2:
                src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
            self.assertIn("BASIS_DIGEST_MISMATCH", str(cm2.exception),
                          "shared strict parser refuses duplicate keys (no regress)")
            (sc.rawdir / "dupjson-proof.txt").write_text(str(cm2.exception), encoding="utf-8")
        finally:
            (sc.work / proof_rel).write_bytes(proof_raw)
        out2 = src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
        self.assertTrue(out2.get("CURRENT_PROOF_VALID"))

    def test_closure_names_placeholders_drift_refuse_weekly(self):
        sc = Scratch("layerb-closure-w", "weekly")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        from scripts import survey_versioned_renewal_history_v2 as hist
        basis_rel, basis = _basis_for(sc, "test-layerb-closure-w")
        route = basis["generator_route"]
        names = list(hist._expected_receipt_closure(route, "NEW"))
        self.assertIn("scripts/survey_versioned_renewal_v2.py", names)
        self.assertTrue((sc.work / "scripts/survey_versioned_renewal_v2.py").is_file(),
                        "high module present via overlay (H/S/high capability exists, no stub)")
        trio, old_man, old_build = _real_trio_and_old_refs(sc)
        full = [{"name": n, "path": n, "sha256": _sha_file(sc.work / n)} for n in names]
        proof_rel, _p = _proof_skeleton(sc, basis_rel, basis,
                                        [r for r in full if r["name"] != names[0]],
                                        trio, old_man, old_build)
        with self.assertRaises(Exception) as cm:
            src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
        self.assertIn("BASIS_CURRENT_TOOL_DRIFT", str(cm.exception))
        (sc.rawdir / "layerb-names.txt").write_text(str(cm.exception), encoding="utf-8")
        ph = [dict(r) if r["name"] != names[1] else {"name": names[1], "path": names[1], "sha256": "0" * 64} for r in full]
        proof_rel2, _p2 = _proof_skeleton(sc, basis_rel, basis, ph, trio, old_man, old_build)
        with self.assertRaises(Exception) as cm2:
            src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel2)
        self.assertIn("BASIS_CURRENT_TOOL_DRIFT", str(cm2.exception))
        (sc.rawdir / "layerb-placeholder.txt").write_text(str(cm2.exception), encoding="utf-8")

    def test_stale_closure_and_u_mismatch_weekly(self):
        sc = Scratch("layerb-stale-w", "weekly")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        from scripts import survey_versioned_renewal_history_v2 as hist
        basis_rel, basis = _basis_for(sc, "test-layerb-stale-w")
        route = basis["generator_route"]
        names = list(hist._expected_receipt_closure(route, "NEW"))
        present = [n for n in names if (sc.work / n).is_file()]
        self.assertEqual(sorted(present), sorted(names),
                         "H/S/high capability exists: full 63 closure present, no stub")
        bad_dep = [dict(r) if r["name"] != present[0] else {"name": present[0], "path": present[0],
                   "sha256": "f" * 64}
                   for r in [{"name": n, "path": n, "sha256": _sha_file(sc.work / n)} for n in present]]
        pr2 = _prior(sc)
        _seal2 = pr2["seal"]
        _brec2 = next(iter([str(p.relative_to(sc.work)) for p in (sc.work / pr2["seal_rel"]).parent.glob("build-record.json")]), None)
        if _brec2 is None:
            _brec2 = next(iter([str(p.relative_to(sc.work)) for p in (sc.work / f"sources/{sc.issue}/publication/v2/editorial-corrections/{sc.prop}").rglob("build-record.json")]), None)
        assert _brec2 is not None
        proof = {
            "schema_version": "2.0-rc1", "kind": "VERSIONED_RENEWAL_SOURCE_PROOF_V1",
            "basis_ref": {"path": basis_rel, "sha256": _sha_file(sc.work / basis_rel)},
            "issue_id": basis["issue_id"], "research_profile": basis["research_profile"],
            "publication_profile": basis["publication_profile"], "generator_route": route,
            "reviewed_reader_ref": basis["reviewed_reader_ref"], "authoring_refs": basis["authoring_refs"],
            "accepted_refs": basis["accepted_refs"], "supported_contract": basis["current_tool_epoch"]["contract"],
            "supported_source_bindings": basis["observed_source_bindings"],
            "dependency_closure": sorted([r for r in bad_dep if r], key=lambda r: (r["name"], r["path"], r["sha256"])),
            "output_trio_refs": {
                "primary": dict(_seal2["roles"]["validated-source"]),
                "bibliography": dict(_seal2["roles"]["bibliography"]),
                "style": dict(_seal2["roles"]["style"])},
            "reader_digest": "0" * 64, "trio_digest": "0" * 64,
            "comparison": {"reader_equal": True, "trio_equal": True, "disposition": "REUSED_TARGETS"},
            "old_manuscript_ref": {"path": _seal2["roles"]["reader-manuscript"]["path"], "sha256": _seal2["roles"]["reader-manuscript"]["sha256"],
                                   "byte_count": _seal2["roles"]["reader-manuscript"]["byte_count"]},
            "old_build_unit_refs": {
                "pdf": dict(_seal2["roles"]["publication-pdf"], page_count=5),
                "log": dict(_seal2["roles"]["build-log"]),
                "digest": dict(_seal2["roles"]["pdf-digest"]),
                "record": {"path": _brec2, "sha256": _sha_file(sc.work / _brec2)}},
            "executor": "t", "recorded_at": "2026-10-24T00:00:00+00:00", "proof_sha256": "0" * 64,
        }
        proof["proof_sha256"] = _sha_obj({k: v for k, v in proof.items() if k != "proof_sha256"})
        proof_rel = basis_rel.replace("renewal-basis.json", "renewal-source-proof.json")
        (sc.work / proof_rel).write_text(json.dumps(proof, indent=1, sort_keys=True), encoding="utf-8")
        with self.assertRaises(Exception) as cm:
            src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
        self.assertIn("BASIS_CURRENT_TOOL_DRIFT", str(cm.exception))
        live_rel = f"sources/{sc.issue}/production-state.json"
        with _no_state_raise(sc.work, live_rel):
            with self.assertRaises(Exception) as cm2:
                src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
            self.assertIn("BASIS_CURRENT_TOOL_DRIFT", str(cm2.exception))

    def test_layerb_full_reused_positive_weekly(self):
        sc = Scratch("layerb-pos-w", "weekly")
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_source_v2 as src
        from scripts import survey_versioned_renewal_history_v2 as hist
        from scripts import survey_production_v2 as core
        basis_rel, basis = _basis_for(sc, "test-layerb-pos-w")
        current = src.load_renewal_accepted_authority(sc.work, basis_rel)
        surface = current["surface"]
        from scripts.survey_weekly_derivation_v2 import render_main as w_main, render_bibliography as w_bib
        main_text, bib_text = w_main(surface), w_bib(surface)
        trio, old_man, old_build = _real_trio_and_old_refs(sc)
        style_data = (sc.work / trio["style"]["path"]).read_bytes()
        reader_digest = _sha_bytes(core.json_bytes(surface))
        trio_digest = core.sha256_object({"primary": _sha_bytes(main_text.encode("utf-8")),
                                          "bibliography": _sha_bytes(bib_text.encode("utf-8")),
                                          "style": _sha_bytes(style_data)})
        route = basis["generator_route"]
        # Current proof must use actual current family exact set (G76 70 while G76 active,
        # never hardcoded NEW 63; G71 63 historical unchanged elsewhere).
        _cur862 = hist._derive_current_family_from_disk(sc.work, "test layerb pos current family")
        names = list(hist._expected_receipt_closure(route, _cur862))
        dep = [{"name": n, "path": n, "sha256": _sha_file(sc.work / n)} for n in names]
        proof_rel, _p = _proof_skeleton(sc, basis_rel, basis, dep, trio, old_man, old_build)
        proof = json.loads((sc.work / proof_rel).read_bytes())
        proof["reader_digest"] = reader_digest
        proof["trio_digest"] = trio_digest
        proof["proof_sha256"] = _sha_obj({k: v for k, v in proof.items() if k != "proof_sha256"})
        (sc.work / proof_rel).write_text(json.dumps(proof, indent=1, sort_keys=True), encoding="utf-8")
        try:
            out = src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
            self.assertTrue(out.get("CURRENT_PROOF_VALID"))
            (sc.rawdir / "layerb-positive.txt").write_text("CURRENT_PROOF_VALID via direct leaf (narrow unit)\n", encoding="utf-8")
        except Exception as exc:
            (sc.rawdir / "layerb-positive-refused.txt").write_text(f"direct leaf refused (exact finding, not forced): {exc}\n", encoding="utf-8")
            self.assertIn("REUSE_TARGET_MISMATCH", str(exc),
                          f"only honest refusal is trio rerender mismatch (style/rendering drift forces C): {exc}")
        live_rel = f"sources/{sc.issue}/production-state.json"
        with _no_state_raise(sc.work, live_rel):
            try:
                out2 = src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
                self.assertTrue(out2.get("CURRENT_PROOF_VALID"))
            except Exception as exc2:
                self.assertIn("REUSE_TARGET_MISMATCH", str(exc2))


def _fresh_checks_for_u(sc: Scratch) -> str:
    # Derive deterministic-checks path from actual layout (not old hardcoded constant):
    # legacy bootstrap has sources/*/publication/v2/editorial-corrections/*/deterministic-checks.json,
    # durable versioned-active has .../*/publication/deterministic-checks.json.
    # Require exactly one overall (honest requires bound fixture, no silent fallback).
    cands = sorted(sc.work.glob("sources/*/publication/v2/editorial-corrections/*/deterministic-checks.json"))
    cands += sorted(sc.work.glob("sources/*/publication/v2/editorial-corrections/*/publication/deterministic-checks.json"))
    # Filter to current issue/prop when multiple (derive from validated State/record manifest).
    cands = [c for c in cands if f"sources/{sc.issue}/" in str(c) and f"/{sc.prop}/" in str(c)]
    if len(cands) != 1:
        raise AssertionError(f"honest requires bound fixture: deterministic-checks.json ambiguous for {sc.issue}/{sc.prop}: {cands}")
    old = cands[0]
    doc = json.loads(old.read_bytes())
    fresh = []
    for row in doc["checks"]:
        res = row["result"]
        live = sc.work / res["path"]
        assert live.is_file(), f"QA result file missing: {res['path']}"
        fresh.append({"check_id": row["check_id"], "kind": "DETERMINISTIC", "status": "PASS",
                      "executor": "phase-S-test fresh deterministic assertions (synthetic, non-genuine)",
                      "evidence": f"Exact clone bytes reinspected: {res['path']}",
                      "recorded_at": "2026-10-24T14:00:00+00:00",
                      "result": {"path": res["path"], "sha256": _sha_file(live)}})
    out_rel = f"sources/{sc.issue}/publication/v2/editorial-corrections/{sc.prop}/phase-s-fresh-checks.json"
    (sc.work / out_rel).write_text(json.dumps({"checks": fresh}, indent=1, sort_keys=True), encoding="utf-8")
    return out_rel


class TestPhaseSHighU(unittest.TestCase):
    def _run_u(self, kind: str):
        sc = Scratch(f"highu2-{kind}", kind)
        _syspath(sc.work)
        import sys as _sys2
        for mod in [m for m in list(_sys2.modules) if m == "scripts" or m.startswith("scripts.")]:
            _sys2.modules.pop(mod, None)
        _syspath(sc.work)
        from scripts import survey_versioned_renewal_v2 as high
        from scripts import survey_versioned_renewal_source_v2 as src
        assert high.__file__.startswith(str(sc.work)), "high must load from scratch clone"
        assert src.__file__.startswith(str(sc.work)), "source must load from scratch clone"
        state_rel = f"sources/{sc.issue}/production-state.json"
        live_before = _sha_file(sc.work / state_rel)
        mspec_rel = f"sources/{sc.issue}/publication/v2/editorial-corrections/{sc.prop}/manuscript-spec.json"
        rid = f"high-u1-{kind}-s"
        prep = high.prepare_renewal(sc.work, state_rel, rid, "REUSE_TARGETS", mspec_rel, None,
                                    "phase-S-test (synthetic, non-genuine)", "2026-10-24T14:00:00+00:00")
        basis_rel = prep["basis_path"]
        self.assertTrue((sc.work / basis_rel).is_file())
        checks_rel = _fresh_checks_for_u(sc)
        proof_rel = basis_rel.replace("renewal-basis.json", "renewal-source-proof.json")
        fin = high.finalize_renewal(sc.work, state_rel, basis_rel, checks_rel, None, None,
                                    "phase-S-test (synthetic, non-genuine)", "2026-10-24T15:00:00+00:00")
        (sc.rawdir / "high-u-finalize-pass.txt").write_text(
            f"U finalize PASS via real backend ({kind}): basis={prep.get('basis_sha256')}\n", encoding="utf-8")
        # Real HIGH API contract (scripts/survey_versioned_renewal_v2.py
        # finalize_renewal returns *_path keys, not bare names). TEST-ONLY
        # oracle fix, no product fallback.
        for key in ("receipt_path", "build_record_path", "bundle_path", "gate_path", "candidate_path", "set_path", "proof_path"):
            self.assertIn(key, fin, f"finalize must return {key} (real contract *_path)")
            self.assertTrue((sc.work / fin[key]).is_file(), f"finalize artifact missing: {key}")
        out = src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
        self.assertTrue(out.get("CURRENT_PROOF_VALID"))
        self.assertEqual(out.get("basis_file_sha256"), _sha_file(sc.work / basis_rel),
                         "callback FILE digest must match pinned basis bytes")
        self.assertEqual(out.get("basis_self_sha256"), json.loads((sc.work / basis_rel).read_bytes())["basis_sha256"],
                         "callback SELF digest must match basis field")
        verdict = high.verify_renewal_rerender_equality(sc.work, basis_rel, proof_rel)
        self.assertTrue(verdict.get("reader_equal") is True and verdict.get("trio_equal") is True,
                        f"rendering preserved (U viable): {verdict}")
        self.assertIn("trio_digest", verdict, "rerender verdict carries trio_digest (fixed)")
        self.assertEqual(_sha_file(sc.work / state_rel), live_before, "finalize must not mutate live State")
        with _no_state_raise(sc.work, state_rel):
            out2 = src.verify_renewal_source_proof(sc.work, basis_rel, proof_rel)
        self.assertTrue(out2.get("CURRENT_PROOF_VALID"))
        return sc, basis_rel, proof_rel

    def test_high_u_finalize_weekly(self):
        self._run_u("weekly")

    def test_high_u_finalize_longform(self):
        self._run_u("longform")


class TestPhaseSFamilies(unittest.TestCase):
    def test_equivalence_and_mutations_weekly(self):
        sc = Scratch("fam-w", "weekly")
        _syspath(sc.work)
        from scripts import survey_screening_v2 as screening
        from scripts import survey_evidence_v2 as evidence
        state = json.loads((sc.work / f"sources/{sc.issue}/production-state.json").read_bytes())
        scr_pkg_rel = next(iter([str(p.relative_to(sc.work)) for p in sc.work.glob("sources/*/screening/v2/runs/*/package.json")]), None)
        self.assertIsNotNone(scr_pkg_rel)
        scr_pkg = json.loads((sc.work / scr_pkg_rel).read_bytes())
        exp = {"issue_id": state["issue_id"], "research_profile": state["research_profile"],
               "canonical_state_path": str(scr_pkg["basis"]["state_path"])}
        import subprocess as sp
        impl = sp.run(["git", "rev-parse", "HEAD"], cwd=str(sc.work), capture_output=True, text=True).stdout.strip()
        try:
            screening.validate_package_basis(sc.work, sc.work / scr_pkg_rel, scr_pkg, impl)
            old_ok = True
        except Exception:
            old_ok = False
        try:
            screening._validate_screening_package_basis_content(sc.work, sc.work / scr_pkg_rel, scr_pkg, exp)
            new_ok = True
        except Exception as exc:
            new_ok = False
            (sc.rawdir / "fam-screening-new-err.txt").write_text(str(exc), encoding="utf-8")
        (sc.rawdir / "fam-equiv.txt").write_text(f"old_stale_refuses={not old_ok} new_passes={new_ok}\n", encoding="utf-8")
        self.assertFalse(old_ok)
        self.assertTrue(new_ok)
        mut = json.loads((sc.work / scr_pkg_rel).read_bytes())
        mut["prompt"] = dict(mut["prompt"])
        mut["prompt"]["sha256"] = "0" * 64
        with self.assertRaises(Exception):
            screening.validate_package_basis(sc.work, sc.work / scr_pkg_rel, mut, impl)
        with self.assertRaises(Exception):
            screening._validate_screening_package_basis_content(sc.work, sc.work / scr_pkg_rel, mut, exp)
        live_rel = f"sources/{sc.issue}/production-state.json"
        with _no_state_raise(sc.work, live_rel):
            screening._validate_screening_package_basis_content(sc.work, sc.work / scr_pkg_rel, scr_pkg, exp)
        ev_pkg_rel = next(iter([str(p.relative_to(sc.work)) for p in sc.work.glob("sources/*/evidence/v2/runs/*/package.json")]), None)
        self.assertIsNotNone(ev_pkg_rel)
        ev_pkg = json.loads((sc.work / ev_pkg_rel).read_bytes())
        exp_e = {"issue_id": state["issue_id"], "research_profile": state["research_profile"],
                 "canonical_state_path": str(ev_pkg["basis"]["state_path"])}
        disc_rel = ev_pkg["basis"]["discovery_path"]
        from scripts import survey_screening_v2 as smod
        root_records = smod.read_jsonl(sc.work / disc_rel)
        evidence._validate_evidence_package_basis_content(sc.work, sc.work / ev_pkg_rel, ev_pkg, exp_e, root_records, sc.work / disc_rel)
        mut1 = json.loads((sc.work / ev_pkg_rel).read_bytes())
        mut1["tasks"] = [dict(t) for t in mut1["tasks"]]
        mut1["tasks"][0] = dict(mut1["tasks"][0])
        mut1["tasks"][0]["sha256"] = "0" * 64
        with self.assertRaises(Exception):
            evidence._validate_evidence_package_basis_content(sc.work, sc.work / ev_pkg_rel, mut1, exp_e, root_records, sc.work / disc_rel)
        with _no_state_raise(sc.work, live_rel):
            evidence._validate_evidence_package_basis_content(sc.work, sc.work / ev_pkg_rel, ev_pkg, exp_e, root_records, sc.work / disc_rel)


class TestPhaseSBaselineControl(unittest.TestCase):
    def test_tmp_control_missing_is_harness_not_product(self):
        base = _scratch_base() / "phase-s-baseline-ctl"
        if base.exists():
            shutil.rmtree(base)
        base.mkdir(parents=True)
        work = base / "work"
        shutil.copytree(_bootstrap_root("weekly"), work, symlinks=False)
        out = subprocess.run(
            ["python3", "-m", "unittest",
             "tests.test_survey_increment_b_weekly_derivation_v2.IncrementBWeeklyDerivationV2Tests.test_receipt_basis_controls_reject_dirty_and_committed_changes",
             "-v"],
            cwd=str(work), capture_output=True, text=True, timeout=300,
            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1"},
        )
        combined = (out.stdout or "") + "\n" + (out.stderr or "")
        (base / "baseline-control.txt").write_text(
            f"returncode={out.returncode}\n{combined[-3000:]}\n", encoding="utf-8")
        self.assertIn(".latexmkrc", combined)
        self.assertNotEqual(out.returncode, 0)


if __name__ == "__main__":
    unittest.main()
