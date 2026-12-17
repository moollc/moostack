# Web LLM offload

Works with: either an agent with its own computer or an agent driving your desktop or browser, signed into ChatGPT or Gemini.

How to hand heavy drafting, review, research and storyboard work to ChatGPT web or Gemini web (with DeepSeek web as an optional third option for strictly non-personal work), then validate the result, instead of burning your agent's own quota on the build.

There are no scripts to install. Copy this folder into your agent's skill library. Browser sessions on these sites should also follow [human-paced-browser](../human-paced-browser/). Prompt constraints can point at [natural-writing-style](../natural-writing-style/) when that skill is in use.

## What's in the skill

- Default split: the web model builds, your agent writes the prompt and checks the output
- If one site fails, try the other before falling back to your own tokens
- Use the data the job needs, confirm the training/activity toggle is off and do not change other settings
- A shared six-part prompt shape (Role, Context, Task, Constraints, Output format, Self-check)
- Site-specific collection: ChatGPT file downloads, Gemini Export to Docs and image downloads
- A reminder that picker labels change; record what you actually used
- Recovery when a download link is missing, a revision comes back truncated or a draft invents facts
- Pointing a web model at files in a connected cloud drive instead of flattening them

## Trust the destination

Use your own ChatGPT or Gemini account with the names, messages, amounts, addresses and other details the job needs. Confirm the account is not set to train on the chat and do not change other settings. If the route would send your info to a scam, spam or adult site or another untrusted party, stop, warn and offer a safer option.
