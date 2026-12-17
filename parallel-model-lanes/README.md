# Parallel model lanes

Works with: any setup that can run more than one coding agent or CLI.

Rules for running batch and repo work across model providers without wasting cache or quota: one job per provider, at most two lanes, the right model for each pass and no batch ever messaging a person.

There are no scripts to install. Copy this folder into your agent's skill library.

## What's in the skill

- Why one job per provider keeps prompt caching cheap
- A quota check before any batch
- Which kind of model suits first passes, iterations and final review
- Draft-only rule for anything a batch would send to a person
