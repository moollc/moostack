---
name: ui-ux-design-review
description: >-
  Use before designing, changing or signing off on any app screen,
  component, slide, title card or on-screen graphic (forms, buttons, lists,
  navigation, dialogs, states, toasts, event graphics) and run its checklist
  on every UI or graphic screenshot before showing it to the user.
---

# App UI/UX design and screenshot review

Works with: any agent that builds screens and can take screenshots.

Built for small, practical apps such as a vanilla JS PWA. Priorities, in order: **clear > consistent > accessible > fast > pretty**. Follow conventions users already know (Jakob's Law). Be original in at most one place. For money and documents, also load `invoice-layout-design`.

## Rules

- Run section 8 on every UI screenshot before the user sees it; fix what you find and re-screenshot.
- Reuse the app's existing tokens and components; do not invent new ones per screen.

## Prerequisites

A way to render the screen (the app running, or the HTML in a browser) and take screenshots at 360 and 390 px plus desktop width.

## How to use

1. Before building, apply sections 0 to 7.
2. After building, screenshot every changed state.
3. Run the section 8 checklist.
4. Check section 9.
5. Show the user the fixed screenshots.

## 0. Every element earns its place (check this first)

Don't add things that weren't asked for. Before you add or keep any element (a text line, tagline, footer, divider, label, badge, icon or border), answer three questions: why is it there, who needs it at that moment and does it say something nothing else on screen already says. If you can't answer all three, cut it.

- **Don't repeat yourself:** never spell out what a logo already says and never repeat a word or number that a bigger element already shows (for example a "Zone 1" subtitle under a "ZONE 1" heading).
- **Context the audience already has is noise:** an event name or date on a slide shown at that same event, or a company name on its own internal screen.
- **Size follows importance to the viewer:** on a person or announcement card, the person's name and title are as important as the heading, so size them to match. A decorative element is never bigger than content.
- **No filler decoration:** no small rules, dashes, dots or flourishes unless the reference design or the user asked for them.
- **No em or en dashes** in on-screen text. Use a line break, a comma or a pipe instead.
- **Show one first:** for a set (cards, slides or pages), show one finished sample for approval before making the rest. Approval of an earlier, different asset doesn't count.

## 1. Foundations (decide once, reuse everywhere)

- **Spacing scale:** 4, 8, 12, 16, 24, 32, 48, 64 px. Every margin, padding and gap comes from this scale. If you write `13px` or `22px`, it's a bug. Store them as CSS custom properties (`--space-1` and so on).
- **Type scale:** 5 to 6 sizes at most, for example 12, 14, 16, 20, 24, 32. Body text is at least 16 px on mobile (this also stops iOS zooming into inputs). Line-height is about 1.5 for body text and 1.2 to 1.3 for headings. Keep lines of prose under about 75 characters.
- **Weights:** two, regular (400) and semibold or bold (600 to 700). Don't use light weights for UI text.
- **Color:** one neutral ramp (about 8 to 10 grays), one primary or brand color, plus semantic colors (success green, warning amber, danger red, info blue), each with a light background tint. Design tokens only. No one-off hex values.
- **Radius and shadow:** 2 to 3 radius values and 2 to 3 shadow levels, chosen by purpose (input < card < modal). Don't put the same radius and shadow on everything.
- **Breakpoints:** design mobile first at 360 to 390 px, then about 768 px and about 1024 px or more. Give content a max-width; don't stretch forms across 1400 px.

## 2. Layout and visual hierarchy

- **One primary action per screen or view**, styled as a filled primary button. Everything else is secondary (outline or ghost) or tertiary (link).
- **Squint test:** blur your eyes. The first thing you see should be the screen's main content or action, not a logo, a border or a secondary button.
- **Hierarchy through weight and color first, size second.** Make secondary text muted (but still at least 4.5:1). Emphasize by de-emphasizing the competitors.
- **Labels are secondary** to values. Avoid "Label: value" pairs where the format makes the meaning clear (an email, a price, a date).
- **Alignment lines:** each screen uses a few shared left and right edges. Misalignments of 1 to 8 px are defects.
- **Proximity:** gap inside a group < gap between groups (for example 8 px inside and 24 px between). A label sits closer to its own field than to the field above.
- **Common region:** group related controls in a card or section only when the grouping means something. Don't box everything.
- **Start with too much whitespace, then remove.** Cramped layouts read as cheap. Big empty areas read as unfinished, so give content a max-width.
- **Consistency:** the same component looks and behaves the same everywhere. Same words for the same action ("Save" never becomes "Submit" or "Apply" elsewhere). Same date and number formats.
- **Minimalism:** remove decoration that carries no information (Nielsen #8). Avoid templated tells like all-caps eyebrow labels on everything, identical shadowed cards and gradient washes.

## 3. Components

### Buttons

- Labels are verbs that say what happens ("Send invoice", "Delete client"), in sentence case. Not "OK", "Submit" or "Yes".
- Three visual levels: primary, secondary, tertiary. A destructive action uses danger styling and is never the default focused button.
- Button order is consistent across the app (for example Cancel on the left and primary on the right in dialogs).
- Every button has these states: default, hover, active, focus-visible, disabled and loading (spinner plus a label like "Saving…", fixed width so the layout doesn't jump).
- Don't disable the submit button with no explanation. Prefer letting the user submit and then showing what's missing.

### Forms

- **Visible label above each field.** A placeholder is not a label.
- One column. Order fields the way people think (name, then email, then address). Mark optional fields ("optional") instead of starring every required one, when most fields are required.
- Use the right input type and `inputmode` (`email`, `tel`, `decimal`, `date`) and `autocomplete` attributes so mobile keyboards and autofill work.
- Size the field to the expected input.
- **Validate on blur or submit, not on every keystroke.** Put errors inline under the field, in plain language with the fix ("Enter an email like name@example.com"), with a red border plus an icon or text (not color alone). On submit, move focus to the first error and show a summary for long forms.
- Accept loose input and normalize it (Postel's Law): trim spaces, accept "1,000" or "1000" and don't reject phone numbers because of formatting.
- Keep user input after an error or a navigation. Never wipe a form.
- Provide good defaults (today's date, the last-used currency, the next document number).

### Navigation

- 3 to 5 top-level destinations, always visible: a bottom tab bar on mobile and a sidebar or top bar on desktop. Mark the current location clearly.
- Back always works, including the browser or PWA back button and deep links. Each important view has its own URL or hash.
- Don't hide primary destinations behind a hamburger menu on desktop.

### Dialogs and destructive actions

- Use a modal only for short, blocking decisions. Long tasks get a page.
- Destructive actions: prefer **undo** (a toast with "Undo" for about 5 to 10 s) over "Are you sure?". If you do confirm, name the object and the consequence ("Delete invoice INV-0042? This can't be undone.") and label the button "Delete invoice".
- Esc closes the dialog, focus is trapped inside while it's open and focus returns to the trigger afterwards.

## 4. States and feedback (Nielsen #1, #9)

Design every view in all of these states, not only the happy path:

- **Empty:** explain what goes here and offer the primary action ("No invoices yet. Create your first invoice"). Never leave a blank screen.
- **Loading:** under about 400 ms, show nothing (Doherty threshold). After that, use skeletons shaped like the content or a spinner inside the triggering control. Never let the layout jump when the data arrives.
- **Partial or long content:** a 1-item list, a 500-item list, very long names, huge numbers. Text truncates or wraps on purpose.
- **Error:** say what happened, in plain language, plus how to fix it, plus a retry. No raw error codes or stack traces. Keep the user's data.
- **Offline (PWA):** show offline status, say what still works, queue changes and show when they sync. Never fail silently.
- **Success:** confirm consequential actions with a toast or inline message that uses the same verb as the button ("Invoice sent").
- **Toasts:** at most one at a time, away from the primary controls, for about 4 to 6 s (longer with an action), with `role="status"` and `aria-live="polite"`. Never put critical errors only in a toast that disappears.
- **Optimistic UI** is fine for low-risk actions as long as you can roll back clearly.

## 5. Mobile and touch

- Touch targets are **at least 44×44 px** (Apple 44 pt, Material 48 dp, WCAG 2.2 minimum 24 px), with at least 8 px between targets. Grow small icons with padding, not by scaling the icon.
- Keep primary actions within thumb reach on mobile. Fixed bottom bars respect `env(safe-area-inset-bottom)`.
- No hover-only features. Everything works with touch and keyboard.
- Test at 360 px, the 375 and 390 px iPhone widths, landscape and 200% text zoom. There must be no horizontal page scroll.
- The keyboard must not cover the focused input or the submit button.

## 6. Accessibility (minimum bar: WCAG 2.2 AA)

- Text contrast at least 4.5:1 and at least 3:1 for large text. UI boundaries (input borders, focus rings, meaningful icons) at least 3:1 against what's next to them.
- **Visible focus ring** on every interactive element (`:focus-visible`). Never `outline: none` without a replacement.
- Semantic HTML first: `button` for actions, `a` for navigation, `label for`, headings in order, landmarks (`header`, `nav`, `main`).
- Icon-only buttons have an `aria-label`. Images have alt text (empty alt for decorative ones).
- Never use color alone for meaning (status, errors, negatives).
- Respect `prefers-reduced-motion`. Keep animation short (150 to 250 ms) and use it only to show what changed.
- Every task can be completed with the keyboard alone, in a logical tab order.

## 7. Laws and heuristics, applied

- **Nielsen's 10:** system status visible. Use the user's own words. Undo and exits. Consistency. Error prevention. Recognition over recall (show recent items, don't make users remember ids). Shortcuts for power users. Minimal design. Clear error recovery. Help in context.
- **Hick's Law:** fewer options per decision. Use smart defaults and progressive disclosure ("More options").
- **Fitts's Law:** frequent and primary targets are large and close. Keep destructive targets away from common ones.
- **Miller's Law / chunking:** group long inputs and numbers into chunks.
- **Von Restorff:** only one element should stand out. If everything is highlighted, nothing is.
- **Serial position / peak-end:** put key actions first or last. Make the end of a flow feel finished.
- **Tesler's Law:** the app absorbs the complexity (tax, numbering, formatting), not the user.
- **Aesthetic-usability effect:** polish builds trust, which matters a lot for anything involving money.

## 8. Verification: pre-ship screenshot review (mandatory before showing any UI)

Take real screenshots (mobile about 390 px and desktop about 1280 px; print preview if it's a document). Review the pixels, not your intent. Fix what you find, take new screenshots and only then show the user.

- [ ] **Squint:** is the main content or primary action the most prominent thing? Exactly one primary button?
- [ ] **Edges:** do elements share left and right edges? Any stray 1 to 8 px offsets? Numbers right-aligned in columns?
- [ ] **Spacing:** every gap on the scale? Gaps inside groups smaller than between groups? Each label closest to its own field?
- [ ] **Type:** at most about 4 sizes visible, 2 weights, body at least 16 px on mobile, no orphaned single words in buttons or headings?
- [ ] **Color:** one accent used deliberately? Semantic colors only for their meaning? Muted text still readable?
- [ ] **Contrast and focus:** text at least 4.5:1, borders and icons at least 3:1, visible focus ring (tab through it once)?
- [ ] **Touch:** targets at least 44 px and at least 8 px apart, primary action reachable, nothing under the safe area or keyboard?
- [ ] **Copy:** verb button labels, sentence case, same words as the rest of the app, no jargon, no lorem ipsum, no "undefined", "NaN" or "[object Object]"?
- [ ] **States:** have you seen empty, loading, error, offline, long-content and success states? Do toasts read correctly?
- [ ] **Consistency:** does this screen match the existing screens (components, spacing, header, button order)?
- [ ] **Overflow:** long names, big numbers and 200% zoom: no clipping, no overlap, no horizontal scroll?
- [ ] **Conventions:** would this feel normal next to well-made apps of the same kind? If not, is the difference intentional?
- [ ] **Delete one thing:** is there a border, label, icon or color you can remove without losing meaning? Remove it.
- [ ] Tell the user what you checked and anything you couldn't check (for example "not tested on a real iOS device").

## 8a. Targeted visual iteration and continuous motion
1. For an existing site or app, start from the current checked-out revision. Identify the exact component, its styles and assets. Inspect the existing diff and change only what the correction requires. Do not regenerate the whole site or create a second copy simply to preview a section.
2. For a section-only preview, render that actual component with its current styles and required local assets. Keep it derived from the source rather than maintaining another design. Compare the affected section and run a smoke test of the complete app before updating the existing review URL. Preserve the prior revision for rollback.
3. Check headline letter spacing on the rendered font at phone and desktop sizes: letters should not touch or appear artificially spread apart. Adjust tracking in small increments and retain the typeface unless the design calls for a change. Inspect the rendered screenshot again.
4. For a full-width decorative animation, make the visual layer fill the hero or intended container rather than placing a square image inside a larger colored box. Check intermediate and ultra-wide widths as well as phone and desktop. Keep headline and primary action legible and stationary.
5. Make the first frame and no-motion state complete. Keep a static composition or local illustration visible without JavaScript or external media. If two arrangements alternate, overlap outgoing and incoming scenes so neither the scene nor its decorative elements disappear together during a transition. Respect the system reduced-motion preference. A visible pause or stop mechanism is normally needed for long-running motion; do not claim accessibility conformance when it has been omitted for a specific review design.
6. Use the available browser test runner to sample the full animation cycle, including the loop boundary and crossfade midpoint. For CSS animations, seek currentTime through the cycle and inspect computed opacity, bounds and overflow. Capture representative phases on phone and desktop; disable animation and block optional image requests or script execution to verify the fallback. Test interactive controls independently. A single attractive screenshot does not prove the loop works.
7. Verify the intended review destination and its current audience. Only publish cleared assets to a public preview. Read back the actual live files or verify the deployed commit and open the existing URL; report the tested browsers and any outstanding device checks. Give a reviewer the section capture or a short silent motion clip instead of a fresh full-site build.

| Failure | Correction |
|---|---|
| A rectangular edge appears when resizing | Fill the container with the visual layer and test intermediate widths. |
| Between scenes there is only a background color | Retain the outgoing composition until the incoming one is visible; check the full cycle plus motion-disabled and media-failure states. |
| Headline letters collide | Reduce negative tracking and inspect the actual rendered font across sizes. |
| A reviewer cannot replay motion | Capture real rendered frames, including the transition and identify the source revision and browser. |
| Preview differs from the source | Regenerate only the extracted section from the current source, or open the existing deployed revision. |

## 8b. Full review build regression gate

A change to the hero, menu or other component must not regress unrelated functionality in the delivered site. A passing syntax linter or component screenshot alone does not prove this.

1. Identify the current canonical source revision and the full deployed review revision. Compare their structure, assets and user flows before editing; never use an older demo shell as the source for a new incremental change.
2. Derive every public or sample review build from the current canonical source with a deterministic script. Make only explicit, documented substitutions for sample branding, approved media or disabled production features. Use an exact allowlist for the deployable files; keep real customer or private media out of the sample build unless cleared.
3. Add a regression test that compares the IDs and required sections or entry points in source and review output. Check that CSS and logic files without explicit substitutions are byte-identical; where script imports are versioned, verify that removing only the expected version query leaves the original code exactly. Include negative fixtures: remove an unrelated section, replace an unchanged logic file with older code and add an unapproved file. Each must fail the verifier. Add these tests to the ordinary project check command; a successful local test is not proof of protected-branch enforcement.
4. Generate the candidate in a scratch output directory and run its verifier. Compare the complete candidate file list and hashes to the intended deployment. Publish only changed files from that verified candidate, not an independently maintained preview. Keep the previous revision intact for rollback.
5. Open actual complete entry points in the available browser at phone and desktop sizes. Exercise core unchanged flows, such as navigation, item selection, media play and close, quantity, totals, persistence across reload and empty states, as appropriate to the product. Check the console, horizontal overflow and network failures. Use sample data and avoid live transactions. Confirm the entire test suite passes; record untested devices as pending.
6. For static web builds, version changed CSS and script URLs by a deterministic content hash. Include module imports and other dependencies, so a newly loaded HTML page cannot load a stale catalog or style. Verify the generated links against actual file hashes and simulate an older cached dependency in the browser test by serving the previous version at the old unversioned URL. The new page must still render the intended brand and layout. For the first review after deployment, provide a verified page URL with a new version query if the previous page itself could remain cached.
7. Once the authorized deployment succeeds, fetch the live deployable files and compare their bytes or digests with the verified output. Open the existing review URL again and confirm the complete layout and key interactions, not just the edited section. Record source and deployed revisions, checks performed and evidence of independent review if available.

If any section or interaction is missing, or the intended visual balance fails the screenshot review, stop publication. Repair the canonical build or explicit sample mapping, rerun the targeted regression fixtures and complete-flow checks, then verify the same review destination. Do not fix an obsolete deployed shell by hand.

## 8c. Mobile graphics and screenshot instructions
- View any social story or status graphic at its final phone-scale dimensions without zooming. A readable print PDF at desktop size may be unreadable in a portrait status. Check heading, key details, margins and QR code at the actual delivery scale. Confirm the code scans to its intended destination. Use an approved portrait asset or a native text alternative rather than stretching, silently cropping or editing restricted artwork. Obtain the brand owner's approval through the appropriate authority before adopting a revised layout. If a review sample is authorized, label it as a sample and keep it private until approved.
- For step-by-step screen instructions, capture the actual relevant control and its state, not a mock-up that might mislead the recipient. Make each image a close-up of the exact button, field or status the reader needs to see. Highlight it with a visible outline or arrow that does not cover the label. Keep just enough surrounding context to locate the control; include a full-page frame only when needed for orientation. Crop or redact unrelated personal data before sharing.
- Pair each image with one short numbered action and the expected result. Check that the images follow the real flow in order, each highlight points at the correct control and text remains readable on a phone without zooming. If only a desktop preview is available, mark the actual phone viewing check pending. A screenshot without a visible action target fails this check even when it shows the right page.

## 9. Common mistakes to avoid

- Ad-hoc pixel values. Spacing that differs between similar screens.
- Several equally loud buttons. A primary-styled Cancel button.
- Placeholder used as the label. Errors only shown as a red border, or only in a toast.
- Light-gray text on white that fails contrast. Gray text on a colored background (use a tint of the background color instead).
- Icon-only buttons with no label or tooltip. Tiny tap targets packed together.
- Only designing the happy path: blank empty states, layout jumps while loading, silent failures offline.
- A centered layout for forms and data (left-align it). Center-aligned paragraphs longer than 2 lines.
- `outline: none`. Hover-only actions. Modals for long tasks.
- Inconsistent wording (Delete, Remove, Trash) or inconsistent date and money formats.
- Showing the user a screenshot without running section 8.

## 10. Sources

- Nielsen Norman Group, 10 Usability Heuristics: https://www.nngroup.com/articles/ten-usability-heuristics/
- Laws of UX (Yablonski): https://lawsofux.com/
- Refactoring UI (Wathan and Schoger): https://refactoringui.com/
- Apple Human Interface Guidelines: https://developer.apple.com/design/human-interface-guidelines/
- Android accessibility, touch target size: https://support.google.com/accessibility/android/answer/7101858
- web.dev, accessible tap targets: https://web.dev/articles/accessible-tap-targets
- WCAG 2.2: https://www.w3.org/TR/WCAG22/
- GOV.UK Design System: https://design-system.service.gov.uk/
- Butterick's Practical Typography: https://practicaltypography.com/
- Anthropic frontend-design skill: https://github.com/anthropics/skills/tree/main/skills/frontend-design
- Apple design tips: https://developer.apple.com/design/tips/
- Maersk Design System: Table: https://designsystem.maersk.com/components/table/
- Elastic UI: Table layout guidelines: https://eui.elastic.co/docs/components/tables/layout-guidelines/
- Community review skills worth reading: humbleteam/design-review, jaywilburn/refactoring-ui-skill and pbakaus/impeccable (on GitHub)

## After

Show the user the final screenshots and list what the review changed.
