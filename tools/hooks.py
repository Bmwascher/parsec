#!/usr/bin/env python3
"""parsec's three hooks, named by hooks/hooks.json as ${CLAUDE_PLUGIN_ROOT}/tools/hooks.py <compact|agent|stop>. Fail open (D4): any error prints nothing and exits 0. Bytes in and out: a Windows text pipe re-encodes ledger.md.
compact: after a compaction in a session that launched a parsec skill, print the driver rule 3 line, then templates/driver-rules.md and templates/ledger.md (field audit 4, 2026-10-15: the reread held 2 of 31 times).
agent: deny a parsec: agent dispatch that sets model (Moving Day phase 10 tasks 16, 19 and 23 built on Sonnet).
stop: send the turn back once while no reply in the transcript holds in full the newest block the tool printed for posting, or another its turn printed (2026-10-04 Afterparty phases 2 to 4: 4 of 18 posted;
2026-12-21: a post written before a tool call can come back as a progress update, a summary; inferred, as 2,728 of 2,819 send-backs got a reply of one line or less),
or, under Claude Code, while a round that round prepare named has its reply.md written and is not collected (2026-11-25 vc-arm0: the driver waited 3 h 51 min on a reply already on disk).
Hosts (any-driver part two): Claude Code, Codex (its rollout, C1 to C3) and Antigravity (its transcript, C6, C7, C13), each read in its own shape and answered in its own."""
import ctypes, itertools, json, os, re, stat, sys   # one line, as in tools/parsec.py (Brandon, 2026-11-25: "Check for a cut first")
from collections import Counter
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent      # never the working directory
BAD = (ValueError, LookupError, TypeError, AttributeError, OSError, RecursionError)   # 2026-10-16 diff pre-review r1 (Opus F2), Sol diff r1: a bad record is skipped, and never hides a later one
PHRASE = "next: post the block above"                # tools/parsec.py ends a round block and a pre-flight with it (POST); test_wiring checks its one copy
REPORT = "report path:"                              # round prepare prints it before an Opus or Fable round's reply.md (tools/parsec.py, prepare); test_inputs_and_preflight feeds that output to this hook
ROUND = re.compile(r"[A-Za-z]:(?:\\[^\\/:*?\"<>|\x00-\x1f]+)*\\rounds\\(?:design|prereview|diff|lastlook|panel)-r\d+-(?:opus|fable)")   # an agent round folder on a local drive, the shape of every field row (probe C6); never a UNC path, which Windows would open over the network
REL = re.compile(r"[\w.-]+\\rounds\\(?:design|prereview|diff|lastlook|panel)-r\d+-(?:opus|fable)", re.ASCII)   # all the reason quotes of a late round: its last three names, a standalone panel's too, which round collect takes with panels/ before it (Brandon, Q-N A: Opus pre-review F2, Sol diff r1 F1, r2 F1, F2), each in a strict set, so a cloned repository's folder name with spaces or other marks is never quoted, though words joined by -, _ or . still are (security review of v0.1.55, Brandon Q-H B; corrected 2026-11-26, Fable last look F1); the hook runs no program and reads no project config
LATE = "reply.md is written and the round is not collected (pending.json is present) in "
RUN = "First, for each round whose reviewer has handed back, or with no hand-back has sent its task-notification, run round collect with --agent-id; --ran-ms is optional (without it the minutes count since prepare), so never wait for the notification."
GO_ON = "If a reviewer is still running, or the next step waits on one, end the turn with that reply and wait for its hand-back."
WHY = "Text written before a tool call can reach the chat only as a summary, and a heading line alone does not count when rows were printed under it."   # platform.claude.com, Progress updates, read 2026-12-21
HOW = "in full, oldest first, as is and outside a code block, with the additions the debate skill names, with no tool call after it (a round block no longer in your context is in the feature's summaries.md)"
MARKED = ("### 🔴", "### 🟡", "### 🟢", "### ⚪")       # tools/parsec.py: MARKERS, the round heading and the pre-flight heading
FOUND = re.compile(r"- (?:\*\*)?(?!Round )([^:·]+?) · (Critical|Important|Minor)(?! \d)[^:]*:")   # a finding's bullet: its ID and its grade, with any note ("still open") up to its colon (tools/parsec.py, summary_bullets); a recap row such as "- Round 1 · Important: 0" is none (Astra diff r1 F1, r2 F1)
BREAK = re.compile(r" {0,3}(?:#{1,6}\s|([-*_])(?:[ \t]*\1){2,}[ \t]*$)")   # a Markdown heading or any of its three rules, indented as Markdown allows (Astra diff r1 F2, r2 F2)
PROMPT = re.compile(rb'"promptId":"([\w-]+)"')         # Claude Code's id of the turn, on each prompt, notification and tool result, never on a queued one; a quoted copy is stored escaped


