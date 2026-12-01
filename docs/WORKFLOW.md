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

- [Conventional Commits](https://www.conventionalcommits.org/) style subjects:
  `feat: add full-screen mode`, `fix: keep Needs you at the bottom`, `docs: …`, `chore: …`.
- Commits are authored as the repo owner. No `Co-Authored-By` or other trailers.
- The PR is squash-merged, so the PR title becomes the commit on `main`; branch commits can
  be informal.

## Pull requests

1. Push the branch and open a PR into `main` using the template.
2. The PR title must be a Conventional Commit (`feat: …`, `fix: …`). A bot checks it, because
   the squash commit, the version bump and the changelog entry all come from it.
3. CI must pass: the personal-details check on `app/index.html`, a Python lint (ruff, errors
   only), and a run of the vault scripts on the starter vault.
4. If the UI changed, retake screenshots (`tools/screenshots/`) in the same PR.
5. The owner reviews and **squash-merges**. `main` is protected: no direct pushes, and the
   checks must pass.

## Automation

| Tool | What it does |
|---|---|
| **CI** (`.github/workflows/ci.yml`) | Personal-details check, ruff lint, vault-script smoke test on every PR |
| **PR title check** (`pr-title.yml`) | Fails a PR whose title isn't a Conventional Commit |
| **release-please** (`release-please.yml`) | Keeps a release PR open that bumps `version.txt` and writes `CHANGELOG.md` from merged PR titles. Merging it tags `vX.Y.Z`, creates the GitHub Release and attaches `cairn-vX.Y.Z.html` |
| **Dependabot** (`.github/dependabot.yml`) | Monthly PRs to keep the GitHub Actions up to date |

## Versions

Cairn uses [Semantic Versioning](https://semver.org/), driven by PR titles:

| PR title | Before 1.0 | After 1.0 |
|---|---|---|
| `fix:`, `perf:` | patch (`0.2.1`) | patch |
| `feat:` | minor (`0.3.0`) | minor |
| `feat!:` or a `BREAKING CHANGE:` footer | minor | major |
| `docs:`, `chore:`, `ci:`, `refactor:` | no release on their own | |

`1.0.0` is reserved for the first public release. The current version is in `version.txt`.
The app's own build stamp (for example `version 2 Dec 01:10` in Settings) is named in each
`sync:` PR title or body, so a running copy can be traced to a release.

## Releasing

1. Merge PRs into `main` as usual. release-please opens or updates a
   `chore(main): release X.Y.Z` PR listing what's in it.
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
     └─ sync/<stamp> branch ─► tools/sync_app.py ─► PR ─► squash-merge ─► release PR ─► vX.Y.Z
```

Every published build is synced through a `sync/` PR the same day. Once the personal values
listed in [RELEASE-CHECKLIST.md](RELEASE-CHECKLIST.md) become settings, the scrub step goes
away and the repo becomes the source: changes are made on a branch here first, and the app is
deployed from the release tag.
