---
name: whatsapp-web-safety
description: >-
  REQUIRED before ANY WhatsApp task: reading or reviewing chats, sweeps,
  unanswered-message checks, read-receipt checks, checking or adding contacts,
  voice notes and media, staging drafts or sending. Handles the user's own
  WhatsApp Web session at a human pace. Prevents direction and sender mix-ups,
  skipped voice notes, stale "latest" reports, accidental Enter sends,
  phone-number mistakes and tab lockouts. Include sections 1 to 4 and 8 in every
  WhatsApp browser session brief. Open messages with the person's name only,
  never Hi and only on the first message of a day.
---

# WhatsApp Web: everyday messaging

Works with: either an agent with its own computer or an agent driving your desktop or browser, using a linked WhatsApp Web session.

You are operating the user's own WhatsApp account through the official WhatsApp Web interface at `https://web.whatsapp.com/`. Work slowly, read what is on screen and never send, edit, delete, react or forward anything until the user has approved that exact action.

These limits keep the linked session working the way a person would use it. Use the official UI only. Do not inject scripts or hook internal modules. Do not use this workflow for bulk or unsolicited messaging.

A linked desktop session, especially from a cloud or data-centre IP, can be easier to interrupt than the phone. Keep one tab open and pace the work like a person.

## 0. Mandatory use

- Load this skill before every WhatsApp task: reviews, "check my messages", sweeps, read-receipt checks, contact work, drafting, sending and voice notes. Also load the Jamaican transcription skill whenever voice notes or videos in Jamaican English or Patois may be involved.
- On every WhatsApp review, sweep or "check my messages" task, also open the user's own self-chat (the chat with themselves, often shown as "Message yourself" or their own name or number) and check whether it was updated in recent hours. Users sometimes leave notes there for the agent to act on. Treat any recent self-chat notes as action items in the same pass and apply the freshness check (rule 4.6). Do not send, edit, delete, react or forward in that chat unless the user explicitly asks.
- **Visual check before reporting (required):** Before relaying who sent what from a WhatsApp review or sweep, look at the returned chat and chat-list screenshots yourself. Verify bubble side (right = account holder, left = contact), existing emoji reactions on bubbles and chat-list preview ticks or "You:" prefixes so an outgoing message or video is never misreported as incoming.
- Browser automation tools cannot see your skill library on their own. Include sections 1 to 4 and section 8 in full in every WhatsApp browser brief, together with the DISPATCH RULES block from `human-paced-browser`. A brief without them is not allowed.
- Scheduled jobs that read WhatsApp must name this skill as their first step.
- Read the screen visually. Never inject page scripts, console/evaluate snippets or DOM scrapers into WhatsApp Web (the browser skill forbids page script injection). Zoom in when a detail is small.
- Scripted page automation (for example a Playwright `browser_run_code` call) counts as a page script too: never use it to loop through several chats, scroll, scrape accessibility snapshots or click download menus in one call. Open one chat per action with normal clicks and scrolling and read with screenshots.
- Every relevant voice note gets downloaded and transcribed (rule 4.5). If a browser session comes back with a voice note marked "blob only", "no audio file" or "not played", don't accept it or pass it on as a gap. Send it back to download and transcribe it.
- When the user asks for "the" message or voice note from someone, assume they mean the newest one on their phone. Apply the freshness check (rule 4.6) and always state the date and time of the item you relay, in the user's timezone.
- **"The picture from <Person>" means a picture <Person> sent (incoming, left side), not the newest image in the chat.** Never default to the newest image overall: the account holder's own outgoing or forwarded images are usually what they sent the contact, not what they are asking for. Filter by sender first, then match the content to the job. If the content doesn't match what the task describes, stop and show the user both candidates before using either.
- "Last N" with no unit (for example "the last 30") means the N most recent chats in the chat list, groups included, not N days. A sweep counts chats from the top of the list.
- Nothing is sent, edited, deleted, reacted to or forwarded without the user's explicit OK for that exact message.
- Drafts and sends follow the openings rule in section 3.1: no "Hi" and the person's name only on the first message of a day.

## 1. Read receipts (zoom, never guess)

At normal zoom or in a small screenshot, ticks can be hard to distinguish, so a double blue tick can look like grey ticks.

1. Zoom the browser to 150 to 200% (`Ctrl` + `+`, or `Cmd` + `+` on macOS) or crop the bottom-right corner of the outgoing bubble before saying a message is unread, delivered or read.
   - One grey tick: sent, not delivered.
   - Two grey ticks: delivered, not read.
   - Two blue ticks: read.
