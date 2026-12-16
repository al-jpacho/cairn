# Setup

## Requirements

- macOS (the app uses `open`, `pbpaste` and `lsappinfo`, and macOS window behaviour)
- The Claude desktop app, signed in, with artifact apps available
- An Obsidian vault
- Python 3 on your `PATH` (for the vault scripts)
- Optional: the Todoist connector in Claude, for `/task` items and dated reminders

## 1. Prepare the vault

Copy the contents of `vault-kit/` into the root of your vault. It won't overwrite your notes;
it adds:

```
INBOX.md                 capture inbox
inbox/  .raw/            long captures, and their archive after filing
skills/skill-process-inbox.md
scripts/build-index.py  scripts/normalize-tags.py
templates/               note templates
wiki/notes/              knowledge notes (flat; tags carry the topic)
wiki/mocs/               hubs and Maps of Content (created by build-index.py)
wiki/meta/tags.md        tag vocabulary
wiki/meta/hubs.json      which tags belong to which hub
wiki/log.md  wiki/hot.md
```

Then edit `wiki/meta/hubs.json` and `wiki/meta/tags.md` for your own projects and topics, and
build the index once:

```sh
cd "/path/to/your vault"
python3 scripts/build-index.py
python3 scripts/normalize-tags.py        # dry run: shows what would change
```

If you already keep notes elsewhere in the vault, move them into `wiki/notes/` or adjust the
paths in the skill and scripts. See [VAULT-CONVENTIONS.md](VAULT-CONVENTIONS.md).

## 2. Install the app

1. Open `app/index.html` in the Claude desktop app as an artifact (ask Claude to publish the
   file as an artifact, or upload it).
2. From the artifact menu choose **Install as app**. Opened in the browser or as an artifact
   preview, Cairn only shows an install banner.
3. On first launch, allow the permissions it asks for (files, global shortcut, menu bar).

## 3. Configure

Open **Settings** (`⌘,`):

| Setting | Default | Notes |
|---|---|---|
| Vault folder | `~/Documents/Obsidian Vault` | The folder that contains `INBOX.md` |
| Global shortcut | `⌥⇧N` | Two modifiers and a key. Control+Option chords are reserved by VoiceOver |
| Source tag | `desktop` | Written on every line, so the log shows where captures came from |
| Accent, theme, logo, opening animation | | Cosmetic |

`⌘/` shows every shortcut and convention.

## 4. File on demand

Filing happens when you press **File now** (`⌘⇧F`), in the inbox hub or from anywhere in the
app. It runs `skills/skill-process-inbox.md` in unattended mode, then rebuilds the index and, if
the vault has `scripts/run-lint.py`, runs that health check; the whole run can be undone. There is no scheduled run: captures wait in `INBOX.md` and
`inbox/` until you file them, so you can always tell "nothing to file" from "not filed yet".

You can also ask Claude in chat (Cowork or Claude Code, in the vault folder) to
"process my inbox"; it follows the same skill.

## 5. Other capture sources

Anything that can append a line to `INBOX.md` in the format
`- YYYY-MM-DD HH:mm · source · text` is a capture source: an iOS Shortcut writing to the
synced vault, a web form, or Claude itself ("note that …"). Use a different `source` for each
so the log and stats can tell them apart.

## Troubleshooting

- **"INBOX.md not found"**: the vault folder in Settings is wrong.
- **"Can't find skills/skill-process-inbox.md"**: copy `vault-kit/skills/` into the vault.
- **Filing or Ask says Claude isn't available**: Claude access wasn't granted to the app, or
  you're running the page outside the installed app.
- **Shortcut doesn't register**: pick a chord another app isn't using.
