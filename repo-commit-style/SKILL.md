---
name: repo-commit-style
description: >-
  Use before committing, pushing, writing code comments or adding files in
  any of the user's repos: push rules, lowercase outcome-style commit
  messages, comment style, commit authorship and no developer-only content in
  user-facing repos. A repo's own contributing rules win over this skill.
---

# Repo commit style

Works with: any coding agent with git.

This is one owner's house style, offered as a template. Change the specifics (authorship, branch policy) to match the repo you work in.

## Push rules

- Push straight to main unless the repo uses branches and pull requests or the user asks for them.
- Test locally first, batch related changes and push once. Keep small local commits, one per fix or feature slice, but do not push every commit or every attempt.
- The author is the repo owner (their git noreply identity). If the owner wants no tool attribution, add no bot identities, `Co-authored-by` trailers, `Signed-off-by` lines or "Generated with" notes. If the repo or the owner wants attribution, follow that instead.
- When a change touches cached web assets, bump the service worker cache in the same commit and end the message with "bump cache".
- If you can't push, hand the work over as a git bundle on top of the current main.
- Never force-push or rewrite published history without the user's explicit OK for that exact action.
- Every push needs the user's OK unless they asked for that change.
- Don't waste build minutes. Test on the machine first, then push finished work once, not every try.
- Full builds and device or emulator tests start only for a release or when someone asks. A short push check can run on every push. Doc or site changes should not start an app build.
- After two failed runs, stop and find the cause before running again. Fix the cause and verify it locally before the next push. Cancelled runs still use build minutes.
- Keep CI checks lean and cut unnecessary workflow runs.
- When the monthly CI minutes are used up, wait for the monthly reset. Do not raise the spending limit and do not keep checks running meanwhile.

## Commit messages

- One subject line, no body.
- All lowercase, including the first word and product words (pdf, google sign-in). Only real code identifiers keep their case.
- No prefixes, tags, ticket numbers or emoji.
- Describe what the user now sees, present tense, outcome form: "X does Y" or "X no longer does Y", not "added Y" or "refactored Z".
- Join several outcomes with commas. No "and" before the last item, no em or en dashes, no period at the end.
- About 60 characters is typical.
- Examples:
  - "pdf copy no longer picks up the green total flash after editing, bump cache"
  - "keep the big invoice total left-aligned with the project total with or without decimals, bump cache"

## Code comments

- Section banners in large files: `// ── Section name ──────`.
- Short plain inline comments that say why a line exists or what it guards against.
- Shared modules open with a short `/** */` block stating their rules in plain language (what it does, what it never does).
- Comments describe behavior, not history: no author, bot or session notes, "per handoff", TODO lists or dates.

## What belongs in the repo

- Repos are user-facing. Keep out handoffs, agent notes (AGENT, CLAUDE or CURSOR files), dev logs, plans, scratch scripts and internal reasoning. Keep those in a private notes folder.
- Developer tooling that ships with the app (tests, build, config, start scripts) is fine. A repo that is itself a developer tool can carry developer docs.
- User-facing docs (README, in-app help) are written for the person using the app, step by step.
- Never commit personal data, personal financial data, passwords, secrets, account numbers, government ID numbers, real transactions or keys. Test fixtures must be fully synthetic.

## Verification (before every push)

- `git log -1 --format=%B` is one lowercase line with no prefixes or period (and no trailers if the owner wants none).
- `git log -1 --format='%an %ae'` is the repo owner, not a bot.
- `git diff --name-only origin/main` lists no handoff, agent-note, plan or scratch files.

## Failure modes and fixes

| Problem | Fix |
|---|---|
| A commit has the wrong author or an unwanted trailer | Amend it before pushing (never after publishing without the user's OK). |
| Developer notes ended up in the repo | Move them to the private notes folder and drop them from the commit. |
| Cached asset changed without a cache bump | Bump the service worker cache in the same commit and end the message with "bump cache". |
| CI fails twice | Stop rerunning and pushing. Read the failed logs, find and fix the cause and verify locally before pushing or running CI again. |
| Local tests fail | Fix the failure locally; do not push the failing batch. |
| CI minutes are used up | Wait for the monthly reset; do not raise the spending limit. |

## After

Report the commit subjects, whether they were pushed and the CI result. If CI stopped after repeated failures, report the cause or say that it is still being investigated.