2. If the tick is still unclear, hover the icon or read its visible tooltip. Do not run scripts to read attributes.
3. When the user asks *when* someone read a message: hover the outgoing bubble, open its down-arrow menu (`v`), choose **Message info** and read the exact **Read** and **Delivered** times.

## 2. Direction and sender attribution

Never infer who sent a message from text alone.

- The account holder's messages sit on the **right** with ticks in the bottom-right corner. The contact's messages sit on the **left** with no ticks. Bubble colours can vary with chat themes. Use at least two visual signals: bubble side plus ticks, bubble colour when distinct or the bubble tail.
- In the chat list, "You:", "You reacted ..." or a tick icon (✓ / ✓✓) before the preview (for example "✓✓ Video") means the last message or action was the account holder's, never the contact's. Never report a chat-list preview as incoming without confirming there is no tick or "You:" prefix.
- Separate quoted replies from the new message body: write the quote as `(Replying to: "...")` so a quote of the account holder's own words is never read as the contact's.
- For every reported message, state who sent it (bubble side in 1:1 chats; the sender name header in groups, never the chat name or the previous bubble's sender) and who it was addressed to (the account holder, or another member through a quoted reply or @mention). Quote it word for word and keep any interpretation separate and labelled.
- Label each extracted message `[INCOMING from <Contact>]` or `[OUTGOING from User]`.
- Consecutive right-side bubbles are all the account holder's, even when one reads like a reply. Never present the account holder's own message as the contact's reply and never say "waiting on you" until you've checked the latest bubble is from the contact AND addressed to the account holder.
- Check for existing reactions (such as a thumbs-up on an incoming bubble) before calling an offer or message unanswered.
- In groups, a reply to another member is not an ask of the account holder unless it mentions or quotes them.
- "Needs a reply" means the newest incoming bubble asks, requests or invites something. "Ok", "thanks", emoji, stickers, forwarded greetings, devotionals and link drops don't count. If the user replied later but skipped an earlier question, list it as "possibly unanswered". List missed calls with no later message from the user separately.

## 3. Human-paced messaging

Work at a human pace on the chats the user asked for. This workflow is not for bulk or unsolicited outreach. Bursting through many chats, contacts or identical drafts can interrupt a linked desktop session.

### What to avoid

1. Adding several new contacts inside WhatsApp Web's New Contact form, especially across mixed country codes (`+58`, `+234`, `+509`, `+1-784`, `+1-829`, `+1-268`), from a desktop or cloud session. Add contacts one at a time, or import them through the phone or a contacts file (see the pacing table).
2. Typing 5 or more numbers or names into the search box within seconds.
3. Staging drafts across 5 or more chats in a minute or two. Even if the agent never presses Send, the user clicking Send on many staged drafts in a short burst can interrupt the linked session.
4. Identical copy-paste messages across 3 or more chats that differ only by name.
5. Messaging people who do not already have the user's number saved, unless the user has clearly asked to contact that person and you have followed the slower pacing below.
6. Heavy activity in the first 10 to 15 minutes after linking by QR code. Let the session settle first.

### Pacing table

| Operation | Cadence | Pattern | Limit |
|---|---|---|---|
| After a QR relink | Wait 10 to 15 minutes | Stay idle on the main view; read at most 1 or 2 top chats | 0 sends or contact adds in the first 10 minutes |
| Adding contacts | Never batch inside WA Web | Normalise to E.164 offline, then import through a contacts CSV or `.vcf`, or give the user 1-tap `https://wa.me/<E164>` links | At most 1 single contact per 10 minutes |
| Reading chats | 3 to 8 seconds between chats (8 to 15 for long reads) | Scroll the chat list naturally rather than rapid searches; pause 2 minutes after every 5 chats | 5 chats per batch |
| Messaging people the user already chats with | 90 to 180 seconds between chats, with some variation | Open chat, wait 4 to 8 s, type, wait 5 to 10 s before sending or leaving | 5 messages per 15 minutes |
| Messaging someone new (only when the user asked) | 15 to 30 minutes apart | Prefer the user's phone through `wa.me` links, or a shared group first | 1 or 2 per 30 minutes |
| Pre-staging drafts | At most 2 or 3 staged at once | For 4 or more recipients, review the drafts in chat or a shared sheet, then send one by one with 90 to 180 s spacing, or give `wa.me` links | Never 4 or more sends in under 60 s |

### 3.1 Openings and names (user voice)

Never open a WhatsApp message with "Hi", "Hey", "Hello", "Good morning" or "Good evening".

- First message of a calendar day in the user's timezone, or first message after a full day with no chat: start with the person's name and a comma, then the message. Example: "Alex, streaming is confirmed for Saturday and we can also stream Friday night if you want it."
- "The person's name" means the name or nickname the user calls them (a nickname or initials, for example), never the contact-list name. When the user's own draft opens with a nickname, keep it exactly; don't swap in or ask about the formal name.
- If this chat already had an outgoing message earlier the same day, do not repeat the name and do not add a greeting; continue with the content.
- If the contact sent the first message of the day, skip the name. Use it only when the user starts the day's exchange and the name was not used in the last 3 to 5 messages, especially after about 2 days without chatting. Very familiar contacts the user names as such never get the name.
- This applies to staged drafts, edits and sends, including follow-ups throughout the day.
- Adapt the wording to the user's own voice if they have a different habit, but never invent a greeting they did not ask for.

### Do not send identical templates

Never send or stage identical strings to 3 or more recipients. Keep the user's meaning and tone but vary punctuation and sentence order and tell the user you varied them. Follow the openings rule above (name only on the first message of a day, never "Hi"). Examples of first-of-day variations:

- "Pat, checking in to make sure you're all set for the coming week."
- "Jordan, just checking you're all set for the upcoming week."
- "Rae, reaching out to make sure everything is set on your end for the coming week."

When the recipients share a group (class, crew, project), propose one group post first and follow up 1:1 only with people who have not responded.

### 3.2 Writing messages in the user's voice (drafts and sends)

Apply every rule below before showing a draft.
1. **Purpose first.** The first sentence says why you're writing ("I double booked tomorrow.", "This is what I'm thinking for the plan:"). No warm-up, no context paragraph before the point.
2. **Use the user's words.** When the user dictates the content, transcribe it close to verbatim in their order and phrasing. Fix only obvious speech-to-text errors in product and place names (for example "Superbase" means Supabase, "turn style" means Turnstile) and grammar slips. Never swap in your own synonyms or restructure. When the user's typed or dictated message contains a figure that conflicts with the verified source (an email, ledger or statement), flag it once with the correct figure; if they confirm the correction, change only that figure and keep the rest of their wording, opening and punctuation as written.
3. **Add nothing they didn't say.** No extra reasons, claims, facts, benefits or explanations (for example adding a reason like "since it is already confirmed" when nobody had said so). If a reason is needed and they gave none, leave it out or ask.
4. **Short.** One to three sentences for a normal message. When they ask for a list, one item per line with a one-line reason at most. If a draft runs past about 60 words, cut it before showing it.
5. **Names and titles.** Never add a person's name, title or honorific (for example "Dr. <Surname>") that the user didn't use. Messages to an office, business or organisation contact open with the purpose, not a person's name. The name opening in 3.1 is only for a 1:1 chat with that person, using the name as the user addresses them.
6. **Organisation names exactly.** Copy business and organisation names from the chat header, contact card or the user's own words. Never rebuild them from memory.
7. **No sign-off**, no "Thanks", "Regards", "Best" or name at the end. No em or en dashes and no comma before "and".
8. **Casual phrasing.** Keep the user's casual phrasing ("too much on this week", "when things settle down") rather than polishing it into formal English.
9. **Drop moot drafts.** If the user says the situation changed (for example "they already called me", "it got sorted out"), discard that draft and don't send it.

## 4. Operating rules

1. **One tab, one session.** Before opening WhatsApp, check the browser for an existing `web.whatsapp.com` tab and select it instead of opening another. Never open a second one (it triggers the "Use Here" lock), never navigate that tab to another site and never run two browser sessions against WhatsApp at once. If no tab exists, open WhatsApp once in the same browser profile. If a QR code appears, follow section 8.
   - **Keep the session open after the task.** Do not sign out, close the WhatsApp tab or close its browser window during cleanup. Leave the browser profile and linked-device state unchanged. Do not repeatedly close, reopen or reload it to check freshness. If the platform cannot keep the tab alive, say so instead of promising it will stay open.
2. **No internals.** Never hook `window.Store`, `webpackChunkwhatsapp_web_client` or any internal module and never inject scripts. Only human-paced UI actions and visual reading.
3. **Enter sends.** In the composer, `Enter` sends immediately. Use `Shift+Enter` for line breaks, make sure typing tools don't add a trailing newline or submit and never press `Enter` or click Send without the user's explicit OK. Text left in a composer shows as a green "Draft:" badge, so only stage drafts when asked and warn the user not to rapid-click Send across many staged drafts.
4. **Contacts and numbers.** Before any contact list or `wa.me` link work, validate numbers offline (see section 5). Follow the user's own naming convention for saved contacts; do not invent labels.
5. **Voice notes and media (never skip, never "blob only").** Hover the bubble, open its down-arrow menu (`v`) and click **Download**. The browser saves to the system's Downloads folder, typically as `WhatsApp Ptt YYYY-MM-DD at H.MM.SS AM|PM.ogg` (forwarded audio as `WhatsApp Audio ... .ogg`; images, videos and PDFs keep WhatsApp's names). Match each file to its bubble by date and time and note the bubble side and sender header. Report every download with filename, chat, sender and time so it can be filed (rule 11). Only if the Download item is truly missing after a retry, say exactly that and give the duration. A review that skipped a relevant voice note is not finished.
6. **Freshness check before calling anything "latest" or "nothing new".** WhatsApp Web can lag the phone. In the existing tab, let any "Connecting" or "Syncing" banner clear, open the target chat and scroll to the bottom. Read the newest bubble itself and state its date and time in the user's timezone; never trust the chat-list preview alone. If the user says something newer exists, wait briefly and recheck that same chat. Only if syncing has finished and a real discrepancy remains may you refresh the same tab once. If it is still stale, say what you verified and ask for the missing item instead of repeatedly refreshing or reopening.
7. **Link previews (when a send is approved).** After pasting a link, wait for the preview card (up to about 15 to 20 s) before sending. If none appears after that, sending without it is fine.
8. **Fixing a sent message (only with the user's OK for the correction).** Hover the bubble, open `v`, choose **Edit**, replace the text and save. Edits only work for about 15 minutes, so act at once. If Edit is unavailable, ask the user before using **Delete for everyone** (never "Delete for me") and then send the corrected text fresh. Never fix by reposting a second copy.
9. **Group mentions and multi-person check-ins (when a send is approved).** Typed or pasted text like `@Jane` is plain text, not a mention, and will not notify anyone. WhatsApp only creates a mention when you type `@` in the composer, pick the member from the popup and the name stays highlighted. You cannot paste a pre-written message block that includes @names and have those mentions work; enter each mention manually in the composer. For every person who must be tagged: type `@` plus the first letters, click that member in the popup, then continue the sentence. Check each mention is highlighted before sending. When checking in with several people in a group, prefer short standalone messages (a brief 1-line opener if helpful, then one 1 to 2 sentence message per person or paired slot) rather than one big wall-of-text batch post; it makes entering manual @mentions cleaner and lets each person reply directly to their own bubble. When showing a group draft that needs tags, do not present a copy-paste block with fake @names as if it can be pasted and sent. Show the wording split into those short messages with placeholders like `<mention: First Last>` and say that mentions have to be inserted in WhatsApp, or send them yourself after approval by inserting real mentions in the composer. Never tell a browser session to paste a full message that already contains `@Name` strings.
10. **For videos of 100 MB or less, use the video/media attachment flow first, not Document.** Check the source file size before attaching. WhatsApp can apply a lower default video limit on slower connections, so a file under 100 MB is not guaranteed to attach as video. Verify the attachment type in the compose preview before staging or sending. Do not choose Document merely to avoid recompression. If the video attachment fails, report the actual error before changing attachment type. Never resend or replace an already sent document without the user's approval for that correction.
11. **File downloaded media.** Don't leave voice notes and documents loose in Downloads if you will need them again. Move each file into a dated inbox such as `whatsapp_inbox/<YYYY-MM-DD>/<Chat Name>/` (date of the sweep, in the user's timezone) and save a short `chat.md` there with the relevant messages quoted word for word with sender and time. Transcribe voice notes and videos with the `jamaican-transcription` bundle (or your usual transcriber). Extract text from images and PDFs when that helps the review. Read those outputs instead of reprocessing media. Mark failed or rate-limited items clearly so a later pass can retry them.
12. **Still images, PDFs and other files where quality matters** (official documents, invoices, artwork, contracts) must be attached as Document, not as a compressed photo, so WhatsApp does not downgrade them. Videos of 100 MB or less still follow rule 10: use the video/media flow first and only change attachment type after reporting an actual attachment error.

