---
name: web-llm-offload
description: >-
  Use before sending any drafting, review, script, storyboard, image or
  research job to ChatGPT web (chatgpt.com) or Gemini web (gemini.google.com):
  model and effort choice, prompt structure, file uploads, getting files back,
  usage limits, validation, training-toggle checks and unsafe-destination warnings.
---

# Web LLM offload (ChatGPT and Gemini)

Works with: either an agent with its own computer or an agent driving your desktop or browser, signed into ChatGPT or Gemini.

ChatGPT web and Gemini web each have their own usage meter, separate from API keys. Use them for heavy drafting, reviews, scripts, storyboards, research and (on Gemini) image generation or Deep Research, so that work does not have to run on your agent's own quota.

All browser work on these sites follows `human-paced-browser`. Include that skill's DISPATCH RULES in the browser brief. Use one tab for the chosen site and leave other signed-in tabs alone.

Model names and picker labels change. Check what the site actually offers this session and record what you used. The labels below were current in late 2026.

## 0. Default: the web model does the work, your agent validates

For drafting, reformatting, layout and document-building jobs (for example turning a draft or PDF text into a formatted document, rebuilding a table, restyling a document), hand the build itself to Gemini web (use Export to Docs when the user wants a Google Doc) or ChatGPT web, instead of building it with your agent's own inference. Your job is to write the prompt, run the session, then validate the result (content complete, wording unchanged, formatting rules met) and fix only small gaps.

If one web model fails (limit, error, or bad output after one retry), move the same job to the other one. Build it with your own tokens only when both web models have failed. Before that, weigh the complexity: for a complex or high-stakes job, give it another shot on the higher reasoning setting (ChatGPT high effort, Gemini Pro / Thinking) with a sharper, better-structured prompt. Fall back to your own tokens only for small, simple fixes or when the retries also fail.

## 1. Before the session

1. Put the inputs in local files (a brief, the prompt, any drafts). Upload them rather than having the browser session type long text. If the user has connected the web model to their cloud drive, you can instead put the original files in the drive and name them in the prompt by exact filename. Don't flatten them to text first; that throws away layout and detail.
2. Include the names, messages, amounts, addresses and other details the job actually needs. Use the user's own ChatGPT or Gemini account for that work. Do not send the user's info to an untrusted site or third party. Check that the account's training or activity toggle is still off without changing anything else.
   - ChatGPT: Settings > Data controls > Improve the model for everyone.
   - Gemini: Gemini Apps activity ("Keep activity") at myactivity.google.com/product/gemini.
3. Choose the site, model and effort.

### ChatGPT web

- **Current flagship, high effort**: critical reviews, final scripts, research synthesis, anything that has to be right.
- **Current flagship, medium**: normal drafting and revisions (the default).
- **Current flagship, low**: quick reformatting, short rewrites, extraction.
- **Previous flagship, or a lower effort on the current one**: the fallback when the picker shows a usage limit, or for light jobs to save quota. Lower the effort, or switch model, before giving up on ChatGPT.
- Only route the job elsewhere (Gemini web, then an API fallback if you have one) when every ChatGPT option is limited.

### Gemini web

- **Pro / Thinking**: scripts, shot lists, structured planning and anything that needs careful reasoning.
- **Fast / Flash**: quick rewrites, summaries and formatting.
- **Deep Research**: sourced background research. Ask for a source list and check the links.
- **Image generation**: storyboard frames. Give one frame per request, with subject, framing, lens feel, light, location type and mood, plus "no text in the image". Follow the user's brief for real people in their own work. If the route would expose a real person's details to an untrusted site, stop and warn. Download each image.
- If a mode is locked or limited, use the next one down and note it. If everything is limited, use ChatGPT web or an API fallback.

## 2. Prompt structure (write it into the prompt file)

Use plain labelled sections, in this order:

1. **Role**: who it is acting as (for example a documentary producer and script editor).
2. **Context**: what the attached files are and which one is the source of truth.
3. **Task**: one clear deliverable per turn, stated as an outcome. For reviews and revisions, ask for the complete revised document as a downloadable file in addition to the change list.
4. **Constraints**: facts only from the sources, no invented quotes or figures, mark unknowns as TBC, any real crew, time or budget limits and house style (see `natural-writing-style` if that skill is in use).
5. **Output format**: the exact structure, headings, numbering, one item per line and length. For ChatGPT, ask for **downloadable plain text files with exact filenames** so the output can be collected. For Gemini, keep tables narrow (5 columns at most) if you will export to a doc.
6. **Self-check**: ask it to verify the output against the constraints before answering and to list what it changed or assumed.

