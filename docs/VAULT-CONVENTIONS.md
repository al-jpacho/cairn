# Vault conventions

Cairn reads and writes these paths, relative to the vault root. Changing any of them means
changing the app, the skill and the scripts together (see the release checklist).

| Path | Format | Written by |
|---|---|---|
| `INBOX.md` | Header, then capture lines `- YYYY-MM-DD HH:mm · source · text`, then `## Needs you` | Cairn appends above `## Needs you`; the filer removes processed lines |
| `inbox/<YYYY-MM-DD-HHmm>-<slug>.md` | One long capture per file | Cairn |
| `inbox/*.jpg`, `*.jpeg`, `*.png`, `*.heic`, `*.heif` | Photos dropped in (share sheet, AirDrop, a synced folder). The Waiting tab asks for their words; then the photo moves to `wiki/assets` and `INBOX.md` gets `- YYYY-MM-DD HH:mm · photo · words ![[name]]`, so it's filed with its words. The name in `wiki/assets` is the photo's own, cleaned: `[ ] | # ^ \` become `-`, white space and control characters one space, invisible format characters and leading dots go, the extension is lower case, and `-2`, `-3`… is added if the name is taken. File now leaves image files in `inbox/` alone (the vault kit's skill says so, and its read and move tools refuse them) | You (photos), Cairn (the move and the line) |
| `.raw/` | Processed `inbox/` files, untouched | Filer (`move_to_raw`) |
| `wiki/notes/<Title>.md` | One idea per note, frontmatter below | Filer, agent, you |
| `wiki/mocs/<Hub>.md` | Hub or Map of Content; active hubs have `## Current focus` and `## Log` (newest first, `- YYYY-MM-DD: text`) | `build-index.py` (auto section), filer (log) |
| `wiki/index.md` | Every note with its summary | `build-index.py` |
| `wiki/log.md` | Dated headings; each processed raw line `→` where it went and why; `- link: [[A]] → [[B]] (relationship)`; `- part_of: [[Note]] → [[Goal]] (why)`; `- task link: [[A]] ⛔ id → [[B]] 🆔 id (why)`. Needs you items done or dismissed from Cairn go under `## YYYY-MM-DD · needs you` as `- needs you · done: … ↳ outcome` or `- needs you · dismissed: …`. Changes made from the Life map go under `## YYYY-MM-DD · life map` (`- dropped: [[Note]] active → dropped`, `- status: …`, `- due: …`, `- added task to [[Note]]: …`, `- created: [[Note]] (goal, part of [[Area]])`); Today's chart adds `- harada chart: [[Note]] (Plan)` or `- created: [[Note]] (goal, Harada chart, part of [[Area]]) (Plan)` there when it starts a chart. Links added from the Audit tab's orphan list go under `## YYYY-MM-DD · orphans` as `- orphan link: [[From]] → [[Orphan]] (Related)` | Filer, Cairn |
| `wiki/hot.md` | Recent Changes summary | Filer |
| `wiki/meta/tags.md` | Vocabulary table, "Dropped as too generic", "Added by Claude" table | You, filer |
| `wiki/meta/todoist-sync.json` | JSON: `cursor` (when Todoist was last read), `seen` (Todoist task and recurring-occurrence ids already logged, with their day; kept 60 days) and `quiet` (completions Cairn couldn't place and has already reported, keyed by project and task text, both normalised: `text`, `where`, `first` and `last` day, `n` times seen; kept 60 days after the last one). Delete it to start over: the last 14 days are read again, and every unmatched completion is listed again | Cairn (File now) |
| `wiki/meta/todoist-routines.json` | JSON: `routines`, the recurring Todoist tasks Cairn made for Harada chart routines, by task id: `note`, `text`, `every`, `added`, `gone` once the routine left the chart, and `adopted` for a link Cairn found on a line but didn't make (followed for ticks; Cairn never renames that task or changes its recurrence). Not undone by File now's Undo (the tasks stay in Todoist). Delete it and the routines whose lines still link to a task are followed again, as `adopted`; lines without a link get a new task | Cairn (File now) |
| `wiki/meta/hubs.json` | Hub name → tag prefixes, active flag. Optional: without it Cairn groups by links. If your index script has its own rules, copy them here exactly | You |
| `wiki/notes/Read and Watch List.md` | `- YYYY-MM-DD · [Title](url) · tag · why` | Filer; Cairn marks items done |
| `wiki/assets/` | Pasted and dropped images, saved as `capture-<stamp>.<ext>` and embedded as `![[name]]`. Cairn shows an embed (`![[name.png]]`, `![[name.png\|300]]`, `![[folder/name.png]]`, `![alt](path.png)`) by looking for a path from the vault root, then `wiki/assets/<name>`, then the one image in the vault with that name, as Obsidian does. Write a few words beside each image: they are what files and finds it, and the filer keeps an embed with its words | Cairn |
| `templates/*.md` | Offered as `/` commands | You |
| `templates/daily-note.md` (optional) | The daily note: frontmatter, then `## Energy check`, `## Top 3 today`, `## Next 3`, `## Also today`, `## Notes & captures`, `## Startup thoughts`, `## Workout`, `## End of day`. `{{date}}` (and `{{title}}`) become the day's date | You |
| `daily/YYYY-Www.md` | The weekly review (`2026-W48.md`, ISO week), written once from the weekly review card's **Write the weekly review** on Today. The week is this one (Monday to today) from Thursday on, else last week (Monday to Sunday). Frontmatter `type: weekly`, `week`, `created`; then `## Stale projects`, `## Neglected areas`, `## Routines` (each routine's ticks out of its days, weekdays or weeks, as Today counts them), `## Wins`, `## Carried over`, `## Needs you`, `## Due soon` (one list item each) and an empty `## Focus next week`. If `templates/` has a weekly template (`weekly.md`, `weekly-review.md`, `Weekly note.md`…), it comes first, with `{{week}}` filled with the week and `{{date}}` and `{{title}}` with today. Never overwritten | Cairn (weekly review), you |
| `daily/YYYY-MM-DD.md` | One note per day, made from `templates/daily-note.md` (or the same sections, without one) the first time Today's check-in, or File now ticking a routine done in Todoist, writes to it. Cairn writes only its own lines, listed under [Daily notes](#daily-notes-todays-check-in) | You, Cairn (Today's check-in, File now) |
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
| `- [ ] Practise out loud 🔁 every weekday` | A **routine** (the Tasks plugin's recurrence: `every day`, `every weekday`, `every week`, …). It never finishes, so Next actions, the Life map and File now's checklist hand-off leave it out; Today's chart and check sheet show it, and one on an active Harada chart gets its own recurring Todoist task |
| `- [x] Done` / `- [-] Dropped` | Done / cancelled (dropped): never blocks anything, and leaves Next actions and the Life map |
| `- [ ] Book flights (in Todoist 2026-12-10)` | Sent to Todoist on that day and still open there: shown as **in Todoist**, not as work to do here |
| `- [x] Book flights (in Todoist 2026-12-10) ✅ 2026-12-12` | Completed in Todoist; File now ticked it (`✅` is the Tasks plugin's done date) |
| `- [ ] Write down one win (in [Todoist](https://app.todoist.com/app/task/ID) 2026-12-10) 🔁 every day` | A routine on a Harada chart, kept in step with its recurring Todoist task (the link). The mark goes before the `🔁`, so the recurrence stays at the end of the line where the Tasks plugin reads it. See [Routines in Todoist](#routines-in-todoist) |

Ids are letters, digits, `_` and `-`, unique across the vault. A `⛔` that names no known task
doesn't block. `[/]` and `[-]` are custom statuses in the Tasks plugin: if you install it,
check they are in its status list.

### What Cairn does with it

**Next actions** walks each task up its `part_of` chain (the note, then its `part_of` or hub, and
so on) and groups it under the nearest goal, else the nearest area, else the hub as before. A
`backlog.md` section whose heading matches an area's title or alias (emoji ignored) goes under that
area. A task with an Obsidian Tasks due date (`📅 YYYY-MM-DD`) that is past, today or in the next 7
days is listed first instead, under **Overdue**, **Today** or **This week**, sorted by date (tasks
sent to Todoist stay in their goal's group). In the other groups: tasks you can do now first (in
progress marked), then blocked ones dimmed with what they wait on. A task under a goal or project
that is `paused` or `someday`, or that `depends_on` something not `done`, counts as blocked too. A
goal or project that is `done` or `dropped` takes its leftover tasks with it: they leave Next
actions (the header counts them). Use `dropped` for something that no longer matters, such as a job
application whose closing date has passed; the note stays in the vault.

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
line for the week (`- 2026-W51: Workout 3 · Reading 2`), except a Harada chart's routine, which
ticks the day in your daily note instead. Entries are dated with the day it was completed, in your
Todoist account's time zone. What matches no area is listed in File now's report and not written anywhere, and
nothing under `cairn: exclude` is written to.

**Life map** (`⌘L`) draws the same model: areas as regions, then each area's goals and projects as
lanes with their tasks left to right in the order they can happen. Status sets the colour; how
recently anything under a node was touched (a note's modified time, `wiki/log.md` and `## Log`
mentions) sets how strong its colour bar is (an area's name has one too), so a neglected area fades. It can also show the map as a graph, a
timeline of due dates, a board by state or an outline. From its side panel you can tick or drop a
task (`- [x]` / `- [-]`), change a task's words or its due date (written as the Obsidian Tasks
`📅 YYYY-MM-DD` mark, or taken off; its `🆔`, `⛔`, `🔁`, `(in Todoist …)` and other marks stay as they
are, and Next actions' **Edit** does the same), move a task on the Board between Ready (`- [ ]`), In progress
(`- [/]`), Done (`- [x]`, logged on its hub as a tick is) and Drop (`- [-]`), set a goal's or project's `status` or `due` (and `updated`), add a task (under
the note's `## Next actions`, or a hub's `## Current focus`, else after its last task), and create a
goal or project note with `type`, `status: active` and `part_of` filled in. The Board's **+ Add task** adds a
task the same way, to the goal or project you pick, as `- [/]` when added under In progress. Each change can be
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

## Harada charts (Plan)

A Harada chart plans one long-term goal with the Harada method's *Open Window 64* chart: the goal in the middle, 8 pillars around it (the skills, habits and parts of life the
goal needs), and 8 actions under each pillar, some of them daily routines. A chart is one ordinary
goal note in `wiki/notes`, so the life map, Next actions, search and Obsidian read it like any
other.

The charts have a view of their own, **Plan** (`⌥8`, or Plan in the top bar). It opens on an
overview of every **active** chart, one card each: the goal, its pillars where they sit on the
chart (with each pillar's actions done), the one-off actions done of all, and its routines with
how many are ticked today. A chart is active when its goal's `status` is `active` or empty, as on
the Life map; **Show finished** adds the ones that are `done`, `dropped`, `paused` or `someday`.
The chart you opened last has the focus (Cairn remembers it in the app, not in the vault), so `↵`
opens it, and the arrows move between cards. A click or `↵` opens one chart full size; `esc` or
**← All charts** goes back. Today reads every active chart too: Top 3, Next 3 and Also today pick from their open
actions, and the check sheet lists their routines (see Daily notes below).

```markdown
---
type: goal
harada: true                      # makes it a chart: Plan shows it, and Today while status is active
title: "Speak at a data conference"
status: active
part_of: "[[Career]]"             # optional, as for any goal
due: 2027-10-01                   # optional; "Finish by" in the form
created: 2026-11-20
updated: 2026-11-30
tags: []
---
# Speak at a data conference

## Why

- For me, tangible: A talk on my CV
- For me, intangible: Proof I can explain hard things calmly
- For others, tangible: A recorded talk the team can share
- For others, intangible: Show newer engineers that people like them speak too

## Past attempts

- What helped: Practising out loud with a friend
- What got in the way: Waiting for a perfect topic

## Milestones

- 2027-01-31: Abstract written and reviewed
- 2027-04-30: Talk given at a local meetup

## Pillar: Speaking practice

- [x] Record a five-minute talk on my phone
- [ ] Practise out loud for ten minutes 🔁 every weekday
- [ ] Speak at the team demo day

## Pillar: [[Pass the Kafka certification]]

- [/] Finish the Kafka practice tests
```

| Part | Format | Notes |
|---|---|---|
| The goal form | `## Why` with the four lines `- For me, tangible:`, `- For me, intangible:`, `- For others, tangible:`, `- For others, intangible:`; `## Past attempts` with `- What helped:` and `- What got in the way:`; `## Milestones` with `- YYYY-MM-DD: text` lines | The labels are matched exactly (case aside). A blank answer is the label with nothing after the colon |
| Pillars | Up to 8 `## Pillar: <name>` headings, in the order they appear | A name can be a link, `## Pillar: [[Note]]`, to a goal or project you already have: Fill blanks reads that note too |
| Actions | Up to 8 Obsidian Tasks lines (`- [ ]`, `- [/]`, `- [x]`, `- [-]`) directly under each pillar heading | A routine ends with `🔁 every day`, `🔁 every weekday` or `🔁 every week` (any Tasks recurrence is kept). Other lines under a pillar are left alone |

Pillar 1 sits top left of the goal, then left to right, top to bottom; each pillar's own block
puts its actions around it in the same order. A ninth pillar or action stays in the note, and the
chart says some aren't shown. In the grid, done actions are filled in, `/` ones half filled,
routines marked ↻ with how often they were done in the last 14 days (`↻ 6/10`, from the daily
notes: see below), and empty cells dashed.

**Editing.** Click a cell (or press ↵) to write or change it in place: an action's text, whether
it's a routine, and whether it's done; a pillar's name (an empty name removes a pillar that has no
actions). Space ticks or unticks an action, except routines, which keep going: they're ticked day
by day in Today's check sheet (`⌘D`). The form's fields
save when you leave them. Each change re-reads the note, rewrites only its own line (and stops if
that line changed in Obsidian meanwhile), and can be undone. Cell edits aren't logged in
`wiki/log.md`; starting a chart is.

**New chart** (on Plan's overview). Pick a goal note you have (it gets `harada: true` and any of the three form
sections it's missing) or type a new goal (a new note with the properties above, optionally
`part_of` an area). The new chart opens full size; there's no pillar until you name one.

**Fill blanks** asks Claude, through the `sample` capability, for actions for the empty cells,
and for pillars if fewer than 8 are named. It sends the goal note, the chart as it stands and up
to 8 notes its pillars link to (text only: image embeds are removed), and nothing else. Claude's
ideas appear greyed out; click one to accept it (you can change it first), press Delete to discard
it, or accept or discard them all. Nothing is written until you accept, and an accepted batch is
one Undo. Without Claude, the chart still works by hand.

**How the rest of Cairn sees it.** Its open one-off actions are ordinary tasks of the goal: Next
actions lists them under it, the Life map draws them, and Todoist can take them. Routines are left
out of Next actions and the Life map; File now gives each one its own recurring task in Todoist
(below). A task added to the goal from the Life map goes under a `## Next actions`
heading of its own, not into a pillar.

### Routines in Todoist

With Todoist connected, every File now (also with nothing to file) keeps the routines of your
**active** charts in step with Todoist, in plain code, with no Claude call. A chart is active when
its goal's `status` is empty or `active` (not `done`, `dropped`, `paused` or `someday`) and it isn't
under `cairn: exclude`. Its routines are its `🔁` actions that aren't dropped, among the 8 × 8 the
chart shows. Routines in other notes are never sent.

| On the chart | In Todoist, at the next File now |
|---|---|
| A routine with no Todoist mark | One task, repeating as the line says (`every day`, `every weekday`, `every week`), in the area's project and the goal's `🎯` section, as for other tasks, with a link back to the chart note. The line gets `(in [Todoist](https://app.todoist.com/app/task/ID) DATE)` before its `🔁` |
| Renamed (on Today's chart or in Obsidian; the mark stays) | The task's title changes to the new name |
| Its `🔁` changed (`every day` → `every weekday`) | The task's recurrence changes to match |
| Removed, dropped (`[-]`), made a one-off, or its goal paused, done or dropped | **Nothing is deleted.** One Needs you line names it, with its link, so you can delete it in Todoist or put it back on the chart. Done or dismissed, it isn't asked again |
| Completed in Todoist | That day's note gets `- [x] <routine>` under `## Routines`, exactly as the check sheet writes it (see below) |

A routine marked `(in Todoist DATE)` without a link (Todoist didn't say which task it made) is
never sent again, and its completions count on the area's weekly line instead. File now's Undo
puts the chart note back but can't take a task out of Todoist, so the next run links the routine to
the task it already has (by note and name, from `wiki/meta/todoist-routines.json`) rather than
adding a second one.

**One way only.** Completions flow from Todoist into the daily notes. Ticking a routine in the check
sheet, or in Obsidian, doesn't complete anything in Todoist, and unticking a day doesn't undo a
completion there; File now never ticks a day twice and never unticks one. Each completion is read
once (its id goes in `wiki/meta/todoist-sync.json`), and a day that's already ticked, from Cairn or
an earlier run, is left as it is, so running File now twice never counts twice. Days are taken in
your Todoist account's time zone (else this computer's): a completion at 00:30 belongs to the day
it was 00:30 on for you. On Todoist's free plan the activity log keeps 7 days, so completions older
than that can't come back.

## Daily notes (Today's check-in)

The top of **Today** is the check-in: a morning and an evening check-in and a routine check sheet,
all written to the day's note, `daily/YYYY-MM-DD.md`. There are no Claude calls in it.

Search (`⌘K`) reads daily notes too, but only when you ask for them with `type:daily` or
`in:daily`. Its `type:` filter uses the same rule as the life map: the note's `type:` property, and
an active hub counts as a project.

The first time Today writes to a day, it makes that day's note from `templates/daily-note.md`, with
`{{date}}` filled in. Without the template it uses the same sections. Cairn writes only these
lines, each into its own section, and leaves the rest of the note alone: **Startup thoughts**,
**Workout** and **Notes & captures** are never touched, nor the prompts the template puts under
its headings.

```markdown
## Energy check

How am I feeling? Focus level: low / medium / high

- Energy: medium

## Top 3 today

- [x] Unpack and do the laundry
- [ ] Pick the pricing page copy
- 

## Next 3

- [ ] Reply to the landlord about the boiler
- [ ] Sort the Lisbon receipts
- 

## Also today

- [x] Water the plants
- [ ] Return the library books

## Routines

- [x] Write down one win
- [x] Practise out loud for ten minutes

## End of day

What got done? One win. What carries over?

- What got done: Unpacked, wrote the abstract
- One win: Back home and the laundry's done
- What carries over: Email the meetup organiser about a lightning talk (→ Network)
- What carries over: Pick the pricing page copy (→ inbox)
```

| Part | Written by | Notes |
|---|---|---|
| `- Energy: low\|medium\|high` | Morning: the energy buttons | Under `## Energy check`, after its prompt. Clicking the level again takes the line out |
| Top 3, Next 3, Also today | Morning: a pick from the open actions of every active chart (the suggestions are grouped by chart) or Next actions you can do now, or your own words | A pick fills the first empty bullet of its list (`## Top 3 today`, `## Next 3`, `## Also today`) as `- [ ] text`, else goes after the list's last line. An item is on one list only. Top 3 and Next 3 hold at most three **open** items each; a ticked (or `[-]`) line stays where it was done, as the day's record, and doesn't count, so ticking a top 3 item makes room. Also today has no cap. A note without `## Next 3` or `## Also today` gets the heading on the first add, straight after the list above it. **↑** and **↓** (or `⌥↑` and `⌥↓` on the item) move an open item to the list above or below when it has room: its line leaves one list and joins the other in one write. When a top 3 item is ticked and there's room, a **Next up** chip offers the first open Next 3 item; nothing moves by itself. Ticking an item makes it `- [x]`; taking it off leaves an empty bullet in Top 3 and Next 3 and takes the line out of Also today. When an item's text matches one action (case, punctuation and Tasks emoji aside), ticking also ticks that action: on its active chart (its line, as the grid ticks it), else in its note as Next actions does (with the `Done:` line on its hub). Unticking unticks it and takes out today's `Done:` line. Both writes are one Undo. Two matches tick neither, and Cairn says so |
| `- What got done:`, `- One win:` | Evening | One line each under `## End of day`, after its prompt, in that order |
| `- What carries over: text` | Evening, or **Carry over** on an unticked top 3 item | One line per item. **To pillar** adds it to a pillar of any active chart (grouped by chart when there are several) as an action; **To inbox** captures it to `INBOX.md` for the next File now. Either marks the line `(→ Pillar)` or `(→ inbox)`, and both writes are one Undo |
| `## Routines` with `- [x] <routine>` | The check sheet, and File now for a routine completed in Todoist | The heading is added before `## End of day` when the note has none. Ticking a day adds the routine's text (no `🔁`, no Todoist mark), unticking removes the line. You can tick by hand in Obsidian the same way |

**The check sheet** has a row for each routine on every active chart (actions with `🔁`, not dropped
ones), grouped under each chart's name when there's more than one, and a column for each of the last 14 days, today on the right. You can tick today or any
day you missed; a day with no note gets one. Counts follow the routine's recurrence:

| Routine | Counts | Example |
|---|---|---|
| `🔁 every day` (and any recurrence not below) | Days ticked, of the 14 | `9/14` |
| `🔁 every weekday` | Weekdays ticked, of the weekdays among the 14; weekends are greyed out | `6/10` |
| `🔁 every week` | Weeks (Monday to Sunday) with a tick, of the weeks the 14 days touch; the rest of a ticked week is shaded | `2/3` |

The same count shows on the routine's cell in the chart, which still can't be ticked there.

**Matching and renaming.** A tick belongs to a routine when its text matches the routine's, with
case, punctuation, links and Tasks emoji ignored. A daily note is a record of what you did that
day, so Cairn doesn't rewrite old days on its own: when you rename a routine on its chart in Plan and it
was ticked in the last 14 days, Cairn offers **Move them to the new name**. That rewrites the old
name's `- [x]` lines under `## Routines` in those daily notes (a day already ticked under the new
name keeps one line), all as one Undo. Leave it, and the count starts again while the old ticks stay
under the old name. The sheet lists names ticked in the last 14 days that match no routine on an
active chart (renamed, or from a finished chart), so nothing looks lost. A routine linked to Todoist also
gets its new name there at the next File now.

**The nudge.** In a vault with a `daily/` folder or `templates/daily-note.md`, the footer shows a
**Morning check-in** chip until today's note has an energy line or an item on one of its lists. Clicking it opens
Today. Mini mode hides it.

Every write re-reads the note, changes only its own lines (and stops if one changed meanwhile),
and can be undone from the Undo at the top of Today's check-in (Plan shares the same Undo). Undoing the write that made a day's note moves the
note to the Trash.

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