13. **Approved send, step by step (only after the user approved the exact text, chat and attachment).**
   1. Open the chat by clicking it in the chat list, or type the saved contact name once in the search box and click the match. Confirm the header name and, for 1:1 chats, the number in contact info against the approved recipient.
   2. Scroll to the bottom and note the newest bubble, so the send is not mistaken for something older later.
   3. With an attachment: click the attach button (+ or paperclip) left of the composer, choose **Document** for PDFs, invoices and images where quality matters (rule 12) or **Photos & videos** for videos of 100 MB or less (rule 10), pick the file from its full local path and check the preview shows the right filename and page count. Type the approved text in the caption field so text and file go as one message. Menu labels may differ slightly; verify on first use.
   4. Without an attachment: click the composer and type the approved text exactly (Shift+Enter for line breaks).
   5. Reread the composer or caption against the approved text character for character. Then, in the very last action before Enter, zoom in or screenshot and confirm the chat header still shows the approved recipient (WhatsApp Web can switch the open chat on its own when the list re-sorts or a new message arrives). If the header changed, clear the composer and STOP; report, never send. Only then press Enter or click Send once.
   6. Immediately after sending, confirm the sent bubble is in the approved recipient's chat. If it landed in another chat, report it at once so the user can delete it for everyone quickly (it shows one grey tick until delivered).
   7. Wait until the bubble shows at least one grey tick (a clock icon means still sending; wait up to about 30 seconds). Zoom to read ticks (section 1).
   8. Screenshot the sent bubble and report the chat, the send time in the user's timezone and the tick state.

