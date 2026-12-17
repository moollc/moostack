---
name: low-burn-agent-workflow
description: >-
  Use before any non-trivial or multi-step task (builds, revisions, reviews,
  browser work, delegated runs) to pick the fastest cost-effective path, use
  the lightest worker first and skip heavy process when a shorter one reaches
  the same result.
---

# Low-burn agent workflow

Works with: any agent. No special computer or browser required.

Before starting work that could take more than a couple of tool rounds, choose the **fastest cost-effective path** that still gets the right result. Ask once, silently: *Should this take this many steps, sessions, or minutes?* If not, cut the path. Prefer fewer tools and shorter passes. Do **not** abandon the right tool for a hacky shortcut. Use the right tool **effectively** (tight steps, no wander).

## Route check (before every task)

Name the realistic routes: doing it inline, a web model (ChatGPT, Gemini) doing the build, the product tool or a connector. Pick by **effectiveness first, cost second**: which route gives the best result for this job, then which of the equally good routes costs the least. Say the pick and the reason in one line in the plan.

- Web models win on heavy reading, research, long drafting, rebuilds and reviews of whole documents (see `web-llm-offload`).
- Doing it inline wins on a short look, private reads with your own connectors and anything where prep costs more than the job.
- If the user has connected a web model to their cloud drive, put the original files there and point the model at them. Don't flatten them to text first; that throws away layout.

## Low-burn habits

1. **Batch feedback.** Collect every requested change and apply them in one revision pass. If the user is still giving notes, ask whether more are coming before starting a heavy pass.
2. **Lightest worker first.** Use the cheapest worker or model that can do the job. Move up only when the result falls short, not by default.
3. **Targeted edits.** Edit the lines that change instead of rebuilding files. Don't re-read whole files or source material that is already summarized.
4. **Render only what changed.** Re-export or screenshot only the slides, pages or files affected by the edit. One render per pass, then fix only what's broken.
5. **Review once.** The worker self-checks against the rules. The coordinator opens at most one summary image (for example a contact sheet) instead of every screenshot.
6. **Text checks over image checks.** Use text search for banned words and rule violations; it costs far less than viewing images.
7. **Reuse context.** Resume the same worker or chat for follow-ups on the same task instead of starting a new one that has to relearn everything.
8. **Skip the redundant step.** No duplicate exports, drafts or uploads until the user approves the final set. Push or publish once.
9. **Report briefly.** Return file paths and what changed, not full transcripts or repeated screenshots.

## Prefer, in order

1. **Data already in hand**: memory, the current transcript, local files, known IDs.
2. **The product tool meant for the job**: the app, CLI or API the user already uses for that artifact: used in one short pass.
3. **The official connector, export or API**: for sync and file storage alongside that tool.
4. **Local generation**: only when the product tool cannot produce the artifact, or the user asked for a non-app format.
5. **Extra sessions or retries**: only when the first short path failed for a concrete reason.

## Anti-patterns

- Long exploratory browser sessions when the click path is already known.
- Replacing the user's official app with a homemade file that looks similar (for example building a PDF by hand when they wanted the app's own export).
- Using the OS or browser print dialog as a stand-in for an app's own Download or Export, unless that app has no export and the user agreed.
- Re-researching facts already confirmed this session.
- Parallel browser sessions on the same page or domain.
- Sending the user through a sign-in flow when an already-connected API or export covers the write, unless a real browser session is required for that step.
- Dozens of in-page clicks to fix escaped characters; fix the source text once, then re-export.
- Fighting native Save dialogs; check the system Downloads folder first, because many web apps land files there automatically.
- Keep iterating theme or layout after the user asks for the file as-is.

## When a job is already running long

Steer to the shortest remaining finish on the **same** right tool, or stop wasteful side paths. Do not swap tools mid-flight just to feel faster if the user named the tool.

## Exhaust every source before reporting back

A short path is only efficient if it reaches the real answer. Before telling the user a detail is missing, unknown or not on file, or asking them for it, search every source you can reach yourself: memory and past conversations, email, the relevant chat apps, the calendar, the cloud drive, local notes and handoff files and the connected tools.

- Say something is missing only after all of them come up empty, and name what you checked.
- Never hand back a partial result with a question you could have answered yourself.

## Surface related wins

While working, watch for nearby things that would clearly help the user: a published resource that already covers what is being built, a free signup or benefit they qualify for, a gap in their own setup, an asset they may not be using or a deadline the task touches.

- Check it quickly before mentioning it: one short lookup, not a side project.
- Bring it up in one or two plain sentences next to the main result, with the fact and a suggested next step.
- Offer, don't act: anything that spends money, contacts someone or changes accounts waits for a yes.
- Skip noise. Mention it only if it is real, specific and useful now or soon.
