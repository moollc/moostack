---
name: deck-copy-writing
description: >-
  Use before writing, editing, reviewing or publishing any client pitch deck,
  slide or companion doc: titles, taglines, cards, steps, plus the
  client-facing publish check (page title, link preview, notes, mobile nav,
  PDF name) that must pass before the first push or share.
---

# Deck copy writing

Works with: any agent that writes or builds slides (HTML decks or slide apps).

The design can be right and the deck still fail if the words read templated, or if the shared link looks unfinished. Run this on every slide before the user sees it, and run section 6 before the FIRST push or share, never after.

## Rules

- Words come from the approved proposal and the user's voice. Never add or drop terms.
- Never build or attach the PDF until the user has confirmed every page.
- Run section 6 before the FIRST push or share, never after.

## Prerequisites

- The approved proposal or brief in its source-of-truth location (for example the cloud doc), not a local export.
- The deck source (HTML deck or slides) and a browser to screenshot at 360 and 390 px.

## 1. Source first

1. Open the approved proposal (or brief) for this client from its single source-of-truth location, not a local export.
2. Every slide that restates proposal content (scope, budget, payment terms, schedule, next steps) must match it: same terms, same order, same numbers. Don't add terms that aren't there; don't drop terms that are.
3. Reuse the proposal's own headings and wording where possible. Write in the user's voice, not a new one.

## 2. Every line must earn its place

Keep a line only if it tells the client something they must act on or need to know: a date, an amount, a decision, a dependency, something they provide, a limit.

Cut:

- Steps the reader takes anyway ("Client reviews the proposal", "We discuss feedback").
- Reassurance and apology lines ("no discount", "would be ideal but the budget does not allow it") unless the proposal needs the caveat.
- A tagline that repeats the card right under it, or content already on another slide (payment terms belong on the Budget slide only).
- Lines that contradict another slide (check that every mention of a cost, date or term across the deck says the same thing).

## 3. Order of events

State dependencies in the real order: contract signed before any work (including script development), deposit received before any production work (logistics, shoots), then shoot window, then delivery and balance.

## 4. Wording

- Plain, complete sentences or short noun phrases. No slogans, imperative triplets ("Sign early. Pay. Shoot."), coined fragments or AI-style headings.
- No jargon like "lock", "greenlight", "hard deadline", "mobilize" unless it is the proposal's own term.
- Slide titles are short plain labels with one accent word. An "&" is fine in a title ("Crew & Roles"); don't use "&" in body copy.
- Use the user's exact terms for things (for example "Script development"); don't paraphrase them into new terms.
- State currency once; keep number formatting simple.
- Unlikely costs are phrased honestly ("Travel is not expected, but the client would cover it if it becomes necessary").

## 5. Verification: review pass before showing

1. Extract all visible text per slide (strip HTML) into one list.
2. For each line, mark: keep, cut (given, padding or repeat), fix (contradiction, wrong term, off-proposal).
3. Send the user only the lines to change, slide by slide, with the proposed new wording. Apply after they agree; screenshot only the slides that changed.
4. Never build the PDF or attach it anywhere until the user has confirmed every page.

## 6. Client-facing publish check (before the FIRST push or share)

A link preview (WhatsApp, iMessage, Slack, email) is cached by the app the first time the URL is shared and cannot be refreshed by the sender, so these must be right before the link exists publicly.

1. Page `<title>` and `og:title` are a clean client name (for example "<Client> Pitch Deck"), never the internal file name with dates or version numbers. Add `og:description` and an `og:image` if the site supports them.
2. Presenter notes are internal: remove the Notes button, panel, keyboard shortcut and every `data-notes` attribute from a client deck (desktop and mobile), not just hide them.
3. Mobile nav at 360 and 390 px widths: slide counter on one line (`white-space: nowrap`, tabular numbers), buttons not cramped, nothing overlapping. Screenshot the nav.
4. No internal leftovers: dev comments, TODOs, placeholder text, draft labels, test links.
5. The PDF's file name and document title match the clean client name (for example "<Client> Pitch Deck.pdf"), unless the user gave a specific file name.
6. After the push, fetch the live URL and confirm the title, notes removal and changed copy are live before telling the user to share it.
7. If a bad preview already went out, the workaround is a new URL (add a query like `?v2`); tell the user plainly that the old cached preview can't be cleared.

## Failure modes and fixes

| Problem | Fix |
|---|---|
| A cost, date or term differs between slides | Make every mention match the proposal. |
| Link preview shows the internal file name | Fix `<title>` and `og:title`, then share a new URL (`?v2`); the old preview cannot be cleared. |
| Notes still reachable on the client deck | Remove the Notes button, panel, shortcut and every `data-notes` attribute, not just hide them. |

## After

Send the user the slide-by-slide change list for approval, then the screenshots of changed slides and, once every page is confirmed, the PDF and the live URL.
