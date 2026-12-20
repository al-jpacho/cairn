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
(type, ⌘Z, save a line and Undo it), every inbox hub tab, Next actions (tick and Undo), Recent changes (undo a save and a tick from there; a changed note blocks Undo; two orphan links undone from the list; a File now run refused after a file changed; Plan's own Undo after one from the list), the Audit tab's orphan list (link a note and Undo), the weekly review (write it and Undo), Plan with
Today (tick a routine day and Undo), every Map view and lens (tick a task from an area and Undo; edit a task in place, move one on the
Board and add one from it, each with Undo),
every graph lens (Path between notes too) and 3D, Agent (ask for a write, Approve it, Undo it),
Search and Ask, Stats, Settings and Help. A step that writes checks the demo vault changed and that
every file is back as it was after Undo. Any console error or uncaught exception, while a page loads or during its step, fails that step
and the run. The page makes no network requests: the web fonts get an empty answer, so the test
runs offline. After a write or an Undo it waits up to 5 s for the files to settle, not a fixed time.
It takes under a minute and CI runs it as the `smoke` job.

```sh
CAIRN_CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" /tmp/cairn-shots/bin/python tools/smoke/smoke.py
```

Without `CAIRN_CHROME` it uses `/usr/bin/google-chrome`, else Playwright's own Chromium (after
`playwright install chromium`). The clock, time zone and locale are pinned as for the screenshots,
so a run gives the same result on any day.
