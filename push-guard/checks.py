#!/usr/bin/env python3
"""checks.py: lint and link checks for push_gate.py. Reads a folder (an archive of what will be pushed) and changes nothing.

  checks.py FOLDER [--external] [--house-style] [--report FILE]

Errors (exit 1): Python syntax, invalid JSON, shell syntax, ruff failures and broken local links in HTML
(href, src, srcset, css url() in style tags and attributes; root-relative links resolve from the nearest folder with a CNAME,
else the repo root). Warnings: missing anchors, shell files without the executable bit, tools not installed,
shellcheck findings, python imports nobody declares, long lines pasted twice in one guide.
Markdown: a link to a file or section that is not there is an error.
--house-style adds the owner's writing rules: in guides (.md, .txt) a comma before "and", a long dash or an AI credit is an
error; in code and web pages the first two are warnings. "precheck-ok" on a line silences it there.
--report writes every finding as JSON, so push_gate.py can tell new problems from old ones.
A .push-safe-ignore file at the repo root lists paths to skip. --external also checks http(s) links (off by default: slow and needs the network).
"""
import ast
import fnmatch
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen

ROOT = os.path.abspath(sys.argv[1])
EXTERNAL = "--external" in sys.argv
HOUSE_STYLE = "--house-style" in sys.argv
REPORT = sys.argv[sys.argv.index("--report") + 1] if "--report" in sys.argv else ""
SKIP = {".git", "THIRD_PARTY", "node_modules", "vendor", "dist", "build", "runs", "__pycache__"}
SKIP_SCHEMES = ("mailto:", "tel:", "javascript:", "data:", "blob:", "sms:", "about:")
errors, warns = [], []
for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8", errors="replace")
TEXT = {"capture_output": True, "encoding": "utf-8", "errors": "replace"}


def shell(name):
    """Where bash or zsh is. On Windows the first bash can be the Linux subsystem, so take the one that came with git."""
    if os.name == "nt" and name == "bash" and shutil.which("git"):
        d = os.path.dirname(shutil.which("git"))
        for up in ("..", "../..", "../../.."):
            for sub in ("bin", "usr/bin"):
                p = os.path.normpath(os.path.join(d, up, sub, "bash.exe"))
                if os.path.isfile(p):
                    return p
    return shutil.which(name)


def err(msg):
    errors.append(msg)
    print("  ERROR  " + msg)


def warn(msg):
    warns.append(msg)
    print("  warn   " + msg)


