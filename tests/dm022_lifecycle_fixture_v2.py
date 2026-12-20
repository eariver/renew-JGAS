#!/usr/bin/env python3
"""DM022 whole-lifecycle fixture helper (Owner General witness ONLY).

Test-only helper, never runtime authority, never enters source closures.
Builds isolated independent fixture DBs with meaningful synthetic contents
and process-scoped identity (no GIT global config, no empty commits,
no root DB objects, inert origin, no sharing/alternates).
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path
from typing import Any

SYNTHETIC_REVIEWER = {
    "provider": "SYNTHETIC_FIXTURE_PROVIDER",
    "model": "SYNTHETIC_FIXTURE_MODEL_DM022_FULL_V2",
    "invocation": "SYNTHETIC_FIXTURE_INVOCATION_GENERAL_FULL_V2",
    "recorded_at": "2026-10-28T00:00:00Z",
}

SYNTHETIC_EXECUTOR = "SYNTHETIC_FIXTURE_EXECUTOR_GENERAL_FULL_V2"
SYNTHETIC_RUNNER_INVOCATION = "SYNTHETIC_FIXTURE_INVOCATION_GENERAL_FULL_V2"


def write_json(path: Path, payload: Any) -> bytes:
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
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def init_independent_git(root: Path, identity: str) -> tuple[str, str]:
    """Init independent Git DB with meaningful content + process-scoped identity.

    No `git config` writes (process-scoped `-c` + author/committer env only),
    never `--allow-empty`, inert example.invalid origin. Idempotent: shared
    sandbox pre-creates the DB, so existing repos only add/commit new bytes.
    """
    for var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
                "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR"):
        if os.environ.get(var):
            raise AssertionError(f"unsafe inherited Git root override: {var}")
    user_name = f"Synthetic {identity}"
    user_email = f"{identity}@example.invalid"
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_AUTHOR_NAME": user_name, "GIT_AUTHOR_EMAIL": user_email,
           "GIT_COMMITTER_NAME": user_name, "GIT_COMMITTER_EMAIL": user_email}
    def run(*args: str) -> str:
        res = subprocess.run(["git", *args], cwd=str(root),
                             capture_output=True, text=True, env=env, timeout=120)
        if res.returncode != 0:
            raise AssertionError(f"git {' '.join(args)} failed: {res.stderr[:2000]}")
        return res.stdout.strip()
    if not (root / ".git").exists():
        run("init", "-q")
        run("remote", "add", "origin", f"https://example.invalid/{identity}.git")
    run("add", "-A")
    run("-c", f"user.name={user_name}", "-c", f"user.email={user_email}",
        "commit", "-q", "-m", f"Synthetic independent DM022 full-lifecycle fixture ({identity})")
    head = run("rev-parse", "HEAD")
    tree = run("rev-parse", "HEAD^{tree}")
    if (root / ".git" / "objects" / "info" / "alternates").exists():
        raise AssertionError("fixture Git DB must not use alternates")
    origin = run("remote", "get-url", "origin")
    if "example.invalid" not in origin:
        raise AssertionError("fixture origin must be inert example.invalid")
    return head, tree


def fixture_commit(root: Path, message: str) -> tuple[str, str]:
    user_name = "Synthetic dm022-lifecycle-fixture"
    user_email = "dm022-lifecycle-fixture@example.invalid"
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_AUTHOR_NAME": user_name, "GIT_AUTHOR_EMAIL": user_email,
           "GIT_COMMITTER_NAME": user_name, "GIT_COMMITTER_EMAIL": user_email}
    subprocess.run(["git", "add", "-A"], cwd=str(root), check=True,
                   capture_output=True, env=env, timeout=120)
    subprocess.run(["git", "-c", f"user.name={user_name}", "-c", f"user.email={user_email}",
                    "commit", "-q", "-m", message], cwd=str(root), check=True,
                   capture_output=True, env=env, timeout=120)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root), check=True,
                          capture_output=True, text=True, env=env, timeout=120).stdout.strip()
    tree = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=str(root), check=True,
                          capture_output=True, text=True, env=env, timeout=120).stdout.strip()
    return head, tree
