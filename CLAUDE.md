# Working on parsec

Gotchas for this repo only. The design, with every dated failure behind every rule, lives in Brandon's rethink notes; the plugin's own rules are in its skills.

- **The version bump is the LAST commit before the Fable last look**, so the last look reviews the bumped head and the final PASS names it, or the commit of a fix-now Minor that the confirming question covers. The plugin cache is keyed on the version string in `.claude-plugin/plugin.json` and served a stale install three times (old item 65). After the merge, run `python tools/parsec.py doctor --update` at the repository's root, which refreshes parsec on every installed host and re-trusts parsec's Codex hooks, then check each installed commit against the repo head (the doctor shows it); an installed copy's doctor can be a release behind (the v0.1.66 one refreshes no plugin: it runs `claude update` and the lane updates).
- **`CHANGELOG.md`** holds one `## vX.Y.Z (date)` section per version, newest first, the newest equal to `plugin.json`; `evals/tools/check_changelog.py` runs it through the STE checker, and CI runs both on every push.
- **The family git guard** denies a commit message that merely names a flag such as `-a` (old item 79). Stage by explicit path.
- **Skills name the tool by `${CLAUDE_PLUGIN_ROOT}/tools/parsec.py`**, never a bare path and never by searching (old item 58).
- **Budgets are tests.** `evals/tests/test_budget.py` counts the tool (1,510 lines), the hooks script `tools/hooks.py` (160), the tests (2,015), the frozen checkers (522) and the prose (16,875 words, 2,552 per skill; the Muse and Kimi lane notes are not counted). An addition that would pass a budget deletes something first.
- **A rule that recurs after it was written as prose gets a tool refusal or a test**, and the new check is shown failing on the mistake it answers (field audit 4, 2026-10-15: the re-read after a compaction held 2 of 31 times).
- **Frozen copies.** The two checkers, their allow list, their two tests, `lanes/kimi-reviewer.md` and `LICENSE` are byte-for-byte copies from the old repo; their blob ids are in the rethink's step 5. Do not tidy them.
- **The refuted-sentence rule** is rule 6 of `templates/driver-rules.md`.
- Python 3.12 and PowerShell 7 only.
