#!/usr/bin/env python3
"""Points at wording in a build spec that could limit the people who use the finished product.

It only points. It can't know whether the owner asked for a limit or a platform demands it, so SKILL.md
says how to sort what it finds.

  python3 limit_check.py SPEC [SPEC ...]    print what it finds
  python3 limit_check.py --hook             Claude Code PostToolUse hook, JSON on stdin
"""
import json
import pathlib
import re
import sys
import zoneinfo

HOOK_LIMIT = 9000  # Claude Code passes on at most 10,000 characters
SPEC_NAME = re.compile(r"(?<![a-z])(?:specs?|specification|prd|requirements|brief)(?![a-z])", re.I)
SPEC_TYPES = {"", ".md", ".markdown", ".txt", ".html"}
AMOUNT = r"\d[\d,.]*(?:[- ][a-z]+)?"


def country_names():
    """From the time zone tables that come with macOS and Linux. Empty where the computer has none."""
    for folder in zoneinfo.TZPATH:
        table = pathlib.Path(folder, "iso3166.tab")
        if table.is_file():
            rows = [line.split("\t")[1] for line in table.read_text(encoding="utf-8").splitlines() if line[:1] not in ("", "#")]
            return sorted({re.sub(r" \(.*\)", "", r) for r in rows}, key=len, reverse=True)
    return []


COUNTRIES = country_names()
PLACE = "|".join(
    [r"(?:Africa|America|Antarctica|Asia|Atlantic|Australia|Europe|Indian|Pacific)/\w+(?:/\w+)?", r"UTC ?[+\u2212-] ?\d+",
     r"[a-z]{2}-[A-Z]{2}\b", r"[A-Z]\w+-based\b", r"(?:US|UK|EU|USD|EUR|GBP|CAD|JMD)\b(?!\$)",
     r"(?:English|Spanish|French|Portuguese|German|Italian|Dutch|Chinese|Japanese|Korean|Arabic|Hindi|Russian)\b"]
    + ([r"(?:%s)(?:n|an|ian)?\b" % "|".join(map(re.escape, COUNTRIES))] if COUNTRIES else []))

KINDS = [
    ("ADMITS IT IS A GUESS", "The spec's own words say this was the writer's idea.", re.compile(
        r"\b(?:proposed|proposals?|assumed|assumptions?|not (?:constraints )?supplied by|open decisions?)\b", re.I)),
    ("ONE PLACE, LANGUAGE OR KIND OF PERSON", "Anyone else may get the wrong thing.", re.compile(r"\b(?:%s)" % PLACE)),
    ("HARD LIMIT", "Nobody can go past it.", re.compile(
        r"\b(?:max(?:imum)?|at most|up to|no more than|limit(?:ed)?(?: (?:of|to))?|cap(?:ped)?(?: (?:of|at))?) (?:of )?" + AMOUNT
        + r"|\bminimum (?:[a-z]+ ){0,2}\d+|\brolling \d+-\w+|\bno (?:more )?\w+ after \w+"
        + r"|\b\d+ to \d+\b(?! (?:working|days?|weeks?|months?)\b)(?: ?[a-z]+)?", re.I)),
    ("ONLY ONE CHOICE", "Anyone who needs a second one, or another kind, is stuck.", re.compile(
        r"\b(?:only|one|single) (?:(?!per |after )[a-z]+ )?(?:account|user|device|phone|calendar|language|currency|platform|browser|voice)\b"
        r"|\bhard-?coded\b", re.I)),
    ("DEFAULT", "Everyone gets this unless they find the setting.", re.compile(
        r"\bdefault(?!\w)(?! \w+\()[^.;|,)]{2,50}|\b(?:on|off) by default\b|\b[a-z][a-z ]{2,40} \((?:on|off)\)", re.I)),
    ("LEFT OUT", "People may ask for this and it won't be there.", re.compile(
        r"\b(?:non-goals?|out of scope|not supported|unsupported|(?:in|for) MVP)\b", re.I)),
]


def find(text):
    """One entry per wording and kind: [kind, wording, line number, words around it, times seen]."""
    out = {}
    for number, line in enumerate(text.splitlines(), 1):
        for part in re.split(r"(?<=[.;!?])\s+|\|", line):
            part = part.strip(" \t*-#\ufeff\\")
            for kind, _, pattern in KINDS:
                for m in pattern.finditer(part):
                    # An admission matters for the sentence it sits in. A limit matters once, however often it is repeated.
                    key = part if kind == KINDS[0][0] else re.sub(r"\bminutes?\b", "min", m.group(0).strip().lower())
                    around = part if len(part) >= 40 else line.strip()  # a short sentence says little on its own
                    entry = out.setdefault((kind, key), [kind, m.group(0).strip(), number, around, 0])
                    entry[4] += 1
    return list(out.values())


def report(name, found):
    lines = [f"{name}: {len(found)} wordings that could limit users"]
    for kind, meaning, _ in KINDS:
        hits = [f for f in found if f[0] == kind]
        if hits:
            lines += ["", f"{kind} ({len(hits)}). {meaning}"]
        for _, wording, number, part, times in hits:
            again = f", {times} times" if times > 1 else ""
            lines.append(f'  line {number}{again}: "{wording}" in: {part[:140]}')
    if not COUNTRIES:
        lines += ["", "Country names were not checked, because this computer has no country table."]
    return "\n".join(lines)


def texts(value, titles):
    """Every string inside a tool's answer, unpacking JSON that arrives as text. Collects titles on the way."""
    if isinstance(value, str):
        try:
            inner = json.loads(value) if value.lstrip()[:1] in ("{", "[") else None
        except ValueError:
            inner = None
        return texts(inner, titles) if inner is not None else [value]
    if isinstance(value, dict):
        titles += [v for k, v in value.items() if k == "title" and isinstance(v, str)]
        value = list(value.values())
    return [t for v in value for t in texts(v, titles)] if isinstance(value, list) else []


def hook(data):
    """Runs after a tool reads or writes something. Says nothing unless it was a spec with findings."""
    tool_input, titles = data.get("tool_input") or {}, []
    path = pathlib.Path(str(tool_input.get("file_path") or ""))
    if tool_input.get("offset"):
        return  # a later page of a file it has already reported on
    if path.is_file():
        name, text = path.name, path.read_text(encoding="utf-8", errors="replace")
    else:
        text = "\n".join(texts(data.get("tool_response"), titles))
        name = titles[0] if titles else ""
    if not SPEC_NAME.search(name) or pathlib.Path(name).suffix.lower() not in SPEC_TYPES or name == "requirements.txt":
        return
    found = find(text)
    if not found:
        return
    note = report(name, found)
    if len(note) > HOOK_LIMIT:
        note = note[:HOOK_LIMIT].rsplit("\n", 1)[0] + "\n  The list is cut here. Run limit_check.py on the spec for the rest."
    note += "\n\nThe owner wants every limit nobody asked for shown to them before anything is built. The spec-limit-check skill has the steps."
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": note}}))


if __name__ == "__main__":
    if sys.argv[1:] == ["--hook"]:
        try:
            hook(json.load(sys.stdin))
        except Exception:
            pass  # a bug here must never block real work
    elif len(sys.argv) > 1:
        for spec in sys.argv[1:]:
            print(report(spec, find(pathlib.Path(spec).read_text(encoding="utf-8", errors="replace"))))
    else:
        sys.exit(__doc__)
