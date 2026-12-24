# Spec limit check

Works with: any coding agent with Python 3.9 or newer.

Catches limits that an agent slipped into a build spec before another agent builds them. Think of one country's time zone for every user, one account only or a cap nobody asked for.

Copy this folder into your agent's skill library. There is nothing to install.

## What's in the skill

- `limit_check.py`, a word check with no dependencies: `python3 limit_check.py my-spec.md`
- Steps to sort each limit: the owner asked for it, a platform requires it or an agent added it
- An optional Claude Code hook that shows the findings whenever an agent reads or writes a spec

## What it can't do

The script knows words, not meaning. It flags some harmless lines and misses limits that are worded in a way it doesn't know, so an agent still has to read the spec. It never decides and never blocks.
