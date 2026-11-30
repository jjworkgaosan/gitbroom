<div align="center">

# gitbroom

**Sweep away merged and stale git branches — safely.**

[![PyPI](https://img.shields.io/badge/PyPI-gitbroom-blue.svg?logo=pypi)](https://pypi.org/project/gitbroom/)
[![Stars](https://img.shields.io/github/stars/jjworkgaosan/gitbroom?style=social)](https://github.com/jjworkgaosan/gitbroom/stargazers)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776ab.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Zero dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](pyproject.toml)

Safely sweep merged and stale git branches. **Dry-run by default.**

![gitbroom demo](demo.gif)

</div>

> **The toolkit:** [envlens](https://github.com/jjworkgaosan/envlens) · [gitbroom](https://github.com/jjworkgaosan/gitbroom) · [mdguard](https://github.com/jjworkgaosan/mdguard) · [website](https://jjworkgaosan.github.io/)

## The problem

Every long-lived repo ends up with dozens of forgotten branches — `fix/login`, `test-2`, `experiment/new-parser`. Deleting them by hand is tedious, and `git branch -D` on the wrong one is scary. `gitbroom` shows you exactly what it *would* delete, then cleans up once you approve.

## Why gitbroom

- **Safe first** — dry-run is the default; nothing is deleted until you pass `--apply`.
- **Smart detection** — finds `main` / `master` / `origin/HEAD` automatically.
- **Protect what matters** — `--protect 'release/*'` keeps important branches.
- **Zero dependencies** — standard library plus the `git` binary you already have.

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

# Never touch release or hotfix branches
gitbroom --apply --protect 'release/*' --protect 'hotfix/*'

# Delete stale but unmerged local branches too (-D)
gitbroom --apply --force
```

<details>
<summary>Example output</summary>

```text
gitbroom - default branch: main
  would delete 2 branch(es):
    merged feature/done                   (last commit 4d ago)
    merged fix/login                      (last commit 12d ago)

  Dry-run only. Re-run with --apply to delete.
```

</details>

## Safety rules

| Situation | Behaviour |
| --- | --- |
| Default branch | Always protected |
| Branch matching `--protect` | Always protected |
| Merged branch | Deleted with safe `git branch -d` |
| Stale but unmerged | Skipped unless `--force` |
| Current checked-out branch | Never considered |
| Remote branch | Only with `--remote`; deletes via `git push <remote> --delete` |

## Use as a git alias

Add to your `~/.gitconfig`:

```ini
[alias]
    broom = !gitbroom
```

Then run `git broom` from any repo.

## Comparison

| | gitbroom | `git branch -d` manually | `git prune` |
| --- | --- | --- | --- |
| Dry-run preview | Yes | No | No |
| Merged + stale detection | Both | Manual | Stale only |
| Protected patterns | Yes | No | No |
| Remote branches | Optional | Manual | No |
| One command | Yes | Repetitive | Partial |

## Development

```bash
python -m unittest discover -s tests -v
```

## Contributing

Issues and pull requests are welcome. Have a cleanup pattern gitbroom doesn't cover yet? Open an issue with your workflow.

## License

MIT
