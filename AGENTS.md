# Motion-Bulbulation

Motion-Bulbulation analyzes human movement during exercise using computer vision. It compares a person’s movement with a reference recording of the same exercise to identify where in the movement a change may be needed. It uses a biomechanical model to check proposed adjustments against joint movement limits, then shows what to change and explains why.

## Markdown Language

Write Markdown files outside `docs/` in English, including `AGENTS.md` and agent instructions.

## Communication

Keep messages concise and focused on the task. Lead with the answer or result and include only details the reader needs.

Never use the em dash (U+2014) in messages or written content. This rule has no exceptions.

## Master's Thesis

The project includes a planned master's thesis in English, typeset in LaTeX.

## Project Documentation

Keep project documentation in parallel trees under `docs/en/` and `docs/pl/` with matching relative paths. AI agents work from the English tree, and the author works from the Polish tree. When either version changes, update its counterpart as part of the same change, including changes the author makes in Polish.

## AI Logs

- Use the heading format `[YYYY-MM-DD HH:MM] Short title` in both logs. Keep entries chronological and use one concise English sentence per bullet.
- Record key facts or findings shared with the user in [the information log](.ai/information-log.md) and significant project changes in [the work log](.ai/work-log.md). Omit commit hashes, version labels, and routine upkeep.

## Repository Boundaries

The `papers/` directory is reserved for the author. Do not enter it, read its contents, or modify anything in it. Exclude it from searches and automated checks.

## AI-DLC Workflow

When the user requests work in AI-DLC mode, use the `$aidlc` skill as the entry point. The project configuration is in `aidlc.settings.json`.
