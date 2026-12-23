<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.svg">
  <img alt="parsec: brainstorm, build and cross-vendor review for Claude Code" src=".github/assets/banner-light.svg" width="100%">
</picture>

An Opus author writes the spec. Your session builds it, test first.<br>
Models from three different companies check the work at the moments where a mistake gets expensive.

![version](https://img.shields.io/github/v/release/Bmwascher/parsec?label=version&color=4c6ef5&style=flat-square)
![python](https://img.shields.io/badge/python-3.12-3776ab?style=flat-square)
![platform](https://img.shields.io/badge/platform-Windows-0078d4?style=flat-square)
![license](https://img.shields.io/badge/license-MIT-2f9e44?style=flat-square)
[![Checks](https://github.com/Bmwascher/parsec/actions/workflows/checks.yml/badge.svg)](https://github.com/Bmwascher/parsec/actions/workflows/checks.yml)

[What it is](#what-it-is) · [Why](#why-it-exists) · [The flow](#how-a-feature-moves-through-it) · [Who does what](#who-does-what) · [Install](#install) · [Setup](#set-up-a-project) · [Everyday use](#everyday-use) · [Reviews](#how-a-review-works) · [On disk](#what-it-writes-to-disk) · [The tool](#the-tool) · [Safety rails](#safety-rails) · [Contributing](#working-on-parsec-itself)

</div>

---

## What it is

parsec is a [Claude Code](https://claude.com/claude-code) plugin that takes a feature from a rough idea to reviewed, committed code, in three stages:

| Stage | Who | What happens |
|---|---|---|
| ![Brainstorm](https://img.shields.io/badge/1-Brainstorm-4c6ef5?style=flat-square) | Opus author | It interviews you, then writes a spec: what the feature does, why, the design and how it is tested. |
| ![Build](https://img.shields.io/badge/2-Build-2f9e44?style=flat-square) | Your session | Builds from the spec in steps: a failing test first, then the code, the whole suite, then the commit. |
| ![Review](https://img.shields.io/badge/3-Review-7048e8?style=flat-square) | Neon, Sol, Astra, Opus, Fable | Before you commit to something, a model from a *different company* reads the work cold and argues with it until the findings are settled. |

Five skills carry the rules. One Python file, `tools/parsec.py`, does the mechanical work: it packages review rounds, launches the other companies' command-line tools and records every verdict.

> [!NOTE]
> parsec replaces two earlier plugins, superpowers and parallax. It keeps what they did well and drops the rest. The guiding rule of the rebuild: *prefer deleting to simplifying, because a simplified component is still a component.*

---

## Why it exists

A model that reviews its own work tends to agree with itself. A model from another company was trained differently, so it misses different things and catches different things. parsec puts that second opinion exactly where it pays off:

| Checkpoint | Why it pays |
|---|---|
| **Before the build** | A flaw in the plan is still cheap to fix. |
| **After the build** | A flaw in the diff hasn't reached the main branch yet. |

> [!TIP]
> **Every step starts with a failing test.** The session writes the test, sees it fail, writes the code, then runs the whole suite before it commits. A step with nothing worth testing under the project's test policy names its check instead and is logged green with the reason. Before each step it checks that its checkout is clean and on the commit it expects, so another phase's work is never swept into a commit.

---

## How a feature moves through it

Every request is sorted first, and it can only ever get heavier, never lighter.

| Kind | What it is | What happens |
|---|---|---|
| **Spike** | Exploration with nothing to keep | No folder, no spec, no review. You hear what was learned. |
| **Bounded work** | A fix, a rename, a guard: small enough to need no plan | Your "yes" is the go. The session builds and commits it, then runs the review gate. It turns architectural when it changes how a feature works, or after two fixes of one symptom fail the smoke. |
| **Architectural** | Everything else | The full flow below. |

![you decide](https://img.shields.io/badge/you_decide-f08c00?style=flat-square)
![brainstorm](https://img.shields.io/badge/brainstorm-4c6ef5?style=flat-square)
![build](https://img.shields.io/badge/build-2f9e44?style=flat-square)
![review](https://img.shields.io/badge/review-7048e8?style=flat-square)

```mermaid
flowchart TD
    R([Your request]):::you --> C{Sort it}:::you
    C -->|Spike| SP[Explore and report]:::quiet
    C -->|Bounded work| BW[Your yes, then the session<br/>builds and commits]:::build
    C -->|Architectural| I[Interview<br/>notes.md]:::brainstorm

    I --> S[Author writes the spec]:::brainstorm
    S --> A{You approve the spec,<br/>delegate it or waive your reading}:::you
    A --> G{Go?}:::you
    G --> DD[Design chain over the spec<br/>Neon, Sol, Astra vs. author]:::review
    DD --> FD[Fable design look<br/>fresh eyes on the spec]:::review
    FD --> B[Your session builds it<br/>test first, one commit per step]:::build

    B --> P[Opus pre-review]:::review
    BW --> P
    P --> X[Diff chain<br/>Neon, Sol, Astra]:::review
    X --> L[Fable last look<br/>fresh eyes on the final head]:::review
    L --> F([Finish: stop and report,<br/>or merge / PR if the project says so]):::done

    classDef you fill:#fff3bf,stroke:#f08c00,stroke-width:2px,color:#1a1a1a
    classDef brainstorm fill:#dbe4ff,stroke:#4c6ef5,stroke-width:2px,color:#1a1a1a
    classDef build fill:#d3f9d8,stroke:#2f9e44,stroke-width:2px,color:#1a1a1a
    classDef review fill:#e5dbff,stroke:#7048e8,stroke-width:2px,color:#1a1a1a
    classDef quiet fill:#f1f3f5,stroke:#adb5bd,color:#1a1a1a
    classDef done fill:#f1f3f5,stroke:#495057,stroke-width:2px,color:#1a1a1a
```

> [!IMPORTANT]
> **The one hard stop is the go.** Nothing is built until you say it, and approving the spec is not the same as a go. A pre-approved handoff counts as one.

**The finish is "stop and report"** unless you, the handoff or the project's own rules say to merge or open a pull request. The report lists every open minor finding, every point the driver refuted, every round closed early, every open item you have not ruled, every site left open for you and every decision a delegator took for you, and carries every round summary and, unless you approved the spec yourself, its decision summary, so nothing decided on your behalf is silently dropped.

---

## Who does what

The roles below are in the order they meet the work.

- A **seat** is a job done by a Claude agent inside Claude Code. Its model lives in the agent file under [`agents/`](agents/). When Codex or Antigravity drives, the tool runs the two reviewer seats itself on `claude -p`, read-only, with the agent file's model and effort.
- A **lane** is a model from another tool that parsec launches from the command line. Lanes live in [`lanes.toml`](lanes.toml).

### Driver

![Model](https://img.shields.io/badge/model-your_session's-868e96?style=flat-square)

The driver is your session itself, so every flow starts here. It sorts the request, runs the tool, dispatches every other seat, checks each reviewer's claims against the code, writes the code and its tests and makes every commit. It posts a summary after each round without waiting to be asked.

### Author

![Seat](https://img.shields.io/badge/seat-author-4c6ef5?style=flat-square)
![Model](https://img.shields.io/badge/Claude_Opus_5.6-high_effort-d97757?style=flat-square)

Writes the spec. In the design debate it answers each finding with an edit or a refutation backed by evidence. When Codex or Antigravity drives, the tool's `author` command runs it on `claude -p` with the same model and effort; it may write only the feature folder's `spec.md`, and the tool reports any other change and reverts nothing.

### Reviewers

Reviewers never touch the code. Each one reads a package, reports findings graded Critical, Important or Minor, and ends with a verdict.

#### Pre-review

![Seat](https://img.shields.io/badge/seat-reviewer--opus-7048e8?style=flat-square)
![Model](https://img.shields.io/badge/Claude_Opus_5.6-high_effort-d97757?style=flat-square)

Opens the diff gate after the build. It catches the obvious before any cross-vendor quota is spent.

#### Cross-vendor reviewers

These are the reviewers from other companies. They run the design debate before the build and the diff debate after it.

| Rank | Lane | Model | When it runs |
|---|---|---|---|
| **Chain, first** | `neon` | ![Gemini 4 Neon](https://img.shields.io/badge/Gemini_4_Neon-via_agy-4285f4?style=flat-square) | Every gate, first in the chain; a review you ask for or a panel, when you say "Gemini" or "Google". When an Antigravity driver runs Neon itself, this slot runs Gemini 4 Carbon High, its alternate |
| **Chain, second** | `sol` | ![GPT-6.2 Sol](https://img.shields.io/badge/GPT--6.2_Sol-via_codex-10a37f?style=flat-square) | Every gate, after Neon (last when the project's config names Astra); a review you ask for, unless you name another lane, or name none and the config's `codex_lane` names Astra (when a Codex driver runs Sol itself, Sol's slot is skipped, and an unnamed review the config sends to Sol runs on Neon) |
| **Chain, third** | `astra` | ![GPT-6.3 Astra](https://img.shields.io/badge/GPT--6.3_Astra-via_codex-10a37f?style=flat-square) | Every gate, last in the chain (after Neon and before Sol when the project's config names it); a review you ask for or a panel, when you say "use Astra"; a review you ask for with no lane named, when the config's `codex_lane` names it (when a Codex driver runs Astra itself, Astra's slot is skipped, and an unnamed review the config sends to Astra runs on Neon) |
| **Backup** | `muse` | ![Muse Wonder Full](https://img.shields.io/badge/Muse_Wonder_Full-via_muse-0866ff?style=flat-square) | Only when codex is unavailable and you approve, or the config approves it in advance |
| **By name** | `kimi` | ![Kimi K3.1 Pro](https://img.shields.io/badge/Kimi_K3.1_Pro-via_kimi-5f3dc4?style=flat-square) | When you name it; in a gate, one more slot after the last chain lane |

#### Last look

![Seat](https://img.shields.io/badge/seat-reviewer--fable-7048e8?style=flat-square)
![Model](https://img.shields.io/badge/Claude_Fable_5.2-high_effort-d97757?style=flat-square)

A fresh agent that reads the final head once the chain has ended. Its PASS names the exact commit that ships, or the ledger carries it to the commit of its "fix now" Minors. Before the build, it gives the spec the same fresh look once the design chain has ended. The same seat also sits on panels, answers polls and gives advice when two positions need an outside view.

> [!TIP]
> Model notes in [`models/`](models/) record what each model and CLI actually does, each fact dated or marked UNMEASURED. Swapping a model means re-deciding its effort level from that model's own guide, because "high" doesn't mean the same amount of thinking across companies.

---

## Install

### What you need

| Tool | Why | Required? |
|---|---|---|
| [Claude Code](https://claude.com/claude-code) | Hosts the plugin | ✅ Yes |
| Python 3.12 | Runs `tools/parsec.py` | ✅ Yes |
| Git | Worktrees, diffs, commits | ✅ Yes |
| PowerShell 7 | Every shell step (never Windows PowerShell 5.1) | ✅ Yes, on Windows |
| `codex` CLI, logged in | The Sol and Astra lanes | ✅ Yes, for cross-vendor review |
| `agy` CLI, logged in | The Neon lane, first in each gate's chain | ➖ No (its slot is skipped) |
| `muse` CLI (Muse Code), signed in | The Muse backup lane | ➖ No |
| `kimi` CLI, logged in | The Kimi lane, by name | ➖ No |

### Add the plugin

From a terminal:

```powershell
claude plugin marketplace add Bmwascher/parsec
claude plugin install parsec@parsec
```

The repository is private, so this needs git access to it through a logged-in `gh` or saved git credentials. To install from a local clone instead, give the folder path:

```powershell
claude plugin marketplace add C:\Users\Brandon\Documents\parsec
claude plugin install parsec@parsec
```

Restart Claude Code afterwards so the skills load.

To drive parsec from Codex or Antigravity as well, install it there once. The config stays `.claude/parsec.toml`.

```powershell
codex plugin marketplace add Bmwascher/parsec
codex plugin add parsec@parsec
agy plugin install https://github.com/Bmwascher/parsec
```

Codex runs parsec's hooks only once they are trusted, and an upgrade drops that trust; the doctor's update trusts them again.

### Check it

```text
/parsec:doctor
```

**Claude Code** holds the plugin install, the Claude Code CLI and the config. The plugin install line compares the installed copy with the repository head: the head of Claude Code's marketplace clone, or, without one, the GitHub repository's head. `STALE` means the plugin cache is stale (see [Releasing](#releasing)); a white `not compared (repo head unknown)` means the head could not be read, for example offline, and turns nothing red. A **Codex** group and an **Antigravity** group follow when that host has parsec installed: the same install line, the host CLI's version, and for Codex a hook trust line, red until parsec's hooks are trusted. The Claude Code line is red when `claude --version` fails, and the config line is red when setup is owed. **Lane CLIs** has one row per CLI, and the row names every lane that the CLI serves, so astra and sol share the codex row. Worktree folders follow under **Worktrees** when there are any.

The doctor also asks each CLI's source for its latest release: the npm registry for Claude Code, and the `latest` key of each lane in `lanes.toml`. For agy, the lane's `latest_after` names the text right before the version, so the doctor reads the version that the banner of agy's updater names after `Stable Version: `. A CLI that is behind gets an amber line under its row with both versions, and the output ends with a `next:` line that names the update (`/parsec:doctor update` in Claude Code, `doctor --update` elsewhere). A lookup that fails adds `latest unknown` and never turns a row red. `/parsec:doctor update` runs `claude update`, then the plugin refresh of each host that has parsec, then each CLI's own update command once, naming every lane it serves. A failed update gets a red line with the command's whole output under it; one stopped at the 10-minute limit says only that it timed out. Right after Codex's refresh it trusts parsec's Codex hooks again. No update gets a stray API key from the environment. The session posts the output as Markdown, so a red line stands out on a phone.

<details>
<summary><b>What a result looks like (2026-10-17, five CLIs behind)</b></summary>

> ### 🟡 parsec doctor
>
> **Claude Code**
> - 🟢 **plugin install:** 0.1.37 at <commit>: ok
> - 🟢 **Claude Code:** 2.1.288 (Claude Code)
>   - 🟡 behind: 2.1.288 installed, 2.1.302 is out
> - 🟢 **config:** ok
>
> **Codex**
> - 🟢 **plugin install:** 0.1.37 at <commit>: ok
> - 🟢 **Codex CLI:** codex-cli 0.159.2
> - 🟢 **hook trust:** trusted (3 parsec entries)
>
> **Lane CLIs**
> - 🟢 codex-cli 0.159.2, Logged in using ChatGPT: astra (gpt-6-astra, high), sol (gpt-6.1-sol, high)
>   - 🟡 behind: 0.159.2 installed, 0.163.0 is out
> - 🟢 kimi 2.1.1, credentials present in the lane home: kimi (kimi-code/k3)
>   - 🟡 behind: 2.1.1 installed, 2.2.0 is out
> - 🟢 Muse Code 1.4.9 (1.4.9-R6297.1), auth.json present: muse (muse-wonder-full-1.0, high)
>   - 🟡 behind: 1.4.9 installed, 1.4.10-R6427.1 is out
> - 🟢 agy 1.2.16, login in the first run's log: gemini (gemini-3.8-flash-high)
>   - 🟡 behind: 1.2.16 installed, 1.4.2 is out
>
> next: run the doctor's update (`/parsec:doctor update` in Claude Code, `doctor --update` elsewhere): a CLI above is behind its latest release

</details>

---

## Set up a project

Each project answers once. Say **"set up parsec"**, or run any parsec step and the tool will say *run setup first*.

1. The `setup` skill scans the repository.
2. It shows **one proposed config** with the evidence behind every guess.
3. You correct it by exception. Nothing is written until you confirm.

The config lives in the **primary checkout** at `.claude/parsec.toml` and is always read from there, never from a worktree's stale copy. Only `docs_root` and `worktrees` are required.

> Keep the docs root outside the repository. The desktop app's worktree guard stops a session in a worktree, and the reviewer agents it starts, from writing with file tools anywhere in the primary checkout, so a reviewer could not write its reply there. The pre-flight refuses a reviewer seat in that case.

<details>
<summary><b>A full example config</b></summary>

```toml
# .claude/parsec.toml
docs_root = "C:/Users/Brandon/Documents/KitnDev/_parsec/KitnUI"  # where feature folders go, outside the repo
worktrees = "C:/Users/Brandon/Documents/KitnDev/_worktrees"      # where worktrees go

[reviewer]                       # optional; these are the defaults
codex_lane          = "sol"      # or "astra"; round run's lane when --lane is omitted (Neon when the driver runs this lane's model), and the gates' first codex lane
backup_substitution = "ask"      # or "approved": Muse when codex is unavailable

[[context]]                      # the reviewer's rubric, read first
path     = "AGENTS.md"
role     = "rubric"
sections = ["Performance", "Verification"]

[[context]]                      # your known limits, in a committed file in the repo
path     = "README.md"
role     = "rubric"
sections = ["Known limits"]

[[context]]                      # look up and cite, never required reading
path = ".wow-api-reference"
role = "lookup"

[[context]]                      # reference code, named per round
path = "References"
role = "reference-code"
```

</details>

> [!IMPORTANT]
> The config holds only what the tool reads as data. Your project's gates, test policy, commit style, merge rules and smoke checks stay as prose in the project's own `AGENTS.md` or `CLAUDE.md`. **The project's rules always outrank parsec's.**

Run setup again after moving the project folder or resetting the PC, since absolute paths may change.

---

## Everyday use

You talk to it in plain words, and the skills trigger on what you say.

| You say | What runs |
|---|---|
| "Brainstorm a keybind export feature" / "plan" | `brainstorm`: sort the request, interview, spec |
| "Go" | Records the go; the design chain and the Fable design look run, then `build` |
| "Fix the nil check in the timer" | Bounded work: build, commit, then the diff gate |
| "Get a cross-vendor review of this branch" | `debate` on the files or branch you name |
| "Run a panel on whether to split this module" | `panel`: two or more lanes answer one question blind |
| "Poll Fable" | One Fable second opinion, answered in chat |
| "Use Astra" | The Astra lane instead of Sol, for a review you ask for or a panel; a gate runs it already |
| "Use Gemini" or "Use Google" | The Neon lane, for a review you ask for or a panel; a gate runs it already |
| "Use fast" | Priority service for that one debate, or both codex slots of that gate |
| `/parsec:doctor` | The health table |

Every long step runs **in the background with a readable name**, so you can see what's happening at a glance. After each review round, the session posts a short summary without waiting for you:

> ### 🔴 Sol R2 Design Round: FIX (7 min, resumed)
> **Needs you:** F4, contested twice. I recommend option a.
>
> Critical 0 · Important 2 · Minor 1
>
> Round 1: F1 closed · F2 reopened narrower · F4 still open
>
> - **F2 · Important (reopened):** the claim says one refresh; the gap is 1.5 s.<br>→ **Fix:** the claim becomes "at most 1.5 s late".
> - **F4 · Important:** the swap rests on a group event nobody has verified.<br>→ **You decide** (see above).
> - **F5 · Minor:** the second-pull claim needs a precondition.<br>→ **Refute:** stated in the spec's section 3.
>
> **Next:** author edits, then Astra's round 1.

<details>
<summary><b>The background task names you'll see</b></summary>

```text
Pre-flight: Sol
Author: spec
Sol R1 Design Round
Opus Pre-Review
Sol R2 Diff Round
Fable Last Look
```

</details>

> [!NOTE]
> Anything you need to read to make a decision comes to you in chat or on a published page, never as a Markdown file attachment. Markdown files don't open on a phone.

---

## How a review works

A **round** is one reviewer reading one package and returning one verdict. A **debate** is a series of rounds on the same question until it settles or reaches its cap.

### Verdicts and severity

| Verdict | Meaning |
|---|---|
| ![PASS](https://img.shields.io/badge/PASS-2f9e44?style=flat-square) | No Critical or Important finding is open |
| ![FIX](https://img.shields.io/badge/FIX-f08c00?style=flat-square) | Something must change; the reply names what |
| ![ESCALATE](https://img.shields.io/badge/ESCALATE-7048e8?style=flat-square) | A decision only you can make |
| ![NONE](https://img.shields.io/badge/NONE-868e96?style=flat-square) | No verdict came back: a crash, a refusal or a quota wall |

| Severity | Costs another round? |
|---|---|
| ![Critical](https://img.shields.io/badge/Critical-e03131?style=flat-square) | Yes |
| ![Important](https://img.shields.io/badge/Important-f08c00?style=flat-square) | Yes |
| ![Minor](https://img.shields.io/badge/Minor-868e96?style=flat-square) | Never, with one exception: a last look that ends FIX gets the one confirming question from the same Fable agent, even when only Minors are open (a small change that outgrew its limits gets the chain and a fresh look instead). Otherwise it's fixed or recorded, then the debate closes. After a last-look PASS, a Minor triaged "fix now", a known limit whose line goes in your list included, is answered; any fix is committed, your project's checks run on that commit, and the ledger records it. A known limit with only a ledger line is triaged "ride". |

Wording-only findings never cost a round either: the reviewer grades them Minor, and only the reviewer grades a finding, apart from the regrade below. Code defects matter most, then tests, and quota is never spent on prose.

A Critical or Important finding names its trigger, what reaches it, cited, on a `Trigger:` line of its own anywhere under the finding line, before the next finding line and outside any quote or fence, then what you see without the fix, or a rule of your project the defect breaks; a finding with neither effect is Minor at most, whatever its trigger. `round collect` counts one with no such line as Minor and says so in the summary, so a finding with no trigger does not hold a round open (a quoted line is never a finding line; a fence indented four spaces can still lend it a trigger; and a line collect misreads as a finding line, in such a fence or in prose such as `See F3 (Important) above`, can take the count or the trigger of a real finding and prompt a close on Minor, and a code block inside a list item, or another fence collect misreads, hides the lines after it, so the next finding's bullet can turn into a `?` with the mismatch warning, and a finding whose `Trigger:` line it hides counts as Minor and can prompt a close on Minor, so every finding in the reply is still answered before any close); after a last look that ends FIX the one confirming question still gives the PASS (a fresh look does for a small change past its limits), a FIX on that question goes to you, a first look rerun after an interrupted reply is still the first look when each earlier look was collected with `--agent-id` (one collected without it can make the rerun read as the confirming question), and a finding line collect cannot parse keeps the reviewer's grade. A finding that nothing can reach closes as "not reachable", with no code and no test, at any grade, and a guard or edge-case path with no named trigger is itself a finding. A hazard your project's rules name is a trigger in itself.

A rare case is not always worth code. A finding that asks for handling of a case (an error, an edge, a race, a failure, an odd input) names the keep rule its trigger meets, first after the colon: `Trigger: K2. <what reaches it>`. The keep rules and the cut examples live in one place, `templates/brief.md`. A reachable case that meets no keep rule, or whose result is trivial, is a **known limit**: no code and no test, one line in your project's `Known limits` list when you can see its result, or a ledger line alone when no list is configured or nothing shows. A known limit never drops a case your approved spec states. The grade that counts for closing one is the grade on the reviewer's own finding line, so a finding that `round collect` counts as Minor for a missing `Trigger:` line still closes as a known limit only by your ruling. The finish report lists every known limit for you to confirm or reverse.

### The rules of a debate

- **Every finding gets an answer:** a fix, a refutation with cited evidence, a known limit, or an escalation to you. Silence is not an answer. The session closes a known limit only when the reviewer graded the finding Minor on its own finding line; one graded Critical or Important there, a `round collect` regrade included, closes only by your ruling.
- **A refutation needs proof.** The driver checks it against the source before it goes into the next brief. For a claim about a test, that can mean breaking the code in a scratch copy and showing the test fails.
- **A design or diff debate ends** on a PASS, on a FIX with only Minor findings left, on your answer to an ESCALATE with no Critical or Important finding, or after 2 rounds with a verdict; the second round runs only when the first had a Critical or Important finding. In a gate, its findings are answered, and the next lane in the chain, or after the last lane the Fable look, reviews the result; a review you ask for ends there, and its summary says when the cap is reached. The Opus pre-review ends on a round with no new Critical or Important finding and no contested point left open.
- **Two rounds is the cap** for each lane in a design or diff debate. A lane runs past it only on your word, for the last look's confirming round, or after a restarted gate, whose lanes get their 2 rounds again; a blocking finding from a round on your word or the confirming round is answered and then goes to you. The pre-review and a panel pause and ask you after five rounds of one lane. A spent budget never counts as a pass.
- **A point contested twice** with evidence on both sides, in one lane or across lanes, goes to you at once.
- **Reviewers keep their memory.** A CLI lane (Sol, Astra, Muse, Kimi or Neon) is resumed each round and must answer a continuity question. If it can't, the next round starts fresh with its earlier replies attached as evidence. An Opus or Fable agent is resumed by its id: `round collect --agent-id` records the id, and `round prepare --resume` checks it. Outside Claude Code the tool resumes an Opus or Fable `claude -p` session itself, as for a CLI lane.

### The diff gate

After the build, the reviewers below look at the diff in order:

| Step | Reviewer | Its job |
|---|---|---|
| 1 | ![Opus](https://img.shields.io/badge/Opus-pre--review-d97757?style=flat-square) | Catches the obvious before the cross-vendor quota is spent |
| 2 | ![Chain](https://img.shields.io/badge/Neon,_Sol,_Astra-cross--vendor_chain-10a37f?style=flat-square) | Neon, then Sol, then Astra (Astra before Sol when the project's config names it) each debate the diff for at most 2 rounds, and the next lane reads the answered head; Kimi by name as one more slot, Muse only with approval |
| 3 | ![Fable](https://img.shields.io/badge/Fable-last_look-d97757?style=flat-square) | A *fresh* agent reviews the final head. The version bump is the last commit before it, so its PASS names the exact commit that ships, or the ledger carries it to the commit of its "fix now" Minors. |

An unrefuted blocking finding anywhere in the gate is fixed by the session, on a designed feature as a build step with its failing test first, unless the session reads it as a known limit: then it goes to you. One refuted as "not reachable" gets no code. A known limit gets no code either, and its line goes where `setup` says: one line in your project's list, or, with no list configured or a result nothing shows, a ledger line and no commit. Only the commit that the final PASS names, or the commit of its "fix now" Minors with your project's checks green, is ever merged.

> [!WARNING]
> **A gate in which no cross-vendor lane gave a verdict since its start or restart is degraded, never a PASS**, except a small change in bounded work: one you can judge from the diff alone, 100 or fewer changed lines in 2 or fewer files (test files count only toward the lines), no new or changed API call, hook, event handler or timing, nothing in a combat, taint or secret-value path, a login, a payment or an access check, and no Critical or Important in any Opus pre-review round. The driver records why in the ledger, and the Fable last look still runs. A Critical or Important in that last look makes it not small: after the answer, a fix or a refutation, the chain runs on the head it leaves, then Fable's confirming question, unless the next check fails. These limits are checked once more on the version that would merge, after the last look and its fixes, your changelog and version files not counted. A version past one of them goes to the chain, then to a fresh Fable last look, with no confirming question. A verdict counts as cross-vendor only when its model comes from a company other than that of every model that drove the gate since its start or restart. With the three standard lanes on their own models and one driver, that is all three under Claude Code, only Neon under Codex, and only Sol and Astra under Antigravity on Gemini. So with Claude Code driving, a gate with codex down stays full when Neon, or a codex lane before codex went down, gave a verdict since the gate's start or restart; a gate with no such verdict is recorded as degraded and the finish report says so.

### Panels and polls

- **A panel** asks two or more lanes the same question without letting them see each other, and at least one lane is always from another company. The host checks every claim against the repository and marks what it couldn't check as UNVERIFIED. A point raised by more than one lane is the strongest signal. A split between lanes is a reason to read the file, never a tie the host breaks by preference.
- **A poll** is lighter: one Fable second opinion, posted in chat, never a gate.

---

## What it writes to disk

Each feature gets one folder under the project's docs root, named `<MM-DD>-<topic>`, and every file it writes stays inside it. Four files sit loose in it; every other file goes in a named subfolder, shown in the full tree below:

| File | What it holds |
|---|---|
| `notes.md` | Your questions and answers, verbatim |
| `spec.md` | The plan: what the feature does and why |
| `ledger.md` | The running record: base, go, rounds, build steps, finish |
| `summaries.md` | Every round's summary block, as the tool printed it but without its pending answer lines |

The **ledger** is the feature's memory. Its head records the base commit once. The tool appends one line per round and amendment, and never parses a line it didn't write. Hand-written lines, such as the go, a build step or your ruling on a finding, follow the shapes in [`templates/ledger.md`](templates/ledger.md). A failed attempt is never overwritten: it's renamed `.dead1`, `.dead2` and so on, so the evidence survives.

<details>
<summary><b>The full folder tree</b></summary>

```text
<docs-root>/
├── 09-22-keybind-export/
│   ├── notes.md
│   ├── spec.md
│   ├── ledger.md
│   ├── summaries.md
│   ├── rounds/
│   │   ├── design-r1-sol/     brief.md, reply.md, record.json
│   │   ├── prereview-r1-opus/
│   │   ├── diff-r1-sol/
│   │   └── lastlook-r1-fable/
│   ├── build/
│   │   └── cases.md          each Behaviour case and the test that covers it
│   ├── pages/            published pages, when a question is clearer shown
│   ├── briefs/           each brief as written
│   └── evidence/         saved output a brief cites
└── panels/
    └── 09-22-split-module/    panels and polls about no feature
```

</details>

<details>
<summary><b>A sample ledger</b></summary>

```text
# Keybind export (2026)
topic: keybind-export   branch: feature/keybind-export   base: 3f2a91c
checkout: C:/.../_worktrees/KitnEssentials-keybind-export (made by build)
- 2026-09-22 14:02 -0500 go: Brandon, "go"
- 2026-09-22 14:31 -0500 step 01: 8c1d0e2, tests: red then green
```

</details>

> [!CAUTION]
> If git tracks your docs root, don't commit round folders while a debate or panel is still open. Replies committed into the reviewed tree once let a later reviewer read what an earlier one said, which ended the panel's blindness.

---

## The tool

`tools/parsec.py` is one Python file, kept at or under 1,510 lines by a test. The skills call it, so you rarely need to. Every subcommand has `--help`, and exit code `64` means a usage or setup error, such as a missing config or an unknown lane.

| Command | What it does |
|---|---|
| `round run` | Packages a round and runs it on a CLI lane (Sol, Astra, Muse, Kimi, Neon), or outside Claude Code on a seat (Opus, Fable), in a clean review worktree |
| `round prepare` | Packages a round for an in-session seat (Opus, Fable) and prints the dispatch details |
| `round collect` | Finishes a pending round, or marks it degraded or closed on Minor |
| `round close` | Removes the feature's review worktrees |
| `author` | Outside Claude Code, runs the spec's author on `claude -p`, resuming its session, and reports any change outside `spec.md` |
| `verify` | Checks `spec.md` against the newest design record or amendment |
| `remove-worktree` | Removes a non-primary worktree (a review worktree or the checkout `build` made), unlinking junctions first so nothing real is deleted; run it from outside that worktree |
| `doctor` | The health table, one lane's pre-flight (`--lane`), or the updates (`--update`) |

---

## Safety rails

Each rail exists because its failure happened at least once. The dates live in the model notes and the changelog.

![Before a round](https://img.shields.io/badge/before_a_round-7048e8?style=for-the-badge)

| The rail | The failure it prevents |
|---|---|
| The pre-flight checks the lane is installed, logged in and has quota, and that every rubric file and section exists | A round spent on a setup that could never answer |
| The pre-flight turns 🟡 below 20% quota left and 🔴 below 10%, is posted in that turn, and never stops the round | A green pre-flight at "week 4% left", then a Sol round that died after 575 s |
| `round prepare` and `round run` refuse a brief that has a part 3 but no `## <n>. Final check` part | Four design briefs ended at part 6, and three of those rounds came back with no verdict |
| `round prepare` and `round run` refuse a round whose spec has a decision summary over 150 words, or a `##` heading that starts an appended change log (Amendment, Change log, Change record, Questions from) | Summaries of 545 to 636 words were posted for approval, and appended logs of about 2,290 lines rode in every round's package |
| The tool prints the "next: post the block above" line after the summary block and the stale-version notice as its last line | A driver filter (`sed -n '/^###/,$p'`, `tail`, `grep -v "^warning"`) dropped both |
| A brief is written with a file tool, never through a shell, and copied into the package byte for byte | A shell heredoc once stripped every apostrophe and backtick while every check still passed |

![Worktrees](https://img.shields.io/badge/worktrees-f08c00?style=for-the-badge)

| The rail | The failure it prevents |
|---|---|
| Worktrees are removed links-first, by `remove-worktree`; a plain `git worktree remove` leaves a gitignored junction and its folder behind | A plain recursive delete following a `References` or docs junction into the real files |
| `build` removes only the checkout it made itself, and never when it stops to report; a worktree the session made for a review or a check goes when that step ends | Deleting a checkout you handed it |

![Hooks](https://img.shields.io/badge/hooks-4c6ef5?style=for-the-badge)

| The rail | The failure it prevents |
|---|---|
| After a compaction in a session that launched a parsec skill, a hook puts the driver rules and the ledger template back in Claude's context, under a line that says to reread the skill, the ledger and the notes | The reread after a compaction held in 2 of 31 phase chats; the misses cost a fresh author, a dropped diff round and about 45 ledger lines with wrong times |
| A hook denies a `parsec:` agent dispatch that sets `model`, and tells Claude to dispatch again without it | Three builds ran on Sonnet because the dispatch named a model |
| At the end of a turn, a hook checks that a reply in the transcript holds in full the newest block the tool printed for posting, a round summary or a pre-flight, and every other block printed in the same turn, and sends Claude back once to post what is missing. The heading line alone does not count when the tool printed rows under it: each row must be there word for word, except the answers and the findings' titles; a finding keeps its ID and grade | Sessions skipped the summary: 4 of 18 posted in Afterparty phases 2 to 4; on 2026-10-17 the Sol round 1 block went to the author unposted. On newer Claude models, text written before a tool call can reach the chat only as a one-sentence summary; the hook used to accept a heading line after it, so the findings were never shown |
| At the end of a turn, a hook checks each Opus or Fable round this session prepared: if its `reply.md` is written and the round is not collected, it sends Claude back once to collect each round whose reviewer has handed back, go on, and post the blocks in the turn's last reply, or else to wait for the reviewer. It reads only a round folder on a fixed local drive, reached through no link or junction, and follows no linked file, never a network path; it names a round by its feature folder, `rounds` and its own name (a standalone panel's without `panels`, which the reason says to add for `round collect`), and counts it only when each of those names uses ASCII letters, digits, `_`, `.` and `-` | On 2026-11-25 a session saw Fable's reply, ended its turn to wait for the run time, and sat idle for 3 hours 51 minutes |

The three hooks are in `hooks/hooks.json` and run `tools/hooks.py`. If a hook hits any error, it prints nothing to Claude, exits 0 and Claude Code carries on; a missing script still leaves Python's error on stderr. `"disableAllHooks": true` in your settings turns them off, along with every other hook.

---

## Working on parsec itself

### Run the checks

```powershell
python -m pip install pytest pytest-xdist==3.8.0 pytest-randomly==5.1.0
python -m pytest evals/tests -n auto
python evals/tools/check_changelog.py
```

CI runs both checks on every push, on Windows, because the tool's junction, process-kill and path rules are Windows rules. The tests run in parallel and in a new random order each time; the header prints the seed, and `-p no:xdist --randomly-seed=<n>` reruns a failure serially in that order.

### Budgets are tests

The plugin stays lean because its size limits fail the build. An addition that would pass a budget gets a cutting pass first. If no fair cut is found, a word limit may rise when it is worth it, and a line budget rises only on Brandon's word.

| What | Limit |
|---|---|
| `tools/parsec.py` | 1,510 lines |
| `tools/hooks.py` | 200 lines |
| All tests | 2,019 lines |
| The frozen checkers | 522 lines |
| All skill, template, agent and model prose | 17,101 words |
| Any one skill | 2,552 words |

The notes for the Muse and Kimi lanes are not counted, because a session reads them only when that lane runs: Muse as the backup, Kimi by name.

### House rules

- **Every guard must name the failure it prevents.** No speculative safety.
- **Skills name the tool** as `${CLAUDE_PLUGIN_ROOT}/tools/parsec.py`, never a bare path. An old cached copy once ran instead of the current one.
- **Stage files by explicit path.** The family git hook blocks `git add -A`.
- **Frozen copies stay frozen.** The two checkers, their allow list, their tests, `lanes/kimi-reviewer.md` and `LICENSE` are byte-for-byte copies from the old repository. Don't tidy them.
- **Python 3.12 and PowerShell 7 only.**

### Releasing

The plugin cache is keyed on the version string, so a missed bump means a stale install.

1. Add a `## vX.Y.Z (date)` section at the top of [`CHANGELOG.md`](CHANGELOG.md), written in plain STE-checked English.
2. Bump `version` in [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) as the **last commit before the Fable last look**.
3. After the merge to `main`, the release workflow tags the version and publishes its changelog section. A push that doesn't change the version releases nothing.
4. After the push, refresh parsec on every installed host with the repository's own tool, never an installed copy (one release behind, it may refresh no plugin at all), then run the doctor again, as the update prints its table before it refreshes anything, and confirm that each installed commit matches the repository head:

   ```powershell
   python tools/parsec.py doctor --update
   python tools/parsec.py doctor
   ```

<details>
<summary><b>Repository layout</b></summary>

```text
parsec/
├── .claude-plugin/     plugin.json and marketplace.json
├── .github/            CI, the release workflow, README images
├── agents/             the three Claude seats: author, reviewer-opus, reviewer-fable
├── commands/           /parsec:doctor
├── hooks/              hooks.json: the compaction re-inject, the model refusal, the post check and the collect check
├── skills/             brainstorm, build, debate, panel, setup
├── templates/          spec, ledger, briefs, driver rules
├── models/             dated notes on each model and CLI
├── lanes/              the Kimi reviewer's agent file
├── tools/              parsec.py, the one tool; hooks.py, the script the three hooks run
├── evals/              tests, the fake CLI, the STE and changelog checkers
├── lanes.toml          the CLI lanes: model, effort, command, update
├── CHANGELOG.md
├── CLAUDE.md           gotchas for working in this repo
└── LICENSE             MIT
```

</details>

---

<div align="center">

MIT © 2026 Brandon Wascher

</div>
