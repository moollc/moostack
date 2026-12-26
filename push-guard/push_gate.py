#!/usr/bin/env python3
"""push_gate.py: every check a push must pass, in one place. Changes nothing in the repo.

  push_gate.py pre-push REMOTE URL       run by the pre-push hook, reads git's ref lines on stdin
  push_gate.py check [REMOTE]            the same checks on the current branch, without pushing (push-safe uses this)
  push_gate.py check [REMOTE] --external also checks http(s) links in web pages

What runs, side by side:
  precheck.py       identity, AI trailers, junk files, secrets, personal strings, names, staged releases
  commit_rules.py   the message of every commit going out (MBT_COMMIT_OK=1 when the owner approved that exact message)
  checks.py         lint, links and house style on a copy of the pushed version and on a copy of what the remote has now:
                    only problems this push adds stop it, older ones are counted
  push-checks.sh    the repo's own release checks, if it has them and zsh is installed
House style, message rules and push-checks.sh apply to the owners listed as "house-owner:" in patterns.conf and to remotes
that are not on GitHub. Someone else's GitHub project has its own style, so only the other checks run there.
Any crash here refuses the push. GIT_HYGIENE_SKIP=1 is the owner's own way past and it says so out loud.
"""
import os
import re
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
sys.dont_write_bytecode = True
from commit_rules import check_message  # noqa: E402
from common import CLEAN, HERE, git, load, run  # noqa: E402
from new_problems import added, lint, unpack  # noqa: E402

ZERO = re.compile(r"^0+$")
def house(url):
    m = re.search(r"github\.com[:/]+([^/]+)/", url)
    if not m:
        return True
    return m[1].lower() in {x.strip().lower() for x in load("house-owner")}


def base_of(sha, old, remote):
    """The version the remote has now, or '' when nothing of this history is there yet."""
    if old and not ZERO.match(old) and git("cat-file", "-t", old, ok=True) == "commit":
        return old
    best = ""
    for ref in git("for-each-ref", "--format=%(refname)", f"refs/remotes/{remote}").splitlines():
        b = git("merge-base", sha, ref, ok=True)
        if b and (not best or git("merge-base", best, b, ok=True) == best):
            best = b
    return best


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    external = "--external" in sys.argv
    if not args or args[0] not in ("pre-push", "check"):
        print(__doc__)
        return 2
    remote = args[1] if len(args) > 1 else "origin"
    if args[0] == "pre-push":
        url, stdin = args[2] if len(args) > 2 else remote, sys.stdin.read()
    else:
        branch = git("branch", "--show-current")
        old = git("rev-parse", "-q", "--verify", f"refs/remotes/{remote}/{branch}", ok=True) or "0" * 40
        url = git("remote", "get-url", remote)
        stdin = f"refs/heads/{branch} {git('rev-parse', 'HEAD')} refs/heads/{branch} {old}\n"
    if os.environ.get("GIT_HYGIENE_SKIP"):
        print("push gate: SKIPPED, nothing was checked (GIT_HYGIENE_SKIP is set)")
        return 0
    refs = [ln.split() for ln in stdin.splitlines() if len(ln.split()) == 4]
    refs = [r for r in refs if not ZERO.match(r[1])]  # deleting a remote ref sends no content
    if not refs:
        print("push gate: no content to check")
        return 0

    own, bad, tmp = house(url), [], tempfile.TemporaryDirectory(prefix="push-gate.")
    with tmp as T, ThreadPoolExecutor(6) as pool:
        pre = pool.submit(run, [sys.executable, os.path.join(HERE, "precheck.py"), "--pre-push", remote, url], input=stdin)
        jobs, done = [], set()
        for local, sha, _, old in refs:
            sha = git("rev-parse", "-q", "--verify", sha + "^{commit}", ok=True)
            if not sha or sha in done:
                continue
            done.add(sha)
            base = base_of(sha, old, remote)
            if base == sha:
                continue
            out = git("rev-list", sha, *([f"^{base}"] if base else []), "--not", "--remotes").split()
            new, was = unpack(sha, os.path.join(T, f"new{len(jobs)}")), unpack(base, os.path.join(T, f"old{len(jobs)}"))
            checks = None
            if own and os.path.isfile(os.path.join(new, "push-checks.sh")) and not shutil.which("zsh"):
                print("push gate: NOT RUN, this repo's own push-checks.sh needs zsh, which is not installed here")
            elif own and os.path.isfile(os.path.join(new, "push-checks.sh")):
                copy = unpack(sha, os.path.join(T, f"run{len(jobs)}"))
                checks = pool.submit(run, ["zsh", "./push-checks.sh"], cwd=copy, env={**CLEAN, "PUSH_SAFE_REPO": copy})
            jobs.append((local, sha, base, out, pool.submit(lint, new, own, external), pool.submit(lint, was, own, False), checks))

        p = pre.result()
        print((p.stdout + p.stderr).rstrip())
        if p.returncode:
            bad.append("precheck")
        for local, sha, base, out, new, was, checks in jobs:
            print(f"push gate: {local.replace('refs/heads/', '')} {sha[:8]}, compared with {base[:8] or 'nothing (first push)'}")
            if own and os.environ.get("MBT_COMMIT_OK") != "1":
                for c in out:
                    msg = git("log", "-1", "--format=%B", c)
                    if re.match(r"(Merge |Revert )", msg):
                        continue
                    for why in check_message(msg):
                        print(f"  ERROR  {c[:8]} commit message {msg.splitlines()[0][:50] if msg else ''!r}: {why}")
                        bad.append("commit message")
            n, w = new.result(), was.result()
            errors, warns = added(n["errors"], w["errors"]), added(n["warnings"], w["warnings"])
            for kind, items in (("ERROR ", errors), ("warn  ", warns)):
                for m in items[:25]:
                    print(f"  {kind} {m}")
                if len(items) > 25:
                    print(f"  {kind} ... {len(items) - 25} more")
            older = len(n["errors"]) + len(n["warnings"]) - len(errors) - len(warns)
            print(f"  lint: {len(errors)} new error(s), {len(warns)} new warning(s)" + (f", {older} older one(s) not counted" if older else ""))
            bad += ["lint"] * bool(errors)
            if checks:
                c = checks.result()
                print("  repo checks: " + ("ok" if not c.returncode else "FAILED\n" + (c.stdout + c.stderr).rstrip()))
                bad += ["push-checks.sh"] * bool(c.returncode)
    if bad:
        print(f"push gate: PUSH REFUSED ({', '.join(dict.fromkeys(bad))}). Fix the errors above, then push again.")
        return 1
    print("push gate: passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
