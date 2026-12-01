#!/usr/bin/env python3
"""Rebuild wiki/index.md and the auto sections of every hub and MOC from note frontmatter.

Deterministic, no AI tokens. Hub membership comes from tags, configured in
wiki/meta/hubs.json. Text outside the <!-- auto:start --> / <!-- auto:end -->
markers is kept, so hand-written and Claude-written sections survive.
Run after any filing (the daily run and Cairn's "File now" both do).
"""
import re, json, datetime
from pathlib import Path

VAULT = Path(__file__).resolve().parent.parent
WIKI = VAULT / "wiki"
TODAY = datetime.date.today().isoformat()

def hub_rules():
    cfg = json.loads((WIKI / "meta" / "hubs.json").read_text())
    return {name: (h.get("tags", []), bool(h.get("active"))) for name, h in cfg["hubs"].items()}

def fm(path):
    t = path.read_text(errors="replace")
    if not t.startswith("---\n"):
        return {}, []
    end = t.find("\n---", 4)
    d, tags, in_tags = {}, [], False
    for l in t[4:end].splitlines():
        m = re.match(r"^([A-Za-z_]+):\s?(.*)$", l)
        if m:
            in_tags = m.group(1) == "tags"
            d[m.group(1)] = m.group(2).strip().strip('"')
            if in_tags and d["tags"].startswith("["):
                tags += [x.strip().strip("'\"") for x in d["tags"].strip("[]").split(",") if x.strip()]
        elif in_tags:
            mm = re.match(r"^\s*-\s*(.+)$", l)
            if mm:
                tags.append(mm.group(1).strip().strip("'\""))
    return d, tags

def notes():
    out = []
    for p in sorted((WIKI / "notes").glob("*.md"), key=lambda p: p.stem.lower()):
        d, tags = fm(p)
        summ = d.get("summary", "")
        if not summ:  # fall back to the first prose line
            body = p.read_text(errors="replace").split("\n---", 2)[-1]
            summ = next((l.strip()[:150] for l in body.splitlines()
                         if l.strip() and not l.lstrip().startswith(("#", ">", "-", "|", "---"))), "")
        out.append((p.stem, summ, tags, d.get("type", "")))
    return out

def matches(tags, prefixes):
    return any(t == pre or t.startswith(pre + "/") for t in tags for pre in prefixes)

def auto_block(prefixes, all_notes):
    members = [n for n in all_notes if matches(n[2], prefixes)]
    lines = ["<!-- auto:start (rebuilt by scripts/build-index.py; edit outside these markers) -->", "## Notes", ""]
    lines += [f"- [[{s}]] — {summ}" for s, summ, _, _ in members] or ["- None yet."]
    lines += ["<!-- auto:end -->"]
    return "\n".join(lines), len(members)

def ensure_hub(name, active):
    p = WIKI / "mocs" / f"{name}.md"
    if p.exists():
        return p
    p.parent.mkdir(parents=True, exist_ok=True)
    head = ["---", "type: meta", f"methodology_role: {'hub' if active else 'moc'}", f'title: "{name}"',
            f'summary: "{"Active project hub" if active else "Map of Content"} for {name.replace(" MOC", "")}."',
            f"status: {'active' if active else 'developing'}", f"created: {TODAY}", f"updated: {TODAY}",
            "tags:", "  - moc"] + (["  - active"] if active else []) + ["---", ""]
    body = [f"# {name}", ""]
    if active:
        body += ["## Current focus", "", "- (What matters this month. Claude updates this from the inbox.)", "",
                 "## Log", "", "Newest first. Inbox items about this project land here.", "", ""]
    p.write_text("\n".join(head + body) + "<!-- auto:start -->\n<!-- auto:end -->\n")
    return p

def main():
    rules = hub_rules()
    all_notes = notes()
    counts = {}
    for name, (prefixes, active) in rules.items():
        p = ensure_hub(name, active)
        block, counts[name] = auto_block(prefixes, all_notes)
        t = re.sub(r"<!-- auto:start.*?<!-- auto:end -->", lambda m, b=block: b, p.read_text(), flags=re.S)
        p.write_text(t)
    hubs = [n for n, r in rules.items() if r[1]]
    mocs = [n for n, r in rules.items() if not r[1]]
    idx = ["---", "type: meta", 'title: "Wiki Index"',
           'summary: "Every note in the vault with a one-line summary. Rebuilt by scripts/build-index.py."',
           "status: evergreen", f"updated: {TODAY}", "tags:", "  - meta", "  - index", "---", "",
           "# Wiki Index", "", "Start here. Claude reads this first, then opens only the notes it needs.",
           "See [[hot|Recent context]] and [[log|Operation history]].", "",
           "## Active hubs", ""] + [f"- [[{h}]] ({counts[h]} notes)" for h in hubs] + \
          ["", "## Maps of Content", ""] + [f"- [[{m}]] ({counts[m]} notes)" for m in mocs] + \
          ["", "## Concepts", ""] + [f"- [[{s}]] — {summ}" for s, summ, _, t in all_notes if t == "concept"] + \
          ["", "## Sources", ""] + [f"- [[{s}]] — {summ}" for s, summ, _, t in all_notes if t == "source"] + \
          ["", "## Other pages", ""] + ([f"- [[{s}]] ({t}) — {summ}" for s, summ, _, t in all_notes
                                       if t not in ("concept", "source")] or ["- None."])
    (WIKI / "index.md").write_text("\n".join(idx) + "\n")
    print(counts, len(all_notes), "notes indexed")

main()
