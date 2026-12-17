# The models set

One file per CLI and per model, holding only what a driver acts on, each fact dated or marked UNMEASURED. CLI facts the tool enforces (the flags before `resume`, the disable flags, the cleared variable, never `--last`) are NOT here: each lives as a dated comment beside the argument list in `tools/parsec.py` and in a test.

## Seats

| Seat | Read | Where the id and effort live |
|---|---|---|
| `author` | `opus.md` | `agents/author.md` (outside Claude Code the tool runs it on `claude -p`) |
| `reviewer-opus` (outside Claude Code the tool runs it on `claude -p`) | `opus.md` | `agents/reviewer-opus.md` |
| `reviewer-fable` (outside Claude Code the tool runs it on `claude -p`) | `fable.md` | `agents/reviewer-fable.md` |
| Sol lane (second in each gate's chain, last when `codex_lane` names Astra; the default) | `codex-cli.md`, `sol.md` | `lanes.toml`, row `sol` |
| Astra lane (last in each gate's chain, second when `codex_lane` names it) | `codex-cli.md`, `astra.md` | `lanes.toml`, row `astra` |
| Muse lane (backup) | `muse-cli.md`, `muse-wonder-full.md` | `lanes.toml`, row `muse` |
| Kimi lane (by name) | `kimi-cli.md`, `kimi-k3.1-pro.md` | `lanes.toml`, row `kimi`; effort in the lane home |
| Neon lane (first in each gate's chain) | `agy-cli.md`, `neon.md` | `lanes.toml`, row `neon` |
| Carbon (the Neon slot's alternate, when the driver runs Neon) | `agy-cli.md`, `carbon.md` | `lanes.toml`, row `neon`, `alternate` |
| Driver (Claude Code, Codex or Antigravity, which the tool names from its environment) | `opus.md` on Opus | the session's own model, not pinned by the plugin; a CLI lane on it runs its row's alternate, or its slot is skipped |

## Seat-invariant rules

- Ground every claim in what was run: a command, a file, a line. A claim without that is struck from a brief and from a report.
- State what is out of scope, in the brief and in the reply.
- A fresh context reviews better than self-critique (a design choice, UNMEASURED): so both Fable looks are fresh agents.
- The brief shape is `templates/brief.md`; nothing here restates it.

## Citations

Every note cites a heading or a date, never `path:line`: six such citations went stale in the old notes (old item 69, 2026-09-21).

## Swapping a model

1. Effort names do not mean the same amount of thinking across models: every swap re-decides the seat's effort from that model's own guide, and records the starting point here.
2. Pin the full id in the agent file or `lanes.toml`; what an alias resolves to was never measured.
3. Run the pre-flight on the new lane before a round is spent.
4. Add the model's file here, with its guide's URL and fetch date, and what is unmeasured.
5. Re-measure the effort claims that the old model's file carried; a claim does not transfer.
