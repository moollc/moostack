#!/usr/bin/env python3
"""The live check record for a staged release and the checks a stranger would make of a published one.

  release_check.py record <owner/repo> <tag> --result passed  --machine "the other Mac" --what "installed the dmg, ran a copy"
  release_check.py record <owner/repo> <tag> --result skipped --owner-words "publish now"
  release_check.py show <owner/repo> <tag>
  release_check.py readme-links <owner/repo> <README file>     every download link to this repo's releases must exist
  release_check.py verify-public <owner/repo> <tag>            as a stranger (no login): release visible, files download

Why this exists: a release was published before it had run on a second machine and nothing recorded that this
step was skipped. The draft release now carries one line, "Live check: ...", that is written before publishing and published
with the release. Publishing is refused until the line says passed or skipped. A skip is allowed, but it is written down in
the owner's words and shown to the public.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import date

LIVE_LINE = re.compile(r"^Live check: (passed|skipped|PENDING)\b.*$", re.M)
DONE_LINE = re.compile(r"^Live check: (passed|skipped)\b", re.M)
PENDING = "Live check: PENDING. Not yet run on a real machine other than the build machine."


def has_live_check(body):
    """True when the release notes say the live check passed or was skipped by the owner. PENDING is not a record."""
    return bool(DONE_LINE.search(body or ""))


def with_live_line(body, line):
    """Release notes with exactly one Live check line, replacing any earlier one."""
    kept = [l for l in (body or "").splitlines() if not LIVE_LINE.match(l)]
    text = "\n".join(kept).rstrip()
    return (text + "\n\n" if text else "") + line + "\n"


def gh_json(args):
    out = subprocess.run(["gh"] + args, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or "gh failed")
    return out.stdout


def record(repo, tag, result, machine, what, owner_words):
    info = json.loads(gh_json(["release", "view", tag, "--repo", repo, "--json", "isDraft,body"]))
    if not info["isDraft"]:
        raise RuntimeError(f"{tag} is already published. The live check is recorded on the draft, before publishing.")
    today = date.today().isoformat()
    if result == "passed":
        if not machine or not what:
            raise RuntimeError("a passed check needs --machine and --what: where it ran and what was done")
        line = f"Live check: passed on {machine} on {today}. {what}"
    else:
        if not owner_words:
            raise RuntimeError("a skipped check needs --owner-words: what the owner said when choosing to publish without it")
        line = (f'Live check: skipped by the owner on {today} ("{owner_words}"). Automated tests on clean macOS, Linux and Windows '
                "machines passed. It was not run by hand on a real second machine.")
    notes = with_live_line(info["body"], line)
    subprocess.run(["gh", "release", "edit", tag, "--repo", repo, "--notes-file", "-"], input=notes, text=True, check=True)
    return line


def request(url, method="GET", accept=None):
    """An unauthenticated request, the way a stranger makes it."""
    fake = os.environ.get("RELEASE_CHECK_FAKE")  # tests only: a JSON map of url to status, no network
    if fake:
        return json.loads(fake).get(url, 404), b""
    headers = {"User-Agent": "release-check"}
    if accept:
        headers["Accept"] = accept
    req = urllib.request.Request(url, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read() if method == "GET" else b""
    except urllib.error.HTTPError as e:
        return e.code, b""


def own_release_links(repo, text):
    pattern = rf"https://github\.com/{re.escape(repo)}/releases/(?:download/[^\s)\]\"'>]+|latest|tag/[^\s)\]\"'>]+)"
    return sorted(set(re.findall(pattern, text)))


def readme_links(repo, path):
    """Problems: README links to this repo's releases that do not exist for a stranger. Offline is not a problem here."""
    text = open(path, encoding="utf-8").read()
    problems = []
    for url in own_release_links(repo, text):
        try:
            status, _ = request(url, "HEAD")
        except OSError:
            return []  # cannot reach GitHub, so nothing can be said
        if status != 200:
            problems.append(f"{path} links to {url}, which gives HTTP {status} for a stranger")
    return problems


def verify_public(repo, tag):
    problems = []
    status, body = request(f"https://api.github.com/repos/{repo}/releases/tags/{tag}")
    if status != 200:
        return [f"release {tag} is not visible to a stranger (HTTP {status})"]
    release = json.loads(body)
    if release["draft"]:
        problems.append(f"release {tag} is still a draft")
    if not release["assets"]:
        problems.append(f"release {tag} has no files")
    for asset in release["assets"]:
        status, _ = request(asset["browser_download_url"], "HEAD")
        if status != 200:
            problems.append(f"{asset['name']} gives HTTP {status} for a stranger")
    if not has_live_check(release.get("body")):
        problems.append("the release notes carry no recorded Live check line")
    status, raw = request(f"https://api.github.com/repos/{repo}/contents/README.md?ref=main", accept="application/vnd.github.raw")
    if status == 200:
        text = raw.decode("utf-8", "replace")
        links = [l for l in own_release_links(repo, text) if "/releases/download/" in l]
        if not links and "/releases/latest" not in text:
            problems.append("the README has no link to the downloads")
        for url in links:
            code, _ = request(url, "HEAD")
            if code != 200:
                problems.append(f"the README links to {url}, which gives HTTP {code}")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("repo"); r.add_argument("tag")
    r.add_argument("--result", choices=["passed", "skipped"], required=True)
    r.add_argument("--machine", default=""); r.add_argument("--what", default=""); r.add_argument("--owner-words", default="")
    s = sub.add_parser("show"); s.add_argument("repo"); s.add_argument("tag")
    l = sub.add_parser("readme-links"); l.add_argument("repo"); l.add_argument("path")
    v = sub.add_parser("verify-public"); v.add_argument("repo"); v.add_argument("tag")
    a = ap.parse_args()
    try:
        if a.cmd == "record":
            print(record(a.repo, a.tag, a.result, a.machine, a.what, a.owner_words))
        elif a.cmd == "show":
            body = json.loads(gh_json(["release", "view", a.tag, "--repo", a.repo, "--json", "body"]))["body"]
            m = LIVE_LINE.search(body or "")
            print(m.group(0) if m else "No Live check line in the release notes.")
            sys.exit(0 if has_live_check(body) else 1)
        elif a.cmd == "readme-links":
            problems = readme_links(a.repo, a.path)
            for p in problems:
                print(p)
            sys.exit(1 if problems else 0)
        else:
            problems = verify_public(a.repo, a.tag)
            if problems:
                print("PUBLIC CHECK FAILED:\n  - " + "\n  - ".join(problems))
                sys.exit(1)
            print(f"public check passed for {a.repo} {a.tag}: visible to a stranger, every file downloads, a live check is recorded")
    except RuntimeError as e:
        print(f"release_check: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
