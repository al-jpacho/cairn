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
