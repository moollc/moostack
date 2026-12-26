#!/usr/bin/env python3
"""Find people's names in the lines a push would add. Rule: no person's name in public code.
The only made-up people allowed are John Doe and Jane Doe.

Usage: check_names.py COMMIT [COMMIT...]   what a push would add (run inside the repo)
       check_names.py --tree             every tracked file as it is on disk now
Also refuses the words in ~/.config/git-hygiene/private-terms (clients and projects, one per line). That file stays on this Mac:
it is never in a repo. Names checked and fine for one repo (a font credit, a hospital) go in REPO/.git/precheck-allow.
Prints one line per name: commit<TAB>name<TAB>file. Exit 0 = ran, 3 = could not run (the push check treats that as a problem).
It uses the name detector built into macOS (person_names.m, compiled once into ~/.cache/git-hygiene), so there is no list
of private names to keep anywhere. Ordinary dictionary words the detector mistakes for names are dropped.
Off the Mac, or when clang is missing, a simpler check stands in: a first name from first_names.txt followed by a capitalised
surname. It misses lone first names and names that are also words and it says so on stderr.
Allowed names: `allowed-name:` lines in patterns.conf. Limit: a lone first name that is also a word (Mark, Grace) is not caught.
"""
import os
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import common  # noqa: E402,F401  (UTF-8 output on every system)

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'person_names.m')
BIN = os.path.expanduser('~/.cache/git-hygiene/person_names')
STRINGS = re.compile(r"'((?:[^'\\\n]|\\.){3,})'|\"((?:[^\"\\\n]|\\.){3,})\"|`([^`]{3,})`|>([^<>{}]{3,})<|(?://|/\*|<!--|#)\s*(.{3,})")
PROSE = ('.md', '.txt', '.csv', '.html.txt', '.srt')
PRIVATE = os.path.expanduser('~/.config/git-hygiene/private-terms')
SKIP = re.compile(r'\.(lock|svg|min\.js|min\.css)$|(^|/)package-lock\.json$|(^|/)LICENSE')


# app and film words the dictionary does not hold
EXTRA = set('api app audio backup bio browser calendar clapper clipboard collab coordinates database debug desktop dev est gantt hosp jan feb mar apr jun jul aug sep sept oct nov dec keyboard laptop lifecycle login multiplayer namespace nav offline online petty popup preflight preview redo schnell segoe signup startup sync toolbar tooltip undo upload username webhook widget wiring workflow'.split())


def detector():
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(SRC):
        os.makedirs(os.path.dirname(BIN), exist_ok=True)
        r = subprocess.run(['clang', '-O2', '-fobjc-arc', '-framework', 'Foundation', '-framework', 'NaturalLanguage', SRC, '-o', BIN],
                           capture_output=True, encoding='utf-8')
        if r.returncode:
            raise RuntimeError('the name detector did not compile: ' + r.stderr.strip()[-200:])
    return BIN


def load_words():
    words, names = set(), set()
    with open('/usr/share/dict/words') as f:
        words = {w.strip() for w in f if w[:1].islower()}
    with open('/usr/share/dict/propernames') as f:
        names = {w.strip() for w in f}
    return words | EXTRA, names


def allowed():
    pats = common.load('allowed-name') + common.load('owner-name')
    return re.compile('^(?:%s)$' % '|'.join(pats)) if pats else None


def is_word(w, words):
    w = w.lower()
    return any(x in words for x in (w, w.rstrip('s'), re.sub(r'(ed|es|er|ing)$', '', w), re.sub(r'(ed|er|ing)$', 'e', w), re.sub(r'ies$', 'y', w)))


def keep(name, words, names, ok):
    """True when this looks like a person and not an ordinary word, a code word or an allowed name."""
    if ok and ok.match(name):
        return False
    parts = [p for p in re.split(r"[\s.]+", name) if p]
    if any(not re.match(r"^[A-Z][a-z]+(?:['’-]?[A-Z]?[a-z]+)*$", p) for p in parts):
        parts = [p for p in parts if re.match(r"^[A-Z][a-z]+", p)]
        if not parts:
            return False
    if len(parts) == 1:
        return len(parts[0]) > 2 and not is_word(parts[0], words)
    return parts[0] in names or not all(is_word(p, words) for p in parts)


def first_names():
    with open(os.path.join(HERE, 'first_names.txt'), encoding='utf-8') as f:
        return {ln.strip() for ln in f if ln.strip() and not ln.startswith('#')}


def texts(commit):
    listed = first_names()
    out = subprocess.run(['git', 'show', '--format=%B', '-U0', '--no-color', '--no-ext-diff', commit], capture_output=True, encoding='utf-8', errors='replace').stdout
    path = None
    for ln in out.splitlines():
        if path is None and not ln.startswith('diff --git '):
            if not re.match(r'^[A-Z][A-Za-z-]+: ', ln):
                yield 'commit message', ln
            continue
        if ln.startswith('diff --git '):
            path = ''
        elif ln.startswith('+++ '):
            path = ln[6:].strip()
        elif ln.startswith('+') and path and not SKIP.search(path) and 'precheck-ok' not in ln and len(ln) < 20000:
            ln = ln[1:]
            if ln.strip() in listed and path.endswith('first_names.txt'):
                continue  # this tool's own list of common first names, nothing else in that file is let through
            for p in pieces(path, ln):
                yield path, p


