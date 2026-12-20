# Skill: Process Inbox

The one place raw input becomes notes, project updates and tasks. Cairn's **File now**
button follows this file, and so does Claude when asked in chat. Edit it to change how your vault
is filed; the app reads it fresh every run.

## Triggers

- "process my inbox", "file my notes", "brain dump", "note that", "capture this".
- Cairn's **File now** button (unattended mode, see below). Filing only runs on demand.

For a brain dump said in chat: append each item to `INBOX.md` first (one line each,
source `chat`), then process as below, so every source follows one path and lands in the log.

## Inputs (read only these to start)

1. `INBOX.md`: lines shaped `- YYYY-MM-DD HH:mm · source · text`. Lines that don't match are
   still items; treat each non-empty line under the header as one.
2. `inbox/`: files (course notes, articles, transcripts), one source each. Ignore `.gitkeep`, and
   leave image files (jpg, png, heic) alone: they're photos waiting for their words in Cairn, which
   adds them to `INBOX.md` with those words.
3. `wiki/index.md`: to find existing notes and hubs. Open a note only when you will extend it.

If both are empty, say so in one line and stop.

## Route each item (state the route before acting)

The first rule that applies wins.

### 1. An explicit hint wins

If the line says where it goes, do exactly that.

| Hint (examples) | Route |
|---|---|
| "add to my Kafka note", "put this in [[X]]" | Append to that note. If none exists, create it with that title. Never redirect into a different note |
| "new note: …" | Always a new note |
| "for <Hub>:", "<Hub>:" | That hub's `## Log` |
| "remind me Friday…", "by 3 Dec", "todo:" | Task with that date |
| "content idea", "post about" | `wiki/notes/Content Ideas.md` |
| "watch later", "read later" | Read and Watch list |

**Routing tags:** `/task` → task list · `/idea` → new note (`status: seed`) · `/project` →
the named or most likely active hub's log · `/job` → Job Search hub log · `/learn` →
Learning hub log, or a course note if it names one · `/til` → new note, or append only on an
exact-subject match · `/content` → Content Ideas · `/watch` → Read and Watch list ·
`/health` → today's daily note under Health · `/home` → `backlog.md`, or a task if dated.
A `📅 YYYY-MM-DD` chip is a due date. Strip the hint or tag from the text you file.

### 2. No hint: default routes

| What it is | Where it goes |
|---|---|
| Task with a date or clear urgency | Todoist (if connected), else `backlog.md` with the date |
| Task with no date | `backlog.md` |
| A link not yet read or watched | One line in `wiki/notes/Read and Watch List.md`: `- YYYY-MM-DD · [Page title](url) · tag · why (if given)`. Never into a knowledge note |
| Update on an active project | That hub's `## Log` in `wiki/mocs/<Hub>.md`, newest first: `- YYYY-MM-DD: text`. Update `## Current focus` if priorities change |
| Something to remember or build on | A note in `wiki/notes/` (see Filing a note) |
| A file in `inbox/` | Refine it into one note (below) |

### 3. Too vague to file safely

In chat, ask one question. In unattended mode, leave it in `INBOX.md` under `## Needs you`
with a one-line question. Never guess it into a note.

## Filing a note

1. **Append to an existing note only on an exact-subject match**: the item is about that
   note's own subject, not just the same topic. In doubt, create a new note with
   `status: seed`. When appending, add a dated `### YYYY-MM-DD` subheading and bump `updated:`.
2. Otherwise create `wiki/notes/<Title>.md`. Title = the concept in plain words, unique
   across the vault. Use `templates/knowledge-concept.md` for ideas,
   `templates/knowledge-technical.md` for tools and code.
3. Frontmatter as in `docs/VAULT-CONVENTIONS.md`. Tags carry the topic; there are no topic folders.
4. Add links following the guardrails below, and link the note from its hub's log if it
   belongs to an active project.
