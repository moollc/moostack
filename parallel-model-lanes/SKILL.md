---
name: parallel-model-lanes
description: >-
  Use when routing bulk jobs, repo passes or batch work across coding agents
  and model providers (for example a Claude CLI or cloud session beside an
  OpenAI Codex CLI session): at most one job per provider at a time, a strong
  model for the first pass, a cheaper one for iterations, a quota check
  first and no batch ever messaging a person.
---

# Parallel model lanes

Works with: any setup that can run more than one coding agent or CLI.

## Rules

- **One lane per provider.** Never run two or more jobs on the same provider at the same time. Parallel sessions on one provider split its prompt cache and pay the cache-write cost again for the same repo and system context, instead of reusing one warm cache.
- **At most two lanes.** When parallel work is worth it, run one job per provider side by side (for example one Claude job and one GPT job), each working through its tasks in order.
- **Quota gate first.** Before a batch, check which quota or credit pool each command draws from (a personal subscription, a cloud credit pool, an API key). If a pool is near its limit, use another lane or stop and tell the user. Never silently switch to a pool that costs the user money.
- **No messages to people.** A headless or batch job never sends email, chat or social messages to another person. It writes drafts or JSON for human review.
- **No secrets in repos.** Never hardcode emails, keys or tokens in repo files.

## Picking models (check current benchmarks and prices, they change often)

- **Strong general model:** first passes, reasoning, UI and layout judgement, proposal drafting.
- **Cheaper fast model on high effort:** code writing, multi-file edits, refactors and iterations after the first pass. On low effort: high-volume triage, classification and JSON extraction.
- **Top model:** final review before an irreversible batch operation or a high-stakes architecture call.
- **Second provider lane:** a parallel task on a separate repo or file set, or a second opinion on vision-heavy or logic-heavy work.

Record which model did each job so results can be compared.

### Model matrix as of Nov 2026 (recheck before relying on it)

| Job | Model | Why (Nov 2026 figures) |
|---|---|---|
| First pass, UI and layout | Claude Sonnet 5.5 | LMArena WebDev about 1774 Elo vs about 1585 for Haiku 5.5. |
| Code writing and iterations | Claude Haiku 5.5 on high, xhigh or max effort | CursorBench 4.0: 48.4% at Max (about $1.12 a task) and 44.3% at xHigh (about $0.56), beating Sonnet 5.5 High at 47.8%. Price about $0.10 in and $0.50 out per 1M tokens. |
| Triage, classification, JSON extraction | Claude Haiku 5.5 on low effort | About $0.08 a task. |
| Final safety review | Claude Opus 5.5 | Before an irreversible batch or a high-stakes architecture call. |
| Second lane | GPT-6.1 Sol through Codex (`codex -m gpt-6.1-sol`) | About 1749 WebDev Elo, MMMU-Pro 86.0, about $2 in and $10 out per 1M. Skip gpt-6-luna for hard coding. |

### Which pool each command draws from (Claude Code, Nov 2026)

- `claude -p "<task>"` and `claude --bg` run on the user's subscription quota (Pro or Max).
- `claude --cloud` and `ultrareview` run on cloud credits, which can cost money. Ask first.
- A Codex CLI lane runs on the OpenAI plan or API key it is signed in with.

### Example lane commands

```bash
# Lane A: Claude, headless, one task at a time
claude -p "Work through TASKS.md in order. Write results to out/claude/. Do not send any messages." --model haiku

# Lane B: Codex on a different repo or file set
codex -m gpt-6.1-sol "Work through TASKS-B.md in order. Write results to out/codex/. Do not send any messages."
```

## Steps

1. List the jobs and split them into independent groups (separate repos or files). Jobs that touch the same files stay in one lane.
2. Check each lane's quota.
3. Start lane A on the provider best suited to the first group; start lane B (other provider) only if a second independent group exists.
4. Review every output yourself before using it.

## Verification

- Never more than one running job per provider (check the process list or session list).
- Every output was reviewed before it was used or committed.

## Failure modes and fixes

| Problem | Fix |
|---|---|
| A lane hits a rate or quota limit | Queue the rest on that lane or move it to the other provider; tell the user if both are limited. |
| Two lanes edited the same file | Keep one lane's change, replay the other on top and review the merge. |
| A batch drafted messages to people | Hand the drafts to the user for approval; never send them from the batch. |