def host(event):                                     # Antigravity names transcriptPath (C7); each Codex rollout's name starts rollout- (C1), read from the event alone, so a bad first record never hides the host (Sol design r2 F6)
    return "agy" if "transcriptPath" in event else "codex" if Path(event["transcript_path"]).name.startswith("rollout-") else "claude"


def launched(line, where="claude"):                  # 2026-10-16 design r1, r2 (Sol F1): a Skill block of the message itself, never data inside one
    try:
        record, skills = json.loads(line), [p.name for p in (PLUGIN / "skills").iterdir()]
        if where == "codex":                         # C3: a user message that names parsec:<name>, or an exec call that reads its SKILL.md under the plugin; the developer skill list never counts
            p, fold = record["payload"] if record["type"] == "response_item" else {}, lambda t: re.sub(r"[\\/]+", "/", t).casefold()   # the input holds a Windows path with \, \\ (a JavaScript escape) or /, in any drive-letter case
            if p.get("type") == "message" and p["role"] == "user":
                return any(f"parsec:{s}" in c["text"] for c in p["content"] for s in skills)
            return p.get("type") == "custom_tool_call" and any(fold(f"{PLUGIN}/skills/{s}/SKILL.md") in fold(p["input"]) for s in skills)
        blocks = record["message"]["content"]
        if isinstance(blocks, str):                  # 2026-10-16 Fable design r1 F1: a typed launch of a skill in skills/, never /parsec:doctor
            return blocks.startswith("<command-message>") and any(f"<command-name>/parsec:{s}</command-name>" in blocks for s in skills)
        return any(b["type"] == "tool_use" and b["name"] == "Skill" and b["input"]["skill"] in [f"parsec:{s}" for s in skills] for b in blocks)   # 0.1.30 last look F1: nor its Skill call
    except BAD:
        return False


def compact(event):
    where = host(event)
    marks = (b"parsec:", b"skill.md") if where == "codex" else (b'"skill":"parsec:', b"<command-name>/parsec:")   # filters: no Codex record holds Claude Code's (Neon design r1 F1); a quoted copy is stored escaped; a typed /parsec:<name> is a user record with string content (evidence/typed-launch-shape.txt)
    with open(event["transcript_path"], "rb") as transcript:   # 2026-10-16 design r1 (Muse F2): one record in memory at a time
        launch = any(any(m in (line.lower() if where == "codex" else line) for m in marks) and launched(line, where) for line in transcript)
    return b"driver rule 3: reread the skill in use and the feature's ledger and notes now\n\n" + b"\n".join([(PLUGIN / "templates" / name).read_bytes() for name in ("driver-rules.md", "ledger.md")]) if launch else b""   # no launch reads no template; a list: both are read first, so a missing one prints nothing


def agent(event):
    call = event["tool_input"]
    if call.get("subagent_type", "").startswith("parsec:") and call.get("model"):
        return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "parsec agents run with no model; the agent file names Brandon's choice (driver rule 1). Dispatch again without model."}}).encode("utf-8")
    return b""


def output(text):                                    # C14: a Codex script that printed text(r) left exec_command's result object; only its top-level output string, decoded once (Astra design r2 F12)
    try:
        value = json.loads(text)
        return value["output"] if isinstance(value, dict) and isinstance(value.get("output"), str) else text
    except BAD:
        return text


def texts(line, where="claude"):                     # one record's (sources, replies): a task-notification or tool results; an assistant record's text blocks
    try:
        record = json.loads(line)
        if where == "codex":                         # C3: a command's output; an assistant message, whatever its phase
            p = record["payload"] if record["type"] == "response_item" else {}
            return ([], ["\n".join(c["text"] for c in p["content"] if c["type"] == "output_text")]) if p.get("type") == "message" and p["role"] == "assistant" else \
                (["".join(output(c["text"]) for c in p["output"] if c["type"] == "input_text")], []) if p.get("type") == "custom_tool_call_output" else ([], [])
        if where == "agy":                           # C7, C13: a command's result (ended, or moved to the background), a model reply; never a manage_task copy or another system message
            kind, content = record["type"], record.get("content") or ""
            return ([], [content]) if kind == "PLANNER_RESPONSE" else ([content], []) if (kind == "GENERIC" and "exit_code" in record) or (kind == "SYSTEM_MESSAGE" and record["source"] == "SYSTEM" and "finished with result" in content and "Command output:" in content) else ([], [])
        content = record["attachment"]["prompt"] if record["type"] == "attachment" else record["message"]["content"]   # a task-notification that arrives mid-turn is a queued_command attachment with no message (Opus pre-review r1 F1; evidence/queued-command-shape.txt)
        if isinstance(content, str):                 # a task-notification is a source; a typed prompt never is
            return ([content] if content.startswith("<task-notification>") else []), []
        items = [content] if record["type"] == "assistant" else [block["content"] for block in content if block["type"] == "tool_result"]   # an assistant's blocks, or each tool result: a string (Bash) or text items (Read)
        found = [item if isinstance(item, str) else "\n".join(part["text"] for part in item if part["type"] == "text") for item in items]   # one text per tool result, its items joined in order (Sol F1); a text that is not a string raises here (Sol F2); thinking and tool_use blocks never count
        return ([], found) if record["type"] == "assistant" else (found, [])
    except BAD:
        return [], []


