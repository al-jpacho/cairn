# Changelog

All notable changes to Cairn. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and versions follow [Semantic Versioning](https://semver.org/). See [docs/WORKFLOW.md](docs/WORKFLOW.md).

## [Unreleased]

### Added
- Streak chip in the header showing your days in a row; it opens the full-screen cairn, and pops when
  today's first capture places a stone.
- The full-screen cairn grows out of the header logo when it opens and shrinks back into it when it closes.
- "See your cairn" link on the Stats streak tile.
- Branching, pull request and release workflow (`docs/WORKFLOW.md`), PR template, CI check
  for personal details, and a release action that attaches the app to each GitHub Release.

## [0.1.0] - 2026-12-01 (build 2 Dec 00:40)

First tracked version.

### Added
- Quick capture with a global shortcut, clipboard capture, mini mode and tabs.
- Line or note saving into `INBOX.md` and `inbox/`.
- Editor: slash commands, `[[` links, tables, lists, preview, images, dictation, dates, templates.
- File now: runs the vault's filing skill with Claude, with snapshots and undo.
- Inbox hub: Waiting, Needs you, Last run, Read and Watch, Audit, This week.
- Search, Ask my vault, and an Agent whose writes wait for approval.
- Knowledge graph (2D, 3D, clusters, bridges, tag map, timeline, paths) and Stats.
- Low-poly Cairn logo with chrome finishes, opening animation, neutral default accent.
- Docs, starter vault kit, sync script and screenshot tooling.

[Unreleased]: https://github.com/al-jpacho/cairn/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/al-jpacho/cairn/releases/tag/v0.1.0
