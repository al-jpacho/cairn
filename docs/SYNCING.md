# Syncing the app

Cairn is developed as a single file outside this repo. To bring a new build in (until the installed
copy's personal wording has moved into Settings › Your wording; after that a release is one
whole-page publish of the release's `app/index.html`, see
[WORKFLOW.md](WORKFLOW.md#how-app-changes-flow-today)):

```sh
python3 tools/sync_app.py /path/to/working/index.html
git diff --stat app/index.html
git commit -am "Sync app: <what changed>"
```

The script applies the substitutions from a private scrub file, then refuses to write if any
blocked term is left. The scrub file holds the personal terms themselves, so it is never
committed: keep it at `tools/scrub.local.json` (gitignored), pass `--scrub PATH`, or set
`CAIRN_SCRUB_JSON`. CI reads it from the `CAIRN_SCRUB_JSON` repository secret. When the script
refuses, add a rule to the scrub file (and update the secret) rather than editing
`app/index.html` by hand. Generic checks for home paths and personal email addresses always run.

## CodeMirror

The capture box is CodeMirror 6, carried inline in `app/index.html` as `<script id="cm6">`.
To update it, change the pinned versions in `tools/vendor/codemirror/package.json` (a release
at least two weeks old), then:

```sh
cd tools/vendor/codemirror && npm install --package-lock-only && cd -
python3 tools/vendor/codemirror/build.py     # npm ci + esbuild, rewrites the cm6 block
```

Commit `package.json`, `package-lock.json` and `app/index.html` together. Never edit the block by
hand; what the app uses from CodeMirror is listed in `tools/vendor/codemirror/entry.js`.

## Screenshots

`tools/screenshots/` injects a demo vault and stand-ins for the Claude APIs
(`fake-vault.js`) into the app, then drives it with Playwright and headless Chrome:

```sh
python3 -m venv /tmp/cairn-shots && /tmp/cairn-shots/bin/pip install playwright
/tmp/cairn-shots/bin/python tools/screenshots/shoot.py   # every page → docs/images/screens/*.png
/tmp/cairn-shots/bin/python tools/screenshots/gif.py     # intro, file-now and full-screen-cairn GIFs (needs ffmpeg)
```

A virtual environment keeps Playwright out of the system Python (macOS's Homebrew Python refuses
a plain `pip install`). The scripts use the Chrome you point them at, so there's no need to run
`playwright install`.

Chrome runs with SwiftShader so the WebGL logo and the 3D graph render headless. The scripts
expect Chrome at `/usr/bin/google-chrome`; set `CAIRN_CHROME` if yours is elsewhere, for example
on macOS:

```sh
CAIRN_CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" /tmp/cairn-shots/bin/python tools/screenshots/shoot.py
```

The demo vault is dated late November 2026, so `fake-vault.js` pins the page clock to
1 Dec 2026 23:30 and the scripts fix the time zone (`Europe/London`) and locale (`en-US`). The
streak, "this week", the heatmap and "N months ago" come out the same whatever day you run them.
If you add dated demo data, keep it on or before 1 Dec 2026.

## Smoke test

`tools/smoke/smoke.py` builds the same demo page as the screenshots and walks the app: Capture
(type, ⌘Z, save a line and Undo it), the inbox hub's five tabs, Today's Next actions (only what's due, then every task; tick and Undo), photos in `inbox/` (two Adds clicked together each get their line, each Undo puts its photo and its words back, a double Enter leaves a photo added, a double-click on the second photo's Add or on the first Undo changes that photo only, a redraw while an Add runs on a slowed disk keeps every row where it was, and of two photos named `image.png` Enter undoes only the one just added), the clipboard image shortcut, the Audit tab's orphan list (link a note and Undo), the weekly review on Today (write it and Undo), Today's
check sheet (every active chart's routines, grouped by chart, and top 3 suggestions from each; no finished chart; tick a routine day and Undo), Today's Top 3, Next 3 and Also today (the Next up chip, ⌥↑, a pick that's
already on another list, picks to a note without the new headings landing in order; each with Undo),
Plan (`⌥8` opens the overview of active charts with a card in focus; Show finished; arrows and `↵` open one chart, which
`cairn.plan` remembers; space ticks an action and Undo; Escape goes back to its card, then to Capture; `⌥8` again lands on
that card; New chart and Cancel), every Map view and lens (tick a task from an area and Undo; edit a task in place, move one on the
Board and add one from it, each with Undo),
every graph lens (Path between notes too) and 3D, Agent (ask for a write, Approve it, Undo it),
Search and Ask, `⌥1–8` from Capture, Graph, Map and Stats (⌥3 and ⌥7 land on Today's Next actions and weekly review,
⌥8 on Plan; the keys are left alone in the capture box, search and the agent when they type a character, as on a Mac),
Today (`⌘D` from a view and back; its three cards and no chart; the weekly review card open while unwritten, closed on a
Tuesday once written, open on a Monday with the clock pinned to 30 Nov through `window.__pin`; Last 7 days on Stats;
`⌘D` in mini mode leaves it and Today opens after the reload, as does `⌘K`'s All next actions, which
lands on every task, and `⌘K`'s Plan opens Plan; with no chart, Today's check sheet points to Plan and Plan's new-goal box
takes the focus from `⌥8` but not on a redraw; on a Mac, Ctrl-D is left to the text box and only `⌘D` opens Today; All next actions
while Today shows draws every task at once, and ⌥3 or leaving Today goes back to what's due; Escape goes
back to Capture, also with nothing focused, but not on a held key's repeats or over the File now screen, and
holding it never hides the window), Go to rows in `⌘K` (`today`,
`plan`, `kanban`, `weekly review`, `go to stats`, `settings`, and `graph` from over the hub; `↵` stays on the
top note for a partial word, after a chip, for `now` (but not `go to now`), for `routines` and for a
note titled "Open questions"; `↵` straight after reopening while the index is read; arrows into the
notes; none for a filter or in Ask), Stats, Settings and Help. The accessibility step runs axe-core (from the
`axe-playwright-python` package, which carries it) in the dark and the light theme on: Capture
(and, in the dark theme, with two note tabs), each inbox hub tab as it opens (Waiting with two photos waiting for their words), the five Map views,
the Map's All, Now, Neglected and This week lenses, an area with its panel and a panel with blocked tasks, the Graph's default lens, Agent, Stats and its Last 7 days,
Settings, Help, Search with results, Search with Go to rows and Search with `/img` (thumbnails in the results), and each of
Today's three cards scrolled into view, Plan's overview (with Show finished) and one chart. It fails on any violation axe rates serious or critical,
colour contrast included. The Map's arrows are an SVG laid over its text, which leaves axe unable to
read the colours under it (it calls contrast "incomplete" and passes), so the step hides that SVG
while it checks the Map. axe checks contrast only for what is on screen, so a state whose text sits
below the fold (Today's cards, Stats' Last 7 days) is scrolled into view first. Known and not covered yet, all also on main: a search list long enough to scroll (`#sList`) and a
capture box longer than the window fail axe's `scrollable-region-focusable`, and Tab can leave the
Help and Search overlays for the page behind them. It doesn't visit every state (graph lenses, Ask answers, Plan's cell
editor, written reviews): a new view or state worth guarding needs adding to its list. A step that writes checks the demo vault changed and that
every file is back as it was after Undo. Any console error or uncaught exception, while a page loads or during its step, fails that step
and the run. The page makes no network requests: the web fonts get an empty answer, so the test
runs offline. After a write or an Undo it waits up to 5 s for the files to settle, not a fixed time.
It takes about a minute and a half and CI runs it as the `smoke` job.

```sh
/tmp/cairn-shots/bin/pip install playwright==1.66.1 axe-playwright-python==0.1.10   # once
CAIRN_CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" /tmp/cairn-shots/bin/python tools/smoke/smoke.py
```

Without `CAIRN_CHROME` it uses `/usr/bin/google-chrome`, else Playwright's own Chromium (after
`playwright install chromium`). The clock, time zone and locale are pinned as for the screenshots,
so a run gives the same result on any day.
