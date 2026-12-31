---
name: free-model-offload
description: >-
  Use when offloading drafting, summarizing, coding or media extraction to
  free models on a model router such as OpenRouter: the live free-model
  check, which providers may see personal data, rate limits, the fallback
  order, key handling and reviewing every output yourself.
---

# Free model offload

Works with: any agent that can call an HTTP API (examples use OpenRouter).

Free models are good for drafts, summaries, extraction and quick code. They change often and some providers train on prompts, so the privacy check is the core of this skill.

## Rules

- If the key, runner or models fail, stop and tell the user. Ask before doing the work with your own paid usage. Never fall back silently.
- Never print, log or paste a key. Keys live in the user's secret store or an env file the user filled in themselves. Never ask for a key in chat.
- Personal data (chats, photos, voice note text, client or financial details) only goes to providers that do not train on prompts, after a live check.
- Bank details, invoice figures and similar money data never go to a free model at all.
- Review every free-model output yourself before using it. Free models draft; you check facts, links and rules.
- Never send model output to a person (email, chat) without the user's approval of that exact message.

## Setup: live free-model check (before every batch)

Free model ids, prices and provider policies come and go. Never trust an old list.

1. List models: `GET https://openrouter.ai/api/v1/models`. Keep ids ending in `:free` only if prompt and completion pricing are both 0.
2. For each candidate, read its endpoints: `GET https://openrouter.ai/api/v1/models/{author}/{slug}/endpoints`.
3. Read each provider's data policy (training, retention days, whether prompts are kept). OpenRouter documents this at https://openrouter.ai/docs/guides/privacy/provider-logging.
4. Build today's two lists: a **personal-data list** (free, provider does not train) and a **public-only list** (free, may train; only for public, synthetic or non-personal text).
5. Save both lists with today's date and use only today's lists.

Requests that carry personal data set the router's "deny data collection" option (OpenRouter: `provider: {data_collection: "deny"}`) so they never route to a provider that trains. Only turn that off for public or synthetic text.

### Example lists from the 13 Nov 2026 check (rebuild yours live)

- **Personal-data cascade, in order:** `google/gemma-4-31b-it:free`, `google/gemma-4-26b-a4b-it:free`, `cohere/north-mini-code:free`, `recursive/flint-v1.0:free`.
- **Retention seen that day:** Google AI Studio kept prompts about 55 days, Cohere about 30 days, Recursive retained prompts. None trained on them, which is why they qualified, but say so to the user if retention matters.
- **Blocked for personal data:** the `nvidia/*`, `liquid/*`, `thinkingmachines/*`, `deepseek/*`, `baidu/*` and `dots*` families (free endpoints trained on prompts or had no clear policy).
- **Public-only list:** `nvidia/nemotron-3-ultra-550b-a55b:free`, `nvidia/nemotron-3.5-lightning`, `nvidia/nemotron-3.5-super-vl`. Run them only with training allowed and no fallback (for example `--allow-training --no-fallback`) and only on public or synthetic text.
- **Others to try:** `inclusionai/ling-3.2-flash:free` and `particle-ai/particle-1:free`. Try them on public text before trusting them.
- Don't set `zdr: true` by default. Zero data retention filters out most free endpoints, so the cascade empties. Use the deny-data-collection option instead and pick providers by retention when it matters.

## Keys

- Use a normal completion key for completions. A management-only key cannot run completions (OpenRouter returns 401 "User not found").
- On a new key, check `GET https://openrouter.ai/api/v1/key` and confirm it is not a management key.
- Redact key strings and account ids in any log.

## Limits and fallback

- Respect the router's free-tier limits (requests per minute and per day) with one shared counter for every process.
- On HTTP 429, 502 or 503 from a model, try the next model on the same list instead of waiting. Only after every model on the list is limited, wait a few minutes (or longer if `Retry-After` says so) and start again. Give up after a few full cycles and tell the user.
- A 429 on a shared free pool is normal and does not mean the key is bad.
- Empty content is a soft failure: raise the max token budget once, then try the next model. Reasoning models often return nothing on a small budget; start long documents at 16000 tokens or more.
- Log which model answered each job beside the output.

## A runner design that works

Wrap the router in one small runner script instead of calling it ad hoc:

- A file-lock rate limiter shared by every process: 20 requests a minute and 1000 a day (the free-tier limits seen Nov 2026; recheck).
- Exit code 75 (temporary failure) when every model on the list is limited, so callers can retry later.
- Settings by environment variable, for example `ORUN_FALLBACK_MODELS` (comma list, in order), `ORUN_NO_FALLBACK=1`, `ORUN_RATE_WAIT_SECONDS=300`, `ORUN_RATE_WAIT_MAX_SECONDS=900`, `ORUN_MAX_ATTEMPTS=3`.
- A `.meta.json` beside each output with the model that answered, the attempt count and the time.
- Optionally a local proxy (for example `orproxy`) so a coding CLI (for example `ocodex`) can point at the router like an OpenAI endpoint.

## One-shot jobs

1. Write each job as a self-contained prompt file: the rules, the source text and the exact output format.
2. Run it against the first model on the right list for the data it holds.
3. Review the output and fix it before use.

## Example: chat media pipeline

A pattern for summarizing media exported from a chat app (voice notes, photos, video) with free models:

- One dated folder per chat, for example `<chat>/<YYYY-MM-DD>/`.
- Each folder gets a `SUMMARY.md` with `GIST:` and `ACTIONS:` lines; a top-level `INDEX.md` lists every folder.
- Marker files track state: `.extract-pending`, `.summary-pending`, `.extract-failed`, `.transcribe-failed`. Retry only what is marked.
- Transcribe videos up to about 100 MB; skip larger ones and note them.
- Chat media is personal data, so it goes only to the personal-data list.
- Free models never drive the chat app itself (for example WhatsApp Web). A person or your own careful browser session does that; see `whatsapp-web-safety`.

## Verification

- Today's lists exist and were built today.
- Each output records the model that answered; personal-data jobs show only models from the personal-data list.
- You read and corrected every output before using it.

## Failure modes and fixes

| Symptom | Fix |
|---|---|
| 401 "User not found" | A management key was used for completions; use the completion key. |
| 429 on every model | Shared free pools are busy; retry later or tell the user. |
| Empty content | Raise max tokens once, then the next model. |
| Key or runner missing | Tell the user and ask; never ask for the key in chat. |

## After

Say in your reply which model drafted the work and that you reviewed it.
