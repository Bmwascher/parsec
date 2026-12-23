# Changelog

Newest first. Each section opens with plain words for the user; the detail follows.

## v0.1.75 (2026-12-23)

parsec now uses fewer review rounds when nothing important is open. Before, Fable got one more question after a PASS when it had asked for small fixes. In 30 days, 154 of these questions found 2 problems, and neither was in shipped code.

- A last look that ends on PASS gets no more questions. The session makes the small fixes, runs the checks of your project, and writes a "minor fix" line in the ledger.
- A last look that ends on FIX still gets its one question. A change after the review still starts the gate again, unless it is a gate fix or the version bump.
- A small change can now have 100 changed lines. The limit was 20.
- A change to combat, taint, secret values, a login, a payment or an access check is never small. A new or changed call to any API is also never small.
- parsec now checks these limits again on the version that will merge. The changelog and the version number do not count. If the change is now too large, the reviewers from other companies read it, and then Fable looks again.
- A rebased branch keeps its PASS only when the change is the same, spaces included. Before, the check did not see a changed space.
- The debate skill now shows the usual commands for a round, so a driver does not need to ask for the help text first.
- The word limit is now 17,101 in all (was 16,885).

## v0.1.74 (2026-12-23)

In Antigravity, parsec now also checks for a missed summary when a turn ends while a command runs. Before, the end-of-turn hook did not check such a turn. In one chat, the driver did not post a pre-flight summary, and nothing told it to.

- The hook now sends the driver back one time to post the newest summary that is not in the chat. The command continues to run, and the driver still gets its result.
- This removes the known limit of v0.1.72 for Antigravity.
- Driver rule 8 now says that the hook runs at the end of each turn in Antigravity.
- Known limit: a command can end while the driver posts the missed summary. The hook does not check the summary of that command until the end of a later turn.
- We tested this with two live runs of the Antigravity command line, not in its desktop app.

## v0.1.73 (2026-12-23)

When an update fails, the doctor now shows you why. Before, it showed only the first line of the command's output. When the Antigravity app was open, the update of its plugin failed. The first line did not give the reason: the app used the plugin at that time.

- A failed update now has a red mark and the word "failed". All the output of the command is below it.
- This applies to Claude Code, to the parsec plugin on each host, and to each reviewer CLI.
- The line of a successful update did not change.
- Known limit: an update that stops at the 10-minute limit shows only that it timed out.
- Known limit: the last line of the usual output and the first line of the error can be on one line. The doctor still shows all the text.
- We tested this with a simulated failure, not with a real failed Antigravity update.

## v0.1.72 (2026-12-23)

parsec now goes on with the next step when it does not need an answer from you. Before, a driver in Antigravity posted a review summary and then stopped to ask if it could proceed. It read the rule "post in the last reply of the turn" as an order to stop.

- The tool, the debate skill and the end-of-turn hook now tell the driver to go on when nothing waits on you.
- In Antigravity, the driver can now end its turn while a command runs. We counted this in saved chats. In 1,761 of 1,762 cases, the driver went on after the command ended. In the other case, you wrote first.
- In Codex, the driver stays in its turn until the command ends, as before. We did not test if Codex goes on by itself.
- Known limit: in Antigravity, the hook does not check a turn that ends while a command runs. The driver must post each summary itself. The file `summaries.md` keeps all of them.
- We did not test the new text with a live driver. The driver that stopped was possibly in plan mode, and that can be a second cause.

## v0.1.71 (2026-12-22)

From Codex or Antigravity, parsec now records how many tokens each Claude run used. Before, it recorded only the time, so you could not compare the cost of two runs. Also, when Claude refuses a review or a spec because of its content, parsec now starts a new conversation. If the old conversation goes on, Claude can refuse again.

- `record.json` has a new field, `tokens`, for the Opus and Fable reviewers and for the author. It gives the input, cache write, cache read and output tokens for each model.
- A run that continues an old conversation counts only its own tokens.
- In Claude Code the field is empty, because the reviewers are subagents there.
- Known limit: if you stop the tool while Claude still works, the count of that run can be too low. An author run that you stop has no record, and thus no count.
- We tested the count with a simulated session, not with a live Claude run.
- The debate and brainstorm skills tell the driver to reword a refused Opus, Fable or author run and to start it fresh. The other lanes run again on their own session, as before.
- Known limit: if Claude refuses the one last question of a Fable look, the fresh run is a full look again.
- When a run changes more than five files that it must not change, the message gives five names and the number of the others.
- `models/opus.md` has notes from the guide for Opus 5.6 and from the first 12 reviewer rounds on that model.
- `CLAUDE.md` and `README.md` now give the same rule for the size limits. First cut text. A word limit can then go up if the text is worth it. A line limit goes up only when Brandon agrees.

## v0.1.70 (2026-12-21)

You now see each review summary in full. Before, a summary that Claude wrote before a tool call could reach you as one short sentence. The hook at the end of the turn then accepted the title line alone, so you did not see the findings.

- Claude now posts each summary in the last reply of the turn, after all tool calls. The tool, the debate skill and the hook all say this.
- The hook accepts a post only when each printed row is there. Claude can change the titles of the findings and the answers. The findings keep their IDs and grades, and each other row stays word for word.
- For findings that the tool printed with `?` as the ID, the hook counts the grades.
- The hook asks for each block that Claude missed in the turn, not only for the newest one. It names at most 8 blocks and gives the number of older ones.
- In Codex and Antigravity, the hook asks for the newest block only, as before.
- A new title line or a horizontal line ends a block. So findings in a later part of the reply do not count for the summary.
- We read the cause in the vendor's page on progress updates and in saved chats. We did not cause the fault in a live test.
- Known limit: when you open an old chat again, the hook can ask Claude one time to post an old block again.
- `tools/hooks.py` can now have 200 lines. Before, the limit was 160.

## v0.1.69 (2026-12-21)

The two Opus seats now run Claude Opus 5.6. Before, they ran Claude Opus 5.5. One seat is the author, which writes the spec. The other seat is the reviewer that opens the diff gate.

- `agents/author.md` and `agents/reviewer-opus.md` name the model `claude-opus-5-6`. The effort stays `high`.
- The guide for Opus 5.6 tells you to start at `medium` and to test. The effort levels are not the same as on Opus 5.5. We kept `high` because we have no measurement on Opus 5.6.
- Claude Code 2.1.351 sent one test prompt to `claude-opus-5-6` through `claude -p`, and one through an inline subagent. Each got an answer. Claude Code can give the warning `unrecognized_model`, but it sends the request.
- No spec and no review ran on Opus 5.6 before this release. The pre-review of this release ran on the installed agent of 0.1.68, which used Opus 5.5.
- `models/opus.md` names the new model and the guide for Opus 5.6. Its measurements were on Opus 5.5, and the title of that section now says so.
- Sonnet 5.6 changes nothing in parsec, because no seat runs Sonnet.
- The two README badges name Opus 5.6, and one test expects the new id. The tool and the hooks did not change.

## v0.1.68 (2026-12-16)

An author run removes its temp lock before it returns the current refusal for a round that already has a record.

## v0.1.67 (2026-12-16)

You can now run the whole parsec flow from a Codex or an Antigravity session. This includes brainstorm, the design debate, build, the diff gate, panels and setup. This is part two of two. Outside Claude Code, the tool runs the spec's author itself. The guard that sends a turn back for an unposted block now runs in Codex and Antigravity too. The doctor shows each host that has parsec.

- Codex installs parsec from the GitHub marketplace, as before. Antigravity installs it with `agy plugin install https://github.com/Bmwascher/parsec`. The config stays `.claude/parsec.toml` on each host.
- Each of the five skills has a new part for a Codex or an Antigravity driver. Driver rule 8 holds the rules that these hosts share.
- The new `author` command runs the author on `claude -p` with the model and effort of its agent file. The author can write only `spec.md` at the top of the feature folder. The next run continues the same session. After each run, the tool names each other file that changed. If one of the author's own write calls names that file, the tool stops with exit 66 and reverts nothing.
- If you start the `author` command again for the same feature while it runs, the second command stops and changes nothing.
- The hooks now read the Codex rollout and the Antigravity transcript, and answer in the format of each host. Codex also runs the reread after a compaction. Antigravity has no hook after a compaction, so there the reread stays a rule in the text.
- Two blocks with the same title line now count as two blocks. A reply posts them in the order that the tool printed them.
- Each process that the tool starts gets `PARSEC_LANE=1`, and the hooks do nothing in that process. Thus a Neon run in Antigravity does not trigger parsec's hooks.
- The doctor shows a Codex group and an Antigravity group when that host has parsec. Each group shows the installed commit, the version of the CLI, and for Codex the trust status of parsec's hooks. If the doctor cannot read the head of the repository, the row says that it did not compare, and it is not red.
- `doctor --update` refreshes parsec on each host that has it. After the Codex refresh, it trusts parsec's own Codex hooks again, because a Codex upgrade removes that trust. No update gets an API key from your environment.
- Run the release refresh from the repository with `python tools/parsec.py doctor --update`. An installed copy of version 0.1.66 refreshes no plugin.
- The line limit of the tool is now 1,510 (was 1,331). The hooks script limit is now 160 (was 116), and the test limit is now 2,019 (was 1,794). The word limit is now 16,885 in all (was 15,973).

## v0.1.66 (2026-12-16)

You can now run the diff gate from a Codex or an Antigravity session, not only from Claude Code. The gate is the same on each host: the Opus pre-review, then Neon, Sol and Astra, then the Fable last look. The tool finds the host by itself. This is part one of two. The design debate and the hook guards outside Claude Code come in part two.

- The tool reads its environment to find the host: `CLAUDECODE`, `CODEX_THREAD_ID` or `ANTIGRAVITY_AGENT`. Each pre-flight shows the host on its first line. If the tool cannot find one host, it stops and asks for `--driver claude`, `codex` or `agy`.
- Under Codex or Antigravity, the tool reads the model of the session. Codex keeps it in its rollout file, and Antigravity in its conversation database. If the tool cannot read the model, a lane round stops and asks for `--driver-model`.
- If the model of a lane is the same as the model of the session, the lane runs the alternate model in its `lanes.toml` row. Only Neon has an alternate, `gemini-4-carbon-high`. Sol and Astra have none, so the driver skips their slot. An unnamed review then runs on Neon. The Carbon pre-flight is green on agy 1.5.31.
- Outside Claude Code, `round run --lane opus` and `round run --lane fable` run the two reviewer seats on `claude -p`. The seat can only read files, and it starts without your `CLAUDE.md`, plugins or hooks. Inside Claude Code the seats stay agents, as before.
- A verdict counts as cross-vendor only if its model comes from a company other than each model that drove the gate. The debate skill gives this rule. The skill also has a new part for Codex and Antigravity drivers. In it, an Antigravity driver runs each parsec command outside its sandbox.
- The tool removes `ANTHROPIC_API_KEY` and `ANTHROPIC_AUTH_TOKEN` from each command it starts. In `claude -p`, either one comes before your login.
- `--fast` now applies only to Sol and Astra.
- The test limit is now 1,794 lines (was 1,697). The word limits are now 2,552 for one skill (was 1,850) and 15,973 in all (was 15,000). The debate skill holds the new rules, and `models/carbon.md` is new.

