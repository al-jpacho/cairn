#!/usr/bin/env python3
"""Map every note's tags onto the controlled list in wiki/meta/tags.md.

Aliases become their canonical tag, generic tags are dropped, and a parent tag
is dropped when a child is present. The original list is kept once as
`legacy_tags:` so nothing is lost. Unknown tags are reported, not changed:
Claude either adds them to tags.md or retags the note. No AI tokens.
Usage: normalize-tags.py [--apply]   (dry run by default)
"""
import re, sys
from pathlib import Path

VAULT = Path(__file__).resolve().parent.parent
TAGS = VAULT / "wiki/meta/tags.md"
OPEN = ("project/", "course/", "platform/", "repo/")   # open families: any child allowed
STRUCT = {"moc", "active", "mirror", "meta", "index"}  # structural tags the scripts use

def vocab():
    canon, alias, dropped = set(), {}, set()
    text = TAGS.read_text()
    for line in text.splitlines():
        m = re.match(r"^\|\s*([a-z0-9/-]+)\s*\|\s*[^|]*\|\s*([^|]*)\|\s*$", line)
        if m and m.group(1) != "tag":
            canon.add(m.group(1))
            for a in m.group(2).split(","):
                if a.strip():
                    alias[a.strip()] = m.group(1)
    d = re.search(r"Dropped as too generic.*?:(.*)", text)
    if d:
        dropped = set(re.findall(r"`([a-z0-9/-]+)`", d.group(1)))
    for m in re.finditer(r"^\|\s*\d{4}-\d{2}-\d{2}\s*\|\s*`?([a-z0-9/-]+)`?\s*\|", text, re.M):
        canon.add(m.group(1))  # "Added by Claude" rows are canonical too
    return canon, alias, dropped

def read_tags(lines):
    i = next((k for k, l in enumerate(lines) if l.startswith("tags:")), None)
    if i is None:
        return None, None, []
    j, vals = i + 1, []
    inline = lines[i][5:].strip()
    if inline.startswith("["):
        vals = [x.strip().strip("'\"") for x in inline.strip("[]").split(",") if x.strip()]
    while j < len(lines) and re.match(r"^\s+-\s", lines[j]):
        vals.append(lines[j].split("-", 1)[1].strip().strip("'\""))
        j += 1
    return i, j, vals

def main():
    apply = "--apply" in sys.argv
    canon, alias, dropped = vocab()
    unknown, changed = {}, 0
    for p in sorted((VAULT / "wiki/notes").glob("*.md")):
        t = p.read_text()
        if not t.startswith("---\n"):
            continue
        end = t.find("\n---", 4)
        lines = t[4:end].split("\n")
        i, j, old = read_tags(lines)
        if i is None:
            continue
        new = []
        for tag in old:
            tag = alias.get(tag, tag)
            if tag in dropped:
                continue
            if tag not in canon and tag not in STRUCT and not tag.startswith(OPEN):
                unknown.setdefault(tag, []).append(p.stem)
            if tag not in new:
                new.append(tag)
        new = [x for x in new if not any(y.startswith(x + "/") for y in new if not x.startswith(OPEN))]
        if new == old:
            continue
        changed += 1
        block = ["tags:"] + [f"  - {x}" for x in new]
        if not any(l.startswith("legacy_tags:") for l in lines):
            block += ["legacy_tags: [" + ", ".join(old) + "]"]
        lines[i:j] = block
        if apply:
            p.write_text("---\n" + "\n".join(lines) + t[end:])
        else:
            print(f"{p.stem}: {old} -> {new}")
    print(f"{changed} notes {'updated' if apply else 'would change'}; unknown tags: {unknown}")

main()
