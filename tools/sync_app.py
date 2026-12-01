#!/usr/bin/env python3
"""Copy the working Cairn build into app/index.html with personal details removed.

The app is developed as a single self-contained HTML file whose working copy can
carry the author's own name, vault path and project names. This script applies
the substitutions from a private scrub file, then refuses to write if any blocked
term is left, so nothing personal reaches the repo.

The scrub file is never committed. It is read from, in order:
  1. --scrub PATH
  2. the CAIRN_SCRUB_JSON environment variable (the JSON itself; CI uses a secret)
  3. tools/scrub.local.json (gitignored)
Format: {"replace": [["old", "new"], ...], "block": ["regex", ...]}
Without one, only the generic checks below run.

Usage: python3 tools/sync_app.py <path/to/working/index.html> [--check] [--scrub PATH]
"""
import json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "app" / "index.html"
LOCAL = ROOT / "tools" / "scrub.local.json"

# Generic patterns that must never appear in the published copy, whoever runs this.
GENERIC_BLOCK = [r"/Users/[A-Za-z]", r"/home/[a-z]+/", r"C:\\\\Users\\\\", r"[A-Za-z0-9._%+-]+@(gmail|outlook|hotmail|icloud|yahoo)\.com"]

def load_scrub(argv):
    if "--scrub" in argv:
        return json.loads(Path(argv[argv.index("--scrub") + 1]).expanduser().read_text())
    if os.environ.get("CAIRN_SCRUB_JSON"):
        return json.loads(os.environ["CAIRN_SCRUB_JSON"])
    if LOCAL.exists():
        return json.loads(LOCAL.read_text())
    print("Note: no scrub file found; running generic checks only.", file=sys.stderr)
    return {"replace": [], "block": []}

def scrub(t, rules):
    for a, b in rules["replace"]:
        t = t.replace(a, b)
    return t

def leaks(t, rules):
    out = []
    for pat in GENERIC_BLOCK + rules["block"]:
        for m in re.finditer(pat, t):
            ln = t.count("\n", 0, m.start()) + 1
            out.append(f"line {ln}: blocked term #{(GENERIC_BLOCK + rules['block']).index(pat)}")
    return out

def main():
    args = [a for a in sys.argv[1:]]
    if not args or args[0].startswith("--"):
        sys.exit(__doc__)
    rules = load_scrub(args)
    src = Path(args[0]).expanduser()
    t = scrub(src.read_text(encoding="utf-8"), rules)
    bad = leaks(t, rules)
    if bad:
        # Report positions only, so CI logs never print the private terms.
        print("Refusing to write: blocked terms left after scrubbing. Add replace rules for these:\n")
        print("\n".join(bad[:40]))
        sys.exit(1)
    if "--check" in args:
        print("Clean.")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(t, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({len(t):,} bytes)")

if __name__ == "__main__":
    main()
