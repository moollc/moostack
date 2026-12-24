---
name: spec-limit-check
description: >-
  Use before building anything from a spec, PRD or build brief and right
  after writing one: finds wording that would limit the people who use the
  product (one country, one language, hard caps, forced defaults), works out
  who asked for each limit and shows the owner the ones nobody asked for.
---

# Spec limit check

Works with: any coding agent with Python 3.9 or newer. The hook needs Claude Code.

An agent asked to write a spec tends to fill gaps with limits of its own. The next agent builds them as if the owner had asked.

## Rules

- A limit belongs in a spec only if the owner asked for it or a platform requires it. When writing a spec, leave everything else out.
- Never call a limit "asked for" without the owner's own words to quote. A line in the spec is not proof, since an agent may have written it.
- Never call a limit "required" without the platform's own page that says so.
- Something true of the owner (their country, language, currency or job) is not a rule for every user.
- Don't build until the owner has seen the limits nobody asked for.

## Prerequisites

- The spec as a text or Markdown file. Export an online doc as plain text first.
- What the owner actually said: their messages, the task or the notes from the call.

## Steps

1. **Run the word check:** `python3 limit_check.py <spec file>`. It lists each wording once, with its line number.
2. **Read the whole spec yourself.** The script knows words, not meaning. Look for steps that only suit one kind of person, features nobody mentioned and settings a user can't change. Look at what isn't said too: a spec that never mentions other languages or time zones will be built for one.
3. **Sort every limit into one of three:**
   - **Asked for:** quote the owner's words and say where they are.
   - **Required:** link the platform rule.
   - **Added:** everything else, including anything you aren't sure about.
4. **Drop the harmless ones.** Safety and privacy rules, internal timings and limits no user would ever meet don't go to the owner.
5. **Show the owner the added ones.** One line each: the exact wording, what it does to a user and your pick to keep or remove it. Example: "Default display Europe/Paris" shows Paris time to someone in Tokyo. Remove it and follow the phone.
6. **Fix the spec first, then build** from the fixed one.

## The hook

With the hook on, Claude Code gets the word check's findings next to any spec it reads or writes, online docs read through a connector included. It goes by the name: a file or doc with spec, PRD, requirements or brief in its title. It informs the agent. It does not block anything.

Add this to `~/.claude/settings.json`, with the real path:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Read|Write|Edit|mcp__.*read.*",
        "hooks": [
          { "type": "command", "command": "python3 <skills folder>/spec-limit-check/limit_check.py --hook" }
        ]
      }
    ]
  }
}
```

The hook is tested with sample hook input only. Verify it on first use: ask Claude Code to read a file named `test-spec.md` that says "Default display Europe/Paris" and ask what it was told about limits.

## Verification

- Every line the script printed is sorted or dropped for a reason you can say.
- Every "asked for" has a quote and every "required" has a link.
- After the spec is fixed, a second run no longer lists what was removed.

## Failure modes and fixes

| Problem | Fix |
|---|---|
| The list is long | Start with the first two groups, then read down. |
| A line is harmless | Expected. Drop it and move on. Don't reword the spec to quiet the script. |
| Nothing found | The script only knows some words. Step 2 still applies. |
| "Country names were not checked" | The computer has no country table, which is normal on Windows. Look for country names by eye. |
| The hook says nothing | Check that the title has one of the four words in it. Code files such as `login.spec.ts` are skipped on purpose. |

## After

Tell the owner how many limits were asked for, required and added. List only the added ones, with your picks.