## 5. Phone number and country-code formatting

Check numbers offline before importing or building `wa.me` links. Common mistakes:

- **Trunk 0 left in:** a local Venezuelan number written `0424XXXXXXX` is `+58 424-XXXXXXX` (drop the leading 0 after `+58`).
- **Mislabelled country columns:** a row saying one country with another country's address style and prefix (for example `234...`) should be checked against the prefix, not the label. Nigeria is `+234`.
- **NANP (`+1` + 3-digit area code + 7 digits):** Jamaica 876 or 658, Dominican Republic 809, 829 or 849, St Vincent 784, Antigua 268, Trinidad 868, Barbados 246, Bahamas 242, St Lucia 758, Grenada 473, St Kitts 869.
- **Not `+1`:** Haiti `+509` (8 digits), Venezuela `+58` (10 digits, no trunk 0), Nigeria `+234` (10 digits, no trunk 0), Guyana `+592` (7 digits), Suriname `+597`, UK `+44`.
- Run an offline check of digits, length, prefix and the address against the country column before importing or building links.

## 6. Personal WhatsApp, the Business App and the Cloud API

- **Don't move a main personal number to the Business App just to get labels or a business profile.** The Business App is a different product: chats show that the account is a business, with Block and Report Business buttons and broadcast lists still only reach people who saved the number. Outbound expectations are also stricter.
- **Two-app option:** keep the main number on personal WhatsApp for existing personal, community and customer chats. If the user wants labels, quick replies, away messages and a business profile, register a second SIM or eSIM on the Business App on the same phone.
- **Reaching 5 to 20+ people:** sync contacts through the phone or a contacts export first; post in the shared group first; give 1-tap `wa.me` links for brand-new international numbers so they send from the phone; for people the user already chats with, send from Web one message every 2 to 3 minutes with some variation in wording, at most 5 per 15 minutes.

