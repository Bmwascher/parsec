# Claude Opus 5.6 (`claude-opus-5-6`)

The `author` seat (from 2026-09-22) and the `reviewer-opus` seat (the pre-review).

## The guide says, so the plugin does

Opus 5.6 guide (platform.claude.com `/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6`, fetched 2026-12-22): change a 5.5 prompt only for a behaviour you see; start at effort `medium`, the default, and test. The seats stay at `high` until measured. The Opus 5 guide (2026-09-21): Opus obeys "report only what matters" literally and under-reports, so every brief says "report everything found, graded" (`templates/brief.md`); UNMEASURED on 5.6.

Claude Code 2.1.351 can warn `unrecognized_model` on the id but serves it (2026-12-21).

## Measured here, on Opus 5.6

- **Reviewer** (2026-12-21, `high`): 2 pre-reviews, 10 panel rounds (34 to 198 s), 527 to 2,224 words each; all gave a verdict, so no prompt changed. One panel round left out every `Trigger:` line.

## Measured here, on Opus 5.5 (not on 5.6)

- **Author, 2026-09-22, effort `high`, headless**: spec 402 s (about $3.0 list). A blind Astra plus Sol 6 panel ranked its spec and task list first on four axes of five.
- **Driver** (2026-09-27): typed fake `<task-notification>` blocks, one a FIX that never ran; trust `record.json`.

## Unmeasured

- The author on 5.6; either seat on 5.6 at `medium`; the id on an older Claude Code.
- Effort per task: one effort per seat, by design.
