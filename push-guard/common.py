"""common.py: the few things every check needs, written once so they work the same on macOS, Linux and Windows."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
CONF = os.environ.get("GIT_HYGIENE_CONF") or os.path.join(HERE, "patterns.conf")
SETTINGS = os.path.join(os.path.expanduser("~"), ".config", "git-hygiene")
WINDOWS = os.name == "nt"
ZERO = "0" * 40
# the checks run git in other folders, so a hook's own repo settings must not follow them there
CLEAN = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k.startswith("GIT_HYGIENE")}

for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)


def run(cmd, **kw):
    """subprocess.run with text in UTF-8 whatever the system's own encoding is."""
    kw.setdefault("capture_output", True)
    return subprocess.run(cmd, encoding="utf-8", errors="replace", check=False, **kw)


def git(*args, ok=False):
    p = run(["git", *args])
    if p.returncode and not ok:
        raise SystemExit(f"push check: git {' '.join(args[:3])} failed: {p.stderr.strip()}")
    return p.stdout.strip() if not p.returncode else ""


def rule(pattern):
    """A grep -E pattern as a Python one."""
    return pattern.replace("[[:space:]]", r"\s").replace("[:space:]", r"\s")


def load(kind, path=None):
    """Every `kind: pattern` line of patterns.conf."""
    with open(path or CONF, encoding="utf-8") as fh:
        return [rule(ln[len(kind) + 2:].rstrip("\n")) for ln in fh if ln.startswith(kind + ": ")]


def option(name):
    """True when the installer was told so on this machine (the `options` file next to the hooks)."""
    try:
        with open(os.path.join(SETTINGS, "options"), encoding="utf-8") as fh:
            return name in fh.read().split()
    except OSError:
        return False
