# moostack

**Sort your life out with the least amount of effort.**

Website: [moostack.moo.llc](https://moostack.moo.llc)

Public, general-purpose skill bundles for coding and personal agents. Each bundle is a folder you can copy into Cursor, Claude Code or another agent that loads `SKILL.md` files. The published skill files are machine-agnostic: they contain no host-specific paths, private names or account details.

These started as working habits from production use and were rewritten so they travel. They are not a hosted product and they are not tied to one model vendor.

## Use it

Say this to your agent, on any computer or cloud machine:

> **use moostack from my github**

For the agent, these two lines do the whole setup. Running them again updates it.

```
if [ -d ~/.moostack/repo ]; then git -C ~/.moostack/repo pull -q --ff-only; else git clone -q --depth 1 https://github.com/moollc/moostack ~/.moostack/repo; fi
python3 ~/.moostack/repo/install.py
```

In Windows PowerShell:

```
if (Test-Path "$HOME\.moostack\repo") { git -C "$HOME\.moostack\repo" pull -q --ff-only } else { git clone -q --depth 1 https://github.com/moollc/moostack "$HOME\.moostack\repo" }
python "$HOME\.moostack\repo\install.py"
```

- It copies every skill to the agents it finds: Claude Code, Codex, Cursor, Gemini. A skill you made or changed yourself is left alone.
- If the person asking owns this GitHub account, add `--mine`. That also checks every `git push` on the machine against the owner's rules
  before it leaves. On a cloud machine it sets the owner as the commit author too. Anyone else gets only the skills.
- It needs git and Python 3.9 or newer. New sessions load the skills by themselves. In the current one, open the `SKILL.md` that fits the task.

## Bundles

| Bundle | What it is |
|---|---|
| [jamaican-transcription](jamaican-transcription/) | Multi-pass (and one-pass) faster-whisper transcription for Jamaican English and Patois, with speaker diarization |
| [human-paced-browser](human-paced-browser/) | Browse, shop and fill web apps like a calm person rather than a scraper |
| [whatsapp-web-safety](whatsapp-web-safety/) | Everyday WhatsApp Web work with human pacing, sender attribution, voice notes and draft approval |
| [low-burn-agent-workflow](low-burn-agent-workflow/) | Spend the least quota that still gets the result and pick the fastest honest path first |
| [web-llm-offload](web-llm-offload/) | Hand heavy drafting and review to ChatGPT web or Gemini web, then validate the output |
| [natural-writing-style](natural-writing-style/) | Concise human voice for emails, messages and proposals, without AI punctuation tells |
| [skill-quality-standard](skill-quality-standard/) | The bar every saved skill must meet so another model can run it cold |
| [daily-process-improvement](daily-process-improvement/) | Turn verified friction into the smallest lasting fix, once a day |
| [spec-limit-check](spec-limit-check/) | Catch limits an agent slipped into a build spec before anyone builds them |
| [repo-check-workflow](repo-check-workflow/) | Fix bugs safely: one tree, one check command, a regression test per bug |
| [repo-commit-style](repo-commit-style/) | Lowercase outcome-style commits, plain comments and clean user-facing repos |
| [parallel-model-lanes](parallel-model-lanes/) | Run batch work across providers: one job per provider, right model per pass |
| [free-model-offload](free-model-offload/) | Send drafts to free models without leaking personal data |
| [upward-email-voice](upward-email-voice/) | Write to someone senior: humble message, formal document |
| [event-rundown-alignment](event-rundown-alignment/) | Build and check a run of show against the program, invites and media |
| [live-production-gear-list](live-production-gear-list/) | Gear lists per supplier for livestreams, plus the venue internet check |
| [cinematic-storyboard-frames](cinematic-storyboard-frames/) | Believable storyboard frames, one at a time, with contact sheets |
| [deck-copy-writing](deck-copy-writing/) | Pitch deck copy that matches the proposal, plus a publish check for the link |
| [ui-ux-design-review](ui-ux-design-review/) | Design rules and a screenshot checklist for small apps and graphics |
| [invoice-layout-design](invoice-layout-design/) | Settled layout rules for invoices and money tables |
| [push-guard](push-guard/) | One shared GitHub check that every repo runs on each push: commit rules, AI credit lines, secrets and personal strings |

## Install one by hand

Copy a bundle folder into your agent's skill library:

- **Cursor:** `.cursor/skills/` in a project, or `~/.cursor/skills/` to use it everywhere
- **Claude Code:** `.claude/skills/` in a project, or `~/.claude/skills/`
- **Other agents:** point the skill path at the folder, or paste `SKILL.md` into the agent's skill library

Each `SKILL.md` starts with the usual `name` and `description` frontmatter.

For [jamaican-transcription](jamaican-transcription/), also run `./install.sh` once (Python 3.12+ and ffmpeg). That creates its own venv and does not touch other Python environments. See that bundle's README for environment variables and CLI examples.

The other bundles have no install step of their own.

## License

MIT. Copyright moollc. See [LICENSE](LICENSE).