def local(folder):                                   # Sol diff r1 F1: a fixed drive (a mapped share is DRIVE_REMOTE) and no link or junction on the way, each part tested without following one
    parts = Path(folder).parts
    return ctypes.windll.kernel32.GetDriveTypeW(parts[0]) == 3 and not any(os.path.islink(p) or os.path.isjunction(p) for p in itertools.accumulate(parts[1:], os.path.join, initial=parts[0]))


def full(body, rows):                                # every printed row but the answers is there, as often as printed: a finding under its own ID and grade, as its title can be reworded (Brandon, 2026-12-21, Q-S3 "Id"), one printed with "?" by its grade, as a driver fills in its ID, and each other row word for word (Q-S1 "S1")
    split = lambda lines: (Counter(m.groups() for r in lines if (m := FOUND.match(r))), Counter(r.strip() for r in lines if not FOUND.match(r)))
    (need, text), (have, said) = split([r for r in body if r.strip() and not r.lstrip().startswith("→")]), split(rows)
    named, grades = Counter({k: n for k, n in need.items() if k[0] != "?"}), lambda found: Counter(grade for _, grade in found.elements())
    return text <= said and named <= have and grades(need - named) <= grades(have - named)


def post(owed, reply):                               # Sol design r1 F7, r2 F5: each heading line in the reply, with the rows under it, posts one owed block it holds in full: the one with the most rows in the reply as printed, or the oldest (Opus pre-review F2)
    parts = []
    for row in reply.splitlines():
        if BREAK.match(row):             # any heading or rule ends a block's rows, as the tool prints none inside one, so a later section's bullets never count (Neon diff r1 F1)
            parts.append((row.strip(), []))
        elif parts and row.strip():
            parts[-1][1].append(row)
    for head, rows in parts:
        if fits := [k for k in owed if owed[k] and head.startswith(k[0]) and full(k[1].splitlines(), rows)]:
            owed[max(fits, key=lambda k: len({*k[1].splitlines()} & {*rows}))] = False


