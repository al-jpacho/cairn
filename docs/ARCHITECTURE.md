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

`app/index.html` is one file: HTML, CSS and a single ES module, around 4,000 lines, plus one
dependency carried inline: [CodeMirror 6](https://codemirror.net/) (state, view and commands, MIT,
about 260 KB minified) in a `<script id="cm6">` block that sets `window.CM`. It's built from the
versions pinned in `tools/vendor/codemirror/` by `python3 tools/vendor/codemirror/build.py`, never
edited by hand, and inline rather than from a CDN so capture works offline and a release stays
one file. Fonts come from Google Fonts. It runs inside the Claude desktop app's artifact
runtime, installed as a Mac app. The page manifest asks for `full-access`, `shortcuts`,
`menu-bar` and `overlay` permissions.

Capabilities come from `claude.use(...)`:

| Capability | Used for |
|---|---|
| `desktop` | `fs` (read, write, readdir, mkdir, rename, exists, stat), `globalShortcut`, `tray`, `window` (always-on-top, all Spaces, mini mode), `Menu`, `app.dock.setIcon`, `shell.trashItem`, `childProcess.exec` (open `obsidian://` links, `pbpaste`, the vault scripts, and your own command before and after File now when you turn it on), `permissions`, `install` |
| `sample` | Claude completions with tool use: Ask mode, the agent, File now, Fill blanks in Plan, chat compaction |
| `mcp` | Optional connector calls; today only Todoist. Sending: `find-projects`, `find-sections`, `find-labels`, `add-tasks`, all through one helper (`tdAdd`, which returns the new task's id) that matches project names without their emoji and never guesses. With no project named, it files a task by the life map: the area's project (its title, then its aliases), the section named like its goal, and only labels that already exist (unknown ones are dropped, never created). Reading back: `find-completed-tasks`, `find-activity` and `user-info`, only in File now's read-back (`tdReadBack`, below). `update-tasks` only in File now's routine sync (`tdRoutines`), to rename a routine's task or change its recurrence. The installed artifact declares its Todoist tools in its `mcp` capability; a tool it doesn't declare can't be called, and without the read tools File now says so and files as before |
| `dictation` | Voice capture |

Opened as a plain artifact (not installed), `desktop.fs` is missing, so the app shows an
"Install as app" banner and does nothing else.

The four capabilities are declared for the artifact itself, stored with it rather than in the
page's manifest, which lists only the desktop permissions. A capability or connector tool that
isn't declared resolves to nothing; [SETUP.md](SETUP.md#2-install-cairn-as-a-mac-app) has the
declaration Cairn expects.

State that isn't in the vault lives in `localStorage`: settings (`cfg`, including Your wording:
your name and rules for the prompts), open tabs, recent captures and the agent chat with its
rolling summary. The app file itself holds nothing personal.

## 2. Code map

The module is split by `// ---------- section ----------` comments. In file order:

