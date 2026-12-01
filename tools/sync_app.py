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
    ('vault:"~/Documents/Obsidian Vault"', 'vault:"~/Documents/Obsidian Vault"'),
    # Personal tool scoping in prompts and tool descriptions
    ("; Todoist is only for learning and personal tasks (no work or startup team tasks: those belong in the team board, so just tell the user)", ""),
    (" (learning and personal only, never work or startup team tasks)", ""),
    (" (learning and personal only)", ""),
    (", never touch the team board", ""),
    # Owner's name
    ('"the user":"Agent"', '"User":"Agent"'),
    ("You are the user's", "You are the user's"),
    ("You answer the user's", "You answer the user's"),
    ("between the user and their", "between the user and their"),
    ("Ask the user before", "Ask the user before"),
    ("the user skipped", "The user skipped"),
    ("asks the user to approve", "asks the user to approve"),
    ('`the user pressed "File now"', '`The user pressed "File now"'),
    ("the user's", "the user's"),
    ("the user", "the user"),
    # Personal project names in tags, help text and examples
    ('{k:"project",d:"Tag: Project X startup",tag:"#project"}', '{k:"project",d:"Tag: project update",tag:"#project"}'),
    ('["/project","Project X startup"]', '["/project","Project hub update"]'),
    ("hub 'Project X', 'Job Search', 'Learning'", "hub 'Project X', 'Job Search', 'Learning'"),
    ("Project X", "Project X"),
]

# Nothing on this list may survive into the published copy.
BLOCK = [r"the user", r"the user", r"pacho", r"/Users/", r"Desktop/Obsidian", r"Project X", r"project",
         r"the team board", r"learning", r"Acme", r"Sam", r"@gmail", r"Learning"]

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