## v0.1.65 (2026-12-11)

The Astra lane now runs GPT-6.3 Astra. Before, it ran GPT-6.2 Astra. Astra is the third reviewer of each gate's chain, after Neon and Sol. The Sol lane did not change, because there is no Sol 6.3.

- `lanes.toml` names `gpt-6.3-astra`. The effort stays `high`.
- Codex-cli 0.174.0 did not know the id, and 0.177.3 knows it. So the doctor's update is necessary first. One test prompt to the model at `high` got an answer, and the pre-flight is green.
- On the same test prompt, GPT-6.3 Astra used about 8,000 tokens and GPT-6.2 Astra about 9,700. The 6.2 run read the shared instructions first. We did not measure the cost of a full review round on GPT-6.3 Astra.
- The guide from OpenAI for GPT-6.3 Astra says to change only the model id and to keep the effort. It does not repeat the old warning about instructions in files such as `AGENTS.md`. The brief keeps its rules for that warning.
- The fast tier did not change. The codex CLI still lists the `priority` tier for GPT-6.3 Astra.
- The note on Astra names the new id and the guide. The measurements on GPT-6 stay in the note, marked as not measured on GPT-6.2 or GPT-6.3. The note on the codex CLI names version 0.177.3. The README badge names GPT-6.3 Astra.
- The tool, the hooks and the tests did not change.

## v0.1.64 (2026-12-06)

Neon is now the first reviewer from another company in each gate. The order is Neon, then Sol, then Astra, then the Fable look, in the design gate and the diff gate. The diff gate starts with the Opus pre-review, as before. The first reviewer of the chain usually has the most rounds. Brandon has the most usage on Google, so Neon takes that place. Brandon chose this order.

- The chain sentence of the debate skill names the new order. `codex_lane` now picks the first of the two codex lanes. If it names Astra, the order is Neon, Astra, Sol. A lane that Brandon names from outside the chain, such as Kimi, runs last.
- Some rules did not change: a skipped slot, the earlier replies that the next lane gets, and continuity. The rule for the extra round after the last look did not change too. They apply with Neon first. If Neon cannot run, the codex lanes run in the order of v0.1.63.
- The README, the `lanes.toml` comments and the model notes state the new places. The Review caption of both banners is "Neon · Sol · Opus · Fable".
- `models/neon.md` says how to compare Neon with the codex lane in the second place. The session counts each Critical or Important result from that lane on a spec or commit that Neon passed. The session does this only when Brandon asks.
- The tool and the tests did not change. The debate skill has 1,847 words, and the prose has 14,796 words, under its limit of 15,000.

## v0.1.63 (2026-12-05)

A Neon review no longer stops when the reviewed code holds some texture or icon files. Before, agy sent such a file to Gemini as an image type that Gemini refuses. Then the review ended with no reply. This occurred four times in one project. Now the tool does not let Neon open those files. Neon says that it could not read them, and the review continues.

- The agy tool sends a file that starts with the bytes `00 00 01 00` or `00 00 02 00` to the model as `image/x-icon`. An uncompressed TGA texture starts with `00 00 02 00`. Gemini answers with error 400, and the run ends.
- When the tool starts a Neon round, it finds each such file. It looks in the review tree, in its evidence copies, and in each file or folder that the round reads outside the tree. It adds one deny rule with the exact path of each file. Then the agy tool refuses the read, and the review continues. A deny rule for all TGA files, with a wildcard in its path, matched no file, so each file gets its own rule.
- The Neon settings are now in the file `agy-settings.json` in the round folder. One reference folder holds 1,936 such files, and their rules are too long for a Windows command line. The five usual deny rules stay first, because the agy log cuts the settings line at 15,000 characters.
- `models/agy-cli.md` records the probes on agy 1.5.24 and names 1.5.24 as the version in use.
- There are two known limits. A file that the tool cannot open, in a folder that Neon reads, stops the start of the round. Two folders that overlap give a file two identical rules, which refuse the same file.

## v0.1.62 (2026-12-03)

This release corrects three small text errors that the last review of the previous release found. The overview of the reviewers now lists all five. The line about Neon is correct for both orders of the chain. One kind of review round had no end in the rules, and it has one now.

- The Review row of the README names Sol, Astra, Neon, Opus and Fable.
- The Neon row of the README says "third in the chain". The chain row of the diff gate table says that Astra goes first when the config names it.
- A design or diff debate also ends on the answer of Brandon to an ESCALATE round that has no Critical or Important findings. Before, the rules gave no end for a first round of that kind. The README states the same rule.
- The debate skill lost one clause that gave the rule for round numbers a second time.
- The limit for one skill rose from 1,846 to 1,850 words, which is the size of the debate skill now. The prose is 14,339 words, under its limit of 15,000.
- The tool did not change. The only test change is the number in the budget test.

## v0.1.61 (2026-12-03)

Each review gate now uses three reviewers from other companies, not one. Sol, then Astra, then Neon review the spec before the build, and they review the diff after it. Each of them stops after two rounds, and the next reviewer reads the answers to the one before. Before, one reviewer ran until a round had no new Critical or Important findings, and the session asked Brandon after five rounds. Brandon chose the order and the limit of two rounds.

- The order of a gate is the chain: Sol, Astra, Neon, then the Fable look. The diff gate starts with the Opus pre-review, as before. If `codex_lane` in the config names Astra, Astra goes before Sol.
- A design or diff debate ends on a PASS, on a FIX with only Minor findings, or after 2 rounds with a verdict. The second round runs only when the first round had Critical or Important findings. A round with no verdict does not count.
- When a debate ends, the session answers its findings and the next lane reviews the result. No lane confirms its own last fix.
- The session skips a lane that cannot run, and the ledger gets a `skip` line. The session skips Neon when its pre-flight fails, when the tool refuses the head, or when its round gives no verdict after one rerun. A red quota line alone does not skip it.
- If codex is unavailable, Muse can take the slot of Sol, as before. The session skips the slot of Astra, and Neon runs.
- A gate counts as degraded only when no lane from another company gave a verdict since the start or the restart of the gate.
- After a fix from the Fable last look, one more round runs to confirm the fix. It runs on the first chain lane that gave a verdict and can still run. If that round has Critical or Important findings, the session answers them and then asks Brandon.
- A lane from outside the chain that Brandon names for a gate, such as Kimi, runs after Neon. "Use fast" for a gate applies to Sol and to Astra.
- A review that Brandon asks for uses one lane with the same limit of 2 rounds. Its summary says when the review reached the limit.
- The Opus pre-review ends as before and keeps its limit of 5 rounds. A panel keeps its limit of 5 rounds.
- The tool gives a warning on a design or diff round after round 2. Before, it gave the warning after round 5. The round still runs. The other kinds of round keep the warning after round 5.
- Known limit: a design review that Brandon asks for can stop at its limit with Critical or Important findings open. Then `verify` shows NO-PASS-YET until a later design review passes.
- The model notes, the comments in `lanes.toml` and the README now say that Astra and Neon run in each gate.
- The limits: `tools/parsec.py` is 1,199 lines, under its limit of 1,331. `tools/hooks.py` is 111 lines, under its limit of 116. The tests are 1,697 lines, at their limit of 1,697.
- The prose is 14,335 words, under its limit of 15,000. The limit for one skill rose from 1,600 to 1,846 words, which is the size of the debate skill with the new rules. The change first cut two sentences that gave a rule a second time.

## v0.1.60 (2026-12-03)

A check of a CLI now stops at its limit of 10 seconds. Before, the doctor and the pre-flight could wait much longer when the CLI was a Windows command file, as codex is. A test call with a limit of 10 seconds returned after 35 seconds. A code review of the last release found this defect in older code, and Brandon gave the go for the fix.

- `probe` in `tools/parsec.py` runs each version, login, model and quota call of the doctor and the pre-flight. At the limit, Python stopped only `cmd.exe`. It then read the output pipes with no limit, and the child of the command file held them open.
- Now `probe` stops the whole process tree at the limit with `kill_tree`. The round runner and the Codex quota read use the same function. `probe` then returns the same `timed out` answer as before.
- A new test runs a command file whose child sleeps for 30 seconds, with a limit of 5 seconds. The call must return in less than 20 seconds, and the list of processes must not show the child. The test failed on the old code after 30 seconds.
- The updates of `doctor --update` have a limit of 600 seconds, and the tool now stops an update that passes it.
- A call that ends in time gives the same answer as before.
- Known limit: Ctrl+C in the middle of a check no longer stops the first process of the call. That process then ends by itself. Before, the tool stopped that process, but not its child. The Opus pre-review found this, and you lose nothing.
- The limits: `tools/parsec.py` is 1,199 lines, under its limit of 1,331. `tools/hooks.py` is 111 lines, under its limit of 116. The tests are 1,697 lines, at their limit of 1,697. One helper replaced a check that the tests wrote out two times, so the new test needed no raise.
- The prose is 13,983 words, under its limit of 15,000. Each skill is under the limit of 1,600.

## v0.1.59 (2026-12-02)

The Neon pre-flight now shows how much Gemini quota remains. Before, it checked only the agy version and the model, so it was always green when those passed. Now a low quota turns it amber or red, as the Astra and Sol pre-flights do. Brandon chose the command and the line (Q1 A, Q2 A).

- The pre-flight runs `agy usage --json` and adds the line `Quota: 5 h <n>% left, week <m>% left`. The numbers come from the two Gemini windows, `gemini-5h` and `gemini-weekly`. The tool rounds each number down, so a window under 20% always shows under 20.
- Below 20% left the pre-flight is amber, and below 10% it is red. The session posts it at once, and the tool does not save it. The quota never stops a round.
- `agy usage` came in agy 1.5.22. An older agy, a failed version call, an error exit, a timeout or an answer of another shape shows `Quota: unavailable`, and nothing else changes.
- The quota read starts no conversation and runs no workspace hook (probes P1 and P2 on agy 1.5.22).
- Known limits: a number can show one point low because of binary fractions, such as 28% for 0.29. If agy leaves out the number for a spent window, the line shows `unavailable` (Brandon waived that probe, C2).
- `models/agy-cli.md` records the quota read, and agy 1.5.22 as the version in use.
- The limits: `tools/parsec.py` is 1,197 lines, under its limit of 1,331. `tools/hooks.py` is 111 lines, under its limit of 116. The tests are 1,697 lines, and their limit is now 1,697 (it was 1,693). The build found no test line to cut, so Brandon raised the limit (Q4 A).
- The prose is 13,983 words, under its limit of 15,000. Each skill is under the limit of 1,600.

