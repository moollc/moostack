#!/usr/bin/env python3
"""Single source of the commit message rules. Used by the git commit-msg hook (every model and tool)
and by the Claude command gate (~/.claude/hooks/commit_gate.py), so the two can never drift.

  python3 commit_rules.py check <message file>     exit 1 and print the problems when the message breaks a rule
"""
import re
import sys

# Longest message the owner has accepted is ~6 short feature clauses. Nine-clause
# messages were rejected as not succinct.
MAX_CLAUSES = 7
MAX_MESSAGE_CHARS = 180

# Message style rules that are objectively checkable.
BANNED_SUBSTRINGS = (
    ("feat:", "conventional-commit prefix"),
    ("fix:", "conventional-commit prefix"),
    ("chore:", "conventional-commit prefix"),
    ("refactor:", "conventional-commit prefix"),
    ("\u2014", "em dash"),
    ("\u2013", "en dash"),
    (" and ", "the word 'and' (use a comma)"),
    ("when you", "process description (state features, not triggers)"),
    (";", "semicolon (use a comma)"),
    # Housekeeping such as cleanup is a dev event, not a user-facing feature.
    # State what the user gets, never the housekeeping that produced it.
    ("cleanup", "dev event (say what the user gets, not the housekeeping)"),
    ("clean up", "dev event (say what the user gets, not the housekeeping)"),
    ("tidy", "dev event"),
    ("housekeeping", "dev event"),
    ("dead code", "dev event"),
    ("lint", "dev event"),
    ("rename", "dev event unless the user sees the new name"),
    ("bump", "dev event (version bumps are implicit in a push)"),
    ("wire up", "dev jargon (state the capability, not the plumbing)"),
    ("hook up", "dev jargon (state the capability, not the plumbing)"),
)



def check_message(msg):
    problems = []
    # Conventional-commit prefixes, scoped or not: feat:, feat(chat):, fix!:
    if re.match(r"^(feat|fix|chore|refactor|docs|style|test|perf|build|ci)(\([^)]*\))?!?:", msg.strip(), re.I):
        problems.append("conventional-commit prefix, state the feature plainly")
    if "\n" in msg.strip():
        problems.append("message must be ONE line")
    lowered = msg.lower()
    for bad, why in BANNED_SUBSTRINGS:
        if bad in lowered:
            problems.append("contains %s: %r" % (why, bad.strip() or bad))
    if re.search(r"\bv?\d+\.\d+\b", msg):
        problems.append("contains a version number (versions belong in code, not the message)")
    stripped = msg.strip()
    if stripped and stripped[0].isupper() and not stripped.startswith(("AI ", "PO ", "SW ")):
        problems.append("should be lowercase")
    if re.search(r"\.(js|html|css|json|md|ps1|bat)\b", lowered):
        problems.append("names a file (state features, not files)")
    clauses = [c for c in msg.split(",") if c.strip()]
    if len(clauses) > MAX_CLAUSES:
        problems.append(
            "too many clauses (%d), keep it succinct, group related features "
            "into one label (e.g. 'opengate live production updates' rather "
            "than listing each gear type)" % len(clauses)
        )
    if len(msg) > MAX_MESSAGE_CHARS:
        problems.append("too long (%d chars), the owner's messages are short feature labels" % len(msg))
    return problems


def main():
    if len(sys.argv) != 3 or sys.argv[1] != "check":
        print(__doc__); sys.exit(2)
    lines = [l for l in open(sys.argv[2], encoding="utf-8", errors="replace").read().splitlines() if not l.startswith("#")]
    msg = "\n".join(lines).strip()
    if not msg or re.match(r"^(Merge |Revert |fixup! |squash! |amend! )", msg):
        sys.exit(0)
    problems = check_message(msg)
    if problems:
        print("Commit message rules blocked this commit:")
        for pr in problems:
            print("  - " + pr)
        print("\nRules: one line, lowercase, commas only, features not process, no version numbers, no file names, no feat:/fix:.")
        print("Commit only when the owner asked. If he approved this exact message, commit with MBT_COMMIT_OK=1 in front.")
        sys.exit(1)


if __name__ == "__main__":
    main()
