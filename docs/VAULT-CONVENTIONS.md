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
| `wiki/log.md` | Dated headings; each processed raw line `→` where it went and why; `- link: [[A]] → [[B]] (relationship)`; `- part_of: [[Note]] → [[Goal]] (why)`; `- task link: [[A]] ⛔ id → [[B]] 🆔 id (why)`. Needs you items done or dismissed from Cairn go under `## YYYY-MM-DD · needs you` as `- needs you · done: … ↳ outcome` or `- needs you · dismissed: …`. Changes made from the Life map go under `## YYYY-MM-DD · life map` (`- dropped: [[Note]] active → dropped`, `- status: …`, `- due: …`, `- added task to [[Note]]: …`, `- created: [[Note]] (goal, part of [[Area]])`) | Filer, Cairn |
| `wiki/hot.md` | Recent Changes summary | Filer |
| `wiki/meta/tags.md` | Vocabulary table, "Dropped as too generic", "Added by Claude" table | You, filer |
| `wiki/meta/todoist-sync.json` | JSON: `cursor` (when Todoist was last read) and `seen` (Todoist task and recurring-occurrence ids already logged, with their day; kept 60 days). Delete it to start over: the last 14 days are read again | Cairn (File now) |
| `wiki/meta/hubs.json` | Hub name → tag prefixes, active flag. Optional: without it Cairn groups by links. If your index script has its own rules, copy them here exactly | You |
| `wiki/notes/Read and Watch List.md` | `- YYYY-MM-DD · [Title](url) · tag · why` | Filer; Cairn marks items done |
| `wiki/assets/` | Pasted and dropped images, saved as `capture-<stamp>.<ext>` and embedded as `![[name]]`. Cairn shows an embed (`![[name.png]]`, `![[name.png\|300]]`, `![[folder/name.png]]`, `![alt](path.png)`) by looking for a path from the vault root, then `wiki/assets/<name>`, then the one image in the vault with that name, as Obsidian does. Write a few words beside each image: they are what files and finds it, and the filer keeps an embed with its words | Cairn |
| `templates/*.md` | Offered as `/` commands | You |
| `skills/skill-process-inbox.md` | The filing rules | You |
| `skills/skill-life-map-setup.md` (optional) | How the agent sets up areas and goals when you press **Set up your life map** in Next actions | You |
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

## Life map: areas, goals, projects and tasks

The life map is the vault's notes seen as a graph of what you're working towards. It uses the
levels of GTD's "horizons of focus", stored as ordinary note properties so Obsidian's graph,
backlinks and Bases read them too. Cairn's Next actions groups tasks by it, and the Life map (`⌘L`) draws it.

| Level | What it is | Where it lives | `type` |
|---|---|---|---|
| **Area** | A part of life you keep up, never "done" (Health, Finance) | `wiki/notes/<Area>.md` | `area` |
| **Goal** | A finite outcome you can finish (Pass the exam, Run a 10k) | `wiki/notes/<Goal>.md` | `goal` |
| **Project** | A body of work towards a goal or area | Hubs in `wiki/mocs/` (they keep `type: meta`), or a note with `type: project` | `project` |
| **Task** | One next action | A `- [ ]` line in any note, or `backlog.md` | |

Knowledge notes (concepts, sources) attach to any level with an ordinary link or `part_of`.
Use goals only where there is a real finish line; a project or task can sit straight under an area.

### Properties

```yaml
type: goal                        # area | goal | project
part_of: "[[Health & Fitness]]"   # one link, the next level up
depends_on: ["[[Other goal]]"]    # goals and projects: can't really start until these are done
status: active                    # goals and projects: active | paused | done | someday | dropped. Areas: active
due: 2027-03-01                   # optional, YYYY-MM-DD
aliases: ["Home & Admin"]         # optional; also matches backlog.md section headings
cairn: exclude                    # optional; see below
```

Links in properties are quoted `"[[…]]"` so Obsidian treats them as links (graph, backlinks,
rename-safe). Area and goal notes also need the usual `title`, `summary`, `created`, `updated`
and `tags` (an empty list is fine) so the vault's lint and index stay happy.

### Edges

| Edge | Stored as | Meaning |
|---|---|---|
| part of | `part_of` | This sits under that (task → note → project → goal → area). A note without `part_of` falls back to its hub |
| depends on | `depends_on` (goals, projects), `⛔` (tasks) | This waits until that is done |
| supports | an ordinary `[[link]]` or `related:` from a knowledge note | Background for the work, not part of it |
| happened | a `## Log` entry on a hub, area, goal or project, including `Done:` lines from Next actions and Todoist, and weekly `- 2026-W51: Workout 3` lines for recurring Todoist tasks | What got done, and when |

