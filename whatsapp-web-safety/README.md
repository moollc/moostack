# WhatsApp Web safety

A protocol for agents that read or send WhatsApp through `https://web.whatsapp.com/`. It is written to reduce anti-spam bans, sender mix-ups, skipped voice notes, stale "latest" reports, accidental Enter sends and tab lockouts.

There are no scripts to install. Copy this folder into your agent's skill library and treat it as required before any WhatsApp task. Always pair it with [human-paced-browser](../human-paced-browser/). For Jamaican English or Patois voice notes, also use [jamaican-transcription](../jamaican-transcription/).

## Why Web is riskier than the phone

A linked WhatsApp Web session often runs from a cloud or data-centre IP. Meta watches that more closely than a handset on a carrier. Batching new contacts, bursting identical drafts, or even the user rapid-clicking Send on several pre-staged drafts can revoke the session.

## What's in the skill

- How to read ticks (zoom in; never guess from a small screenshot)
- How to attribute senders (bubble side and ticks, not the wording alone)
- Pacing caps for reading, warm sends, cold outreach and contact adds
- A default opening style: no "Hi"; the person's name only on the first message of a day (adapt if the user has a different habit)
- Voice-note download and transcription, never "blob only"
- A freshness check before calling anything "latest"
- Caribbean and international phone-number traps (trunk zeros, NANP vs `+58` / `+234` / `+509`)
- Why not to move a personal number onto the Business App just to dodge bans
- A draft-approval flow so nothing is sent until the user signs off on the exact text

When you launch a browser session against WhatsApp, include sections 1 to 4 of the skill plus the human-paced dispatch rules in the brief.
