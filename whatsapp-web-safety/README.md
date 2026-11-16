# WhatsApp Web safety

A protocol for agents that read or send WhatsApp through the official `https://web.whatsapp.com/` interface, on the user's own account. It is for careful, rate-limited personal use: fewer sender mix-ups, fewer skipped voice notes, fewer stale "latest" reports, no accidental Enter sends and no second-tab lockouts.

There are no scripts to install. Copy this folder into your agent's skill library and treat it as required before any WhatsApp task. Always pair it with [human-paced-browser](../human-paced-browser/). For Jamaican English or Patois voice notes, also use [jamaican-transcription](../jamaican-transcription/).

This is not a guide to bulk outreach, unsolicited messaging or disguising automation. Use the official UI only and stay within ordinary personal pacing.

## Why a Web session needs care

A linked WhatsApp Web session often runs from a desktop, office or cloud IP, which is not the same as using the phone. Work slowly. Batching new contacts, bursting identical drafts or rapid-clicking Send on several pre-staged drafts is unlike ordinary personal use and can interrupt the linked session.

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

When you launch a browser session against WhatsApp, include sections 1 to 4 of the skill plus the human-paced dispatch rules in the brief.
