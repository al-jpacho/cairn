# Cairn

An open-source tool that sits on top of Obsidian and connects to Claude for agentic chat, note taking and note visualisation.

Named after the stacked-stone trail markers: each note is a stone, and together they mark the way.

Cairn sits on top of an Obsidian vault. You jot a thought from anywhere with a global
shortcut, it lands in the vault's `INBOX.md` (or as its own note in `inbox/`), and Claude
files it into the right note, project hub or task list when you press **File now**. Nothing
files on a timer, so captures wait in the inbox until you file them. Every change is logged
and can be undone.

![Cairn's opening animation](docs/images/screens/intro.gif)

> **Status:** early and under active development (pre-1.0). It started as a personal tool;
> [docs/RELEASE-CHECKLIST.md](docs/RELEASE-CHECKLIST.md) lists what's still hard-coded before
> a 1.0 release.

## What it does

- **Capture from anywhere.** `⌥⇧N` opens Cairn over any app; `⌥⇧V` captures the clipboard
  and notes which app it came from. A mini mode floats over every Space, full-screen apps included.
- **Line or note.** Short thoughts become one timestamped line in `INBOX.md`
  (`- YYYY-MM-DD HH:mm · source · text`). Longer ones become their own file in `inbox/`.
- **A real editor.** Tabs that survive restarts (from the keyboard too: Tab reaches the open
  tab, arrows and Home/End switch, Delete closes), `/` commands, `[[` link suggestions, tables
  with Tab navigation, lists, Markdown preview, pasted images saved to `wiki/assets`, dictation,
  plain-English dates (`tomorrow 3pm` becomes a 📅 due date) and vault templates.
- **Images from anywhere.** `⌥⇧I` turns the clipboard's image into a new capture, saved to
  `wiki/assets` and embedded, ready for its words. Photos dropped into `inbox/` (jpg, png or HEIC)
  wait on the Waiting tab for their words, then become one inbox line with the photo, so they're
  filed together.
- **Images you can see again.** Paste a screenshot with a few words ("Flight to Lisbon, 28 Nov,
  TP1351 /home"). The words file and find it; nothing reads the image itself. The image appears
  in the capture box right under the line that embeds it, while the text stays plain Markdown.
  Wherever an embed shows (the capture box, the preview, Ask and Agent answers, the inbox hub,
  search, Next actions and the life map) it's a thumbnail; click one to see it full size or open it in Obsidian. Ask and the agent put the
  image from a note they quote into their answer, and File now keeps each image with its words.
- **Notes nothing links to.** The Audit tab lists notes no other note links to, each with up to
  three notes it could be linked from (the same matching as Related, no AI). One click adds the
  link under that note's `## Related`, logs it in `wiki/log.md`, and can be undone.
- **Weekly review.** A card on Today: a guided pass over the week (this week from
  Thursday on, else last week): projects nobody touched in 14 days, areas untouched for a week,
  each routine's ticks out of its days, weekdays or weeks (as Today counts them), the week's wins
  and carry-overs, open Needs you items and tasks due soon. One button
  writes it to `daily/YYYY-Www.md` (or your weekly template), with Undo. No AI call. The card
  opens itself on Sunday and Monday, and until that week's review is written. What got filed in
  the last 7 days (hub logs, new notes, links) is on Stats.
- **Related notes.** As you write, up to three existing notes that look connected appear under
  the box; one click adds the `[[link]]`. No AI call: it matches titles, tags and rarer shared words.
- **Your own wording.** Settings › Your wording holds what Claude's prompts call you, your own
  rules for the agent and for File now, and what goes to Todoist. They live in the app's settings,
  not in the app file or the vault, so the app is the same file for everyone.
- **Steer the filing.** Tags like `/task`, `/idea`, `/project`, `/learn`, `/watch`, or phrases
  like "add to my Kafka note" and "new note: …" tell the filer where things go.
- **File now.** The only way the inbox gets filed. Runs the vault's own filing skill (`skills/skill-process-inbox.md`) in
  unattended mode with Claude, with a live animation of cards flying into the note graph.
  Every file it touches is snapshotted first, so the whole run can be undone. Afterwards it runs
  the vault's health check, if it has one, and puts any problems under Needs you.
  It can also put a new note under one of your goals or areas (`part_of`) and link tasks where a
  capture says one waits on another; both are logged and undoable from Audit.
- **A command around File now (optional).** Off by default: Settings can run a command of yours
  before and after each File now, such as a local snapshot of the vault. If the one before fails,
  nothing is filed. Its output shows in the run's report in Agent and is never sent to Claude.
- **Checklists to Todoist.** When File now writes a `- [ ]` checklist into a note (from a longer
  capture, say), Cairn offers each new line to Todoist: Claude picks the project, date and
  priority, or keeps a line in the note (for example, a task your team tracks in another tool). Sent
  lines stay open, marked `(in Todoist DATE)`, and the task links back to the note; kept ones stay in
  Next actions. Todoist projects are matched by name without their emoji, and a name that
  doesn't match goes to the Inbox rather than a guess. With a life map, a task lands in its
  area's project (`💼 Day Job` for the area *Day Job*) and in the section named like its goal
  (`🎯 Pass the exam`), and Claude can add your existing labels (`deep`, `errand`); it never
  creates a label.
- **Completions come back from Todoist.** Every File now (even with nothing to file) reads what you
  completed in Todoist since the last one and writes it into the vault, with no Claude call: a task
  sent from a note is ticked there (`✅ DATE`) and logged on its hub or goal; a task you created in
  Todoist is logged on the goal its `🎯` section names, else on the area its project names; a
  recurring one (workout, reading) adds to one line a week on its area, such as
  `- 2026-W51: Workout 3`. Anything it can't place is listed in the run report once (a task that keeps coming back, like a
  recurring one in your Todoist Inbox, is then only counted; **Show again** lists the hidden ones and has its next completion listed again), never guessed, and
  areas marked `cairn: exclude` are never written to. Running it twice logs nothing twice, and Undo
  takes it back with the run. So the Life map's Neglected and This week lenses see work done in Todoist.
- **Routines in Todoist.** Each routine on an active Plan chart (`🔁 every day`, `every weekday`,
  `every week`) becomes one recurring Todoist task on File now, in the area's project and the
  goal's `🎯` section, and its line links to it: `(in [Todoist](…) DATE)`. Complete it in Todoist
  and the next File now ticks that day in your daily note, as the check sheet does, using your
  Todoist time zone; a day already ticked stays as it is, so nothing counts twice. Rename a routine
  or change how often it repeats and File now updates the task. Take one off the chart and Cairn
  doesn't delete the task: it asks you under Needs you, with a link. It's one way: ticking a
  routine in Cairn doesn't complete it in Todoist.
- **Today.** `⌘D`, or the Today tab in the top bar (Capture · Today · Plan · Map · Agent · Graph ·
  Stats): one view for the day. The check-in and the routine check sheet, what's overdue, due
  today and due this week (every next action one click away), and the weekly review. Two columns
  on a wide window, one on a narrow one. In mini mode, `⌘D` (and `⌥3`, `⌥7`, `⌥8` or a `⌘K` Go to
  row for Today or Plan) leaves mini mode and opens Today (or Plan). `esc` goes back to Capture.
- **Inbox hub.** Triage: what's waiting, what needs you, the last run, the Read and Watch list,
  and an audit of links, tags and life-map structure Claude added (with undo). Each Needs you item
  has **Do it** (the agent carries it out, with your Approve) and **Dismiss** (off the list, logged, undoable).
  `⌘E` opens it. `⌥1` Waiting, `⌥2` Needs you, `⌥4` Last run, `⌥5` Read and Watch and `⌥6` Audit
  open it straight at that tab; `⌥3` and `⌥7` open Today at Next actions and the weekly review, and
  `⌥8` opens Plan. They work from the Graph, Map, Stats, Today, Plan or anywhere you aren't typing. On a
  Mac, `⌥` with a digit always types a character in a text box (`¡ ™` on a US layout, `€ #` on a UK
  one), so in the capture box, search or the agent it types; there, use `⌘K`. On Windows and Linux
  the keys work in text boxes too, on a keyboard whose top row types digits.
- **Next actions.** On Today, answering "what do I do now": every open `- [ ]`
  task hidden in your notes (`wiki/notes`, `wiki/mocs`) and `backlog.md`, grouped by the goal or
  area it serves (through `part_of`, else by hub), with tasks you can do now first and blocked
  ones (Obsidian Tasks `⛔` dependencies, paused goals) dimmed with what they wait on. **Edit**
  changes a task's words or due date in its note, keeping its other marks. Mark a
  team hub `cairn: exclude` to keep its tasks out. With a filter. **Set up your life map** has the
  agent ask a few questions and draft your area and goal notes, writing each only when you approve. Tick one to mark it
  done in its note and add `- DATE: Done: task (from [[Note]])` to its hub's `## Log` (both
  undoable), or send it to Todoist with a due date, project and labels (the project comes filled
  in from the task's area, and a goal's task goes in the section named like the goal); the note
  keeps the task, open and marked `(in Todoist DATE)`, shown as **in Todoist** until File now
  brings its completion back.
