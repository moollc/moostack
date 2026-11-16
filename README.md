# moostack

Public, general-purpose skill bundles for coding and personal agents. Each bundle is a folder you can copy into Cursor, Claude Code or another agent that loads `SKILL.md` files. The skills are machine-agnostic: no host-specific paths, no private names and no account details.

These started as working habits from production use and were rewritten so they travel. They are not a hosted product and they are not tied to one model vendor.

## Bundles

| Bundle | What it is |
|---|---|
| [jamaican-transcription](jamaican-transcription/) | Multi-pass (and one-pass) faster-whisper transcription for Jamaican English and Patois, with speaker diarization |
| [human-paced-browser](human-paced-browser/) | Browse, shop and fill web apps like a calm person rather than a scraper |
| [whatsapp-web-safety](whatsapp-web-safety/) | Careful personal use of WhatsApp Web: pacing, sender attribution, voice notes and draft approval |
| [low-burn-agent-workflow](low-burn-agent-workflow/) | Spend the least quota that still gets the result and pick the fastest honest path first |
| [web-llm-offload](web-llm-offload/) | Hand heavy drafting and review to ChatGPT web or Gemini web, then validate the output |
| [natural-writing-style](natural-writing-style/) | Concise human voice for emails, messages and proposals, without AI punctuation tells |

## Install a skill into your agent

Each bundle is a folder with a `SKILL.md` (YAML frontmatter `name` and `description`, then the workflow). Some also have a `README.md` and a `scripts/` directory.

**Cursor:** copy the bundle folder into `.cursor/skills/` in a project, or into `~/.cursor/skills/` to use it everywhere.

**Claude Code:** copy the bundle folder into `.claude/skills/` in a project, or into `~/.claude/skills/`.

**Other agents:** point the agent's skill path at the folder, or paste `SKILL.md` into whatever skill library it uses. The frontmatter is the usual `name` + `description` form.

For [jamaican-transcription](jamaican-transcription/), also run `./install.sh` once (Python 3.10+ and ffmpeg). That creates its own venv and does not touch other Python environments. See that bundle's README for environment variables and CLI examples.

The other bundles have no install step.

## Layout

```
moostack/
  README.md
  LICENSE
  jamaican-transcription/
  human-paced-browser/
  whatsapp-web-safety/
  low-burn-agent-workflow/
  web-llm-offload/
  natural-writing-style/
```

## License

MIT. Copyright moollc. See [LICENSE](LICENSE).
