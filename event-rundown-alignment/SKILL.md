---
name: event-rundown-alignment
description: >-
  Use when asked to build, check, merge or align a run of show, rundown, run
  order or cue sheet for a live event, conference, ceremony or livestream
  against the official program, media assets, Zoom or stream invites and the
  crew or gear plan, or to link cue media (music, video, decks, graphics)
  into it.
---

# Event rundown alignment

Works with: an agent with access to the user's mail, cloud drive and a spreadsheet (for example Google Sheets through a connector).

## Rules

- Never overwrite or edit the official program or any client file. Work in a separate spreadsheet.
- Copy official times and segment names exactly as printed. Fix only mechanical things (formatting, order, duration math, layout) directly. Anything substantive (times, segments, people, venues, streaming scope) goes in Notes and the Questions tab for the owner to decide.
- Never improvise anthem, flag, prayer or other ceremonial audio and never fill a gap from last year's running order. Write MISSING in red.
- Requested decks (agenda, financials and similar) are built right away and linked on their cue rows; they never wait on outline approval.
- Remove private details (phones, emails, amounts, crew surnames) before sending anything to a web model. See `web-llm-offload`.
- WhatsApp reads follow `whatsapp-web-safety`.

## Prerequisites

- Read access to the drive, mail and (read-only) WhatsApp Web for media shared there.
- Inputs to locate: the official program (often a PDF), any existing rundown or run order, the asset folder (decks, music cues, graphics, title cards), the gear or crew plan, the Zoom or stream invite emails and recent client emails with timing changes.

## Steps

1. **Find the sources.** Search the drive (including files shared with the user), mail and WhatsApp. Pick the newest official program as the source of truth for times and names. A run order the owner remembers may be a session-only cue sheet (for example a board meeting) rather than an event-wide rundown, so search for both. Use the event-wide sheet and link or mirror the session cues into it.
2. **Read the invite bodies.** Open each Zoom or stream invite and copy start times and time zones from the email text. Do not trust memory or the calendar title.
3. **Create the sheet** (only if no editable rundown exists) in the same folder as the program, with tabs **Rundown**, **Questions** and **Sources**.
   - Rundown columns: Day, Type, Start, End, Duration, Segment, Presenter, Audio cue, Video/graphics cue, Stream, Owner, Notes. Put a short header block above the table: event, when and where with time zone, how to use the sheet, created and revised notes.
   - If the owner already uses a run order layout (for example Time, #, Item, Presenter, Link 1 to Link 4, Notes), keep theirs.
   - Questions columns: Priority, When it hits, Question, Why it matters, Source, Status.
   - Sources columns: Item, What it is, Link or location.
4. **Write the rows.** Store times as 12-hour text such as `7:00 PM` so they never turn into date serials. Sort by day then time. Type is Session, Item or Proposed. Mark added rows (load-in, tests, wrap) as Proposed and highlight them.
5. **Add a load-in row** before the first session even when the program has none, and flag who carries client-owned gear and when.
6. **Cross-check content** and log each finding in Notes and Questions:
   - client-stated end times against the program;
   - each deck's slot and content (wrong year or version, placeholders);
   - music cue files present against those listed;
   - graphics and lower thirds present;
   - stream coverage per segment;
   - overlapping sessions needing separate crew;
   - missing times and address mismatches across documents;
   - typos such as "10:00 to 12:00 a.m." (flag them, never silently correct).
7. **Link media on every cue.**
   1. Search mail, WhatsApp and files shared with the owner for every version sent directly to them, not only the team folder. Ceremonial items (anthem and similar) often exist in several versions from different senders.
   2. Link the chosen version as the main link and the others as Link 2, 3 and 4.
   3. The link must point at the actual media file, or a YouTube link when there is no file, never a folder or a note.
   4. For YouTube, first search mail and the drive for `youtube.com` or `youtu.be` links someone already sent. Search YouTube yourself only when nobody referenced one, and say in the next column who referenced it or that you chose it.
   5. Late items (for example a file that arrives on the day and covers only one part of a combined segment): link that file, name the presenter and keep MISSING for the other parts in the same row.
   6. Write links as rich text links, one label per link (in Google Sheets: a batch update with text format runs that carry a link uri). Never bare URLs and never several URLs in one HYPERLINK formula. Status wording goes in Notes, never in the cue cell.
8. **Format:**
   - Freeze only the table header block and zero columns (frozen columns create a bar in the middle).
   - Clip most cells and set row height to 22 px so each row stays one line. Only Segment and Notes wrap; reset row heights after setting wrap.
   - Target about 1440 px total width: Time 70, # 40, Item 220, Presenter 140, each link column 150, Notes 260. Shrink unused link columns to the 20 px minimum.
   - Header bold, dark fill, white text, Arial 10; light row banding; light gray rows for block headers, BREAK and LUNCH; light gray grid instead of heavy borders; MISSING in red text.
9. **Merging an organizer's newer run order:**
   1. Export both to sanitized text and diff them locally.
   2. Cross-check the diff with a web model (see `web-llm-offload`).
   3. Ask the owner only about real conflicts (start times, role swaps).
   4. Back up formulas to CSV and count links per tab.
   5. Merge their content while keeping every link; recount links afterwards (the counts must match or grow).
   6. Record each overridden value in Notes as `was: <old value>`.

## Verification

- Every official session is present with times exactly as printed, sorted by day then time.
- No time cell shows as a number or date serial.
- Every cue cell with media holds a working link to a file (open a sample of them); every gap says MISSING in red.
- Link counts per tab are equal or higher after any merge.
- Freeze, widths and row heights look right in a screenshot of the sheet.

## Failure modes and fixes

| Problem | Fix |
|---|---|
| Times turned into serials or dates | Rewrite them as raw text and set the column to plain text. |
| Rows grew tall after setting wrap | Reset row heights to 22 px. |
| A link points at a folder | Replace it with the file link inside that folder. |
| Ceremonial file absent everywhere | MISSING in red plus a Questions row; never substitute. |
| Two programs disagree | Newest official program wins; log the other value in Notes and ask. |
| Web model not signed in | Use the other web model (see `web-llm-offload`). |

## After

Report to the user: the sheet link, what was changed and a numbered list of open calls with today's or the soonest items first.
