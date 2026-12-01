#!/usr/bin/env python3
"""Copy the working Cairn build into app/index.html with personal details removed.

The app is developed as a single self-contained HTML file. The working copy
still carries the author's own name, vault path and project names in prompts
and examples. This script applies the substitutions below, then refuses to
write if any blocked term is left, so nothing personal reaches the repo.

Usage: python3 tools/sync_app.py <path/to/working/index.html> [--check]
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "app" / "index.html"

# Ordered (old, new). Specific phrases first, then the catch-alls.
REPLACE = [
    # Default settings
    ('vault:"~/Desktop/Obsidian Vault"', 'vault:"~/Documents/Obsidian Vault"'),
    # Personal tool scoping in prompts and tool descriptions
    ("; Todoist is only for upskilling and personal tasks (no work or startup team tasks: those belong in Trello, so just tell Jordan)", ""),
    (" (upskilling and personal only, never work or startup team tasks)", ""),
    (" (upskilling and personal only)", ""),
    (", never touch Trello", ""),
    # Owner's name
    ('"Jordan":"Agent"', '"User":"Agent"'),
    ("You are Jordan's", "You are the user's"),
    ("You answer Jordan's", "You answer the user's"),
    ("between Jordan and their", "between the user and their"),
    ("Ask Jordan before", "Ask the user before"),
    ("Jordan skipped", "The user skipped"),
    ("asks Jordan to approve", "asks the user to approve"),
    ('`Jordan pressed "File now"', '`The user pressed "File now"'),
    ("Jordan's", "the user's"),
    ("Jordan", "the user"),
    # Personal project names in tags, help text and examples
    ('{k:"scoop",d:"Tag: Scoop startup",tag:"#scoop"}', '{k:"project",d:"Tag: project update",tag:"#project"}'),
    ('["/scoop","Scoop startup"]', '["/project","Project hub update"]'),
    ("hub 'Scoop', 'Job Search', 'Data Engineering Career'", "hub 'Project X', 'Job Search', 'Learning'"),
    ("Scoop", "Project X"),
]

# Nothing on this list may survive into the published copy.
BLOCK = [r"Jordan", r"jordan", r"pacho", r"/Users/", r"Desktop/Obsidian", r"Scoop", r"scoop",
         r"Trello", r"upskilling", r"Zopa", r"Ramez", r"@gmail", r"Data Engineering Career"]

def scrub(t: str) -> str:
    for a, b in REPLACE:
        t = t.replace(a, b)
    return t

def leaks(t: str):
    out = []
    for pat in BLOCK:
        for m in re.finditer(pat, t):
            ln = t.count("\n", 0, m.start()) + 1
            out.append(f"line {ln}: {pat!r} in …{t[max(0, m.start()-50):m.end()+50]!r}")
    return out

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).expanduser()
    t = scrub(src.read_text(encoding="utf-8"))
    bad = leaks(t)
    if bad:
        print("Refusing to write: personal terms left after scrubbing.\nAdd a rule to REPLACE for each:\n")
        print("\n".join(bad[:40]))
        sys.exit(1)
    if "--check" in sys.argv:
        print("Clean.")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(t, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({len(t):,} bytes)")

if __name__ == "__main__":
    main()