5. **Raw notes from `inbox/`**: write the refined note, then keep the original text underneath,
   unedited, in a folded callout `> [!note]- Raw notes`. Mark anything you added with `(added)`.

## Closing out (always, in this order)

1. Append every processed raw line or file name, verbatim, to `wiki/log.md` under a dated
   heading, with where it went **and why**: `- <raw line> → [[Note]] (your hint)`,
   `→ new note (no exact match)`, `→ Read and Watch list`, `→ Needs you (unclear)`.
2. Re-read `INBOX.md`, then remove only the lines you processed. Keep the header and
   `## Needs you`. Never rewrite it from memory: a new capture may have landed while you worked.
3. Move processed `inbox/` files to `.raw/`. Never delete them.
4. Run `python3 scripts/build-index.py`.
5. Add a 1–3 line summary to `wiki/hot.md` under "Recent Changes".
6. Report: counts per route, plus anything left in `## Needs you`.

## Tagging

- Pick tags only from `wiki/meta/tags.md`: 1–3 topic tags, at most one `project/…` tag, plus
  the open families `course/…`, `platform/…`.
- If nothing fits, create the tag: add a row to the Vocabulary table (prefer a child of an
  existing tag) and a row under "Added by Claude" with date, tag, why and the note.
- Never create a spelling, plural or synonym variant of an existing tag; add it as an alias.
- After filing, run `python3 scripts/normalize-tags.py --apply` and fix any unknown tags.

## Linking guardrails

Add a link only when it passes **all** of these:

1. **A named relationship**: defines, part of, contrast, prerequisite, example of, same
   project thread, or source of. If you can't name it, don't link.
2. **Not on shared tags or title words alone.**
3. **Written with its reason**: in `related:` and a line under `## Related`:
   `- [[Other note]] — prerequisite: explains X`.
4. **At most 5 related links per note.** Beyond that, it belongs on a MOC.
5. **Direction**: link from the note that needs the other; add the reverse only for
   symmetric relations.
6. **Allowed targets only**: `wiki/notes/` and `wiki/mocs/`. Never `archive/`.
7. **No invented notes** just to have something to link.
8. **Logged**: `- link: [[A]] → [[B]] (relationship)` in `wiki/log.md`, so it can be audited
   and undone in Cairn's Audit tab.

## Life map (part_of and task links)

Areas (`type: area`), goals (`type: goal`) and projects (hubs, `type: project`) are listed in
`wiki/index.md`. Suggest structure only where the capture makes it clear:

1. **`part_of`**: when a new note plainly belongs to one existing goal, project or area, set
   `part_of: "[[That note]]"` in its frontmatter. One parent, the nearest level up. Never invent
   an area or goal, and never change `part_of` on a note that already has one.
2. **Task links**: when a capture says one task waits on another ("after I book flights, pack"),
   give the first task `🆔 id` (short, lowercase, unique, e.g. `flights`) and the waiting one
   `⛔ id`. Don't link tasks on a hunch.
3. **Logged**: `- part_of: [[Note]] → [[Goal]] (why)` and
   `- task link: [[Note A]] ⛔ id → [[Note B]] 🆔 id (why)` in `wiki/log.md`, so they can be
   undone in Cairn's Audit tab.

## Unattended mode (File now)

- No questions. Anything that needs the user stays under `## Needs you`.
- A dated task with no time gets a date only.
- Leave `- [ ]` checklists inside the notes you write as they are: Cairn offers each new line
  to Todoist after the run (startup team tasks stay in the note).
- Never send messages, never delete.

## Rules

- Route before acting. Never delete: archive or move.
- **Images stay with their text.** Never drop, rename or separate an image embed (`![[…]]` or
  `![…](…)`) from the text it came with. When you split a capture, each embed goes with the
  passage it belongs to, exactly as written. The image files stay in `wiki/assets/`.
- Keep notes atomic: one idea per note, linked.
- Don't open notes you won't change. The index summaries are there to save tokens.