## v0.1.58 (2026-11-29)

A reviewer can no longer keep a rare case when a keep rule fits it only with an added guess. Two replays of KitnEssentials review rounds showed three such stretches. K3 kept a webhook that staff can delete. K2 kept a reply that no documentation names. K1 kept markers that a maintainer pasted. Brandon chose this change (Q-RT A), and he ruled the two K3 sentences that the design debate added (Q-PING A, Q-UNDO A).

- K2 keeps each named failure, such as a timeout or a server error, at a call that can meet it. It needs no citation of the documentation. Any other return needs the documentation. A trigger that rests only on a return that no documentation names is not K2. The `Trigger:` rule calls it not reachable, unless the project's rules name it as a hazard.
- K3 says that a leftover the program made, which the user or staff can delete, is not by itself an action that nobody can reverse. K3 still applies to the action that made it, and to an effect that stays after the deletion. A notice to the wrong person is not by itself such an action when it shows nothing secret or private. It must also give no permission.
- K3 has no sentence for a wrong transfer. A wrong transfer after two or more failures is a known limit, unless its trigger shows that nobody can reverse it.
- X1 includes text in the shape of a marker that a person pastes or types where only the program and its editors write. A marker is data that the program keeps for itself, to find, link or route its own data. A change to content that people own, and that adds or removes no marker, stays K1. Text in the shape of a marker that an untrusted person can put where the program reads it is K3.
- A keep rule wins over a cut example only when the trigger meets the words of the keep rule with nothing assumed. Otherwise the cut example applies, and the whole-trigger order decides the site.
- The cut examples X1 to X4 are now sub-bullets, as K1 to K6 are.
- Only `templates/brief.md` part 3 changes. The tool, the tests, the skills and the README do not change.
- The limits: `tools/parsec.py` is 1,185 lines, under its limit of 1,331. `tools/hooks.py` is 111 lines, under its limit of 116. The tests are 1,693 lines, at their limit of 1,693.
- The prose is 13,852 words, under its limit of 15,000. Each skill is under the limit of 1,600.

## v0.1.57 (2026-11-29)

Reviews now ask if a rare case is worth code, and not only if something can reach it. A reachable case that meets no keep rule is a known limit. It gets no code and no test, but one line in your list of known limits. With no list, or when the user sees nothing, it gets a ledger line. Brandon rules on each known limit from a Critical or Important item, and the finish report lists every known limit. Brandon asked for this after a trim of 2,509 lines in KitnEssentials pull request 68.

- The brief template's rules have one keep list, K1 to K6. They are normal use, one ordinary failure of an outside call, and security. They are also the checks that report a broken setup or contain one bad record, common overlaps, and the hazards that the project's rules name.
- The cut examples are X1 to X4. A review item that asks for code for a case names its keep rule first after the colon of its `Trigger:` line.
- The rules judge each site in a set order. A security result always keeps the site, and a trivial result is Minor at most. One failure and then a set order of other actions meets no keep rule. When the code at a site already gives a safe result, more code for that trigger meets no keep rule.
- A known limit never drops a case that the approved spec states. Only the grade on the reviewer's own line lets the session or the author close one. An item that `round collect` regrades still needs a decision from Brandon.
- The author, the debate's relay and the build fix only the sites that the keep rules keep. A Critical or Important gate item that the session reads as a known limit goes to Brandon. A debate closes on Minor only when no item waits on him.
- The design look can close a Minor as a known limit. The last look keeps the words `fix now` and `ride`. A known limit with a list line is `fix now`, and one with a ledger line only is `ride`.
- The ledger has a `known limit` decision and a `known limit:` line for a project with no list. A spec's Goal holds each design-time limit as a `Known limit:` sentence.
- Setup proposes each `Known limits` section in a committed file in the repository as a `[[context]]` entry. A limit goes to the nearest list above its code.
- The build skill no longer allows a guard for the program's own saved data, unless a keep rule keeps it. The debate skill loses a sentence that the brief already holds, and an old note about `kimi_substitution`.
- This release has one known limit (R1). If the `Known limits` section goes away after the pre-flight of a debate, the tool only warns. Later rounds of that lane then run without the section.
- The tool and the tests do not change. A replay of one past review round with the new rules decides later if the tool must check the keep rule.
- The limits: `tools/parsec.py` is 1,185 lines, under its limit of 1,331. `tools/hooks.py` is 111 lines, under its limit of 116. The tests are 1,693 lines, at their limit of 1,693.
- The prose is 13,399 words, under its limit of 15,000. The debate skill is 1,599 words and the build skill is 1,582 words. The setup skill is 1,111 words. Each skill is under the limit of 1,600.

## v0.1.56 (2026-11-26)

The hook that sends a turn back for an uncollected review now quotes only short folder names. A cloned repository can no longer put a folder name with spaces or other marks in front of the driver. A name of words with hyphens, dots or underscores between them still gets through, and Brandon accepted this. This release also fixes three older defects in the tool.

- The hook names a late round by its last three names, the feature folder, `rounds` and the round. It counts the round only when each of those names uses ASCII letters, digits, `_`, `.` and `-`. Before, it quoted the full path, and a cloned repository could name a folder with instructions. A security review found this.
- The hook starts no program and reads no project config. One build step read the docs root through `git`, but a second security review found that Windows can run a `git.exe` from the project folder. A cloned repository can also commit its own config. Brandon chose the short names in place of the docs root.
- The hook names a standalone panel round without `panels`. The reason tells the driver that `round collect` takes such a round as `--feature panels/<name>`. Brandon accepted the rare case of a feature and a standalone panel of one name (R13, R14).
- A test gives the real output of `round prepare` to the hook, so a change to the `report path:` line on either side fails the test.
- `round prepare` hashes the copy of `spec.md` that it packs, and a design round keeps that copy. Before, a save just after the copy could record bytes that no reviewer got (R6).
- `verify` sorts the records by their time, not by their text. Before, the hour that repeats when the clocks go back could put an older record last (R7). A record with a time that the tool cannot read sorts first.
- `round prepare` packs each `--file` from the path that it checked. Before, a new run of a round could read a file again from a path that its own rename had moved (R11). It also follows each junction on the way to the round before it compares the paths. So a feature or a round folder that is a junction gets the right answer.
- The limits: `tools/parsec.py` is 1,185 lines, under its limit of 1,331. `tools/hooks.py` is 111 lines, under its limit of 116. The tests are 1,693 lines, and their limit is now 1,693 (it was 1,648). Brandon said to cut first, then to raise the limit if necessary.

## v0.1.55 (2026-11-25)

Your session now builds a designed feature from the spec. The author no longer writes a task list, and parsec has no implementers now. A hook now stops the end of a turn while a review by Opus or Fable has a reply that the session did not collect. The hook then tells the session to collect the review, or to wait while the reviewer still works.

- After Brandon approves the spec, the next question is "Go?", unless a go is already on record. The design debate reviews only the spec.
- At the start of each step, the session checks that its checkout is clean and on the right commit. Before each commit, it checks the branch and that the commit did not move. If another phase changed the checkout, the session stops and asks Brandon.
- The session writes each test first and sees it fail. It runs all tests before each commit, and it lists the cases of the spec in `build\cases.md`. Each commit gets a ledger line `step NN`. A step with nothing to test names its check and gets the word green with the reason.
- Subagents read code, but they do not write code, tests or the spec.
- The session fixes serious issues from the gate itself, test first. Before, the author wrote a fix task.
- The session changes only the Design part of the spec by itself. Any other change goes to Brandon first. The session records each change with `verify --record-amendment`, and the final report lists each change.
- A design round needs only `spec.md`. `verify` compares only the spec, and it still reads older records. With no spec, `verify` refuses to record an amendment and writes nothing.
- An older `tasks.md` stays where it is. The tool packs it only as evidence, when a brief names it or `--file` passes it.
- `task-brief`, `build run`, `build archive`, the build check of the doctor and the `gemini` lane no longer exist. Git history keeps them. The Neon lane still uses agy.
- The trial of 2026-11-25 led to this change. A build from the spec used 29% less Claude spend, and the task list made no feature better.
- On 2026-11-25 a session saw the reply of Fable, ended its turn to wait for the run time, and sat for 3 hours 51 minutes. The new hook stops this. It finds each round that `round prepare` named in the transcript, with `reply.md` written and `pending.json` still there. It tells the driver to collect each round whose reviewer came back, to post the blocks in one reply and to go on. If a reviewer still works, the driver waits.
- The hook joins a report path again when PowerShell breaks it over two or more lines. It names each late round by its full path. One folder that the transcript shows in two casings appears twice.
- The hook reads only a round folder of the usual shape on a fixed drive. It accepts no link or junction on the path, and no link as either file. It never opens a network path, and it never quotes other text from the transcript. Security reviews found these risks.
- This release does not fix a second stall, which stays a watch item. A driver can end a turn after a PASS and not start the next round.
- The spec of this feature lists the limits that stay (R3 to R12). Three older defects in `round prepare` and `verify` (R6, R7 and R11) go to a later release.
- The limits: `tools/parsec.py` is 1,176 lines, under its limit of 1,331. `tools/hooks.py` is 116 lines, and its limit is now 116 (it was 80). The tests are 1,648 lines, at their limit of 1,648. The prose is 11,655 words. The build skill is 1,598 words and the debate skill is 1,590 words, each under the limit of 1,600.

## v0.1.54 (2026-11-22)

Reviewers must now show how serious findings can happen. Critical or Important findings with no trigger line count as Minor, so they do not hold a round open, except in rare cases. New code and fixes guard only what can really fail.