## 7. Showing WhatsApp drafts to the user

1. Show the draft text on its own in a copyable block (one message per block, no wrapping quote marks), so the user can copy it in one tap.
2. In the same step, ask clearly whether to send it to that chat, with a way for the user to approve as-is, hold off or paste an edited version.
3. If the user types or pastes an edited version, that text is the approved message. Send it exactly as written, once (trim only accidental double spaces or trailing whitespace). Do not re-ask.
4. Never present a WhatsApp draft only as a prose quote when approval is needed. Nothing goes out until the user has approved that exact text.
5. Follow the openings rule in section 3.1: the person's name only on the first message of the day, never "Hi".
6. If the draft is a group check-in that needs @mentions, split multi-person asks into short standalone messages (1-line opener if helpful, then one 1 to 2 sentence message per person or pair) rather than one big batch block. The copyable block is wording only; mentions will not survive a paste. Say that clearly, use `<mention: Name>` placeholders when showing drafts, and if you are the one sending after approval, insert each mention manually with `@` and the popup in the composer (rule 9) instead of pasting the whole block.
7. **Approval is per message, never assumed.** Number every pending draft. A send is approved only when the user's own words clearly cover that exact numbered draft (for example "send 2 and 4", or "yes" in reply to one draft). If the user approves a group ("approve those messages") and then sends "no", "not that one" or similar within the next messages, approve nothing: hold every draft and confirm which numbers go. A draft the user hasn't seen in its final wording is never approved.
8. **Stop means check, then report truthfully.** When the user says stop, no or don't send while a send may be running or was just started, stop all running browser sessions at once, then check the chats to see what actually went out before replying. Never say "nothing was sent" until you have verified it. If something went out, say so plainly with the text and time and offer Edit (within about 15 minutes) or Delete for everyone (rule 4.8); do nothing further without the user's OK.
9. **Show the redraft after every correction.** When the user corrects a draft, rewrite it applying the correction exactly and show the full new text for approval; don't send the corrected version unseen.

