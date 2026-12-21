# Claude Opus 5.6 (`claude-opus-5-6`)

The `author` seat (from 2026-09-22) and the `reviewer-opus` seat (the pre-review).

## The guide says, so the plugin does

Opus 5.6 guide (platform.claude.com `/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6`, fetched 2026-12-21): keep the 5.5 prompts; start at effort `medium`, the default, and test, as levels differ from 5.5. The seats stay at `high` until measured. Thinking is always on, and effort controls its depth (`/docs/en/models/opus-5-6/overview`). The Opus 5 guide (2026-09-21): Opus obeys "report only what matters" literally and under-reports, so every brief says "report everything found, graded" (`templates/brief.md`); UNMEASURED on 5.6.

Claude Code 2.1.351 can warn `unrecognized_model` on the id but serves it, to `claude -p` and inline subagents (2026-12-21).

## Measured here, on Opus 5.5 (not on 5.6)

- **Author, 2026-09-22, effort `high`, headless**: spec 402 s (about $3.0 list); task list resumed, 634 s (about $6.6 list). A blind Astra plus Sol 6 panel ranked the pair first on four axes of five against the Fable pair and the real superpowers pair; its first three tasks built green on the Gemini lane.
- **Driver** (2026-09-27): typed fake `<task-notification>` blocks, one a FIX that never ran; trust `record.json`.

## Unmeasured

- Either seat on 5.6, at `high` or `medium`; the id on an older Claude Code.
- Effort per task: one effort per seat, by design.