- The brief asks for two more lines under each Critical or Important issue. The `Trigger:` line names what reaches the defect, with a citation. The `Without the fix:` line names what the user sees, or a rule of the project that the defect breaks. An issue with neither effect, such as one extra request, is Minor at most. The tool does not check this line.
- `round collect` counts Critical or Important findings with no `Trigger:` line as Minor. A warning names each issue, and the counts line and the bullet of the summary show the change. The record keeps the list in `regraded`, and the ledger line names the findings.
- The verdict word stays the word of the reviewer. When a FIX has only Minor findings after the change, a warning tells you to close it with `--close-minor`. In a last look, the warning tells you to ask the one question that confirms the PASS. When that question ends in FIX, the warning sends the round to Brandon. A first look that stopped with no verdict and ran again is still the first look, if each look has its agent ID. A panel gets no such warning.
- The brief asks the reviewer to grade an issue with no trigger as Minor on its own line. It also asks the reviewer to count each issue by the grade on its line.
- A trigger line counts anywhere under its issue, up to the next issue line. A line in a quote or a fence counts as neither a trigger nor an issue. So a trigger line in an odd place can keep a grade. It drops a grade only in the second and third rare cases below. Brandon chose this.
- The first rare case: a fence with four spaces of indent can still give a trigger to the wrong issue. Then that issue keeps its grade and holds the round open, as before.
- In the second rare case, the tool reads a line as an issue line by mistake. Such a line can sit in that fence, or be prose such as "See F3 (Important) above". The tool can then count it in place of a real issue that it cannot read, or take the trigger of a real issue. Then it can tell you to close on Minor. The driver still answers each issue in the reply before any close. Brandon accepted both cases.
- In the third rare case, a code block inside a list item, or a fence that the tool reads wrong, hides the lines after it. The next issue can then show as a question mark with a warning. If the block sits above the trigger line of an issue, that issue counts as Minor. Then the tool can tell you to close on Minor. Brandon accepted this case too.
- As before, the tool makes the bullets of the summary only after it writes the record of the round.
- The tool does not change an issue that it cannot read. It also does not check that the trigger is true.
- An issue that nothing can reach closes as not reachable, with evidence, no code and no test, at any grade. A hazard that the rules of a project name counts as a trigger in itself. A guard or an edge-case path with no named trigger is an issue too. A test that forces a failure into a call that cannot fail does not count as a gap in the tests.
- The debate, the build and the author fix only the sites with a cited trigger. If the author refutes a Critical or Important issue, it gets no fix task. The driver calls an issue a real bug only when its trigger holds, and quotes the trigger.
- The author writes a guard only for what can really fail. A dependency that the feature needs is code to read, not outside data, unless a hazard in the rules of the project applies. The same test applies to a branch, mode or helper for one case.
- The backup implementer adds no guard that the task code does not have. The prompt of the Gemini lane stays the same, because Gemini copies the code exactly. Brandon chose this.
- This release has no guard sweep before the diff gate. The sweep needs a skill that other projects do not have. Brandon chose this.
- The limit for `tools/parsec.py` is now 1,331 lines, and the limit for the tests is 1,648 lines. Brandon set the limits to the new sizes.

## v0.1.53 (2026-11-20)

A new review lane runs Gemini 4 Neon through agy. It runs only when you ask for Gemini or Google. Sol stays the default reviewer.

- The lane is `neon` in `lanes.toml`, with the model `gemini-4-neon-high`. Run it with `round run --lane neon`.
- agy gets rules through `--settings`. The rules stop writes, commands, web fetches and MCP calls. In our tests the model got a refusal for a write or a command and went on with the review. We did not test a fetch or an MCP call.
- In our tests, agy stopped a read in the main checkout and ended the run with no review. So the settings also let Neon read each rubric file, lookup path and reference folder that `context.md` names. A reference outside its folder gets no rule.
- The tool writes the `response` field of the JSON from agy to `reply.md` only after a clean run. The `conversation_id` field is the session, and round 2 resumes it with `--conversation`.
- The tool shows a warning when the status is not `SUCCESS`, when the JSON has `finished_reason`, or when the JSON has `denied_actions`. Such a run gives no reply, so its partial text never gives a verdict.
- The tool also gives a warning and no reply when the response is empty or the agy log lacks a deny rule.
- `doctor --lane neon` checks that `agy models` lists the model. It cannot check the login. We had no way to test a run with no login.
- The doctor shows one row for agy, with the two lanes.
- The tool no longer gives `GEMINI_API_KEY` to a program that it starts. This also applies to `build run` and to git. The updates of `doctor --update` keep the old environment.
- We tested the lane on agy 1.5.13 with a real package from this repository. It found the same Minor as Opus, in 203 seconds.
- On agy 1.5.13, print mode has no stop at 5 minutes. A test run took 752 seconds and ended with `SUCCESS`. The note on agy now says this in two places, with the date.
- With no mode, print mode on agy 1.5.13 wrote a file and ran a command. The note on agy now says this, with the date.
- Gemini 4 Carbon is not in this release. agy does not list it for a Google login.
- Neon never runs as the default lane of a project. A config that names it as the default stops the round. Brandon chose this.
- For every lane, the tool now refuses a `--reference` outside the folder for reference code. Brandon chose this too.
- A Neon round stops when the reviewed commit has `.agents`, `.agent`, `_agents` or `_agent` at its root, in capital or small letters. The skill `agy-customizations` in agy lists these four names. In our tests, agy ran the hooks in each of them, and the deny rules did not stop them.
- The limit for `tools/parsec.py` is now 1,309 lines, and the limit for the tests is 1,596 lines. Brandon set the limits to the new sizes.
- The new note `models/neon.md` counts in the limit for prose. The skills for debate and panel, the README and the model notes name the new lane.

## v0.1.52 (2026-11-20)

The Gemini lane now runs Gemini 4 Hydrogen. Before, it ran Gemini 3.8 Flash. The Gemini lane is the implementer that builds each task through agy. The limit for prose is now 15,000 words.

- `lanes.toml` names `gemini-4-hydrogen-high`. The effort stays High.
- We tested the models on agy 1.5.13 with the exact prompt of `build run`. The task had four edits to one file, and a script checked the edits after each run. Hydrogen passed 10 of 10 runs, with a median time of 38 seconds.
- Gemini 3.8 Flash passed 3 of 3 runs, but each run took 276 seconds or more. That is near the stop of print mode at 5 minutes. On 2026-09-22, Gemini 3.8 Flash did a larger task in 63 seconds. We do not know if agy or the model caused this change.
- Without the last part of the prompt, which tells Gemini not to run commands, 5 of 9 runs made no edits. Three of these runs were on Gemini 3.8 Flash and two were on Hydrogen. The one run with a log was on Gemini 3.8 Flash, and it had tried a command.
- No real task of `build run` ran on Hydrogen before this release. The first build after this release is the real test.
- `models/agy-cli.md` names the new model and agy 1.5.13. It says that we measured the earlier facts about the behaviour of the model on Gemini 3.8 Flash.
- The note lost two facts. Two of the four tries of a command in the field were on the widest tasks. In three tests on agy 1.2.10, Gemini read the file page by page and tried no command.
- The README badge names Gemini 4 Hydrogen.
- `evals/tests/test_budget.py`, `CLAUDE.md` and the README give the new limit of 15,000 words. Brandon set it. The prose now has about 12,030 words.
- The tool and the hooks did not change.

## v0.1.51 (2026-11-17)

The notes on the Sol and Astra models now cite the guide from OpenAI for prompts to GPT-6.2 in Codex. The lanes did not change.

- The guide applies to Astra and Sol. It gives no default effort. It tells you to use `medium` for a quick survey, `high` to find one cause across systems, and `xhigh` when several causes can interact.
- The two lanes stay at `high`, because the measurements of the lanes were at `high`. We did not measure a review round at `xhigh`.
- The guide says nothing about instructions in files such as `AGENTS.md`. The note on Astra now says that neither guide for GPT-6.2 repeats the old warning.
- The note on Sol points to the note on Astra for the addresses of the two guides.
- To stay in the limit of 12,000 words, the notes lost two facts. The note on Astra no longer says that the guide for the API starts a new integration at `medium` effort. The note on Sol no longer gives the address of the general guide for the API. The address of the page for Astra in that guide stays in the note on Astra.
- The tool, the hooks, `lanes.toml` and the tests did not change.

## v0.1.50 (2026-11-17)

The Sol lane now runs GPT-6.2 Sol, and the Astra lane runs GPT-6.2 Astra. Before, Sol ran GPT-6.1 Sol and Astra ran GPT-6 Astra. Sol is the default reviewer from other companies.

- `lanes.toml` names `gpt-6.2-sol` and `gpt-6.2-astra`. The effort stays `high` on both lanes.
- Both ids work on codex-cli 0.169.0. One test prompt to each model got an answer.
- On the same test prompt, GPT-6.2 Sol used about 27,000 tokens. GPT-6.1 Sol used about 10,000 and GPT-6.2 Astra about 10,000. We did not measure the cost of a full review round on GPT-6.2 Sol.
- OpenAI has one guide for both models. It gives no advice for Sol alone. It tells you to start a new integration at `medium` effort. The lanes stay at `high`, because the measurements of the lanes were at `high`.
- The guide for Astra 6.2 does not repeat the old warning about instructions in files such as `AGENTS.md`. The brief keeps its rules for that warning.
- The notes on the two models name the new ids and the guide. The measurements on GPT-6 stay in the notes, marked as not measured on GPT-6.2.
- The note on the codex CLI names version 0.169.0. The README badges name the new models.
- The tool, the hooks and the tests did not change.

## v0.1.49 (2026-11-09)

The Fable seat now runs Claude Fable 5.2. Before, it ran Claude Fable 5.1. The seat gives the design look, the last look, a panel lane, an adjudication and a poll.

- `agents/reviewer-fable.md` names the model `claude-fable-5-2`. The effort stays `high`.
- The guide for Fable 5.2 tells you to start at `high` and to go higher only when you measure a gain. So the effort did not change.
- One test prompt to `claude-fable-5-2` through `claude -p` got an answer. Claude Code 2.1.319 gave the warning `unrecognized_model`, but it sent the request.
- No review ran on Fable 5.2 before this release. The last look of this release ran on the installed agent of 0.1.48, which used Fable 5.1.
- `models/fable.md` names the new model and the guide for Fable 5.2. Its measurements were on Fable 5.1, and the title of that section now says so. The note also lists any review on Fable 5.2 as not measured.
- The README badge names Fable 5.2.
- The tool, the hooks and the tests did not change.

## v0.1.48 (2026-11-08)

The driver now collects an Opus or Fable round when the reviewer's report arrives. Before, it could wait for a notice that did not start a turn, and the round stayed open until someone told the session to continue.

- The harness gives the report of an agent to the session as a message. It puts the task notification of the agent in the queue after that message.
- The debate skill told the driver to collect the round with the run time from the notification. So the driver stopped its turn to wait for the notification. The notification did not start a new turn.
- This occurred in 6 rounds of the Brass Polish program of KitnEssentials on 2026-11-07 and 2026-11-08.
- Now the skill tells the driver to collect the round when the report arrives, and never to wait for the notification.
- Driver rule 5 now says that a turn can stop while a Monitor or a background agent still runs. Before, it said "will notify", and a driver could read that as permission to wait for the notification.
- If the notification is already in the conversation when the driver collects the round, the driver gives its run time with `--ran-ms`. If not, the block shows the minutes since `round prepare`, as before.
- The prose was at its limit of 12,000 words. To make space, that line of the debate skill now names driver rule 1 for the round names. It also lost a few words that added nothing.
- The tool, the hooks and the tests did not change.

