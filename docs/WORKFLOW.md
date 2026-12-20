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
   only), a run of the vault scripts on the starter vault, the guard tests (`tools/tests/`, see
   [SECURITY.md](SECURITY.md)), and the app smoke test
   (`tools/smoke/smoke.py`), which opens every view on the demo vault and fails on any
   console error or on a serious or critical accessibility violation (axe-core, both themes).
4. Docs and screenshots change in the same PR as the code they describe (see below).
5. The owner reviews and **rebase-merges** ("Rebase and merge"). `main` is protected: no
   direct pushes, linear history, no force pushes, and the checks must pass.

## Keep docs and screenshots in step

A pull request isn't done until the docs and screenshots match what it ships. Don't leave them
for a follow-up.

**Screenshots.** If a PR changes anything you can see (a new view, a moved button, a new tab, new
wording on screen), retake them in the same PR:

- Run `tools/screenshots/shoot.py` and `gif.py` (setup in [SYNCING.md](SYNCING.md#screenshots)),
  and commit every image that changed, even ones the PR didn't set out to change: a new header
  tab, say, shows in all of them.
- A new view or lens gets its own shot: add the step to `shoot.py`, and add demo data to
  `fake-vault.js` so the shot shows something (dates on or before 1 Dec 2026).
- A new view also gets a step in `tools/smoke/smoke.py`: open it, do one safe thing (an edit
  and Undo where it has one), and let the test check the vault is back as it was. Add it to the
  accessibility step's list of views too.
- Look at the images before committing them.

**Docs.** If a PR changes behaviour, update every doc that describes it:

| What changed | Update |
|---|---|
| Something a user can do or see | `README.md` (What it does, Screenshots) and the shortcuts list in the app |
| How the app is built: a section, a capability, a write path | `docs/ARCHITECTURE.md` (code map, safety model) |
| A write path, shell command, prompt that reads captured text, or anything sent to Todoist | `docs/SECURITY.md`, and a case in `tools/tests/guards.test.mjs` if it's a path or a command |
| A path, file format or note property Cairn reads or writes | `docs/VAULT-CONVENTIONS.md`, and the vault kit if it ships one |
| Something needed to install or connect Cairn | `docs/SETUP.md` |
| How we branch, review, release or take screenshots | this file, `docs/SYNCING.md`, the PR template |

Put screenshots in their own `docs:` commit (or with the docs that show them) so the feature
commit stays readable. The PR template's checklist asks for both.

## Automation

| Tool | What it does |
|---|---|
| **Evals** (`evals/file-now/`) | Not in CI (they need a model): run them by hand before and after a change to the filing skill or File now's prompt; CI only tests the scorer |
| **CI** (`.github/workflows/ci.yml`) | Personal-details check, ruff lint, the File now eval scorer's tests, vault-script smoke test, and the app smoke test (`smoke`: every view on the demo vault, see [SYNCING.md](SYNCING.md#smoke-test)) on every PR |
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

Every published build is synced through a `sync/` PR the same day. The personal wording in the
prompts (your name, your rules for the agent and File now, what goes to Todoist) is now in
Settings › Your wording ([SETUP.md](SETUP.md#your-wording)). Once the installed copy's wording has
moved there, the scrub step goes away and the repo becomes the source: changes are made on a branch
here first, and the app is deployed from the release tag as **one whole-page publish** of that
tag's `app/index.html`, byte-for-byte the same as the repo's:

```
branch ─► PR ─► rebase-merge ─► release PR ─► vX.Y.Z ─► publish cairn-vX.Y.Z.html as the installed app
```
