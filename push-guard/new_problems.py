#!/usr/bin/env python3
"""new_problems.py: runs checks.py on two versions of a repo and reports only what the newer one adds. Changes nothing.

  new_problems.py BEFORE AFTER [--house-style]     run inside the repo; BEFORE may be empty or all zeros

Used by push_gate.py on the owner's computers and by the shared push guard on GitHub, so both judge a push the same way.
Exit 1 when the newer version adds an error. Older problems are counted, never blocked.
"""
import json
import os
import re
import sys
import tarfile
import tempfile
from collections import Counter

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from common import CLEAN, HERE, git, run  # noqa: E402


def unpack(sha, folder):
    os.makedirs(folder)
    if sha:
        tar = folder + ".tar"
        git("-c", "core.autocrlf=false", "-c", "core.eol=lf", "archive", "-o", tar, sha)  # line endings as committed, also on Windows
        with tarfile.open(tar) as t:
            # links are not followed or needed here and Windows may refuse to make them
            keep = [m for m in t.getmembers() if m.isdir() or m.isfile()]
            t.extractall(folder, members=keep, **({"filter": "tar"} if hasattr(tarfile, "tar_filter") else {}))
        os.remove(tar)
    return folder


def lint(folder, style, external):
    report = folder + ".json"
    cmd = [sys.executable, os.path.join(HERE, "checks.py"), folder, "--report", report]
    cmd += ["--house-style"] * style + ["--external"] * external
    p = run(cmd, env=CLEAN)
    if not os.path.isfile(report):
        raise SystemExit("push check: checks.py did not finish:\n" + (p.stdout + p.stderr)[-1500:])
    with open(report, encoding="utf-8") as fh:
        return json.load(fh)


def key(msg):
    """Same problem, whatever line it sits on. A style problem is the same one even if the file moved."""
    k = re.sub(r":\d+(:\d+)?:", ":", msg, count=1)
    return k.split(":", 1)[1] if re.search(r': (comma before "and"|long dash|credits an AI)', k) else k


def added(new, old):
    left, out = Counter(map(key, old)), []
    for m in new:
        if left[key(m)]:
            left[key(m)] -= 1
        else:
            out.append(m)
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    before, after = args
    if before.strip("0") and git("cat-file", "-t", before, ok=True) != "commit":
        git("fetch", "-q", "origin", before, ok=True)  # after a force push the old version is not in the clone
    if not before.strip("0") or git("cat-file", "-t", before, ok=True) != "commit":
        # a new branch, or a version the remote no longer has: compare with the default branch
        main_tip = git("rev-parse", "-q", "--verify", "refs/remotes/origin/HEAD", ok=True) or git("rev-parse", "-q", "--verify", "refs/remotes/origin/" + os.environ.get("DEFAULT_BRANCH", "main"), ok=True)
        before = git("merge-base", after, main_tip, ok=True) if main_tip else ""
        if before == git("rev-parse", after):
            before = ""
    style = "--house-style" in sys.argv
    with tempfile.TemporaryDirectory(prefix="push-check.") as t:
        new = lint(unpack(after, os.path.join(t, "new")), style, False)
        old = lint(unpack(before, os.path.join(t, "old")), style, False)
    errors, warns = added(new["errors"], old["errors"]), added(new["warnings"], old["warnings"])
    on_github = os.environ.get("GITHUB_ACTIONS") == "true"
    for kind, word, items in (("error", "ERROR ", errors), ("warning", "warn  ", warns)):
        for m in items[:50]:
            print(f"::{kind}::{m}" if on_github else f"  {word} {m}")
        if len(items) > 50:
            print(f"  ... {len(items) - 50} more")
    older = len(new["errors"]) + len(new["warnings"]) - len(errors) - len(warns)
    print(f"Content check: {len(errors)} new error(s), {len(warns)} new warning(s), {older} older one(s) not counted.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
