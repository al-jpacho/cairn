# Syncing the app

Cairn is developed as a single file outside this repo. To bring a new build in:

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

## Screenshots

`tools/screenshots/` injects a demo vault and stand-ins for the Claude APIs
(`fake-vault.js`) into the app, then drives it with Playwright and headless Chrome:

```sh
pip install playwright
python3 tools/screenshots/shoot.py   # every page → docs/images/screens/*.png
python3 tools/screenshots/gif.py     # intro.gif and file-now.gif (needs ffmpeg)
```

Chrome runs with SwiftShader so the WebGL logo and the 3D graph render headless. The scripts
expect Chrome at `/usr/bin/google-chrome`; set `CAIRN_CHROME` if yours is elsewhere, for example
on macOS:

```sh
CAIRN_CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" python3 tools/screenshots/shoot.py
```

The demo vault is dated late November 2026, so `fake-vault.js` pins the page clock to
1 Dec 2026 23:30 and the scripts fix the time zone (`Europe/London`) and locale (`en-US`). The
streak, "this week", the heatmap and "N months ago" come out the same whatever day you run them.
If you add dated demo data, keep it on or before 1 Dec 2026.
