# Release checklist

What stands between this private repo and an open-source release.

## Personal details

The working build is scrubbed by `tools/sync_app.py` on every sync (owner's name in prompts,
default vault path, personal project names, personal Todoist and the team board rules). The script
refuses to write if a blocked term survives. These should become real settings so the
scrubbing can go away:

- [ ] **Owner name** in the agent, Ask and File now prompts and the approve/skip messages
      (currently replaced with "the user").
- [ ] **Hubs and filing tags.** `/project`, `/job`, `/learn`, `/health`, `/home` and the
      example hubs are baked into the slash menu, help text and agent tool descriptions.
      Read them from `wiki/meta/hubs.json` instead.
- [ ] **Daily run time.** "8:30am" appears in the help, tooltips and the File now prompt.
      Make it a setting, or say "the daily run".
- [ ] **Vault layout.** `wiki/notes`, `wiki/mocs`, `wiki/log.md`, `wiki/meta/tags.md`,
      `INBOX.md` + `## Needs you`, `inbox/`, `.raw/`, the Read and Watch List path and the
      off-limits folders are string literals. Centralise them in one config object.
- [ ] **Todoist.** Optional already, but the routing assumes it. Make the task target pluggable
      (Todoist, `backlog.md`, Obsidian Tasks).
- [ ] **Screenshots.** Older previews show the owner's name and real note titles. Retake all
      screenshots against a demo vault before publishing.

## Product

- [ ] Choose a licence (MIT or Apache-2.0 are the usual picks for an Obsidian tool).
- [ ] Decide the distribution story: today Cairn needs the Claude desktop app's artifact
      runtime. Alternatives are an Obsidian community plugin, or a standalone Electron/Tauri
      shell with an API key.
- [ ] Ship a demo vault (`examples/demo-vault/`) for screenshots and first runs.
- [ ] Windows and Linux: replace `open`, `pbpaste` and `lsappinfo`.
- [ ] Split `app/index.html` into modules with a tiny build step once it stops being
      convenient as a single file.
- [ ] CONTRIBUTING.md and an issue template.
- [ ] Turn the repo public in GitHub settings.