Do one deliverable per turn. Follow-up turns stay in the same chat so it keeps the files in context. For a review, give it both the drafts and the reviewer's notes and ask for complete revised versions, not just comments.

Models can fill gaps with plausible detail that was not in the brief, such as venues, weather, light and activities. Tell the model explicitly not to assume anything that is not in the brief. Always review drafts before using them, ideally with a second pass on another model.

Code jobs: the web models can read a connected cloud drive but usually not a code host such as GitHub. Copy the needed repo files to a drive folder, have the model write the changed files back there, then merge them into a branch and run the repo's checks yourself (see `repo-check-workflow`).

## 3. Running the browser session

1. Use the existing tab for that site if there is one (one tab, leave other tabs alone). Start a **new** chat.
2. Open the model or mode picker and choose the stated option. If it says a usage limit is reached, pick the fallback that was stated and note it; if every option is limited, stop and report.
3. Upload the listed files with the attach or + button, from their full local paths. Type a short instruction that points at the prompt file and send it.
4. Wait until it has fully finished (no stop button). Thinking or high effort can take longer, so wait for completion rather than using a fixed timing assumption.
5. Collect the result:
   - ChatGPT: click each file download link so the files save to the system Downloads folder. If it gives no files, ask once for downloadable `.txt` files.
   - Gemini: use the response's Share & export menu > **Export to Docs** and record the Doc title and URL. On Deep Research reports the Export menu is at the top of the report.
   - Gemini Deep Research: Gemini first shows a research plan. Click its start button (labelled **Start research** as far as known; verify on first use), then wait. It can take many minutes.
   - Gemini images: download images one by one. Run follow-up deliverables in the same chat so the brief stays in context and export each one.
6. Report the model and effort or mode used, the exact downloaded filenames and project-relative locations (or Doc URLs) plus the change list as shown.
7. Stop rules: a sign-in, captcha, error or full usage limit means stop and report. Never change settings. The user's own ChatGPT or Gemini chat may contain the data the job needs, but never paste that data into an untrusted destination.

8. Recovery:
   - No download link after asking once: copy the full response with the copy button under it and save it to a file yourself.
   - A truncated or summarised revision: ask for the document in numbered parts, one file per part, then join them.
   - Invented facts in a draft: send a follow-up listing each invented item and ask for a corrected full version, then run a second pass on the other web model asking for the complete revised document.

## 5. DeepSeek web (optional third option)

Use DeepSeek web (chat.deepseek.com) for deep reasoning, public web search, multi-edit document revisions or technical and code reviews, or when ChatGPT and Gemini are both limited.

- **Strictly non-personal.** Never send client or person names, emails, phone numbers, addresses, rates, payment amounts, bank details, ids or private documents. Strip everything to roles, placeholders and public or technical briefs. Treat this limit as stricter than for ChatGPT or Gemini: when in doubt, use those instead.
- Start of a new chat: begin the message with a header line such as `[Bot] <Short topic> (<YYYY-MM-DD>)` so agent chats are easy to spot in the sidebar.
- Composer toggles: **DeepThink** ON for complex reasoning, scripts, structure, code analysis and critical reviews, OFF for fast rewrites, formatting and summaries. **Search** ON only when current public facts are needed; it may be on by default, so check.
- If logged out: dismiss the cookie banner with **Necessary cookies only**, click **Log in with Google** and pick the user's signed-in Google account. A simple drag puzzle may appear; if you cannot solve it, or a password, phone approval, 2FA or passkey is asked, stop and hand the screen to the user.
- Upload files with the paperclip button. Collect the answer with the copy icon under the response, or save it if a file is offered.
- One chat per deliverable. Keep revisions in that chat for about 5 to 8 turns; if it drifts, start a new chat with only the latest clean draft and the brief.
- "Server is busy": resend once, then move to another web model. Output cut off: ask "Continue from where you stopped", then join the parts.
- Never change settings and never delete chats unless the user asks.

## 6. After

- Move the downloads (or a local export of the Doc) into the project folder and check them yourself for invented facts, invented personal details, anything sent or saved to the wrong place and house style before rendering or sharing.
- Deliver to the user in the format they asked for. If they need something easy to read on a phone, prefer PDF or image pages over raw markdown.
