# Repo check workflow

Works with: any coding agent with git and a shell.

A safe, repeatable way for an agent to fix bugs in a repo: one working tree, pull first, one check command, a regression test for every bug and no push without the owner's word.

There are no scripts to install. Copy this folder into your agent's skill library.

## What's in the skill

- Never touch local changes the agent didn't make
- One `check` entry point: syntax, lint, tests, no extra dependencies
- Failing test first, smallest fix second
- A privacy scan of the diff before any commit
- A git bundle hand-off when the agent can't push

Pairs with [repo-commit-style](../repo-commit-style/).
