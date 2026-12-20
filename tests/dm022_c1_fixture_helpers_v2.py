#!/usr/bin/env python3
"""DM022 C1 shared fixture helpers (C1 owned).

Explicit copy lists include new untracked 2+5. No Git fixture objects in
reconstruct DB; independent temp Git DBs only (inert origin, process-scoped
identity, meaningful synthetic contents). No ordinary commits in reconstruct.
Source-committed synthetic fixture DB later separately permitted.

Covers P3S/renewal/Weekly-derivation/Longform-integration shared helpers owned
by C1. Other workers request copy-list changes rather than editing here.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

# New untracked 2+5 (actual modules/schemas, counts not authority).
DM022_NEW_MODULES_2 = (
    "scripts/survey_prearchitecture_acceptance_v2.py",
    "scripts/survey_research_authority_v2.py",
)
DM022_NEW_SCHEMAS_5 = (
    "schemas/dm022-preadoption-report-v2.schema.json",
    "schemas/dm022-revision-manifest-v2.schema.json",
    "schemas/dm022-revision-proof-v2.schema.json",
    "schemas/dm022-revision-request-v2.schema.json",
    "schemas/dm022-supersession-checkpoint-v2.schema.json",
)
DM022_NEW_UNTRACKED_7 = tuple(sorted(set(DM022_NEW_MODULES_2) | set(DM022_NEW_SCHEMAS_5)))

# Explicit C1 copy lists (staged/renewal/derivation/integration).
# Historical G71 sets retained; G76 adds 2+5. No wildcard, no silent omit.
C1_EXPLICIT_COPY_LIST_G71_STAGED_PY = 35
C1_EXPLICIT_COPY_LIST_G71_STAGED_SCHEMAS = 22
C1_EXPLICIT_COPY_LIST_G76_STAGED_PY = 37
C1_EXPLICIT_COPY_LIST_G76_STAGED_SCHEMAS = 27
C1_EXPLICIT_COPY_LIST_G71_RECEIPT_PER_ROUTE = 63
C1_EXPLICIT_COPY_LIST_G76_RECEIPT_PER_ROUTE = 70
C1_EXPLICIT_COPY_LIST_G76_UNION = 73
C1_EXPLICIT_COPY_LIST_G71_WEEKLY_CANON = 29
C1_EXPLICIT_COPY_LIST_G76_WEEKLY_CANON = 36
C1_EXPLICIT_COPY_LIST_G71_LONGFORM_CANON = 34
C1_EXPLICIT_COPY_LIST_G76_LONGFORM_CANON = 41
C1_EXPLICIT_COPY_LIST_G67_PIPELINE = 67
C1_EXPLICIT_COPY_LIST_G71_PIPELINE = 71
C1_EXPLICIT_COPY_LIST_G76_PIPELINE = 76


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_object(value) -> str:
    return sha_bytes(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def run_git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=str(root),
        capture_output=True,
        timeout=30,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1",
             "GIT_AUTHOR_NAME": "dm022-c1-fixture", "GIT_AUTHOR_EMAIL": "dm022-c1-fixture@example.invalid",
             "GIT_COMMITTER_NAME": "dm022-c1-fixture", "GIT_COMMITTER_EMAIL": "dm022-c1-fixture@example.invalid"},
    )


def init_independent_repo(root: Path) -> None:
    """Init independent fixture DB (inert origin, process-scoped identity).

    No `git config` writes: identity travels via `-c`/author env only.
    """
    proc = run_git(root, "init", "-b", "main")
    assert proc.returncode == 0, proc.stderr[:500]
    run_git(root, "remote", "add", "origin", "https://example.invalid/dm022-c1-fixture.git")


def commit_all(root: Path, message: str) -> str:
    proc = run_git(root, "add", "-A")
    assert proc.returncode == 0, proc.stderr[:1000]
    proc2 = run_git(root, "-c", "user.name=dm022-c1-fixture",
                    "-c", "user.email=dm022-c1-fixture@example.invalid",
                    "-c", "commit.gpgsign=false", "commit", "-m", message)
    assert proc2.returncode == 0, proc2.stderr[:1000]
    proc3 = run_git(root, "rev-parse", "HEAD")
    assert proc3.returncode == 0
    epoch = proc3.stdout.decode().strip()
    assert len(epoch) == 40 and all(c in "0123456789abcdef" for c in epoch)
    return epoch


def write_file(root: Path, rel: str, data: bytes) -> dict:
    target = root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return {"path": rel, "sha256": sha_bytes(data), "byte_count": len(data)}


def make_prearch_record() -> dict:
    """Minimal typed PREARCH research node (upstream only, never publication).

    Strict schema uses ``reason`` (not ``reason_class``; publication uses
    ``reason_class``). Manufactured dicts alone never prove acceptance; family
    tests must run actual own-epoch fixtures with public verifiers.
    """
    return {
        "kind": "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1",
        "reason": "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION",
        "operation": {"from_state": "EVIDENCE_REVIEWED", "to_state": "EVIDENCE_REVIEWED"},
        "producer_boundary": "CANDIDATES_NORMALIZED->EVIDENCE_REVIEWED",
        "checkpoints": ["evidence", "materiality", "completeness"],
    }


def make_legacy_record() -> dict:
    return {"reason_class": "LEGACY_REASON"}