### Tasks

Task syntax follows the [Obsidian Tasks plugin](https://publish.obsidian.md/tasks/) (dependencies
need version 6.1 or later), so installing the plugin later shows the same states and links.
Cairn reads it itself, so the plugin is optional.

| Line | State |
|---|---|
| `- [ ] Book flights 🆔 flights` | Open. `🆔` gives it an id other tasks can wait on |
| `- [ ] Pack ⛔ flights` | Open, **blocked** while the task with id `flights` is open or in progress |
| `- [ ] Pack ⛔ flights,visa` | Waits on both |
| `- [/] Draft the plan` | In progress |
| `- [x] Done` / `- [-] Dropped` | Done / cancelled (dropped): never blocks anything, and leaves Next actions and the Life map |
| `- [ ] Book flights (in Todoist 2026-12-10)` | Sent to Todoist on that day and still open there: shown as **in Todoist**, not as work to do here |
| `- [x] Book flights (in Todoist 2026-12-10) ✅ 2026-12-12` | Completed in Todoist; File now ticked it (`✅` is the Tasks plugin's done date) |

Ids are letters, digits, `_` and `-`, unique across the vault. A `⛔` that names no known task
doesn't block. `[/]` and `[-]` are custom statuses in the Tasks plugin: if you install it,
check they are in its status list.

### What Cairn does with it

**Next actions** walks each task up its `part_of` chain (the note, then its `part_of` or hub, and
so on) and groups it under the nearest goal, else the nearest area, else the hub as before. A
`backlog.md` section whose heading matches an area's title or alias (emoji ignored) goes under
that area. In each group: tasks you can do now first (in progress marked), then blocked ones
dimmed with what they wait on. A task under a goal or project that is `paused` or `someday`, or
that `depends_on` something not `done`, counts as blocked too. A goal or project that is `done` or
`dropped` takes its leftover tasks with it: they leave Next actions (the header counts them).
Use `dropped` for something that no longer matters, such as a job application whose closing date
has passed; the note stays in the vault.

**Todoist.** When a task goes to Todoist (To Todoist in Next actions, or File now) and no project
is named, Cairn uses the life map: the Todoist project named like the task's area (its title,
then each alias, emoji and punctuation ignored; no match means the Inbox, and Cairn says so),
and inside it the section named like the task's goal. A section matches when all its words are
in the goal's title (`&` reads as "and"), and only if just one does: `🎯 Kafka certification`
matches the goal *Pass the Kafka certification*. Labels are only ever ones that already
exist in Todoist. The line stays open in the note, marked `(in Todoist DATE)`.

**Back from Todoist.** Each File now reads what you completed in Todoist since the last one and
writes it here, by the same name matching: a task from a note is ticked in it (`✅ DATE`) and
logged on its hub, else its goal, else its area; a task made in Todoist under a `🎯` section is
logged in that goal's `## Log`, else in its project's area; a recurring task adds to its area's
line for the week (`- 2026-W51: Workout 3 · Reading 2`). Entries are dated with the day it was
completed. What matches no area is listed in File now's report and not written anywhere, and
nothing under `cairn: exclude` is written to.

**Life map** (`⌘L`) draws the same model: areas as regions, then each area's goals and projects as
lanes with their tasks left to right in the order they can happen. Status sets the colour; how
recently anything under a node was touched (a note's modified time, `wiki/log.md` and `## Log`
mentions) sets the brightness, so a neglected area fades. It can also show the map as a graph, a
timeline of due dates, a board by state or an outline. From its side panel you can tick or drop a
task (`- [x]` / `- [-]`), set a goal's or project's `status` or `due` (and `updated`), add a task (under
the note's `## Next actions`, or a hub's `## Current focus`, else after its last task), and create a
goal or project note with `type`, `status: active` and `part_of` filled in. Each change can be
undone and is logged in `wiki/log.md` under `## YYYY-MM-DD · life map`.

### Setting it up

You can write area and goal notes by hand. Or, while the vault has no area notes, Next actions
offers **Set up your life map**: the agent follows `skills/skill-life-map-setup.md` (in the
vault kit). It asks which parts of life you keep up, what has a finish line, and which hubs are
tracked elsewhere, then drafts the notes and `part_of` lines and writes each one only when you
approve it. Running it again only adds.

### Keeping things out: `cairn: exclude`

Some notes belong in the vault as reference but aren't yours to act on, such as a team project run
in another tool. Put `cairn: exclude` on that hub, area or note. Its tasks, and those of every note
whose `part_of` chain or hub leads to it, are left out of Next actions (the header says how many).
The notes stay searchable and in the graph.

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