def stop(event):                                     # 2026-10-17: the Sol R1 design block came in a task-notification and went to the author unposted
    where = host(event)
    if where == "agy" and event["terminationReason"] != "NO_TOOL_CALL":   # Sol design r1 F8: never a turn Brandon cancelled; a Stop while a background command runs (fullyIdle false, C13) is checked too: continue leaves the command running, and its end still reaches the chat (probe, agy 1.6.3, 2026-12-23; b9beb103: a pre-flight went unposted there)
        return b""
    newest, owed, rounds, last, turn, turns = None, {}, set(), None, None, {}   # owed: each block printed for posting, keyed by its heading and its rows, true until a reply posts it (design r1, Sol F3); turns: the turn that printed each; rounds: each folder a report path row names
    with open(event.get("transcriptPath") or event["transcript_path"], "rb") as transcript:   # one record in memory at a time
        for line in transcript:
            turn = m[1] if (m := PROMPT.search(line)) else turn
            if PHRASE.encode() in line or b"### " in line or REPORT.encode() in line:   # filters only, they save parsing: a block holds the phrase, a post holds its heading, a prepare its report path
                sources, replies = texts(line, where)
                for reply in replies:
                    post(owed, reply)
                    last = reply
                for text in sources:
                    heading, path = None, None       # each source finds its own heading; a block split across records is missed (R1, Brandon SR-A)
                    for row in text.splitlines():
                        numbered = "\t" in row and row.partition("\t")[0].isdigit()   # a wrapped line of digits alone is no Read line (Astra diff r2 F13)
                        row = row.partition("\t")[2] if numbered else row.removeprefix("<event>").removesuffix("</event>")   # a Read result numbers each line; a Monitor event wraps its text (design r2, Sol F2)
                        path = row if not numbered and row.startswith(REPORT) else None if path is None else path + row   # a PowerShell wrap only inserts line breaks (probe C6); a new row drops an unclosed one; a Read copy begins none
                        if path is not None and path.strip().endswith("\\reply.md") and ROUND.fullmatch(folder := os.path.dirname(os.path.normpath(path[len(REPORT):].strip()))) and len(folder) < 260:   # normalised: a <name>\.. pair never reaches the reason; security review of 685a686: any tool result can print such a row, so only this shape is read or quoted; the join goes on, as a folder name can hold reply.md, even under a round-shaped folder (Astra diff r1 F2, r2 F2)
                            rounds.add(folder)
                        if row.startswith(MARKED) and len(row) < 200:   # X-A (Brandon, 2026-10-17; security review of 927de85): only the tool's heading shape, short, is quoted in the reason, and beside it only a late round's last three names, in REL's strict set, whose folder holds pending.json and a non-empty reply.md; any other "### " line is no heading
                            heading, body = row.rstrip(), []
                        elif row.startswith(PHRASE) and heading:   # every block in order (design r2, Sol F1); a line start, so a read of the tool's source has none
                            if (key := (heading, "\n".join(body))) not in owed:   # a reread of one block in any rendering adds nothing; another block with the same heading is owed too (Sol design r1 F7, Fable design r1 F9)
                                newest, owed[key], turns[key] = key, True, turn
                            heading = None
                        elif heading:
                            body.append(row.rstrip())
    late = []                                        # each feature\rounds\round, sorted by full path: two features' design-r1-fable stay apart, and round collect takes the feature; one folder printed in two casings is listed twice (R5, Sol diff r3 F12, F13)
    for folder in sorted(rounds) if where == "claude" else []:   # Sol design r1 F10: only Claude Code's round prepare names a seat round
        try:
            if REL.fullmatch(name := "\\".join(Path(folder).parts[-3:])) and local(folder) and all(stat.S_ISREG((s := os.lstat(os.path.join(folder, n))).st_mode) for n in ("pending.json", "reply.md")) and s.st_size:   # lstat: a linked file is never followed (security review of 394c155); s is reply.md's
                late.append(name)
        except OSError:                              # a reply.md not yet written, or a folder another session's prepare renamed: that folder only is not late
            pass
    if event["continuationActive" if where == "agy" else "stop_hook_active"]:   # never on any Stop hook's continuation, ours or another plugin's (one shared flag); a missing key fails open
        return b""
    if (said := event.get("last_assistant_message")) and said != last:   # the transcript may lag the last reply, a field the CLI marks optional; one post is never counted twice (Astra design r1 F2)
        post(owed, said)
    heads = [k[0] for k in owed if owed[k] and (k == newest or turns[k] and turns[k] == turns[newest])]   # an older turn's block is let go, so a long chat is never asked for its whole history; a host with no turn id owes the newest alone
    names = f"{len(heads) - 8} older block(s), " * (len(heads) > 8) + " and ".join(f'the block that starts "{h}"' for h in heads[-8:])   # at most 8 quoted, the most one turn printed in the field: any tool result can print the heading's shape, so its text never fills the reason (security review of 0387363)
    missing = f"no reply in the transcript holds in full {names}, printed for you to post"
    at = ", ".join(late) + " (for a standalone panel's round, round collect takes --feature panels/<name>)"   # the warning: a same-named feature's panel round would be collected in its place (Sol diff r3 F1, Brandon Q-S B, R14)
    if late:                                         # every post in the turn's last reply; 2026-11-25 vc-arm0: a reason that ended the turn after the collect would leave the session idle one step later
        reason = f"parsec: {missing + '; and ' if heads else ''}{LATE}{at}. {WHY} {RUN} Then go on with the flow's next step, and in the turn's last reply post {'those blocks and ' if heads else ''}every block the collects printed, {HOW}. {GO_ON}"
    elif heads:
        reason = f"parsec: {missing}. {WHY} If nothing waits on Brandon and nothing runs, go on first. Then post, {HOW}, as the turn ends."
    else:
        return b""
    return json.dumps({"decision": "continue" if where == "agy" else "block", "reason": reason}).encode("utf-8")   # C7: Antigravity's Stop answer


def main(argv):
    try:
        if not os.environ.get("PARSEC_LANE"):        # Q-N A: nothing in a lane's or a seat's run, which the tool marks (an agy hook inherits it, C6)
            sys.stdout.buffer.write({"compact": compact, "agent": agent, "stop": stop}[argv[0].removesuffix(";")](json.loads(sys.stdin.buffer.read())))   # C6: Antigravity's cmd /c passes stop;, exit, 0
    except Exception:                                # D4: fail open; nothing on stdout or stderr, and the script ends, exit 0
        pass


if __name__ == "__main__":
    main(sys.argv[1:])
