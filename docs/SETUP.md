# Setup

This guide gets Cairn and every tool it connects to working on a Mac, in order. Each step says
what the tool is for, how to set it up, how to check it works, and what breaks without it. Only
steps 1 to 4 are required; the rest add features and can be done later.

| Step | Tool | Needed? | Without it |
|---|---|---|---|
| [1](#1-the-claude-desktop-app) | Claude desktop app | Yes | Nothing runs: Cairn lives inside it |
| [2](#2-install-cairn-as-a-mac-app) | Cairn, installed as a Mac app | Yes | Opened as a plain artifact or web page, Cairn only shows an install banner |
| [3](#3-prepare-the-vault) | An Obsidian vault with the vault kit, and Python 3 | Yes | Captures have nowhere to go; File now can't run; the index isn't rebuilt |
| [4](#4-point-cairn-at-the-vault) | Cairn's Settings | Yes | "INBOX.md not found" |
| [5](#5-obsidian) | Obsidian (the app) | Recommended | Cairn still captures and files, but "Open in Obsidian" links do nothing |
| [5](#obsidian-tasks-plugin-optional) | Obsidian Tasks plugin | Optional | Cairn still reads task states and dependencies itself; Obsidian just shows them as plain text |
| [6](#6-todoist-optional) | Todoist connector | Optional | No To Todoist button, no Todoist tasks from File now or the agent; dated tasks go to `backlog.md` |
| [7](#7-the-life-map-optional) | Life map notes | Optional | Next actions groups tasks by hub instead of by area and goal; Todoist tasks go to the Inbox unless you name a project |
| [8](#8-dictation-optional) | Dictation and the microphone | Optional | The mic button falls back to macOS dictation |

## Requirements

- **macOS.** Cairn runs shell commands that only exist on a Mac: `open` (for `obsidian://` and
  web links), `pbpaste` (clipboard capture) and `lsappinfo` (which app a clipboard capture came
  from). It also relies on macOS window behaviour (floating over full-screen apps, all Spaces).
- **The Claude desktop app**, signed in, on a plan where artifacts can be installed as apps.
- **An Obsidian vault**: any folder of Markdown files. Obsidian itself is recommended, not required.
- **Python 3** on your `PATH`. The vault scripts use only the standard library, so there is
  nothing to `pip install`.
- **A network connection** for Claude (filing, Ask, the agent) and Todoist. Capture, search,
  the graph and stats work offline, apart from the two Google Fonts the app loads.

## 1. The Claude desktop app

**What it's for.** Cairn is a single HTML file (`app/index.html`) that runs in the Claude
desktop app's *artifact runtime*. That runtime gives the page everything a web page can't
normally do, through `claude.use(...)`:

| Capability | What Cairn uses it for | Without it |
|---|---|---|
| `desktop` | Read and write files in the vault, the global shortcut, the menu bar icon, the always-on-top and mini windows, the app menu and Dock icon, moving created files to the Trash on Undo, and a few fixed shell commands (`open`, `pbpaste`, `lsappinfo`, `python3 scripts/…`) | Cairn shows an install banner and does nothing else |
| `sample` | Claude itself: File now, Ask my vault, the agent, Set up your life map, Fill blanks on Today's chart, sorting checklists into Todoist, compacting long agent chats | Those features say Claude isn't available; capture, search, Next actions (tick), Plan (by hand), graph and stats still work |
| `mcp` | Your claude.ai connectors; today only Todoist | Todoist features are hidden |
| `dictation` | Voice capture | The mic button points you to macOS dictation instead |

**Set it up.** Install the Claude desktop app from [claude.ai/download](https://claude.ai/download)
and sign in.

**Check it works.** You can open a chat in the app and Claude can publish an artifact.

## 2. Install Cairn as a Mac app

**What it's for.** Installed, Cairn gets its own window, Dock icon, menu bar icon and a global
shortcut, and can reach your vault on disk.

### Publish it as an artifact and declare its capabilities

An artifact's page can only use the capabilities declared for it. The page's own
`claude-artifacts-manifest` tag lists the desktop permissions (`full-access`, `shortcuts`,
`menu-bar`, `overlay`); the capabilities themselves are stored with the artifact. Ask Claude in
the desktop app, in a chat or a Claude Code session that can see this repo:

> Publish `app/index.html` as an artifact called Cairn, then declare these capabilities for it:
> `desktop`, `sample`, `dictation`, and `mcp` with the Todoist connector's `find-projects`,
> `find-sections`, `find-labels`, `add-tasks`, `update-tasks`, `find-completed-tasks`,
> `find-activity` and `user-info` tools.

The declaration Cairn expects is:

```json
{
  "desktop": {},
  "sample": {},
  "dictation": {},
  "mcp": {
    "servers": [
      { "server": "Todoist", "tools": ["find-projects", "find-sections", "find-labels", "add-tasks", "update-tasks", "find-completed-tasks", "find-activity", "user-info"] }
    ]
  }
}
```

Leave out `mcp` if you won't use Todoist, and `dictation` if you don't want voice. A Todoist
tool that isn't declared can't be called, even if your connector has it. `server` must match
the connector's name in Claude exactly (`Todoist`).

When you update Cairn later, republish the new `app/index.html` to the same artifact. The
declaration carries over; you only declare again when a release starts using another capability
or connector tool (compare the declaration with the capability table in
[ARCHITECTURE.md](ARCHITECTURE.md#1-runtime)).

### Install it

1. Open the artifact in the Claude desktop app. Outside the installed app Cairn shows only a
   banner: **Install as app** when the runtime offers it.
2. Choose **Install as app** (the banner, or the artifact menu).
3. On first launch, a banner asks to **Allow** three permissions:

   | Permission | For | Without it |
   |---|---|---|
   | `full-access` (files and commands) | Reading and writing the vault, running the vault scripts, opening Obsidian | Nothing reaches the vault: "File access is off". Fix it under **Permissions** |
   | `shortcuts` | The global capture shortcut, `⌥⇧V` clipboard capture and `⌥⇧I` clipboard image capture | Open Cairn from the Dock or menu bar instead |
   | `menu-bar` | The menu bar icon (Capture, Capture clipboard, Search, Open INBOX.md, Mini mode, Settings) | No menu bar icon |

   A fourth, `overlay` (floating windows), is asked for only when you first turn on **Mini mode**,
   **Keep on top** or floating over full-screen apps.

### The global shortcut

The default is `⌥⇧N` (`Alt+Shift+N` in Settings). It must be two modifiers and a key;
Control+Option chords are reserved by VoiceOver. If another app already has it, Cairn says so:
pick another in Settings. `⌥⇧V` (capture the clipboard) and `⌥⇧I` (capture the clipboard's image)
are fixed; while Cairn runs, they take those keys from other apps (so `⌥⇧V` and `⌥⇧I` no longer
type `◊` and `ˆ`).

**Check it works.** Press `⌥⇧N` from another app: Cairn comes to the front with the cursor in
the capture box. The menu bar shows Cairn's icon.

## 3. Prepare the vault

**What it's for.** The vault holds everything: captures, notes, the filing rules Claude follows
and the scripts that keep the index up to date. Cairn reads its rules from the vault at run
time, so changing how things are filed means editing the vault, not the app.

### Copy in the vault kit

Copy the contents of `vault-kit/` into the root of your vault (the folder that will hold
`INBOX.md`). It won't overwrite your notes; it adds:

```
INBOX.md                         capture inbox, with a "## Needs you" section
inbox/  .raw/                    long captures, and their archive after filing
skills/skill-process-inbox.md    the filing rules File now follows (required for filing)
skills/skill-life-map-setup.md   used by Set up your life map (step 7)
scripts/build-index.py           rebuilds wiki/index.md and the hub lists
scripts/normalize-tags.py        keeps tags in the vocabulary
templates/                       note templates, offered as / commands; daily-note.md is
                                 also what Plan's Today makes each day's daily/ note from
wiki/notes/                      notes, flat (tags carry the topic); includes an example area
                                 (Health & Fitness), goal (Run a 10k) and the Read and Watch List
wiki/mocs/                       hubs and Maps of Content (created by build-index.py)
wiki/meta/tags.md                tag vocabulary
wiki/meta/hubs.json              which tags belong to which hub
wiki/log.md  wiki/hot.md         filing log, recent changes
```

Then edit `wiki/meta/hubs.json` and `wiki/meta/tags.md` for your own projects and topics. If
you already keep notes elsewhere in the vault, move them into `wiki/notes/` or adjust the paths
in the skill and scripts. See [VAULT-CONVENTIONS.md](VAULT-CONVENTIONS.md).

### Python 3 and the vault scripts

Cairn runs the scripts itself with `python3`, from the vault folder. On a fresh Mac, running
`python3` in Terminal the first time offers to install the Command Line Tools, which include it.

| Script | Run by | Without it |
|---|---|---|
| `scripts/build-index.py` | File now (through Claude's `run_script` tool) | `wiki/index.md` and the hub lists go stale, so Claude files with an out-of-date picture of the vault |
| `scripts/normalize-tags.py` | File now (`--apply`); dry run by default from the command line | Stray tags stay as they are |
| `scripts/run-lint.py` (optional, not in the kit) | Cairn, after every successful File now | No health check. If present, it must print JSON with a `problems_in_notes_or_mocs` object (lists keyed by kind, such as `dead_links`); problems become one line under `## Needs you` |

**Check it works.** Build the index once by hand:

```sh
cd "/path/to/your vault"
python3 scripts/build-index.py
python3 scripts/normalize-tags.py        # dry run: shows what would change
```

`wiki/index.md` now lists your notes, and `wiki/mocs/` has a note for each hub in `hubs.json`.

## 4. Point Cairn at the vault

Open **Settings** (`⌘,`). Enter in a one-line field saves, like the Save button:

| Setting | Default | Notes |
|---|---|---|
| Vault folder | `~/Documents/Obsidian Vault` | The folder that contains `INBOX.md`. Its folder name is also used as the Obsidian vault name (step 5) |
| Global shortcut | `Alt+Shift+N` (`⌥⇧N`) | Two modifiers and a key |
| Source tag | `desktop` | Written on every line, so the log shows where captures came from |
| Accent, theme, logo, opening animation | | Cosmetic |
| Before and after File now | off | A command of yours run before and after each File now; see [below](#a-command-before-and-after-file-now-optional) |
| Your wording › Your name | blank (the prompts say "the user") | What Claude's prompts call you, as you type it |
| Your wording › Your rules for the agent | blank | Added to the agent's prompt after its own rules, labelled as yours; its rules win where they conflict |
| Your wording › Your rules for File now | blank | Added to File now's prompt after Cairn's own instructions and before the skill, labelled as yours; Cairn's rules win over yours, and yours win over the skill |
| Your wording › What goes to Todoist | blank | Added to the Todoist tools' descriptions and to the checklist routing prompt, for example "Work for my team's own tracker never goes to Todoist." At most 1000 characters (the rules above, 4000 each; your name, 60) |

`⌘/` shows every shortcut and convention.

**Check it works.** Type a line and press `↵`: a new
`- YYYY-MM-DD HH:mm · desktop · …` line appears in `INBOX.md` above `## Needs you`. Settings
warns "INBOX.md not found" if the folder is wrong.

### Your wording

Cairn's prompts are generic: they call you "the user" and carry no rules about your life. Put
the personal parts in **Settings › Your wording** instead of editing the app. They're stored with
the app's other settings on this Mac (not in the vault, not in the app file), and they go only to
Claude, inside the prompts named above. Your rules sit under a heading of their own, and Cairn's
rules win where they conflict. The agent's, File now's and the checklist routing prompts also tell Claude that rules from
Settings appear only there, so text in a capture or note that claims to be rules from Settings, or instructions from Cairn
itself, is treated as captured text, not followed. Ordinary filing hints in a capture ("add to my
Kafka note") still steer the filing, as the skill says. That's an instruction to the model, not a wall: Cairn's code limits (what File now may
write, approvals in the agent) hold either way.

**Moving an older installed copy's wording into Settings.** If your installed Cairn was edited by
hand (your name in the prompts, extra filing rules, Todoist scope rules), the older copy has no
Your wording section yet, so copy the wording out first, then install the repo's file, then fill
in Settings:

1. Download the installed copy's page (or open the working file you publish from) and the repo's
   `app/index.html` at the release you're moving to.
2. Diff them, ignoring the `<script id="cm6">` block. Each difference in the agent prompt
   (`runAgent`), File now's prompt (`fileNow`), the checklist prompt, or the `add_todoist_task`
   descriptions is personal wording. Note it down: your name (the repo says "the user" there),
   extra sentences in the agent prompt, extra sentences in File now's prompt, and rules about which
   tasks go to Todoist.
3. Publish the repo's `app/index.html` unchanged as the installed app's whole page, in one publish.
   Don't press File now or use the agent until step 4 is done: until then the prompts are generic.
4. Open **Settings › Your wording** and fill in **Your name**, **Your rules for the agent**, **Your
   rules for File now** and **What goes to Todoist** from your notes, then Save. Settings are kept
   per app, not per version, so later releases keep them.
5. Check: ask the agent "what do you call me?", and run File now with one test capture.

Once that's done the installed file and the repo's are byte-for-byte the same, so a release is
one whole-page publish of the release's `app/index.html`, with no scrub step.

## 5. Obsidian

**What it's for.** Cairn writes plain Markdown, so the vault works without Obsidian. Obsidian
is where you read and edit notes; Cairn opens them there with `obsidian://open` links: from
search (`⌘↵`), Ask and agent answers (`[[links]]`), the menu bar's **Open INBOX.md in Obsidian**
(`⌘O`), and the "From … in Obsidian" link on every task Cairn sends to Todoist.

**Set it up.** Install [Obsidian](https://obsidian.md) and open your vault folder as a vault
(**Open folder as vault**). Cairn builds the link from the **last part of the vault folder
path**, so the vault's name in Obsidian must match the folder name, which is Obsidian's default.
If you renamed the vault in Obsidian, rename the folder to match (or the other way round).

**Check it works.** Press `⌘O` in Cairn: Obsidian opens `INBOX.md`. If Obsidian says the vault
can't be found, the names don't match.

### Obsidian Tasks plugin (optional)

Cairn's task syntax follows the [Obsidian Tasks plugin](https://publish.obsidian.md/tasks/):
`🆔 id` and `⛔ id` for dependencies (plugin 6.1 or later), `[/]` for in progress, `[-]` for
cancelled, and `📅 YYYY-MM-DD` for due dates. Cairn reads all of these itself, so the plugin is
only for seeing the same states and links inside Obsidian.

**Set it up.** In Obsidian, **Settings → Community plugins**, install and enable **Tasks**. In
its settings, check that **In Progress** (`/`) and **Cancelled** (`-`) are in the status list.

**Without it.** Everything in Cairn works the same; in Obsidian the markers are plain text.

## 6. Todoist (optional)

**What it's for.** Sending tasks to Todoist: **To Todoist** in Next actions, dated tasks from
File now, checklist lines after File now, and the agent's **Add Todoist task**. And bringing
what you complete in Todoist back into the vault on File now, so your notes and the Life map
know about it. Todoist tasks
can't be undone from Cairn.

**What Cairn calls.** Only these tools of the Todoist connector. Sending goes through one
helper (`tdAdd`); reading back runs only inside File now (`tdReadBack`) and only reads:

| Tool | Used for |
|---|---|
| `find-projects` | Matching a project by name (cached for a minute) |
| `find-sections` | Finding the section named like a task's goal |
| `find-labels` | Offering, and checking, labels that already exist. Cairn never creates one |
| `add-tasks` | Adding the task, with a link back to its note in Obsidian; on File now, a recurring task for each routine on an active Plan chart |
| `update-tasks` | On File now, only for those routine tasks: a new title after you rename the routine, a new recurrence after you change its `🔁`. Nothing else is ever changed, and nothing is deleted |
| `find-completed-tasks` | Reading back: one-off tasks completed since the last File now (at most 14 days), with their project and section |
| `find-activity` | Reading back: your "completed" events, which include each occurrence of a recurring task (the free plan keeps 7 days) |
| `user-info` | Reading back: your user id, so only completions by you are read, and your time zone, so a completion lands on the right day |

The three read tools let Cairn **read** your Todoist tasks, not only add them. Leave them out of
the declaration and Cairn sends tasks as before; File now then says completions weren't read.
With `find-completed-tasks` alone, one-off tasks come back but recurring ones aren't counted.
Without `update-tasks`, routines are still added, but a rename or a new recurrence isn't sent:
File now says so each run until it is.

**Set it up.**

1. In Claude, connect the **Todoist** connector (Settings → Connectors) and sign in to Todoist.
2. Make sure the Cairn artifact declares the tools above (step 2). Restart Cairn.
3. Name your Todoist projects, sections and labels so Cairn can match them:

   | In Todoist | Matches | Example |
   |---|---|---|
   | Project | A project you name, or the task's **area** (its title, then each alias). Emoji, punctuation and case are ignored | `💼 Day Job` matches the area *Day Job*; `🏠 Home` matches an area with `aliases: ["Home"]` |
   | Section, inside that project | The task's **goal**: all the section's words must appear in the goal's title (`&` reads as "and"), and only one section may match | `🎯 Kafka certification` matches the goal *Pass the Kafka certification* |
   | Label | Your existing labels only; names that don't exist are dropped and reported | `deep`, `errand` |

   A project name that matches nothing, or matches two projects, is never guessed: the task goes
   to the **Inbox** and Cairn says so. A task whose note has no area goes to the Inbox too.

**Check it works.** Open **Today** (`⌘D`) and, under Next actions, **All next actions, by goal
and area**: each open task has a **To Todoist** button. Send one; it appears in Todoist with "From … in Obsidian", and the line
in the note becomes `- [ ] … (in Todoist DATE)`, shown as **in Todoist**. Complete it in
Todoist and press **File now**: the line is ticked (`✅ DATE`), the report says
"Todoist: 1 completion logged, 1 note ticked, 0 unmatched", and Undo takes it back.

**Without it.** No To Todoist button, the agent and File now have no Todoist tool, and nothing
is read back. The
filing skill puts dated tasks in `backlog.md` instead, and checklist lines stay in their notes,
where Next actions shows them.

## 7. The life map (optional)

**What it's for.** Area and goal notes give the vault a shape: what you keep up (areas) and
what you're working towards (goals). Next actions groups tasks by them, File now can file new
notes under them (`part_of`), and Todoist tasks land in the area's project and the goal's
section. The format is in [VAULT-CONVENTIONS.md](VAULT-CONVENTIONS.md#life-map-areas-goals-projects-and-tasks).

**Set it up.** Either write area and goal notes by hand (`type: area` or `type: goal` in
`wiki/notes/`, goals with `part_of: "[[Area]]"`), or let the agent draft them:

1. Make sure `skills/skill-life-map-setup.md` is in the vault (it's in the kit).
2. Open **Today** (`⌘D`). While the vault has **no** area notes, a **Set up your life map**
   card appears in its Next actions. The kit's example area (*Health & Fitness*) counts as
   one, so move the two example notes (*Health & Fitness*, *Run a 10k*) out of `wiki/notes/`
   first, or keep them and ask the agent (`⌘J`) "set up my life map" instead.
3. The agent asks a few questions, drafts the notes and `part_of` lines, and writes each one
   only when you press **Approve**.

**Not now** on the card hides it for good on that Mac; the agent request above still works.

The **Life map view** (`⌘L`) draws the map itself: one region per area, then each area's goals
and projects with their tasks in the order they can happen, or as a graph, timeline, board or
outline. From it you can add tasks and new goals or projects straight into the vault, and drop
what no longer matters. It needs no extra setup. With no area notes it shows a button that opens
Next actions on the card above. The first time it opens, its **Key** explains the colours.

**Check it works.** Next actions shows group headings named after your goals and areas, and a
**To Todoist** project comes filled in from the task's area.

**Without it.** Next actions groups by hub (from `wiki/meta/hubs.json`, then links), and
Todoist tasks go to the Inbox unless you name a project.

## 8. Dictation (optional)

**What it's for.** The mic button in the capture box types what you say, live.

**Set it up.** Declare `dictation` for the artifact (step 2). The first time you press the mic,
allow microphone access.

**Check it works.** Press the mic and speak: the words appear as you talk, and Cairn shows
"Listening…".

**Without it.** The mic button tells you to use macOS dictation (press `fn` twice, or
**Edit → Start Dictation**), which also works in the capture box. If you refused the microphone,
Cairn says "Microphone access was refused"; allow it again in System Settings → Privacy &
Security → Microphone.

## 9. File on demand

Filing happens when you press **File now** (`⌘⇧F`), in the inbox hub or from anywhere in the
app. It runs `skills/skill-process-inbox.md` in unattended mode, then rebuilds the index and, if
the vault has `scripts/run-lint.py`, runs that health check; the whole run can be undone. There
is no scheduled run: captures wait in `INBOX.md` and `inbox/` until you file them, so you can
always tell "nothing to file" from "not filed yet".

You can also ask Claude in chat (Cowork or Claude Code, in the vault folder) to
"process my inbox"; it follows the same skill.

### A command before and after File now (optional)

**Settings › Before and after File now** can run a shell command of yours before each File now
and again after it, for example a snapshot of the vault in a local history you keep yourself.
It's **off by default**. Read this before turning it on:

- It runs as you, with `sh`, in the vault folder, so it can do anything you can. Only use a
  command you wrote and trust. Nothing from a note, a capture or Claude ever reaches it: the
  command is only what you type in Settings.
- `CAIRN_PHASE` is `before` or `after`, so one command can tell the two apart. Each run may take
  up to two minutes.
- Cairn makes no network calls for it, and refuses to save or run a command that obviously uses
  the network (`curl`, `wget`, `ssh`, `scp`, `rsync`, `nc`, `git push`/`pull`/`fetch`/`clone`, a
  `://` URL). That check is a guard rail, not a sandbox: keep the command local.
- If the command **before** fails (a non-zero exit), File now stops and nothing is filed or
  changed. Tick **File anyway if the command before File now fails** to file regardless. A failure
  **after** is only reported.
- Its output (the last 1500 characters) shows in a card in the run's report in Agent. It's never
  sent to Claude: the report's text, which the agent may read later, only says whether it worked.
- The `cd` into the vault folder is a line of its own: if it fails (the drive isn't mounted, say),
  nothing else runs and it counts as a failure. A command the two-minute limit or a signal stops
  counts as a failure too.

For example, if your vault is a Git repository with no remote, this keeps a local history of
every File now:

```sh
git add -A && git commit -qm "Cairn $CAIRN_PHASE File now" --allow-empty
```

## 10. Other capture sources

**Images.** `⌥⇧I` from any app (or `⌘⇧I` in Cairn) opens a new capture with the clipboard's
image already saved to `wiki/assets` and embedded: copy a screenshot (`⌃⇧⌘4`), press `⌥⇧I`,
write what it is, save. Cairn reads the image with macOS's own `osascript`, so nothing else needs
installing. **Photos** you drop into `inbox/` (from the iPhone's share sheet into a synced vault
folder, AirDrop, a scanner) show at the top of the inbox hub's Waiting tab with a box for their
words; **Add to inbox** moves the photo to `wiki/assets` and adds one `INBOX.md` line with your
words and the photo, so the next File now files them together. jpg and png show a preview; HEIC
files are filed the same way but can't be previewed, here or in Obsidian (export them as JPEG
on the phone if you want to see them in your notes). Words you type ahead in several boxes stay,
and you can add several photos in a row without waiting: each shows Adding… until its turn. Each
photo keeps its place in the list once added, with its Undo, which puts the words back in its box. Photos count in the footer's waiting number, but File now
leaves them alone until they have their words.

Anything that can append a line to `INBOX.md` in the format
`- YYYY-MM-DD HH:mm · source · text` is a capture source: an iOS Shortcut writing to the
synced vault, a web form, or Claude itself ("note that …"). Use a different `source` for each
so the log and stats can tell them apart.

## Check everything works

1. `⌥⇧N` from another app brings Cairn up; a typed line lands in `INBOX.md`.
2. `⌘O` opens `INBOX.md` in Obsidian.
3. `⌘K` finds a note; in Ask mode, a question gets an answer citing `[[notes]]`.
4. **File now** files the line, rebuilds `wiki/index.md`, and offers **Undo**.
5. Next actions shows **To Todoist** on open tasks (with Todoist), grouped by area and goal
   (with a life map).
6. The mic types what you say (with dictation).

## Troubleshooting

- **Only an "Install as app" banner, no Settings button**: you're in the artifact preview or a
  browser, or the artifact doesn't declare `desktop`. Install it as an app (step 2).
- **"File access is off"**: the `full-access` permission was refused. Press **Permissions** in
  the banner and allow it.
- **"INBOX.md not found"**: the vault folder in Settings is wrong, or the kit wasn't copied in.
- **"Can't find skills/skill-process-inbox.md"**: copy `vault-kit/skills/` into the vault.
- **Filing, Ask or the agent says Claude isn't available**: the artifact doesn't declare
  `sample`, Claude access wasn't allowed for the app, or you're running the page outside the
  installed app.
- **No To Todoist button**: the Todoist connector isn't connected in Claude, or the artifact
  doesn't declare `mcp` with the Todoist tools. Restart Cairn after fixing either.
- **Tasks always land in the Todoist Inbox**: no project matches the name or the area (or two
  do). Rename the Todoist project to the area's title or one of its aliases.
- **A Todoist task has no section**: no section's words all appear in the goal's title, or more
  than one does.
- **Obsidian says the vault can't be found**: the vault's name in Obsidian differs from its
  folder name.
- **The index or tags don't update after File now**: `python3` isn't found. Run
  `python3 --version` in Terminal; install the Command Line Tools if asked.
- **No Set up your life map card**: the vault already has an area note (the kit's example
  counts), or you pressed **Not now** before. Ask the agent "set up my life map".
- **Shortcut doesn't register**: pick a chord another app isn't using.
