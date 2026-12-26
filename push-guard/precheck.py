#!/usr/bin/env python3
"""precheck.py: strong check of what is about to be pushed. Reads only; changes nothing. Runs on macOS, Linux and Windows.

  precheck.py                        commits not yet on any remote (what a push would send)
  precheck.py --all                  audit every commit on every local branch
  precheck.py --pre-push REMOTE URL  used by the git pre-push hook (reads refs on stdin)
  precheck.py --identity [--all | SHA...]   only step 1

Checks (README.md in this folder says why, all patterns live in patterns.conf):
  1 identity   author and committer emails, AI and Cursor trailers
  2 files      junk and secret-shaped paths, big blobs (warn over 5 MB, error over 50 MB)
  3 secrets    key and token patterns in added lines (always an error)
  4 personal   this computer's paths, personal emails, process names, people's names:
               error when the remote is PUBLIC or unknown, warning when it is private
  5 history    a push that would rewrite published history is flagged
  6 releases   nothing is published without a private draft that was tested first
  7 app proof  repos in app-proof.conf: a change needs a proof that it was tested through the app itself
  8 review     the same repos: a reviewed tree with no confirmed finding open
More personal patterns can come from GUARD_PERSONAL_PATTERNS, one per line, the same secret the guard on GitHub reads.
Silence a line you checked with "precheck-ok" on it. GIT_HYGIENE_SKIP=1 skips everything for one push (not a habit).
Exit 1 when any error was found.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from common import HERE, ZERO, git, load, option, rule, run  # noqa: E402

errors = warns = 0


def err(msg):
    global errors
    errors += 1
    print("  ERROR  " + msg)


def warn(msg):
    global warns
    warns += 1
    print("  warn   " + msg)


def lines(*args):
    return [x for x in git(*args, ok=True).splitlines() if x]


def either(patterns, flags=0):
    return re.compile("|".join(patterns) or r"(?!)", flags)


def identity(commits):
    """Problems with who wrote the commits, one line each."""
    allowed, trailer = either(load("allowed-email")), either(load("trailer"), re.I)
    out = []
    for c in commits:
        subject = git("log", "-1", "--format=%s", c)[:50]
        for e in sorted(set(git("log", "-1", "--format=%ae%n%ce", c).splitlines())):
            if not allowed.fullmatch(e):
                out.append(f"BAD EMAIL  {c[:8]}  {e}  ({subject})")
        for ln in git("log", "-1", "--format=%B", c).splitlines():
            if trailer.match(ln):
                out.append(f"BAD TRAILER {c[:8]}  {ln}")
                break
    return out


def visibility(slug, url):
    if "github.com" not in url:
        return "unknown"
    if shutil.which("gh"):
        p = run(["gh", "repo", "view", slug, "--json", "visibility", "-q", ".visibility"])
        if p.returncode == 0 and p.stdout.strip():
            return p.stdout.strip()
    # no gh or no login, as on a cloud machine: a stranger can see a public repo and gets "not found" for a private one
    try:
        req = urllib.request.Request(f"https://github.com/{slug}", method="HEAD", headers={"User-Agent": "precheck"})
        with urllib.request.urlopen(req, timeout=10):
            return "PUBLIC"
    except urllib.error.HTTPError as e:
        return "PRIVATE" if e.code == 404 else "unknown"
    except OSError:
        return "unknown"


def has_beta(slug, url, vis):
    """The private beta that belongs to one of the owner's public repos, or '' when pushing here needs no approval."""
    owner, _, name = slug.partition("/")
    if option("public-copies") or "github.com" not in url or vis == "PRIVATE" or name.lower().endswith("-beta"):
        return ""
    if owner.lower() not in {x.strip().lower() for x in load("house-owner")}:
        return ""
    beta = f"{slug}-beta"
    known = os.path.join(HERE, "betas.conf")
    if os.path.isfile(known) and name.lower() in {x.strip().lower() for x in load("has-beta", known)}:
        return beta  # listed, so it also holds on a machine that cannot see private repos
    found = shutil.which("gh") and run(["gh", "repo", "view", beta, "--json", "visibility", "-q", ".visibility"]).returncode == 0
    return beta if found else ""


def allow_list():
    p = os.path.join(git("rev-parse", "--absolute-git-dir"), "precheck-allow")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as fh:
        pats = [rule(ln.strip()) for ln in fh if ln.strip() and not ln.startswith("#")]
    return re.compile("|".join(f"(?:{x})" for x in pats)) if pats else None


