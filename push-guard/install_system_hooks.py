#!/usr/bin/env python3
"""install_system_hooks.py: makes every `git push` on this account go through push_gate.py, in every repo, old or new.
The same on macOS, Linux, Windows (Git for Windows) and cloud machines. Needs git and Python 3.9 or newer.

  install_system_hooks.py            turn it on, or refresh it after this folder changed or moved
  install_system_hooks.py --cloud    the same for a throwaway cloud machine: also sets the owner's name and noreply address as the
                                     commit author, lets a new branch go to a private repo, as the guard on GitHub does
                                     and lets approved copies go to a public repo, because the approval pass runs there
  install_system_hooks.py --check    say whether it is on and list repos under the home folder that opt out
  install_system_hooks.py --off      turn it off

It writes a small dispatcher for each hook to ~/.config/git-hygiene/hooks, notes where this folder is and sets core.hooksPath in
the global git config. The dispatcher is a copy, so if this folder goes missing pushes are refused, not let through.
"""
import os
import shutil
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from common import HERE, SETTINGS, WINDOWS, git, load, run  # noqa: E402

HOOKS = os.path.join(SETTINGS, "hooks")
NOTE = os.path.join(SETTINGS, "tools.path")
# push-to-checkout, proc-receive and post-index-change are left out: git behaves differently or slower when they merely exist
NAMES = """applypatch-msg pre-applypatch post-applypatch pre-commit pre-merge-commit prepare-commit-msg commit-msg post-commit
pre-rebase post-checkout post-merge post-rewrite pre-push pre-auto-gc pre-receive update post-receive post-update
reference-transaction sendemail-validate""".split()


def slashes(path):
    return path.replace(os.sep, "/")


def dispatcher():
    with open(os.path.join(HERE, "system-hooks", "dispatch"), encoding="utf-8") as fh:
        text = fh.read()
    # on a Mac /bin/sh starts a second shell each time and git runs several hooks per commit
    if sys.platform == "darwin" and os.path.exists("/bin/dash"):
        text = text.replace("#!/bin/sh", "#!/bin/dash", 1)
    return text


def current(path):
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            return fh.read() == dispatcher()
    except OSError:
        return False


def write(path, text):
    with open(path + ".new", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    os.chmod(path + ".new", 0o755)
    os.replace(path + ".new", path)


def is_on():
    now = git("config", "--global", "core.hooksPath", ok=True)
    return now, bool(now) and os.path.normcase(os.path.normpath(os.path.expanduser(now))) == os.path.normcase(os.path.normpath(HOOKS))


def check():
    now, on = is_on()
    bad = not on
    print(f"ok    git uses {HOOKS}" if on else f"OFF   core.hooksPath is '{now or 'not set'}'")
    fresh = all(current(os.path.join(HOOKS, n)) for n in NAMES)
    print("ok    dispatcher is current" if fresh else "OLD   dispatcher missing or out of date, run install_system_hooks.py")
    where = ""
    if os.path.isfile(NOTE):
        with open(NOTE, encoding="utf-8") as fh:
            where = fh.readline().strip()
    found = os.path.isfile(os.path.join(where, "push_gate.py")) if where else False
    print(f"ok    checks: {where}" if found else "GONE  checks not found, pushes are refused")
    for t in ("ruff", "shellcheck", "gh"):
        if not shutil.which(t):
            print(f"note  {t} is not installed, its part is skipped or simpler")
    home, skip = os.path.expanduser("~"), {"Library", ".Trash", "node_modules", "AppData"}
    for d, ds, fs in os.walk(home):
        if ".git" in ds or ".git" in fs:
            own = run(["git", "-C", d, "config", "--local", "core.hooksPath"]).stdout.strip()
            if own:
                print(f"NOT COVERED  {d} sets its own core.hooksPath ({own})")
        deep = os.path.relpath(d, home).count(os.sep) >= 5
        ds[:] = [] if deep else [x for x in ds if x not in skip and x != ".git"]
    return 1 if bad or not fresh or not found else 0


def main():
    args = sys.argv[1:]
    if args not in ([], ["--cloud"], ["--check"], ["--off"]):
        print(__doc__)
        return 2
    if args == ["--check"]:
        return check()
    now, on = is_on()
    if args == ["--off"]:
        if not on:
            print(f"not on (core.hooksPath is '{now or 'not set'}')")
            return 0
        git("config", "--global", "--unset", "core.hooksPath")
        print("off. Hooks inside each repo still run. Run this again to turn it on")
        return 0
    if now and not on:
        print(f"stopped: core.hooksPath is already '{now}'. Nothing was changed.")
        return 1
    os.makedirs(HOOKS, exist_ok=True)
    for n in NAMES:
        write(os.path.join(HOOKS, n), dispatcher())
    write(NOTE, slashes(HERE) + "\n" + slashes(sys.executable) + "\n")
    options = os.path.join(SETTINGS, "options")
    if args == ["--cloud"]:
        write(options, "private-branches\npublic-copies\n")
        name, _, email = load("owner-identity")[0].partition(" ")
        git("config", "--global", "user.name", name)
        git("config", "--global", "user.email", email)
        print(f"ok    commits here are by {name} <{email}>")
    git("config", "--global", "core.hooksPath", slashes(HOOKS))
    if WINDOWS:
        print("note  this covers git from PowerShell, cmd, Git Bash and apps. Git inside the Linux subsystem needs its own install")
    return check()


if __name__ == "__main__":
    sys.exit(main())
