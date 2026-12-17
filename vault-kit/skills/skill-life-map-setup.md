# Skill: Set up your life map

Turns what you're working towards into **area** and **goal** notes, and puts your existing hubs
under them, so Cairn's Next actions groups tasks by what they're for. The note format is in
Cairn's `docs/VAULT-CONVENTIONS.md` ("Life map").

Run it from Cairn (Next actions → **Set up your life map**) or ask the agent "set up my life map".
Run it again any time to add an area or a goal: it only adds, never rewrites.

## Triggers

- Cairn's **Set up your life map** button.
- "set up my life map", "add an area", "add a goal".

## 1. Read first (cheap, read only)

- Existing areas and goals: notes listed in `wiki/index.md` with `(area)` or `(goal)`, plus a
  `search_notes` for `type: area` and `type: goal` (the index is only rebuilt when File now runs).
  Don't draft them again.
- The hubs (`list_hubs`) and each one's `## Current focus`. Active project hubs often point to an
  area; Maps of Content (topic lists such as "Python MOC") rarely are one.
- `backlog.md` section headings, if the file exists: they are often the user's areas already.
- Notes with `type: project`, from the index. Read one in full only when you need it to judge
  where it belongs.
- Nothing else unless the user points you to a note (a profile, a yearly plan).

## 2. Ask, in one message, at most three questions

1. **Areas:** "Which parts of your life do you keep up?" Offer 4 to 8 suggestions built from
   what you read (backlog headings, hubs), and say where each came from.
2. **Goals:** "Is anything due to be finished in the next few months?" Only answers with a
   finish line become goals. "Get fitter" is an area; "Run a 10k in April" is a goal.
3. **Keep out:** "Is any hub work you track somewhere else, like a team's board? I'll mark it
   `cairn: exclude` so its tasks stay out of Next actions. The notes stay in the vault."

Then wait for the answers. In unattended mode, don't run this skill at all.

## 3. Draft everything, then show it in one message

- **One area note per area** the user confirmed, in `wiki/notes/<Area>.md`:

  ```yaml
  type: area
  title: "Health & Fitness"
  summary: "Area: one line in the user's words."
  status: active
  created: YYYY-MM-DD
  updated: YYYY-MM-DD
  tags: []
  aliases: ["Health"]      # optional, see below
  ```

  `summary`: what the area covers, in the user's words, or from the hubs and backlog headings
  that sit under it ("Area: training, runs and physio"). Never just the title again. With nothing
  to go on, write your best plain guess and mark it in the draft so the user can correct it.
  `aliases`: only for a different name used elsewhere ("Admin" for "Home & Life Admin").
  Backlog headings match with emoji and punctuation ignored, so "💪 Health" needs none. Leave the
  line out when there is no alias.
  Body: a heading and one or two lines. No tasks.
- **One goal note per finish line** the user named:

  ```yaml
  type: goal
  title: "Run a 10k"
  summary: "Goal: one line."
  status: active
  part_of: "[[Health & Fitness]]"
  due: YYYY-MM-DD          # only if the user gave a date or a period
  created: YYYY-MM-DD
  updated: YYYY-MM-DD
  tags: []
  ```

  Title: the outcome, short, in the user's words ("Save a £5,000 emergency fund"). It becomes a
  file name and a link, so leave out `/ \ : # ^ [ ] |`.
  For a period ("end of June"), use its last day and say so in the draft.
  Body: `**Done when:**` in the user's words. Don't make up a finish line: if they didn't give
  one, write `**Done when:** (your call)`. No tasks.
- **`part_of` for existing notes** (hubs, notes with `type: project`, and MOCs only when one
  clearly belongs to one area) where the fit is plain from the note or from what the user told
  you. Point at the nearest level up: a project under the goal it serves, else under an area; a
  goal under an area. List the ones you left out and why.
- **`cairn: exclude`** on each hub the user named in question 3. It covers every note grouped
  under that hub too, so those don't need their own line. An excluded hub may still get a
  `part_of` when its area is plain: it stays hidden, and the map stays complete.

Show it as: new notes (title, type, parent, summary, and for goals the due date and
"Done when"), then one line per existing note with the exact property line you'll add, then
what you left out and why. Ask "Write these?" and wait. That yes agrees the plan; in Cairn each
write still asks for its own Approve.

## 4. Write, one change at a time

Each write asks the user to approve it; if one is skipped, leave it out and carry on.

- New notes: `create_note`. It fails if the title exists: then ask, don't rename.
- A property on an existing note: `edit_note`, replacing its `status:` line (or, if it has none,
  its `title:` line) with the same line plus the new one on the next line. Never change a
  `part_of` the note already has.
- Log it: one section at the top of `wiki/log.md` (the note is found by its file name, `log`),
  above the newest `## ` heading, via `edit_note`. If the log has no `## ` heading yet, put it
  under the `# ` title line.

  ```markdown
  ## YYYY-MM-DD · life map setup

  - [[Area]], [[Goal]] → new area and goal notes
  - [[Team hub]] → cairn: exclude (tracked elsewhere)
  - part_of: [[Hub]] → [[Area]] (why)
  ```

  One `- part_of:` line for every `part_of` written, including each new goal's (why: "goal under
  its area"), so Cairn's Audit tab can undo it.

## Rules

- Only what the user confirmed. Never invent an area or a goal, and never add tasks.
- Never delete, rename or overwrite a note.
- Keep each summary to one line, in the user's own words where they gave some.
- Finish with one line saying what was written and that Next actions now groups by it. The
  index lists the new notes after the next File now.