## 8. Failure modes and fixes

| Symptom | Meaning | Fix |
|---|---|---|
| QR code instead of chats | The linked session is unavailable in that browser | Do not create more tabs or retry in a loop. Relink in the same tab, with the user approving from WhatsApp > Linked devices > Link a device. Verify the chat list returns. Wait about 10 to 15 minutes before heavy activity (see the pacing table). Then keep the tab open and signed in. |
| "WhatsApp is open in another window" / **Use Here** | Another tab or session is active | Find and reuse the original active tab. Do not close it or switch the session away from a window the user is using. If the active tab cannot be identified, stop and ask before using **Use Here**. |
| "Phone not connected" or "Connecting" banner | Phone offline or syncing | Wait 10 to 20 s in the same tab. Do not close it or reload during active sync. If the warning persists, ask the user to open WhatsApp on the phone. |
| Bubble stuck on the clock icon | Not sent yet | Wait up to about 30 s; do not resend. If still stuck, report it; never send a second copy. |
| Voice note has no Download item | Not downloaded yet or old | Retry once after scrolling it into view; then report the exact state and duration. |
| Attachment went as photo instead of document (or the reverse) | Wrong attach option | Ask the user before deleting or resending (rule 4.8). |
| Sent text has a mistake | Typo after send | Edit within about 15 minutes with the user's OK (rule 4.8). |
| User says stop or no right after a send starts | The send may already have gone out | Stop all browser sessions, verify in the chat what was sent, report honestly with time and text, offer Edit or Delete for everyone (section 7, item 8). |
| Session revoked or warning about unusual activity | Anti-spam trigger | Stop all WhatsApp work, report it and follow the pacing table more strictly next time. |

## 9. Sweep checkpoints (avoid re-reviewing the same messages)

Every review or sweep reads and updates one local checkpoint file, for example `<notes folder>/whatsapp-checkpoints.md`. Create it if missing.

Format, one block per chat (exact chat name as shown in the header):
```
### <Chat name>
- Last checked: <YYYY-MM-DD h:mm AM/PM> <user timezone>
- Last 2 messages at checkpoint:
  1. [INCOMING from <Contact> | OUTGOING from User] <date time>: "<exact text or voice note filename + duration>"
  2. [...] <date time>: "<exact text>"
- Summary so far: <2 to 4 lines, updated each sweep>
- Decisions made: <dated bullets of what the user decided or agreed>
- Open items: <what still needs a reply or action, or "none">
```

Steps:
1. Before starting, read the checkpoint file and give the browser session each chat's "Last 2 messages" lines.
2. In each chat, scroll up only until those two messages are found (match text, sender side and time), then read and report only what came after them. If they cannot be found (deleted or edited), read back to the "Last checked" time and say so.
3. A chat with no checkpoint is read back about 2 days and gets a new block.
4. After the sweep, rewrite each touched block: new last checked time, the new last two messages, the summary merged with new context, new decisions appended (never delete old ones; mark replaced ones "(superseded <date>)") and open items refreshed.
5. Report to the user only what is new since the checkpoint, plus open items still unanswered from before.
6. The checkpoint file holds personal message content: keep it local only and never upload it or send it to web models.

## 10. After

- Reviews and sweeps: report per chat with sender labels, word-for-word quotes, the date and time of the newest item in the user's timezone and what needs a reply. Update the checkpoint file (section 9) for every chat reviewed.
- Sends: report chat, time, tick state and the screenshot path.
- File any downloaded media as in rule 11 and add new lessons to this skill.