## v0.1.47 (2026-10-23)

The Kimi lane now runs Kimi K3.1 Pro. Before, it ran Kimi K3.

- `lanes.toml` names the model alias `kimi-code/k3.1-pro` for the Kimi lane. The lane runs only when you name it.
- kimi 2.3.1 does not list K3.1 Pro in its models. So Claude wrote the alias in the `config.toml` of the lane home by hand, from the K3 alias. It gives a context of 1M, as K3 has.
- One test prompt on `k3.1-pro` got an answer. The server refused `k3.1`, `k3-1-pro`, `k3.1pro` and `k3-pro`.
- We did not measure the real context of K3.1 Pro or a full review round on it. We also do not know if the model gets the effort from `default_effort`.
- The note on the model is now `models/kimi-k3.1-pro.md`. It says that we measured K3, not K3.1 Pro. The note on the kimi CLI names version 2.3.1.
- The check before a Kimi round finds `default_effort` in any block of the file, not only in the block of the model. This did not change. The block of K3.1 Pro has the key.
- The tool and the tests did not change.

## v0.1.46 (2026-10-23)

A Gemini task that wrote LF into a CRLF file now passes the check of line endings. Before, the task failed, and the backup implementer did the task again.

- After agy runs, `build run` finds each tracked file that had only CRLF endings before the run and has LF or mixed endings after it. The tool changes each LF in that file to CRLF. Then it checks the line endings, as before.
- The report of the task names each file that the tool changed, in a line `restored CRLF in <path>`.
- The tool does not change a file under the docs root. It also does not change a file whose real path is outside the checkout or in the docs root. A junction above a tracked file can lead outside the checkout, and git still shows that file as clean.
- Any other change of line endings still fails the task, for example CRLF written into an LF file.
- Since 2026-10-21, agy 1.4.4 writes LF into CRLF files. On 2026-10-22 and 23, all 6 Gemini tasks of the docs-reorg build of KitnEssentials failed for this reason. agy 1.2.10 kept CRLF.
- If the tool cannot read or write a file in this step, `build run` stops with an error. It does not write the end of the report. The tool has one line left in its limit.
- The build skill, the agy note and the README now tell of this step. To stay in its line limit, the tool now reads the line endings in `build_run` itself.
- The test of `build run` now checks a whole file and a file with mixed endings. Each case failed before the change.

## v0.1.45 (2026-10-23)

A poll about no feature now gets its own folder in the panels folder. Before, its brief was a loose file there, beside the panel folders.

- The panel skill tells Claude to write the brief of the poll in `briefs\` of a new `panels\<MM-DD>-<topic>\` folder. When a feature is open, the brief goes in `briefs\` of that feature, as before.
- The setup skill says that `panels\` holds panels and polls about no feature, and folders only. The folder tree in the README says that it holds panels and polls about no feature.
- On 2026-10-22, the `panels\` folder of KitnEssentials had 10 loose files beside 13 panel folders.
- If a panel round later uses the folder of a poll, the tool does not write the `# Panel` head of the ledger. The tool writes that head only when it makes the folder. Nothing reads the head, and the tool has no lines left in its limit.
- The tool did not change. We did not add a test, because the change is to prose only.

## v0.1.44 (2026-10-21)

The block of an Opus or Fable round can now show how long the agent ran. Before, it showed the minutes since Claude prepared the round.

- `round collect` has a new option, `--ran-ms`. Its value is the `duration_ms` from the notification of the agent. With it, the block shows the run minutes, and the record keeps the run seconds. Without it, the block shows the minutes since prepare, as before.
- The debate skill tells Claude to pass the `duration_ms` of the notification that brought the reply of the round.
- We did not see the notification of a resumed agent. So we do not know if its `duration_ms` counts only the resumed run.
- The tool does not refuse a value below zero. Claude copies the value from the notification, and the tool has no lines left in its limit.
- To stay in its line limit, the tool adds `--degraded` and `--close-minor` on one line. These options did not change.
- A new step in a test checks the label and the seconds in the record. It failed before the change.

## v0.1.43 (2026-10-21)

Claude no longer ends replies with the first line of an old block. The debate skill no longer asks for that line. Only the Stop hook asks for it, after Claude Code loses a post.

- In 0.1.42, the debate skill told Claude to end a turn with the first line of a block. This applied when the turn posted the block before a tool call. Later turns were not to repeat that line. On 2026-10-21, one session under 0.1.42 still repeated the first line of one Fable last look. It ended 11 replies in 11 later turns with that line. It repeated the first lines of earlier blocks in the same way.
- We removed the rule from the debate skill. The README row of the hook no longer describes it.
- The hook did not change. When Claude Code does not save a post, the hook sends the turn back once. Claude then replies with the first line of the block only. On 2026-10-17, Claude Code did not save 4 of 9 posts made before a tool call.
- One rare case can now post a block two times. Another plugin's Stop hook sends the turn back, Claude posts a block in that turn, and Claude Code does not save the post. We did not change the hook for this case.
- We did not add a test, because the skill has no rule left to check.

## v0.1.42 (2026-10-18)

Claude no longer ends every reply with the first line of an old block. Only the turn that posts a block ends with that line.

- In 0.1.39, the debate skill told Claude to end a turn with the first line of the newest block that the turn posted. On 2026-10-18, one session read this as the newest block of the session. After the hook sent a turn back once, 12 replies in later turns ended with the first line of the same Fable last look. No turn after it printed a new block.
- The debate skill now applies the rule only to the turn that posted the block. If the newest block of a turn came before a tool call, the last reply of that turn ends with its first line. Later turns never repeat that line, because one saved copy of it lets the hook pass.
- The README row of the hook says the same.
- To keep the skill text in its word limit, we removed three phrases that the text near them already says. No rule changed, and no limit changed.
- We did not add a test. A test cannot see the words that Claude writes in a reply. A hook can only send a turn back, and that adds one more reply.

## v0.1.41 (2026-10-18)

The build skill no longer uses a stash. A red run and a redispatch now copy the files aside, so the session has no stash to drop.

- In a red run, the session copies each file of the task, except the tests, to the feature folder under its repository path. It records a hash of each file first. The script stops on any error, so a failed copy stops it before the session writes over a file. Only a failure of the checks does not stop the script, because the red run expects that failure.
- The session then writes the version of the head over each file, with `git cat-file --filters`, or removes a file that the task created. This command keeps the line endings of the checkout.
- After the checks, a `finally` copies the files back. The session stops if a hash is not the same as before.
- Before a redispatch, the session copies the files of the task that `git status` names, unstages them, and writes back the version of the head. Files that are not in the task stay as they are.
- The finish no longer drops stashes, and the README no longer lists them.
- We tested each step in a scratch repository, with CRLF and with LF checkouts.

## v0.1.40 (2026-10-18)

The doctor now compares agy with its latest release. It also orders versions correctly, and a bad quota answer no longer stops the pre-flight.

- The doctor reads the latest agy release from the banner of the agy updater. In `lanes.toml`, the new key `latest_after` names the text right before the version. For agy, this text is `Stable Version: `.
- If the answer does not hold that text, the row adds `latest unknown`. The doctor never takes some other number from the page as the release.
- An agy that is older than the banner version gets the amber line, as the other CLIs do. On 2026-10-17, `agy update` took agy from 1.2.16 to 1.4.2, the version that the banner showed. The note in 0.1.37 that agy had no source that we can trust was wrong.
- Version parts that are not there count as 0, so 2.2 and 2.2.0 are the same release. Before, the doctor showed 2.2 as behind 2.2.0.
- A version with a `-` part, such as `0.164.0-alpha.2`, now comes before the same release without it. Before, the doctor showed it as current. The amber line now shows the version as the CLI prints it.
- The quota read of the pre-flight now reads the answer, parses it and makes its text inside its 10-second limit. An answer line longer than 1 MiB counts as no answer.
- If the quota answer is bad, late or too long, the quota line shows `unavailable`, and the pre-flight goes on. Before, an answer with the wrong shape stopped the pre-flight with an error.
- When the tool stops a CLI that it started, an error no longer stops the tool, and each wait ends after 10 seconds. This also applies to a round or a build that runs past its time limit.
- The latest-release lookup and the quota read now end at their deadline, also when their reader starts late.
- We merged the import lines of the tool and of two test files to make room. No budget changed.
- We made each new test fail once on the mistake that it answers.

## v0.1.39 (2026-10-18)

The Stop hook no longer makes Claude post a block twice. Claude now repeats the first line of a block at the end of the turn.

- Claude Code does not always save a reply that comes before a tool call. On 2026-10-17 it lost 4 of 9 posts of a block. Each time, the hook sent the turn back and Claude posted the block again.
- The debate skill now tells Claude what to do when it posts a block before a tool call. Claude ends the last reply of the turn with the first line of that block, as the tool printed it.
- The hook already reads the last reply of the turn, so that line lets the turn end.
- When the hook sends a turn back, its message now covers a block that Claude already posted in that turn. Claude then replies with the first line only.
- The hook test checks the new message. We made the test fail on the old hook first.

## v0.1.38 (2026-10-17)

A new hook makes Claude post the round summary or the pre-flight block before the turn ends. The tool prints these blocks for you, and sessions often did not post them.

- At the end of each turn, the new Stop hook reads the transcript. It finds the newest block that the tool printed above a line that starts with `next: post the block above`.
- If no later reply from Claude holds the first line of that block, the hook sends Claude back once. The reason names that line and tells Claude to post the block as it is.
- Text that Claude only thinks, or sends to an agent, does not count as a post.
- The hook sends a turn back only once, so it cannot loop. If it hits any error, it prints nothing and the turn ends as before.
- On 2026-10-17 a session sent the Sol round 1 block to the author and did not post it. On 2026-10-04 sessions posted only 4 of 18 summaries.
- We removed extra lines first. Then we raised the budget of the hooks script to 80 lines. The tests budget rose by 30 lines, to 1,547.
- `evals/tests/test_hooks.py` holds the new tests. We made each test fail once on the mistake that it answers.

## v0.1.37 (2026-10-17)

This release makes the doctor table easier to read, and it shows when a CLI is out of date. Before, a CLI that answered showed green, also when a newer release was out.

