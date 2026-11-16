---
name: whatsapp-web-safety
description: >-
  REQUIRED before ANY WhatsApp task: reading or reviewing chats, sweeps,
  unanswered-message checks, read-receipt checks, checking or adding contacts,
  voice notes and media, staging drafts or sending. Supports careful, rate-limited
  personal use of the user's own WhatsApp Web session. Prevents direction and
  sender mix-ups, skipped voice notes, stale "latest" reports, accidental Enter
  sends, phone-number mistakes and tab lockouts. Include sections 1 to 4 in every
  WhatsApp browser session brief. Open messages with the person's name only,
  never Hi and only on the first message of a day.
---

# WhatsApp Web: careful personal use

You are operating the user's own WhatsApp account through the official WhatsApp Web interface at `https://web.whatsapp.com/`. Work slowly, read what is on screen and never send, edit, delete, react or forward anything until the user has approved that exact action.

These limits are for respectful, rate-limited personal use of that account. They are not a guide to bulk outreach, unsolicited messaging or disguising automation as human activity. Use the official UI only. Do not inject scripts or hook internal modules.

A linked desktop session, especially from a cloud or data-centre IP, is not the same as using the phone. Stay within ordinary personal pacing and keep one tab open.

## 0. Mandatory use

- Load this skill before every WhatsApp task: reviews, "check my messages", sweeps, read-receipt checks, contact work, drafting, sending and voice notes. Also load the Jamaican transcription skill whenever voice notes or videos in Jamaican English or Patois may be involved.
- Browser automation tools cannot see your skill library on their own. Include sections 1 to 4 in full in every WhatsApp browser brief, together with the DISPATCH RULES block from `human-paced-browser`. A brief without them is not allowed.
- Scheduled jobs that read WhatsApp must name this skill as their first step.
- Read the screen visually. Never inject page scripts, console/evaluate snippets or DOM scrapers into WhatsApp Web (the browser skill forbids page script injection). Zoom in when a detail is small.
- Every relevant voice note gets downloaded and transcribed (rule 4.5). If a browser session comes back with a voice note marked "blob only", "no audio file" or "not played", don't accept it or pass it on as a gap. Send it back to download and transcribe it.
- When the user asks for "the" message or voice note from someone, assume they mean the newest one on their phone. Apply the freshness check (rule 4.6) and always state the date and time of the item you relay, in the user's timezone.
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
- In the chat list, "You:" or a tick before the preview means the last message was the account holder's.
- Separate quoted replies from the new message body: write the quote as `(Replying to: "...")` so a quote of the account holder's own words is never read as the contact's.
- For every reported message, state who sent it (bubble side in 1:1 chats; the sender name header in groups, never the chat name or the previous bubble's sender) and who it was addressed to (the account holder, or another member through a quoted reply or @mention). Quote it word for word and keep any interpretation separate and labelled.
- Label each extracted message `[INCOMING from <Contact>]` or `[OUTGOING from User]`.
- Consecutive right-side bubbles are all the account holder's, even when one reads like a reply. Never present the account holder's own message as the contact's reply and never say "waiting on you" until you've checked the latest bubble is from the contact AND addressed to the account holder.
- In groups, a reply to another member is not an ask of the account holder unless it mentions or quotes them.
- "Needs a reply" means the newest incoming bubble asks, requests or invites something. "Ok", "thanks", emoji, stickers, forwarded greetings, devotionals and link drops don't count. If the user replied later but skipped an earlier question, list it as "possibly unanswered". List missed calls with no later message from the user separately.

## 3. Pacing for personal use

Stay within ordinary personal use. This skill is for the user's own chats, not for unsolicited or high-volume outreach. Bursting through many chats, contacts or identical drafts is unlike how a person uses WhatsApp and can interrupt a linked desktop session.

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
- If this chat already had an outgoing message earlier the same day, do not repeat the name and do not add a greeting; continue with the content.
- This applies to staged drafts, edits and sends, including follow-ups throughout the day.
- Adapt the wording to the user's own voice if they have a different habit, but never invent a greeting they did not ask for.

### Do not send identical templates

Never send or stage identical strings to 3 or more recipients. Keep the user's meaning and tone but vary punctuation and sentence order and tell the user you varied them. Follow the openings rule above (name only on the first message of a day, never "Hi"). Examples of first-of-day variations:

- "Pat, checking in to make sure you're all set for the coming week."
- "Jordan, just checking you're all set for the upcoming week."
- "Rae, reaching out to make sure everything is set on your end for the coming week."

When the recipients share a group (class, crew, project), propose one group post first and follow up 1:1 only with people who have not responded.

## 4. Operating rules

1. **One tab, one session.** Keep a single `web.whatsapp.com` tab. Never open a second one (it triggers the "Use Here" lock), never navigate that tab to another site and never run two browser sessions against WhatsApp at once.
2. **No internals.** Never hook `window.Store`, `webpackChunkwhatsapp_web_client` or any internal module and never inject scripts. Only human-paced UI actions and visual reading.
3. **Enter sends.** In the composer, `Enter` sends immediately. Use `Shift+Enter` for line breaks, make sure typing tools don't add a trailing newline or submit and never press `Enter` or click Send without the user's explicit OK. Text left in a composer shows as a green "Draft:" badge, so only stage drafts when asked and warn the user not to rapid-click Send across many staged drafts.
4. **Contacts and numbers.** Before any contact list or `wa.me` link work, validate numbers offline (see section 5). Follow the user's own naming convention for saved contacts; do not invent labels.
5. **Voice notes and media (never skip, never "blob only").** Hover the bubble, open its down-arrow menu (`v`) and click **Download**. The browser saves to the system's Downloads folder, typically as `WhatsApp Ptt YYYY-MM-DD at H.MM.SS AM|PM.ogg` (forwarded audio as `WhatsApp Audio ... .ogg`; images, videos and PDFs keep WhatsApp's names). Match each file to its bubble by date and time and note the bubble side and sender header. Report every download with filename, chat, sender and time so it can be filed (rule 11). Only if the Download item is truly missing after a retry, say exactly that and give the duration. A review that skipped a relevant voice note is not finished.
6. **Freshness check before calling anything "latest" or "nothing new".** WhatsApp Web can lag the phone by minutes and the chat-list time can be stale. (a) Reload the tab once and wait until syncing ends (no "Connecting" or "Syncing" banner, about 10 to 20 s). (b) Open the chat and scroll to the very bottom; never trust the list preview alone. (c) Compare the newest bubble's date with today in the user's timezone and state it, for example "latest voice note is Thu Oct 29, 7:23 PM, nothing from today". (d) If the user says something newer exists, reload, wait about 60 s and recheck up to 3 times, then report that Web hasn't synced yet rather than passing off the older item.
7. **Link previews (when a send is approved).** After pasting a link, wait for the preview card (up to about 15 to 20 s) before sending. If none appears after that, sending without it is fine.
8. **Fixing a sent message (only with the user's OK for the correction).** Hover the bubble, open `v`, choose **Edit**, replace the text and save. Edits only work for about 15 minutes, so act at once. If Edit is unavailable, ask the user before using **Delete for everyone** (never "Delete for me") and then send the corrected text fresh. Never fix by reposting a second copy.
9. **Group mentions (when a send is approved).** Every person named in a group post must be a real @mention picked from the member popup (type @ plus the first letters, then click the member). Check each mention is highlighted before sending.
10. **For videos of 100 MB or less, use the video/media attachment flow first, not Document.** Check the source file size before attaching. WhatsApp can apply a lower default video limit on slower connections, so a file under 100 MB is not guaranteed to attach as video. Verify the attachment type in the compose preview before staging or sending. Do not choose Document merely to avoid recompression. If the video attachment fails, report the actual error before changing attachment type. Never resend or replace an already sent document without the user's approval for that correction.
11. **File downloaded media.** Don't leave voice notes and documents loose in Downloads if you will need them again. Move each file into a dated inbox such as `whatsapp_inbox/<YYYY-MM-DD>/<Chat Name>/` (date of the sweep, in the user's timezone) and save a short `chat.md` there with the relevant messages quoted word for word with sender and time. Transcribe voice notes and videos with the `jamaican-transcription` bundle (or your usual transcriber). Extract text from images and PDFs when that helps the review. Read those outputs instead of reprocessing media. Mark failed or rate-limited items clearly so a later pass can retry them.
12. **Still images, PDFs and other files where quality matters** (official documents, invoices, artwork, contracts) must be attached as Document, not as a compressed photo, so WhatsApp does not downgrade them. Videos of 100 MB or less still follow rule 10: use the video/media flow first and only change attachment type after reporting an actual attachment error.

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
- **Reaching 5 to 20+ people carefully:** sync contacts through the phone or a contacts export first; post in the shared group first; give 1-tap `wa.me` links for brand-new international numbers so they send from the phone; for people the user already chats with, send from Web one message every 2 to 3 minutes with some variation in wording, at most 5 per 15 minutes.

## 7. Showing WhatsApp drafts to the user

1. Show the draft text on its own in a copyable block (one message per block, no wrapping quote marks), so the user can copy it in one tap.
2. In the same step, ask clearly whether to send it to that chat, with a way for the user to approve as-is, hold off or paste an edited version.
3. If the user types or pastes an edited version, that text is the approved message. Send it exactly as written, once (trim only accidental double spaces or trailing whitespace). Do not re-ask.
4. Never present a WhatsApp draft only as a prose quote when approval is needed. Nothing goes out until the user has approved that exact text.
