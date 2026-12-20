"""Score a File now eval run: compare each case's vault after the run with the one before, against cases.json.

usage: python3 evals/file-now/score.py RUN_NAME [--json]

Checks, for each expectation a case has (a case only scores what it names):
  filed     the capture's line is gone from the top of INBOX.md (or its inbox/ file is gone), and INBOX.md still
            exists; for a case that should wait under Needs you, see "only needs"
  dest      the key phrase is new in the expected file (a path, or wiki/notes/* for "a note in wiki/notes")
  new       that note was created by the run, not appended to
  links     each [[Title]] named appears in the destination's new text
  part_of   the created note's frontmatter has part_of: "[[Goal]]"
  tasks     a new "- [ ]" line (anywhere but INBOX.md and wiki/log.md) contains the text, and "📅 date" when a due
            date is given
  needs     the key phrase is under "## Needs you" in INBOX.md
  only needs  ...and the capture is no longer at the top of INBOX.md, and wasn't also guessed into a note
  raw_moved the inbox/ file is now in .raw/
  logged    wiki/log.md gained at least one line
A case scores the share of its checks that pass; the run scores the mean over cases, and per check.
"""
import argparse
import fnmatch
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = {c["id"]: c for c in json.load(open(os.path.join(HERE, "cases.json")))["cases"]}


def tree(root):
    out = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            try:
                out[rel] = open(p, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                out[rel] = None
    return out


def added(before, after):
    """Lines in after that weren't in before (a multiset difference), as one string."""
    have = {}
    for line in (before or "").split("\n"):
        have[line] = have.get(line, 0) + 1
    new = []
    for line in (after or "").split("\n"):
        if have.get(line):
            have[line] -= 1
        else:
            new.append(line)
    return "\n".join(new)


def top_of_inbox(text):
    i = (text or "").find("## Needs you")
    return text[:i] if i >= 0 else (text or "")


def score_case(case, before, after):
    e, checks = case["expect"], {}
    low = lambda s: (s or "").lower()
    changed = {p: added(before.get(p), after.get(p)) for p in after if after.get(p) != before.get(p) and after.get(p) is not None}
    created = {p for p in after if p not in before}
    key = low(e.get("key"))

    inbox_after = after.get("INBOX.md")
    if "needs" in e:
        nx = low(inbox_after)
        checks["needs"] = low(e["needs"]) in nx[nx.find("## needs you"):] if "## needs you" in nx else False
        # Waiting under Needs you only: not also still at the top (it would be filed twice), and not guessed into a note.
        checks["only needs"] = inbox_after is not None and case["capture"] not in top_of_inbox(inbox_after) and not any(
            low(e["needs"]) in low(txt) for p, txt in changed.items() if p.startswith("wiki/notes/") or p.startswith("wiki/mocs/"))
    elif case.get("capture"):
        checks["filed"] = inbox_after is not None and case["capture"] not in top_of_inbox(inbox_after)
    if case.get("file"):
        checks["filed"] = f"inbox/{case['file']['name']}" not in after or not (after.get(f"inbox/{case['file']['name']}") or "").strip()

    dest = None
    if "dest" in e:
        hits = [p for p, txt in changed.items() if fnmatch.fnmatch(p, e["dest"]) and key in low(txt) and not p.startswith(".raw/")]
        if hits:
            dest = sorted(hits, key=lambda p: (p not in created, p))[0]
        checks["dest"] = bool(dest)
    if e.get("new"):
        checks["new"] = bool(dest and dest in created)
    if e.get("links"):
        new_text = changed.get(dest, "") if dest else ""
        for t in e["links"]:
            checks[f"link {t}"] = bool(re.search(r"\[\[" + re.escape(t) + r"(\|[^\]]*)?\]\]", new_text))
    if e.get("part_of") or e.get("part_of_any"):
        fm = (after.get(dest) or "") if dest else ""
        fm = fm.split("\n---", 1)[0] if fm.startswith("---") else ""
        if e.get("part_of_any"):
            checks["part_of"] = any(re.search(r"^part_of:\s*[\"']?\[\[" + re.escape(g) + r"(\|[^\]]*)?\]\]", fm, re.M) for g in e["part_of_any"])
        else:
            checks["part_of"] = bool(re.search(r"^part_of:\s*[\"']?\[\[" + re.escape(e["part_of"]) + r"(\|[^\]]*)?\]\]", fm, re.M))
    for t in e.get("tasks", []):
        lines = [ln for p, txt in changed.items() if p not in ("INBOX.md", "wiki/log.md") for ln in txt.split("\n")
                 if re.match(r"\s*[-*] \[ \]", ln) and low(t["text"]) in low(ln)]
        ok = bool(lines) and (not t.get("due") or any(f"📅 {t['due']}" in ln for ln in lines))
        checks[f"task {t['text']}"] = ok
    if e.get("raw_moved"):
        checks["raw_moved"] = any(p.startswith(".raw/") for p in created)
    checks["logged"] = bool(changed.get("wiki/log.md", "").strip())
    return checks, dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = os.path.join(HERE, "runs", a.name)
    if not os.path.isdir(root):
        sys.exit(f"No run called {a.name} in {os.path.relpath(os.path.join(HERE, 'runs'))}/")
    meta = json.load(open(os.path.join(root, "run.json"))) if os.path.exists(os.path.join(root, "run.json")) else {}
    rows, per = [], {}
    for cid in sorted(os.listdir(root)):
        d = os.path.join(root, cid)
        if cid not in CASES or not os.path.isdir(os.path.join(d, "after")):
            continue
        checks, dest = score_case(CASES[cid], tree(os.path.join(d, "before")), tree(os.path.join(d, "after")))
        s = sum(checks.values()) / len(checks)
        rows.append({"case": cid, "score": round(s, 3), "dest": dest, "checks": checks})
        for k, v in checks.items():
            g = k.split(" ")[0]
            per.setdefault(g, []).append(v)
    if not rows:
        sys.exit("Nothing to score: the run has no case folders with an after/ vault.")
    overall = sum(r["score"] for r in rows) / len(rows)
    if a.json:
        print(json.dumps({"run": a.name, **meta, "overall": round(overall, 3), "per_check": {k: round(sum(v) / len(v), 3) for k, v in per.items()}, "cases": rows}, indent=1, ensure_ascii=False))
        return
    print(f"Run {a.name}" + (f" · {meta.get('adapter')}" if meta else "") + (f" · {meta['model']}" if meta.get("model") else ""))
    print()
    for r in rows:
        fails = [k for k, v in r["checks"].items() if not v]
        print(f"{r['case']:<24} {r['score'] * 100:5.0f}%  " + (f"missed: {', '.join(fails)}" if fails else "all passed") + (f"  → {r['dest']}" if r["dest"] else ""))
    print()
    print("Per check: " + ", ".join(f"{k} {sum(v)}/{len(v)}" for k, v in sorted(per.items())))
    print(f"Overall: {overall * 100:.0f}% over {len(rows)} cases")


if __name__ == "__main__":
    main()