- The table has two groups. The Claude Code group shows the plugin install, the Claude Code CLI and the config. The config row now shows `ok` when it passes.
- The Lane CLIs group shows one row for each CLI. Each row names every lane that the CLI serves, with its model and effort. Astra and Sol share the codex row.
- The worktree rows come last, under the name Worktrees, when there are any.
- The doctor now asks a source for the latest release of each CLI. A CLI that is behind gets an amber line under its row with the two versions. The table then ends with a line that tells you to run `/parsec:doctor update`.
- A lookup stops after 5 seconds in all. An answer longer than 1 MiB counts as no version. If a lookup fails, or if its answer is not a version, the row adds `latest unknown` and keeps its colour. A failed lookup never turns a row red.
- Each lane names its source as `latest` in `lanes.toml`. Claude Code and codex use the npm registry. Kimi and Muse use the feeds that their own updaters read. The agy CLI has no source that we can trust, so its row stays as before.
- On 2026-10-17 the old table showed Claude Code 2.1.288 and codex-cli 0.159.2 as green. The latest releases were 2.1.302 and 0.163.0.
- The tool budget is now 1,278 lines and the test budget is now 1,517 lines. You chose to raise them for this release and to look at them again later.
- The help for `remove-worktree` and the README now name every worktree that it removes, not only review worktrees.

## v0.1.36 (2026-10-17)

This release tells the build skill how to remove a worktree. The git command for this leaves a linked folder behind, so the worktree folder stays on disk.

- The build skill now removes its own checkout with the tool's `remove-worktree <checkout>`, from outside that checkout. The tool removes the links first, so the files that a link points to stay. The session removes a worktree that it makes for a review or a check in the same way.
- The setup skill now proposes a docs root next to the worktrees folder. It no longer proposes a `docs` folder in the repository.
- A test in a scratch repository showed the problem. After `git worktree remove`, the worktree folder stayed and held only the ignored link.

## v0.1.35 (2026-10-17)

This release tells you to keep the docs root outside the repository. In the desktop app, a session in a worktree cannot use its file tools to write in the main checkout. So a reviewer agent could not write its reply there.

- The pre-flight for the Opus and Fable seats now fails when three things are true. The desktop app runs the session, the session's own folder is a worktree of the project, and the docs root is in the main checkout. The message tells you to move the docs root. The pre-flight lets a session in a terminal, or a desktop session in the main checkout, continue.
- The setup skill and the README now show a docs root outside the repository, next to the worktrees folder, and give the reason.
- A live test in a KitnUI worktree session showed this. A write to a folder outside the repository worked, and so did a write by the Fable reviewer. The guard refused a write to the main checkout.

## v0.1.34 (2026-10-16)

This release makes the last two cuts of the prose trim. The prose is 21 words shorter, at 11,857 of 12,000. The version badge in the README now shows the latest release.

- The Fable model note now gives the 2026-09-22 check of the installed agent. Before, it said that this check was still to do.
- The setup skill no longer points to a list that is not in the plugin. That list was for the move from the old plugin, and the move is complete.
- A Fable poll checked the two cuts before the commit.

## v0.1.33 (2026-10-16)

The prose is 116 words shorter, at 11,878 of 12,000. The build skill is at 1,578 of 1,600. This gives room for the next batch of rules.

- Twelve cuts remove repeated text, old item numbers, one version note and extra words. Each cut keeps its rule, condition and dated measurement.
- The setup skill shows the pre-flight text for no rubric as the tool prints it.
- A Fable poll checked each cut before the edit. It kept one rule about stashes and made two cuts smaller. The Opus pre-review kept one version note that dates six agy facts.

## v0.1.32 (2026-10-16)

This release adds the batch H rules from field audit 4. A spec now lists each claim that nobody ran, and the session probes it before the build. The tool refuses a spec with a long decision summary or an appended change log.

- `round prepare` and `round run` refuse a round when `spec.md` has a decision summary of more than 150 words. In field audit 4, only 4 of 28 summaries kept to 150 words. Three phases posted 545 to 636 words for approval.
- They also refuse a `spec.md` with a `##` line that starts with Amendment, Change log, Change record or Questions from. A section number can come first, as in `## 8. Amendment`. Up to three spaces can come before the hashes, as Markdown allows. Four specs carried about 2,290 lines of such logs into each round.
- The spec template has a new part, "Claims to probe". Each claim has a status word: open, held, refuted or waived. The task list waits until no claim is open.
- Driver rule 7 tells the session to probe a claim about game or API behaviour before it builds on it. The session first reads the source or asks the API checker. A probe that needs the game goes to you as numbered steps, with the macro and the expected output.
- In bounded work, a small change that a reader can judge from the diff alone can pass the gate with no cross-vendor round. It has 20 or fewer changed lines in 2 or fewer files, and test files count only for lines. It adds or changes no API call, hook or event handler, and does not change when code runs. No Opus pre-review round finds a Critical or Important issue. The driver writes the reason in the ledger, and the Fable last look still runs. A Critical or Important issue in that last look makes the change a full gate again.
- Bounded work becomes architectural when it changes how a feature works, or after two fixes of one symptom fail the smoke test. The session checks a class that a handoff gives, and never copies it.
- A fix for a symptom seen in game passes `--reference` when its module is a port. Its gate summary says that the PASS covers the code, not the symptom. The smoke decides.
- A commit after the pre-review starts the gate again, unless it is a gate fix or the version bump. The Fable last look reviews the bump. A rebased head keeps the PASS only when its patch id is the same and the checks pass on it. The session sees each Gemini task with a test fail before it passes, with a named stash.
- A change that needs several commits is several tasks. A codex 429 gets one rerun after 5 minutes, and a fresh pre-flight checks an "out until" date before anyone acts on it. A relay from a peer session, or an approval for another scope, is only a heads-up. After the merge, the session drops its stashes, or lists them for you. A worktree that the session made for a review or a check goes when that step ends.
- The budgets did not change. To make space, we removed a tool helper with one caller and merged four pairs of test lines.

## v0.1.31 (2026-10-16)

This release fixes eight tool problems that field audit 4 found. The doctor now shows Claude Code, and its update option updates it.

- `round prepare` and `round run` refuse a brief that has a part 3 but no `## <n>. Final check` part. In one KitnEssentials phase, four design briefs stopped at part 6, and three of those rounds gave no verdict.
- The summary reads more IDs of findings: `Sol R3 F1 / Astra R3 F2`, `api-validator t2-7 1`, `api-validator r1-2`, `api-validator V5-3` and `api-validator 15 M1`. It does not read a sentence such as "There are 2 Important findings". Over all earlier replies, the `?` bullets go from 256 to 184.
- `round prepare` prepares again an Opus or Fable round that nobody collected. It renames the old folder `.dead<k>` and tells you so. It still refuses a CLI round that nobody collected, because that round can still run.
- `round run` prints its warnings when the lane starts. The evidence warning now fires unless a `--file` has a name like a gate log (gate, check, test or `.log`).
- The "post now" line comes after the summary block and gives the number of warnings above the block. The stale-version notice is the last line, and it starts with `stale:`. A filter such as `sed -n '/^###/,$p'`, `tail` or `grep -v "^warning"` keeps both lines.
- The pre-flight shows 🟡 when a quota window has less than 20% left, and 🔴 when it has less than 10% left. These colors do not stop the round. The session posts a pre-flight with low quota at once.
- In `build run`, each docs-root file that the Files field of the task names must change. Before, code edits were enough, so two tasks passed without their smoke-file steps. The Files reader also reads list items at the start of the line, `**Files**` with no colon, and lines that wrap with no indent.
- `round close --kind` accepts only `panel`. A blind panel reply gets no "no counts line" warning. When the reviewer wraps a title onto a second line that starts with a lower-case letter, a digit or "(", the bullet ends with "…". The summary does not add "…" when the first line ends with a mark such as a backtick, ")" or ".". The summary removes a "carried" prefix from the title. The minutes of an Opus or Fable round show "since prepare".
- The compaction hook counts a Skill call as a parsec launch only for a skill in `skills/`. So a `parsec:doctor` Skill call does not send the rules again.
- The doctor has a Claude Code line from `claude --version`. It is red when the call fails. `doctor --update` runs `claude update` first.
- The budgets did not change. To make space, we removed duplicate code: two items in the tool and seven checks or setups in the tests.

## v0.1.30 (2026-10-16)

parsec now has two hooks. After a compaction in a parsec session, Claude gets the driver rules and the ledger template again. The plugin refuses a dispatch of a parsec agent that sets a model.

- `hooks/hooks.json` holds the two hooks. Each hook runs the new script `tools/hooks.py`. A new budget test keeps the script at 60 lines or fewer.
- After a compaction, the first hook reads the transcript. If the session started a parsec skill, the hook tells Claude to read the skill, the ledger and the notes again. Then it prints `templates/driver-rules.md` and `templates/ledger.md` in full. In a different session it prints nothing.
- In field audit 4, the session read the rules again after only 2 of 31 compactions. The ledger template holds the clock rule, and the old list of files to read again did not include it.
- The second hook refuses an `Agent` call when the agent name starts with `parsec:` and the call sets `model`. The reason tells Claude to dispatch again without a model. Three backup builds ran on Sonnet because a dispatch set `model`.
- If a hook cannot read its input, the transcript or a template, it stops and prints nothing. Claude Code then continues without the hook. `disableAllHooks` in your settings turns the hooks off.
- Each hook command ends with `exit 0`. So if Python cannot start the script, the hook does not block an `Agent` call. A bad line in the transcript does not hide a later skill launch.
- `evals/tests/test_hooks.py` holds the new tests. We made each test fail once on the mistake that it answers.

## v0.1.29 (2026-10-15)

The budget test does not count the notes of the Muse and Kimi lanes now. A session reads these notes only when that lane runs.

- `evals/tests/test_budget.py` does not count `models/muse-cli.md`, `models/muse-wonder-full.md`, `models/kimi-cli.md`, `models/kimi-k3.md` and `lanes/kimi-reviewer.md`. The prose count goes from 11,933 to 10,895 words of the 12,000.
- `CLAUDE.md` has a new rule for work on parsec. When a rule that we wrote as prose fails again, it gets a tool refusal or a test. The new check must fail on the mistake that it answers. The evidence is field audit 4: after a compaction, the session read the rules again in only 2 of 31 compactions.

## v0.1.28 (2026-10-12)

Muse Wonder Full from Meta is now the backup review lane. The driver asks you before it uses Muse when codex is not available. Kimi stays as a lane that you name.

