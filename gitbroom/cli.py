"""Command line interface for gitbroom."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from . import __version__
from .core import (
    Branch,
    GitError,
    default_branch,
    delete_branch,
    is_protected,
    is_stale,
    list_branches,
)

COLORS = {"merged": "\033[32m", "stale": "\033[33m", "remote": "\033[36m"}
RESET = "\033[0m"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gitbroom",
        description="Safely sweep merged and stale git branches. Dry-run by default.",
    )
    parser.add_argument("--apply", action="store_true", help="actually delete branches (default: dry-run)")
    parser.add_argument("--remote", action="store_true", help="also consider remote-tracking branches")
    parser.add_argument("--days", type=int, default=60, help="stale threshold in days (default: 60)")
    parser.add_argument(
        "--protect",
        action="append",
        default=[],
        metavar="GLOB",
        help="branch pattern to protect (repeatable, e.g. 'release/*')",
    )
    parser.add_argument("--force", action="store_true", help="allow deleting stale unmerged local branches (-D)")
    parser.add_argument("--path", default=".", help="repository path (default: current directory)")
    parser.add_argument("--version", action="version", version=f"gitbroom {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repo = Path(args.path)
    if not (repo / ".git").exists():
        print(f"gitbroom: not a git repository: {repo}", file=sys.stderr)
        return 2
    try:
        base = default_branch(repo)
        branches = list_branches(repo, args.days)
    except GitError as exc:
        print(f"gitbroom: {exc}", file=sys.stderr)
        return 2

    candidates: list[tuple[Branch, str]] = []
    for branch in branches:
        if branch.kind == "remote" and not args.remote:
            continue
        if is_protected(branch.name, base, args.protect):
            continue
        if branch.merged:
            candidates.append((branch, "merged"))
        elif is_stale(branch, args.days):
            candidates.append((branch, "stale"))

    use_color = sys.stdout.isatty()
    print(f"gitbroom - default branch: {base}")
    if not candidates:
        print("  Nothing to sweep. Your branches are tidy.")
        return 0

    verb = "DELETING" if args.apply else "would delete"
    print(f"  {verb} {len(candidates)} branch(es):")
    for branch, reason in candidates:
        color = COLORS.get(reason, "") if use_color else ""
        reset = RESET if use_color else ""
        age_days = int((time.time() - branch.last_commit_ts) / 86400) if branch.last_commit_ts else 0
        print(f"    {color}{reason:<6}{reset} {branch.name:<30} (last commit {age_days}d ago)")

    if not args.apply:
        print("\n  Dry-run only. Re-run with --apply to delete.")
        return 0

    deleted = 0
    for branch, _ in candidates:
        if branch.kind == "local" and not branch.merged and not args.force:
            print(f"  skip {branch.name}: unmerged (use --force to delete anyway)")
            continue
        try:
            delete_branch(branch, repo, force=args.force)
            deleted += 1
            print(f"  deleted {branch.name}")
        except GitError as exc:
            print(f"  failed {branch.name}: {exc}", file=sys.stderr)
    print(f"\n  {deleted} branch(es) removed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
