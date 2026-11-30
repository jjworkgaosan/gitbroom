# gitbroom

> Safely sweep merged and stale git branches. **Dry-run by default.**

Local branches pile up. `gitbroom` finds branches that are already merged into your default branch (or that have gone stale) and cleans them up — but it never deletes anything until you pass `--apply`.

## Why

- **Safe first** - dry-run is the default; nothing is deleted unless you say so.
- **Smart detection** - finds `main`/`master`/`origin/HEAD` automatically.
- **Protect what matters** - `--protect 'release/*'` keeps important branches.
- **Zero dependencies** - standard library plus the `git` binary you already have.

## Install

```bash
pip install gitbroom
```

## Usage

```bash
# See what would be cleaned (dry-run)
gitbroom

# Actually delete merged + stale local branches
gitbroom --apply

# Also consider remote-tracking branches
gitbroom --apply --remote

# Custom stale threshold (default 60 days)
gitbroom --days 30

# Never touch release branches
gitbroom --apply --protect 'release/*' --protect 'hotfix/*'

# Delete stale but unmerged local branches too (-D)
gitbroom --apply --force
```

Example output:

```text
gitbroom - default branch: main
  would delete 3 branch(es):
    merged  feature/done                  (last commit 4d ago)
    merged  fix/login                     (last commit 12d ago)
    stale   experiment/new-parser         (last commit 95d ago)

  Dry-run only. Re-run with --apply to delete.
```

## Safety rules

| Situation | Behaviour |
| --- | --- |
| Default branch | Always protected |
| Branch matching `--protect` | Always protected |
| Merged branch | Deleted with safe `git branch -d` |
| Stale but unmerged | Skipped unless `--force` |
| Current checked-out branch | Never considered |
| Remote branch | Only with `--remote`; deletes via `git push <remote> --delete` |

## Use as an alias

Add to your `~/.gitconfig`:

```ini
[alias]
    broom = !gitbroom
```

Then run `git broom` from any repo.

## Development

```bash
python -m unittest discover -s tests -v
```

## License

MIT
