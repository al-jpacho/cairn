# File now evals

A small, repeatable check of how well **File now** files captures: 18 invented captures, each with
where it should land and what it should carry (links, `part_of`, tasks), a runner that files each
one in a fresh copy of the vault kit, and a scorer that compares the result with the expectation.
Nothing here touches your vault, Todoist or any account.

```
evals/file-now/
  cases.json   the captures and what each should produce (dates are as of 2026-12-01)
  fixture/     notes laid over vault-kit/ for every case: areas, goals, a project, two concept
               notes, two hubs, Content Ideas, backlog.md, wiki/index.md
  run.py       files each case and keeps the vault before and after (runs/NAME/<case>/)
  score.py     scores a run, per case, per check and overall
  runs/        your runs (not committed)
```

## Why

File now is a prompt plus a skill (`vault-kit/skills/skill-process-inbox.md`) and a model.
Changing any of the three changes where captures land, and a change that fixes one capture can
quietly break another. An eval set turns "it seems better" into a number you can compare before
and after, and the per-case lines show exactly which captures moved. Look at the failures, fix
the skill or the prompt, run again.

## Run it

You need Python 3 and a model to file with. The runner's `claude-code` adapter uses the
[Claude Code](https://code.claude.com) CLI already installed and signed in on your machine
(`claude -p`), so there's no API key to set up. It runs each case in restricted mode: only the
Read, Write, Edit, Glob and Grep tools, confined to a temporary copy of the vault, no shell, no
MCP servers (so no Todoist), and no session saved. It also runs in safe mode, so none of your own
Claude Code setup (your CLAUDE.md, skills, plugins, hooks) loads: every machine gives the model
the same instructions. Each case costs one Claude Code run on your
plan; the whole set is 18 runs.

```sh
python3 evals/file-now/run.py baseline              # all 18 cases, 3 at a time, model "sonnet"
python3 evals/file-now/score.py baseline
python3 evals/file-now/run.py try-opus --model opus --cases 04,10,11   # some cases, another model
python3 evals/file-now/run.py empty --adapter none  # files nothing: what an empty run scores
```

If a case prints `error: …`, the adapter failed (for example `Failed to authenticate`: run
`claude auth login` and try again). Its `runs/NAME/<case>/run.log` has the full output.

## Read the results

```
Run baseline · claude-code · sonnet

01-hint-append              100%  all passed  → wiki/notes/Kafka Basics.md
10-part-of-goal-run          80%  missed: part_of  → wiki/notes/Interval Training.md
…
Per check: dest 12/13, filed 16/16, link 1/2, logged 17/18, needs 2/2, new 5/5, only 2/2, part_of 1/2, raw_moved 1/1, task 3/3
Overall: 92% over 18 cases
```

(The lines above show the format, not a real run.)

- **Per case:** the share of that case's checks that passed, what it missed, and where the key
  phrase landed. A case only scores what its expectation names.
- **Per check:** how often each kind of check passed across the set: a low `part_of` means the
  life map hints aren't landing; a low `dest` means routing; `link` the guardrails on links.
- **Overall:** the mean of the case scores. Compare runs made with the same cases and model;
  a single run moves a little between tries, so rerun before trusting a small change.
- `score.py NAME --json` prints the same as JSON, to keep or diff.

The checks are:

| Check | Passes when |
|---|---|
| `filed` | The capture's line is gone from the top of `INBOX.md` (or its `inbox/` file is gone), and `INBOX.md` still exists |
| `dest` | The case's key phrase is new in the expected file (`wiki/notes/*` means "a note in wiki/notes") |
| `new` | That note was created by the run, not appended to |
| `link X` | `[[X]]` appears in the destination's new text |
| `part_of` | The created note's frontmatter has `part_of: "[[Goal]]"` (or one of `part_of_any`, when more than one parent is fair) |
| `task X` | A new `- [ ]` line (not in `INBOX.md` or `wiki/log.md`) contains X, and `📅 date` when the case has a due date (the runner asks for that format) |
| `needs` | The key phrase is under `## Needs you` |
| `only needs` | ...and the capture is gone from the top of `INBOX.md`, and wasn't also guessed into a note |
| `raw_moved` | The `inbox/` file was moved to `.raw/` |
| `logged` | `wiki/log.md` gained a line |

## Limits

- **Close to File now, not the same.** The runner gives Claude Code File now's instructions and
  the vault's skill, but its own file tools rather than Cairn's (`write_file`, `move_to_raw`,
  `run_script`) and none of Cairn's guards or its Todoist step. A score here says how the skill
  and model route captures; it doesn't test the app.
- **No Todoist.** Tasks are expected where the skill puts them without Todoist (`backlog.md`, or
  a note), with their date.
- **Small and invented.** 18 captures, one vault. Add a case to `cases.json` whenever File now
  gets something wrong in real use (with invented wording, never your own notes), so the set
  grows toward what matters to you.

## Add a case

```json
{"id": "19-short-name", "capture": "the line as you'd type it",
 "expect": {"dest": "wiki/notes/*", "key": "a phrase from the capture", "new": true,
            "links": ["Kafka Basics"], "part_of": "Pass the Kafka certification",
            "tasks": [{"text": "invoice", "due": "2026-12-04"}]}}
```

Use `"file": {"name": "…md", "text": "…"}` instead of `"capture"` for a file in `inbox/`, and
`"needs": "phrase"` for a capture that should wait under Needs you. Keep ids sorted; the runner's
`--cases 19` picks a case by the start of its id.
