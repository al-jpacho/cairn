# Vault conventions

Cairn reads and writes these paths, relative to the vault root. Changing any of them means
changing the app, the skill and the scripts together (see the release checklist).

| Path | Format | Written by |
|---|---|---|
| `INBOX.md` | Header, then capture lines `- YYYY-MM-DD HH:mm · source · text`, then `## Needs you` | Cairn appends above `## Needs you`; the filer removes processed lines |
| `inbox/<YYYY-MM-DD-HHmm>-<slug>.md` | One long capture per file | Cairn |
| `.raw/` | Processed `inbox/` files, untouched | Filer (`move_to_raw`) |
| `wiki/notes/<Title>.md` | One idea per note, frontmatter below | Filer, agent, you |
| `wiki/mocs/<Hub>.md` | Hub or Map of Content; active hubs have `## Current focus` and `## Log` (newest first, `- YYYY-MM-DD: text`) | `build-index.py` (auto section), filer (log) |
| `wiki/index.md` | Every note with its summary | `build-index.py` |
| `wiki/log.md` | Dated headings; each processed raw line `→` where it went and why; `- link: [[A]] → [[B]] (relationship)`. Needs you items done or dismissed from Cairn go under `## YYYY-MM-DD · needs you` as `- needs you · done: … ↳ outcome` or `- needs you · dismissed: …` | Filer, Cairn |
| `wiki/hot.md` | Recent Changes summary | Filer |
| `wiki/meta/tags.md` | Vocabulary table, "Dropped as too generic", "Added by Claude" table | You, filer |
| `wiki/meta/hubs.json` | Hub name → tag prefixes, active flag | You |
| `wiki/notes/Read and Watch List.md` | `- YYYY-MM-DD · [Title](url) · tag · why` | Filer; Cairn marks items done |
| `wiki/assets/` | Pasted and dropped images | Cairn |
| `templates/*.md` | Offered as `/` commands | You |
| `skills/skill-process-inbox.md` | The filing rules | You |
| `scripts/run-lint.py` (optional) | Health check: prints JSON with `problems_in_notes_or_mocs` (lists keyed by kind, such as `dead_links`). File now runs it after a successful run and adds one `· cairn · Health check:` line under `## Needs you` when there are problems | You |

Off limits to Claude's writes: `wiki/mirrors/`, `archive/`, `.obsidian/`, `skills/`,
`templates/`, `scripts/`.

## Note frontmatter

```yaml
type: concept          # or source (course, video, article) or entity (person, org)
title: "Title"
summary: "One line, written for future-you searching"
created: YYYY-MM-DD
updated: YYYY-MM-DD
status: seed           # seed → developing → mature → evergreen
tags: [python/data-types, project/project-x]   # from wiki/meta/tags.md only
source: course/some-course                      # optional
related: ["[[Other note]]"]
```

## Filing tags and hints

| In a capture | Goes to |
|---|---|
| `/task`, "remind me Friday …", `📅 YYYY-MM-DD` | Todoist (dated) or `backlog.md` |
| A `- [ ]` checklist in a longer capture | Stays in its note; after File now, each line is offered to Todoist |
| `/idea` | New note, `status: seed` |
| `/project`, "for Project X: …" | That hub's `## Log` |
| `/learn`, `/til` | Learning hub log or a new note |
| `/watch`, a bare link | Read and Watch list |
| `/content` | `wiki/notes/Content Ideas.md` |
| "add to my Kafka note: …" | That note, created if missing |
| "new note: …" | Always a new note |
| unclear | `## Needs you` with a question |
