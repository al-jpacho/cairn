# Architecture

Cairn has two halves: a **desktop app** that captures and browses, and a **vault** whose
Markdown files, skill and scripts define how captures get filed. The app never hard-codes
filing rules; it reads them from the vault at run time. That split is what makes Cairn a layer
on top of Obsidian rather than a replacement for it.

```
 phone / web / chat ─┐                       ┌─ File now (⌘⇧F, unattended)
                     ▼                       ▼
 Cairn ──► INBOX.md, inbox/ ──► Claude + skills/skill-process-inbox.md ──► wiki/notes, wiki/mocs,
 (⌥⇧N)                              │                                      Read and Watch list,
                                    └─► scripts/build-index.py              Todoist, wiki/log.md
                                        scripts/normalize-tags.py
```

## 1. Runtime

`app/index.html` is one file: HTML, CSS and a single ES module, around 3,500 lines with no
dependencies besides two Google Fonts. It runs inside the Claude desktop app's artifact
runtime, installed as a Mac app. The page manifest asks for `full-access`, `shortcuts`,
`menu-bar` and `overlay` permissions.

Capabilities come from `claude.use(...)`:

| Capability | Used for |
|---|---|
| `desktop` | `fs` (read, write, readdir, mkdir, rename, exists, stat), `globalShortcut`, `tray`, `window` (always-on-top, all Spaces, mini mode), `Menu`, `app.dock.setIcon`, `shell.trashItem`, `childProcess.exec` (open `obsidian://` links, `pbpaste`, the vault scripts), `permissions`, `install` |
| `sample` | Claude completions with tool use: Ask mode, the agent, File now, chat compaction |
| `mcp` | Optional connector calls; today only Todoist (`find-projects`, `find-sections`, `find-labels`, `add-tasks`), all through one helper (`tdAdd`) that matches project names without their emoji and never guesses. With no project named, it files a task by the life map: the area's project (its title, then its aliases), the section named like its goal, and only labels that already exist (unknown ones are dropped, never created). The installed artifact declares these four Todoist tools in its `mcp` capability; a tool it doesn't declare can't be called |
| `dictation` | Voice capture |

Opened as a plain artifact (not installed), `desktop.fs` is missing, so the app shows an
"Install as app" banner and does nothing else.

The four capabilities are declared for the artifact itself, stored with it rather than in the
page's manifest, which lists only the desktop permissions. A capability or connector tool that
isn't declared resolves to nothing; [SETUP.md](SETUP.md#2-install-cairn-as-a-mac-app) has the
declaration Cairn expects.

State that isn't in the vault lives in `localStorage`: settings (`cfg`), open tabs, recent
captures and the agent chat with its rolling summary.

## 2. Code map

The module is split by `// ---------- section ----------` comments. In file order:

| Section | What it does |
|---|---|
| settings, theme | `DEF` defaults, accent colours, logo finish, light/dark |
| saving | Decides **line or note** (the tab's choice, else by length). Lines are appended to `INBOX.md` above `## Needs you`; notes become `inbox/<stamp>-<slug>.md` |
| note mode, slash commands, `[[` suggestions, keys, tables | The editor |
| related notes | Suggests up to three `[[links]]` while you write, from title words, tags and rarer shared body words (idf-weighted). No Claude call |
| images, voice, clipboard capture | Paste or drop to `wiki/assets`, dictation, `⌥⇧V` clipboard capture |
| tabs, open existing inbox items | Drafts that survive restarts; edit a waiting line or file in place, with a conflict check if it got filed meanwhile |
| plain-English dates, templates | `tomorrow 3pm` → `📅 YYYY-MM-DD`; `templates/*.md` become `/` commands |
| vault search, ask my vault | In-memory index of `wiki/`; Ask mode gives Claude `search_notes` and `read_note` only |
| mini mode, pin, window | Always-on-top and floating-everywhere window options |
| inbox hub | Waiting, Needs you (Do it hands an item to the agent; Answer; Dismiss), Next actions (see below), Last run (parsed from `wiki/log.md`), Read and Watch, Audit, This week |
| next actions | Collects open `- [ ]` and in-progress `- [/]` lines from `wiki/notes`, `wiki/mocs` and `backlog.md` (never `wiki/mirrors`, `archive`, `.raw` or code blocks) using the vault search index, and groups them by the **life map** (see [VAULT-CONVENTIONS.md](VAULT-CONVENTIONS.md#life-map-areas-goals-projects-and-tasks)): each note is walked up its `part_of` chain, else its hub, to the nearest goal, else area. Without those it groups by hub as before: the `wiki/meta/hubs.json` tag rules first, else a hub the note links to or that lists it (active hubs win ties), else Other; a `backlog.md` section goes under the area its heading names. Ready tasks come first, then blocked ones dimmed with what they wait on (`⛔` ids, a `paused` or `someday` goal, `depends_on`). `cairn: exclude` hides a branch. With no area notes yet, a card offers **Set up your life map**, which hands `skills/skill-life-map-setup.md` to the agent (every write needs Approve). Tick rewrites that one line to `- [x]` and, when the hub has a note in `wiki/mocs`, adds a dated `Done:` entry to its `## Log` (via `planLog`, below any intro text); Undo reverts both. To Todoist prefills the project from the task's area (clear it for the Inbox), offers the labels that exist in Todoist, calls `add-tasks` through `tdAdd` (with the goal's section when one matches), then marks the line `(moved to Todoist DATE)` |
| agent | Chat with read tools plus write tools that each wait for **Approve**; long chats are auto-compacted into a summary. `resolve_needs_you` takes a dealt-with item off Needs you |
| knowledge graph | Canvas 2D/3D graph of `[[links]]`: clusters by hub, bridges, tag map, timeline, path between two notes |
| life map | `⌘L`, its own mode. Builds on Next actions' model (`naMap`, `naCollect`, `naBlockers`), so `cairn: exclude` hides the same things. Areas are regions in title order; zooming into one shows its goals and projects as lanes (tree order, then `depends_on`) with tasks in columns by depth in the `⛔` and `depends_on` graph. Drawn as DOM, not a simulation: the same vault gives the same picture, every box is a focusable button (arrow keys move by position), and a container query stacks it for narrow windows. Colour is status; brightness is "last touched": the newest of a note's modified time (except hubs, which `build-index.py` rewrites), its mentions in `wiki/log.md` and in hub `## Log` entries, rolled up from tasks, notes and children. Lenses: Now, Path (a goal's open tasks, their `⛔` blockers in any area, and the goals it depends on), Neglected (areas and goals untouched for N days, default 7 for now: the life map is new, so a longer default would show nothing for weeks), This week. Views: Areas, Graph (a layered tree, left to right, with part_of and ⛔ arrows), Timeline (due dates), Board (tasks by state, plus `Done:` hub-log lines from the last week) and Outline. A Key panel (shown the first time) explains the encodings. Writes, each with Undo through `undoChange` and a `wiki/log.md` line under `## DATE · life map`: tick and drop (`- [-]`, `naDrop`) through `naSetLine`, `status` and `due` (`lmSetProp`), a task line (`lmPlanTask`), a new goal or project note (`lmNewNote`). `status: dropped` hides a node and everything under it unless Dropped is ticked; Next actions hides tasks under done or dropped goals and projects |
| stats | Headline numbers, a year of activity, vault health |
| file now (+ animation) | See below |
| audit | Lists links and tags Claude added, and the `part_of` and task links File now suggested, with per-item undo |
| boot | Opening animation, then `claude.use("desktop")`, window options, menu, permissions, global shortcut |

## 3. Filing ("File now")

1. Reads `skills/skill-process-inbox.md` from the vault. If it's missing, filing is unavailable.
2. Lists what's waiting (`INBOX.md` lines and `inbox/` files) and stops if nothing is.
3. Calls Claude through `sample` with the skill as the prompt, in **unattended mode** (no
   questions; unclear items go under `## Needs you`), and these tools:

   | Tool | Guard rails |
   |---|---|
   | `read_file`, `list_dir`, `search_notes` | Paths must be inside the vault; no `..` or absolute paths |
   | `write_file` | `.md` only; never in `wiki/mirrors`, `archive`, `.obsidian`, `skills`, `templates`, `scripts` |
   | `move_to_raw` | Only from `inbox/` to `.raw/`; never overwrites; nothing is ever deleted |
   | `run_script` | Only `build-index` or `normalize-tags` |
   | `add_todoist_task` | Only when the Todoist connector is available; a project that doesn't match goes to the Inbox, and the result says so. `part_of` (a goal or area) files it by the life map instead; `labels` only from those that exist |

4. Before the first write to any file, its content is snapshotted (or it's marked as created),
   so **Undo** restores every file, moves created ones to the Trash and moves archived files back, while
   keeping anything captured after the run. Todoist tasks can't be undone from the app.
5. After a successful run, if the vault has `scripts/run-lint.py`, Cairn runs it itself (no AI,
   so a clean vault costs nothing). Problems become one `· cairn · Health check:` line under
   `## Needs you`, never a second one, and Undo takes it away with the run.
6. **Life map.** The prompt lists the vault's areas, goals and projects (none under `cairn: exclude`).
   The filer may set `part_of` on a note it creates, and link tasks with `🆔`/`⛔` where a capture
   clearly says one waits on another. Each is logged in `wiki/log.md` (`- part_of: …`,
   `- task link: …`) and can be undone from the Audit tab.
7. **Checklists.** With Todoist connected, after a successful run Cairn collects the `- [ ]`
   lines the run added to `wiki/notes` and `wiki/mocs` (a line-by-line diff against the
   snapshots; code blocks skipped). One more Claude call sees only those numbered lines (each with the goal and area its note sits under), the
   Todoist project and label names and the skill, and has two tools: `send_to_todoist` (project, date,
   priority, labels per line) and `keep_in_note` (with a reason). Code adds each sent task with a link
   back to its note, uses a line's `📅` date, and ticks the line `(moved to Todoist DATE)`. A line
   sent without a project goes to its area's project and its goal's section.
   The filing call is told to leave checklists alone, so nothing is sent twice. Lines with `🆔`
   or `⛔` stay in their note, since they're part of a chain of tasks. Claude decides;
   code finds, sends and marks.
8. Nothing runs on a schedule: the inbox is filed only when you press File now, so an inbox
   with items in it always means "not filed yet", never "a run failed". Asking Claude in chat
   to "process my inbox" follows the same skill.

## 4. Vault scripts

Both are deterministic and spend no AI tokens.

- `build-index.py` rebuilds `wiki/index.md` (every note with its one-line summary, which is what
  Claude reads first) and the auto-generated section of each hub and MOC. Hub membership comes
  from tags, configured in `wiki/meta/hubs.json`.
- `normalize-tags.py` maps tags onto the controlled vocabulary in `wiki/meta/tags.md`, drops
  generic ones, keeps the old list as `legacy_tags:` and reports unknown tags.

## 5. Safety model

- Captures only ever **append**. `INBOX.md` is re-read right before every write so a phone
  capture that landed meanwhile isn't lost.
- Next actions and the life map are the only places the app edits notes without the agent. Ticking
  or dropping a task re-reads the file, changes only that exact task line (and fails if the line
  changed), and a tick adds one entry to the hub's `## Log`. The life map can also change one
  frontmatter property (`status`, `due`, plus `updated`), add one task line, or create a goal or
  project note, each logged in `wiki/log.md`. All of them write only `.md` outside the read-only
  folders and offer Undo.
- Claude's writes are confined to Markdown in allowed folders, snapshotted, logged in
  `wiki/log.md` with a reason, and undoable.
- The agent asks for approval on every write. Ask mode is read-only.
- Shell access is limited to fixed commands (`open` for `obsidian://` and `https://` links,
  `pbpaste`, `lsappinfo`, the two vault scripts, and `scripts/run-lint.py` when the vault has one).
