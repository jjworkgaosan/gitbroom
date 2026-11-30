"""Core git operations for gitbroom (stdlib only, shells out to git)."""
from __future__ import annotations

import fnmatch
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path


class GitError(RuntimeError):
    """Raised when a git command fails."""


def git(*args: str, cwd: str | Path | None = None) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise GitError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout.strip()


@dataclass(frozen=True)
class Branch:
    name: str
    kind: str  # "local" or "remote"
    last_commit_ts: int
    merged: bool


def default_branch(cwd: str | Path | None = None) -> str:
    """Detect the repository's default branch (main/master/origin HEAD)."""
    try:
        ref = git("symbolic-ref", "--short", "refs/remotes/origin/HEAD", cwd=cwd)
        return ref.split("/", 1)[-1]
    except GitError:
        pass
    refs = git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=cwd).splitlines()
    for candidate in ("main", "master"):
        if candidate in refs:
            return candidate
    return refs[0] if refs else "main"


def list_branches(cwd: str | Path | None = None, days: int = 60) -> list[Branch]:
    """List local and remote branches with merge status and last-commit time."""
    base = default_branch(cwd)
    merged_local = set(git("branch", "--merged", base, "--format=%(refname:short)", cwd=cwd).splitlines())
    current = git("rev-parse", "--abbrev-ref", "HEAD", cwd=cwd).strip()

    branches: list[Branch] = []
    local_refs = git("for-each-ref", "--format=%(refname:short)|%(creatordate:unix)", "refs/heads", cwd=cwd)
    for line in local_refs.splitlines():
        name, _, ts = line.rpartition("|")
        branches.append(
            Branch(name, "local", int(ts or 0), name in merged_local and name != current)
        )

    try:
        remote_refs = git(
            "for-each-ref", "--format=%(refname:short)|%(creatordate:unix)", "refs/remotes", cwd=cwd
        )
        merged_remote = set(
            git("branch", "-r", "--merged", base, "--format=%(refname:short)", cwd=cwd).splitlines()
        )
    except GitError:
        remote_refs = ""
        merged_remote = set()
    for line in remote_refs.splitlines():
        name, _, ts = line.rpartition("|")
        if name.endswith("/HEAD"):
            continue
        branches.append(Branch(name, "remote", int(ts or 0), name in merged_remote))
    return branches


def is_protected(name: str, base: str, patterns: list[str]) -> bool:
    """Return True if a branch must never be deleted."""
    short = name.split("/", 1)[-1] if "/" in name else name
    if short == base:
        return True
    for pattern in patterns:
        if fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(short, pattern):
            return True
    return False


def is_stale(branch: Branch, days: int) -> bool:
    return bool(branch.last_commit_ts) and (time.time() - branch.last_commit_ts) > days * 86400


def delete_branch(branch: Branch, cwd: str | Path | None = None, force: bool = False) -> str:
    """Delete a single branch. Merged branches use safe -d; stale ones need force."""
    if branch.kind == "local":
        flag = "-d" if branch.merged or not force else "-D"
        return git("branch", flag, branch.name, cwd=cwd)
    remote, _, ref = branch.name.partition("/")
    return git("push", remote, "--delete", ref, cwd=cwd)