- **Due dates up front.** Tasks with a `📅` date come first in Next actions, in **Overdue**,
  **Today** and **This week** (the next 7 days) groups, each with its note and goal. While
  anything is overdue the footer shows an **N overdue** chip that opens them (hidden in mini
  mode), and the Map's Timeline shows each task's date beside it.
- **Plan.** Your Harada charts, in a view of their own (`⌥8`, or Plan in the top bar). Each plans
  one long-term goal with the Harada method's Open Window 64 chart: the goal in the middle, 8
  pillars around it, and 8 actions under each pillar, some of them routines (`🔁 every day`).
  Plan opens on an **overview**: every active chart as a card, with its pillars where they sit on
  the chart, how many actions are done, and its routines; the chart you opened last has the focus,
  so `↵` opens it, and the arrows move between cards. **Show finished** adds the charts whose goal
  is done, dropped, paused or someday. Click a card, or `↵`, for **one chart** full size; `esc`
  or **← All charts** goes back. In the grid, done actions are filled in, routines are marked
  ↻, empty cells invite input. Click a cell to write or change it in place; space ticks an action.
  Above the grid sits the long-term goal form: why it matters (for you and for others, tangible
  and intangible), what helped and what got in the way before, a finish date and milestones.
  **Fill blanks** asks Claude for actions (and pillars, if any are missing) for the empty cells,
  from the goal note and the notes its pillars link to; they show greyed out and nothing is
  written until you accept one, or all of them. A chart is one ordinary goal note
  (`harada: true`), readable and editable in Obsidian; **New chart**, on the overview, turns a
  goal you have into one or creates a new goal. Routines stay out of Next actions and the Life map, since they
  never finish. Every change can be undone.
