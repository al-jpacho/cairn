#!/usr/bin/env python3
"""Fail if any commit in BASE..HEAD breaks the repo's commit rules.

PRs are rebase-merged, so every commit on a branch lands on main as-is and feeds
release-please. Each commit must:
  - have a Conventional Commit subject: type(scope)!: description
  - not be a merge commit (main keeps a linear history)
  - carry no Co-Authored-By trailer (bot accounts excepted)
Usage: check_commits.py BASE_SHA HEAD_SHA
"""
import re, subprocess, sys

TYPES = "feat|fix|perf|refactor|docs|test|build|chore|ci|revert"
SUBJECT = re.compile(rf"^({TYPES})(\([a-z0-9._/-]+\))?!?: \S.{{0,98}}$")

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout

def main():
    base, head = sys.argv[1], sys.argv[2]
    shas = git("rev-list", "--reverse", f"{base}..{head}").split()
    bad = []
    for sha in shas:
        parents = git("rev-list", "--parents", "-n", "1", sha).split()[1:]
        msg = git("log", "-1", "--format=%B", sha)
        subject = msg.splitlines()[0] if msg else ""
        short = sha[:7]
        if len(parents) > 1:
            bad.append(f"{short} is a merge commit. Rebase the branch on main instead of merging main into it.")
            continue
        if not SUBJECT.match(subject):
            bad.append(f"{short} '{subject}': subject must look like 'feat: …', 'fix(scope): …' (types: {TYPES.replace('|', ', ')}).")
        if re.search(r"(?im)^co-authored-by:(?!.*\[bot\])", msg):
            bad.append(f"{short} has a Co-Authored-By trailer. Remove it.")
    if bad:
        print("Commit check failed. Fix with `git rebase -i origin/main` (reword/squash), then force-push the branch:\n")
        print("\n".join(f"- {b}" for b in bad))
        sys.exit(1)
    print(f"{len(shas)} commit(s) OK.")

if __name__ == "__main__":
    main()
