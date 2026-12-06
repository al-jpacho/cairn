# Workflow: branches, pull requests and releases

## Branches

`main` is always releasable. Nothing is committed to it directly; every change arrives
through a pull request.

Work happens on short-lived branches cut from `main`, named by type:

| Prefix | For | Example |
|---|---|---|
| `feat/` | New features | `feat/full-screen-mode` |
| `fix/` | Bug fixes | `fix/inbox-needs-you-placement` |
| `sync/` | Bringing a new app build in with `tools/sync_app.py` | `sync/2026-12-02-0040` |
| `docs/` | Documentation and screenshots only | `docs/full-screen-screenshots` |
| `chore/` | Tooling, CI, repo housekeeping | `chore/repo-workflow` |

Delete the branch after it's merged.

## Commits

PRs are **rebase-merged**: every commit on a branch lands on `main` exactly as written, so
every commit has to be clean.

- Every commit subject is a [Conventional Commit](https://www.conventionalcommits.org/):
  `feat: add full-screen mode`, `fix(inbox): keep Needs you at the bottom`, `docs: …`.
  Types: `feat`, `fix`, `perf`, `refactor`, `docs`, `test`, `build`, `chore`, `ci`, `revert`.
  Add `!` (`feat!: …`) for a breaking change.
- One logical change per commit, small enough to read on its own. Tidy a branch with
  `git rebase -i origin/main` (reword, squash, fixup) before asking for review.
- No merge commits on branches: update a branch with `git rebase origin/main`, not
  `git merge`. On GitHub, use the arrow next to **Update branch** and pick
  **Update with rebase**: the button's default merges, and the commit check fails on that.
- Commits are authored as the repo owner. No `Co-Authored-By` or other trailers.
- Once merged, `main` is never rewritten. If something is wrong, fix it in a new branch
  (`fix: …` or `revert: …`).

## Pull requests

1. Push the branch and open a PR into `main` using the template.
2. CI checks every commit in the PR (`conventional-commits`) and the PR title
   (`conventional-title`). Each commit feeds the version bump and the changelog.
3. CI must pass: the personal-details check on `app/index.html`, a Python lint (ruff, errors
   only), and a run of the vault scripts on the starter vault.
4. If the UI changed, retake screenshots (`tools/screenshots/`) in the same PR.
5. The owner reviews and **rebase-merges** ("Rebase and merge"). `main` is protected: no
   direct pushes, linear history, no force pushes, and the checks must pass.

## Automation

| Tool | What it does |
|---|---|
| **CI** (`.github/workflows/ci.yml`) | Personal-details check, ruff lint, vault-script smoke test on every PR |
| **Commit checks** (`pr-title.yml`) | Fails a PR if any commit isn't a Conventional Commit, is a merge commit or has a co-author trailer (`tools/check_commits.py`), or if the PR title isn't one |
| **release-please** (`release-please.yml`) | Keeps a release PR open that bumps `version.txt` and writes `CHANGELOG.md` from the commits on `main`. Merging it tags `vX.Y.Z`, creates the GitHub Release and attaches `cairn-vX.Y.Z.html` |
| **CLA** (`.github/workflows/cla.yml`) | Asks outside contributors to accept the [CLA](../CLA.md) on their first PR and records it on the `cla-signatures` branch. The owner and bots are exempt |
| **Dependabot** (`.github/dependabot.yml`) | Monthly PRs to keep the GitHub Actions up to date |

## Versions

Cairn uses [Semantic Versioning](https://semver.org/), driven by commit types:

| Commit | Before 1.0 | After 1.0 |
|---|---|---|
| `fix:`, `perf:` | patch (`0.2.1`) | patch |
| `feat:` | minor (`0.3.0`) | minor |
| `feat!:` or a `BREAKING CHANGE:` footer | minor | major |
| `docs:`, `chore:`, `ci:`, `refactor:` | no release on their own | |

`1.0.0` is reserved for the first public release. The current version is in `version.txt`.
The app's own build stamp (for example `version 2 Dec 01:10` in Settings) is named in each
sync commit or PR, so a running copy can be traced to a release.

## Releasing

1. Merge PRs into `main` as usual. release-please opens or updates a
   `chore(main): release X.Y.Z` PR listing what's in it.
   It rebuilds that PR from `main` on every push (`always-update` in
   `release-please-config.json`), so the release PR never needs updating by hand.
2. When you want to ship, merge that PR. The tag, GitHub Release and attached app file are
   created automatically.
3. **Deploy:** publish the same build as the installed Cairn app, so the app people run
   matches the release.

## How app changes flow today

The live app is still developed as a single working file outside this repo and scrubbed of
personal details on the way in, so a release currently looks like this:

```
working file ──publish──► installed app (live)
     │
     └─ sync/<stamp> branch ─► tools/sync_app.py ─► PR ─► rebase-merge ─► release PR ─► vX.Y.Z
```

Every published build is synced through a `sync/` PR the same day. Once the personal values
listed in [RELEASE-CHECKLIST.md](RELEASE-CHECKLIST.md) become settings, the scrub step goes
away and the repo becomes the source: changes are made on a branch here first, and the app is
deployed from the release tag.