def pieces(path, ln):
    return [ln] if path.endswith(PROSE) else [next(g for g in m.groups() if g) for m in STRINGS.finditer(ln)]


def tree_texts():
    top = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, encoding='utf-8', check=True).stdout.strip()
    for path in subprocess.run(['git', 'ls-files', '-z'], cwd=top, capture_output=True, encoding='utf-8', check=True).stdout.split('\0'):
        full = os.path.join(top, path)
        if not path or SKIP.search(path) or not os.path.isfile(full):
            continue
        with open(full, 'rb') as f:
            raw = f.read()
        if b'\0' in raw[:8000]:
            continue
        for ln in raw.decode('utf-8', 'replace').splitlines():
            if 'precheck-ok' not in ln and len(ln) < 20000:
                yield path, ln


def private_terms():
    if not os.path.exists(PRIVATE):
        return None
    with open(PRIVATE, encoding='utf-8') as f:
        terms = [ln.strip() for ln in f if ln.strip() and not ln.startswith('#')]
    return re.compile(r'(?<![A-Za-z])(?:%s)(?![A-Za-z])' % '|'.join(re.escape(t) for t in terms)) if terms else None


def repo_allow():
    d = subprocess.run(['git', 'rev-parse', '--absolute-git-dir'], capture_output=True, encoding='utf-8').stdout.strip()
    p = os.path.join(d, 'precheck-allow')
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8') as f:
        pats = [ln.strip() for ln in f if ln.strip() and not ln.startswith('#')]
    return re.compile('|'.join('(?:%s)' % x for x in pats)) if pats else None


def simple(rows, lines, ok, fine, seen):
    """A listed first name followed by a capitalised word that is not itself a job or product word."""
    first, hits = first_names(), []
    for (c, path), t in zip(rows, lines):
        for m in re.finditer(r"\b(?=([A-Z][a-z]+) ((?:[A-Z]\.? )?(?:Mc|Mac|O['\u2019]|De|Van )?[A-Z][a-z]{2,}(?:-[A-Z][a-z]+)?)\b)", t):
            name = f"{m[1]} {m[2]}"
            if m[1] in first and m[2].lower() not in EXTRA and not (ok and ok.match(name)) and (name, path) not in seen and not (fine and fine.search(name)):
                seen.add((name, path))
                hits.append((c, name, path))
    return hits


def find(commits):
    """Names and private terms in the given commits, or in the whole tree when commits is None."""
    full = sys.platform == 'darwin' and os.path.exists(SRC) and (os.path.exists(BIN) or shutil.which('clang')) and not os.environ.get('GIT_HYGIENE_SIMPLE_NAMES')
    words, names = load_words() if full else (set(), set())
    ok, tool, private, fine = allowed(), detector() if full else None, private_terms(), repo_allow()
    rows, lines, hits, seen = [], [], [], set()
    if commits is None:
        source = [('tree', ((p, x) for p, ln in tree_texts() for x in [ln]))]
    else:
        source = [(c, texts(c)) for c in commits]
    for c, items in source:
        for path, t in items:
            for m in (private.finditer(t) if private else ()):
                if (m[0], path) not in seen and not (fine and fine.search(m[0])):
                    seen.add((m[0], path))
                    hits.append((c, m[0], path))
            if commits is None:
                for x in pieces(path, t):
                    x = re.sub(r'<[^>]*>|\\n|\\', ' ', x)
                    if re.search(r'\b[A-Z][a-z]', x):
                        rows.append((c, path))
                        lines.append(x)
                continue
            t = re.sub(r'<[^>]*>|\\n|\\', ' ', t).replace('\n', ' ')
            if re.search(r'\b[A-Z][a-z]', t):
                rows.append((c, path))
                lines.append(t)
    if not lines:
        return hits
    if not full:
        print('simpler check for names here: only a common first name with a surname is caught', file=sys.stderr)
        return hits + simple(rows, lines, ok, fine, seen)
    r = subprocess.run([tool], input='\n'.join(lines), capture_output=True, encoding='utf-8', timeout=120)
    if r.returncode:
        raise RuntimeError('the name detector stopped: ' + r.stderr.strip()[-200:])
    for ln in r.stdout.splitlines():
        n, name = ln.split('\t', 1)
        c, path = rows[int(n) - 1]
        if (name, path) not in seen and not (fine and fine.search(name)) and keep(name, words, names, ok):
            seen.add((name, path))
            hits.append((c, name, path))
    return hits


if __name__ == '__main__':
    try:
        for c, name, path in find(None if sys.argv[1:] == ['--tree'] else sys.argv[1:]):
            print(f'{c[:8]}\t{name}\t{path}')
    except Exception as e:  # never pass silently when the check could not run
        print(f'check_names: {e}', file=sys.stderr)
        sys.exit(3)