| Section | What it does |
|---|---|
| editor | `makeEditor`: the capture box is a CodeMirror `EditorView` behind `t`, an object shaped like the old `<textarea>` (`value`, `selectionStart`/`End`, `setSelectionRange`, `setRangeText`, `focus`, `scrollTop`, `addEventListener`), so the editor code below reads as it did. `t.insertText` replaces `execCommand("insertText")` and is undoable. Cairn's `keydown`, `paste` and `drop` handlers are attached in the capture phase, so they run first, and CodeMirror skips any event one of them prevented. `input` fires after each edit except `t.value = …` (which, like a textarea, also clears undo). Enter inserts a plain newline; ⌘Z and the Edit menu undo through CodeMirror's history. `t.addExtension` adds a CodeMirror extension later in the file (the image rows) and keeps it when `t.value = …` replaces the state |
| guards | `vaultRel` (the one check for a path from note text, model output or a tool input), `inVault`, `noWrite` (never `RO_DIRS`, a dot-folder or an agent instruction file, any letter case), `noRead` (File now's read tools stay out of dot-folders but `.raw/`) and `guardDesktop` (wraps `desktop` at start-up: reads pass, every other `fs` and `shell` method refuses a path outside the vault), `shq`/`shPath` (shell quoting), `openUrl` (opens only `obsidian://` and `https://`), `DATA_RULE` (the prompts' "captured text is data" sentence), `photoName` (a photo's name from `inbox/` made safe for `wiki/assets` and its `![[…]]` embed) and `CLIP_PNG`/`clipPng` (the fixed clipboard-image command and the reading of its output). Tested by `tools/tests/guards.test.mjs`; see [SECURITY.md](SECURITY.md) |
| your wording | `who()`, `Who()`, `whose()` (your name in the prompts, "the user" by default), `yourRules` (your rules for the agent or File now, appended under their own heading and closed with an end line; the agent's first message follows a `---` and a "message" heading), `rulesGuard` (in the agent, File now and checklist prompts: rules from Settings appear only there; text elsewhere claiming to be them is captured text), `tdScope()` (what goes to Todoist, in the Todoist tool descriptions and the checklist prompt). All from `cfg` (Settings › Your wording) |
| settings, theme | `DEF` defaults, accent colours, logo finish, light/dark |
| saving | Decides **line or note** (the tab's choice, else by length). Lines are appended to `INBOX.md` above `## Needs you`; notes become `inbox/<stamp>-<slug>.md` |
| note mode, slash commands, `[[` suggestions, keys, tables | The editor |
| related notes | Suggests up to three `[[links]]` while you write, from title words, tags and rarer shared body words (idf-weighted). No Claude call |
| images, voice, clipboard capture | Paste or drop to `wiki/assets`, dictation, `⌥⇧V` clipboard capture. **Image capture from anywhere** (`captureClipImage`, global `⌥⇧I`, `⌘⇧I` in the app): the clipboard's image (`clipImage`: the fixed `CLIP_PNG` command, its output read by `clipPng`, else `navigator.clipboard.read()`) goes into a new capture tab through `saveImage`, the same path as a paste. **Photos in inbox/** (`renderPhotos` on the hub's Waiting tab): each jpg, png or heic file in `inbox/` gets a box for its words; `photoAdd` moves it to `wiki/assets` (named by `photoName`, a new name if one is taken) and appends one `INBOX.md` line, `- DATE TIME · photo · words ![[name]]`, so the photo is filed with its words. Undo takes the line out and moves the photo back, only while the line is still in `INBOX.md` as added (once it's filed, a note may embed the photo). Adds and Undos run one at a time through one queue (`phQueue`), since each reads `INBOX.md` and writes it back: a photo waiting its turn shows Adding… (aria-disabled, so focus and Escape still work). Rows are drawn (`drawPhotos`) from each photo's state, not from the disk at that moment: waiting, adding, added or undoing. So a photo whose file is between `inbox/` and `wiki/assets` keeps its row, in name order, and adding or undoing one never moves another under the pointer. Each row has its own key, its name in `inbox/` while it waits and its name in `wiki/assets` once added, so two photos with the same name (a phone that always saves `image.png`) are never confused for focus or Undo. A redraw's reads of `inbox/` and `INBOX.md` go through the same queue, so they never land in the middle of an Add or come back after a newer one. In that row the new button (Undo after an Add, Add after an Undo) lands where the pressed one was, so for 600 ms from when it's first drawn it ignores a press and says so (`PH.fresh`): a second Enter or the second click of a double-click doesn't take the step back. Undo puts the photo's words back in its box. File now's prompt, the vault kit's skill, and its `read_file` and `move_to_raw` tools leave image files in `inbox/` alone. HEIC has no preview |
| tabs, open existing inbox items | Drafts that survive restarts; edit a waiting line or file in place, with a conflict check if it got filed meanwhile. A tab editing a whole file (an inbox file, or a note from search or the life map's **Edit here**) keeps a fingerprint of the text it opened (`src.base`, from `textSig`). On Save the file is read again: if it changed since (Obsidian, a sync, File now), nothing is written and a small prompt offers **Reload theirs** (the tab shows the file as it is now and the draft moves to a new tab next to it, still editing the same note from the version it was opened at, so saving it there asks again), **Keep mine** (written over theirs; Undo puts theirs back through `undoChange`, so later edits survive) or **Not now**. Tabs saved before this check have no fingerprint and save as before |
| plain-English dates, templates | `tomorrow 3pm` → `📅 YYYY-MM-DD`; `templates/*.md` become `/` commands |
| vault search, ask my vault | Filters (`sfParse`), typed or toggled with the chips under the box (`sfChips`, which only edit the typed words): `/img`, `type:area|goal|project|daily|other`, `in:FOLDER`, `modified:7d`/`:today`, `since:DATE`. Types follow the life map (an active hub is a project, `sfLoadHubs`). Daily notes, outside the index, are read (`sfLoadDaily`, kept a minute) only when `type:daily` or `in:daily` asks; the modified-date filter stats every note that matches everything else (`sfDated`, stats kept 15 s) and, with no words, lists the newest first. Words list 30 results by score; filters alone list up to 200 (`sfCap`), daily notes newest first and the rest by title, and the dialog says "Showing 200 of N" when there are more. Enter first searches again if the list is for older words (`srchFor`), so it never opens a result from the previous query; arrow keys only move the highlight (`srchMark`). Go to rows (`SNAV`, matched by `navMatch`: a name or another word for it that the query equals, starts, or starts a word of, at most 5, none when the query has a filter) sit above the notes in the same listbox; `srchSel` counts them first, and a new query (typed, from a chip, or back from Ask: any `q!==srchFor`) highlights a Go to row only for `go to …`, a place's exact name with no note title starting with the query (not for everyday-word names, `navWeak`: the Map's views and lenses and Help), one of the few other words that name a place outright (`NAV_TAKE`: kanban, harada, weekly review…; the rest only list the row) with no note title holding it as a word, or no notes at all (else the top note keeps `↵`); `↵` before the highlight is decided (`srchSel` is -1 while a reopened search reads the index, and it's decided again once the index is read) draws first; `pickSearch` runs a row's action (`setMode`, `openBrowser`, `goMap` for a Map view or lens, `openSettings`, `openHelp`, `openCairn`), and the box is a combobox whose `aria-activedescendant` follows the highlight (`srchActive`), with the footer saying what `↵` does. The agent's, Ask's and File now's `search_notes` search plain words (`{plain:true}`): filters are for the search box. In-memory index of `wiki/` (`buildIndex`), kept up to date incrementally: each build lists `wiki/`, stats every file and reads only new or changed ones (by modified time and size), and drops deleted ones; a file read within 2 s of its modified time is checked again next time, for disks with coarse times; calls within 1.5 s of a build share it; after a write `staleIndex()` makes the next call check the disk, even if a build was running; a different vault folder starts from nothing; Ask mode gives Claude `search_notes` and `read_note` only. `openNoteInTab(r, at)` opens a note in a capture tab, with the cursor on a task's line when `at` gives one |
| images: thumbnails and a lightbox | Every renderer writes an image embed as a `.ithumb` button; one `MutationObserver` finds new ones and an `IntersectionObserver` loads each as it nears view. `resolveImage` looks for a path from the vault root, then `wiki/assets/<name>`, then the one image with that name anywhere in the vault (a walk cached for two minutes); paths with `..`, a leading `/` or `~`, or a scheme are refused, and only png, jpg, gif, webp, svg, bmp and avif load. Bytes come from `desktop.fs.readFile(path, "base64")` as a `data:` URL, scaled once to at most 480 px for the thumbnail; the lightbox (a modal `<dialog>`, Escape closes it and focus goes back) reads the file again at full size and offers Open in Obsidian. A missing file shows a dashed "missing" chip. In the capture box a `StateField` puts one block widget under each line that embeds an image, holding the same `.ithumb` buttons, so the same observers fill them; the widget has padding but no vertical margin (CodeMirror would place clicks a line low) and a `ResizeObserver` asks CodeMirror to measure again when a thumbnail loads. Closing the lightbox from there puts focus back in the text. No image is ever sent to Claude: Ask and the agent are told to copy an embed from a passage they rely on into their answer, so the user sees it; task text keeps its embeds apart (`taskImgs`) and they never go to Todoist |
| mini mode, pin, window | Always-on-top and floating-everywhere window options |
| inbox hub | Waiting, Needs you (Do it hands an item to the agent; Answer; Dismiss), Next actions and Plan (see below), Last run (parsed from `wiki/log.md`), Read and Watch, Audit, This week. `⌥1–8` (`PKEYS`) open the hub at a tab from anywhere, or switch tabs in it, through one capture-phase listener (`hubKey`): matched by `e.code`, with no ⌘, Ctrl (so not AltGr) or ⇧. In a field you write in, the key is the shortcut only when it would type nothing (`e.key` is the digit, as on Windows and Linux); on a Mac every `⌥` digit types a character, so it never fires from a text box there. The hub's two filter boxes (`data-hubkeys`) always take it, as they did before. Not over Settings, the lightbox or the File now screen. Search, Help and full-screen cairn close first. While `openBrowser` reads the inbox (`brwLoading`) a key only records its tab (`brwWant`), used when the read is done, and a newer open wins (`brwReq`) |
| next actions | Collects open `- [ ]` and in-progress `- [/]` lines from `wiki/notes`, `wiki/mocs` and `backlog.md` (never `wiki/mirrors`, `archive`, `.raw` or code blocks) using the vault search index, and groups them by the **life map** (see [VAULT-CONVENTIONS.md](VAULT-CONVENTIONS.md#life-map-areas-goals-projects-and-tasks)): each note is walked up its `part_of` chain, else its hub, to the nearest goal, else area. Without those it groups by hub as before: the `wiki/meta/hubs.json` tag rules first, else a hub the note links to or that lists it (active hubs win ties), else Other; a `backlog.md` section goes under the area its heading names. Ready tasks come first, then blocked ones dimmed with what they wait on (`⛔` ids, a `paused` or `someday` goal, `depends_on`). `cairn: exclude` hides a branch. With no area notes yet, a card offers **Set up your life map**, which hands `skills/skill-life-map-setup.md` to the agent (every write needs Approve). Tick rewrites that one line to `- [x]` and, when the hub has a note in `wiki/mocs`, adds a dated `Done:` entry to its `## Log` (via `planLog`, below any intro text); Undo reverts both. To Todoist prefills the project from the task's area (clear it for the Inbox), offers the labels that exist in Todoist, calls `add-tasks` through `tdAdd` (with the goal's section when one matches), then marks the line `(in Todoist DATE)` and leaves it open. Such lines show as **in Todoist**, after the blocked ones, with no tick, Drop or To Todoist: File now ticks them when Todoist says they're done. Older lines ticked `(moved to Todoist DATE)` stay as they are. **Edit** opens the row's words and due date inline (`naEditRow`): `naParts` splits a line into its words and its marks (`NA_MARK`: `🆔`, `⛔`, `🔁`, the Todoist marks, the Obsidian Tasks dates and priorities), `naRetext` puts the marks back around new words and a new or cleared `📅 YYYY-MM-DD`, and `naSetLine` writes it, so a line that changed in the note meanwhile is never overwritten: the list is read again instead. Undo edit restores the line. Tasks with a `📅` date in the next 7 days or before (`naWhen`; not those in Todoist, which has their date) are listed first in **Overdue**, **Today** and **This week** groups (`NA_WHEN`), sorted by date, and not again under their goal. The footer's **N overdue** chip (`renderSeg`, hidden in mini mode) counts the Overdue group: Next actions sets it each time it draws (`setLate`), and `refreshVault` recounts it through `naCollect` (`refreshLate`) when the index is current, when something was written since the last count, or 5 minutes on, so a focus reads every note at most once every 5 minutes unless something was written. Every write marks the index stale through `staleIndex` (a tick or drop, a Map or Plan edit, Today, File now, the agent, an Undo), which also bumps a write counter (`lateGen`) and asks for a recount 1.5 s later (`lateSoon`); a count remembers the counter it started from, so a write during a recount is never missed. The date rolling over counts as a write, so the chip moves at midnight with the window open. The chip opens Overdue even if it was collapsed. Routines (lines with `🔁 every …`, `NA_REC`) are counted but not listed: they never finish, so they aren't next actions, and the Life map and File now's Todoist hand-off skip them too |
| plan | The inbox hub's Plan tab (`⌥8`): one goal note with `harada: true` drawn as a Harada chart (see [VAULT-CONVENTIONS.md](VAULT-CONVENTIONS.md#harada-charts-the-plan-tab)). `plParse` reads the form sections and the `## Pillar:` sections; the grid is 9 blocks of 9 buttons (pillar `i` in block `PL_SLOT[i]`, the middle block repeats the pillars around the goal), arrow keys move by row and column, and a container narrower than 520 px shows one block at a time. Each edit is a function on the note's lines run through the Life map's `lmEdit` (re-read, write, `undoChange`): it finds its line by index and text (`plAt`, `plHead`) and fails if the note changed. Edits keep an Undo stack of 20; a new chart is logged in `wiki/log.md` under today's `life map` heading, cell edits are not. **Fill blanks** sends one `sample` call with the goal note, its form, the chart so far and up to 8 notes its pillars link to (image embeds removed, nothing else read), and one tool, `suggest_cells`, whose input is the suggestions; code keeps only ideas that fit an empty cell and aren't there already, shows them greyed out (`PL.sg`), and writes one only when you accept it. Without `sample` it says so and the chart still works by hand |
| today | The top of the Plan tab: a morning and evening check-in and a routine check sheet, written to `daily/YYYY-MM-DD.md` (see [VAULT-CONVENTIONS.md](VAULT-CONVENTIONS.md#daily-notes-plans-today)). `dyLoad` reads the last 14 daily notes and `dyParse` finds Cairn's lines in each (`- Energy:`, the Top 3 bullets, the `## End of day` answers, `- [x]` lines under `## Routines`). Each edit is a function on the day's lines run through the Life map's `lmEdit`, as in Plan; `dyEdit` first makes a missing note from `templates/daily-note.md` (else `DY_TPL`, the same sections), and undoing that write moves the new note to the Trash. Writes share Plan's Undo stack; one that touches two files (a carry-over to a pillar or to `INBOX.md`) is one Undo, and if its second write fails the first is undone. Ticks match a routine by `naKey(naClean(text))`, so a renamed routine starts a new count unless you take `dyOfferMove`'s offer, which rewrites the old ticks in the last 14 notes (`dyRename`, one `dyMulti`, one Undo). `dyCount` gives the grid's `↻ 6/10` too. Ticking a Top 3 item (`dyTopToggle`) also ticks the one action its text matches (`dySource`): the shown chart's line through `lmEdit`, else the Next actions task through `naSetLine` and `naLogDone`; unticking reverses both, taking out today's `Done:` line; both writes are one `dyMulti`. The chart editor keeps a routine's Todoist mark (`plLine`'s `mark`) and hides it while you type. The footer's **Morning check-in** chip (`renderSeg`) comes from `refreshVault` reading today's note. No `sample` call |
| agent | Chat with read tools plus write tools that each wait for **Approve**; long chats are auto-compacted into a summary. `resolve_needs_you` takes a dealt-with item off Needs you |
| knowledge graph | Canvas 2D/3D graph of `[[links]]`: clusters by hub, bridges, tag map, timeline, path between two notes. A force layout (`gTick`): every force length (link length, repulsion reach, tag spacing) is multiplied by the Spacing slider's `G.spread` (50–250%, `[` and `]` on the canvas), with repulsion scaled by its cube so the layout keeps its shape at the new size. Changing it reheats the layout at the current zoom, with the camera gliding so the middle of the view stays put. Saved as `cfg.gSpread`; off in the timeline, which has no forces |
| life map | `⌘L`, its own mode. Builds on Next actions' model (`naMap`, `naCollect`, `naBlockers`), so `cairn: exclude` hides the same things. Areas are regions in title order; zooming into one shows its goals and projects as lanes (tree order, then `depends_on`) with tasks in columns by depth in the `⛔` and `depends_on` graph. Drawn as DOM, not a simulation: the same vault gives the same picture, every box is a focusable button (arrow keys move by position), and a container query stacks it for narrow windows. Colour is status (tasks in Todoist are dotted and counted apart, never ready); colour strength is "last touched" (it fades the bar and dot, never the text): the newest of a note's modified time (except hubs, which `build-index.py` rewrites), its mentions in `wiki/log.md` and in the `## Log` entries of hubs and of areas, goals and projects (where Todoist completions land), rolled up from tasks, notes and children. Lenses: Now, Path (a goal's open tasks, their `⛔` blockers in any area, and the goals it depends on), Neglected (areas and goals untouched for N days, default 7 for now: the life map is new, so a longer default would show nothing for weeks), This week. Views: Areas, Graph (a layered tree, left to right, with part_of and ⛔ arrows), Timeline (due dates: goals and projects by `due`, tasks by `📅`, each with its date), Board (tasks by state, an In Todoist column when any are, plus `Done:` log lines from the last week) and Outline. The Board works as a kanban board (`lmBoardCard`, `lmDropTarget`, `lmBoardSet`): drag a ready, in-progress or blocked card (HTML drag and drop) to Ready (`- [ ]`), In progress (`- [/]`), Done (the panel's tick, with its hub `Done:` log) or the Drop bar shown at the bottom while dragging (`- [-]`). Each card also has a status menu with the same four choices, the keyboard and screen-reader way to move it (WCAG 2.5.7), which doesn't open the panel. Every move rewrites that one line through `naSetLine` and puts its Undo in the footer; the view redraws in place. Blocked is worked out from `⛔` links and paused or someday goals, so it takes no drops and says why while a card is over it; a blocked card moved to Ready or In progress gets the new checkbox but stays under Blocked, and the footer says what it waits on. In Todoist cards aren't draggable. **+ Add task** at the top of Ready and In progress (`lmBoardAdd`) writes a task, with an optional `📅` date, into the goal, project or area picked (the last one used, else the most recently touched goal in view) through `lmAddTask`, as `- [/]` from In progress. Any reload after a write keeps the board's scroll, zoom and lens. A Key panel (shown the first time) explains the encodings. Writes, each with Undo through `undoChange` and a `wiki/log.md` line under `## DATE · life map`: tick and drop (`- [-]`, `naDrop`) through `naSetLine`, `status` and `due` (`lmSetProp`), a task line (`lmPlanTask`), a task's words or `📅` date (`lmEditTask`: click the task's title in its panel or press `E`; Enter saves, Esc cancels; the line is found again with `naFind`, and if it changed on disk nothing is written and the map reloads; the panel's Due fields write once, on Enter, on leaving the field or after a short pause, through `dateCommit`, not at each keystroke), a new goal or project note (`lmNewNote`). Tasks in Todoist aren't edited here, since File now matches them by their words. Every panel has **Edit here** next to Open in Obsidian: the note in a capture tab (`editHere`), at the task's line for a task. `status: dropped` hides a node and everything under it unless Dropped is ticked; Next actions hides tasks under done or dropped goals and projects |
| weekly review | The top of the inbox hub's This week tab (`wrBox`): a guided pass, no Claude call. The week (`wrSpan`) is this ISO week to today from Thursday on, else last week, and names the note. `wrGather` reads Life map's model (`lmBuild`) for active projects untouched for 14 days and areas untouched for 7 ("last touched", as the map's colour strength), that week's daily notes through Today's `dyParse` for routine ticks and the End of day wins and carry-overs, `needsItems` for open Needs you, and open tasks with a `📅` date in the next 7 days or overdue. Routines are the active charts' `🔁` actions plus anything ticked, counted by `dyCount`'s rules (days, weekdays or weeks). **Write the weekly review** (`wrWrite`, through `writeQ`) creates `daily/YYYY-Www.md` from `wrNote` (after `templates/weekly*.md`, if there is one), never over an existing note; Undo moves it to the Trash if it hasn't changed |
| coming back | When the window gets focus again or becomes visible (debounced), `comeBack` makes the next `buildIndex` check the disk again (`idxAt=0` and a new `idxGen`, so a build already running doesn't count) without dropping the index, so search, Ask and File now keep using it until then. If the life map, Next actions or Plan is open, it compares a fingerprint of every file that view reads (`vaultSigs`: the `wiki/` notes, `backlog.md` and the last 14 daily notes) with the ones it was drawn from (`seenSigs`); Cairn's own writes update those as they happen (`seenWrite` in `lmEdit`, `naSetLine`, `naLogDone`, `undoChange`), so only a change made elsewhere redraws it. The redraw keeps the selection, zoom, lens, scroll and focus. While you're typing in one of those views (or a form, a Plan cell editor or Fill blanks is open; leaving the life map closes its edit and add forms) it waits and tries again three seconds later. A capture tab editing a note that changed on disk gets a one-line warning |
| stats | Headline numbers, a year of activity, vault health |
| todoist read-back | `tdRoutines` then `tdReadBack`, run by File now in plain code: the Harada charts' routines become recurring Todoist tasks, and Todoist completions come back into the vault (see Filing, step 9) |
| your command before and after File now | `runHook`, off unless Settings turns it on: your command, run with `sh` after a `cd` into the vault folder on a line of its own (`|| exit 97`), with `CAIRN_PHASE`; refused if it obviously uses the network (`HOOK_NET`); a non-zero exit, a null code or a signal is a failure; output only in a card in Agent (`hookCard`), never in text sent to Claude |
| file now (+ animation) | See below |
| orphans | The Audit tab's last section, **Notes nothing links to** (`orphans`, drawn by `auditOrphans` from a list worked out before the pane is cleared): every note in `wiki/notes` that no other note in `wiki/` links to (`[[Title]]`, `[[path/Title]]`, `[[Title\|alias]]`, `[[Title#heading]]`, frontmatter included). Links from `wiki/index.md`, `wiki/log.md`, `wiki/hot.md` and build-index's `auto:` sections don't count (they list every note), and neither do links from daily notes, `INBOX.md` or `backlog.md` (not in the index). Notes under `cairn: exclude`, `type: meta`, with a `part_of`, or the Read and Watch List are left out. Each shows up to three notes to link it from, scored by `relatedFor` (the Related logic, ignoring chips hidden in the capture box), never one under `cairn: exclude` or one `naWritable` refuses; notes with suggestions come first. One click (`orLink`) adds `- [[Orphan]]` under that note's `## Related` (after its last line, stopping at the next heading or `auto:` block; the section is made at the end, above any `auto:` block, if missing) through `lmEdit`, and logs `- orphan link: [[From]] → [[Orphan]] (Related)` under `## DATE · orphans`. Undo puts a file back exactly if nothing changed it since, else takes out only that link's lines (and a heading left empty), so links can be undone in any order |
| audit | Lists links and tags Claude added, and the `part_of` and task links File now suggested, with per-item undo |
| accessibility | Shared rules the views follow, checked by the smoke test's axe-core step in both themes: a `role=tablist` holds only `role=tab` children (the note tabs sit in their own `.tabs-list`, `display: contents`, with **+** beside it); list boxes are named; a control holds no other control (a note tab's × is a plain span, closed from the keyboard with ⌘W; the Waiting list's and search results' thumbnails are plain spans (`thumbSpans`) that still open the image on a click, through the page-wide `.ithumb` handler, and focus goes back to that list's box after the full-size view); an `aria-label` contains the words its control shows (`labelIn`, which puts them first when it doesn't and drops the label's parts they already say, and `spaced`, which puts a space between a control's parts so they read apart; the Map's glyphs are `aria-hidden`); text keeps 4.5:1 contrast in both themes (the Map's light-theme status colours were darkened for it, weekend days in Today are italic rather than faded, and blocked task rows are muted text rather than a faded row); the Map never fades text: "last touched" fades only the status colour (`--scf`: the bar and the dot; an area's name has a bar in the text colour that fades the same way), and an item outside the lens gets muted text and a faint colour; Plan's empty cells are muted text, never faded (one under an unnamed pillar is dotted); a scrolling panel with no controls (Help) takes focus; a `role=tablist` keeps one Tab stop and moves with the arrow keys: the note tabs (the open tab is the Tab stop; arrows, Home and End switch, Enter goes to the text, Delete closes) and Search and Ask (with Home and End); focus goes back to what opened the lightbox, or to the Waiting search box when a list thumbnail opened it |
| boot | Opening animation, then `claude.use("desktop")`, window options, menu, permissions, global shortcut |

## 3. Filing ("File now")

1. Reads `skills/skill-process-inbox.md` from the vault. If it's missing, filing is unavailable.
2. Lists what's waiting (`INBOX.md` lines and `inbox/` files) and stops if nothing is.
3. Calls Claude through `sample` with Cairn's own instructions, then your rules for File now
   (Settings › Your wording, if any, labelled as yours), then the skill, in **unattended mode** (no
   questions; unclear items go under `## Needs you`), and these tools:

   | Tool | Guard rails |
   |---|---|
   | `read_file`, `list_dir`, `search_notes` | Paths go through `vaultRel`: relative to the vault root, no `..`, `.` or empty segments, no absolute or `~` path, scheme, backslash or control character; no dot-folder but `.raw/` (`noRead`); `read_file` returns 20000 characters at a time, and a longer file is read in parts with `offset` |
   | `write_file` | `.md` only, at most 1 MB; never (in any letter case) in `wiki/mirrors`, `archive`, `skills`, `templates`, `scripts` or a dot-folder, and never a `CLAUDE.md`, `AGENTS.md` or `GEMINI.md` (`noWrite`). An existing file must have been read in this run, and must still be as Claude last read or wrote it: a capture that landed in `INBOX.md` mid-run, or an edit in Obsidian, makes the call fail with "read it again". A file longer than one `read_file` part must have every part read first. So nothing is written over unseen text. The prompt says to keep every image embed, exactly as written, with the text it came with |
   | `move_to_raw` | Only from `inbox/` to `.raw/`; never overwrites; nothing is ever deleted |
   | `run_script` | Only `build-index` or `normalize-tags` |
   | `add_todoist_task` | Only when the Todoist connector is available; a project that doesn't match goes to the Inbox, and the result says so. `part_of` (a goal or area) files it by the life map instead; `labels` only from those that exist |

4. Before the first write to any file, its content is snapshotted (or it's marked as created),
   so **Undo** restores every file, moves created ones to the Trash and moves archived files back, while
   keeping anything captured after the run. Todoist tasks can't be undone from the app.
5. With **Before and after File now** on (Settings, off by default), `runHook("before")` runs your
   command in the vault folder after the skill and the inbox are read and before Claude is called or
   anything is written; if it fails (a non-zero exit, the vault folder missing, or stopped by the
   two-minute limit or a signal), File now stops unless you ticked "File anyway". `runHook("after")`
   runs once the run ends, stopped or not. Each output goes into a card in Agent (`hookCard`); the
   report's text, which the agent may send to Claude later, has only the one-line result.
6. After a successful run, if the vault has `scripts/run-lint.py`, Cairn runs it itself (no AI,
   so a clean vault costs nothing). Problems become one `· cairn · Health check:` line under
   `## Needs you`, never a second one, and Undo takes it away with the run.
7. **Life map.** The prompt lists the vault's areas, goals and projects (none under `cairn: exclude`).
   The filer may set `part_of` on a note it creates, and link tasks with `🆔`/`⛔` where a capture
   clearly says one waits on another. Each is logged in `wiki/log.md` (`- part_of: …`,
   `- task link: …`) and can be undone from the Audit tab.
8. **Checklists.** With Todoist connected, after a successful run Cairn collects the `- [ ]`
   lines the run added to `wiki/notes` and `wiki/mocs` (a line-by-line diff against the
   snapshots; code blocks skipped). One more Claude call sees only those numbered lines (each with the goal and area its note sits under), the
   Todoist project and label names, What goes to Todoist from Settings (if set) and the skill, and has two tools: `send_to_todoist` (project, date,
   priority, labels per line) and `keep_in_note` (with a reason). Code adds each sent task with a link
   back to its note, uses a line's `📅` date, and marks the line `(in Todoist DATE)`, leaving it open. A line
   sent without a project goes to its area's project and its goal's section.
   The filing call is told to leave checklists alone, so nothing is sent twice. Lines with `🆔`
   or `⛔` stay in their note, since they're part of a chain of tasks. Claude decides;
   code finds, sends and marks.
9. **Todoist read-back.** With Todoist connected, after filing (or on its own when nothing is
   waiting), `tdReadBack` reads what was completed since the last sync, at most the last 14 days:
   `find-completed-tasks` for finished one-off tasks (with their section) and `find-activity`
   (completed events by you, from `user-info`) for every completion, including each occurrence of
   a recurring task. An activity event for a task that isn't among the completed tasks is a
   recurring occurrence. No Claude call: matching is exact, and what it can't place is listed.

   | Completion | Matched by | Written |
   |---|---|---|
   | From a note | The task's description links back to the note (`obsidian://…&file=`), else its text is exactly one `(in Todoist DATE)` line in the vault | That line ticked `- [x] … ✅ DATE`; `- DATE: Done: text (from [[Note]])` on its hub, else its goal, else its area |
   | Born in Todoist | Its project names an area (title or alias, emoji ignored), its `🎯` section a goal under it (as when sending) | `- DATE: Done: text (Todoist)` in the goal's `## Log`, else the area's |
   | Recurring | Its project names an area | One line per area per ISO week, `- 2026-W51: Workout 3 · Reading 2`, counts updated in place |

   Entries go in date order (newest first). No area means **unmatched**: nothing written, and listed
   in the report **once**. The completion's project and text go into `quiet` in the sync file, so a
   later completion of the same task (a recurring task in the Todoist Inbox, say) is counted ("1
   unmatched (3 more seen before)") instead of listed again. A card in the report, **Show again**,
   lists the hidden ones and takes that run's tasks out of `quiet` (`tdShowAgain`, which changes only
   that part of the file, outside the run's snapshot), so the next completion of each is listed
   again. Undoing the run keeps them out of `quiet`. Completions already read stay in `seen`:
   nothing is read twice.
   A note, goal or area under `cairn: exclude`, or a project named like an
   excluded hub, is never written to. Every write goes through the run's snapshot, and so does
   `wiki/meta/todoist-sync.json`, which keeps the sync cursor and the task and occurrence ids already
   logged (in the vault, so a second machine doesn't log them again). Running it twice logs
   nothing new; Undo takes the writes and the ids back together, so the next run logs them again.
   The report reads "Todoist: 4 completions logged, 1 note ticked, 2 unmatched (1 more seen before)". On Todoist's free
   plan the activity log keeps 7 days, so recurring occurrences older than that aren't counted.
   Days are taken in the Todoist account's time zone (`user-info`), else this computer's.

   **Routines.** Just before the read-back, `tdRoutines` gives each `🔁` routine of an active
   Harada chart one recurring task (`add-tasks` through `tdAdd`, with the routine's recurrence as
   the due string, the area's project and the goal's section) and marks its line
   `(in [Todoist](https://app.todoist.com/app/task/ID) DATE)` before the `🔁` (`NA_TDID` reads the
   id; `NA_TD` reads both forms, so `naClean` drops either). Later runs compare each linked line
   with `wiki/meta/todoist-routines.json`: a new name or recurrence goes out through `update-tasks`
   (only for tasks Cairn made: a mark whose id it didn't record is followed for ticks, marked
   `adopted`, and never changes the task). One run makes at most 10 routine changes (new tasks,
   renames, new recurrences); the rest wait;
   a task whose line has left every active chart is never deleted, but gets one Needs you line with
   its link (`needsAdd`; skipped while that link is in `INBOX.md`, and the record is dropped once
   it's in `wiki/log.md`, done or dismissed). That file is written outside the run's snapshot, since
   Undo can't take a Todoist task back: after an Undo, an unmarked routine is linked again to its
   task (same note, same name) instead of getting a second one. In the read-back, a completion of one of
   those tasks ticks that day's daily note through `dySetRoutine`, creating the note from the
   template (`writeDay`, through the snapshot); a day already ticked is left alone, and the
   occurrence's id in `seen` keeps a second run from reading it again. Those completions skip the
   area's weekly line. The report adds "Routines: 2 added to Todoist, 1 renamed there" and
   "3 routine days ticked (2 already were)". It's one way: ticking in Cairn completes nothing in Todoist.
10. Nothing runs on a schedule: the inbox is filed only when you press File now, so an inbox
   with items in it always means "not filed yet", never "a run failed". Asking Claude in chat
   to "process my inbox" follows the same skill.

**Evals.** `evals/file-now/` holds 18 invented captures with where each should land (and its links,
`part_of` and tasks), a runner that files each in a fresh copy of the vault kit with the locally
installed Claude Code, and a scorer; see its [README](../evals/file-now/README.md).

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
- No whole-file write goes over text it hasn't seen. Saving a note edited in a capture tab checks
  the file against the text it was opened with and asks before writing over a change made
  elsewhere; File now's `write_file` refuses a file that changed since Claude read it, or that is longer than the parts of it Claude has read; line edits
  (ticks, drops, task edits, Plan cells) re-read the file and fail if their line changed. Undo
  of a saved edit takes out only that save's change.
- Next actions, the life map, Plan (with its Today section) and File now's Todoist read-back are the only places the app edits notes without Claude. Ticking
  or dropping a task re-reads the file, changes only that exact task line (and fails if the line
  changed), and a tick adds one entry to the hub's `## Log`. The life map can also change one
  frontmatter property (`status`, `due`, plus `updated`), add one task line, change one task line's
  words or `📅` date (keeping its other marks), or create a goal or project note, each logged in
  `wiki/log.md`. Next actions can change a task line's words or date the same way. A photo in `inbox/` given words on the Waiting tab is moved to `wiki/assets` and gets one `INBOX.md` line, with Undo. The Audit tab's orphan list adds one `- [[Note]]` line under another note's `## Related`, logged under `## DATE · orphans`, with Undo. Plan changes one line of a chart note at a time (an action, a pillar heading, a form field, a milestone, `due`), adds lines Claude suggested only when you accept them, and can add `harada: true` and the form sections to a goal or create a goal note. The weekly review creates `daily/YYYY-Www.md` once, never over an existing note, with Undo. Plan's Today writes only its own lines into `daily/YYYY-MM-DD.md` (energy, top 3, the end-of-day answers, routine ticks under `## Routines`), makes a missing day's note from the vault's template, and never touches the note's other sections. All of them write only `.md` outside the read-only
  folders and offer Undo, except the photo move: it renames one jpg, png or heic from `inbox/` into
  `wiki/assets` (a new name if one is taken, never over a file), with Undo. The read-back ticks only a line that matches exactly, adds `## Log` entries,
  updates one weekly line per area, ticks routine days under `## Routines` in daily notes, and writes `wiki/meta/todoist-sync.json`, all inside File now's snapshot. A report's **Show again** button rewrites only that file's `quiet` part, outside the snapshot (it waits while File now runs, and when a run is undone, tasks shown again stay out of `quiet`). The routine sync adds a Todoist mark to a routine's line in its chart note (inside the snapshot), one Needs you line per routine that left the chart, and `wiki/meta/todoist-routines.json` (outside it). In Todoist it only adds a routine's task or changes that task's title or recurrence; it never deletes one.
- Every `desktop.fs` call that isn't a read (write, `mkdir`, `rename`, `copyFile`, `rm`, …) and every
  `shell` call goes through `guardDesktop`, which refuses any path that isn't inside the vault
  folder before it reaches the disk. Paths from note text,
  model output or tool inputs go through `vaultRel` first.
- Claude's writes are confined to Markdown in allowed folders, snapshotted, logged in
  `wiki/log.md` with a reason, and undoable. A File now run writes files of at most 1 MB and adds
  at most 15 Todoist tasks from captures and checklists and 10 routine changes; every new Todoist task
  is checked in `tdAdd` (one line, at most 500 characters), and the routine sync changes only tasks
  Cairn made.
- Captured text, clippings, notes and Todoist text are data: every prompt that lets Claude read
  them says so (`DATA_RULE`), and the limits above hold whatever the model does.
- The agent asks for approval on every write. Ask mode is read-only.
- Shell access is limited to fixed commands (`open` for `obsidian://` and `https://` links,
  `pbpaste`, `lsappinfo`, `osascript -e 'the clipboard as «class PNGf»'` for image capture, the two vault scripts, and `scripts/run-lint.py` when the vault has one),
  plus, only when you turn it on, your own command before and after File now (Settings › Before and
  after File now, `runHook`). That command comes only from Settings, never from a note or Claude;
  one that obviously uses the network is refused, and it's off by default.
  The vault folder and links are quoted as single shell words (`shq`). [SECURITY.md](SECURITY.md)
  has the audit, what was fixed and the risk that's left.