def main():
    args = sys.argv[1:]
    if "--identity" in args:
        shas = [a for a in args if not a.startswith("--")]
        shas = shas or lines("rev-list", "--branches", *([] if "--all" in args else ["--not", "--remotes"]))
        bad = identity(shas)
        print("\n".join(bad + ["identity check: FIX BEFORE PUSHING (see README.md, section 'Fixing it')" if bad else f"identity check: clean ({len(shas)} commits checked)"]))
        return 1 if bad else 0
    if "-h" in args or "--help" in args:
        print(__doc__)
        return 0
    if os.environ.get("GIT_HYGIENE_SKIP"):
        print("precheck: skipped (GIT_HYGIENE_SKIP set)")
        return 0
    if not git("rev-parse", "--git-dir", ok=True):
        print("precheck: not inside a git repo")
        return 2
    prepush, everything = "--pre-push" in args, "--all" in args
    named = [a for a in args if not a.startswith("-")]
    remote = named[0] if named else next(iter(lines("remote")), "")

    # ---- the remote and who can see it
    vis, slug = "no-remote", ""
    if remote:
        # git hands the hook the address it really pushes to, which can differ from the one it fetches from
        url = (named[1] if prepush and len(named) > 1 else "") or git("remote", "get-url", remote, ok=True) or remote
        slug = re.sub(r"\.git$", "", re.sub(r"^.*github\.com(:\d+)?[:/]+", "", url).rstrip("/"))
        vis = visibility(slug, url)
    problem = warn if vis in ("PRIVATE", "no-remote") else err

    # ---- which commits
    commits, forced_refs, tags, pushed, early = [], [], [], [], []
    if everything:
        commits = lines("rev-list", "--branches")
    elif prepush:
        # The owner works on the default branch, so a new remote branch is refused. The first push of a new repo is fine,
        # GIT_NEW_BRANCH_OK=1 overrides when the owner asked for one and a cloud machine may add branches to a private repo.
        heads = len(lines("ls-remote", "--heads", remote or "origin"))
        refs = [ln for ln in sys.stdin.read().splitlines() if len(ln.split()) == 4]
        beta = has_beta(slug, url, vis) if any(ln.split()[1] != ZERO for ln in refs) else ""
        if beta and os.environ.get("PUBLIC_COPY_OK", "").lower() != slug.split("/")[1].lower():
            early.append(f"{slug} is the public repo of an app that has a beta. Push to {beta} instead. The public repo only gets an approved copy: "
                         f"the approval step sets PUBLIC_COPY_OK={slug.split('/')[1]} for that one push")
        for ln in refs:
            _, lsha, rref, rsha = ln.split()
            if lsha == ZERO:
                continue
            if rref.startswith("refs/tags/"):
                tags.append(rref[len("refs/tags/"):])
            is_branch = rref.startswith("refs/heads/")
            if is_branch:
                pushed.append(lsha)
            if rsha == ZERO:
                if is_branch and heads and os.environ.get("GIT_NEW_BRANCH_OK") != "1" and not (option("private-branches") and vis == "PRIVATE"):
                    early.append(f"new remote branch {rref[len('refs/heads/'):]}: push the default branch only, no feature branches "
                                 "(set GIT_NEW_BRANCH_OK=1 only if the owner asked)")
                commits += lines("rev-list", lsha, "--not", "--remotes")
            else:
                if run(["git", "merge-base", "--is-ancestor", rsha, lsha]).returncode:
                    forced_refs.append(rref)
                p = run(["git", "rev-list", f"{rsha}..{lsha}"])
                commits += p.stdout.split() if not p.returncode else lines("rev-list", lsha, "--not", "--remotes")
    else:
        commits = lines("rev-list", "--branches", "--not", "--remotes")
    commits = list(dict.fromkeys(commits))
    top = git("rev-parse", "--show-toplevel", ok=True) or os.getcwd()
    print(f"precheck: {len(commits)} commit(s) to check in {os.path.basename(top)}, remote={remote or 'none'} visibility={vis}")
    for m in early:
        err(m)
    if not commits and not early and not tags:
        print("precheck: nothing to check")
        return 0

    print("[1/8] identity")
    bad = identity(commits)
    for b in bad:
        err(b)
    if not bad:
        print("  ok")

    print("[2/8] files")
    before, junk = errors + warns, either(load("path"))
    for c in commits:
        for ln in git("diff-tree", "--root", "--no-commit-id", "-r", "-z", "--diff-filter=AM", c, ok=True).split("\0:"):
            head, _, path = ln.partition("\0")
            path = path.rstrip("\0")
            if not path:
                continue
            if junk.search(path) and not path.endswith(".env.example"):
                err(f"{c[:8]} adds a path that should not be committed: {path}")
            if vis == "PUBLIC" and os.path.basename(path) in ("BETA.md", "betas.conf"):
                err(f"{c[:8]} puts {path} in a public repo. It belongs only in the private beta, leave it out of the copy")
            size = git("cat-file", "-s", head.split()[3], ok=True)
            size = int(size) if size.isdigit() else 0
            if size > 5242880:
                (err if size > 52428800 else warn)(f"{c[:8]} adds a {size // 1048576} MB file: {path}")
    if errors + warns == before:
        print("  ok")

    print("[3/8] secrets   [4/8] personal and process strings")
    before, fine = errors + warns, allow_list()
    extra = []
    for ln in os.environ.get("GUARD_PERSONAL_PATTERNS", "").splitlines():
        ln = ln.strip()
        if ln.startswith("personal: "):
            extra.append(rule(ln[10:]))
        elif ln and not ln.startswith("#") and not re.match(r"[a-z-]+: ", ln):
            extra.append(rule(ln))
    known = os.path.join(HERE, "betas.conf")
    if vis == "PUBLIC" and os.path.isfile(known):  # a public repo does not say which apps have a private beta
        extra += [rf"\b{re.escape(x.strip())}-beta\b" for x in load("has-beta", known)]
    secret, personal = either(load("secret"), re.I), either(load("personal") + extra)
    seen = {}
    for c in commits:
        diff = git("show", "--format=", "-U0", "--no-color", "--no-ext-diff", c, "--", ".", ":(exclude)*.lock", ":(exclude)package-lock.json",
                   ":(exclude)*.svg", ":(exclude)*.min.js", ok=True)
        added = [x for x in diff.split("\n") if x.startswith("+") and not x.startswith("+++") and "precheck-ok" not in x]
        hits = [m[0] for x in added for m in secret.finditer(x) if not re.search(r"""["'][A-Z_]+["']$""", m[0])]
        for m in hits[:3]:
            if not (fine and fine.search(m)):
                err(f"{c[:8]} secret-shaped text: {m[:10]}... ({len(m)} chars)")
        for m in sorted({m[0] for x in added for m in personal.finditer(x)})[:6]:
            if not (fine and fine.search(m)):
                seen.setdefault(m, []).append(c[:8])
    for m, where in seen.items():
        problem(f"personal or process string '{m}' in added lines of {len(where)} commit(s), first in {where[0]} (check: git log -S'{m}' --oneline)")
    # people's names: only John Doe and Jane Doe may stand in for a person
    p = run([sys.executable, os.path.join(HERE, "check_names.py"), *commits]) if commits else None
    if p and p.returncode == 0:
        if p.stderr.strip():
            print("  note   " + p.stderr.strip())
        for ln in p.stdout.splitlines():
            if ln.count("\t") >= 2:
                c, name, path = ln.split("\t", 2)
                problem(f"{c} a real person or client in {path}: '{name}'. Use John Doe or Jane Doe. If it is neither, add it to .git/precheck-allow")
    elif p:
        problem(f"the check for people's names could not run: {(p.stdout + p.stderr).strip()}")
    if errors + warns == before:
        print("  ok")

    print("[5/8] history")
    before = warns
    for r in forced_refs:
        warn(f"this push would rewrite published history of {r} (force push). Read README.md 'Why a force-push does not clean a public repo' first")
    if not prepush:
        for ln in lines("for-each-ref", "--format=%(refname:short) %(upstream:short)", "refs/heads"):
            b, _, up = ln.partition(" ")
            if up and run(["git", "merge-base", "--is-ancestor", up, b]).returncode:
                warn(f"{b} has diverged from {up}: a push needs --force (history rewrite)")
    if warns == before:
        print("  ok")

    print("[6/8] staged releases")
    before, checker = errors + warns, os.path.join(HERE, "release_check.py")
    if vis == "PUBLIC" and os.environ.get("STAGED_RELEASE_OK") != "1":
        for t in tags:
            draft = run(["gh", "release", "view", t, "--repo", slug, "--json", "isDraft", "-q", ".isDraft"]).stdout.strip() if shutil.which("gh") else ""
            if draft != "true":
                err(f"tag {t} would publish to the public repo {slug} with no private draft release. Build and upload a draft (gh release create {t} --draft ...), "
                    "test those exact files, then publish the draft. STAGED_RELEASE_OK=1 only if the owner approved skipping it")
            elif run([sys.executable, checker, "show", slug, t]).returncode:
                err(f"the draft for {t} has no recorded live check. Test it on a real machine, then: release_check.py record {slug} {t} --result passed "
                    '--machine ... --what ... (or --result skipped --owner-words "..." if the owner chose to publish untested). The line is published with the release')
    # a public README must not link to downloads that do not exist yet (a stranger would hit a 404)
    readme = run(["git", "show", "HEAD:README.md"])
    if vis == "PUBLIC" and slug and os.environ.get("README_LINKS_OK") != "1" and readme.returncode == 0:
        with tempfile.TemporaryDirectory() as t:
            f = os.path.join(t, "README.md")
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(readme.stdout)
            bad = [x.replace(f, "README.md") for x in run([sys.executable, checker, "readme-links", slug, f]).stdout.splitlines()]
        if bad:
            err(f"README.md links to this repo's releases that do not exist for a stranger. Publish the release first, then the README. {' '.join(bad[:2])} "
                "README_LINKS_OK=1 only if the owner approved")
    # any workflow that can publish a release must also be able to stop at a draft
    publishes = False
    flows = lines("ls-files", ".github/workflows/*.yml", ".github/workflows/*.yaml")
    for wf in flows:
        text = git("show", f"HEAD:{wf}", ok=True)
        if re.search(r"gh release create|action-gh-release|create-release|release-action", text):
            publishes = True
            if not re.search(r"--draft|draft: *true", text):
                warn(f"{wf} can publish a release without a draft step. Stage first: upload to a draft, test, then publish the same files")
    if publishes and ".github/workflows/verify-release.yml" not in flows:
        warn("this repo publishes releases but has no .github/workflows/verify-release.yml, which checks every published release as a stranger would. "
             "Add it with: install_release_guard.sh <repo path>")
    if errors + warns == before:
        print("  ok")

    # ---- 7 and 8: these repos are tested through the app and reviewed. Their tools live beside its checks on one drive.
    # The rule follows the code: the GitHub name or the local folder name is enough. A missing tool is never a pass.
    listed, tools = False, "this computer"
    proof = os.path.join(HERE, "app-proof.conf")
    if os.path.isfile(proof):
        repos = {x.strip() for x in load("repo", proof)}
        listed = bool(repos & {re.sub(r"-beta$", "", os.path.basename(x)) for x in (slug, top)})
    if listed:
        places = [os.path.expanduser(x.strip()) for x in load("tools", proof)]
        tools = next((x for x in places if os.path.isdir(os.path.join(x, "mbt-phase2", "checks"))), places[-1] if places else tools)
        for t in ("mbt-app-proof", "mbt-review-proof", "mbt-push-checks"):
            if not os.access(os.path.join(tools, "bin", t), os.X_OK):
                err(f"{t} is missing in {tools}, so this repo cannot be checked. Is the drive with its checks connected?")
        # everything below tests the files checked out here, so exactly those files must be what is pushed
        for c in pushed:
            if git("rev-parse", c + "^{tree}") != git("rev-parse", "HEAD^{tree}"):
                err(f"{c[:8]} is not the version checked out here, so the checks below would test something else")
        if run(["git", "diff", "--quiet", "HEAD", "--"]).returncode:
            err("there are uncommitted edits here, so the checks below would test something else")
        print("[app] whole app: names, then real typing in the browser")
        whole = os.path.join(tools, "bin", "mbt-push-checks")
        if not os.access(whole, os.X_OK) or subprocess.run([whole, top], check=False).returncode:
            err("the whole app check failed (above)")
    for step, title, tool in ((7, "tested through the app", "mbt-app-proof"), (8, "independent review", "mbt-review-proof")):
        print(f"[{step}/8] {title}")
        path = os.path.join(tools, "bin", tool)
        if listed and os.access(path, os.X_OK):
            p = run([path, "verify", "--repo", top, "--commits", *commits], env={**os.environ, "HOME": os.path.dirname(tools)})
            print((p.stdout + p.stderr).rstrip())
            if p.returncode:
                err(f"{title}: not proven (above)")
        elif not listed:
            print("  not required for this repo")

    print(f"precheck: {errors} error(s), {warns} warning(s)")
    if errors:
        print("precheck: FIX BEFORE PUSHING. Fixing: README.md section 'Fixing it'.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
