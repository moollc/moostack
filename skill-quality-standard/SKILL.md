---
name: skill-quality-standard
description: >-
  REQUIRED before creating, rewriting or auditing any saved skill: the bar
  every skill must meet so any model can run it end to end without guessing
  (tested steps, exact screens and fields, failure handling, generic with no
  personal identifiers, every copy kept in sync).
---

# Skill quality standard

Works with: any agent that keeps a skill library.

A skill is a working playbook another model will follow cold, with no memory of the conversation that produced it. If it can't be run end to end from the text alone, it isn't finished.

## When to write or update a skill

- Write or update it right after a task actually succeeds, from what really happened (the real clicks, fields, error messages and fixes), not from what you expect a site or tool to do.
- When a task hits a new snag (an error, a rejected field value, a timeout, a changed screen), add the snag and its fix to the relevant skill in the same session.
- When the user corrects how something should be done, update the skill so the correction sticks.

## Required sections

1. **Frontmatter description**: one line saying exactly WHEN to load it (trigger words and situations), so it fires at the right time.
2. **Rules / guardrails**: what needs the user's explicit OK, what never to do, privacy limits.
3. **Prerequisites**: accounts, sign-in method, tools or connectors needed and where to find inputs (placeholders, not real ids).
4. **Steps**: numbered, in order, each one concrete: the exact page or URL pattern, menu path, button label, field name and accepted format. Say how to identify the right item (for example by last 4 digits, not by a label that can be wrong).
5. **Verification**: how to confirm each important step worked (the success message text, what a correct review screen shows, what to screenshot).
6. **Failure modes and fixes**: every known error or block, what it means and exactly what to do (retry once, reload, stop and ask, hand over the screen). Include limits like field lengths, banned characters, timeouts and rate limits.
7. **After**: what to log and where, what to report to the user and in what form.
8. **User preferences that apply to the process** (for example stay signed in, wait times, tone of messages), written generically.

## Quality bar (check before saving)

- Practical: someone could do the task from the skill alone, first try. No vague lines like "handle errors appropriately" or "navigate to the page".
- Tested: every step came from a real run, or is clearly marked "untested, verify on first use".
- Complete but tight: no filler, no repeated rules, no history or storytelling. Lessons go in as rules or failure modes.
- Generic: no client, payee, payer, person or project names, account or card numbers, phone numbers, emails, references or file ids. Use placeholders like `<payee>`, `<last4>`, `<client>`. The process must work for any model and any similar case.
- No identifying phrasing: stripping names and ids is not enough. Also strip recognizable real-world scenarios, personal anecdotes, specific gear model combinations, dictation or voice-to-text quirks and oddly specific wording (a quoted complaint, a particular date, time or meeting line) that could give away who an example is about or who wrote the skill, even when every name is already a placeholder. Rewrite each one as a generic example that keeps the rule.
- Consistent with the user's house style and their standing rules.
- Not contradicting other skills; if two overlap, cross-reference instead of duplicating.
- Never a secret of any kind: no passwords, keys, tokens, codes or full account numbers, not even as examples.

## Saving

1. Save with your agent's own skill tool, or edit `<skills folder>/<skill-id>/SKILL.md` in place after copying the original to a backup. Keep the frontmatter keys.
2. Reread the saved SKILL.md against the quality bar above and fix gaps. Quick text checks:
   - Dashes (if your house style bans them): `rg -n "[\x{2013}\x{2014}]" SKILL.md` must return nothing.
   - Identifiers: `rg -n "[0-9]{6,}|@[a-z]" SKILL.md` plus a read for names and money amounts; replace hits with placeholders unless they are generic (URLs of public sites, the sender address of system mail).
   - Cross-references: every skill named must exist in the library.
   - Identifying phrasing: read every example and quoted line in full, as an outsider who does not know the user and ask whether its scenario, wording or details point to a real person, place, client or event. Replace anything that does, especially before publishing to a public repo.
3. Lint before syncing: if you have a skill linter, run it on every edited skill, fix every finding and rerun. Only sync or push a skill once the linter reports it clean.
4. If you keep more than one copy (local, cloud drive, a repo), sync the full file to every copy.
5. Tell the user in one line what changed.

## Auditing existing skills

For each skill: check the description triggers, run through the steps as a cold reader, flag missing sections, vague steps, claims nobody checked, stale facts, personal identifiers and identifying phrasing. Fix them, keep every real lesson already in it, then save and sync.
