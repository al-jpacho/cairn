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
- One logical change per commit; the PR is squash-merged, so the PR title becomes the
  commit on `main` and must follow the same style.

## Pull requests

1. Push the branch and open a PR into `main` using the template.
2. CI must pass: the personal-details check on `app/index.html` and a syntax check of the
   vault scripts.
3. Add a line under `## [Unreleased]` in `CHANGELOG.md` for anything a user would notice.
4. If the UI changed, retake screenshots (`tools/screenshots/`) in the same PR.
5. The owner reviews and **squash-merges**.

## Versions

Cairn uses [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`.

- **PATCH** (`0.1.1`): fixes and polish, no new behaviour.
- **MINOR** (`0.2.0`): new features or new vault conventions that stay compatible with
  existing vaults.
- **MAJOR** (`1.0.0`): a change that needs existing vaults or settings to be migrated. `1.0.0`
  is reserved for the first public release.

The app's own build stamp (for example `version 2 Dec 00:40` in Settings) is recorded next to
each release in the changelog, so a running copy can always be traced to a tag.

## Releasing

1. Make sure everything for the release is merged into `main`.
2. Open a `chore/release-vX.Y.Z` PR that moves the `## [Unreleased]` entries in
   `CHANGELOG.md` under `## [X.Y.Z] - YYYY-MM-DD (build <stamp>)`. Merge it.
3. Tag `main`: `git tag vX.Y.Z && git push origin vX.Y.Z`.
4. The release workflow creates a GitHub Release with that changelog section and
   `cairn-vX.Y.Z.html` (the app) attached.
5. **Deploy:** publish the same build as the installed Cairn app, so the app people run
   matches the tag.

## How app changes flow today

The live app is still developed as a single working file outside this repo and scrubbed of
personal details on the way in, so a release currently looks like this:

```
working file ──publish──► installed app (live)
     │
     └─ sync/<stamp> branch ─► tools/sync_app.py ─► PR ─► squash-merge ─► tag vX.Y.Z ─► GitHub Release
```

Every published build is synced through a `sync/` PR the same day. Once the personal values
listed in [RELEASE-CHECKLIST.md](RELEASE-CHECKLIST.md) become settings, the scrub step goes
away and the repo becomes the source: changes are made on a branch here first, and the app is
deployed from the release tag.
