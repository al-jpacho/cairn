# Syncing the app

Cairn is developed as a single file outside this repo. To bring a new build in:

```sh
python3 tools/sync_app.py /path/to/working/index.html
git diff --stat app/index.html
git commit -am "Sync app: <what changed>"
```

The script applies the substitutions in `REPLACE`, then refuses to write if any term in
`BLOCK` is left. When it refuses, add a rule for the new term rather than editing
`app/index.html` by hand, so the next sync stays clean.

## Screenshots

`tools/screenshots/` injects a demo vault and stand-ins for the Claude APIs
(`fake-vault.js`) into the app, then drives it with Playwright and headless Chrome:

```sh
pip install playwright
python3 tools/screenshots/shoot.py   # every page → docs/images/screens/*.png
python3 tools/screenshots/gif.py     # intro.gif and file-now.gif (needs ffmpeg)
```

Chrome runs with SwiftShader so the WebGL logo and the 3D graph render headless. The scripts
expect Chrome at `/usr/bin/google-chrome`; change `executable_path` if yours is elsewhere.
