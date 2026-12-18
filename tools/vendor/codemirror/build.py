#!/usr/bin/env python3
"""Build the CodeMirror 6 bundle and write it into app/index.html.

Cairn ships as one HTML file that has to work offline, so CodeMirror is carried inline in a
<script id="cm6"> block (as window.CM), not loaded from a CDN. The versions are pinned in
package.json and package-lock.json next to this file.

Usage: python3 tools/vendor/codemirror/build.py   (needs Node and npm)
"""
import json, re, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP = HERE.parent.parent.parent / "app" / "index.html"

subprocess.run(["npm", "ci", "--silent"], cwd=HERE, check=True)
js = subprocess.run(["npx", "esbuild", "entry.js", "--bundle", "--minify", "--format=iife", "--global-name=CM",
                     "--target=es2020", "--legal-comments=none", "--log-level=error"],
                    cwd=HERE, check=True, capture_output=True, text=True).stdout.strip()
lock = json.loads((HERE / "package-lock.json").read_text())["packages"]
vers = ", ".join(f"{n} {lock['node_modules/@codemirror/' + n]['version']}" for n in ("state", "view", "commands"))
banner = (f"/*! CodeMirror 6 ({vers}), MIT License, Copyright (C) 2018-2021 by Marijn Haverbeke and others. "
          f"Built by tools/vendor/codemirror/build.py: do not edit by hand. */")
js = js.replace("</script", "<\\/script")
block = f'<script id="cm6">{banner}\n{js}\n</script>'
html = APP.read_text()
new, n = re.subn(r'<script id="cm6">.*?</script>', lambda m: block, html, count=1, flags=re.S)
if not n:  # first build: put it just before the app's module
    new = html.replace('<script type="module">', block + '\n<script type="module">', 1)
APP.write_text(new)
print(f"wrote {len(block)//1024} KB of CodeMirror into {APP.relative_to(HERE.parent.parent.parent)} ({vers})")