- `round run --lane muse` runs `muse exec` of Muse Code 1.4.6 with the model `muse-wonder-full-1.0` at the effort `high`.
- A Muse round has no write tool, no shell and no web tool. It does not load the rules files of the project or your own Claude rules.
- Each Muse round sets contributor mode to off, so Meta does not use the reviewed code to train its models.
- The tool removes `META_API_KEY` from each Muse round and from the Muse version calls of the pre-flight and the doctor table. That key comes before the account login, and Meta bills each request. For these calls the tool also sets `MUSE_NO_AUTO_UPDATE=1`, so that Muse does not update itself during a debate.
- The tool makes the session ID and gives it to `--session-id` on round 1 and on each later round. It reads no ID from the output.
- The pre-flight and the doctor show the Muse version, the model and the effort. They also show if `~/.config/muse/auth.json` is there, because Muse has no command that shows the login.
- `doctor --update` updates Muse with `MUSE_SYNC_UPDATE=1`.
- The config key `kimi_substitution` changes to `backup_substitution`. With only the old key, the driver asks you before it uses Muse.
- New model notes: `models/muse-cli.md` and `models/muse-wonder-full.md`.

## v0.1.27 (2026-10-09)

The author agent now asks for a prompt cache that lasts one hour. Before, its cache lasted five minutes, so a resume after a longer pause wrote the full context again.

- The frontmatter of `agents/author.md` sets `experimental.cacheTtl: 1h`. No other agent changes.
- In the KitnEssentials sessions, 424 resumes of the author came after a pause of more than 5 minutes. 394 of them came within 60 minutes. Each of them wrote the full context again, with a median peak of 411k tokens. With a cache of one hour, such a resume reads the cache.
- Claude Code 2.1.248 or later reads the field. Claude Code does not use the hour while the subscription uses usage credits, or when `FORCE_PROMPT_CACHING_5M`, `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` or `subagentPromptCacheTtl` sets a different value.

## v0.1.26 (2026-10-08)

A round summary now shows the name of more review results. The task brief and the success test of a build now read more of the task list.

- A summary showed `? · Minor:` with no text when a reviewer wrote a result from an earlier round in a different shape, for example `Opus F1 (...)`. The tool now reads a result name with its source, for example `Opus F2 · Minor:` or `api-validator 2 · Minor:`. The brief tells the reviewer to give each result that it counts a line of this shape. A result that the tool cannot read now names its reply file. With the old tool, 51 replies of KitnEssentials had a `?` result.
- `build run` now reads the paths on the indented lines below the Files line of a task. Before, a task that changed only the smoke file failed the success test, for example task 5 of the KitnEssentials phase ap-8. The junction of `dev/docs` was not the cause.
- `task-brief` now adds an appendix to the brief when a step of the task names it, for example `Appendix A`. A `#` title now ends a task.
- A task that copies or writes a binary file, for example an image, goes to the backup implementer. Gemini runs no command.
- The prompt to Gemini now names the checkout. In two builds in a worktree, Gemini tried to read a code file in the primary checkout, and agy refused it.
- `round prepare` now adds to the package each file in the feature folder that the brief names, for example `gate-zero.md`. A path to a file in a different folder still gives a warning. Before, the tool gave only a warning, and 26 rounds of KitnEssentials did not get the file.

## v0.1.25 (2026-10-04)

The tool now gives each round summary ready to post, and tells the session to post it at once.

- Each result in a summary shows `→ **Answer:** pending`. Before, the line was empty for the session to fill in. On a FIX round the session must not answer a result that goes to the author, so it often did not post the summary. In the phases 2 to 4 of the KitnEssentials Afterparty programme, the sessions posted 4 of 18 summaries.
- Above each summary, the tool prints a line that tells the session to post the summary now, before any other step.
- The session does not post a green pre-flight alone now. The tool keeps it and shows it in the next summary of that lane. The tool tells the session to post each other pre-flight, for example a failed pre-flight.
- `summaries.md` keeps each summary without the answer lines.

## v0.1.24 (2026-10-04)

A task that changes only files in the docs root no longer shows as failed when its Files line has no list mark.

- `build run` found the files of a task only on a line that starts with `- **Files**:`. Authors also write `**Files**:`, `- **Files:**` and `**Files:**`. With such a line the task named no file. Then a task that changed only a file in the docs root failed the success test, although the edit was correct.
- This occurred in task 2 of the KitnEssentials phase ap-2. The junction of `dev/docs` in the worktree was not the cause.
- Now `build run` reads all four forms. The tool can only find more files than before, so a task that passed still passes.

## v0.1.23 (2026-10-04)

A task now gets its full brief when it shows a Markdown title line in a code block.

- `task-brief` stopped a task at a line that starts with `## ` in a fenced code block. Examples are a line of a `.toc` file and a line of a smoke file. The implementer then got only a part of the task. This occurred in eight briefs of KitnEssentials. Now the tool ignores the lines in a fenced code block when it finds the sections.
- The same rule applies to three more parts of the tool. They are the Files field of `build run`, the rubric sections of the pre-flight and the insert point of a review brief.
- The task list template tells the author to put a longer fence around a fence. An indent of three spaces or less does not keep a fence open.

## v0.1.22 (2026-09-30)

The Sol lane now uses GPT-6.1 Sol. This is the default reviewer from other companies.

- The Sol lane runs `gpt-6.1-sol` at high effort. Before, it ran `gpt-6-sol`. The id works on codex-cli 0.159.2.
- OpenAI has no guide for prompts to GPT-6.1 Sol yet. The model note records this. It also records the results of the first test and the default effort values.
- The measurements of GPT-6 Sol stay in the note, marked as not yet measured on GPT-6.1.

## v0.1.21 (2026-09-28)

The rules now protect the words and decisions of Brandon when another session acts for him. The rules come from the audit of the Groundhog Key programme.

- A delegator quotes the words of Brandon as he typed them and marks its own words. It decides only what his words give it, and only for the phase that he names. The ledger and the finish report show each such decision as the decision of the delegator.
- Brandon can let a delegator approve a spec. His go-ahead words can also skip his own read of the spec. Neither choice skips the design debate or the Fable design look. If Brandon did not approve the spec himself, the finish report includes its decision summary.
- A fix in the diff gate that changes what the feature does waits for the answer of Brandon.
- Each review result that goes to the author asks for a fix at every site of its class. A fix by the session in bounded work does the same.
- The finish report lists each open item that Brandon did not decide, each site that stays open and each delegated decision.
- The ledger has shapes for relayed words, delegated decisions, a Minor fix by the session and a skipped read of the spec. The head is the one place for the base.
- After a compaction, the session reads the rules, the skill and the ledger again.
- The model notes use the numbers from the audit.
- `round prepare` gives no warning for a bare file name when the code has a file of that name in a subfolder.
- The prose limit is now 12,000 words, on the word of Brandon. The prose is 11,205 words.

## v0.1.20 (2026-09-28)

The prose is 79 words shorter, at 10,904 of 11,000. This gives room for the next batch of rules.

- Twelve cuts remove text that another file already holds, old history and extra words. Each cut keeps its rule, condition and dated measurement.
- A Fable poll checked each cut before the edit. It kept one reason that makes a rule clear, and it corrected one note.

## v0.1.19 (2026-09-28)

The tool takes the fixes from the third field audit, of the 16 phases of the Groundhog Key programme.

- The tool also adds each round summary to `summaries.md` in the feature folder. The finish report includes this file, so Brandon can read every round in a phase that a delegator runs. In the field, 68 of 153 summaries went to the chat, and no delegator got one.
- The summary bullets keep the backticks in a title. A long title stops at a word and closes an open code span. When a Fable look counts findings from other lanes, the tool keeps the bullets that it can read. A `?` bullet shows each of the others. The answer slot has no angle brackets, because Monitor changed them to `&lt;` and `&gt;`.
- The package holds `notes.md`. `round prepare` and `round run` give a warning when the brief names a file that the package and the code do not hold. They also give a warning when a gate round gets no evidence file other than replies. In the field, reviewers could not find `notes.md` in three phases, and gate logs went in as evidence in 4 of 16 phases.
- The tool adds the CONTINUITY question to each resumed round. Before, a brief made from an earlier brief lost the question in one phase.
- The lane line says that `rg` is not on the path of the sandbox. Sol read the old words as a fact about the project four times.
- Each record keeps a hash of the reply. `round collect` gives a warning when an earlier reply changed after its collect. In one phase, the author wrote over the reply of Sol.
- The success test of `build run` accepts a change to a docs-root file that the Files field of the task names. In the field, a task that changed only the smoke file failed the test.
- The prose is 6 words shorter, at 10,983 of 11,000.

## v0.1.18 (2026-09-28)

The prompt for the Gemini lane tells Gemini to find text with its own search tool.

- The last sentence of each agy prompt now names the `grep_search` tool of agy as the way to find text, and not a command. In the field, 4 of 232 build runs stopped because Gemini tried a `Select-String` search as a command, which print mode does not permit. The backup implementer then built each of these tasks.
- In three probe runs with the new prompt, Gemini made each edit and tried no command. It read the file with `ViewFile` and did not use `grep_search`. No field run has measured the effect of the prompt yet.
- The prose is 21 words longer, at 10,989 of 11,000.

## v0.1.17 (2026-09-28)

The Gemini lane can read and edit the files of a feature in the primary checkout when it builds in a worktree.

- `build run` gives agy the docs root as a second workspace folder when the docs root is not in the checkout. Before this change, agy did not let Gemini read a spec or a local smoke file by its path in the primary checkout. The task then stopped with no edits, and the backup implementer built it (KitnEssentials, 2026-09-27).
- An edit in the docs root, such as a step in the smoke file, is not in a git diff. The build skill tells the session to open the file.
- The agy note gives the refused reads, the probes on agy 1.2.10 and one more try of `RunCommand`.
- The prose is 133 words longer, at 10,968 of 11,000.

## v0.1.16 (2026-09-26)

The skills, templates and model notes take the rules from the second field audit. The tool sorts the round summary by grade.

- The driver gives each problem to the author with its evidence and names no fix. A code fix by the author covers each place of the same pattern, or names the places that stay open for Brandon.
- The decisions of Brandon stay with him. No project rule or handoff takes one for him, and a delegator sends each "Needs you" and each spec review to him. A brief lists a residual without his words as open.
- The decision summary of a spec names each follow-up that the design makes. After approval, the author writes the approved decisions into the summary.
- The driver sends a plugin agent with no `model` value, so the agent uses the model that its file names.
- A hand ledger line takes its time from `date` or `Get-Date` in the same command. The ledger template has a shape for a spec approval and a shape for a ride on the triage of a reviewer.
- Before each new dispatch of a build task, the session puts the writes of the failed try in a stash. A difference of whitespace only does not go to a second dispatch. The session removes it and notes it in the ledger line of the task.
- The model notes give the numbers from the field. The agy note names `silent auth succeeded` as the login line.
- The round summary shows the Critical problems first, then Important, then Minor.
- The prose is 95 words longer, at 10,835 of 11,000.

