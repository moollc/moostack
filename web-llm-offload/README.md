# Web LLM offload

How to hand heavy drafting, review, research and storyboard work to ChatGPT web or Gemini web, then validate the result, instead of burning your agent's own quota on the build.

There are no scripts to install. Copy this folder into your agent's skill library. Browser sessions on these sites should also follow [human-paced-browser](../human-paced-browser/). Prompt constraints can point at [natural-writing-style](../natural-writing-style/) when that skill is in use.

## What's in the skill

- Default split: the web model builds, your agent writes the prompt and checks the output
- If one site fails, try the other before falling back to your own tokens
- Privacy first: strip personal data, leave training/activity toggles alone
- A shared six-part prompt shape (Role, Context, Task, Constraints, Output format, Self-check)
- Site-specific collection: ChatGPT file downloads, Gemini Export to Docs and image downloads
- A reminder that picker labels change; record what you actually used

## Privacy

Do not upload phone numbers, emails, addresses, payment amounts, rates, bank details or private names. Use roles. Confirm the account is not set to train on the chat, and do not change other settings.
