# Working on Cairn

Read [docs/WORKFLOW.md](docs/WORKFLOW.md) before changing anything: branches, Conventional
Commits with no trailers, rebase-merged PRs, and the rule that docs and screenshots change in the
same PR as the code.

- **Anything on screen changed?** Retake the screenshots and GIFs with `tools/screenshots/`
  (setup in [docs/SYNCING.md](docs/SYNCING.md#screenshots)), commit every image that changed, look
  at them first, and add a shot for any new view.
- **Behaviour changed?** Update the docs that describe it: the table in
  [docs/WORKFLOW.md](docs/WORKFLOW.md#keep-docs-and-screenshots-in-step) says which.
- **`app/index.html`** is one file, split by `// ---------- section ----------` comments;
  [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) maps them. Check the module with
  `node --check` on the extracted `<script type="module">`, and run
  `python3 tools/sync_app.py app/index.html --check` (the personal-details check CI runs).
- The `<script id="cm6">` block in `app/index.html` is CodeMirror 6, built by
  `tools/vendor/codemirror/build.py` (see [docs/SYNCING.md](docs/SYNCING.md#codemirror)). Never edit it by hand.
- Never commit real vault content, personal names, paths or email addresses.