- **The check-in.** The top of Today, written to the day's note (`daily/YYYY-MM-DD.md`, made from
  your `templates/daily-note.md` the first time). In the morning, set your energy (low, medium,
  high) and pick up to three things for **Top 3 today** from the open actions of every active
  chart (grouped by chart) or Next actions, or type your own; the next three go in **Next 3** and
  anything else in **Also today**. ↑ and ↓ (⌥↑ ⌥↓) move an item between them, and when a top 3
  item is done a **Next up** chip offers the first of Next 3. In the evening, answer what got done,
  one win and what carries over; each carried-over item goes to a pillar of any active chart or the
  inbox in one click. Ticking an item that is one of your actions ticks it on its chart or in
  its note too (and its hub's log), in one Undo; unticking takes both back. Below them, a **routine
  check sheet**: one row per routine on every active chart, grouped by chart, one column per day
  for the last 14 days. Tick
  today, or a day you missed, and it's written under `## Routines` in that day's note; the count
  (`6/10`) shows on the chart's routine cells too. Every-weekday routines skip weekends, weekly
  ones count once a week. Rename a routine and Cairn offers to move its ticks from the last 14 days
  to the new name. A **Morning check-in** chip in the footer reminds you until you've
  checked in. Your own sections (Startup thoughts, Workout, Notes & captures) are never touched,
  and every change can be undone.
- **Life map.** `⌘L` draws your areas, goals, projects and tasks as a map. It opens zoomed out
  to one region per area; click or pinch into one to see its goals and projects as lanes, with
  tasks left to right in the order they can happen (`⛔` and `depends_on`). Colour is status,
  the strength of that colour is how recently anything under it was touched. Lenses: **Now** (what you can do
  now), **Path** (everything between you and a goal, step by step), **Neglected** (areas and
  goals untouched for N days, 7 by default) and **This week**. Five views: **Areas**, **Graph**
  (boxes and arrows), **Timeline** (goals, projects and tasks with a due date), **Board** (tasks by state, used like a
  kanban board: drag a card to another column, or pick its status from the menu on the card, and
  **+ Add task** at the top of Ready or In progress writes a new task into the goal or project you pick) and
  **Outline**. Click anything to work on it: tick or **Drop** a task, change its words or due date
  in place (click them or press `E`), set a goal's status
  (active, paused, someday, done, dropped) or due date, add a task, or create a goal or project,
  straight into the vault with no inbox step. Every change has Undo and is logged. **Edit here**
  opens any area, goal, project or task's note in a capture tab, at the task's line. **Key** (`?`)
  explains the colours and shapes. Keyboard and narrow windows work.
- **Edits made in Obsidian show up, and are never overwritten.** Come back to Cairn and the map,
  Next actions and Plan redraw if a note they show changed elsewhere (keeping what you had
  selected, and waiting while you type). Saving a note you opened in a tab checks it first: if it
  changed on disk since, Cairn writes nothing and asks whether to reload theirs (your draft moves
  to a new tab) or keep yours (with Undo). File now's filer has to re-read a file that changed
  mid-run before it can write it.
- **Search and ask.** `⌘K` searches the vault; filter by images (`/img`), type (`type:goal`,
  `type:daily`…), folder (`in:mocs`) or date modified (`modified:7d`), typed or with the chips
  under the box. Ask mode answers questions only from your notes, citing them as `[[links]]`.
  Type the name of a place in the app and **Go to** rows sit above the notes: a view (Capture,
  Agent, Graph, Map, Stats, Today, Plan), a section of Today (Next actions, This week), a hub tab, a Map view or lens
  (Board, Timeline, Neglected…), Full-screen cairn, Settings or Help. Plain words work too:
  `today` goes to Today, `kanban` to the Board, `weekly review` to the weekly review. `↵` goes there when
  you typed a place's name, or one of those few words, and no note's title starts with it, or you
  typed `go to …` (which the Map's views and lenses and Help need: `go to board`); otherwise `↵`
  still opens the top note and the Go to rows are one `↑` away.
- **Agent.** A separate chat that can read the vault and act on it. Every write waits for your
  Approve.
- **Full-screen Cairn.** `⌘⇧C` shows your streak as a 3D stack of stones, lets you travel
  back through past streaks, and resurfaces older notes to revisit.
- **Graph and stats.** A 2D/3D knowledge graph with clusters, bridges, a tag map, a timeline and
  paths between notes, and a Spacing slider (or `[` and `]`) to spread a crowded graph out or pull
  it in, kept between visits. Plus a stats page with a year of activity and vault health.

## Screenshots

All screenshots use a demo vault. Regenerate them with `tools/screenshots/` (see [docs/SYNCING.md](docs/SYNCING.md)).

### Capture

| Quick capture | `/` commands |
|---|---|
| ![Capture](docs/images/screens/01-capture.png) | ![Slash menu](docs/images/screens/02-slash-menu.png) |

### File now

![File now: inbox cards fly into the note graph](docs/images/screens/file-now.gif)

### Full-screen Cairn (`⌘⇧C`)

Your capture streak as a stack of stones, one per day, standing on a grid floor among the ghost cairns of past streaks. Scroll, drag or use the timeline to travel back through them, while day cards and older notes float up to revisit.

| | |
|---|---|
| ![Full-screen Cairn](docs/images/screens/full-screen-cairn.gif) | ![Full-screen Cairn still](docs/images/screens/15-full-screen-cairn.png) |

### Today

| Today, wide | Today, narrow |
|---|---|
| ![Today at 1440 px: the check-in and routines beside what's due and the weekly review](docs/images/screens/51-today.png) | ![Today at 900 px: one column](docs/images/screens/52-today-narrow.png) |
| **The check-in** | **Morning check-in nudge** |
| ![Energy, Top 3, Next 3 and Also today, the evening check-in and the routine check sheet](docs/images/screens/33-today-check-in.png) | ![The Morning check-in chip in the footer](docs/images/screens/35-today-nudge.png) |
| **Next actions: what's due** | **Editing a task** |
| ![Next actions on Today: overdue, today and this week](docs/images/screens/26-next-actions.png) | ![Edit on a Next actions row: its words and due date, changed in place](docs/images/screens/42-next-actions-edit.png) |
| **Weekly review, written** | **Last 7 days, on Stats** |
| ![The weekly review: stale projects, neglected areas, routines, wins, carry-overs, Needs you and due soon](docs/images/screens/48-weekly-review.png) | ![Stats: what got filed, hub logs, new notes and links in the last 7 days](docs/images/screens/53-stats-last-7-days.png) |
| **The routine check sheet** | |
| ![The routine check sheet: 14 days of ticks from the daily notes, grouped by chart](docs/images/screens/34-today-routines.png) | |

### Plan (`⌥8`)

| Every active chart | One chart |
|---|---|
| ![Plan's overview: a card per active Harada chart, with its pillars, actions done and routines](docs/images/screens/54-plan-overview.png) | ![A goal as a Harada chart](docs/images/screens/30-plan-chart.png) |
| **Fill blanks** | **The goal form** |
| ![Fill blanks: Claude's ideas greyed out until accepted](docs/images/screens/31-plan-fill-blanks.png) | ![The long-term goal form above the chart](docs/images/screens/32-plan-goal-form.png) |
| **Renaming a routine** | |
| ![A renamed routine: move its old ticks to the new name](docs/images/screens/36-plan-rename-ticks.png) | |

### Inbox hub

| Waiting | Needs you | Last run |
|---|---|---|
| ![Waiting](docs/images/screens/03-hub-1-waiting.png) | ![Needs you](docs/images/screens/03-hub-2-needs.png) | ![Last run](docs/images/screens/03-hub-3-run.png) |
| **Read and Watch** | **Audit** | **Notes nothing links to, one linked** |
| ![Read and Watch](docs/images/screens/03-hub-4-rw.png) | ![Audit](docs/images/screens/03-hub-5-audit.png) | ![Audit: notes nothing links to, with one-click links](docs/images/screens/47-audit-orphans.png) |

![File now's report: routines added to Todoist, renamed there, and their completions ticked in the daily notes](docs/images/screens/37-file-now-routines.png)

| Unmatched completions are listed once | Show again |
|---|---|
| ![A completion seen before is counted, not listed](docs/images/screens/45-file-now-unmatched-once.png) | ![Show again lists it, and its next completion is listed again](docs/images/screens/46-file-now-show-again.png) |

### Search, Ask and Agent

| Search | Ask my vault |
|---|---|
| ![Search](docs/images/screens/04-search.png) | ![Ask](docs/images/screens/05-ask.png) |
| **Search filters: a goal, modified in the last 30 days** | **Go to: places in the app above the notes** |
| ![Search with the Goal chip and Last 30 days](docs/images/screens/49-search-filters.png) | ![Search for "plan": Go to Plan above the notes that match](docs/images/screens/50-search-go-to.png) |
| **Agent** | **Every change waits for Approve** |
| ![Agent](docs/images/screens/06-agent-start.png) | ![Agent approval](docs/images/screens/07-agent-approve.png) |
| **An image in an answer** | **Click it to see it full size** |
| ![Ask, with the image from the note it quotes](docs/images/screens/27-ask-image.png) | ![The image lightbox](docs/images/screens/28-image-lightbox.png) |
| **An image as you write it** | |
| ![The capture box, with the pasted image under its line](docs/images/screens/29-capture-image.png) | |

### Knowledge graph

| All notes | Hub clusters | 3D |
|---|---|---|
| ![Graph](docs/images/screens/08-graph.png) | ![Clusters](docs/images/screens/09-graph-clusters.png) | ![3D](docs/images/screens/10-graph-3d.png) |
| **Tag map** | **Timeline** | |
| ![Tag map](docs/images/screens/09-graph-tags.png) | ![Timeline](docs/images/screens/09-graph-timeline.png) | |

### Life map

| Now | Path to a goal |
|---|---|
| ![Life map, Now lens](docs/images/screens/16-life-map-now.png) | ![Life map, Path lens](docs/images/screens/17-life-map-path.png) |
| **Neglected** | **This week** |
| ![Life map, Neglected lens](docs/images/screens/18-life-map-neglected.png) | ![Life map, This week lens](docs/images/screens/19-life-map-week.png) |
| **Graph** | **Timeline** |
| ![Life map as a graph](docs/images/screens/21-life-map-graph.png) | ![Life map timeline](docs/images/screens/22-life-map-timeline.png) |
| **Board** | **Outline** |
| ![Life map board](docs/images/screens/23-life-map-board.png) | ![Life map outline](docs/images/screens/24-life-map-outline.png) |
| **Key** | **Status, due date and adding** |
| ![Life map key](docs/images/screens/20-life-map-key.png) | ![Editing a goal from the map](docs/images/screens/25-life-map-edit.png) |
| **Editing a task in place** | **Saving a note that changed in Obsidian** |
| ![A task's words and due date edited from its panel](docs/images/screens/38-life-map-task-edit.png) | ![Save asks: reload theirs or keep mine](docs/images/screens/39-save-conflict.png) |
| **Board: adding a task** | **Board: dragging a card** |
| ![+ Add task on the board, with the goal it goes into](docs/images/screens/40-life-map-board-add.png) | ![A card dragged over Blocked, which explains why it can't go there](docs/images/screens/41-life-map-board-drag.png) |

### Stats, settings and help

| Stats | Settings |
|---|---|
| ![Stats](docs/images/screens/11-stats.png) | ![Settings](docs/images/screens/12-settings.png) |
| **Your wording: your name and rules in Claude's prompts** | **A command before and after File now** |
| ![Settings, Your wording](docs/images/screens/42-settings-wording.png) | ![Settings, Before and after File now](docs/images/screens/43-settings-file-now-command.png) |
| **File now stopped because that command failed** | **Shortcuts and conventions** |
| ![File now stopped: the command before it failed](docs/images/screens/44-file-now-command-stopped.png) | ![Help](docs/images/screens/13-help.png) |
| **Light theme** | |
| ![Light theme](docs/images/screens/14-light.png) | |

## How it's built

Cairn is a **single self-contained HTML file** (`app/index.html`, no build step for the app itself) that runs as an
installed Mac app through the Claude desktop app's artifact runtime. That runtime gives it file
access to the vault, a global shortcut, a tray icon, window control and access to Claude for
filing, search answers and the agent. The vault side is plain Markdown plus two small Python
scripts. Read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full picture.

```
app/index.html          the whole app: UI, editor, vault I/O, Claude calls
vault-kit/              a starter vault layout Cairn expects (copy into your vault)
  INBOX.md                capture inbox with a "## Needs you" section
  skills/                 the filing skill Claude follows
  scripts/                build-index.py, normalize-tags.py (no AI, deterministic)
  wiki/meta/              tags.md (tag vocabulary) and hubs.json (hub rules)
  templates/              note templates offered as / commands
docs/                   architecture, security, setup, vault conventions, release checklist
tools/sync_app.py       copies the working build in and strips personal details
tools/vendor/codemirror/ pinned CodeMirror 6 and the script that writes it into app/index.html
tools/screenshots/      demo vault + scripts that regenerate the screenshots and GIFs
tools/smoke/            a smoke test that opens every view on the demo vault (runs in CI)
evals/file-now/         invented captures with expected results, a runner and a scorer for File now
tools/tests/            unit tests for the app's path guard and shell quoting (node --test)
```

## Getting started

See [docs/SETUP.md](docs/SETUP.md) for every step, in order, with how to check each one works.
In short:

1. Publish `app/index.html` as an artifact in the Claude desktop app, declare its capabilities
   (`desktop`, `sample`, `dictation`, and `mcp` for Todoist), and install it as an app.
2. Copy `vault-kit/` into an Obsidian vault and point Settings at the vault folder. The vault
   scripts need Python 3.
3. Optional: open the vault in Obsidian (its name must match the folder name), connect the
   Todoist connector in Claude, and set up your life map.

## Docs

- [Architecture](docs/ARCHITECTURE.md): how the app is put together and how filing works
- [Setup](docs/SETUP.md): install, the tools Cairn connects to (Claude, the vault, Obsidian, Todoist, dictation), file on demand
- [Vault conventions](docs/VAULT-CONVENTIONS.md): the folder layout and file formats Cairn relies on
- [Release checklist](docs/RELEASE-CHECKLIST.md): what's personal or hard-coded today
- [Workflow](docs/WORKFLOW.md): branches, pull requests, versions and releases
- [Contributing](CONTRIBUTING.md): how to send a change, and the CLA
- [Changelog](CHANGELOG.md)

## Licence

Copyright (C) 2026 al-jpacho.

Cairn is free software under the [GNU Affero General Public License v3.0 only](LICENSE)
(`AGPL-3.0-only`). You can use, study, change and share it. If you distribute it, or run a
modified version as a service other people use, you must release your source under the same
licence.

**Commercial licence:** if you want to build Cairn into a closed-source or paid product
without the AGPL's obligations, a separate commercial licence is available on request. Open
an issue or contact the owner through GitHub.

The capture box is [CodeMirror 6](https://codemirror.net/) (MIT License), carried inside
`app/index.html` with its notice at the top of the `<script id="cm6">` block.

Contributions are accepted under the [Contributor Licence Agreement](CLA.md), which keeps
that dual licensing possible. See [CONTRIBUTING.md](CONTRIBUTING.md).