files = []
for d, ds, fs in os.walk(ROOT):
    ds[:] = sorted(x for x in ds if x not in SKIP)
    for f in sorted(fs):
        files.append(os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/"))


# .push-safe-ignore at the repo root: one glob per line (fnmatch on the path, or a folder prefix ending in /). # starts a comment.
IGNORE = []
if os.path.isfile(os.path.join(ROOT, ".push-safe-ignore")):
    with open(os.path.join(ROOT, ".push-safe-ignore"), encoding="utf-8") as fh:
        IGNORE = [ln.strip() for ln in fh if ln.strip() and not ln.strip().startswith("#")]


def ignored(rel):
    return any(rel.startswith(g) if g.endswith("/") else fnmatch.fnmatch(rel, g) for g in IGNORE)


files = [f for f in files if not ignored(f)]


def read(rel):
    with open(os.path.join(ROOT, rel), "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def shebang(rel):
    try:
        with open(os.path.join(ROOT, rel), "rb") as fh:
            first = fh.readline(200)
    except OSError:
        return ""
    return first.decode("utf-8", "replace").strip() if first.startswith(b"#!") else ""


# ---- python and json
print("[lint 1/7] python and json syntax")
n0 = len(errors)
for rel in files:
    if rel.endswith(".py") or "python" in shebang(rel):
        try:
            ast.parse(read(rel), rel)
        except SyntaxError as e:
            err(f"{rel}:{e.lineno}: python syntax error: {e.msg}")
    elif rel.endswith(".json") and not rel.endswith("package-lock.json"):
        try:
            json.loads(read(rel))
        except ValueError as e:
            err(f"{rel}: invalid JSON: {e}")
if len(errors) == n0:
    print("  ok")

# ---- ruff
print("[lint 2/7] ruff")
n0 = len(errors)
py = [f for f in files if f.endswith(".py")]
if not py:
    print("  no python files")
elif not shutil.which("ruff"):
    warn("ruff is not installed: python lint skipped (brew install ruff)")
else:
    cmd = ["ruff", "check", "--no-cache", "--quiet", "--output-format", "concise", "--extend-exclude", "THIRD_PARTY"]
    if not any(os.path.exists(os.path.join(ROOT, c)) for c in ("ruff.toml", ".ruff.toml", "pyproject.toml")):
        cmd += ["--select", "E9,F63,F7,F82"]
    p = subprocess.run(cmd + ["."], cwd=ROOT, **TEXT)
    if p.returncode != 0:
        for line in (p.stdout + p.stderr).strip().splitlines()[:None if REPORT else 15]:
            err("ruff: " + line)
    else:
        print("  ok")

# ---- shell
print("[lint 3/7] shell scripts")
n0, w0 = len(errors), len(warns)
sh_files = []
for rel in files:
    sb = shebang(rel)
    if rel.endswith((".sh", ".bash", ".command", ".zsh")) or re.search(r"\b(ba|z|da)?sh\b", sb):
        sh_files.append((rel, sb))
for rel, sb in sh_files:
    interp = "zsh" if ("zsh" in sb or rel.endswith(".zsh")) else "bash"
    if shell(interp):
        p = subprocess.run([shell(interp), "-n", rel], cwd=ROOT, **TEXT)
        if p.returncode != 0:
            err(f"{rel}: {interp} syntax error: {p.stderr.strip().splitlines()[0] if p.stderr.strip() else 'see ' + interp + ' -n'}")
    if sb and not os.access(os.path.join(ROOT, rel), os.X_OK):
        warn(f"{rel}: has a shebang but is not executable (chmod +x, then git add)")
if shutil.which("shellcheck"):
    sc = [r for r, sb in sh_files if "zsh" not in sb and not r.endswith(".zsh")]
    if sc:
        p = subprocess.run(["shellcheck", "-S", "error", "-f", "gcc"] + sc, cwd=ROOT, **TEXT)
        for line in p.stdout.strip().splitlines()[:None if REPORT else 10]:
            warn("shellcheck: " + line)
else:
    if sh_files:
        print("  (shellcheck not installed: only syntax checked)")
if len(errors) == n0 and len(warns) == w0:
    print("  ok")


# ---- html links
class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.ids = [], set()
        self.in_style = False

    def _url(self, val, line):
        if val and val.strip():
            self.links.append((val.strip(), line))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        line = self.getpos()[0]
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        if tag == "base":
            return
        for k in ("href", "src", "poster", "data-src"):
            if k in a and tag != "meta":
                self._url(a[k], line)
        if tag == "meta" and a.get("property") in ("og:image", "twitter:image"):
            self._url(a.get("content"), line)
        if a.get("srcset"):
            for part in a["srcset"].split(","):
                tok = part.strip().split(" ")[0]
                self._url(tok, line)
        if a.get("style"):
            for m in re.findall(r"url\(([^)]+)\)", a["style"]):
                self._url(m.strip("'\" "), line)
        if tag == "style":
            self.in_style = True

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            for m in re.findall(r"url\(([^)]+)\)", data):
                self._url(m.strip("'\" "), self.getpos()[0])


def site_root(rel):
    d = os.path.dirname(rel)
    while True:
        if os.path.exists(os.path.join(ROOT, d, "CNAME")):
            return d
        if not d:
            return ""
        d = os.path.dirname(d)


def resolve(rel, path):
    bases = [os.path.dirname(rel)]
    if path.startswith("/"):
        bases = [site_root(rel)]
        # no CNAME: an app may serve any folder above the page as its root
        d = os.path.dirname(rel)
        while not bases[0] and d:
            bases.append(d)
            d = os.path.dirname(d)
    for base in bases:
        target = os.path.normpath(os.path.join(ROOT, base, path.lstrip("/")))
        if not target.startswith(ROOT):
            continue
        for cand in (target, os.path.join(target, "index.html"), target + ".html"):
            if os.path.isfile(cand):
                return cand
    return None


print("[lint 4/7] html links")
n0, w0 = len(errors), len(warns)
html = [f for f in files if f.endswith((".html", ".htm"))]
parsed = {}


def parse(rel):
    if rel not in parsed:
        p = Links()
        try:
            p.feed(read(rel))
        except Exception as e:  # malformed html should not stop the run
            warn(f"{rel}: html parse trouble: {e}")
        parsed[rel] = p
    return parsed[rel]


external = {}
for rel in html:
    for url, line in parse(rel).links:
        if url.startswith(SKIP_SCHEMES) or any(t in url for t in ("{{", "${", "<%", "{%")):
            continue
        if url.startswith(("http://", "https://")):
            external.setdefault(url.split("#")[0], f"{rel}:{line}")
            continue
        if url.startswith("//"):
            continue
        u = urlsplit(url)
        path = unquote(u.path)
        if not path:
            target = os.path.join(ROOT, rel)
        else:
            target = resolve(rel, path)
            if target is None:
                err(f"{rel}:{line}: broken link: {url}")
                continue
        if u.fragment and target.endswith((".html", ".htm")) and u.fragment not in ("top",):
            trel = os.path.relpath(target, ROOT).replace(os.sep, "/")
            if u.fragment not in parse(trel).ids:
                warn(f"{rel}:{line}: anchor not found: {url}")

if EXTERNAL and external:
    def probe(item):
        url, where = item
        try:
            req = Request(url, method="HEAD", headers={"User-Agent": "push-safe/1"})
            code = urlopen(req, timeout=12).status
        except Exception as e:
            code = getattr(e, "code", None)
            if code in (405, 501, 403):
                try:
                    code = urlopen(Request(url, headers={"User-Agent": "push-safe/1"}), timeout=12).status
                except Exception as e2:
                    code = getattr(e2, "code", str(e2)[:60])
            elif code is None:
                code = str(e)[:60]
        return url, where, code
    with ThreadPoolExecutor(8) as ex:
        for url, where, code in ex.map(probe, list(external.items())[:200]):
            if isinstance(code, int) and code < 400:
                continue
            if isinstance(code, int) and code in (401, 403, 429, 999):
                warn(f"{where}: link answered {code} (may block scripts): {url}")
            elif isinstance(code, int):
                err(f"{where}: external link {code}: {url}")
            else:
                warn(f"{where}: external link not reachable ({code}): {url}")
elif external:
    print(f"  ({len(external)} external link(s) not checked: pass --external)")
if not html:
    print("  no html files")
elif len(errors) == n0 and len(warns) == w0:
    print(f"  ok ({len(html)} html file(s))")


# ---- markdown links and repeats
print("[lint 5/7] markdown links")
n0, w0 = len(errors), len(warns)
guides = [f for f in files if f.lower().endswith((".md", ".mdx"))]
every = set()
for d, ds, fs in os.walk(ROOT):
    ds[:] = [x for x in ds if x != ".git"]
    r = os.path.relpath(d, ROOT).replace(os.sep, "/")
    every.add(r)
    every.update(posixpath.normpath(posixpath.join(r, f)) for f in fs)


def prose(rel):
    """(line number, text with inline code blanked, text as written) outside fenced code."""
    fence = ""
    for n, line in enumerate(read(rel).splitlines(), 1):
        m = re.match(r"\s*(`{3,}|~{3,})", line)
        if m and not fence:
            fence = m[1]
            continue
        if fence:
            if re.match(r"\s*" + re.escape(fence[0]) + "{%d,}\\s*$" % len(fence), line):
                fence = ""
            continue
        yield n, re.sub(r"(`+)(?!`).+?(?<!`)\1(?!`)", "`x`", line), line


sections = {}


def section_ids(rel):
    if rel not in sections:
        out, seen, fence = set(), {}, False
        prev = ""
        for line in read(rel).splitlines():
            if re.match(r"\s*(```|~~~)", line):
                fence = not fence
            if fence:
                continue
            out.update(re.findall(r"""<[^>]+\b(?:id|name)=["']([^"']+)""", line))
            m = re.match(r" {0,3}#{1,6}\s+(.*?)\s*#*\s*$", line)
            head = m[1] if m else (prev if prev.strip() and re.match(r"(=+|-+)\s*$", line) else "")
            prev = line
            if not head:
                continue
            head = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", head).strip().lower()
            slug = re.sub(r"[^\w\- ]", "", re.sub(r"[`*]|<[^>]+>", "", head)).replace(" ", "-")
            k = seen.get(slug, 0)
            seen[slug] = k + 1
            out.add(f"{slug}-{k}" if k else slug)
        sections[rel] = out
    return sections[rel]


for rel in guides:
    long_lines = {}
    for n, line, written in prose(rel):
        body = written.strip()
        if len(body) >= 80 and not set(body) <= set("|-: "):
            if body in long_lines:
                warn(f"{rel}:{n}: same line as line {long_lines[body]}, pasted twice? {body[:70]}")
            long_lines.setdefault(body, n)
        if "precheck-ok" in line:
            continue
        urls = re.findall(r"\]\(\s*<?([^)\s>]+)>?[^)]*\)", line) + re.findall(r"^\s{0,3}\[[^\]^][^\]]*\]:\s+<?(\S+?)>?(?:\s|$)", line)
        for url in urls:
            if re.match(r"[a-zA-Z][\w+.-]*:|//", url) or any(t in url for t in ("{{", "${", "<", "@SKILLS@")):
                continue
            path, _, frag = unquote(url).partition("#")
            path = path.split("?")[0]
            target = rel if not path else posixpath.normpath(posixpath.join("" if path.startswith("/") else posixpath.dirname(rel), path.lstrip("/")))
            if target.startswith(".."):
                continue  # a GitHub page such as ../../releases
            if target not in every:
                err(f"{rel}:{n}: link to a file that is not in the repo: {url}")
            elif frag and target.lower().endswith((".md", ".mdx")) and frag.lower() not in {s.lower() for s in section_ids(target)}:
                err(f"{rel}:{n}: link to a section that does not exist: {url}")
if len(errors) == n0 and len(warns) == w0:
    print(f"  ok ({len(guides)} guide(s))")

# ---- python imports nobody declares
print("[lint 6/7] python imports")
w0 = len(warns)
declared = ""
for f in files:
    b = os.path.basename(f).lower()
    if (b.startswith("requirements") and b.endswith((".txt", ".in"))) or b in ("pyproject.toml", "setup.py", "setup.cfg", "pipfile"):
        declared += read(f).lower().replace("-", "_") + "\n"
if py and declared:
    std = set(getattr(sys, "stdlib_module_names", ())) | set(sys.builtin_module_names)
    if not hasattr(sys, "stdlib_module_names"):
        lib = os.path.dirname(os.__file__)
        for d in (lib, os.path.join(lib, "lib-dynload")):
            if os.path.isdir(d):
                std |= {x.split(".")[0] for x in os.listdir(d) if x != "site-packages"}
    std |= {"tomllib", "winreg", "msvcrt", "winsound", "_winapi"}
    host = {"DaVinciResolveScript", "fusionscript", "BlackmagicFusion", "bpy", "bmesh", "mathutils", "maya", "hou", "nuke", "unreal"}
    alias = {"PIL": "pillow", "cv2": "opencv", "yaml": "pyyaml", "sklearn": "scikit_learn", "skimage": "scikit_image", "bs4": "beautifulsoup4",
             "dateutil": "python_dateutil", "dotenv": "python_dotenv", "serial": "pyserial", "docx": "python_docx", "pptx": "python_pptx",
             "fitz": "pymupdf", "AppKit": "pyobjc", "Foundation": "pyobjc", "Quartz": "pyobjc", "objc": "pyobjc", "Vision": "pyobjc"}
    local = {os.path.splitext(os.path.basename(f))[0] for f in py} | {part for f in py for part in posixpath.dirname(f).split("/")}
    for rel in py:
        try:
            tree = ast.parse(read(rel), rel)
        except SyntaxError:
            continue
        optional = {id(x) for t in ast.walk(tree) if isinstance(t, ast.Try) and t.handlers for b in t.body for x in ast.walk(b)}
        for node in ast.walk(tree):
            if id(node) in optional:
                continue
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) and node.module and not node.level else []
            for top in {x.split(".")[0] for x in names}:
                if top not in std | host | local and alias.get(top, top).lower() not in declared:
                    warn(f"{rel}:{node.lineno}: imports {top}, which is not in the repo or its requirements")
if len(warns) == w0:
    print("  ok" if py and declared else "  nothing to compare")

# ---- the owner's writing rules
print("[lint 7/7] house style")
n0, w0 = len(errors), len(warns)
AI_NAME = r"(?:claude|chatgpt|gpt|openai|anthropic|codex|gemini|copilot|cursor|an? (?:ai|llm)|ai(?: coding)? (?:agent|tool|assistant|model)s?)\b"
CREDIT = re.compile(r"\b(?:co-?authored|authored|written|coded|programmed|developed)\b[^.;]{0,40}?\b(?:by|with|using)\b[^.;,]{0,25}?\b" + AI_NAME
                    + r"|\bgenerated (?:with|by)\W{0,4}claude code", re.I)
CODE = (".py", ".sh", ".command", ".zsh", ".bash", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html", ".htm", ".css", ".rs", ".swift", ".yml", ".yaml")
if not HOUSE_STYLE:
    print("  not asked for")
else:
    for rel in files:
        low = rel.lower()
        if re.search(r"licen[cs]e|copying|notice|(^|/)ofl", low):
            continue
        guide = low.endswith((".md", ".mdx", ".txt"))
        if not guide and not low.endswith(CODE):
            continue
        say = err if guide else warn
        prev = ""
        for n, line, *_ in (prose(rel) if guide else enumerate(read(rel).splitlines(), 1)):
            if "precheck-ok" in line or len(line) > 20000 or (not guide and len(line) > 500):
                prev = ""
                continue
            short = line.strip()
            m = re.search(r",\s+and\b", line, re.I)
            if m:
                say(f'{rel}:{n}: comma before "and": ...{line[max(0, m.start() - 40):m.end() + 20].strip()}')
            elif guide and prev.rstrip().endswith(",") and re.match(r"\s*and\b", line):
                say(f'{rel}:{n}: comma before "and" (line break): {short[:60]}')
            m = re.search("[\u2013\u2014]", line)
            if m:
                say(f"{rel}:{n}: long dash: ...{line[max(0, m.start() - 40):m.end() + 20].strip()}")
            m = CREDIT.search(line)
            if m:
                err(f"{rel}:{n}: credits an AI tool: {m[0][:80]}")
            prev = line
    if len(errors) == n0 and len(warns) == w0:
        print("  ok")

if REPORT:
    with open(REPORT, "w", encoding="utf-8") as fh:
        json.dump({"errors": errors, "warnings": warns}, fh)
print(f"lint: {len(errors)} error(s), {len(warns)} warning(s)")
sys.exit(1 if errors else 0)