## v0.1.15 (2026-09-25)

The tool now adds the insert to each brief and prints the full round summary. These changes come from the second field audit.

- `round prepare` and `round run` add the insert for the kind of round at the end of part 2 of the brief. The driver writes only the shared text. A resumed question to the same agent and a brief with no part 3 get no insert. The tool refuses a brief that already has an insert.
- The tool prints the round summary with one bullet for each problem that the reviewer found. When these lines of the reply do not agree with its counts line, each bullet shows `?`, and the tool gives a warning. The tool also gives a warning when a reply has no counts line.
- The `VERDICT:` line must be the last line of the reply. Before this change, a reply with text after its verdict line gave a verdict. When the last line is not a verdict line, the tool gives a warning to run the round again on the same session.
- The warning for an old tool version says that the skills stay old until a new session starts. It gives the path of the new tool.
- For a round with no reply, the ledger line says `no reply`.
- The page size for `diff.patch` agrees with the limit of the Read tool.
- `verify --record-amendment` stops while a round has a package but no record.
- The brief template asks for one line for each problem and names `.parsec/context.md`.

## v0.1.14 (2026-09-24)

The Kimi lane works on Kimi CLI 2.1.1. The tool now reads a Kimi verdict that starts a reply block.

- Kimi starts each reply block with a bullet. The tool removes the bullet before it reads a `VERDICT:` or `CONTINUITY:` line. Before this change, such a line read NONE.
- `doctor --update` runs `kimi update -y`. Without `-y`, Kimi asks for a yes, and the doctor cannot answer.
- The Kimi CLI note gives the measurements on 2.1.1. The weekly Kimi quota stopped one case of two rounds at once, so that case has no measurement on 2.1.1.

## v0.1.13 (2026-09-23)

The skills, templates and model notes are shorter by about 260 words. No rule changed.

- A rule that two files stated now lives in one file, and the other file points to it when its reader needs the pointer.
- The model notes lose old history and stale lines.
- The debate skill now says that for bounded work the session makes the feature folder and writes the ledger head before the first diff round.

## v0.1.12 (2026-09-23)

The Gemini build lane works again with a relative checkout path. Each round now prints the first lines of its summary.

- `build run` gives agy the full path of the checkout. With `--checkout .` agy did not find the workspace and did not read the files.
- `round run` and `round collect` print the title line and the counts line of the round summary. Each brief asks the reviewer for one counts line.
- The debate skill says that a reference outside the reference folder goes in as a `--file` evidence file. Item 10 of the list is closed.
- The skills and templates are shorter: a rule keeps the date of its failure, and the full account stays in the notes.

## v0.1.11 (2026-09-23)

The spec and the task list are shorter to review and easier to build. The tool now records the second question to Opus or Fable as a resume of the same agent.

- Each spec opens with a decision summary of 150 words or less. The driver posts it in chat. Brandon reviews the spec before the task list, also when the handoff gives the go.
- The task list uses one edit format: a quoted anchor line, then the new text. Each task has a list of checks and its own commit.
- The author rewrites each section that a review result changes. Then the author checks the summary, the goal and the behaviour again.
- The ledger template gives one shape for each decision, waiver, owed look, gate result and smoke test. A hand-written line has 200 characters or less. The tool refuses a reason that has more than 130 characters.
- The setup skill is the one home of the feature folder. All the files of a feature stay in that folder.
- `round collect --agent-id` records the agent of an Opus or Fable round. `round prepare --resume` records the next round as a resume of that agent and checks the ID against the last record. Without it, an Opus or Fable round starts fresh.
- The model notes are shorter by 314 words. The Fable note names the design look.
- The readme and the project rules now say that the final PASS can also name the commit of a "fix now" Minor.

## v0.1.10 (2026-09-23)

Each review brief now tells the reviewer what is final, what changed and what to check. Fable also reviews the plan before the build.

- The context file of each round starts with the read and run rules of its lane. Sol and Astra can read with shell commands. Kimi, Opus and Fable use their file tools only.
- A diff gate round of a feature with a design gets the spec, the task list and the list of amendments.
- The brief template has a record part. It lists the settled points, the accepted residuals and the answer to each result of the last round. Each claim has a number.
- The new last-look insert serves the two Fable looks. In the last look, Fable sorts each open Minor result into "fix now" or "ride".
- The debate skill adds the Fable design look after the design debate. The session closes a round on Minor results only when the reviewer gave each open result the grade Minor.
- The driver rules let a command that ends in less than a minute run in the foreground with a timeout.
- A diff, pre-review or last-look round makes no panel folder. The "already collected" message names `round run` only for a CLI lane.

## v0.1.9 (2026-09-23)

Opus and Fable review the correct commit. The doctor and the pre-flight are easy to read on a phone.

- `round prepare` makes a review worktree at `--head` for Opus and Fable, as `round run` does for the other lanes. `round close` removes it.
- The tool changes `--base` and `--head` to full commit IDs before it starts a round.
- A last look on a lane other than Fable is a degraded stand-in. A Fable last look on the same head replaces it.
- The doctor compares the installed copy with the source repository, not with the cache. It shows a colour on the install line and on each lane line.
- Each command warns you when you have a newer parsec than the one that runs.
- The pre-flight shows a colour, the feature and one bullet for each check. It also checks `--feature`.
- `--feature` can start with the docs root.
- `round prepare` shows the path to the brief. The context file gives the name of each evidence file.
- The tool budget is 1,250 lines. The prose budget is 11,000 words.

## v0.1.8 (2026-09-23)

Round summaries are easy to read on a phone. A mistyped panel name makes no folder.

- The debate skill gives a new shape for the round summary. The title shows a colour and the verdict. One line shows what needs Brandon. Each result of the review has one bullet with its answer. Do not put the summary in a code block.
- The five-round limit counts the rounds of one lane and one kind.
- Only `round prepare` and `round run` make a panel folder, and only for round 1. They make the folder after all of their checks.
- `round prepare` and `round run` check the evidence files, the commits and the design files before they write anything. They refuse an evidence file in the round folder that a rerun moves. `round run` also finds the CLI before it writes anything.
- If you did not collect a round, the tool tells you to collect it. It does not tell you the next round number.
- The prose budget is 10,200 words.

## v0.1.7 (2026-09-22)

Each lane now counts its own rounds of a kind from 1. A first diff round is round 1, not the next number of the feature.

- `round run` and `round prepare` refuse a round number that is not the next one for that lane and kind, and name the correct number.
- A round with no verdict runs again under the same number.

## v0.1.6 (2026-09-22)

The Gemini lane is now the implementer, and the Opus agent is the backup implementer.

- The agent `implementer` is now `backup-implementer`. The build skill sends it the same tasks as before.
- The skills, model notes, templates and README use the new names.

## v0.1.5 (2026-09-22)

The design skill is now the brainstorm skill. Say "brainstorm" to start a feature.

- The skill folder, its name and every reference to it use `brainstorm`.
- The review kind `design` keeps its name, so round folders and commands do not change.

## v0.1.4 (2026-09-22)

The fourth round's findings. A build in the main checkout works when git tracks the docs root.

- The build's status and line endings checks skip a docs root inside the checkout, absolute or relative, never the whole checkout.
- `round run` checks the config's lane before it makes a panel folder.
- Tests for a deleted file, a failed `ls-files`, the quota reader's early return and a build in the main checkout.

## v0.1.3 (2026-09-22)

The findings of the second and third rounds, fixed the same evening.

- `round run` refuses a config `codex_lane` that is not a lane before it writes anything.
- The build's status checks exclude only the round, build and panel folders under the docs root, absolute or relative.
- A file that the work tree lost does not count as a flip; a failed `ls-files` now fails the check.
- The quota probe stops at the first answer and ends its process tree; the doctor names every lane an update serves.
- The pre-flight's rubric line counts rubric files, not sections. Tests for each, and for the record before the ledger line.
- A round that lost its review tree collects as NONE; `round prepare` needs its seat.
- `round close --kind` takes only the known kinds; a file with no line break yet is no flip.

## v0.1.2 (2026-09-22)

Fifteen reviews of the plugin found these the same day. The tool now reads the config's codex lane, the doctor fails without a config, and the build guards hold under every git setting.

### Tool

- `round run` takes the config's `codex_lane` without `--lane`, `round prepare` still names its seat; the setup skill named the key and nothing read it.
- The line endings check compares the work tree before and after the build, so it holds under `autocrlf` and on renamed or quoted paths.
- `build run` refuses a dirty checkout and an empty `--head`, and a capped run names its reason.
- The doctor exits 64 without a config, prints a login line for every lane and runs one update per CLI. A rubric file that does not exist fails the pre-flight.
- `--feature` cannot leave the docs root; `round close` matches whole worktree names; the round's record outlives the ledger line.
- The quota read has a deadline and always ends its child; an unknown `doctor --lane` exits 64; an Opus last look carries the Opus name.

### Prose

- The author, never the session, writes and answers; skill command examples carry every necessary argument; brief rules have one home.
- Every cited model-note line carries its date.

## v0.1.1 (2026-09-22)

The seats and lanes settled by the day's measurements, and six guards, each named after a failure seen that day.

### Seats and lanes

- Opus 5.5 holds the author, pre-review and implementer seats; the session always dispatches the author.
- GPT-6 Sol is the default codex lane, Astra the alternate by name. A new id refused on an old CLI wants the update, not an entitlement.

### Guards

- `build run` takes `--head` and refuses a checkout at any other commit; the lane never checks.
- After a build, a modified file whose line endings flipped fails the task.
- A panel round no longer needs `--head`; it takes the primary's HEAD.
- The author never reopens a question the notes answer, and quotes an anchor as a whole line.
- The doctor's STALE line says what to do: bump the version, then update the plugin.
- `.gitattributes` keeps every text file LF on checkout.

## v0.1.0 (2026-09-22)

First scaffold of the plugin that replaces superpowers and the old parallax plugin. Five skills, one Python tool, eight files carried from the old repo, and tests that each stand on a recorded failure.

### Skills

- `design`, `build`, `debate`, `setup` and `panel`, each with one home per rule.
- Templates for the spec, the task list, the brief and its three inserts, the ledger, the driver rules and the implementer contract.

### Tool

- `tools/parsec.py` runs a review round on a codex or Kimi lane and prepares the package for an Opus or Fable lane.
- The same tool collects the record, checks the two design files against the newest record, and slices a task brief.
- It also runs the Gemini build lane, removes a review worktree, and prints the doctor table.

### Carried from the old repo

- The STE checker, the changelog checker, their tests, the Kimi agent file, the licence and the release workflow.
