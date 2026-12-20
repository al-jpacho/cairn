"""Check that everyone who wrote a commit in a pull request has signed the CLA, or doesn't need to.

usage: python3 tools/check_cla.py OWNER/REPO PR_NUMBER     (GH_TOKEN read from the environment; read-only)

Runs on the `pull_request` event, with a read-only token, so it works for pull requests from forks without
`pull_request_target` (which GitHub blocks on public repositories by default). Signatures are read from
signatures/v1/cla.json on the cla-signatures branch, where the signing job (cla.yml, on a PR comment) records them.
The owner and bots don't sign. Exit 0 when everyone has signed, 1 with instructions when someone hasn't.
"""
import json
import os
import sys
import urllib.request

ALLOW = {"al-jpacho", "dependabot[bot]", "github-actions[bot]"}
PHRASE = "I have read the CLA Document and I hereby sign the CLA"


def api(path):
    req = urllib.request.Request(f"https://api.github.com/{path}", headers={"Accept": "application/vnd.github+json", "User-Agent": "cairn-cla-check"})
    if os.environ.get("GH_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GH_TOKEN']}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def needs_signing(login):
    return bool(login) and login not in ALLOW and not login.endswith("[bot]")


def unsigned(authors, signed):
    """Logins (or names, for commits GitHub couldn't tie to an account) that still have to sign."""
    ids = {s.get("id") for s in signed}
    names = {str(s.get("name", "")).lower() for s in signed}
    out = []
    for a in authors:
        if a.get("login") is None:
            out.append(a.get("name") or "an unknown author")
        elif needs_signing(a["login"]) and a.get("id") not in ids and a["login"].lower() not in names:
            out.append(a["login"])
    return sorted(set(out))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    repo, pr = sys.argv[1], sys.argv[2]
    commits = api(f"repos/{repo}/pulls/{pr}/commits?per_page=100")
    authors = [{"login": (c.get("author") or {}).get("login"), "id": (c.get("author") or {}).get("id"), "name": c["commit"]["author"]["name"]} for c in commits]
    try:
        import base64
        f = api(f"repos/{repo}/contents/signatures/v1/cla.json?ref=cla-signatures")
        signed = json.loads(base64.b64decode(f["content"])).get("signedContributors", [])
    except Exception:
        signed = []
    missing = unsigned(authors, signed)
    if not missing:
        print("CLA: everyone in this pull request has signed it, or doesn't need to.")
        return 0
    print(f"CLA: not signed yet by {', '.join(missing)}.")
    print(f"Read CLA.md, then comment on this pull request, exactly:\n\n    {PHRASE}\n")
    print("The signature is recorded on the cla-signatures branch. Then push a commit, or ask the maintainer to re-run this check.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
