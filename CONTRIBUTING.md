# Contributing to Cairn

Thanks for wanting to help. Cairn is a small project with one maintainer, so please open an
issue to talk about a change before you put a lot of time into it.

## Licence and the CLA

Cairn is licensed under the [AGPL-3.0-only](LICENSE). The maintainer also offers a
separate commercial licence, so every contribution has to be usable under both.

Before your first pull request can be merged you need to accept the
[Contributor Licence Agreement](CLA.md). You keep the copyright in your work. The CLA lets
the maintainer distribute it under the AGPL and under a commercial licence. On your first pull
request the **CLA** check fails and names the sentence to sign with. Comment it on the pull request,
exactly, once: the signature is recorded and covers all your future pull requests. Then push a
commit (or ask the maintainer to re-run the check) and it passes.

## Making a change

The full workflow is in [docs/WORKFLOW.md](docs/WORKFLOW.md). In short:

1. Fork the repo and create a branch from `main` named by type, for example `fix/inbox-order`.
2. Make your change. In the same pull request, retake the screenshots if anything on screen
   changed (`tools/screenshots/`) and update the docs that describe what changed (the table in
   [docs/WORKFLOW.md](docs/WORKFLOW.md#keep-docs-and-screenshots-in-step) says which).
3. Every commit must be a clean [Conventional Commit](https://www.conventionalcommits.org/),
   such as `feat: add full-screen mode` or `fix(inbox): keep Needs you at the bottom`.
   Pull requests are rebase-merged, so each commit lands on `main` as written. Tidy your
   branch with `git rebase -i origin/main` and update it with `git rebase origin/main`
   rather than merging `main` into it.
4. Open a pull request using the template. CI checks every commit, the PR title, a lint,
   a smoke test of the vault scripts and a smoke test of every view of the app
   (`tools/smoke/smoke.py`, see [docs/SYNCING.md](docs/SYNCING.md#smoke-test)).

## Personal details

Never commit real vault content, personal names, paths or email addresses. The app build is
synced into the repo through a scrub step (see [docs/SYNCING.md](docs/SYNCING.md)), and CI
fails if anything personal gets through.
