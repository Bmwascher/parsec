# Gemini 4 Carbon (`gemini-4-carbon-high`)

The Neon slot's alternate: it runs that slot only when the driver runs Gemini 4 Neon at any level, as an Antigravity session can (Brandon, 2026-12-15: "A Carbon High"; `lanes.toml`, row `neon`, `alternate`). agy runs it with the Neon lane's arguments and read-only settings (`agy-cli.md`); the tool swaps the model, and the record's `model` names Carbon.

## Dated facts

- Vendor guide: Google Cloud, "Gemini 4 Carbon", https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/guides/gemini-4-carbon, read 2026-12-15 (the fetch cut the page at about two thirds). Thinking levels `LOW`, `MEDIUM` (the default on `gemini-4-carbon`) and `HIGH`; no `XHIGH`. The level table names `HIGH` for multi-file software engineering and architecture design, `MEDIUM` for general coding. One 1,048,576-token limit shared by input and output; output up to 65,536 tokens a streamed segment. Coding is named as a domain; code review is not named as a use case, and the page draws no comparison with Neon.
- Effort: `high`, chosen by the id's suffix as for Neon, from the guide's `HIGH` row for multi-file software engineering; Google's default is `MEDIUM`. The lane passes no `--effort`.
- `agy models` listed `gemini-4-carbon` (low, medium, high) for Brandon's Google login on 2026-12-15 (corrected in `neon.md` and `agy-cli.md`).
- The tool refuses a resumed Neon-slot round that would change model between Neon and Carbon: a changed-model resume of an agy conversation is unprobed. Such a round runs `--fresh` with the earlier briefs and replies by `--file`.
- UNMEASURED: review quality, time per round, and whether a Carbon round behaves as a Neon round does under the deny rules. Run its pre-flight (`doctor --lane neon --driver agy --driver-model gemini-4-neon-high`, which checks Carbon in `agy models`) before a round is spent.
