# moostack

**Sort your life out with the least amount of effort.**

Public, general-purpose skill bundles for coding and personal agents. Each bundle is a folder you can copy into Cursor, Claude Code or another agent that loads `SKILL.md` files. The published skill files are machine-agnostic: they contain no host-specific paths, private names or account details.

These started as working habits from production use and were rewritten so they travel. They are not a hosted product and they are not tied to one model vendor.

## Bundles

| Bundle | What it is |
|---|---|
| [jamaican-transcription](jamaican-transcription/) | Multi-pass (and one-pass) faster-whisper transcription for Jamaican English and Patois, with speaker diarization |
| [human-paced-browser](human-paced-browser/) | Browse, shop and fill web apps like a calm person rather than a scraper |
| [whatsapp-web-safety](whatsapp-web-safety/) | Everyday WhatsApp Web work with human pacing, sender attribution, voice notes and draft approval |
| [low-burn-agent-workflow](low-burn-agent-workflow/) | Spend the least quota that still gets the result and pick the fastest honest path first |
| [web-llm-offload](web-llm-offload/) | Hand heavy drafting and review to ChatGPT web or Gemini web, then validate the output |
| [natural-writing-style](natural-writing-style/) | Concise human voice for emails, messages and proposals, without AI punctuation tells |

## Install

Copy a bundle folder into your agent's skill library:

- **Cursor:** `.cursor/skills/` in a project, or `~/.cursor/skills/` to use it everywhere
- **Claude Code:** `.claude/skills/` in a project, or `~/.claude/skills/`
- **Other agents:** point the skill path at the folder, or paste `SKILL.md` into the agent's skill library

Each `SKILL.md` starts with the usual `name` and `description` frontmatter.

For [jamaican-transcription](jamaican-transcription/), also run `./install.sh` once (Python 3.12+ and ffmpeg). That creates its own venv and does not touch other Python environments. See that bundle's README for environment variables and CLI examples.

The other bundles have no install step.

## License

MIT. Copyright moollc. See [LICENSE](LICENSE).
