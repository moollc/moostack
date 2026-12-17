# WhatsApp Web workflow

Works with: either an agent with its own computer or an agent driving your desktop or browser, using a linked WhatsApp Web session.

A protocol for agents that read or send WhatsApp through the official `https://web.whatsapp.com/` interface on the user's own account. It helps an agent handle everyday messaging the way a person would: fewer sender mix-ups, fewer skipped voice notes, fewer stale "latest" reports, no accidental Enter sends and no second-tab lockouts.

There are no scripts to install. Copy this folder into your agent's skill library and treat it as required before any WhatsApp task. Always pair it with [human-paced-browser](../human-paced-browser/). For Jamaican English or Patois voice notes, also use [jamaican-transcription](../jamaican-transcription/).

Use the official UI only and keep a human pace. Do not use this workflow for bulk or unsolicited messaging.

## Why pacing matters on Web

A linked WhatsApp Web session often runs from a desktop, office or cloud IP, which is not the same as using the phone. Pace the work like a person. Batching new contacts, bursting identical drafts or rapid-clicking Send on several pre-staged drafts can interrupt the linked session.

## What's in the skill

- How to read ticks (zoom in; never guess from a small screenshot)
- How to attribute senders (bubble side and ticks, not the wording alone)
- Pacing limits for reading, messages to people the user already chats with, new contacts and contact adds
- A default opening style: no "Hi"; the person's name only on the first message of a day (adapt if the user has a different habit)
- Voice-note download and transcription, never "blob only"
- A freshness check before calling anything "latest"
- Caribbean and international phone-number formatting (trunk zeros, NANP vs `+58` / `+234` / `+509`)
- When not to move a personal number onto the Business App
- A draft-approval flow so nothing is sent until the user signs off on the exact text
- Writing drafts in the user's own voice, short and purpose first
- A step-by-step approved send with attachments, a final recipient-header check and real group @mentions
- A self-chat check on reviews, a visual check of screenshots before reporting and sweep checkpoints so old messages aren't re-reviewed
- Failure modes: QR relink, "Use Here", syncing banners and stuck sends

When you launch a browser session against WhatsApp, include sections 1 to 4 and 8 of the skill plus the human-paced dispatch rules in the brief.
