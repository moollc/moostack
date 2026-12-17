# Free model offload

Works with: any agent that can call an HTTP API. Examples use OpenRouter.

Send drafting, summarizing and extraction to free models without leaking personal data: a live check of which free models exist today and which providers train on prompts, then a fallback order, rate limits and a review of every output.

There are no scripts to install. Copy this folder into your agent's skill library. You need your own router API key, kept out of chat and out of the repo.

## What's in the skill

- A live free-model and privacy check before every batch
- A personal-data list (no training) and a public-only list
- Key handling: never printed, never asked for in chat
- Fallback on rate limits, empty-output handling and model logging
- Human review of every output; no automatic sends
