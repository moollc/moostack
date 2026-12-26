#!/usr/bin/env python3
"""install.py: sets moostack up on this machine. Works on macOS, Linux, Windows and cloud machines. Run it again to update.

  python3 install.py            copies the skills to every agent found here
  python3 install.py --mine     also turns on the push check, for the owner of this GitHub account
  python3 install.py --cloud    says this is a throwaway cloud machine, when that is not noticed by itself

The owner is also recognised by the gh login or the git email. A skill you made or changed yourself is never replaced.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path(os.path.expanduser("~"))
MARK = ".moostack.json"  # what was installed, so an update can tell your edits from ours
SKIP = shutil.ignore_patterns("__pycache__", ".venv", "venv", ".DS_Store")
AGENTS = {".claude": "skills", ".codex": "skills", ".cursor": "skills", ".agents": "skills", ".gemini": "skills"}


def run(*cmd, **kw):
    try:
        return subprocess.run([str(c) for c in cmd], capture_output=True, encoding="utf-8", errors="replace", check=False, **kw)
    except OSError as e:
        return subprocess.CompletedProcess(cmd, 127, "", str(e))


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def contents(folder):
    return {p.relative_to(folder).as_posix(): digest(p) for p in sorted(folder.rglob("*"))
            if p.is_file() and p.name not in (MARK, ".DS_Store") and not {"__pycache__", ".venv", "venv"} & set(p.relative_to(folder).parts)}


def put(source, target):
    """Copy one skill. Returns new, updated, same or kept (yours, left alone)."""
    now = contents(source)
    if target.is_symlink():
        return "kept"
    state = "new"
    if target.exists():
        if not target.is_dir():
            return "kept"
        there = contents(target)
        try:
            ours = json.loads((target / MARK).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            if there != now:
                return "kept"
            ours = now  # copied by hand and unchanged, so later updates may replace it
            (target / MARK).write_text(json.dumps(now, indent=1), encoding="utf-8")
        if any(there.get(f) != h for f, h in ours.items()):
            return "kept"
        if ours == now:
            return "same"
        if any(f in there and f not in ours and there[f] != now[f] for f in now):
            return "kept"
        for f in set(ours) - set(now):
            (target / f).unlink()
        state = "updated"
    shutil.copytree(source, target, dirs_exist_ok=True, ignore=SKIP)
    (target / MARK).write_text(json.dumps(now, indent=1), encoding="utf-8")
    return state


def skills():
    bundles = sorted(p.parent for p in HERE.glob("*/SKILL.md"))
    places = [HOME / a / s for a, s in AGENTS.items() if (HOME / a).is_dir()] or [HOME / ".claude" / "skills"]
    config = HOME / ".gemini" / "config" / "skills"
    if config.is_dir():
        places = [config if p == HOME / ".gemini" / "skills" else p for p in places]
    for place in places:
        place.mkdir(parents=True, exist_ok=True)
        done = {}
        for b in bundles:
            done.setdefault(put(b, place / b.name), []).append(b.name)
        print(f"skills  {place}: " + ", ".join(f"{len(done[k])} {k}" for k in ("new", "updated", "same", "kept") if k in done))
        if "kept" in done:
            print("        left alone because they are yours: " + ", ".join(done["kept"]))
    return places[0]


def is_owner():
    rules = (HERE / "push-guard" / "patterns.conf").read_text(encoding="utf-8")
    owners = {x.lower() for x in re.findall(r"^house-owner: (\S+)", rules, re.M)}
    if run("gh", "api", "user", "-q", ".login").stdout.strip().lower() in owners:
        return True
    email = run("git", "config", "--global", "user.email").stdout.strip()
    ours = [e for e in re.findall(r"^allowed-email: (\S+)", rules, re.M) if "users" in e]
    return bool(email) and any(re.fullmatch(e, email) for e in ours)


def is_cloud():
    names = ("CLAUDE_CODE_REMOTE", "CODESPACES", "GITPOD_WORKSPACE_ID", "CI")
    return any(os.environ.get(n, "").lower() not in ("", "0", "false") for n in names) or any(os.path.exists(p) for p in ("/.dockerenv", "/run/.containerenv"))


def fuller_copy():
    """A checkout with the owner's full set of rules, when this computer has one. It wins over the copy that comes with moostack."""
    note = HOME / ".config" / "git-hygiene" / "tools.path"
    places = [Path(note.read_text(encoding="utf-8").splitlines()[0])] if note.is_file() and note.stat().st_size else []
    for p in [*places, HOME / "git-hygiene"]:
        whole = (p / ".git").exists() or ((p.parent / ".git").exists() and (p / "betas.conf").is_file())
        if whole and (p / "patterns.conf").is_file():
            return p
    return None


def push_check(cloud):
    tools = fuller_copy()
    if tools:
        if not run("git", "-C", tools, "status", "--porcelain").stdout.strip():
            p = run("git", "-C", tools, "pull", "-q", "--ff-only")
            print("push    " + (f"{tools} is up to date" if not p.returncode else f"{tools} could not be updated, using it as it is"))
        else:
            print(f"push    {tools} has local changes, using it as it is")
    if not tools or not (tools / "install_system_hooks.py").is_file():
        tools = HOME / ".moostack" / "push-guard"  # a fixed place, so this folder may be deleted afterwards
        if tools != HERE / "push-guard":
            shutil.copytree(HERE / "push-guard", tools, dirs_exist_ok=True, ignore=SKIP)
    p = run(sys.executable, tools / "install_system_hooks.py", *(["--cloud"] if cloud else []))
    good = p.returncode == 0
    print("push    " + (f"every git push is checked from now on ({tools})" if good else "NOT ON:\n" + (p.stdout + p.stderr).strip()))
    return good


def main():
    args = set(sys.argv[1:])
    if args - {"--mine", "--cloud"}:
        print(__doc__)
        return 2
    first, good = skills(), True
    if "--mine" in args or is_owner():
        good = push_check("--cloud" in args or is_cloud())
    else:
        print("push    not turned on, it carries the rules of this account's owner. If that is you: --mine")
    print(f"done    new sessions load the skills by themselves. In this one, open {first / '<name>' / 'SKILL.md'}" if good else "done, except for the push check above")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
