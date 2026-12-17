---
name: repo-check-workflow
description: >-
  Use before fixing a bug or changing code in any of the user's repos, or
  starting a new one: one working tree per repo, pull latest, make sure the
  repo has one check command (syntax, lint and tests), add a regression test
  per bug, run the check, review locally and push only when green and the
  user says so.
---

# Repo check workflow

Works with: any coding agent with git and a shell. Examples use Node and npm; swap in your stack's equivalents.

## Rules

- One working tree per repo. Never make new clones, branches or worktrees unless the user asks; never delete an existing tree without asking.
- Never stash, reset or discard local changes you did not make; stop and report them.
- Push only when the check is green and the user said to push. Follow `repo-commit-style` for commits, comments and what may go in the repo.
- Test data is made up. Never commit personal data, account numbers, real client names, spreadsheet or file ids, keys or AI attribution.

## Prerequisites

- Git access to the repo.
- The language toolchain (for example Node and npm).

## Steps

1. **Find the tree.** Run `git worktree list` and look for an existing checkout. Work in the main checkout. Before touching any tree, check for commits not on `origin/main` and uncommitted changes.
2. **Pull latest.** `git fetch`, `git status -sb`, then `git pull --ff-only` on main. If the tree has local changes, stop and report them.
3. **Read `repo-commit-style`** (or the repo's own contributing rules, which win).
4. **Make sure the repo has a check.** One entry point, for example `npm run check`, that runs a syntax pass, a linter (for JavaScript: ESLint flat config, `eslint:recommended` plus bug-catching rules such as `eqeqeq` smart and `no-self-compare`, as a dev dependency only, `node_modules/` gitignored, config kept out of any web build), then every test with the built-in test runner (no extra dependencies). Lint errors fail the check; warnings are counted. If the check is missing, set it up first as its own commit and tune noisy style rules in the config rather than mass-reformatting.
5. **Write the failing test first.** One regression test per bug with made-up data. Run it and confirm it fails on the current code. Every past bug keeps its test so it can never come back.
6. **Fix it.** Smallest safe change. Put logic (especially money math) in shared pure modules testable without the DOM. Pin current outputs with tests before refactoring. Leave a risky fix as a `todo` test and report it rather than half-fixing it.
7. **Run the check.** It must exit 0. It runs locally, so it costs no credits.
8. **Review locally.** Read `git diff origin/main`. If cached web assets changed, bump the service worker cache. Search the diff for personal data, account numbers, real client names, file ids, keys and AI attribution.
9. **Commit locally.** One subject line per fix in the repo's commit style.
10. **Push** only when green and the user says so.

## Verification

- The check exits 0; the new test failed before the fix and passes after.
- `git status -sb` shows the tree clean and ahead of origin only by your commits.

## Failure modes and fixes

| Problem | Fix |
|---|---|
| Tree has someone else's local changes | Stop and report; do not stash or reset. |
| `git pull --ff-only` refuses | Main has diverged; report it and wait for the user. |
| Check fails on lint the fix did not touch | Tune the rule in the config in a separate commit, or report it. |
| Cannot push | Hand over a git bundle on top of current main (`git bundle create fix.bundle origin/main..HEAD`). |

## After

Report the tree used, the commits, the check summary (lint errors and warnings, pass, fail, todo counts) and any data change that must happen at the same moment the code deploys.
