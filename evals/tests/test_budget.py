"""The weight budget (step 4 of the rethink; old items 60, 10 and 19: a check that passes when its input
is missing). Fails when a number passes its budget OR when any expected input is missing."""
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SKILLS = ["brainstorm", "build", "debate", "setup", "panel"]
# The Muse and Kimi lane notes (models/muse-*.md, models/kimi-*.md, lanes/kimi-reviewer.md) are read only when
# that lane runs, Muse as the backup and Kimi by name, so they are not counted (Brandon, 2026-10-15).
PROSE = [f"skills/{s}/SKILL.md" for s in SKILLS] + [
    "templates/driver-rules.md", "templates/spec.md", "templates/brief.md",
    "templates/brief-design.md", "templates/brief-diff.md", "templates/brief-lastlook.md", "templates/brief-panel.md", "templates/ledger.md",
    "agents/reviewer-opus.md", "agents/reviewer-fable.md",
    "agents/author.md", "commands/doctor.md", "models/index.md", "models/codex-cli.md",
    "models/astra.md", "models/fable.md", "models/opus.md", "models/sol.md",
    "models/agy-cli.md", "models/neon.md", "models/carbon.md", "CLAUDE.md"]
CHECKERS = ["evals/tools/ste_lint.py", "evals/tools/ste_allow.txt", "evals/tools/check_changelog.py"]


def lines(path):
    assert path.is_file(), f"missing input: {path}"
    return len(path.read_text(encoding="utf-8").splitlines())


def words(path):
    assert path.is_file(), f"missing input: {path}"
    return len(path.read_text(encoding="utf-8").split())


def test_tool_within_1510_lines():
    assert lines(REPO / "tools" / "parsec.py") <= 1510   # any-driver part two, 2026-12-16: Brandon, "A Cut, then raise (Recommended)" (Q-L1), the author command and the doctor on every host, the count left after the cutting pass (was 1,331); Brandon, 2026-11-22: "A Raise to built count (Recommended)", the Trigger regrade (was 1,309)


def test_hooks_within_200_lines():
    assert lines(REPO / "tools" / "hooks.py") <= 200   # full-block posts, 2026-12-21: Brandon, "Yes" to a raise to 200 (was 160); any-driver part two, 2026-12-16: Brandon, "A Cut, then raise (Recommended)" (Q-L2), the Codex and Antigravity readers, no fair cut found, the count left after the cutting pass (was 116); Brandon, 2026-11-25: "Not too worried about the budgets"; the built count of the late-round check, its round-shape guard and its local-drive check (direct-build B12; was 80)


def test_tests_within_2019_lines():
    tests = sorted((REPO / "evals" / "tests").glob("*.py"))
    assert tests, "missing input: the test folder"
    assert sum(lines(p) for p in tests) <= 2019   # any-driver part two, 2026-12-16: Brandon, Q-G1 "A Raise to 2,019 (Recommended)", the Sol diff r1 F1, F3 and F4 cases (was 2,015); Brandon, "A Cut, then raise (Recommended)" (Q-L3), the hook, author and doctor cases, the count left after the cutting pass (was 1,794); Brandon, 2026-12-15: "A Cut, then raise" (Q-B), the any-driver tests, no cut found (was 1,697); 2026-12-02: "A Raise to 1,697", the Neon quota read's fake answer and cases, no cut found (was 1,693); 2026-11-25: "Check for a cut first (redundant/out of date info) and then raise if needed"; no redundant test found; the hook's names-only cases and the report path, R6, R7 and R11 tests, and the Sol diff r1 F2 and r2 F3 cases (was 1,648)


def test_frozen_checkers_do_not_grow():
    assert sum(lines(REPO / c) for c in CHECKERS) <= 522


def test_prose_within_17042_words_and_each_skill_within_2552():
    counts = {p: words(REPO / p) for p in PROSE}
    for s in SKILLS:
        assert counts[f"skills/{s}/SKILL.md"] <= 2552, (s, counts[f"skills/{s}/SKILL.md"])   # any-driver, 2026-12-15: the debate skill's rules for a Codex or Antigravity driver, no cut found, on Brandon's standing word below (was 1,850); chain-minors, 2026-12-03: the ending for an ESCALATE with no blocking finding, after one cut (was 1,846); review-chain, 2026-12-03: the chain rules, after two cuts (was 1,600); Brandon, 2026-11-20: "We can increase any word limits if needed and worth"
    assert sum(counts.values()) <= 17042, sum(counts.values())   # review-cuts, 2026-12-23: the round commands in the debate skill, the minor fix line and the small-change conditions, after a cut of dated asides, on Brandon's standing word for word limits (was 16,885); any-driver part two, 2026-12-16: Sol diff r1 F9, the full tool command in the new skill sections, on Brandon's standing word (was 16,875); the five skills' sections for a Codex or Antigravity driver and driver rule 8, on Brandon's standing word for word limits, the count left after the cutting pass (was 15,973); any-driver, 2026-12-15: the debate skill's driver rules and models/carbon.md, on Brandon's standing word for word limits (was 15,000); Brandon, 2026-11-20: "B, raise to 15,000" (was 12,000)
