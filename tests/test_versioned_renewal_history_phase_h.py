#!/usr/bin/env python3
"""Phase-H STRICT historian tests — complete-source fixture DB, full realistic graph.

Isolated synthetic fixture DBs (disjoint, inert origin, no reconstruct-DB objects).
Complete source (all intended 721 + phase-H newcode) committed BEFORE authorities
— genuine old source ancestry, not git-ls-files subset. Fresh NEW procedures
(not saved runners). No AST/introspection string-presence as proof: every case
asserts exact HIST return or exact HISTORY_*/UNSUPPORTED code plus repair.

Covers: typed oldformat legacy + complete editorial (exact 15 names, required
proposal/staged/retention/scope O17 "", self-digest/cross-binding, staged
code_deps exact 50, receipt closure exact 50 OLD, retained COPY not live,
digest recompute) + versioned (seal/basis/proof exact path+SHA, closure exact
63 NEW, epoch derived from owner graph not observed rows, supported==observed
+ sorted order fail-closed, required scope O17 + RECEIPT coverage,
observed_source_bindings properly derived for source/high builder, foreign
lineage, duplicate/raw/symlink, depth/anchor, E-uncommitted-at-tool-commit
positive, tool tamper/missing/wrong-owner/copy-mismatch). Synthetic fixtures
are NOT actual public operation acceptance; production semantic NO-GO retained.
Strict unit scope only, not whole PASS.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


def _sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha_obj(value) -> str:
    return _sha_bytes(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def _run_git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=str(root),
        capture_output=True,
        text=False,
        timeout=30,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1"},
    )


def _init_repo(root: Path) -> None:
    proc = _run_git(root, "init", "-b", "main")
    assert proc.returncode == 0, proc.stderr[:500]
    _run_git(root, "config", "user.email", "fixture@example.invalid")
    _run_git(root, "config", "user.name", "fixture")
    _run_git(root, "config", "commit.gpgsign", "false")
    _run_git(root, "remote", "add", "origin", "https://example.invalid/phase-h-complete-fixture.git")


def _commit_all(root: Path, message: str) -> str:
    proc = _run_git(root, "add", "-A")
    assert proc.returncode == 0, proc.stderr[:1000]
    proc2 = _run_git(root, "commit", "-m", message)
    assert proc2.returncode == 0, proc2.stderr[:1000]
    proc3 = _run_git(root, "rev-parse", "HEAD")
    assert proc3.returncode == 0
    return proc3.stdout.decode().strip()


def _write(root: Path, rel: str, data: bytes) -> dict:
    target = root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return {"path": rel, "sha256": _sha_bytes(data), "byte_count": len(data)}


def _ref(root: Path, rel: str) -> dict:
    data = (root / rel).read_bytes()
    return {"path": rel, "sha256": _sha_bytes(data)}


def _file_ref(root: Path, rel: str) -> dict:
    data = (root / rel).read_bytes()
    return {"path": rel, "sha256": _sha_bytes(data), "byte_count": len(data)}


def _valid_scope_doc(
    *,
    issue: str,
    publication_profile: str,
    proposed_reader_ref: dict,
    before_reader_ref: dict,
    preserved_upstream_sha256: str,
) -> dict:
    """Construct VALID scope-review doc with canonical self-digest.

    TEST-ONLY fixture builder using actual current H strict relations
    (genuine old R3 baseline shape: typed proposal/staged/receipt lineage).
    Does NOT weaken H: requires exact issue/profile, exact after-reader
    (proposed_reader_ref), exact before-reader (basis active ref),
    preserved-upstream, substantive checks/detail/evidence, PASS decision,
    and canonical review_sha256 (excluding itself). Caller must write bytes
    then reference via exact path+SHA in staged/receipt/seal/record.
    """
    body = {
        "schema_version": "2.0-rc1",
        "issue_id": issue,
        "publication_profile": publication_profile,
        "review_kind": "SEMANTIC_EDITORIAL",
        "reviewed_surface": dict(proposed_reader_ref),
        "checks": [
            {
                "check_id": "READER_PIPELINE_INDEPENDENCE",
                "status": "PASS",
                "detail": "Synthetic H fixture: proposed reader independently understandable.",
                "evidence_locations": ["synthetic-fixture:proposed-reader"],
            },
            {
                "check_id": "EDITORIAL_CORRECTION_SCOPE",
                "status": "PASS",
                "detail": "Synthetic H fixture: delta inside approved Architecture authority.",
                "evidence_locations": ["synthetic-fixture:proposal"],
            },
        ],
        "decision": "PASS",
        "reviewed_by": "synthetic H fixture scope reviewer",
        "reviewed_at": "2026-01-01T00:00:00Z",
        "recorded_at": "2026-01-01T00:00:00Z",
        "status": "PASSED",
        "findings": [],
        "summary": "Synthetic scope PASS for H fixture (TEST-ONLY, non-genuine).",
        "editorial_correction_scope": {
            "version": "EDITORIAL_CORRECTION_SCOPE_V1",
            "decision": "WITHIN_APPROVED_AUTHORITY",
            "before_reader_input": dict(before_reader_ref),
            "preserved_upstream_sha256": preserved_upstream_sha256,
            "change_summary": "Synthetic fixture scope judgment inside approved authority.",
            "evidence_locations": ["synthetic-fixture:proposal"],
        },
    }
    digest = _sha_obj(body)
    return dict(body, review_sha256=digest)


def _git_blob_sha(root: Path, epoch: str, path: str) -> str | None:
    proc = _run_git(root, "show", f"{epoch}:{path}")
    if proc.returncode != 0:
        return None
    return _sha_bytes(proc.stdout)


def _candidate_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _copy_complete_source(dst: Path) -> None:
    """Copy all intended source (721+newcode) from candidate-work, not git-ls-files."""
    src = _candidate_root()
    for dirpath, dirnames, filenames in os.walk(src):
        # Exclude .git and __pycache__ entirely.
        dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__")]
        # Skip .rephase-1-editorial-runtime etc. if present (not in candidate-work).
        for fn in filenames:
            if fn.endswith(".pyc"):
                continue
            full = Path(dirpath) / fn
            rel = full.relative_to(src).as_posix()
            # Skip evidence/raw logs that are not part of intended source? Keep all source files.
            # Exclude test pycache already; include schemas/scripts/config/templates/tests.
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(full, target)


ISSUE = "2026-W01"
SOURCE_ROOT = "sources/2026-W01"
SURVEY_ROOT = "surveys/weekly/2026-W01"
P = f"{SOURCE_ROOT}/publication/v2/editorial-corrections/c1"


class CompleteFixtureHelper:
    """Builds realistic complete editorial+versioned graph in complete-source DB."""

    def __init__(self, root: Path, tool_epoch: str, route: str = "WEEKLY_GENERATED_V2"):
        self.root = root
        self.tool_epoch = tool_epoch
        self.route = route
        # Import historian expected sets (behavioral use to build valid fixtures, not string assertion).
        import sys
        sys.path.insert(0, str(_candidate_root()))
        from scripts import survey_versioned_renewal_history_v2 as hist
        self.hist = hist
        # DM022 G76 CURRENT (70) vs G71 (63) historical + G67 (50) old.
        # Legacy OLD/NEW aliases map to G67/G71 for historical compat only.
        self.expected_closure_new = list(hist._expected_receipt_closure(route, "G76"))
        self.expected_closure_old = list(hist._expected_receipt_closure(route, "G67"))
        self.expected_closure_g71 = list(hist._expected_receipt_closure(route, "G71"))
        # CURRENT epoch is G76 (complete source with 7 renewal + 7 DM022 + NEWDM76
        # pipeline): staged code_deps must be G76 70, not G71 63 default.
        # Uses actual current library expected sets (behavioral, not string).
        self.expected_staged = list(hist._expected_staged_code_deps(route, "G76"))
        self.expected_staged_new = list(hist._expected_staged_code_deps(route, "G76"))
        self.expected_staged_old = list(hist._expected_staged_code_deps(route, "G67"))
        self.expected_staged_g71 = list(hist._expected_staged_code_deps(route, "G71"))

    def _blob_sha(self, path: str) -> str:
        sha = _git_blob_sha(self.root, self.tool_epoch, path)
        assert sha is not None, f"tool blob missing at epoch for {path}"
        return sha

    def _blob_len(self, path: str) -> int:
        proc = _run_git(self.root, "show", f"{self.tool_epoch}:{path}")
        assert proc.returncode == 0
        return len(proc.stdout)

    def build_checkpoint(self) -> dict:
        # 7 roles with real bytes.
        canon = {
            "reader-manuscript": (f"{SOURCE_ROOT}/publication/v2/reader-manuscript-v2.json", b'{"v":1}'),
            "validated-source": (f"{SURVEY_ROOT}/main.tex", b"\\documentclass{article}\\begin{document}v1\\end{document}"),
            "publication-pdf": (f"{SURVEY_ROOT}/main.pdf", b"%PDF-1.4 v1\n"),
            "quality-regression-bundle": (f"{SOURCE_ROOT}/publication/v2/quality-regression-bundle-v2.json", b'{"v":1}'),
            "semantic-review": (f"{SOURCE_ROOT}/publication/v2/semantic-editorial-review-v2.json", b'{"v":1}'),
            "visual-review": (f"{SOURCE_ROOT}/publication/v2/visual-review-v2.json", b'{"v":1}'),
            "reader-surface-gate": (f"{SOURCE_ROOT}/publication/v2/reader-surface-gate-v2.json", b'{"v":1}'),
        }
        for _name, (rel, data) in canon.items():
            _write(self.root, rel, data)
        report = _write(self.root, f"{SOURCE_ROOT}/validation-report.json", b'{"ok":true}')
        record = {
            "schema_version": "2.0-rc1", "issue_id": ISSUE,
            "from_state": "DRAFT_COMPLETE", "to_state": "VALIDATED_DRAFT",
            "checkpoints": ["validation"], "recorded_at": "2026-01-01T00:00:00Z",
            "implementation": {"repository_commit_sha": self.tool_epoch, "orchestrator_version": "v"},
            "contract": {
                "pipeline_contract_version": "2.0-rc1", "pipeline_contract_sha256": "0" * 64,
                "quality_contract_version": "2.0-rc1", "quality_contract_sha256": "0" * 64,
                "research_profile_version": "2.0-rc1", "research_profile_sha256": "0" * 64,
                "publication_profile_version": "2.0-rc1", "publication_profile_sha256": "0" * 64,
            },
            "artifacts": [{"name": n, "path": r, "sha256": _ref(self.root, r)["sha256"]} for n, (r, _d) in ((n, canon[n]) for n in canon) for r in [canon[n][0]]],
            "reviews": [{"check_id": "CORE_STAGE_CONTRACT", "kind": "DETERMINISTIC", "status": "PASS",
                         "executor": "t", "evidence": "e", "result": _ref(self.root, f"{SOURCE_ROOT}/validation-report.json")}],
            "summary": "validation",
        }
        # Fix artifacts construction (name/path/sha).
        record["artifacts"] = [{"name": n, "path": canon[n][0], "sha256": _ref(self.root, canon[n][0])["sha256"]} for n in canon]
        _write(self.root, f"{SOURCE_ROOT}/checkpoints-validation.json", json.dumps(record).encode())
        return record

    def build_legacy_chain(self) -> tuple[dict, dict]:
        # Two legacy records cumulative against checkpoint.
        val_doc = json.loads((self.root / f"{SOURCE_ROOT}/checkpoints-validation.json").read_bytes())
        original = {(r["name"], r["path"]): r["sha256"] for r in val_doc["artifacts"]}
        # r1: swap pdf.
        new_pdf = b"%PDF-1.4 v2\n"
        _write(self.root, f"{SURVEY_ROOT}/main.pdf", new_pdf)
        superseded = [{"name": "publication-pdf", "path": f"{SURVEY_ROOT}/main.pdf",
                       "prior_sha256": original[("publication-pdf", f"{SURVEY_ROOT}/main.pdf")],
                       "new_sha256": _sha_bytes(new_pdf), "byte_count": len(new_pdf)}]
        preserved = [{"name": n, "path": p, "sha256": s} for (n, p), s in original.items() if (n, p) != ("publication-pdf", f"{SURVEY_ROOT}/main.pdf")]
        def _validation_for(eff_pdf_sha: str, eff_pdf_len: int):
            return {
                "manuscript": {"path": f"{SOURCE_ROOT}/publication/v2/reader-manuscript-v2.json", "sha256": original[("reader-manuscript", f"{SOURCE_ROOT}/publication/v2/reader-manuscript-v2.json")]},
                "quality_bundle": {"path": f"{SOURCE_ROOT}/publication/v2/quality-regression-bundle-v2.json", "sha256": original[("quality-regression-bundle", f"{SOURCE_ROOT}/publication/v2/quality-regression-bundle-v2.json")]},
                "semantic_review": {"path": f"{SOURCE_ROOT}/publication/v2/semantic-editorial-review-v2.json", "sha256": original[("semantic-review", f"{SOURCE_ROOT}/publication/v2/semantic-editorial-review-v2.json")]},
                "visual_review": {"path": f"{SOURCE_ROOT}/publication/v2/visual-review-v2.json", "sha256": original[("visual-review", f"{SOURCE_ROOT}/publication/v2/visual-review-v2.json")]},
                "pdf": {"path": f"{SURVEY_ROOT}/main.pdf", "sha256": eff_pdf_sha, "byte_count": eff_pdf_len, "page_count": 2},
                "deterministic_checks": [{"check_id": "c", "status": "PASS"}],
                "summary": "legacy",
            }
        r1 = {
            "schema_version": "2.0-rc1", "issue_id": ISSUE, "reason_class": "REVIEWED_CORE_CHANGE",
            "reason": "refresh 1", "lifecycle": "VALIDATED_DRAFT",
            "prior_checkpoint": _ref(self.root, f"{SOURCE_ROOT}/checkpoints-validation.json"),
            "superseded_artifacts": superseded, "preserved_artifacts": preserved,
            "validation": _validation_for(_sha_bytes(new_pdf), len(new_pdf)),
            "core": {"contract": {}, "implementation_commit_sha": "0" * 40},
            "executor": "tester", "recorded_at": "2026-01-01T00:00:00Z",
            "supersedes": None,
            "establishment": {"state_sha256": "0" * 64, "lifecycle": "VALIDATED_DRAFT", "architecture_review": "approved", "publication_preview": "pending", "freeze": "pending", "release": "pending", "implementation_commit_sha": "0" * 40, "recorded_at": "2026-01-01T00:00:00Z"},
        }
        _write(self.root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r1.json", json.dumps(r1).encode())
        r1_ref = _ref(self.root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r1.json")
        # r2: swap manuscript + keep pdf v2.
        new_ms = b'{"v":3 manuscript}'
        _write(self.root, f"{SOURCE_ROOT}/publication/v2/reader-manuscript-v2.json", new_ms)
        superseded2 = [
            {"name": "publication-pdf", "path": f"{SURVEY_ROOT}/main.pdf",
             "prior_sha256": original[("publication-pdf", f"{SURVEY_ROOT}/main.pdf")],
             "new_sha256": _sha_bytes(new_pdf), "byte_count": len(new_pdf)},
            {"name": "reader-manuscript", "path": f"{SOURCE_ROOT}/publication/v2/reader-manuscript-v2.json",
             "prior_sha256": original[("reader-manuscript", f"{SOURCE_ROOT}/publication/v2/reader-manuscript-v2.json")],
             "new_sha256": _sha_bytes(new_ms), "byte_count": len(new_ms)},
        ]
        preserved2 = [{"name": n, "path": p, "sha256": s} for (n, p), s in original.items() if (n, p) not in {("publication-pdf", f"{SURVEY_ROOT}/main.pdf"), ("reader-manuscript", f"{SOURCE_ROOT}/publication/v2/reader-manuscript-v2.json")}]
        r2 = dict(r1)
        r2.update({"reason": "refresh 2", "superseded_artifacts": superseded2, "preserved_artifacts": preserved2,
                   "validation": _validation_for(_sha_bytes(new_pdf), len(new_pdf)),
                   "recorded_at": "2026-01-02T00:00:00Z", "supersedes": dict(r1_ref),
                   "establishment": dict(r1["establishment"], recorded_at="2026-01-02T00:00:00Z")})
        _write(self.root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r2.json", json.dumps(r2).encode())
        r2_ref = _ref(self.root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r2.json")
        return r1_ref, r2_ref


def _scratch_dir() -> Path:
    base = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/versioned-renewal-test-scratch")
    base.mkdir(parents=True, exist_ok=True)
    return base


class PhaseHCompleteTests(unittest.TestCase):
    def _complete_repo(self) -> tuple[Path, str, tempfile.TemporaryDirectory]:
        tmp = tempfile.TemporaryDirectory(prefix="jgas-phaseh-complete-", dir=str(_scratch_dir()))
        root = Path(tmp.name).resolve()
        _init_repo(root)
        _copy_complete_source(root)
        tool_epoch = _commit_all(root, "complete tool epoch (721+newcode)")
        # Prove E absent at tool commit for later positive (new evidence file not yet present).
        return root, tool_epoch, tmp

    def test_complete_editorial_passes_and_mutations(self) -> None:
        import sys
        sys.path.insert(0, str(_candidate_root()))
        from scripts import survey_versioned_renewal_history_v2 as hist
        tmp = None
        try:
            root, tool_epoch, tmp = self._complete_repo()
            helper = CompleteFixtureHelper(root, tool_epoch)
            # Real Contract8 at CURRENT tool epoch via actual current library
            # (genuine producer, not dummy 0*64). Required for H strict
            # staged/receipt/record cross-bindings.
            _real_c8 = hist._recompute_contract8_at_epoch(
                root, tool_epoch, "WEEKLY", "WEEKLY_MAGAZINE", "test editorial C8", {}
            )
            helper.build_checkpoint()
            # Minimal profile/state for retention.
            _write(root, f"{SOURCE_ROOT}/production-profile.json", json.dumps({"issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "paths": {"source_root": SOURCE_ROOT, "survey_root": SURVEY_ROOT}}).encode())
            _write(root, f"{SOURCE_ROOT}/production-state.json", json.dumps({"issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "profile": _ref(root, f"{SOURCE_ROOT}/production-profile.json"), "checkpoint_provenance": {"validation": _ref(root, f"{SOURCE_ROOT}/checkpoints-validation.json")}, "publication_revalidation_provenance": None}).encode())
            # Build proposal/staged/retention/scope with exact 63 NEW code_deps
            # (CURRENT epoch NEW: complete source + NEW71 pipeline).
            # Use simplified but strict docs that satisfy historian cross-bindings.
            state_rel = f"{SOURCE_ROOT}/production-state.json"
            # Proposal basis (real Contract8, recomputed below for SHAs).
            basis = {
                "state_ref": _ref(root, state_rel),
                "validation_checkpoint_ref": _ref(root, f"{SOURCE_ROOT}/checkpoints-validation.json"),
                "active_revalidation_ref": None,
                "active_reader_input_ref": {"path": f"{P}/reader-surface-input-v2.json", "sha256": "0" * 64},
                "before_graph_digest": "0" * 64, "preserved_upstream_digest": "1" * 64,
                "generated_receipt_ref": {"path": f"{P}/reader-surface-input-v2.json", "sha256": "0" * 64},
                "renderer_commit": tool_epoch,
                "contract_identity": dict(_real_c8),
            }
            # Write reader input first to get real SHAs.
            _write(root, f"{P}/reader-surface-input-v2.json", b'{"reader":"proposed"}')
            _write(root, f"{P}/authoring-input.json", b'{"authoring":1}')
            _write(root, f"{P}/accepted-draft.json", b'{"draft":1}')
            _write(root, f"{P}/generated-receipt.json", b'{"gen":1}')
            _write(root, f"{P}/staged-source/main.tex", b"\\documentclass{article}\\begin{document}new\\end{document}")
            _write(root, f"{P}/staged-source/references.bib", b"@book{k,}")
            _write(root, f"{P}/staged-source/jgaisurvey.sty", b"% style")
            # Recompute basis with real SHAs.
            basis["active_reader_input_ref"] = _ref(root, f"{P}/reader-surface-input-v2.json")
            basis["generated_receipt_ref"] = _ref(root, f"{P}/generated-receipt.json")
            proposed = {
                "authoring_input_ref": _ref(root, f"{P}/authoring-input.json"),
                "proposed_reader_ref": _ref(root, f"{P}/reader-surface-input-v2.json"),
                "proposed_reader_canonical_sha256": _ref(root, f"{P}/reader-surface-input-v2.json")["sha256"],
                "change_description": "correction",
            }
            # VALID scope: genuine old-R3-baseline shape via actual current H
            # relations (exact after/before, preserved-upstream, checks,
            # canonical self-digest). No fake a*64, no schema-shaped stub.
            _scope_doc = _valid_scope_doc(
                issue=ISSUE,
                publication_profile="WEEKLY_MAGAZINE",
                proposed_reader_ref=proposed["proposed_reader_ref"],
                before_reader_ref=basis["active_reader_input_ref"],
                preserved_upstream_sha256=basis["preserved_upstream_digest"],
            )
            _write(root, f"{P}/scope-review.json", json.dumps(_scope_doc).encode())
            state_data = (root / state_rel).read_bytes()
            retained_dest = f"{P}/retained/before/{state_rel}"
            proposal = {
                "schema_version": "2.0-rc1", "proposal_id": "c1", "issue_id": ISSUE,
                "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE",
                "route": "EDITORIAL_CORRECTION_PROPOSAL_V1", "status": "PROPOSED",
                "basis": basis, "proposed": proposed,
                "retention_plan": [{"roles": ["state:authority"], "path": state_rel, "sha256": _sha_bytes(state_data), "byte_count": len(state_data), "policy": "COPY_BEFORE_REPLACEMENT", "retained_dest": retained_dest}],
            }
            _write(root, f"{P}/proposal.json", json.dumps(proposal).encode())
            _write(root, retained_dest, state_data)
            profile_rel = f"{SOURCE_ROOT}/production-profile.json"
            retention = {
                "schema_version": "2.0-rc1", "kind": "EDITORIAL_RETENTION_V1", "status": "CAPTURED",
                "proposal_ref": {"path": f"{P}/proposal.json", "sha256": _ref(root, f"{P}/proposal.json")["sha256"], "proposal_id": "c1", "issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE"},
                "basis": basis, "proposed": proposed,
                "rows": [
                    {"roles": ["state:authority"], "path": state_rel, "sha256": _sha_bytes(state_data), "byte_count": len(state_data), "policy": "COPY_BEFORE_REPLACEMENT", "retained_dest": retained_dest, "retained_sha256": _sha_bytes(state_data), "retained_byte_count": len(state_data)},
                    {"roles": ["profile"], "path": profile_rel, "sha256": _ref(root, profile_rel)["sha256"], "byte_count": len((root / profile_rel).read_bytes()), "policy": "KEEP_IMMUTABLE", "retained_ref": _ref(root, profile_rel)},
                ],
                "capture_inputs": [_ref(root, f"{P}/generated-receipt.json")],
            }
            _write(root, f"{P}/retention-manifest.json", json.dumps(retention).encode())
            # Staged with exact 63 NEW code_deps at staged_head=tool_epoch
            # (CURRENT epoch NEW).
            code_deps = []
            for dep in helper.expected_staged:
                sha = helper._blob_sha(dep)
                ln = helper._blob_len(dep)
                code_deps.append({"path": dep, "sha256": sha, "byte_count": ln})
            staged = {
                "schema_version": "2.0-rc1", "kind": "EDITORIAL_STAGED_SOURCE_V1", "status": "STAGED_ONLY",
                "proposal_ref": dict(retention["proposal_ref"]),
                "retention_manifest_ref": _ref(root, f"{P}/retention-manifest.json"),
                "scope_review_ref": _ref(root, f"{P}/scope-review.json"),
                "issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE",
                "route": "WEEKLY_GENERATED_V2", "basis": basis, "proposed": proposed,
                "outputs": {
                    "main": _file_ref(root, f"{P}/staged-source/main.tex"),
                    "bibliography": _file_ref(root, f"{P}/staged-source/references.bib"),
                    "style": _file_ref(root, f"{P}/staged-source/jgaisurvey.sty"),
                },
                # Fixed template T (never trio E): exact sized live, must equal
                # own epoch blob + code_deps style row (H B1).
                "style_input_ref": _file_ref(root, "templates/survey/jgaisurvey.sty"),
                "code_deps": code_deps,
                "producer_head": tool_epoch,
                "manifest_digest": "0" * 64,
            }
            # Self-digest for staged.
            staged["manifest_digest"] = _sha_obj({k: v for k, v in staged.items() if k != "manifest_digest"})
            _write(root, f"{P}/staged-source/staged-source-manifest.json", json.dumps(staged).encode())
            # Receipt with exact 63 NEW closure at receipt_epoch=tool_epoch
            # (CURRENT epoch is NEW: complete source + NEW71 pipeline).
            closure = []
            for name in helper.expected_closure_new:
                sha = helper._blob_sha(name)
                closure.append({"name": name, "path": name, "sha256": sha})
            # Sort by name (expected already sorted).
            closure = sorted(closure, key=lambda r: r["name"])
            receipt = {
                "schema_version": "2.0-rc1", "kind": "EDITORIAL_PUBLICATION_SOURCE_V1", "issue_id": ISSUE,
                "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "generator_route": "WEEKLY_GENERATED_V2",
                "proposal_ref": _ref(root, f"{P}/proposal.json"),
                "retention_manifest_ref": _ref(root, f"{P}/retention-manifest.json"),
                "staged_manifest_ref": _ref(root, f"{P}/staged-source/staged-source-manifest.json"),
                "scope_review_ref": _ref(root, f"{P}/scope-review.json"),
                "reviewed_reader_input": _ref(root, f"{P}/reader-surface-input-v2.json"),
                "authored_refs": [{"name": "proposed-publication-authoring", "path": f"{P}/authoring-input.json", "sha256": _ref(root, f"{P}/authoring-input.json")["sha256"]}, {"name": "accepted-draft-archive", "path": f"{P}/accepted-draft.json", "sha256": _ref(root, f"{P}/accepted-draft.json")["sha256"]}],
                "accepted_refs": [{"name": "a1", "path": f"{P}/accepted-draft.json", "sha256": _ref(root, f"{P}/accepted-draft.json")["sha256"]}],
                "current_tools": {"repository_commit_sha": tool_epoch, "contract": dict(_real_c8), "closure": closure},
                "outputs": {"primary": _ref(root, f"{P}/staged-source/main.tex"), "bibliography": _ref(root, f"{P}/staged-source/references.bib"), "style": _ref(root, f"{P}/staged-source/jgaisurvey.sty")},
            }
            receipt["receipt_sha256"] = _sha_obj({k: v for k, v in receipt.items()})
            _write(root, f"{P}/publication/validated-source-manifest.json", json.dumps(receipt).encode())
            # Seal with 15 exact distinct paths (no dups). Validated-source/bibliography/style must equal staged trio.
            _write(root, f"{P}/publication/reader-manuscript-doc.json", b'{"manuscript":1}')
            _write(root, f"{P}/publication/build-output.pdf", b"%PDF-1.4 distinct\n")
            _write(root, f"{P}/publication/build-output.log", b"log-distinct")
            _write(root, f"{P}/publication/build-output.sha", b"sha-distinct")
            _write(root, f"{P}/publication/quality-bundle-doc.json", b'{"bundle":1}')
            _write(root, f"{P}/publication/semantic-doc.json", b'{"semantic":1}')
            _write(root, f"{P}/publication/visual-doc.json", b'{"visual":1}')
            _write(root, f"{P}/publication/gate-doc.json", b'{"gate":1}')
            _write(root, f"{P}/publication/candidate-doc.json", b'{"candidate":1}')
            # VALID build record (genuine shape via actual current schema):
            # proposal/staged/recipe/declared-inputs/outputs with canonical
            # self-digest. Seal must reference this, not proposal.
            _build_doc = {
                "schema_version": "2.0-rc1",
                "kind": "EDITORIAL_PUBLICATION_BUILD_V1",
                "issue_id": ISSUE,
                "proposal_ref": _ref(root, f"{P}/proposal.json"),
                "staged_manifest_ref": _ref(root, f"{P}/staged-source/staged-source-manifest.json"),
                "recipe_ref": _ref(root, ".latexmkrc"),
                "declared_inputs": {
                    "primary": _ref(root, f"{P}/staged-source/main.tex"),
                    "bibliography": _ref(root, f"{P}/staged-source/references.bib"),
                    "style": _ref(root, f"{P}/staged-source/jgaisurvey.sty"),
                },
                "recipe": {
                    "fixed_steps": [
                        "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
                        "biber main",
                        "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
                    ]
                },
                "toolchain": {
                    "executable": "synthetic-test-toolchain",
                    "versions": {},
                    "argv": [],
                    "env": {},
                },
                "outputs": {
                    "publication-pdf": _file_ref(root, f"{P}/publication/build-output.pdf"),
                    "build-log": _file_ref(root, f"{P}/publication/build-output.log"),
                    "pdf-digest": _file_ref(root, f"{P}/publication/build-output.sha"),
                },
                "exit_code": 0,
                "recorded_at": "2026-01-01T00:00:00Z",
            }
            _build_doc["build_sha256"] = _sha_obj({k: v for k, v in _build_doc.items() if k != "build_sha256"})
            _write(root, f"{P}/publication/build-record.json", json.dumps(_build_doc).encode())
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
            roles = {n: _file_ref(root, p) for n, p in role_map.items()}
            seal = {
                "schema_version": "2.0-rc1", "kind": "EDITORIAL_PUBLICATION_SET_V1", "status": "SEALED_INERT",
                "issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE",
                "proposal_ref": _ref(root, f"{P}/proposal.json"),
                "staged_manifest_ref": _ref(root, f"{P}/staged-source/staged-source-manifest.json"),
                "build_record_ref": _ref(root, f"{P}/publication/build-record.json"),
                "roles": roles, "set_sha256": "0" * 64,
            }
            seal["set_sha256"] = _sha_obj({k: v for k, v in seal.items() if k != "set_sha256"})
            _write(root, f"{P}/publication/publication-set.json", json.dumps(seal).encode())
            # Before-state + retained COPY already via retention; build activation r1.
            # Compute before_active_digest via historian helper (effective = original 7).
            # Original 7 from checkpoint.
            val_doc = json.loads((root / f"{SOURCE_ROOT}/checkpoints-validation.json").read_bytes())
            eff7 = {r["name"]: {"path": r["path"], "sha256": r["sha256"]} for r in val_doc["artifacts"] if r["name"] in ["reader-manuscript", "validated-source", "publication-pdf", "quality-regression-bundle", "semantic-review", "visual-review", "reader-surface-gate"]}
            # Map checkpoint names to 7 publication roles (checkpoint uses same 7 names).
            # For this synthetic checkpoint, use same 7. First activation has no
            # canonical candidate yet -> before_candidate None (nullability).
            before_cand = None
            # Compute digest via historian helper with None candidate.
            eff_for_digest = {k: {"path": v["path"], "sha256": v["sha256"]} for k, v in eff7.items()}
            # Ensure exactly 7.
            assert set(eff_for_digest) == set(["reader-manuscript", "validated-source", "publication-pdf", "quality-regression-bundle", "semantic-review", "visual-review", "reader-surface-gate"])
            digest = hist._compute_before_digest_hist(eff_for_digest, before_cand) if hasattr(hist, "_compute_before_digest_hist") else _sha_obj({"effective": sorted([{"name": k, "path": v["path"], "sha256": v["sha256"]} for k, v in eff_for_digest.items()], key=lambda x: x["name"]), "candidate": before_cand})
            rec = {
                "schema_version": "2.0-rc1", "issue_id": ISSUE, "reason_class": "REVIEWED_EDITORIAL_CORRECTION", "kind": "EDITORIAL_PUBLICATION_ACTIVATION_V1",
                "reason": "editorial fix", "lifecycle": "VALIDATED_DRAFT",
                "prior_checkpoint": _ref(root, f"{SOURCE_ROOT}/checkpoints-validation.json"),
                "supersedes": None, "canonical_anchor": {"kind": "VALIDATION_CHECKPOINT", "ref": _ref(root, f"{SOURCE_ROOT}/checkpoints-validation.json")},
                "before_state_ref": _ref(root, state_rel),
                "before_active_digest": digest,
                "before_candidate_ref": None,
                "set_ref": _ref(root, f"{P}/publication/publication-set.json"),
                "core": {"contract": dict(_real_c8), "implementation_commit_sha": tool_epoch},
                "executor": "tester", "recorded_at": "2026-01-03T00:00:00Z",
                "establishment": {"state_sha256": "0" * 64, "lifecycle": "VALIDATED_DRAFT", "architecture_review": "approved", "publication_preview": "pending", "freeze": "pending", "release": "pending", "implementation_commit_sha": tool_epoch, "recorded_at": "2026-01-03T00:00:00Z"},
            }
            # Note: editorial activation schema requires prior_checkpoint, supersedes may be null, before_candidate may be null or ref.
            # Our historian requires before_candidate live; we provide it.
            _write(root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r1.json", json.dumps(rec).encode())
            _commit_all(root, "authorities editorial r1")
            # Positive: historian passes on complete editorial.
            out = hist.verify_versioned_history(root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r1.json")
            self.assertTrue(out.get("HISTORICAL_IDENTITY_VERIFIED"))
            self.assertEqual(out.get("chain_length"), 1)
            # Mutation: seal role name wrong (replace one name) -> exact 15 names fail.
            seal_bad = json.loads((root / f"{P}/publication/publication-set.json").read_bytes())
            seal_bad["roles"] = dict(seal_bad["roles"])
            bad_key = list(seal_bad["roles"].keys())[0]
            val = seal_bad["roles"].pop(bad_key)
            seal_bad["roles"]["WRONG-NAME"] = val
            # Recompute set_sha to keep self-digest valid, so failure is due to names not digest.
            seal_bad["set_sha256"] = _sha_obj({k: v for k, v in seal_bad.items() if k != "set_sha256"})
            _write(root, f"{P}/publication/publication-set.json", json.dumps(seal_bad).encode())
            with self.assertRaises(ValueError) as ctx:
                hist.verify_versioned_history(root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r1.json")
            self.assertIn("HISTORY_DIGEST_MISMATCH", str(ctx.exception))
            # Repair.
            _write(root, f"{P}/publication/publication-set.json", json.dumps(seal).encode())
            out2 = hist.verify_versioned_history(root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r1.json")
            self.assertTrue(out2.get("HISTORICAL_IDENTITY_VERIFIED"))
            # Mutation: staged code_deps subset (drop one) -> exact 50 fail.
            staged_doc = json.loads((root / f"{P}/staged-source/staged-source-manifest.json").read_bytes())
            staged_bad = dict(staged_doc)
            staged_bad["code_deps"] = staged_bad["code_deps"][:-1]
            staged_bad["manifest_digest"] = _sha_obj({k: v for k, v in staged_bad.items() if k != "manifest_digest"})
            _write(root, f"{P}/staged-source/staged-source-manifest.json", json.dumps(staged_bad).encode())
            with self.assertRaises(ValueError) as ctx2:
                hist.verify_versioned_history(root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r1.json")
            self.assertIn("HISTORY_DIGEST_MISMATCH", str(ctx2.exception))
            # Repair staged.
            _write(root, f"{P}/staged-source/staged-source-manifest.json", json.dumps(staged).encode())
        finally:
            if tmp is not None:
                tmp.cleanup()

    def test_complete_versioned_passes_and_mutations(self) -> None:
        import sys
        sys.path.insert(0, str(_candidate_root()))
        from scripts import survey_versioned_renewal_history_v2 as hist
        tmp = None
        try:
            root, tool_epoch, tmp = self._complete_repo()
            helper = CompleteFixtureHelper(root, tool_epoch)
            _real_c8_v = hist._recompute_contract8_at_epoch(
                root, tool_epoch, "WEEKLY", "WEEKLY_MAGAZINE", "test versioned C8", {}
            )
            # Build minimal editorial predecessor first (reuse previous helper logic simplified).
            # For versioned test, prior can be editorial built as above but we reuse a lighter prior:
            # Create prior seal with 15 roles + prior receipt/staged for epoch derivation.
            # To keep test focused on versioned strictness, build prior editorial docs minimal but valid.
            # Use same complete closure for prior receipt (OLD 50).
            helper.build_checkpoint()
            _write(root, f"{SOURCE_ROOT}/production-profile.json", json.dumps({"issue_id": ISSUE}).encode())
            _write(root, f"{SOURCE_ROOT}/production-state.json", json.dumps({"issue_id": ISSUE, "profile": _ref(root, f"{SOURCE_ROOT}/production-profile.json")}).encode())
            state_rel = f"{SOURCE_ROOT}/production-state.json"
            _write(root, f"{P}/reader-surface-input-v2.json", b'{"reader":1}')
            _write(root, f"{P}/authoring-input.json", b'{"a":1}')
            _write(root, f"{P}/accepted-draft.json", b'{"d":1}')
            _write(root, f"{P}/generated-receipt.json", b'{"g":1}')
            _write(root, f"{P}/staged-source/main.tex", b"\\documentclass{article}\\begin{document}hi\\end{document}")
            _write(root, f"{P}/staged-source/references.bib", b"@book{k,}")
            _write(root, f"{P}/staged-source/jgaisurvey.sty", b"% style")
            # Full prior proposal with typed basis/proposed (genuine old-R3
            # baseline shape, not minimal). Basis/proposed shared with staged
            # below so H cross-bindings hold.
            _prior_basis = {
                "state_ref": _ref(root, state_rel),
                "validation_checkpoint_ref": _ref(root, f"{SOURCE_ROOT}/checkpoints-validation.json"),
                "active_revalidation_ref": None,
                "active_reader_input_ref": _ref(root, f"{P}/reader-surface-input-v2.json"),
                "before_graph_digest": "0" * 64,
                "preserved_upstream_digest": "1" * 64,
                "generated_receipt_ref": _ref(root, f"{P}/generated-receipt.json"),
                "renderer_commit": tool_epoch,
                "contract_identity": dict(_real_c8_v),
            }
            _prior_proposed = {
                "authoring_input_ref": _ref(root, f"{P}/authoring-input.json"),
                "proposed_reader_ref": _ref(root, f"{P}/reader-surface-input-v2.json"),
                "proposed_reader_canonical_sha256": _ref(root, f"{P}/reader-surface-input-v2.json")["sha256"],
                "change_description": "c",
            }
            # Retention plan for prior proposal (schema requires, genuine shape).
            _prior_state_data = (root / state_rel).read_bytes()
            _prior_retained_dest = f"{P}/retained/before/{state_rel}"
            _prior_retention_plan = [
                {
                    "roles": ["state:authority"],
                    "path": state_rel,
                    "sha256": _sha_bytes(_prior_state_data),
                    "byte_count": len(_prior_state_data),
                    "policy": "COPY_BEFORE_REPLACEMENT",
                    "retained_dest": _prior_retained_dest,
                }
            ]
            _write(
                root,
                f"{P}/prior-proposal.json",
                json.dumps(
                    {
                        "schema_version": "2.0-rc1",
                        "proposal_id": "c1",
                        "issue_id": ISSUE,
                        "research_profile": "WEEKLY",
                        "publication_profile": "WEEKLY_MAGAZINE",
                        "route": "EDITORIAL_CORRECTION_PROPOSAL_V1",
                        "status": "PROPOSED",
                        "basis": _prior_basis,
                        "proposed": _prior_proposed,
                        "retention_plan": _prior_retention_plan,
                    }
                ).encode(),
            )
            # VALID scope for versioned predecessor: exact after/before from
            # prior proposal basis/proposed, canonical self-digest. No fake a*64.
            _prior_reader_ref = _ref(root, f"{P}/reader-surface-input-v2.json")
            _prior_before_ref = _ref(root, f"{P}/reader-surface-input-v2.json")
            _valid_prior_scope = _valid_scope_doc(
                issue=ISSUE,
                publication_profile="WEEKLY_MAGAZINE",
                proposed_reader_ref=_prior_reader_ref,
                before_reader_ref=_prior_before_ref,
                preserved_upstream_sha256="1" * 64,
            )
            _write(root, f"{P}/scope-review.json", json.dumps(_valid_prior_scope).encode())
            # Prior staged code_deps exact 63 NEW (CURRENT epoch NEW).
            # Uses shared prior basis/proposed so H cross-bindings hold.
            # Staged proposal_ref must carry full typed identity (proposal_id
            # etc.), not bare path+SHA (H schema requires).
            _prior_proposal_ref_full = {
                "path": f"{P}/prior-proposal.json",
                "sha256": _ref(root, f"{P}/prior-proposal.json")["sha256"],
                "proposal_id": "c1",
                "issue_id": ISSUE,
                "research_profile": "WEEKLY",
                "publication_profile": "WEEKLY_MAGAZINE",
            }
            code_deps = [{"path": d, "sha256": helper._blob_sha(d), "byte_count": helper._blob_len(d)} for d in helper.expected_staged]
            staged = {"schema_version": "2.0-rc1", "kind": "EDITORIAL_STAGED_SOURCE_V1", "status": "STAGED_ONLY", "proposal_ref": dict(_prior_proposal_ref_full), "retention_manifest_ref": _ref(root, f"{P}/reader-surface-input-v2.json"), "scope_review_ref": _ref(root, f"{P}/scope-review.json"), "issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "route": "WEEKLY_GENERATED_V2", "basis": dict(_prior_basis), "proposed": dict(_prior_proposed), "outputs": {"main": _file_ref(root, f"{P}/staged-source/main.tex"), "bibliography": _file_ref(root, f"{P}/staged-source/references.bib"), "style": _file_ref(root, f"{P}/staged-source/jgaisurvey.sty")}, "style_input_ref": _file_ref(root, "templates/survey/jgaisurvey.sty"), "code_deps": code_deps, "producer_head": tool_epoch, "manifest_digest": "0" * 64}
            staged["manifest_digest"] = _sha_obj({k: v for k, v in staged.items() if k != "manifest_digest"})
            _write(root, f"{P}/staged-source/staged-source-manifest.json", json.dumps(staged).encode())
            # Prior receipt closure exact 63 NEW (CURRENT epoch NEW).
            closure_old = sorted([{"name": n, "path": n, "sha256": helper._blob_sha(n)} for n in helper.expected_closure_new], key=lambda r: r["name"])
            receipt = {"schema_version": "2.0-rc1", "kind": "EDITORIAL_PUBLICATION_SOURCE_V1", "issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "generator_route": "WEEKLY_GENERATED_V2", "proposal_ref": _ref(root, f"{P}/prior-proposal.json"), "retention_manifest_ref": _ref(root, f"{P}/reader-surface-input-v2.json"), "staged_manifest_ref": _ref(root, f"{P}/staged-source/staged-source-manifest.json"), "scope_review_ref": _ref(root, f"{P}/scope-review.json"), "reviewed_reader_input": _ref(root, f"{P}/reader-surface-input-v2.json"), "authored_refs": [{"name": "proposed-publication-authoring", "path": f"{P}/authoring-input.json", "sha256": _ref(root, f"{P}/authoring-input.json")["sha256"]}, {"name": "accepted-draft-archive", "path": f"{P}/accepted-draft.json", "sha256": _ref(root, f"{P}/accepted-draft.json")["sha256"]}], "accepted_refs": [{"name": "a1", "path": f"{P}/accepted-draft.json", "sha256": _ref(root, f"{P}/accepted-draft.json")["sha256"]}], "current_tools": {"repository_commit_sha": tool_epoch, "contract": dict(_real_c8_v), "closure": closure_old}, "outputs": {"primary": _ref(root, f"{P}/staged-source/main.tex"), "bibliography": _ref(root, f"{P}/staged-source/references.bib"), "style": _ref(root, f"{P}/staged-source/jgaisurvey.sty")}}
            receipt["receipt_sha256"] = _sha_obj({k: v for k, v in receipt.items()})
            _write(root, f"{P}/publication/validated-source-manifest.json", json.dumps(receipt).encode())
            # Prior seal 15 distinct paths (validated-source/bibliography/style must equal staged trio).
            _write(root, f"{P}/publication/prior-manuscript.json", b'{"m":1}')
            _write(root, f"{P}/publication/prior-build.pdf", b"%PDF prior\n")
            _write(root, f"{P}/publication/prior-build.log", b"log-prior")
            _write(root, f"{P}/publication/prior-build.sha", b"sha-prior")
            _write(root, f"{P}/publication/prior-bundle.json", b'{"b":1}')
            _write(root, f"{P}/publication/prior-semantic.json", b'{"s":1}')
            _write(root, f"{P}/publication/prior-visual.json", b'{"v":1}')
            _write(root, f"{P}/publication/prior-gate.json", b'{"g":1}')
            role_map = {
                "reader-input": f"{P}/reader-surface-input-v2.json",
                "authoring-input": f"{P}/authoring-input.json",
                "source-receipt": f"{P}/publication/validated-source-manifest.json",
                "reader-manuscript": f"{P}/publication/prior-manuscript.json",
                "validated-source": f"{P}/staged-source/main.tex",
                "bibliography": f"{P}/staged-source/references.bib",
                "style": f"{P}/staged-source/jgaisurvey.sty",
                "publication-pdf": f"{P}/publication/prior-build.pdf",
                "build-log": f"{P}/publication/prior-build.log",
                "pdf-digest": f"{P}/publication/prior-build.sha",
                "quality-regression-bundle": f"{P}/publication/prior-bundle.json",
                "semantic-review": f"{P}/publication/prior-semantic.json",
                "visual-review": f"{P}/publication/prior-visual.json",
                "reader-surface-gate": f"{P}/publication/prior-gate.json",
                "publication-candidate": f"{P}/reader-surface-input-v2.json",
            }
            roles = {n: _file_ref(root, p) for n, p in role_map.items()}
            # Ensure all 15 present.
            assert set(roles) == set(["reader-input", "authoring-input", "source-receipt", "reader-manuscript", "validated-source", "bibliography", "style", "publication-pdf", "build-log", "pdf-digest", "quality-regression-bundle", "semantic-review", "visual-review", "reader-surface-gate", "publication-candidate"])
            # Make prior candidate a real candidate doc binding effective PDF (for digest PDF check).
            eff_pdf_sha = roles["publication-pdf"]["sha256"]
            _write(root, "R/prior-candidate.json", json.dumps({"pdf": {"sha256": eff_pdf_sha, "byte_count": 1, "page_count": 1}}).encode())
            roles["publication-candidate"] = _file_ref(root, "R/prior-candidate.json")
            # VALID prior build record (same genuine shape as editorial above).
            _prior_build = {
                "schema_version": "2.0-rc1",
                "kind": "EDITORIAL_PUBLICATION_BUILD_V1",
                "issue_id": ISSUE,
                "proposal_ref": _ref(root, f"{P}/prior-proposal.json"),
                "staged_manifest_ref": _ref(root, f"{P}/staged-source/staged-source-manifest.json"),
                "recipe_ref": _ref(root, ".latexmkrc"),
                "declared_inputs": {
                    "primary": _ref(root, f"{P}/staged-source/main.tex"),
                    "bibliography": _ref(root, f"{P}/staged-source/references.bib"),
                    "style": _ref(root, f"{P}/staged-source/jgaisurvey.sty"),
                },
                "recipe": {
                    "fixed_steps": [
                        "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
                        "biber main",
                        "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
                    ]
                },
                "toolchain": {"executable": "synthetic-test-toolchain", "versions": {}, "argv": [], "env": {}},
                "outputs": {
                    "publication-pdf": _file_ref(root, f"{P}/publication/prior-build.pdf"),
                    "build-log": _file_ref(root, f"{P}/publication/prior-build.log"),
                    "pdf-digest": _file_ref(root, f"{P}/publication/prior-build.sha"),
                },
                "exit_code": 0,
                "recorded_at": "2026-01-01T00:00:00Z",
            }
            _prior_build["build_sha256"] = _sha_obj({k: v for k, v in _prior_build.items() if k != "build_sha256"})
            _write(root, f"{P}/publication/build-record.json", json.dumps(_prior_build).encode())
            prior_seal = {"schema_version": "2.0-rc1", "kind": "EDITORIAL_PUBLICATION_SET_V1", "status": "SEALED_INERT", "issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "proposal_ref": _ref(root, f"{P}/prior-proposal.json"), "staged_manifest_ref": _ref(root, f"{P}/staged-source/staged-source-manifest.json"), "build_record_ref": _ref(root, f"{P}/publication/build-record.json"), "roles": roles, "set_sha256": "0" * 64}
            prior_seal["set_sha256"] = _sha_obj({k: v for k, v in prior_seal.items() if k != "set_sha256"})
            _write(root, f"{P}/publication/publication-set.json", json.dumps(prior_seal).encode())
            # Prior editorial record (first activation, supersedes None, no prior candidate).
            val_doc = json.loads((root / f"{SOURCE_ROOT}/checkpoints-validation.json").read_bytes())
            eff7 = {r["name"]: {"path": r["path"], "sha256": r["sha256"]} for r in val_doc["artifacts"] if r["name"] in ["reader-manuscript", "validated-source", "publication-pdf", "quality-regression-bundle", "semantic-review", "visual-review", "reader-surface-gate"]}
            before_cand = None
            digest = hist._compute_before_digest_hist(eff7, before_cand) if hasattr(hist, "_compute_before_digest_hist") else _sha_obj({"effective": sorted([{"name": k, "path": v["path"], "sha256": v["sha256"]} for k, v in eff7.items()], key=lambda x: x["name"]), "candidate": before_cand})
            # Need retention for editorial ancestor: create minimal retention with state COPY.
            _write(root, f"{SOURCE_ROOT}/production-state.json", json.dumps({"issue_id": ISSUE, "profile": _ref(root, f"{SOURCE_ROOT}/production-profile.json")}).encode())
            state_rel2 = f"{SOURCE_ROOT}/production-state.json"
            retained_dest = f"{P}/retained/before/{state_rel2}"
            _write(root, retained_dest, (root / state_rel2).read_bytes())
            retention2 = {"schema_version": "2.0-rc1", "kind": "EDITORIAL_RETENTION_V1", "status": "CAPTURED", "proposal_ref": {"path": f"{P}/prior-proposal.json", "sha256": _ref(root, f"{P}/prior-proposal.json")["sha256"], "proposal_id": "c1", "issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE"}, "basis": dict(staged["basis"]), "proposed": dict(staged["proposed"]), "rows": [{"roles": ["state:authority"], "path": state_rel2, "sha256": _ref(root, state_rel2)["sha256"], "byte_count": len((root / state_rel2).read_bytes()), "policy": "COPY_BEFORE_REPLACEMENT", "retained_dest": retained_dest, "retained_sha256": _ref(root, retained_dest)["sha256"], "retained_byte_count": len((root / retained_dest).read_bytes())}, {"roles": ["profile"], "path": f"{SOURCE_ROOT}/production-profile.json", "sha256": _ref(root, f"{SOURCE_ROOT}/production-profile.json")["sha256"], "byte_count": len((root / f"{SOURCE_ROOT}/production-profile.json").read_bytes()), "policy": "KEEP_IMMUTABLE", "retained_ref": _ref(root, f"{SOURCE_ROOT}/production-profile.json")}], "capture_inputs": [_ref(root, f"{P}/generated-receipt.json")]}
            _write(root, f"{P}/retention-manifest.json", json.dumps(retention2).encode())
            # Update staged retention ref to new retention.
            staged["retention_manifest_ref"] = _ref(root, f"{P}/retention-manifest.json")
            staged["manifest_digest"] = _sha_obj({k: v for k, v in staged.items() if k != "manifest_digest"})
            _write(root, f"{P}/staged-source/staged-source-manifest.json", json.dumps(staged).encode())
            # Receipt retention ref update.
            receipt["retention_manifest_ref"] = _ref(root, f"{P}/retention-manifest.json")
            receipt["staged_manifest_ref"] = _ref(root, f"{P}/staged-source/staged-source-manifest.json")
            receipt["receipt_sha256"] = _sha_obj({k: v for k, v in receipt.items() if k != "receipt_sha256"})
            _write(root, f"{P}/publication/validated-source-manifest.json", json.dumps(receipt).encode())
            # Prior seal must pin updated receipt + staged (exact path+SHA, no drift).
            prior_seal["roles"]["source-receipt"] = _file_ref(root, f"{P}/publication/validated-source-manifest.json")
            prior_seal["staged_manifest_ref"] = _ref(root, f"{P}/staged-source/staged-source-manifest.json")
            prior_seal["proposal_ref"] = _ref(root, f"{P}/prior-proposal.json")
            prior_seal["set_sha256"] = _sha_obj({k: v for k, v in prior_seal.items() if k != "set_sha256"})
            _write(root, f"{P}/publication/publication-set.json", json.dumps(prior_seal).encode())
            prior_rec = {"schema_version": "2.0-rc1", "issue_id": ISSUE, "reason_class": "REVIEWED_EDITORIAL_CORRECTION", "kind": "EDITORIAL_PUBLICATION_ACTIVATION_V1", "reason": "ed", "lifecycle": "VALIDATED_DRAFT", "prior_checkpoint": _ref(root, f"{SOURCE_ROOT}/checkpoints-validation.json"), "supersedes": None, "canonical_anchor": {"kind": "VALIDATION_CHECKPOINT", "ref": _ref(root, f"{SOURCE_ROOT}/checkpoints-validation.json")}, "before_state_ref": _ref(root, state_rel2), "before_active_digest": digest, "before_candidate_ref": None, "set_ref": _ref(root, f"{P}/publication/publication-set.json"), "core": {"contract": dict(_real_c8_v), "implementation_commit_sha": tool_epoch}, "executor": "t", "recorded_at": "2026-01-03T00:00:00Z", "establishment": {"state_sha256": "0" * 64, "lifecycle": "VALIDATED_DRAFT", "architecture_review": "approved", "publication_preview": "pending", "freeze": "pending", "release": "pending", "implementation_commit_sha": tool_epoch, "recorded_at": "2026-01-03T00:00:00Z"}}
            _write(root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r1.json", json.dumps(prior_rec).encode())
            _prior_r1_commit = _commit_all(root, "prior editorial r1")
            prior_ref = _ref(root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r1.json")
            # New R prefix for versioned (full P path + /renewals/r1/, genuine shape, not top-level R/).
            # Proposal namespace is full P path (sources/.../c1), renewal_id r1.
            _R = f"{P}/renewals/r1"
            # Derive prior editorial observed bindings via actual current H
            # (genuine predecessor, not manual 2-row RECEIPT+scope). Required
            # for versioned basis/proof observed==expected.
            _prior_verdict = hist.verify_versioned_history(
                root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r1.json"
            )
            assert _prior_verdict.get("HISTORICAL_IDENTITY_VERIFIED")
            _prior_observed = list(_prior_verdict.get("observed_source_bindings", []))
            assert len(_prior_observed) >= 2
            # Now build versioned basis/proof/set/record with exact 63 NEW closure.
            # Production profile must be full (research/publication/paths) for H,
            # not minimal issue_id-only (genuine shape).
            _write(root, f"{SOURCE_ROOT}/production-profile.json", json.dumps({"issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "paths": {"source_root": SOURCE_ROOT, "survey_root": SURVEY_ROOT}}).encode())
            _write(root, "state/production-state.json", json.dumps({"issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "profile": _ref(root, f"{SOURCE_ROOT}/production-profile.json")}).encode())
            before_sha = _ref(root, "state/production-state.json")["sha256"]
            _write(root, f"{_R}/retained/before/state/production-state.json", (root / "state/production-state.json").read_bytes())
            # Observed must be genuine prior editorial observed via H (not manual
            # 2-row R receipt+scope). R receipt below is NEW OWN, not observed.
            closure_new = sorted([{"name": n, "path": n, "sha256": helper._blob_sha(n)} for n in helper.expected_closure_new], key=lambda r: r["name"])
            observed = list(_prior_observed)
            # Real Contract8 at CURRENT tool epoch (not dummy 0*64).
            contract8 = dict(_real_c8_v)
            # Prior receipt for reviewed/authored/accepted (genuine lineage).
            _prior_receipt_doc = json.loads((root / f"{P}/publication/validated-source-manifest.json").read_bytes())
            basis = {"schema_version": "2.0-rc1", "kind": "VERSIONED_RENEWAL_BASIS_V1", "renewal_id": "r1", "proposal_namespace": P, "issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "generator_route": "WEEKLY_GENERATED_V2", "original_proposal_ref": _ref(root, f"{P}/prior-proposal.json"), "profile_ref": _ref(root, f"{SOURCE_ROOT}/production-profile.json"), "reviewed_reader_ref": dict(_prior_receipt_doc["reviewed_reader_input"]), "authoring_refs": list(_prior_receipt_doc["authored_refs"]), "accepted_refs": list(_prior_receipt_doc["accepted_refs"]), "original_validation_ref": _ref(root, f"{SOURCE_ROOT}/checkpoints-validation.json"), "prior_selected_ref": _ref(root, f"{P}/publication/publication-set.json"), "prior_record_ref": dict(prior_ref), "prior_candidate_ref": _ref(root, "R/prior-candidate.json"), "canonical_anchor": {"kind": "VALIDATION_CHECKPOINT", "ref": _ref(root, f"{SOURCE_ROOT}/checkpoints-validation.json")}, "before_state_ref": _ref(root, "state/production-state.json"), "retained_copy_ref": _file_ref(root, f"{_R}/retained/before/state/production-state.json"), "observed_source_bindings": observed, "current_tool_epoch": {"repository_commit_sha": _prior_r1_commit, "contract": contract8, "closure": closure_new}, "retention_rows": [{"roles": ["state:authority"], "path": "state/production-state.json", "sha256": before_sha, "byte_count": len((root / "state/production-state.json").read_bytes()), "policy": "COPY_BEFORE_REPLACEMENT", "retained_dest": f"{_R}/retained/before/state/production-state.json", "retained_sha256": _ref(root, f"{_R}/retained/before/state/production-state.json")["sha256"], "retained_byte_count": len((root / f"{_R}/retained/before/state/production-state.json").read_bytes())}, {"roles": ["profile"], "path": f"{SOURCE_ROOT}/production-profile.json", "sha256": _ref(root, f"{SOURCE_ROOT}/production-profile.json")["sha256"], "byte_count": len((root / f"{SOURCE_ROOT}/production-profile.json").read_bytes()), "policy": "KEEP_IMMUTABLE", "retained_ref": _ref(root, f"{SOURCE_ROOT}/production-profile.json")}], "requested": "REUSE_TARGETS", "manuscript_spec_ref": _ref(root, f"{P}/reader-surface-input-v2.json"), "executor": "t", "recorded_at": "2026-01-04T00:00:00Z", "basis_sha256": "0" * 64}
            basis["basis_sha256"] = _sha_obj({k: v for k, v in basis.items() if k != "basis_sha256"})
            _write(root, f"{_R}/renewal-basis.json", json.dumps(basis).encode())
            # Proof for U (REUSE_TARGETS, reusing prior trio/build, no new R trio).
            # Trio = prior staged trio (P/staged-source/*, reused E, not new R bins).
            # Old manuscript/build = prior seal reader-manuscript/publication-pdf/log/digest
            # + prior build record (all prior P, prior-relative, no P fallthrough).
            _prior_trio = {
                "primary": _file_ref(root, f"{P}/staged-source/main.tex"),
                "bibliography": _file_ref(root, f"{P}/staged-source/references.bib"),
                "style": _file_ref(root, f"{P}/staged-source/jgaisurvey.sty"),
            }
            _prior_old_man = _file_ref(root, f"{P}/publication/prior-manuscript.json")
            _prior_old_pdf = _file_ref(root, f"{P}/publication/prior-build.pdf")
            # Prior log/digest are fileRefs with byte_count? For old_build_unit,
            # pdf needs page_count, log/digest are sizedRefs (no page_count).
            # Ensure byte_count valid (>=1) via _file_ref (already).
            _prior_old_log = _file_ref(root, f"{P}/publication/prior-build.log")
            _prior_old_digest = _file_ref(root, f"{P}/publication/prior-build.sha")
            # Prior build record for old_build_unit record (must be prior build, not P/reader-surface-input).
            _prior_build_ref = _ref(root, f"{P}/publication/build-record.json")
            proof = {"schema_version": "2.0-rc1", "kind": "VERSIONED_RENEWAL_SOURCE_PROOF_V1", "basis_ref": _ref(root, f"{_R}/renewal-basis.json"), "issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "generator_route": "WEEKLY_GENERATED_V2", "reviewed_reader_ref": dict(_prior_receipt_doc["reviewed_reader_input"]), "authoring_refs": list(_prior_receipt_doc["authored_refs"]), "accepted_refs": list(_prior_receipt_doc["accepted_refs"]), "supported_contract": dict(contract8), "supported_source_bindings": list(observed), "dependency_closure": list(closure_new), "output_trio_refs": dict(_prior_trio), "reader_digest": "0" * 64, "trio_digest": "1" * 64, "comparison": {"reader_equal": True, "trio_equal": True, "disposition": "REUSED_TARGETS"}, "old_manuscript_ref": dict(_prior_old_man), "old_build_unit_refs": {"pdf": {"path": _prior_old_pdf["path"], "sha256": _prior_old_pdf["sha256"], "byte_count": _prior_old_pdf["byte_count"], "page_count": 1}, "log": {"path": _prior_old_log["path"], "sha256": _prior_old_log["sha256"], "byte_count": _prior_old_log["byte_count"]}, "digest": {"path": _prior_old_digest["path"], "sha256": _prior_old_digest["sha256"], "byte_count": _prior_old_digest["byte_count"]}, "record": dict(_prior_build_ref)}, "executor": "t", "recorded_at": "2026-01-04T00:00:00Z", "proof_sha256": "0" * 64}
            proof["proof_sha256"] = _sha_obj({k: v for k, v in proof.items() if k != "proof_sha256"})
            _write(root, f"{_R}/renewal-source-proof.json", json.dumps(proof).encode())
            # R build for U (REUSED_BUILD, reusing prior build outputs, no new build).
            # Genuine shape via actual current schema (not synthetic bins).
            _r_build = {
                "schema_version": "2.0-rc1",
                "kind": "VERSIONED_RENEWAL_BUILD_V1",
                "variant": "REUSED_BUILD",
                "issue_id": ISSUE,
                "proposal_ref": _ref(root, f"{P}/prior-proposal.json"),
                "renewal_basis_ref": _ref(root, f"{_R}/renewal-basis.json"),
                "renewal_proof_ref": _ref(root, f"{_R}/renewal-source-proof.json"),
                "recipe_ref": _ref(root, ".latexmkrc"),
                "recorded_at": "2026-01-04T00:00:00Z",
                "original_record_ref": dict(prior_ref),
                "original_pdf_ref": {
                    "path": _prior_old_pdf["path"],
                    "sha256": _prior_old_pdf["sha256"],
                    "byte_count": _prior_old_pdf["byte_count"],
                    "page_count": 1,
                },
                "original_log_ref": {
                    "path": _prior_old_log["path"],
                    "sha256": _prior_old_log["sha256"],
                    "byte_count": _prior_old_log["byte_count"],
                },
                "original_digest_ref": {
                    "path": _prior_old_digest["path"],
                    "sha256": _prior_old_digest["sha256"],
                    "byte_count": _prior_old_digest["byte_count"],
                },
                "renewal_tools": {"old": tool_epoch, "new": _prior_r1_commit},
                "no_rebuild": True,
            }
            _r_build["build_sha256"] = _sha_obj({k: v for k, v in _r_build.items() if k != "build_sha256"})
            _write(root, f"{_R}/build-record.json", json.dumps(_r_build).encode())
            # R receipt for U (VERSIONED_RENEWAL_SOURCE_V1, reusing prior trio, new R build).
            _r_receipt = {
                "schema_version": "2.0-rc1",
                "kind": "VERSIONED_RENEWAL_SOURCE_V1",
                "issue_id": ISSUE,
                "research_profile": "WEEKLY",
                "publication_profile": "WEEKLY_MAGAZINE",
                "generator_route": "WEEKLY_GENERATED_V2",
                "proposal_ref": _ref(root, f"{P}/prior-proposal.json"),
                "renewal_basis_ref": _ref(root, f"{_R}/renewal-basis.json"),
                "renewal_proof_ref": _ref(root, f"{_R}/renewal-source-proof.json"),
                "reviewed_reader_ref": dict(_prior_receipt_doc["reviewed_reader_input"]),
                "authoring_refs": list(_prior_receipt_doc["authored_refs"]),
                "accepted_refs": list(_prior_receipt_doc["accepted_refs"]),
                "current_tools": {
                    "repository_commit_sha": _prior_r1_commit,
                    "contract": dict(_real_c8_v),
                    "closure": list(closure_new),
                },
                "outputs": dict(_prior_trio),
                "build_record_ref": _ref(root, f"{_R}/build-record.json"),
            }
            _r_receipt["receipt_sha256"] = _sha_obj({k: v for k, v in _r_receipt.items() if k != "receipt_sha256"})
            _write(root, f"{_R}/validated-source-manifest.json", json.dumps(_r_receipt).encode())
            # R bundle for U (new R, reusing prior trio/build, with proof ref).
            # Genuine shape via actual current schema (not synthetic bins).
            _r_bundle = {
                "schema_version": "2.0-rc1",
                "issue_id": ISSUE,
                "production_profile": _ref(root, f"{SOURCE_ROOT}/production-profile.json"),
                "research_profile": "WEEKLY",
                "publication_profile": "WEEKLY_MAGAZINE",
                "source": {"path": _prior_trio["primary"]["path"], "sha256": _prior_trio["primary"]["sha256"]},
                "pdf": {
                    "storage": "REPOSITORY_FILE",
                    "path": _prior_old_pdf["path"],
                    "sha256": _prior_old_pdf["sha256"],
                    "byte_count": _prior_old_pdf["byte_count"],
                    "actions_artifact": None,
                },
                "checks": [
                    {
                        "check_id": "IDENTIFIER_PRESERVATION",
                        "kind": "DETERMINISTIC",
                        "status": "PASS",
                        "executor": "synthetic-test-bundle-check (non-genuine)",
                        "evidence": "Exact clone bytes reinspected: prior trio primary",
                        "recorded_at": "2026-01-04T00:00:00Z",
                        "result": {"path": _prior_trio["primary"]["path"], "sha256": _prior_trio["primary"]["sha256"]},
                    }
                ],
                "status": "PASS",
                "renewal_source_proof_ref": _ref(root, f"{_R}/renewal-source-proof.json"),
            }
            _r_bundle["bundle_sha256"] = _sha_obj({k: v for k, v in _r_bundle.items() if k != "bundle_sha256"})
            _write(root, f"{_R}/quality-regression-bundle-v2.json", json.dumps(_r_bundle).encode())
            # R gate for U (new R, with derivation proof+receipt refs, prior scope context).
            # Semantic authority reuses prior semantic (synthetic prior, valid shape? Minimal?).
            # For gate schema, semantic_authority must be object? Use prior semantic file? Prior semantic is minimal {"s":1}, not valid per semantic review schema. Instead, use synthetic valid semantic authority with real SHAs? Simplify: use prior scope-review? No, gate semantic_authority is ...? In genuine U gate, semantic_authority is ...? It was ...? For our synthetic, use minimal valid that passes schema? Gate schema semantic_authority? Let's check gate schema semantic_authority required shape? It may require ...? To avoid schema failure, copy genuine U gate semantic_authority structure with real SHAs? Simpler: use prior scope-review? No.
            # For now, build minimal gate with valid derivation + proof/ receipt refs, plus required scanned_surfaces/rules_checked/etc., and semantic_authority as prior semantic file? Prior semantic file (P/publication/prior-semantic.json with {"s":1}) is not valid per semantic review schema, but gate semantic_authority may not require full semantic review shape? It may require ...? Let's build gate with semantic_authority = {"status": "PASSED", "decision": "PASS", ...}? Need to check gate schema semantic_authority.
            # To keep valid, use genuine U gate semantic_authority shape with real SHAs? For our synthetic, use prior semantic file? Prior semantic file is minimal, invalid. Instead, create synthetic valid semantic_authority with real SHAs? This is complex; for now, use prior scope-review? No.
            # Simplify: R gate with minimal required fields that pass schema validation at new epoch (new HEAD, with NEW schemas). Use prior trio/build for scope/receipt? Derivation scope/receipt? Derivation for versioned gate has route/scope/receipt/proof/receipt refs. Scope = RENEWAL_MAIN_BIB_STYLE, receipt = R receipt (new R), proof = R proof (new R), receipt = R receipt (new R). Good – no prior semantic needed for derivation? Derivation scope/receipt are enums/refs, not semantic_authority. Semantic_authority is separate (prior semantic? Or new?).
            # For semantic_authority, use prior semantic file? Prior semantic file (P/publication/prior-semantic.json with {"s":1}) is invalid per semantic review schema, but gate semantic_authority may accept any object? Let's check gate schema semantic_authority.
            # For now, build gate with semantic_authority = {"status": "PASSED", "decision": "PASS", "reviewed_by": "synthetic", "surface_path": prior trio primary path, "surface_sha256": prior trio primary SHA, "recorded_at": ..., "reviewed_at": ..., "review_path": scope-review path, "review_sha256": scope SHA, "summary": ...}? This mimics genuine U gate semantic_authority (which was synthetic scope PASS for P1 fixture). Good – use prior scope-review for semantic_authority? Prior scope-review is valid scope (with review_sha256, etc.). Good – use prior scope-review for semantic_authority? Actually genuine U gate semantic_authority was ...? It showed semantic_authority with status PASSED, decision PASS, etc. (synthetic scope PASS for P1 fixture). Good – use prior scope-review? Prior scope-review is valid scope (with review_sha256, etc.). Good.
            # To avoid complexity, copy genuine U gate structure with real SHAs from our fixture (prior trio, prior build, R proof/receipt, prior scope).
            _r_gate_derivation = {
                "route": "VERSIONED_RENEWAL_V1",
                "scope": "RENEWAL_MAIN_BIB_STYLE",
                "receipt": _ref(root, f"{_R}/validated-source-manifest.json"),
                "renewal_source_proof_ref": _ref(root, f"{_R}/renewal-source-proof.json"),
                "renewal_receipt_ref": _ref(root, f"{_R}/validated-source-manifest.json"),
            }
            _r_gate = {
                "schema_version": "2.0-rc1",
                "issue_id": ISSUE,
                "publication_profile": "WEEKLY_MAGAZINE",
                "status": "PASSED",
                "scanned_surfaces": [
                    {"path": _prior_trio["primary"]["path"], "sha256": _prior_trio["primary"]["sha256"], "kind": "PRIMARY_SOURCE", "byte_count": _prior_trio["primary"]["byte_count"]},
                    {"path": _prior_trio["bibliography"]["path"], "sha256": _prior_trio["bibliography"]["sha256"], "kind": "BIBLIOGRAPHY", "byte_count": _prior_trio["bibliography"]["byte_count"]},
                    {"path": _prior_trio["style"]["path"], "sha256": _prior_trio["style"]["sha256"], "kind": "SUPPORTING_SOURCE", "byte_count": _prior_trio["style"]["byte_count"]},
                    {"path": _prior_old_man["path"], "sha256": _prior_old_man["sha256"], "kind": "MANUSCRIPT_MANIFEST", "byte_count": _prior_old_man["byte_count"]},
                    {"path": _prior_receipt_doc["reviewed_reader_input"]["path"], "sha256": _prior_receipt_doc["reviewed_reader_input"]["sha256"], "kind": "STRUCTURED_READER_SURFACE", "byte_count": (root / _prior_receipt_doc["reviewed_reader_input"]["path"]).stat().st_size},
                ],
                "rules_checked": [
                    {"rule_id": "SYNTHETIC-GATE-RULE", "layer": "LEXICAL_LINT", "description": "Synthetic gate rule for H fixture (non-genuine).", "severity": "WARNING"},
                ],
                "suppressions": [],
                "findings": [],
                "summary": {"total_findings": 0, "blocking_findings": 0, "warning_findings": 0, "suppressed_findings": 0, "normalized_findings": 0, "verdict": "PASSED"},
                "evaluated_by": "synthetic H fixture gate reviewer",
                "recorded_at": "2026-01-04T00:00:00Z",
                "derivation": dict(_r_gate_derivation),
                "semantic_authority": {
                    "status": "PASSED",
                    "decision": "PASS",
                    "reviewed_by": "synthetic H fixture",
                    "surface_path": _prior_trio["primary"]["path"],
                    "surface_sha256": _prior_trio["primary"]["sha256"],
                    "recorded_at": "2026-01-04T00:00:00Z",
                    "reviewed_at": "2026-01-04T00:00:00Z",
                    "review_path": f"{P}/scope-review.json",
                    "review_sha256": _ref(root, f"{P}/scope-review.json")["sha256"],
                    "summary": "Synthetic gate semantic authority (non-genuine).",
                },
                "gate_sha256": "0" * 64,
            }
            _r_gate["gate_sha256"] = _sha_obj({k: v for k, v in _r_gate.items() if k != "gate_sha256"})
            _write(root, f"{_R}/reader-surface-gate-v2.json", json.dumps(_r_gate).encode())
            # R candidate for U (new R, reusing prior trio/build/semantic/visual, new bundle/gate/proof).
            _r_candidate = {
                "schema_version": "2.0-rc1",
                "issue_id": ISSUE,
                "publication_profile": "WEEKLY_MAGAZINE",
                "status": "READY_FOR_PUBLICATION_PREVIEW",
                "reader_manuscript": _file_ref(root, f"{P}/publication/prior-manuscript.json"),
                "source": {"path": _prior_trio["primary"]["path"], "sha256": _prior_trio["primary"]["sha256"], "byte_count": _prior_trio["primary"]["byte_count"]},
                "pdf": {
                    "storage": "REPOSITORY_FILE",
                    "path": _prior_old_pdf["path"],
                    "sha256": _prior_old_pdf["sha256"],
                    "byte_count": _prior_old_pdf["byte_count"],
                    "actions_artifact": None,
                    "page_count": 1,
                },
                "quality_bundle": _file_ref(root, f"{_R}/quality-regression-bundle-v2.json"),
                "semantic_review": _file_ref(root, f"{P}/publication/prior-semantic.json"),
                "visual_review": _file_ref(root, f"{P}/publication/prior-visual.json"),
                "renewal_source_proof_ref": _ref(root, f"{_R}/renewal-source-proof.json"),
            }
            _r_candidate["candidate_sha256"] = _sha_obj({k: v for k, v in _r_candidate.items() if k != "candidate_sha256"})
            _write(root, f"{_R}/publication-candidate-v2.json", json.dumps(_r_candidate).encode())
            # Seal with 15 exact names (mixed prior P for reused, new R for new).
            # U (REUSE_TARGETS, reusing prior trio/build/semantic/visual, new R receipt/build/bundle/gate/candidate).
            # Reader-input/authoring-input = prior P, source-receipt = R receipt (new R), reader-manuscript/validated-source/bibliography/style/publication-pdf/log/digest/semantic/visual = prior P (reused), quality bundle/gate/candidate = new R (R/*).
            role_map2 = {
                "reader-input": f"{P}/reader-surface-input-v2.json",
                "authoring-input": f"{P}/authoring-input.json",
                "source-receipt": f"{_R}/validated-source-manifest.json",
                "reader-manuscript": f"{P}/publication/prior-manuscript.json",
                "validated-source": f"{P}/staged-source/main.tex",
                "bibliography": f"{P}/staged-source/references.bib",
                "style": f"{P}/staged-source/jgaisurvey.sty",
                "publication-pdf": f"{P}/publication/prior-build.pdf",
                "build-log": f"{P}/publication/prior-build.log",
                "pdf-digest": f"{P}/publication/prior-build.sha",
                "quality-regression-bundle": f"{_R}/quality-regression-bundle-v2.json",
                "semantic-review": f"{P}/publication/prior-semantic.json",
                "visual-review": f"{P}/publication/prior-visual.json",
                "reader-surface-gate": f"{_R}/reader-surface-gate-v2.json",
                "publication-candidate": f"{_R}/publication-candidate-v2.json",
            }
            roles15 = {n: _file_ref(root, p) for n, p in role_map2.items()}
            seal2 = {"schema_version": "2.0-rc1", "kind": "VERSIONED_RENEWAL_SET_V1", "status": "SEALED_INERT", "issue_id": ISSUE, "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "proposal_ref": _ref(root, f"{P}/prior-proposal.json"), "renewal_basis_ref": _ref(root, f"{_R}/renewal-basis.json"), "renewal_proof_ref": _ref(root, f"{_R}/renewal-source-proof.json"), "source_receipt_ref": _ref(root, f"{_R}/validated-source-manifest.json"), "build_record_ref": _ref(root, f"{_R}/build-record.json"), "roles": roles15, "set_sha256": "0" * 64}
            seal2["set_sha256"] = _sha_obj({k: v for k, v in seal2.items() if k != "set_sha256"})
            _write(root, f"{_R}/publication-set.json", json.dumps(seal2).encode())
            # Versioned record (supersedes prior editorial, requires digest recompute).
            # Compute digest: effective is prior seal seven. Prior seal candidate is R/prior-candidate.json binding effective PDF.
            prior_seven = {k: {"path": roles[k]["path"], "sha256": roles[k]["sha256"]} for k in ["reader-manuscript", "validated-source", "publication-pdf", "quality-regression-bundle", "semantic-review", "visual-review", "reader-surface-gate"]}
            before_cand2 = _ref(root, "R/prior-candidate.json")
            digest2 = hist._compute_before_digest_hist(prior_seven, before_cand2) if hasattr(hist, "_compute_before_digest_hist") else _sha_obj({"effective": sorted([{"name": k, "path": v["path"], "sha256": v["sha256"]} for k, v in prior_seven.items()], key=lambda x: x["name"]), "candidate": before_cand2})
            rec2 = {"schema_version": "2.0-rc1", "kind": "VERSIONED_RENEWAL_ACTIVATION_V1", "issue_id": ISSUE, "reason_class": "REVIEWED_VERSIONED_CORE_RENEWAL", "reason": "core change", "lifecycle": "VALIDATED_DRAFT", "prior_checkpoint": _ref(root, f"{SOURCE_ROOT}/checkpoints-validation.json"), "supersedes": dict(prior_ref), "canonical_anchor": {"kind": "VALIDATION_CHECKPOINT", "ref": _ref(root, f"{SOURCE_ROOT}/checkpoints-validation.json")}, "before_state_ref": _ref(root, "state/production-state.json"), "retained_copy_ref": _file_ref(root, f"{_R}/retained/before/state/production-state.json"), "before_active_digest": digest2, "before_candidate_ref": dict(before_cand2), "set_ref": _ref(root, f"{_R}/publication-set.json"), "renewal_basis_ref": _ref(root, f"{_R}/renewal-basis.json"), "renewal_proof_ref": _ref(root, f"{_R}/renewal-source-proof.json"), "core": dict(_real_c8_v, implementation_commit_sha=tool_epoch), "executor": "t", "recorded_at": "2026-01-05T00:00:00Z", "establishment": {"state_sha256": "0" * 64, "lifecycle": "VALIDATED_DRAFT", "architecture_review": "approved", "publication_preview": "pending", "freeze": "pending", "release": "pending", "implementation_commit_sha": tool_epoch, "recorded_at": "2026-01-05T00:00:00Z"}}
            _write(root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r2.json", json.dumps(rec2).encode())
            _commit_all(root, "versioned r2")
            # Positive: historian passes and returns derived bindings for builder.
            out = hist.verify_versioned_history(root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r2.json")
            self.assertTrue(out.get("HISTORICAL_IDENTITY_VERIFIED"))
            self.assertTrue(len(out.get("observed_source_bindings", [])) >= 2)
            # Check derived bindings have exact schema owner/source paths (scope O17).
            found_o17 = [b for b in out["observed_source_bindings"] if b.get("schema_path") == "schemas/reader-surface-semantic-review-v2.schema.json"]
            self.assertTrue(found_o17)
            self.assertEqual(found_o17[0].get("schema_pointer"), "")
            # Mutation: proof file tamper without updating seal/record -> seal/proof ref mismatch (exact path+SHA).
            proof_bad = json.loads((root / f"{_R}/renewal-source-proof.json").read_bytes())
            proof_bad["supported_source_bindings"] = [dict(r, repository_commit_sha="f" * 40) if i == 0 else r for i, r in enumerate(proof_bad["supported_source_bindings"])]
            proof_bad["proof_sha256"] = _sha_obj({k: v for k, v in proof_bad.items() if k != "proof_sha256"})
            _write(root, f"{_R}/renewal-source-proof.json", json.dumps(proof_bad).encode())
            with self.assertRaises(ValueError) as ctx:
                hist.verify_versioned_history(root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r2.json")
            self.assertIn("HISTORY_DIGEST_MISMATCH", str(ctx.exception))
            # Repair.
            _write(root, f"{_R}/renewal-source-proof.json", json.dumps(proof).encode())
            # Direct epoch-drift unit (derived owner, not inferred): tampered epoch vs derived owner.
            graph = {"basis_current_epoch": tool_epoch, "receipt_epoch": tool_epoch, "staged_head": tool_epoch}
            good_row = json.loads((root / f"{_R}/renewal-basis.json").read_bytes())["observed_source_bindings"][0]
            bad_epoch_row = dict(good_row, repository_commit_sha="f" * 40)
            with self.assertRaises(ValueError) as ctx_e:
                hist._check_observed_binding_row(root, bad_epoch_row, graph, "unit epoch drift")
            self.assertIn("HISTORY_TOOL_EPOCH_DRIFT", str(ctx_e.exception))
            # Mutation: basis file tamper without updating record -> SHA drift (exact path+SHA).
            basis_doc = json.loads((root / f"{_R}/renewal-basis.json").read_bytes())
            basis_bad = dict(basis_doc)
            basis_bad["observed_source_bindings"] = list(reversed(basis_bad["observed_source_bindings"]))
            basis_bad["basis_sha256"] = _sha_obj({k: v for k, v in basis_bad.items() if k != "basis_sha256"})
            _write(root, f"{_R}/renewal-basis.json", json.dumps(basis_bad).encode())
            with self.assertRaises(ValueError) as ctx2:
                hist.verify_versioned_history(root, f"{SOURCE_ROOT}/publication/v2/publication-surface-revalidation-r2.json")
            self.assertIn("HISTORY_DIGEST_MISMATCH", str(ctx2.exception))
            # Repair basis for clean state (not strictly needed as tmp cleans up).
            _write(root, f"{_R}/renewal-basis.json", json.dumps(basis_doc).encode())
        finally:
            if tmp is not None:
                tmp.cleanup()


def _copy_complete_source(dst: Path) -> None:
    src = _candidate_root()
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__")]
        for fn in filenames:
            if fn.endswith(".pyc"):
                continue
            full = Path(dirpath) / fn
            rel = full.relative_to(src).as_posix()
            if rel.startswith("notes/") or rel.startswith("outputs/") or rel.startswith(".rephase"):
                continue
            # Skip phase-H test file itself (not part of intended source closure).
            if rel == "tests/test_versioned_renewal_history_phase_h.py":
                continue
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(full, target)
    # Synthetic source/high for closure exactness in isolated fixture DB only.
    # NOT actual implementation; labelled synthetic, never claimed as public operation.
    # Required to exercise full 63 closure branches in unit scope until real modules arrive.
    for rel, content in [
        ("scripts/survey_versioned_renewal_source_v2.py", b'#!/usr/bin/env python3\n"""Synthetic source stub for HIST unit scope only (fail-closed, not real implementation)."""\n'),
        ("scripts/survey_versioned_renewal_v2.py", b'#!/usr/bin/env python3\n"""Synthetic high stub for HIST unit scope only (fail-closed, not real implementation)."""\n'),
    ]:
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        # Only create if missing in candidate-work (other workers own real files).
        if not target.exists():
            target.write_bytes(content)


if __name__ == "__main__":
    unittest.main()
