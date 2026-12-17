---
name: panel
description: Use when Brandon asks for a panel (several lanes answer one question blind) or a poll (one Fable second opinion in chat); `/panel` works too. Never triggered on the plugin's own initiative.
---

# panel

Rules that cut across the flow are in `${CLAUDE_PLUGIN_ROOT}/templates/driver-rules.md` (outside Claude Code: the plugin folder that holds this file's `skills/` or `commands/` folder, never found by a search); read it first. The rounds run as in `debate`, "Running a round", with `--kind panel`.

- **At least one cross-vendor lane** (Sol, Astra by name, Muse, or Kimi or Neon by name); never an all-Claude panel. Most panels are two lanes.
- **Hub and spoke**: lanes never talk to each other or learn who raised a point.
- **The brief** follows `templates/brief-panel.md`. One brief file serves every lane, each lane its own named background task.
- **The host checks each claim** against the repo before relaying it and marks what it could not check UNVERIFIED. A point raised by more than one lane is the strongest signal, counted once and marked convergent. A split between lanes is a signal to read the file, never a tie the host breaks by preference.
- **One round.** A follow-up to a lane that already answered is the next round with that lane alone, so it keeps its context. A second, unrelated panel in the same feature takes each lane's next number and `--fresh`. `round close --feature <folder> --kind panel` runs after the host has reported.
- **The host reports** the lanes side by side, names any new option, and says plainly whether its own recommendation changed. Brandon may ask for a blind panel; the host then leaves its recommendation out.
- **Where it lives.** In the open feature folder, or, about no feature, under `<docs-root>\panels\<MM-DD>-<topic>\`, which the tool makes. Panel round folders are not committed while the panel is open (`setup`, "Tracked docs root").
- **A lost lane** stops and asks Brandon, never quietly a smaller panel.
- **Poll.** "Poll Fable" from an Opus session is not a round: dispatch `reviewer-fable` (`Fable Poll`) with the same kind of brief (a file in the open feature folder's `briefs\`; with none open, in `briefs\` of a `panels\<MM-DD>-<topic>\` folder the session makes, never a loose file under `panels\`; Brandon, 2026-10-22: ten loose files beside the panel folders) and no report path, and post its answer in chat. A same-vendor second opinion, never a gate, recorded only when Brandon asks.

## Outside Claude Code

Under Codex or Antigravity, driver rule 8 first, then:

- A seat lane of a panel is `python "${CLAUDE_PLUGIN_ROOT}/tools/parsec.py" round run --lane opus|fable --kind panel`, each lane its own long-running command.
- A poll is a one-lane panel round, `python "${CLAUDE_PLUGIN_ROOT}/tools/parsec.py" round run --lane fable --kind panel`, with the poll's brief, in the folder the poll would use. Post its block, then give Brandon Fable's answer from the round's `reply.md` in chat: the block holds the verdict and counts, not the answer. `python "${CLAUDE_PLUGIN_ROOT}/tools/parsec.py" round close --feature <folder> --kind panel` follows the answer.
- Every file the question cites that the package does not already hold (a reply, `spec.md`, `notes.md`, or a file outside the feature folder: the tool packs only a feature-folder file named in backticks, and never those three) goes in with `--file`, and the brief names each by its package path, `.parsec/evidence/<k>-<name>`, as the seat reads only its package and the review worktree.
- A new poll or adjudication runs `--fresh`. A follow-up, to a poll or to a Fable panel lane, resumes only when the round it follows up is the folder's newest Fable panel round; otherwise it runs `--fresh` with that round's brief, reply and evidence passed by `--file`, the brief naming their new package paths (`debate`, "Running a round").
- Polls, adjudications and Fable panel lanes in one folder all count as Fable's panel rounds, so the tool's warning past round 5 can come from unrelated questions: the pause after 5 rounds counts only one question's rounds (a panel or a poll and its follow-ups).
