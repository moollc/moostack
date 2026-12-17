---
name: daily-process-improvement
description: >-
  Use for a daily improvement pass across general operations and each open
  project, or when a correction exposes a repeatable failure during active
  work. Turn verified friction into a check, a skill update or a small tested
  proposal.
---

# Daily process improvement

Works with: any agent.

## Rules

- Review daily when assigned, including days when no project closes. Do not send a digest.
- Check actual results and tool outcomes, not just an agent's claims. One verified high-impact failure can justify a change. Don't make a permanent rule from an isolated preference or guess.
- Stage changes to shared instructions separately from the live copy. Never overwrite another agent's work, change permissions, push, merge, deploy or alter live records without the required authorization.
- Keep reusable rules generic. Keep private evidence in the project record with its existing access restrictions. Carry over a short finding or pointer, not raw logs or credentials.

## Prerequisites

The current open-project list, the latest project handoffs and today's verified work or corrections. Use the existing project record for project lessons and the skill library for general workflows. Use `low-burn-agent-workflow` to shorten the work itself.

## Steps

1. Check general operations and each open project. For each, note one observed repeated mistake, handoff gap or avoidable step, or record that no verified change is needed. Separate completed work, proposed changes and blocked work.
2. For a candidate, record the source, what happened, the expected result and what it cost in rework, time or risk. Verify against the actual artifact or tool result. Check whether a current skill or test already covers it.
3. Choose the smallest fix. If it is one project only, update that project's checklist or handoff when authorized. If it repeats across work, update the relevant skill instead of making a duplicate. If software can verify it exactly, use a regression test with a synthetic example (see `repo-check-workflow`).
4. Test on a safe example before publishing. Record expected and observed results. A missing or failed check is blocked, even if a summary says no changes. If a check cannot run or copies conflict, leave the live version alone and record what would unblock it.
5. Make the approved improvement where the next agent will see it. Verify the saved copy or reviewed proposal, then leave a brief entry in the existing project or workflow record: `Date | Scope | Evidence | Change | Check | Status`. Use `Proposed`, `Verified`, `Applied`, `Blocked` or `No change` accurately.

## Verification

- The shared operations pass and each open project had a check, even if no project closed.
- The chosen fix addresses the verified cause and has an artifact, test or exact review step that can catch recurrence.
- The next agent can find the approved change. Draft status, unrun checks and unresolved copy conflicts are visible.

## Failure modes and fixes

| Symptom | What to do |
|---|---|
| No work closed today | Review current handoffs and active blockers. Leave no-change scopes quiet. |
| A note claims success but a tool failed | Trust the observed result, mark it blocked and keep the evidence. |
| Two agents edited the same instructions | Compare against the last approved version, keep both edits and use the review route. |
| A one-off choice looks like a general rule | Keep it with the project until the owner confirms it applies elsewhere or evidence supports it. |
| A skill update did not prevent recurrence | Move an objective output rule to a test or release check rather than adding more prose. |

## After

Report a verified improvement or a blocker only if it affects what the user does next. The routine exists to reduce rework, not to produce a status message.
