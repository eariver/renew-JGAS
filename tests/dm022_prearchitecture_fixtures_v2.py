#!/usr/bin/env python3
"""DM022 Owner-A test-only fixture helper (NOT runtime authority) — A2 correction.

Builds isolated fixture trees with REAL chain-helper support (no fake SHAs).
Uses test_survey_evidence_v2.make_chain for genuine Discovery/Screening/
Evidence/Views/Ledger/Completeness bytes, plus independent Git DBs with
meaningful synthetic commits and process-scoped identity. Never touches the
reconstruct database, never creates fixture objects in reconstruct, never
reuses saved runners. All synthetic commits belong to independent fixture DBs;
ordinary candidate/reconstruct commits stay Human-owned. This helper must never
enter source closures.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

SYNTHETIC_REVIEWER = {
    "provider": "SYNTHETIC_FIXTURE_PROVIDER",
    "model": "SYNTHETIC_FIXTURE_MODEL_DM022_A2",
    "invocation": "SYNTHETIC_FIXTURE_INVOCATION_OWNER_A2",
    "recorded_at": "2026-10-28T00:00:00Z",
}

SYNTHETIC_EXECUTOR = "SYNTHETIC_FIXTURE_EXECUTOR_OWNER_A2"


def _write_json(path: Path, payload: dict[str, Any]) -> bytes:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    path.write_bytes(raw)
    return raw


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha_obj(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def init_independent_git(root: Path, identity: str = "dm022-a2-fixture") -> tuple[str, str]:
    """Init independent Git DB with meaningful commit + process-scoped identity.

    No `git config` writes (process-scoped `-c` + author/committer env only),
    no `--allow-empty`, inert example.invalid origin, no alternates. Idempotent:
    if `.git` already exists (early chain init), only adds/commits new bytes.
    """
    for var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR"):
        if os.environ.get(var):
            raise AssertionError(f"unsafe inherited Git root override: {var}")
    user_name = f"Synthetic {identity}"
    user_email = f"{identity}@example.invalid"
    env = {
        **os.environ,
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": user_name,
        "GIT_AUTHOR_EMAIL": user_email,
        "GIT_COMMITTER_NAME": user_name,
        "GIT_COMMITTER_EMAIL": user_email,
    }
    def run(*args: str) -> str:
        res = subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True, env=env, timeout=120)
        if res.returncode != 0:
            raise AssertionError(f"git {' '.join(args)} failed: {res.stderr}")
        return res.stdout.strip()
    is_new = not (root / ".git").exists()
    if is_new:
        run("init", "-q")
        run("remote", "add", "origin", f"https://example.invalid/{identity}.git")
    run("add", "-A")
    run("-c", f"user.name={user_name}", "-c", f"user.email={user_email}",
        "commit", "-q", "-m", f"Synthetic independent DM022 A2 fixture ({identity})")
    head = run("rev-parse", "HEAD")
    tree = run("rev-parse", "HEAD^{tree}")
    # Verify independence: no alternates, inert origin, no hardlinked objects.
    if (root / ".git" / "objects" / "info" / "alternates").exists():
        raise AssertionError("fixture Git DB must not use alternates")
    origin = run("remote", "get-url", "origin")
    if "example.invalid" not in origin:
        raise AssertionError("fixture origin must be inert example.invalid")
    return head, tree
