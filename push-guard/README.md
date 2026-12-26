# push guard

One shared GitHub check that every repo runs on each push. Local git hooks only run on one computer, so cloud agents
and GitHub apps skip them. This check runs on GitHub instead, so a push that breaks the rules fails no matter who
made it.

It reads only the commits a push adds. Old history is never checked.

## What it checks

1. **Identity:** author and committer emails must be the moollc GitHub noreply address, or GitHub's own.
2. **AI credit:** no co-author lines for AI tools, no Claude-Session lines, no "Generated with" lines.
3. **Commit message:** one line, lowercase, commas only, no "and", no dev words such as lint, fix or cleanup, no file
   names, no version numbers.
4. **Files:** no junk or key files (.env, .DS_Store, node_modules, keys). Over 50 MB fails, over 5 MB warns.
5. **Secrets:** no key or token shaped text in added lines.
6. **Personal names and paths:** in added lines and file paths, read from the repo's `GUARD_PERSONAL_PATTERNS` secret, never from a file. A hit
   fails a public repo and warns on a private one. The matched text is never printed, since public logs are public.
   Without the secret this check is skipped, with a notice.
7. **Branches:** public repos take the default branch only. Private repos may add branches.
8. **History:** a force push gets a warning.
9. **Content:** the pushed files are compared with the version before the push. New problems fail: code or JSON that does
   not parse, a link to a file or section that is not there, a comma before "and", a long dash or an AI credit in a guide.
   Smaller ones warn. Problems that were there before are only counted. See [checks.py](checks.py).

A line holding `precheck-ok` is skipped by the secret, personal, link and writing checks.

## Adding it to a repo

Copy [caller.yml](caller.yml) into the repo as `.github/workflows/push-guard.yml`. The check itself lives in this
repo's [.github/workflows/guard.yml](../.github/workflows/guard.yml).
The content checks are [new_problems.py](new_problems.py) and [checks.py](checks.py).

For the personal check, add a repository secret named `GUARD_PERSONAL_PATTERNS` with one extended regex per line.
A line that starts with `personal: ` counts without that prefix. Any other `kind: ` line is skipped, so a whole
patterns file can be pasted in.

## Stopping a bad push before it leaves

The guard on GitHub can only mark a push as failed after it lands. On a computer you can also check before the push goes
out, in every repo at once. It needs git and Python 3.9 or newer, no login.

The `install.py` at the top of this repo does all of this for the owner. By hand, on a cloud machine (put this in the environment's setup script):

```
git clone --depth 1 https://github.com/moollc/moostack ~/.push-guard
python3 ~/.push-guard/push-guard/install_system_hooks.py --cloud
```

Linux or macOS: the same two lines without `--cloud`. Windows, in PowerShell with Git for Windows installed:

```
git clone --depth 1 https://github.com/moollc/moostack "$HOME\.push-guard"
python "$HOME\.push-guard\push-guard\install_system_hooks.py"
```

- `--cloud` also sets the repo owner as the commit author and lets a new branch go to a private repo.
- `--check` says whether it is on, `--off` turns it off.
- Set `GUARD_PERSONAL_PATTERNS` on the machine for the personal check, with the same text as the repository secret.
- If the folder goes missing, pushes are refused with the reason. `git push --no-verify` still skips it, which the guard on
  GitHub then reports.
- Names of people: a common first name with a surname is caught. A full name check runs only on the owner's Macs.

## Options

The caller can pass inputs under `with:`:

- `allow-words`: banned commit words this repo allows, as a comma list. Empty by default, so the full ban applies.
- `extra-allowed-emails`: extra commit emails this repo allows, as a comma list.

## Limits

A workflow runs after GitHub has taken the push, so it marks a bad push as failed rather than refusing it. On a
personal account GitHub has no push rules that run before a push lands.
