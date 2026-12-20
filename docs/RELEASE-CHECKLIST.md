# Release checklist

What stands between this private repo and an open-source release.

## Personal details

The working build is scrubbed by `tools/sync_app.py` on every sync, using a private scrub
file kept out of the repo. The script
refuses to write if a blocked term survives. Your wording was the last personal content; once it
is in Settings the scrub has nothing left to remove, and the release is one publish with no scrub
step (WORKFLOW, SETUP). The unticked items below are the same in everyone's copy, so they
don't block that; they should still become real settings:

- [x] **Owner name and personal rules** in the agent, Ask and File now prompts, the approve/skip
      messages and the Todoist tool descriptions: Settings › Your wording
      ([SETUP.md](SETUP.md#your-wording)), "the user" by default.
- [ ] **Hubs and filing tags.** `/project`, `/job`, `/learn`, `/health`, `/home` and the
      example hubs are baked into the slash menu, help text and agent tool descriptions.
      Read them from `wiki/meta/hubs.json` instead.
- [x] **Daily run time.** Gone: filing is on demand from File now, so the app names no run
      time.
- [ ] **Vault layout.** `wiki/notes`, `wiki/mocs`, `wiki/log.md`, `wiki/meta/tags.md`,
      `INBOX.md` + `## Needs you`, `inbox/`, `.raw/`, the Read and Watch List path and the
      off-limits folders are string literals. Centralise them in one config object.
- [ ] **Todoist.** Optional already, but the routing assumes it. Make the task target pluggable
      (Todoist, `backlog.md`, Obsidian Tasks).
- [x] **Screenshots** are taken against a demo vault (`tools/screenshots/`). Retake them
      after UI changes.

## Product

- [x] Licence: AGPL-3.0-only (see [LICENSE](../LICENSE)), with a [CLA](../CLA.md) for outside contributions.
- [ ] Decide the distribution story: today Cairn needs the Claude desktop app's artifact
      runtime. Alternatives are an Obsidian community plugin, or a standalone Electron/Tauri
      shell with an API key.
- [ ] Ship a demo vault (`examples/demo-vault/`) for screenshots and first runs.
- [ ] Windows and Linux: replace `open`, `pbpaste` and `lsappinfo`.
- [ ] Split `app/index.html` into modules with a tiny build step once it stops being
      convenient as a single file.
- [ ] CONTRIBUTING.md and an issue template.
- [x] Repo is public.
