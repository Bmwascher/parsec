#!/usr/bin/env python3
"""parsec: the debate round as a tool. Standard library only, one file.

Skills, commands and agents name this file as ${CLAUDE_PLUGIN_ROOT}/tools/parsec.py
(2026-08-16: an agent that searched the disk ran the oldest of ten cached copies).
No shell parses a prompt: every CLI starts from an argument list, the brief reaches
codex on standard input as bytes, and the tool finds lanes.toml and lanes/ from __file__.
Every dated comment names the failure the line prevents; the design is step 4 of the
rethink notes (2026-09-22)."""
import argparse, contextlib, datetime as dt, hashlib, json, os, queue, re, shutil, sqlite3, subprocess, sys, tempfile, threading, time, tomllib, urllib.request, uuid
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
LANES_FILE = PLUGIN / "lanes.toml"             # a test points this at a file that names a fake CLI
CLAUDE = ["claude"]                            # Brandon, 2026-10-16: the doctor checks and updates Claude Code; a test points this at the fake
CLAUDE_LATEST = "https://registry.npmjs.org/@anthropic-ai/claude-code/latest"   # 2026-10-17: the doctor's source for Claude Code, which is no lane; a test points this at a file
POLL_SECONDS = 30                              # the watcher's period; a test overrides it
CAP_SECONDS = 28 * 60                          # Brandon's cap, no config key; a test overrides it
STILL_MINUTES = (10, 15, 20, 25)
KINDS = ("design", "prereview", "diff", "lastlook", "panel")
CLI_LANES = ("astra", "sol", "kimi", "muse", "neon")
AGENT_OF = {"opus": "reviewer-opus", "fable": "reviewer-fable"}
HOSTS = {"claude": ("Claude Code", "CLAUDECODE"), "codex": ("Codex", "CODEX_THREAD_ID"), "agy": ("Antigravity", "ANTIGRAVITY_AGENT")}   # the driving host's marker in the commands it runs (2026-12-15, evidence/host-probe); never CODEX_CI, which codex exec alone may set
PARSEC_SOURCE = "https://github.com/Bmwascher/parsec"   # part two C5: every host installs from it (Codex's record names it as source); a test points it at the fixture repository
HOST_UPDATES = {"claude": (["plugin", "marketplace", "update", "parsec"], ["plugin", "update", "parsec@parsec"]), "codex": (["plugin", "marketplace", "upgrade", "parsec"],),
                "agy": (["plugin", "install", PARSEC_SOURCE],)}   # C5: agy refuses parsec@<url>; C10 (each runs with no prompt) is owed at the release
RPC_SECONDS = 15                                 # codex_trust's one deadline; a test overrides it
MARKERS = {"FIX": "🔴", "PASS": "🟢", "ESCALATE": "🟡", "BLIND": "🟡"}   # the debate skill's summary shape; NONE and WROTE-FILES are white
POST = "\nnext: post the block above in full in this turn's last reply (if nothing waits on Brandon, go on first and never ask for a go-ahead), as is, outside a code block, with no tool call after it"   # printed after a round block and a pre-flight; tools/hooks.py finds a block by its start
VERDICTS = ("PASS", "FIX", "ESCALATE", "BLIND")
SHELL_READS = "you may run read-only commands that read the tree or its history (git show, git log, git grep; rg is not on this sandbox's PATH); never a build, a test, a write or a fetch"   # 2026-09-23 audit: a driver's command ban cost a Sol round; 2026-09-28 audit: "not installed" was raised as a finding four times
FILE_READS = "read with your file tools only; you have no shell; never a write or a fetch, except a seat's report path"   # Fable was told it had a shell; lanes/kimi-reviewer.md disallows Bash
SEAT_READS = "read with your file tools only; you have no shell and no write; your final message is the whole report, and nothing before it is kept"   # a seat on claude -p: --tools Read,Grep,Glob, standard output is reply.md (C4, C5)
CODEX_FLAGS = ["exec", "--sandbox", "read-only",                     # 2026-07-24: a resumed round lost its sandbox and wrote
               "--disable", "plugins", "--disable", "apps",           # 2026-07-28: sources on the reviewer's machine steered a review
               "--disable", "memories",                               # 2026-08-12: observed on without it; free
               "-c", "mcp_servers.node_repl.enabled=false"]           # 2026-08-11: the JavaScript tool was left on by two flags
MUSE_FLAGS = ["exec", "--contributor-mode", "off",                  # 2026-10-12 Q2-A (Brandon): no reviewed code goes to Meta's training
              "--disable-write", "--disable-shell", "--disable-web-tools",   # 2026-10-12 P1: none of the three tools listed, a write refused
              "--disable-reminders",                                # P1: four reminder agents, each a Wonder Full call
              "--no-foreign-personal-context",                      # P3: without it, ~/.claude/CLAUDE.md reached the model
              "--sandbox-network", "restricted"]                    # D2, unmeasured with the shell off; never --trust-workspace: it loads the project's rules and skills (P1, P4)
AGY_DENY = ["write_file(*)", "command(*)", "read_url(*)", "execute_url(*)", "mcp(*)"]   # 2026-11-20: agy's default mode wrote a file and ran git log (P2); writes and commands came back as tool errors and the review went on (P4, P8, C2); fetch and MCP refusal unprobed
AGY_LEVELS = "xhigh|high|medium|low"           # agy's level suffixes, longest first (agy models, read 2026-12-15); Brandon, Q-F: "A Same model", so a Neon match ignores them
AGY_LEVEL = re.compile(f"-({AGY_LEVELS})$")
AGY_ICONS = (b"\x00\x00\x01\x00", b"\x00\x00\x02\x00")   # 2026-12-05 P1: agy types a file that starts so (an uncompressed TGA too) as image/x-icon and sends it; Gemini answers 400 and the run ends with no review (4 AES runs)
SEAT_FLAGS = ["-p", "--output-format", "text",   # C4 (2026-12-15, evidence/seat-probe): the brief on standard input, the final message alone, nothing on either stream before the end
              "--safe-mode",                     # C6: no CLAUDE.md, installed plugins (parsec's hooks) or MCP servers, on Brandon's login
              "--restricted", "--tools", "Read,Grep,Glob"]   # C5, C8: no shell, write, edit or fetch, a refused call leaving the run going; the file tools confined to the working folders
AUTHOR_FLAGS = [*SEAT_FLAGS[:4], "--restricted", "--tools", "Read,Grep,Glob,Write,Edit", "--permission-mode", "dontAsk",   # any-driver C9 (2026-12-16, evidence/probe-author): every write or edit the rule below does not allow is a tool error, and the run goes on
                "--allowedTools", "Edit(/spec.md)"]   # C9: the feature folder's top-level spec.md alone; the bare Edit(spec.md) and Edit(./spec.md) let a subfolder's spec.md through; the one Edit rule covers Write
PROMPT = "Read the file .parsec/brief.md and follow it exactly."   # kimi, muse and neon; nothing a driver typed reaches an argument list
CONTINUITY = ("\n- This is a resumed round: above the VERDICT line, one line starting `CONTINUITY:` naming the verdict word of your most recent "
              "earlier round in this debate and one finding you raised there, or \"no findings\" if you raised none.\n")   # 2026-09-28 audit: gk-4's derived briefs lost it
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
first_five = lambda names: "; ".join(names[:5]) + f"; and {len(names) - 5} more" * (len(names) > 5)
MUSE_AUTH = lambda: Path.home() / ".config" / "muse" / "auth.json"   # 2026-10-12: muse has no login status command; presence only, never opened
VRUN = r"(\d+(?:\.\d+)*)(-[\w.]+)?(?:\+[\w.]+)?"   # the version run vkey reads and the amber line prints whole (Sol design r1 F4 of 0.1.40): "codex-cli 0.159.2", "Muse Code 1.4.9 (1.4.9-R6297.1)", "0.164.0-alpha.2", "1.2.3+b"
vkey = lambda v: (lambda m: (tuple(map(int, re.sub(r"^(0+\.)+", "", m[1][::-1])[::-1].split("."))), not m[2]))(re.search(VRUN, v))   # Q2-A (Brandon, 2026-10-17): trailing zero parts dropped, so 2.2 is 2.2.0 at any length (Sol design r1 F5 of 0.1.40), by an anchored pattern on the reversed run, so the work is linear (r2 F6); then a "-" suffix is before its release, so 0.164.0-alpha.2 is behind 0.164.0; "+" build data is no pre-release
VERSION = r"\d+(?:\.\d+)+(?:[-+][\w.]+)?"     # one whole version token ("2.2.0", "1.4.10-R6427.1"); a value from outside the tool must match it before vkey (Sol design r1 F2)


class Exit(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


def now():
    return dt.datetime.now().astimezone()


def stamp(t=None):
    return (t or now()).isoformat(timespec="microseconds")   # records and amendments sort by this


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_text(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def write_json(path, data):                     # any-driver B9 (Sol design r1 F5): a tool ended mid-write leaves the whole record or none, never a part records() cannot parse
    fd, tmp = tempfile.mkstemp(dir=Path(path).parent, prefix=Path(path).name + ".", suffix=".tmp")   # a new name, made exclusively: never a file an author left there (Sol diff r1 F1)
    with open(fd, "w", encoding="utf-8", newline="\n") as f: f.write(json.dumps(data, indent=1, ensure_ascii=False))
    os.replace(tmp, path)


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def git(args, cwd):
    return subprocess.run(["git", *args], cwd=str(cwd), env=child_env(), capture_output=True, text=True,   # 2026-11-20: GEMINI_API_KEY reaches no child (Sol F1, Astra F1)
                          encoding="utf-8", errors="replace", creationflags=NO_WINDOW)


def git_out(args, cwd):
    r = git(args, cwd)
    if r.returncode:
        raise Exit(64, f"git {' '.join(args)} failed in {cwd}: {r.stderr.strip()[-300:]}")
    return r.stdout


def worktree_list(repo):
    return [Path(l[9:].strip()) for l in git_out(["worktree", "list", "--porcelain"], repo).splitlines()
            if l.startswith("worktree ")]


def primary_of(repo):
    trees = worktree_list(repo)     # the FIRST entry is the primary; --git-common-dir breaks on a separate git dir
    if not trees:
        raise Exit(64, f"{repo} is not inside a git repository")
    return trees[0]


def resolve_under(base, p):
    p = Path(str(p).replace("\\", os.sep))
    return (p if p.is_absolute() else Path(base) / p).resolve()


def load_config(primary):
    path = Path(primary) / ".claude" / "parsec.toml"
    if not path.is_file():                      # old item 100: four docs roots because each writer guessed
        raise Exit(64, f"no config at {path}: run setup first")
    cfg = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    for key in ("docs_root", "worktrees"):
        if key not in cfg:
            raise Exit(64, f"config {path} has no {key}: run setup first")
    return cfg


def lanes():
    return tomllib.loads(Path(LANES_FILE).read_text(encoding="utf-8-sig"))


def lane_row(name):
    rows = lanes()
    if name not in rows:
        raise Exit(64, f"lane {name} is not in {LANES_FILE}")
    return rows[name]


def agent_seat(lane):
    """A Claude seat's model and effort live in its agent file, the one authority."""
    text = read_text(PLUGIN / "agents" / f"{(name := AGENT_OF.get(lane, lane))}.md")   # any-driver part two: "author" reads agents/author.md
    head = text.split("---")[1] if text.startswith("---") else ""
    keys = dict(re.findall(r"^(\w+):\s*(.+?)\s*$", head, re.M))
    return keys.get("model", "unknown"), keys.get("effort", "unknown"), name


def host(given):
    """(key, name, how) of the driving host, from --driver or the markers; Q3 A: no marker, or two hosts', refuses. Another host's marker outranks
    CLAUDECODE, which agy passed to its commands when started with Claude Code's variables (2026-12-15); a codex started so passed none."""
    if given:
        return given, HOSTS[given][0], "--driver"
    on = [k for k, (_, m) in HOSTS.items() if os.environ.get(m)]
    if len(left := [k for k in on if k != "claude"] or on) != 1:
        raise Exit(64, f"{'markers of two hosts are' if left else 'no host marker is'} set (checked {', '.join(m for _, m in HOSTS.values())}; set: {', '.join(HOSTS[k][1] for k in on) or 'none'}): pass --driver claude, codex or agy")
    return left[0], HOSTS[left[0]][0], HOSTS[left[0]][1] + ("; CLAUDECODE also set, read as inherited" if len(on) > 1 else "")


def driver_model(key, given):
    """(model or None, where read, warning or None): Codex's rollout file or Antigravity's conversation database (host probes, 2026-12-15); Claude Code
    reads nothing, as no CLI lane runs a Claude model. --driver-model decides, and warns when the source names another id (B6)."""
    if key == "claude":
        return None, None, None
    if key == "codex":
        f = codex_session_file(os.environ.get("CODEX_THREAD_ID"))   # the turn's model, never config.toml's default, which /model leaves behind
        where = f"Codex's rollout file {f}" if f else f"no rollout file for CODEX_THREAD_ID under {Path.home() / '.codex' / 'sessions'}"
        try:                                     # Sol diff r1 F1: an unreadable rollout is an unread model (B7), never a raise past --driver-model or a seat
            read = (re.findall(r'"model":\s*"([^"]+)"', read_text(f)) or [None])[-1] if f else None
        except OSError:
            read = None
    else:
        db = Path(os.environ.get("ANTIGRAVITY_APP_DATA_DIR", "")) / "conversations" / f"{os.environ.get('ANTIGRAVITY_CONVERSATION_ID', '')}.db"
        where = f"Antigravity's conversation database {db}, newest gen_metadata row"
        try:                                     # missing, unreadable, empty or a relative path: no model, so B7 refuses rather than reads as no match
            with contextlib.closing(sqlite3.connect(f"{db.as_uri()}?mode=ro", uri=True)) as c:
                blob = bytes(c.execute("SELECT data FROM gen_metadata ORDER BY idx DESC LIMIT 1").fetchone()[0])
        except (sqlite3.Error, TypeError, ValueError):
            blob = b""
        stem = re.escape(AGY_LEVEL.sub("", lane_row("neon")["model"]).encode())   # raw bytes: a protobuf tag byte after the id never joins it
        m = re.search(stem + rb"-(?:" + AGY_LEVELS.encode() + rb")", blob) or re.search(rb"(?:gemini|claude)-[a-z0-9.-]+?-(?:" + AGY_LEVELS.encode() + rb")", blob)
        read = m[0].decode() if m else None
    if given:
        return given, "--driver-model", f"--driver-model {given} differs from {read}, which {where} names: ask Brandon which model the session runs" if read and read != given else None
    return read, where, None


def lane_model(lane, row, key, model, where, fallback):
    """(model, effort, warning or None) a CLI lane runs: its row's own, or its alternate when the row's is the driver's (Brandon, Q2c A); only Neon's ids lose agy's level."""
    own = (row["model"], row.get("effort", "lane home"), None)
    if key == "claude":
        return own
    if model is None:                            # Brandon, Q-E: "A Stop, take a flag"
        raise Exit(64, f"the driver's model is not read ({where}): pass --driver-model <id>; this is no skip")
    cut = (lambda m: AGY_LEVEL.sub("", m)) if lane == "neon" else (lambda m: m)
    if cut(row["model"]) != cut(model):
        return own
    if alt := row.get("alternate"):
        return alt["model"], alt["effort"], f"{lane} would run {row['model']}, the driver's own model: it runs {alt['model']}, the alternate lanes.toml names (Q2c A)"
    raise Exit(64, f"{lane} would run {row['model']}, the driver's own model, and lanes.toml names no alternate: skip this slot (skip ledger line, driver's model)" + (f"; an unnamed round run takes {fallback}: its pre-flight is doctor --lane {fallback}" if fallback else ""))


def child_env():
    env = {k: v for k, v in os.environ.items() if k not in ("CODEX_HOME", "META_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY")}   # 2026-07-24: a redirected home read "Not logged in"; 2026-10-12: META_API_KEY outranks the Muse login and bills pay-as-you-go; 2026-11-20: GEMINI_API_KEY is a working key of unknown source and billing (Brandon, C1: never used); 2026-12-15 C10: each Anthropic name outranks Brandon's login in claude -p
    env["NO_COLOR"] = "1"
    env["MUSE_NO_AUTO_UPDATE"] = "1"             # 2026-10-12: the muse launcher's background update must not land mid-debate
    env["AGY_CLI_DISABLE_AUTO_UPDATE"] = "true"  # old item 112: the literal true; agy's updater opened a console over the run (2026-09-17)
    env["PARSEC_LANE"] = "1"                     # Q-N A: parsec's hooks do nothing in a lane's or a seat's run; an agy hook inherits this environment (C11)
    return env


def installed_entry():
    """(marketplace, entry) of the installed parsec, or (None, {}) for a missing or malformed file (2026-09-23, Astra)."""
    try:
        for key, val in read_json(Path.home() / ".claude" / "plugins" / "installed_plugins.json")["plugins"].items():
            if key.startswith("parsec@"):
                entry = (val or [{}])[0] if isinstance(val, list) else val
                return key.split("@", 1)[1], entry if isinstance(entry, dict) else {}
    except Exception:
        pass
    return None, {}


def host_install(key):
    """(version, commit, folder) of parsec in Codex's or Antigravity's install, or None for a missing or malformed record (part two C5; 2026-09-23, Astra)."""
    try:
        if key == "codex":                       # one folder per version; vkey, as text order puts 0.1.9 after 0.1.66
            folder = max((p for p in (Path.home() / ".codex" / "plugins" / "cache" / "parsec" / "parsec").iterdir() if p.is_dir() and re.fullmatch(VERSION, p.name)), key=lambda p: vkey(p.name))
            return folder.name, re.fullmatch(r"[0-9a-f]{40}", rev := read_json(folder / ".codex-marketplace-install.json")["revision"])[0], folder   # a revision that is no commit is no record (Sol diff r1 F4)
        folder = Path.home() / ".gemini" / "config" / "plugins" / "parsec"   # a git clone whose plugin.json names no commit (C5)
        r = git(["rev-parse", "HEAD"], folder) if (folder / ".git").exists() else None   # never a parent folder's repository
        return re.fullmatch(VERSION, read_json(folder / "plugin.json")["version"])[0], r.stdout.strip() if r and not r.returncode else "", folder
    except Exception:
        return None


def behind():
    """2026-09-23: three phase sessions ran 0.1.6 for hours after 0.1.7 was installed; a skill names the path it loaded."""
    try:
        if any(PLUGIN.resolve().is_relative_to(Path.home().joinpath(*w).resolve()) for w in ((".codex", "plugins"), (".gemini", "config", "plugins"))):
            return None                          # part two B21: another host's copy is compared with its own record by the doctor, never with Claude Code's
        entry = installed_entry()[1]
        mine, inst = read_json(PLUGIN / ".claude-plugin" / "plugin.json")["version"], entry.get("version")
        return (f"this tool is parsec {mine}, but {inst} is installed: this session's skills and templates stay at {mine} until a new session, "   # 2026-09-25 audit: a re-invoked skill kept its old path (fld-7, fld-13)
                f"so start one; the new tool is {Path(p) / 'tools' / 'parsec.py' if (p := entry.get('installPath')) else '?'}") if inst and re.fullmatch(VERSION, str(inst)) and vkey(inst) > vkey(mine) else None   # pre-review F6: a null path hid it
    except Exception:                            # a warning never stops a command (2026-09-23 pre-review)
        return None


# ---------------------------------------------------------------- feature, records, replies

def feature_dir(cfg, primary, feature, first=None):
    """A missing panels/<name> passes only for a panel's round 1 (`first`); prepare makes it after its checks."""
    docs = resolve_under(primary, cfg["docs_root"])
    whole = resolve_under(primary, feature)      # 2026-09-23: "dev/docs/parsec/<x>" was refused by round run, accepted by doctor
    rel = whole.relative_to(docs) if whole.is_relative_to(docs) and whole != docs else Path(feature.replace("\\", "/"))
    fdir = docs / rel
    if docs not in fdir.resolve().parents:       # 2026-09-22 review (Sol): "../x" reached past the docs root
        raise Exit(64, f"--feature {feature} is not under the docs root {docs}")
    panel = rel.parts[:1] == ("panels",) and len(rel.parts) == 2
    if not fdir.is_dir() and not (panel and first == 1):   # 2026-09-23 last look: collect and close made a mistyped panel folder
        raise Exit(64, f"feature folder {fdir} does not exist" + (": a new panel's first round is 1" if panel and first is not None else " (a mistyped name must not grow a second docs root)"))
    return fdir, rel.as_posix()


def round_folder(fdir, kind, n, lane):
    return fdir / "rounds" / f"{kind}-r{n}-{lane}"


def dead_rename(path):
    """Rename to <name>.dead<k>; the brief that was really sent and any stale reply leave the way."""
    k = 1
    while path.with_name(f"{path.name}.dead{k}").exists():
        k += 1
    path.rename(path.with_name(f"{path.name}.dead{k}"))
    return k


def records(fdir):
    """Every record and amendment under rounds\\, dead attempts included, oldest first."""
    out = []
    rounds = fdir / "rounds"
    if rounds.is_dir():
        for p in list(rounds.glob("*/record.json")) + list(rounds.glob("amendment-*.json")):
            r = read_json(p)
            r["_path"] = str(p)
            out.append(r)
    return sorted(out, key=instant)


def instant(r):
    """A record's end or an amendment's time as an instant: as text, the hour repeated when the clocks go back misordered them (Astra diff r1 F4 of 0.1.55, R7). A stamp with no offset reads as local time."""
    try:
        return dt.datetime.fromisoformat(r.get("end") or r.get("time")).astimezone()
    except (TypeError, ValueError, OverflowError, OSError):   # saved data: no stamp, or a hand-made or old record's text that is none or that Windows cannot convert (before 1970; Opus pre-review F1), sorts first and is still read
        return dt.datetime.min.replace(tzinfo=dt.timezone.utc)


def strip_line(line):
    return re.sub(r"^[\s\-\*>#•]*\**", "", line).strip()   # 2026-09-24: kimi starts each reply block with "• " (0.43.1 and 2.1.1)


COUNTS = re.compile(r"Critical:? (\d+)\W+Important:? (\d+)\W+Minor:? (\d+)|(\d+) Critical\W+(\d+) Important\W+(\d+) Minor")


def severity_counts(text):                       # the LAST one line naming all three in order (pre-review F1: a search per word mixed lines)
    hits = [m for line in text.splitlines() if (m := COUNTS.search(line))]
    return tuple(int(g) for g in hits[-1].groups() if g) if hits else None


WORD, TAG = r"(?!(?:Critical|Important|Minor|[Rr]ound)\b)[A-Za-z][\w-]*", r"[\w-]*(?:[A-Za-z-]\d|\d[A-Za-z-])[\w-]*"   # a label word; a token joining a digit to a letter or hyphen
ID = rf"(?:(?:{WORD} ){{1,3}}(?:(?:{TAG}|\d{{1,3}}) )?{TAG}|(?:{WORD} ){{1,3}}{TAG} \d{{1,3}}|(?:{WORD} ){{0,2}}(?=[A-Za-z]\w*-){WORD} \d{{1,3}}|{WORD} \d{{1,3}}|[A-Z][A-Za-z]{{0,3}}\d{{1,3}})"   # F1, FabF1, Opus F2, api-validator 2 (2026-10-04 to 10-06 Afterparty); Sol R3 F1, api-validator t2-7 1, r1-2, 15 M1 (field audit 4); never "There are 2" (pre-review F1) or "round-x 2" (Kimi F1)
FINDING = re.compile(rf"^(?!(?:Critical|Important|Minor)\b)({ID}(?: ?/ ?{ID})*)\W{{1,6}}(Critical|Important|Minor)\b[^\w`]*(.*)")   # 2026-09-28 audit: \W* ate a title's opening backtick
GRADES = ("Critical", "Important", "Minor")
TRIGGER = re.compile(r"(?:(?:\d+[.)]|\+)\s*)?[`_*]*trigger[`_*]{0,3}:", re.I)   # 2026-11-22, atrocityUI cn-10: rounds paid for guards nothing reaches; templates/brief.md, Rules: the line, after strip_line, under a Critical or Important finding; pre-review r1 F1: after a list number or + bullet, in code, bold or underscores


def bullet_title(t, wrapped=False):
    """"F1 (Important, new): x" and "F1 · Minor (carried: Opus F2): x" give x; a cut falls on a word and closes a code span
    (2026-09-28 audit: gk-4, gk-5, gk-7 broke mid-span); a title the reviewer hard-wrapped ends " …" too (field audit 4)."""
    t = re.sub(r"^[^—()]{0,40}\)[^\w`]*", "", t.replace("**", "")).strip()
    t = (t if len(t) <= 120 else t[:120].rsplit(" ", 1)[0]) + (" …" if len(t) > 120 or wrapped else "")
    return t + "`" * (t.count("`") % 2)


PENDING = "\n\n  → **Answer:** pending"


def parsed_findings(text, counts):
    """The reply's finding lines, ID to (grade, title, note), after the Trigger: regrade (templates/brief.md, Rules): a Critical or Important
    one with no Trigger: line in its block, from a finding line of its ID to the next finding line or the end, counts as Minor. None when the
    lines exceed the counts line. Also the regraded (ID, grade) pairs, the counts after the regrade, and whether the lines match the counts line."""
    found, held, cur = {}, set(), None               # design look r1 F1 (Brandon, Q13): a trigger's place alone never drops a grade; a misread layout, a fence unfenced misreads included, can drop a grade under residual R2 (Q12, Q15, Q17)
    lines = [(at, ln.decode()) for at, ln in unfenced(text.encode("utf-8"))]   # a fenced line is evidence: no finding line, no trigger
    for k, (at, line) in enumerate(lines):
        quoted = bool(re.match(r"\s*(?:(?:[-*+•]|\d+[.)])\s+)*>", line))   # design r4 F22 (Brandon, Q11): a quoted line is an example: no finding line, no trigger; pre-review r1 F2: a quote inside a list item too
        if (m := FINDING.match(bare := strip_line(line))) and not quoted:
            nxt = lines[k + 1][1].strip() if k + 1 < len(lines) and lines[k + 1][0] == at + len(line.encode()) + 1 else ""   # the bullet's … only: the raw next line (pre-review r1 F3: past a fence, none, as at the base) that runs on in lower case, after a line with no closing mark, is the title's rest; a Trigger: line is not (design r1 F10)
            cur = m[1]
            found.setdefault(cur, (m[2], bullet_title(m[3], bool(re.match(r"[a-z\d(]", nxt)) and not FINDING.match(nxt) and not TRIGGER.match(strip_line(nxt)) and not re.search(r"[.!?:;)`*]$", line.rstrip()))))
        elif cur and not quoted and TRIGGER.match(bare):
            held.add(cur)
    have = tuple(sum(g == s for g, _ in found.values()) for s in GRADES)
    if counts is None or any(h > c for h, c in zip(have, counts)):
        return {}, [], counts, False                 # every bullet is ? and nothing is regraded, as before
    regraded = [(i, g) for i, (g, _) in found.items() if g != "Minor" and i not in held]   # the counts line counts by the finding lines' own grades (part 7): one count moves per regraded line (design r2 F1)
    after = tuple(c - sum(g == s for _, g in regraded) for s, c in zip(GRADES, counts[:2])) + (counts[2] + len(regraded),)
    return {i: ("Minor", t, f" (was {g}, no Trigger line)") if (i, g) in regraded else (g, t, "") for i, (g, t) in found.items()}, regraded, after, have == counts


def summary_bullets(found, counts, reply="the reply"):
    """2026-09-25 audit: a pasted heading alone reached about a third of rounds. One bullet per finding, by grade, its ID where
    the reply's finding lines parse, and '?' naming the reply for each the counts line has beyond them (2026-09-28 audit: a Fable
    look's carried Minors, in four shapes, blanked every bullet); all '?' when the parsed lines exceed the counts."""
    have = tuple(sum(g == s for g, _, _ in found.values()) for s in GRADES)
    rows = [(i, g, t, w) for i, (g, t, w) in found.items()] + [("?", s, f"not parsed, see {reply}", "") for s, h, c in zip(GRADES, have, counts or ()) for _ in range(c - h)]
    return [f"- **{i} · {g}{w}:** {t}{PENDING}" for i, g, t, w in sorted(rows, key=lambda r: GRADES.index(r[1]))]   # 2026-10-04 Afterparty: an answer left to fill held the post until the author answered


def verdict_of(text):
    """Old item 34: a truncated reply must read NONE, and a reviewer echoing the brief's instruction
    then cut off must not read as PASS, so a line naming more than one verdict word is ignored.
    The verdict is the LAST non-blank line (2026-09-25 audit: fld-10's Sol reply read PASS above its draft reasoning)."""
    lines = [l for l in text.splitlines() if l.strip()]
    s = strip_line(lines[-1]) if lines else ""
    if s.upper().startswith("VERDICT:"):
        words = set(re.findall(r"\b(PASS|FIX|ESCALATE|BLIND)\b", s.upper()))
        rest = s[8:].strip(" *").upper()
        for w in VERDICTS:
            if rest.startswith(w) and words == {w}:
                return w
    return "NONE"


def ledger_line(fdir, text, warnings):
    try:
        with open(fdir / "ledger.md", "a", encoding="utf-8", newline="\n") as f:
            f.write(f"- {now().strftime('%Y-%m-%d %H:%M %z')} {text}\n")
    except OSError as e:                        # a failed append is a warning, never a traceback
        warnings.append(f"ledger append failed: {e}")


# ---------------------------------------------------------------- the package

FENCE = re.compile(rb" {0,3}(`{3,}|~{3,})(.*)")


def unfenced(text):
    """(offset, line) for each line of the bytes outside a fenced code block, so a `#` line in a fence is no heading
    (2026-10-04, KitnEssentials 10-02 task 1: a fenced .toc file cut the brief). CommonMark: three or more backticks
    or tildes after up to three spaces; no backtick in a backtick fence's info string; the same mark, as long, closes it."""
    fence, at = None, 0
    for line in text.split(b"\n"):
        m = FENCE.match(line)
        if fence:
            fence = None if m and m[1][:1] == fence[:1] and len(m[1]) >= len(fence) and not m[2].strip() else fence
        elif m and not (m[1][:1] == b"`" and b"`" in m[2]):
            fence = m[1]
        else:
            yield at, line
        at += len(line) + 1


def heading_index(path):
    return [re.sub(r"\s+#*$", "", m.group(1)).strip() for _, line in unfenced(read_text(path).encode())
            if (m := re.match(r"#+\s+(.+?)\s*$", line.decode()))]


def context_lines(cfg, primary, reference):
    """One function for the pre-flight and for context.md: rubric sections, lookups, the reference, and the paths it names (the Neon lane's read rules)."""
    lines, warnings, found, wanted, paths = [], [], 0, 0, []
    for c in cfg.get("context", []):
        path = resolve_under(primary, c["path"])
        role = c.get("role", "rubric")
        if role == "reference-code":
            if reference:
                if not (ref := (path / reference).resolve()).is_relative_to(path): raise Exit(64, f"--reference {reference} resolves outside the reference-code folder {path}")   # Brandon, Q5-A (2026-11-20): every lane; a Neon read rule on a folder opens all below it (Sol F4, Astra F4)
                lines.append(f"- reference code (a port or a module with a reference): {ref}"); paths.append(ref)   # resolved once: the package line and the read rule name the same path (Sol R2 F3, Astra F18)
            continue
        if role == "lookup":
            lines.append(f"- look up and cite only: {path}"); paths.append(path)
            continue
        heads = heading_index(path) if path.is_file() else []
        secs = c.get("sections", [])
        wanted += len(secs)
        if not path.is_file():
            warnings.append(f"rubric file not found: {path}")
            wanted += 1                          # a missing file fails the pre-flight like a missing section (2026-09-22 review)
        for s in secs:
            if s in heads:
                found += 1
            else:
                warnings.append(f'rubric section not found: "{s}" in {path}')
        lines.append(f"- read first: {path}" + (f", sections: {'; '.join(secs)}" if secs else "")); paths.append(path)
    return lines, warnings, found, wanted, paths


INSERTS = {"design": ("design",), "prereview": ("diff",), "diff": ("diff",), "lastlook": ("diff", "lastlook")}   # a panel's brief is the host's own


def assemble(brief, kind, lane, resume, warnings):
    """The shared text plus the kind's insert at the end of part 2 (2026-09-25 audit: every field phase derived seat
    briefs by shell edit, and fld-10's last look lost its insert); a Claude seat's design round is the Fable look.
    A confirming question (--resume) and a brief with no part 3 (a verdict-only rerun) stay narrow (pre-review F1)."""
    text = Path(brief).read_bytes()
    names = () if resume else INSERTS.get(kind, ()) + (("lastlook",) if kind == "design" and lane in AGENT_OF else ())
    heads = [(a, line) for a, line in unfenced(text) if line.startswith(b"#")]
    if kind in INSERTS and any(re.match(rb"#+ (Design|Diff|Fable-look|Panel) insert", line) for _, line in heads):   # a confirming question too (Sol diff r1 F1)
        raise Exit(64, f"{brief} already carries an insert: write the shared text only, and the tool adds the {kind} insert")
    if (at := next((a for a, line in heads if line.startswith(b"## 3.")), None)) is None:
        warnings += ["the brief has no `## 3.` part outside a fence, so no insert was added (a verdict-only rerun needs none)"] if names else []
        return text
    if not any(re.match(rb"## \d+\. Final check", line) for _, line in heads):   # field audit 4: Moving Day phase 13's four design briefs ended at part 6, 3 read NONE
        raise Exit(64, f"{brief} has no `## <n>. Final check` part outside a fence: templates/brief.md part 7 asks for the counts and VERDICT lines")
    add = b"".join(b"### " + (PLUGIN / "templates" / f"brief-{n}.md").read_bytes().replace(b"\r\n", b"\n").lstrip(b"# ").rstrip(b"\n") + b"\n\n" for n in names)
    return text[:at] + add + text[at:]


def write_package(root, args, primary, fdir, kind, ctx):   # ctx: prepare's one context_lines result, so no config here (Sol R3 F2, Astra F26)
    """The package folder .parsec\\ at root; returns the subject hashes, the warnings and the paths context.md names."""
    pkg = root / ".parsec"
    if pkg.exists():
        shutil.rmtree(pkg)
    pkg.mkdir(parents=True)
    shutil.copyfile(args.brief, pkg / "brief.md")                          # the same bytes
    lines, warnings, _, _, read = ctx                   # prepare's one context_lines result
    lines.insert(0, f"- your lane, {args.lane.capitalize()}: {SHELL_READS if args.lane in ('astra', 'sol') else SEAT_READS if args.lane in AGENT_OF and args.sub == 'run' else FILE_READS}")
    ev = [(pkg / "evidence" / f"{k}-{src.name}", src) for k, src in enumerate([Path(f) for f in args.file or []], 1)]   # resolved and checked in prepare, never resolved again after a rerun's rename (Astra diff r3 F19 of 0.1.55, R11)
    lines += [f"- evidence: .parsec/evidence/{dst.name} is a copy of {src.name}" for dst, src in ev]   # 2026-09-23: a reviewer looked for notes.md by its own name; never the path, which can name a lane
    subject = {}
    for name in (("spec.md",) if kind != "panel" else ()):   # a design round has the spec (prepare); a gate round packs it when there is one (Brandon, 2026-09-23: A+); no task list since direct-build (2026-11-25)
        if (fdir / name).is_file():
            shutil.copyfile(fdir / name, pkg / name)
            subject[name[:-3]] = sha256(pkg / name)   # the packaged bytes: a save just after the copy is never recorded as reviewed (Astra diff r1 F1 of 0.1.55, R6)
    if subject and kind != "design":
        lines.append(f"- design: {' and '.join(f'.parsec/{n}.md' for n in subject)}, the reviewed design")
        lines += [f"- amendment {k}: {r['reason']}" for k, r in enumerate([r for r in records(fdir) if "reason" in r], 1)] or ["- amendments: none"]
    if kind != "panel" and (fdir / "notes.md").is_file():   # 2026-09-28 audit: briefs sent reviewers to notes.md, which no package held (gk-8, gk-9, gk-12b)
        shutil.copyfile(fdir / "notes.md", pkg / "notes.md")
        lines.append("- notes: .parsec/notes.md, the brainstorm record")
    (pkg / "context.md").write_text("# Context\n\n" + "\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    if kind in ("prereview", "diff", "lastlook"):
        rng = f"{args.base}..{args.head}"
        for name, cmd in (("commits.txt", ["log", "--oneline", rng]), ("stat.txt", ["diff", "--stat", rng]),
                          ("diff.patch", ["diff", "--no-color", "--no-ext-diff", rng])):
            r = subprocess.run(["git", *cmd], cwd=str(primary), env=child_env(), capture_output=True, creationflags=NO_WINDOW)
            if r.returncode:
                raise Exit(64, f"git {cmd[0]} {rng} failed: {r.stderr.decode('utf-8', 'replace')[-200:]}")
            (pkg / name).write_bytes(r.stdout)
    for dst, src in ev:
        dst.parent.mkdir(exist_ok=True)
        shutil.copyfile(src, dst)
    return subject, warnings, read


# ---------------------------------------------------------------- worktrees

def worktree_path(cfg, primary, feature_rel, kind, lane):
    name = f"{primary.name}-{feature_rel.replace('/', '-')}-{kind}-{lane}"
    return resolve_under(primary, cfg["worktrees"]) / "_review" / name


def tree_writes(path):
    """git status with ignored and untracked entries, less the package: any entry IS a write."""
    out = git_out(["status", "--porcelain", "--ignored", "--untracked-files=all"], path)
    return [l for l in out.splitlines() if l.strip() and not l[3:].lstrip('"').startswith(".parsec/")]


def ensure_worktree(primary, path, head):
    listed = [p.resolve() for p in worktree_list(primary)]
    if path.exists() and path.resolve() in listed:
        git_out(["checkout", "--detach", "--force", head], path)
        if tree_writes(path):                    # old item 98: a reused tree carried leftovers into every later round
            remove_worktree(primary, path)
        else:
            return
    git(["worktree", "prune"], primary)
    path.parent.mkdir(parents=True, exist_ok=True)
    git_out(["worktree", "add", "--detach", str(path), head], primary)


def unlink_links(top):
    """Links are removed as links, never walked into (2026-09-13: a recursive delete followed one out)."""
    os.chmod(top, 0o777)
    for e in os.scandir(top):
        if e.is_symlink() or e.is_junction():
            os.unlink(e.path)
        elif e.is_dir(follow_symlinks=False):
            os.chmod(e.path, 0o777)
            unlink_links(e.path)
        else:
            os.chmod(e.path, 0o666)


def remove_worktree(primary, path):
    path = Path(path)
    if path.is_symlink() or path.is_junction():
        raise Exit(64, f"{path} is a link; refused before anything was scanned")
    if not path.is_dir():
        raise Exit(64, f"{path} is not a directory")
    listed = [p.resolve() for p in worktree_list(primary)]
    if path.resolve() not in listed[1:]:        # old item 107: a removal tool handed the wrong path removes it
        raise Exit(64, f"{path} is not a non-primary worktree of {primary}")
    unlink_links(path)
    try:
        shutil.rmtree(path)                      # our own delete, so a held handle leaves the tree LISTED for a retry
    except OSError as e:
        raise Exit(1, f"{path}: a file is held open or undeletable ({e.filename}); the tree is left in place")
    git(["worktree", "prune"], primary)


# ---------------------------------------------------------------- launching a CLI

def last_write_age(paths):
    ages = []
    for p in filter(None, paths):
        try:
            ages.append(time.time() - os.stat(p).st_mtime)
        except OSError:
            pass
    return f"{int(min(ages))} s ago" if ages else "no file yet"


def kill_tree(p):
    """Old item 71: end the child FIRST while alive, so cmd.exe, node and the CLI do not outlive it; it never raises, and each wait ends after 10 s (0.1.40 Sol diff r1 F1)."""
    try:
        if os.name == "nt" and subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], env=child_env(), capture_output=True, creationflags=NO_WINDOW, timeout=10).returncode == 0:
            return p.wait(10)                    # the tree is gone
    except Exception:                            # taskkill could not start or ran past 10 s, or the child outlived it: the child alone, below
        pass
    try:
        p.kill(); p.wait(10)                     # no tree kill, or it failed: at least the child, and never a wait without end
    except Exception:                            # already gone, or still alive after 10 s: the caller goes on
        pass


def run_child(argv, cwd, env, stdin, out_path, err_path, watch):
    """Returns (exit code or None on the cap, seconds). Prints only the 'still running' lines, flushed."""
    start, said = time.time(), set()
    with open(stdin or os.devnull, "rb") as fin, open(out_path, "wb") as fout, \
            (fout if err_path == out_path else open(err_path, "wb")) as ferr:
        p = subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=fin, stdout=fout, stderr=ferr, creationflags=NO_WINDOW)
        while p.poll() is None:
            elapsed = time.time() - start
            if elapsed >= CAP_SECONDS:
                kill_tree(p)
                return None, int(time.time() - start)
            for m in STILL_MINUTES:
                if elapsed >= m * 60 and m not in said:
                    said.add(m)
                    print(f"still running: {int(elapsed // 60)} min, last write {last_write_age(watch())}", flush=True)
            time.sleep(min(POLL_SECONDS, 1.0))      # the child's exit is noticed within a second
    return p.returncode, int(time.time() - start)


def program(row):
    prog = shutil.which(row["command"][0])       # CreateProcess does not apply PATHEXT; codex is codex.CMD
    if not prog:
        raise Exit(64, f"{row['command'][0]} not found on PATH")
    return prog


def codex_argv(row, tier, reply, session):
    argv = [program(row), *row["command"][1:], *CODEX_FLAGS, "-m", row["model"], "-c", f"model_reasoning_effort={row['effort']}",
            "-c", f"service_tier={tier}",       # 2026-09-22: every round one night inherited the desktop app's Fast toggle
            "--output-last-message", str(reply)]
    return argv + (["resume", session, "-"] if session else ["-"])    # flags BEFORE resume (codex 0.153.4); never --last


def kimi_argv(row, session, empty):
    empty.mkdir(parents=True, exist_ok=True)     # old item 17: a canary skill loaded without --skills-dir
    argv = [program(row), *row["command"][1:], "-m", row["model"]]
    if session:
        argv += ["--session", session]           # exactly the token printed after -r, prefix included (owed 11)
    else:
        argv += ["--agent-file", str(PLUGIN / "lanes" / "kimi-reviewer.md")]   # the lane's only read-only control
    return argv + ["--skills-dir", str(empty), "--output-format", "text", "-p", PROMPT]


def muse_argv(row, session):
    return [program(row), *row["command"][1:], *MUSE_FLAGS, "--model", row["model"], "--effort", row["effort"],
            "--session-id", session, PROMPT]     # one flag starts a new session and resumes an old one (P1, P2); the prompt is last


def seat_argv(model, effort, session, resumed, read):   # C7: --effort; C8: an --add-dir per folder context.md names, as the file tools reach no other
    return [program({"command": CLAUDE}), *CLAUDE[1:], *SEAT_FLAGS, "--model", model, "--effort", effort, "--resume" if resumed else "--session-id", session,
            *add_dirs(read)]


def add_dirs(read):                              # Sol diff r1 F2, r2 F2: only a file grants its parent; a missing path, or one moved during these checks, grants nothing wider
    return [a for d in sorted({str(p.parent if p.is_file() else p) for p in read if p.exists()}) for a in ("--add-dir", d)]


def icon_files(roots):   # each root a file or a folder; 2026-12-05 P3, P5: the Neon lane denies each such file by its exact path, as agy matched no glob (P2)
    def head(p):
        with p.open("rb") as f: return f.read(4)
    return [p for r in roots for p in ([r] if r.is_file() else (Path(d) / n for d, _, ns in os.walk(r) for n in ns)) if head(p) in AGY_ICONS]


def neon_argv(row, tree, log, session, read):   # no --mode: auto, held read-only by the settings (P4); the id's suffix picks the effort
    (settings := log.with_name("agy-settings.json")).write_text(json.dumps({"permissions": {"allow": [f"read_file({p.as_posix()})" for p in read], "deny": AGY_DENY + [f"read_file({p.as_posix()})" for p in icon_files([tree.resolve(), *read])]}}), encoding="utf-8")   # C7: a path context.md names outside the tree was soft-denied without its rule; the tree holds the package's evidence; AGY_DENY first, as agy.log cuts the line at 15,000 characters (P8)
    return [program(row), *row["command"][1:], "-p", PROMPT, "--model", row["model"], "--add-dir", str(tree.resolve()), "--output-format", "json", "--log-file", str(log.resolve()),
            "--settings", str(settings.resolve())] + (["--conversation", session] if session else [])   # Opus pre-review F1: a file, as a reference folder held 1,936 icon-typed files, past the Windows limit of 32,767 characters inline (P8: agy reads the path)


def codex_session_file(session):
    hits = list((Path.home() / ".codex" / "sessions").rglob(f"*{session}*.jsonl")) if session else []
    return hits[0] if hits else None


def claude_session_file(session):               # C4: claude -p writes nothing to its streams until it ends; only this file grows
    hits = list((Path.home() / ".claude" / "projects").glob(f"*/{session}.jsonl"))
    return hits[0] if hits else None


def kimi_session_file(home, tree_name):
    root = Path(home) / "sessions"
    cands = [p for p in root.glob(f"wd_{tree_name}_*/session_*/agents/main/wire.jsonl")] if root.is_dir() else []
    return max(cands, key=lambda p: p.stat().st_mtime) if cands else None


def muse_session_file(session):
    hits = list((Path.home() / ".local" / "share" / "muse" / "sessions").glob(f"*/*/*/{session}/session.jsonl"))
    return hits[0] if hits else None             # P4: reply.md and standard error stay still; only this file grows


def agy_reply(folder, capped=False):   # (conversation id or None, warnings); 2026-11-20 P5: a clean run's response becomes reply.md; C4: a cut run has none; capped: the tool's cap ended it (Sol R2 F4)
    try: j = json.loads((folder / "agy.json").read_text(encoding="utf-8"))   # Sol diff r1 F1: strict UTF-8; errors="replace" turned bytes that are not UTF-8 inside the response into a clean object and its verdict
    except (OSError, ValueError): j = None       # UnicodeDecodeError is a ValueError: the status NONE path
    with contextlib.suppress(OSError): log = ""; log = read_text(folder / "agy.log")   # Sol diff r1 F2: a log missing or held open is no evidence of the deny rules, never a raise that leaves the round pending
    j = j if isinstance(j, dict) else {"status": "NONE", "error": "agy.json is missing or not one JSON object"}
    w = ([f"agy status {j.get('status')}: {str(j.get('error') or '')[:200]}"] if j.get("status") != "SUCCESS" else []) + ([f"agy finished_reason: {j['finished_reason']}"] if "finished_reason" in j else []) + (["a soft-denied step ended the run (denied_actions in agy.json)"] if "denied_actions" in j else []) + (["agy response is blank or missing"] if j.get("status") == "SUCCESS" and not (isinstance(j.get("response"), str) and j["response"].strip()) else [])   # P3, C7; Fable F2: the one no-reply path that named no cause
    w += [] if (m := re.search(r"CLI settings initialized: permissions=&\{.*?Deny:\[([^\]]*)\]", log)) and set(AGY_DENY) <= set(m[1].split()) else ["agy.log shows no deny rules, or not all of AGY_DENY: the read-only settings may not have applied"]   # P8: agy logs the settings it applied; Fable F4: a later agy that drops them would run the reviewer with a shell
    (folder / "reply.md").unlink(missing_ok=True)   # Sol F6, Astra F8: never a stale reply, nor the partial text of a run that warned
    if not w and not capped and isinstance(j.get("response"), str) and j["response"].strip(): (folder / "reply.md").write_text(j["response"], encoding="utf-8", newline="\n")
    return (j.get("conversation_id") if isinstance(j.get("conversation_id"), str) else None), w


def session_of(lane, transcript_text):
    if lane == "kimi":
        m = re.findall(r"kimi -r (session_[0-9a-f-]+)", transcript_text)   # printed only when the round ends
        return m[-1] if m else None
    m = re.search(r"session id:\s*([0-9a-f-]{36})", transcript_text)       # the header, before the first token
    return m.group(1) if m else None


def tier_readback(session):
    """codex writes thread_settings_applied only on a resume; an unknown tier value is accepted silently."""
    f = codex_session_file(session)
    if not f:
        return None
    hits = re.findall(r'"service_tier":("[^"]*"|null)', read_text(f))
    return hits[-1].strip('"') if hits else None


# ---------------------------------------------------------------- rounds

def pretty_name(lane, kind, n):
    if kind == "prereview":
        return "Opus Pre-Review"
    if kind == "lastlook":
        return f"{lane.capitalize()} Last Look"    # 2026-09-22: five Opus last looks were labelled Fable
    return f"{lane.capitalize()} R{n} {kind.capitalize()} Round"


def prepare(args, launch):
    primary = primary_of(args.repo)
    cfg = load_config(primary)
    drv = host(args.driver)                      # any-driver B4: before anything is written
    codex_lane = cfg.get("reviewer", {}).get("codex_lane", "sol")
    named, args.lane = args.lane, args.lane or codex_lane   # the config's lane when none is named (2026-09-22 review)
    if not named and (args.lane not in CLI_LANES or args.lane == "neon"):   # Brandon, Q4-A (2026-11-20): Neon runs only with --lane neon, never as the config's default
        raise Exit(64, f"lane {args.lane} (from the config's codex_lane) " + ("runs only by name: pass --lane neon" if args.lane == "neon" else "is not a lane"))   # r3, r4: before anything is written, a panel folder included
    if args.lane in AGENT_OF and launch == (drv[0] == "claude"):   # Q4 A: inside Claude Code the seats stay subagents; outside it the tool runs them on claude -p
        raise Exit(64, "under Claude Code the opus and fable seats are subagents: round prepare, then dispatch the agent" if launch else f"under {drv[1]} the opus and fable seats run as lanes: round run --lane {args.lane}")
    dm, cli, swap = driver_model(drv[0], args.driver_model), args.lane in CLI_LANES, None
    if cli:                                      # before anything is written
        row = lane_row(args.lane)
        try:                                     # Sol diff r1 F5: only lane_model's refusal falls back, never a missing row
            *swap, swapped = lane_model(args.lane, row, drv[0], *dm[:2], "neon" if args.lane == codex_lane else None)
        except Exit:
            if named or dm[0] is None:           # only the match refusal of an unnamed run falls back; an unread model never does
                raise
            args.lane = "neon"                   # Brandon, Q-A: "A Fall to Neon"; no codex driver runs Neon's model, and the Neon-by-name refusal is for the config's own lane
            *swap, swapped = lane_model("neon", row := lane_row("neon"), drv[0], *dm[:2], None)
    fdir, frel = feature_dir(cfg, primary, args.feature, args.round if args.kind == "panel" else None)   # 0.1.9 last look F1: a diff round 1 made a panel folder
    if args.kind in ("prereview", "diff", "lastlook") and not args.base:
        raise Exit(64, f"--base is required for {args.kind}")
    if not args.head:                            # 2026-09-22 16:45: two panel rounds died in the parser wanting a range a panel has not
        if args.kind != "panel":
            raise Exit(64, f"--head is required for {args.kind}")
        args.head = git_out(["rev-parse", "--short", "HEAD"], primary).strip()
    if not Path(args.brief).is_file():
        raise Exit(64, f"brief not found: {args.brief}")
    folder = round_folder(fdir, args.kind, args.round, args.lane)
    files = [Path(f).resolve() for f in args.file or []]   # inside the round folder, the rerun's rename would move it away mid-round (2026-09-23, Sol)
    moved = folder.parent.resolve() / folder.name           # the entry a rerun renames: its parent resolved, as a feature named through a junction keeps that spelling in folder (Sol diff r1 F2 of 0.1.56); never followed itself, as the rename moves a junction's entry, not its target (Sol diff r2 F3)
    if len(set(files)) < len(files) or not all(f.is_file() and not f.is_relative_to(moved) for f in files):   # these three before any write (2026-09-23 pre-review: a new panel's folder was left behind)
        raise Exit(64, f"--file {' '.join(args.file)}: missing, given twice, or inside {folder.name}")
    ctx = context_lines(cfg, primary, args.reference)   # Q5-A: an outside reference is refused here, before anything is written; context.md and the read rules share this one result (Sol R2 F3, Astra F18)
    args.base, args.head = [c and git_out(["rev-parse", "--verify", f"{c}^{{commit}}"], primary).strip() for c in (args.base, args.head)]   # full ids: "HEAD" in a reused review worktree named its old commit (2026-09-23, Astra)
    if args.lane == "neon" and (agents := [p for p in git_out(["ls-tree", "-z", "--name-only", args.head], primary).split("\0") if p.casefold() in (".agents", ".agent", "_agents", "_agent")]):   # 2026-11-20 build-time finding: agy loaded the tree's .agents/hooks.json and ran its hooks, which the deny rules do not cover; mcp_config.json unprobed; any case, as Windows ignores it, read from the root entries with -z so no path is quoted (security review); the four root folders agy's own skill agy-customizations names, each of whose hooks.json ran in the probes after Fable last look r1 F1 (Brandon: "Refuse such a tree (Recommended)"; Q7: "Refuse all four (Recommended)")
        raise Exit(64, f"lane neon refuses head {args.head[:12]}: it tracks {', '.join(agents)}, and agy loads a root .agents/, .agent/, _agents/ or _agent/ folder (its agy-customizations skill) and runs its hooks outside the deny rules; review this head on another lane")
    if args.kind == "design" and not (fdir / "spec.md").is_file():
        raise Exit(64, f"design round without spec.md in {fdir}")
    lines = [l.decode() for _, l in unfenced(read_text(fdir / "spec.md").encode())] if args.kind != "panel" and (fdir / "spec.md").is_file() else []   # every round that packs the spec (write_package)
    at = next((k + 1 for k, l in enumerate(lines) if re.match(r" {0,3}##\s+Decision summary\b", l, re.I)), len(lines))   # a heading as CommonMark reads it: up to 3 spaces, the hashes, then whitespace (Sol diff r1 F2)
    words = len(" ".join(lines[at:next((k for k in range(at, len(lines)) if re.match(r" {0,3}#{1,6}(?:\s|$)", lines[k])), len(lines))]).split())   # only a heading ends the summary; ##text is text (Sol diff r1 F1)
    log = next((l.strip() for l in lines if re.match(r" {0,3}##\s+(?:\d+\.\s+)?(?:amendment|change ?log|change record|questions from)", l, re.I)), None)   # ## only, anchored at the heading text: a deeper level holds design sections, a later word may name record.json (H-Q4, Fable poll)
    if words > 150 or log:                       # field audit 4 (H9): summaries of 545 to 636 words went to Brandon; appended logs of about 2,290 lines rode in every package
        raise Exit(64, "spec.md: " + (f"its decision summary has {words} words, at most 150" if words > 150 else f"{log} is an appended change log: the history lives in the ledger's amendment lines") + " (templates/spec.md)")
    if launch:
        program(row if cli else {"command": CLAUDE})   # before anything is written (2026-09-23 last look: a new panel's folder was)
    warnings = [w for w in (dm[2], cli and swapped) if w] + ([f"--fast applies to codex lanes only: {args.lane} runs on its own tier"] if args.fast and args.lane not in ("astra", "sol") else [])
    stale = folder.exists() and not (folder / "record.json").is_file() and (folder / "pending.json").is_file()
    if stale and launch:                            # before the number check: an uncollected old-style round named round 1 (Kimi r2); a CLI round may still run
        raise Exit(64, f"{folder} was never collected: run round collect first")
    mine = [r for r in records(fdir) if (r.get("kind"), r.get("lane")) == (args.kind, args.lane)]
    nxt = 1 + max((r["round"] for r in mine if r.get("verdict") in VERDICTS), default=0)
    if args.round != nxt and not (mine and mine[-1].get("round") == args.round and mine[-1].get("verdict") not in VERDICTS):   # r1 (Sol): an old-style round with no verdict reruns under its number
        raise Exit(64, f"round {args.round}: {args.lane}'s next {args.kind} round is {nxt}; each lane counts its own rounds of a kind from 1, and a round with no verdict reruns under its number")   # 2026-09-22 KitnEssentials: a first diff round ran as r3 after design r1 and prereview r2
    resume, last = getattr(args, "resume", None), mine[-1].get("session") if mine else None   # round run has no --resume
    last = None if last in (None, "", "unknown") else last
    if cli and not args.fresh and last and (old := mine[-1].get("model")) != swap[0] and (alt := (row.get("alternate") or {}).get("model")) in (old, swap[0]):   # a resumed agy conversation that changes model between Neon and Carbon is unprobed (models/agy-cli.md)
        raise Exit(64, f"{args.lane} ran {old} in its last {args.kind} round and would run {swap[0]} now: run this round with --fresh and the earlier rounds' briefs and replies passed by --file from their own folders (debate, Continuity)")
    if resume and (args.fresh or not mine or last not in (None, resume)):   # before any write (2026-09-23, Q2): the id is checked against the record
        raise Exit(64, f"--resume {resume}: needs an earlier {args.kind} round of {args.lane}, no --fresh, and the agent its newest record names ({last})")
    session = resume
    if launch and not args.fresh and mine:       # an agent round resumes only on --resume (design r1, F1)
        session = last
        if not session:
            warnings.append("newest record of this lane has no session id: fresh round")
    sent = assemble(args.brief, args.kind, args.lane, session if launch and args.lane in AGENT_OF and args.kind in ("lastlook", "design") and any(r.get("verdict") in VERDICTS and r.get("session") == session for r in mine) else resume, warnings)   # before any write: a refused brief leaves nothing behind; a seat's resumed look after a verdict is the confirming question, with no insert, as a prepared one (templates/brief.md); a retry after NONE is still the first look, even after an earlier gate's look (Astra diff r1 F1, r2 F1; collect reads it so)
    if args.round > (cap := 2 if args.kind in ("design", "diff") else 5):   # review-chain (Brandon, 2026-12-03: "cap all reviews at 2 rounds"): a warning, never a refusal; a pre-review, a panel and a last look keep 5
        warnings.append(f"{args.lane}'s {args.kind} round {args.round}: past the cap of {cap} rounds of one lane and kind, so it runs only on Brandon's word" + ", as the last look's confirming round or after a gate restart" * (cap == 2) + " (debate; old item 24)")
    if folder.exists():
        k = dead_rename(folder)                  # field audit 4: a prepared agent round, never dispatched, was hand-edited, renamed or deleted in 4 slices
        warnings += [f"the uncollected package is now {folder.name}.dead{k}: dispatch the new one, and stop any agent sent the old one"] if stale else []
    if session:                                  # no guard: a quote of the tag or of its phrase suppressed it (pre-review F2, Sol diff r1 F3)
        sent = sent.rstrip(b"\n") + b"\n" + CONTINUITY.encode("utf-8")
    if not fdir.is_dir():                        # a new panel, round 1 (feature_dir): the one feature folder the tool makes
        fdir.mkdir(parents=True)
        (fdir / "ledger.md").write_text(f"# Panel {fdir.name}\n\nMade by parsec on {stamp()}.\n", encoding="utf-8", newline="\n")
    folder.mkdir(parents=True)
    (folder / "brief.md").write_bytes(sent)
    named = set(re.findall(r"`([\w./\\-]+\.(?:md|json|txt|log|patch))(?::[\d-]+)?`", read_text(args.brief)))   # the driver's text, not the inserts'
    args.brief = str(folder / "brief.md")        # the package, stdin and the hash all take the assembled text (Astra, Fable, 2026-09-25)
    tree = worktree_path(cfg, primary, frel, args.kind, args.lane)   # every lane reads the code at --head (2026-09-23: seven phases gave Opus and Fable the primary)
    ensure_worktree(primary, tree, args.head)
    held = {Path(p).name for p in git_out(["ls-files", "-z"], tree).split("\0")} if named else set()   # 0.1.20 last look: a bare plugin.json, at .claude-plugin/plugin.json, warned
    given, skip = args.file or [], held | {"reply.md", "record.json", "summaries.md", "pending.json", "spec.md", "notes.md"}   # an older folder's tasks.md goes as evidence when named (direct-build B5)
    loose = {n: p for n in sorted(named) if (p := resolve_under(fdir, n)).is_file() and p.is_relative_to(fdir.resolve()) and not p.is_relative_to(moved)   # pre-review F1: the path as named, never another folder's
             and p.name not in skip | {Path(f).name for f in given}}
    args.file = [str(f) for f in files] + sorted({str(p) for p in loose.values()})   # 2026-10-04 Afterparty ap-13: 27 rounds warned of a named feature-folder file and went without it; each --file by the path checked above (R11)
    warnings += [f"packed {n} from the feature folder as evidence (the brief named it)" for n in loose]
    model, effort, agent = (*swap, None) if cli else agent_seat(args.lane)   # a seat never swaps (Q2c A)
    if launch:
        subject, w, read = write_package(tree, args, primary, fdir, args.kind, ctx)   # one config read for context.md and the Neon read rules (Sol F3, Astra F3)
        if args.kind == "design":
            shutil.copyfile(tree / ".parsec" / "spec.md", folder / "spec.md")   # the bytes sent and hashed (R6)
    else:
        subject, w, _ = write_package(folder, args, primary, fdir, args.kind, ctx)
    warnings += w
    root = tree if launch else folder               # 2026-09-28 audit: gk-9's Sol R1 searched all of KitnDev for a canvas file (617 s)
    warnings += [f"the brief names {n}, which neither the package nor the code root holds: pass it with --file, unless the branch creates it"
                 for n in sorted(named) if n not in loose and Path(n.replace("\\", "/")).name not in {Path(f).name for f in given} | {"reply.md", "record.json", "summaries.md", "pending.json"}   # pre-review F1, Sol diff r1 F2
                 and not any((b / n).exists() for b in (root, root / ".parsec", tree)) and n not in held]
    if args.kind in ("prereview", "diff", "lastlook") and not any(re.search(r"(?<![a-z])(?:gate|check|test)(?!s[a-z]|[a-rt-z])|\.log$", Path(f).name, re.I) for f in given):   # 2026-09-28 audit: gate logs in 4 of 16 phases; field audit 4: other files kept it silent; pre-review F5, Sol F1: never inside a word
        warnings.append("no --file named like a gate log (gate, check, test or .log in its name): pass the gate log, or the reviewer marks every test claim unverified")
    pending = {"kind": args.kind, "round": args.round, "lane": args.lane, "head": args.head, "base": args.base,
               "start": stamp(), "brief_sha256": sha256(args.brief), "tier": "fast" if args.fast and args.lane in ("astra", "sol") else "default",
               "model": model, "effort": effort, "agent": agent, "resumed": bool(session), "session": session or (str(uuid.uuid4()) if args.lane == "muse" or launch and not cli else None),   # D3: muse, and a seat on claude -p (C4), take the tool's own id from round 1
               "subject": subject, "worktree": str(tree), "feature": frel, "driver": drv[0], "driver_model": dm[0], "warnings": warnings,
               **({"said_from": f.stat().st_size if (f := claude_session_file(session)) else 0} if launch and not cli else {})}   # a resumed seat counts only what this round adds; saved before the run, so a stopped one still counts (Sol diff r1 F1)
    write_json(folder / "pending.json", pending)
    for wl in warnings:                          # field audit 4: round run printed them only after the lane had finished
        print(f"warning: {wl}", flush=True)
    if not launch:
        print(f"task name: {pretty_name(args.lane, args.kind, args.round)}")
        print(f"brief: {folder / '.parsec' / 'brief.md'}")   # 2026-09-23: four phases hunted for the package
        print(f"code root: {tree} at {args.head}, a review worktree that round close removes")
        patch = folder / ".parsec" / "diff.patch"
        if patch.is_file():
            n = len(read_text(patch).splitlines())   # 2026-09-24 fld-11: 2,000 lines of a 96 KB patch passed the Read tool's token cap
            print(f"diff.patch: {n} lines (Read pages {max(100, min(2000, n * 40000 // max(1, patch.stat().st_size) // 100 * 100))} lines at a time)")
        print(f"report path: {folder / 'reply.md'}")
        return 0
    return run_round(args, primary, fdir, folder, pending, tree, read)


def checkout_entries(checkout, feature_rel):
    """The checkout's status entries less the feature folder's: -z quotes no path, and --no-renames makes a rename its two paths (any-driver B6, Sol design r2 F3)."""
    out = git_out(["status", "--porcelain", "-z", "--no-renames", "--ignored", "--untracked-files=all"], checkout).split("\0")
    return {e for e in out if e and not (feature_rel and (e[3:] == feature_rel or e[3:].startswith(feature_rel + "/")))}


def claude_said(session, start):
    """The assistant messages the session file gained from `start`; None when that cannot be read (any-driver B6: K4): a run that ends always adds its reply's record."""
    out = []
    with contextlib.suppress(OSError):
        data = f.read_bytes() if (f := claude_session_file(session)) else b""
        for line in data[start:].splitlines() if len(data) >= start else []:
            with contextlib.suppress(ValueError): out += [r["message"]] if isinstance(r := json.loads(line), dict) and r.get("type") == "assistant" and isinstance(r.get("message"), dict) else []   # a line that is no record is skipped, as tools/hooks.py skips one
    return out or None


def tokens(said, classes=("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")):
    """A run's tokens by the model each record names and by class, cache writes of both lifetimes as one, or None; each message id counts once, as Claude Code writes a record per block (harness audit, 2026-12-22: no record held a token count)."""
    out = {}
    for m in {m.get("id"): m for m in said or [] if isinstance(m.get("usage"), dict)}.values():
        out[m.get("model")] = {c: out.get(m.get("model"), {}).get(c, 0) + (m["usage"].get(c) or 0) for c in classes}
    return out or None


def author(args):
    """The spec's author on claude -p outside Claude Code (any-driver part two, S2): only spec.md is its to write (C9); any other change is reported, never reverted."""
    drv = host(args.driver)                      # B8: before the config, so the refusal shows before setup too
    if drv[0] == "claude":
        raise Exit(64, "under Claude Code the author is a subagent: dispatch agents/author.md (brainstorm)")
    primary = primary_of(args.repo)
    cfg = load_config(primary)
    fdir, _ = feature_dir(cfg, primary, args.feature)
    if not Path(args.prompt).is_file(): raise Exit(64, f"prompt not found: {args.prompt}")
    prog = program({"command": CLAUDE})
    mine = [r for r in records(fdir) if r.get("kind") == "author"]
    n, last = 1 + max((r["round"] for r in mine), default=0), None if args.fresh or not mine else mine[-1].get("session")
    session, resumed, folder = last or str(uuid.uuid4()), bool(last), fdir / "rounds" / f"author-r{n}"
    try:                                         # Q-G2 A (Sol diff F2, Astra diff r1 F1): a live run's lock is held open, so Windows refuses its deletion; of two runs started at once only one creates it
        (lock := Path(tempfile.gettempdir()) / f"parsec-author-{hashlib.sha256(os.path.normcase(folder.resolve()).encode()).hexdigest()[:16]}.lock").unlink(missing_ok=True)   # outside the feature folder, so never a file the author check names (Astra diff r2 F11)
        hold = open(lock, "xb")                  # held until the record is written
    except (PermissionError, FileExistsError) as e:
        raise Exit(64, f"author r{n} is still running in {folder} (another author command of this feature): wait for it to end") from e
    if (folder / "record.json").exists(): hold.close(); lock.unlink(); raise Exit(64, f"author r{n} ended while this run read the records: run it again")   # Astra diff r2 F10: a round chosen before the lock
    if folder.exists(): dead_rename(folder)      # B9: a run the host or Brandon ended left no record.json
    folder.mkdir(parents=True)
    sent = Path(args.prompt).read_bytes()
    if not resumed:                              # the body names templates/spec.md "in this plugin's folder"
        sent = f"{read_text(PLUGIN / 'agents' / 'author.md').split('---', 2)[2].strip(chr(10))}\n\nThis plugin's folder: {PLUGIN}\n\n".encode() + sent
    (folder / "prompt.md").write_bytes(sent)
    top = Path(git_out(["rev-parse", "--show-toplevel"], args.repo).strip()).resolve()
    read = [resolve_under(primary, cfg["docs_root"]), top, PLUGIN, *(resolve_under(primary, c["path"]) for c in cfg.get("context", []))]   # a reference-code folder whole: the author has no --reference
    frel = fdir.resolve().relative_to(top).as_posix() if fdir.resolve().is_relative_to(top) else None
    snap = lambda: {r: (s.st_size, s.st_mtime_ns) for p in fdir.rglob("*") if p.is_file() and (r := p.relative_to(fdir).as_posix()) not in (f"rounds/author-r{n}/reply.md", f"rounds/author-r{n}/transcript.log") for s in [p.stat()]}
    entries, files, start = checkout_entries(top, frel), snap(), (f.stat().st_size if resumed and (f := claude_session_file(session)) else 0)
    (model, effort, agent), reply, transcript, t0 = agent_seat("author"), folder / "reply.md", folder / "transcript.log", stamp()
    code, secs = run_child([prog, *CLAUDE[1:], *AUTHOR_FLAGS, "--model", model, "--effort", effort, "--resume" if resumed else "--session-id", session, *add_dirs(read)],
                           fdir, child_env(), folder / "prompt.md", reply, transcript, lambda: [transcript, reply, claude_session_file(session)])
    after = snap()
    changes = [(e, top / e[3:]) for e in sorted(checkout_entries(top, frel) - entries)] + [
        (f"{r} ({'added' if r not in files else 'removed' if r not in after else 'changed'})", fdir / r) for r in sorted(files.keys() | after.keys()) if r != "spec.md" and files.get(r) != after.get(r)]
    norm, spec_changed, msgs = lambda p: os.path.normcase(os.path.realpath(p)), files.get("spec.md") != after.get("spec.md"), claude_said(session, start)
    calls = None if msgs is None else [b["input"]["file_path"] for m in msgs for b in (m.get("content") if isinstance(m.get("content"), list) else []) if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") in ("Write", "Edit") and isinstance(b.get("input"), dict) and isinstance(b["input"].get("file_path"), str)]   # the file_path of each Write and Edit call
    named = None if calls is None or spec_changed and norm(fdir / "spec.md") not in {norm(fdir / c) for c in calls} else {norm(fdir / c) for c in calls}   # K4: no call can be told apart, so every change counts as the author's
    wrote = [l for l, p in changes if named is None or norm(p) in named]   # with --untracked-files=all git lists each file of an ignored folder on its own line (Opus pre-review F2)
    others = [l for l, _ in changes if l not in wrote]   # K5: another phase, the driver or Brandon changed it during the run
    if (rec := folder / "record.json").exists():  # K4: another process wrote it (B6); its bytes are kept for Brandon
        k = dead_rename(rec)
        wrote, others = [[f"rounds/author-r{n}/record.json.dead{k} " + l.partition(" ")[2] if l.casefold().startswith(f"rounds/author-r{n}/record.json ") else l for l in x] for x in (wrote, others)]   # any case, as Windows reads it (Astra diff r2 F12)
    write_json(rec, {"kind": "author", "round": n, "agent": agent, "model": model, "effort": effort, "session": session, "resumed": resumed, "driver": drv[0], "start": t0, "end": stamp(),
                     "seconds": secs, "cli_exit": code, "timeout": code is None, "tokens": tokens(msgs), "spec_changed": spec_changed, "wrote": wrote, "others": others})   # no verdict: verify, prepare and collect read nothing new
    said, warnings = "changed" if spec_changed else "unchanged", []
    ledger_line(fdir, f"author r{n}: spec.md {said}" + ", TIMEOUT" * (code is None) + f", WROTE-FILES: {first_five(wrote)}" * bool(wrote) + f", OTHER-CHANGES: {first_five(others)}" * bool(others) + f", rounds\\author-r{n}\\reply.md", warnings)
    print((read_text(reply).rstrip("\n") if reply.is_file() else "") or "(no reply)")
    print(f"Author R{n}: spec.md {said} · cli exit {'none' if code is None else code} · {secs} s · {'resumed' if resumed else 'fresh'} session {session}")
    warnings = [f"the {CAP_SECONDS // 60}-minute cap ended the run: the next author run resumes it and asks it to finish (brainstorm)"] * (code is None) + warnings
    warnings += ["the author's session file was not read (missing, unreadable, or no assistant record or spec.md call of this run), so every change counts as the author's"] * (named is None and (bool(changes) or spec_changed))   # Astra diff r1 F3: also when only spec.md changed
    warnings += [f"the author wrote outside spec.md: {'; '.join(wrote)}: stop and ask Brandon, and never discard them"] * bool(wrote)
    print("".join(f"warning: {w}\n" for w in warnings), end="")
    if others: print(f"note: changed during the author's run by no Write or Edit call of the author (another phase, the driver or Brandon): {'; '.join(others)}")
    if code != 0: print("transcript tail:\n" + "\n".join(read_text(transcript).splitlines()[-5:]))
    hold.close(); lock.unlink()
    return 66 if wrote else 67 if code is None else code


def run_round(args, primary, fdir, folder, pending, tree, read):
    row = dict(lane_row(args.lane), model=pending["model"], effort=pending["effort"]) if args.lane in CLI_LANES else None   # lane_model's choice, the alternate included; kimi_argv passes no effort
    reply, transcript = folder / "reply.md", folder / "transcript.log"
    session = pending["session"]
    if args.lane == "kimi":
        argv = kimi_argv(row, session, tree.parent / "_empty-skills")
        env = dict(child_env(), KIMI_CODE_HOME=str(resolve_under(PLUGIN, row["home"])))
        out, err, stdin = reply, transcript, None
        watch = lambda: [transcript, reply, kimi_session_file(env["KIMI_CODE_HOME"], tree.name)]
    elif args.lane == "muse":
        argv, env = muse_argv(row, session), child_env()
        out, err, stdin = reply, transcript, None
        watch = lambda: [transcript, reply, muse_session_file(session)]
    elif args.lane == "neon":
        argv, env, out, err, stdin, watch = neon_argv(row, tree, folder / "agy.log", session, read), child_env(), folder / "agy.json", transcript, None, lambda: [transcript, folder / "agy.json", folder / "agy.log"]
    elif args.lane in AGENT_OF:                  # C9 refuted: CLAUDECODE inherited is no obstacle, so the child keeps child_env's environment
        argv, env, out, err, stdin, watch = seat_argv(pending["model"], pending["effort"], session, pending["resumed"], read), child_env(), reply, transcript, folder / "brief.md", lambda: [transcript, reply, claude_session_file(session)]
    else:
        argv = codex_argv(row, "priority" if args.fast else "default", reply.resolve(), session)
        env = child_env()
        out, err, stdin = transcript, transcript, folder / "brief.md"   # stdin is the file itself, never a pipe
        watch = lambda: [transcript, reply, codex_session_file(session or session_of("codex", read_text(transcript)))]
    code, secs = run_child(argv, tree, env, stdin, out, err, watch)
    return collect(args.repo, args.feature, args.kind, args.round, args.lane, run={"cli_exit": code, "seconds": secs, "timeout": code is None})


def collect(repo, feature, kind, n, lane, degraded=None, close_minor=None, run=None, agent_id=None, ran_ms=None):
    primary = primary_of(repo)
    cfg = load_config(primary)
    fdir, _ = feature_dir(cfg, primary, feature)
    folder = round_folder(fdir, kind, n, lane)
    rec_path, pend_path = folder / "record.json", folder / "pending.json"
    warnings = []
    if rec_path.is_file() and (degraded or close_minor):
        rec = read_json(rec_path)
        if degraded:
            rec["degraded"] = degraded
        if close_minor:
            if rec.get("verdict") != "FIX":
                raise Exit(64, f"--close-minor needs a FIX round; this one is {rec.get('verdict')}")
            rec["closed_on_minor"] = close_minor
        write_json(rec_path, rec)
        ledger_line(fdir, f"{kind} r{n} {lane}: " + (f"degraded ({degraded})" if degraded else f"FIX closed on Minor ({close_minor})"),
                    warnings)
        print(f"{pretty_name(lane, kind, n)}: record updated" + "".join(f"\nwarning: {w}" for w in warnings))
        return 0
    if not pend_path.is_file():                  # 2026-09-23: a collect after round run read as an error
        raise Exit(64, f"{folder.name} is already collected" + (" (round run collects its own round)" if lane in CLI_LANES or read_json(rec_path).get("driver", "claude") != "claude" else "") if rec_path.is_file() else f"nothing pending in {folder}")   # 0.1.9 last look F2
    pend = read_json(pend_path)
    if agent_id and pend.get("session") not in (None, agent_id):   # a resumed round's agent is the one prepare named (2026-09-23, Q2)
        raise Exit(64, f"--agent-id {agent_id}: this round was prepared to resume {pend['session']}")
    warnings += pend.get("warnings", []); said = len(warnings) if run else 0   # round run printed these at launch
    conv, got = agy_reply(folder, bool(run and run["timeout"])) if lane == "neon" else (None, []); warnings += got   # after the count, so they print below; a hand collect has no run result, so it knows no cap (R2: Brandon, 2026-11-20, "Drop S8 (Recommended)")
    warnings += [f"{p} changed after its round was collected" for r in records(fdir)   # 2026-09-26 gk-1: the author wrote over Sol's reply unseen
                 if r.get("reply_sha256") and not ((p := Path(r["_path"]).with_name("reply.md")).is_file() and sha256(p) == r["reply_sha256"])]   # beside the record: a dead round's "reply" names its rerun's
    reply = folder / "reply.md"
    text = read_text(reply) if reply.is_file() else ""
    transcript = read_text(folder / "transcript.log") if (folder / "transcript.log").is_file() else ""
    verdict, counts = verdict_of(text), severity_counts(text)
    if verdict == "NONE" and text.strip():       # pre-review F3, Sol diff r1 F2: a draft, a cut reply or a line naming no single verdict word
        warnings.append("the reply's last line is not a VERDICT line with one verdict word: rerun on the session, asking only for the verdict (a content refusal on opus or fable: reword and rerun fresh)")
    elif verdict in VERDICTS[:3] and counts is None:   # 2026-09-25 audit: fld-7's derived briefs lost the counts line unseen; a BLIND lane has none (field audit 4)
        warnings.append("the reply has no counts line: count the findings by hand")
    continuity = next((s[11:].strip(" *") for ln in reversed(text.splitlines()) if (s := strip_line(ln)).upper().startswith("CONTINUITY:")), None) if pend.get("resumed") else None   # the last line that starts with the tag, after bullets and asterisks
    session = (conv or pend.get("session") if lane == "neon" else pend.get("session") or agent_id or session_of(lane, transcript)) or "unknown"   # an agent round's id comes from --agent-id (spec review, Q3); a neon round's only from agy.json or its pending record (Astra F8, Neon F3)
    cli_version = (re.search(r"OpenAI Codex v(\S+)", transcript) or [None, "unknown"])[1] if lane in ("astra", "sol") else "unknown"   # kimi and muse print no version on their streams (2026-10-12 P1, P4)
    clean = None
    if pend.get("worktree") and not Path(pend["worktree"]).is_dir():   # 2026-09-22 review: a removed tree left the round unfinalisable;
        verdict, warnings = "NONE", warnings + ["worktree missing: no clean-tree evidence, so no verdict"]   # r2 (Sol): and no PASS without it
    elif pend.get("worktree"):
        writes = tree_writes(Path(pend["worktree"]))
        clean = not writes
        if writes:
            verdict = "WROTE-FILES"               # replaces the verdict: a PASS from a reviewer that wrote never counts
            warnings.append("reviewer wrote files: " + first_five(writes))
    tier, check = pend.get("tier", "default"), "unverified"
    if lane in ("astra", "sol") and pend.get("resumed") and session != "unknown":
        read = tier_readback(session)
        if read is None:
            warnings.append("tier read-back: no thread_settings_applied record found")
        elif read == ("priority" if tier == "fast" else "default"):
            check = "verified"
        else:
            warnings.append(f"tier read-back {read} differs from the requested {tier}")
            tier, check = read, "unrequested"
    run = run or {"cli_exit": None, "seconds": None if ran_ms is None else round(ran_ms / 1000), "timeout": False}   # Brandon Q2 A, 2026-10-21: an agent's run time from its notification
    if run["timeout"]:
        verdict = "NONE"
        warnings.append("TIMEOUT: the cap ended the round")
    if kind == "lastlook" and lane != "fable":    # 2026-09-23: six Opus stand-ins were recorded as a plain PASS
        degraded = degraded or f"stand-in last look on {lane}; a Fable last look on the same head supersedes it"
    end = now()
    found, regraded, after, ok = parsed_findings(text, counts)   # before the record, which keeps the regrade, its warnings and its ledger text; after the end stamp (design r1 F3); the ? bullets, which a count alone sizes, stay after the record (design r2 F3)
    ids = ", ".join(i for i, _ in regraded)
    warnings += [f"{i} is graded {g} with no Trigger: line under it, so it counts as Minor (templates/brief.md, Rules)" for i, g in regraded]
    if verdict == "FIX" and kind != "panel" and regraded and after[:2] == (0, 0):   # the verdict stays the reviewer's (verify keys on it); a panel's FIX judges options; a last look's PASS comes from its confirming question (design r1 F5)
        warnings.append("no Critical or Important finding stands after the regrade: " + ("this FIX answers the one confirming question, and a second FIX goes to Brandon (debate, The Fable looks)" if kind == "lastlook" and pend.get("resumed") and any(r.get("verdict") in VERDICTS and (r.get("kind"), r.get("lane")) == (kind, lane) and r["round"] < n and r.get("session") in (pend.get("session"), "unknown") for r in records(fdir)) else "answer each finding, then ask the one confirming question for the PASS (debate, The Fable looks)" if kind == "lastlook" else "the FIX closes on Minor once each finding is answered (round collect --close-minor)"))   # design r3 F18: that question resumes the agent of an earlier look with a verdict; r5, r6 F25: a retry after NONE resumes its own look's agent, never an earlier look's, so it is still the first look ("unknown": a look collected without --agent-id, as prepare reads it); a record with a verdict of this kind and lane holds its round, as prepare reads it (design look r1 F4)
    rec = {**{k: v for k, v in pend.items() if k not in ("warnings", "said_from")}, "cli_version": cli_version, "session": session,
           "continuity": continuity, "end": stamp(end), "seconds": run["seconds"], "tokens": tokens(claude_said(session, pend["said_from"])) if "said_from" in pend else None, "cli_exit": run["cli_exit"],
           "verdict": verdict, "clean_tree": clean, "tier": tier, "tier_check": check, "degraded": degraded,
           "closed_on_minor": None, "reply": str(reply) if text.strip() else None, "reply_sha256": sha256(reply) if text.strip() else None,
           "regraded": [f"{i} {g}" for i, g in regraded], "warnings": warnings}   # pre-review F2: a dead round's path is its rerun's
    write_json(rec_path, rec)
    pend_path.unlink()                           # before the ledger line: the record is the truth, a replay would overwrite it (r2, Sol)
    cont = "" if continuity is None and not pend.get("resumed") else (", continuity answered" if continuity else ", continuity: not answered")
    ledger_line(fdir, f"{kind} r{n} {lane}: {verdict}{cont}" + (", tier: fast" if tier == "fast" else "") + (f", degraded ({degraded})" if degraded else "")
                + (f", regraded to Minor: {ids}" if ids else "")
                + (f", rounds\\{folder.name}\\reply.md" if text.strip() else ", no reply"), warnings)   # 2026-09-25 fld-15: a dead round named the reply its rerun wrote
    sub = "  ".join(f"{k} {v[:6]}" for k, v in pend.get("subject", {}).items())
    agent = lane in AGENT_OF and pend.get("driver", "claude") == "claude"   # a record from before any-driver reads as Claude Code's
    seat = f"\n\ncli exit {run['cli_exit']} · {run['seconds']} s · {'resumed' if pend.get('resumed') else 'fresh'} session {session}" if lane in AGENT_OF and not agent else ""   # B12: a seat run round's block keeps its CLI line
    print(f"{pretty_name(lane, kind, n)}\nverdict: {verdict}    " + ("in-session agent" if agent else f"cli exit: {run['cli_exit']}    {run['seconds']} s    "
          f"{'resumed' if pend.get('resumed') else 'fresh'} session {session}    tier {tier}") + (f"\ndegraded: {degraded}" if degraded else ""))
    print(f"repo:    {primary}    head {pend.get('head')}\nreply:   {reply}" + (f"\nsubject: {sub}" if sub else ""))
    for w in warnings[said:]: print(f"warning: {w}")
    code = 67 if run["timeout"] else 66 if verdict == "WROTE-FILES" else 65 if verdict == "NONE" else (run["cli_exit"] or 0)
    if code and transcript:
        print("transcript tail:\n" + "\n".join(transcript.splitlines()[-5:]))
    took = round((end - dt.datetime.fromisoformat(pend.get("start") or stamp(end))).total_seconds() / 60) if ran_ms is None else round(ran_ms / 60000)   # 2026-09-23 phase 6: a prose summary
    bullets = summary_bullets(found, after, f"rounds\\{folder.name}\\reply.md")
    if bullets and not ok:
        print("warning: the reply's finding lines do not match its counts line: fill each ? from the reply")
    pf, pre = fdir / "rounds" / f"preflight-{lane}.txt", ""   # a green pre-flight rides in the lane's next summary (2026-10-04 Afterparty: 2 of 5 were posted)
    try:
        pre = f"\n\n{pf.read_text(encoding='utf-8').strip()}" if pf.is_file() else ""
        pf.unlink(missing_ok=True)
    except OSError as e:                         # pre-review F3: past the record, a read error must not cost the block
        print(f"warning: the pre-flight line was not read: {e}")
    block = (f"### {MARKERS.get(verdict, '⚪')} {pretty_name(lane, kind, n)}: {verdict} ({took} min{' since prepare' * (agent and ran_ms is None)}, {'resumed' if pend.get('resumed') else 'fresh'})"
             + ("\n\nCritical {} · Important {} · Minor {}".format(*after) + (f" (regraded to Minor, no Trigger line: {ids})" if ids else "") if counts else "") + seat + pre + "".join(f"\n\n{b}" for b in bullets))
    try:                                         # 2026-09-28 audit: 68 of 153 blocks posted and none reached a delegator; the finish report carries this file
        with open(fdir / "summaries.md", "a", encoding="utf-8", newline="\n") as f:
            f.write(block.replace(PENDING, "").rstrip() + "\n\n")   # pre-review F4: the answers are in chat, never a stale "pending"
    except OSError as e:
        print(f"warning: summaries.md append failed: {e}")
    n = len(warnings) + (bool(bullets) and not ok)   # field audit 4: sed -n '/^###/,$p', tail and grep dropped a line printed above the block
    print(f"\n{block}\n{POST}" + (f"; {n} warning(s) above the block" if n else ""))   # 2026-10-04 Afterparty phases 2 to 4: 4 of 18 posted; 2026-12-23: a driver read "last reply" as a stop and asked to proceed (keep-going)
    return code


def close_rounds(args):
    primary = primary_of(args.repo)
    cfg = load_config(primary)
    _, frel = feature_dir(cfg, primary, args.feature)
    pat = re.compile(re.escape(f"{primary.name}-{frel.replace('/', '-')}-") + f"({args.kind or '|'.join(KINDS)})-({'|'.join(CLI_LANES + tuple(AGENT_OF))})")
    review = resolve_under(primary, cfg["worktrees"]) / "_review"
    n = 0
    for p in sorted(review.iterdir()) if review.is_dir() else []:
        if pat.fullmatch(p.name) and p.is_dir():     # anchored: 09-22-x must not close 09-22-x-more (2026-09-22 review)
            remove_worktree(primary, p)
            print(f"removed {p}")
            n += 1
    print(f"{n} review worktree(s) removed")
    return 0


# ---------------------------------------------------------------- verify

def verify(args):
    primary = primary_of(args.repo)
    cfg = load_config(primary)
    fdir, _ = feature_dir(cfg, primary, args.feature)
    have = {"spec": sha256(fdir / "spec.md") if (fdir / "spec.md").is_file() else None}   # the spec alone; a 0.1.54 record's tasks hash is not read (direct-build B4)
    design = [r for r in records(fdir) if r.get("kind") == "design" or "reason" in r]
    newest = design[-1] if design else None
    warnings = []

    def stands(r):   # a PASS, a FIX closed on Minor, or an amendment
        return r is not None and ("reason" in r or r.get("verdict") == "PASS" or
                                  (r.get("verdict") == "FIX" and r.get("closed_on_minor")))
    if args.record_amendment:
        if have["spec"] is None:                  # 0.1.54 wrote the record and ledger line, then raised on the missing hash
            raise Exit(64, f"amendment refused: no spec.md in {fdir}")
        if (open_ := sorted(p for p in (fdir / "rounds").glob("*/pending.json") if ".dead" not in p.parent.name)):   # 2026-09-25 fld-14: amendment 1 landed before the Fable FIX it answered
            raise Exit(64, f"amendment refused: {open_[0].parent.name} is prepared but not collected; collect it first")
        if not stands(newest):                    # Screenshot 1: a task list edited after its PASS
            raise Exit(64, "amendment refused: the newest design record is not a PASS, a FIX closed on Minor, or an amendment")
        k = 1 + len([r for r in design if "reason" in r])
        write_json(fdir / "rounds" / f"amendment-{k}.json",
                   {"time": stamp(), "reason": args.record_amendment, "subject": have, "degraded": newest.get("degraded")})
        ledger_line(fdir, f"amendment {k}: {args.record_amendment}", warnings)
        print(f"amendment {k} recorded: spec {have['spec'][:8]}")
        return 0
    if not stands(newest):
        print("NO-PASS-YET")
        return 0
    status = "MATCH" if have["spec"] is not None and newest.get("subject", {}).get("spec") == have["spec"] else "CHANGED"   # a null-spec amendment never matches a missing file
    if status == "MATCH" and "reason" not in newest and newest.get("closed_on_minor"):
        status += " (CLOSED ON MINOR)"
    elif status == "MATCH" and newest.get("degraded"):
        status += " (DEGRADED PASS)"
    print(status)
    return 0


# ---------------------------------------------------------------- doctor

def probe(argv, env=None, timeout=10, stdin_text=None, whole=False, errors=False):
    """One CLI call with a 10-second timeout: a version call can start an updater. whole: all of standard output, not its first line (agy models); errors: all the output of a failed call (an update)."""
    prog = shutil.which(argv[0])
    if not prog:
        return None, f"{argv[0]} not found on PATH"
    p = subprocess.Popen([prog, *argv[1:]], stdin=None if stdin_text is None else subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, encoding="utf-8", errors="replace", env=env, creationflags=NO_WINDOW)
    try:
        so, se = p.communicate(stdin_text, timeout)
    except subprocess.TimeoutExpired:
        kill_tree(p)                             # 2026-12-03: run() ended cmd.exe alone at the limit, then waited on the pipes that codex.CMD's child held (35.2 s, not 10); the tree is found while cmd.exe lives (Opus pre-review F1)
        return None, f"timed out after {timeout} s"   # Astra diff r1 F7: an update's limit is 600 s
    out = so if whole and not p.returncode else (so + se).strip()   # P11: agy models' rows are standard output, as printed; a line on standard error is no row (Sol F7, Astra F9); unstripped, so no row moves to a line start (Astra F29)
    return p.returncode, out if whole or errors and p.returncode else out.splitlines()[0] if out else ""


def freshness(good, ver, url, after=None):
    """A row's tail: the amber line under a CLI older than its latest release, or " · latest unknown" (2026-10-17: 2.1.288 and 0.159.2 read green with 2.1.302 and 0.163.0 out)."""
    if not good or not url:                      # a red row, or a lane with no latest: no lookup
        return ""
    box = []
    def fetch():                                 # Sol design r1 F1: urlopen's timeout covers each socket call, not redirects or a slow body; Sol diff r1 F3: the read, the parse and the check all run here, inside the deadline
        try:
            with urllib.request.urlopen(url, timeout=5) as r:
                body = r.read((1 << 20) + 1)             # Sol diff r2 F4: one byte past the cap shows that the answer is longer than 1 MiB
            text = body.decode("utf-8", "replace").strip() if len(body) <= 1 << 20 else ""   # Sol diff r1 F3: at most 1 MiB; a longer answer is no version, never its first MiB
            new = text.split(after, 1)[1].split()[0].removesuffix(".") if after else json.loads(text)["version"] if text.startswith("{") else text   # item 1 (Brandon, 2026-10-17): after is the text right before the version, as agy's "Stable Version: 1.4.2."; without it, IndexError reads as latest unknown; npm and muse answer JSON, kimi a bare version
            if re.fullmatch(VERSION, new):       # Sol design r1 F2: {"version": "error 404"} and 2.2.0</html> are no version
                box.append((new, vkey(new) > vkey(ver), time.monotonic()))   # Sol design r2 F1, F6 of 0.1.40: the comparison runs here too, and the result is stamped when its work is done
        except Exception:                        # caught here, so a thread never prints a traceback; an empty box reads as latest unknown
            pass
    try:                                         # Sol design r2 F7: the thread's start is inside, so a RuntimeError reads as latest unknown and the table still prints
        t, end = threading.Thread(target=fetch, daemon=True), time.monotonic() + 5
        t.start(); t.join(max(0, end - time.monotonic())); got = [b for b in box if b[2] <= end]   # the deadline of all the lookup's work: the download, the parse, the check and the comparison; only work stamped by it counts, and the join waits only for the time left (0.1.40 Sol diff r1 F2)
        return f"\n  - 🟡 behind: {re.search(VRUN, ver)[0]} installed, {got[0][0]} is out" if got[0][1] else ""   # IndexError: no checked version within 5 s; the installed version as the CLI printed it (Q2-A: a key prints no version)
    except Exception:                            # offline, a 404, a missing file, an answer that is no version, a ver with no digits: information only, never red
        return " · latest unknown"


def codex_quota(cmd):
    """The free quota read (codex app-server, account/rateLimits/read), information only: never fails a pre-flight."""
    p, found, out = None, [], "unavailable"
    def read():                                  # Q5-A (Brandon, 2026-10-17): the read, the parse and the text all run here, inside the deadline, as in freshness
        try:
            for l in iter(lambda: p.stdout.readline((1 << 20) + 1), b""):   # C4: at most 1 MiB + 1 bytes a call, so a longer line shows by its length
                if len(l) > 1 << 20:             # an answer line over 1 MiB is no answer, never its first MiB (Sol diff r2 F4 of 0.1.37)
                    return
                if b"rateLimits" in l:
                    lim = json.loads(l)["result"]["rateLimits"]   # Sol design r1 F3 of 0.1.40: by key, so an error answer that names rateLimits is no answer
                    parts = [f"{'5 h' if (w.get('windowDurationMins') or 0) <= 300 else 'week'} {100 - w.get('usedPercent', 0)}% left"
                             for w in (lim.get("primary"), lim.get("secondary")) if w not in (None, {})]   # Sol design r1 F2 of 0.1.40: only null or {} is no window; false, 0 or "" raises
                    return found.append((", ".join(parts) if parts else "no windows in the answer", time.monotonic()))   # stamped when its work is done
        except Exception:                        # probe C3, 2026-10-17: a result that is no object raised AttributeError out of the pre-flight; caught here, so nothing reaches stderr
            pass
    try:
        req = json.dumps({"id": 1, "method": "initialize", "params": {"clientInfo": {"name": "parsec-doctor", "version": "0"},
                          "capabilities": {"experimentalApi": True}}}) + "\n" + \
              json.dumps({"id": 2, "method": "account/rateLimits/read", "params": None}) + "\n"
        p = subprocess.Popen([shutil.which(cmd[0]), *cmd[1:], "app-server", "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, env=child_env(), creationflags=NO_WINDOW)
        p.stdin.write(req.encode("utf-8"))
        p.stdin.flush()                          # stdin stays OPEN: the server exits when it closes
        t, end = threading.Thread(target=read, daemon=True), time.monotonic() + 10
        t.start(); t.join(max(0, end - time.monotonic()))   # 2026-09-22 review: a readline on a silent server had no deadline at all; the parse runs inside it too; the join waits only for the time left (0.1.40 Sol diff r1 F2)
        out = found[0][0] if found and found[0][1] <= end else out   # Sol design r1 F1, r2 F1 of 0.1.40: read once, before the kill, and only work stamped by the deadline counts
    except Exception:                            # Q5-A: a codex or a thread that cannot start, a broken pipe: unavailable, never a crash
        pass
    finally:
        if p:
            kill_tree(p)                         # on every path, a broken pipe included; the tree, since codex is a .CMD (2026-09-22 review, r2)
    return out


def codex_trust(cmd, write):
    """parsec's Codex hook entries (codex app-server hooks/list) and, with write, trust for each one not trusted (config/batchWrite), then the list again;
    (statuses, None) or (None, why). Only parsec's own entries from the folder Codex's record names (Brandon, Q-T B; C1)."""
    p, lines, end = None, queue.Queue(), time.monotonic() + RPC_SECONDS
    def ask(i, method, params):
        p.stdin.write((json.dumps({"id": i, "method": method, "params": params}) + "\n").encode("utf-8")); p.stdin.flush()
        while (left := end - time.monotonic()) > 0:
            try:
                m = json.loads(lines.get(timeout=left))
            except queue.Empty:
                break
            except ValueError:
                continue
            if isinstance(m, dict) and m.get("id") == i:
                if "error" in m or not isinstance(m.get("result"), dict):
                    raise Exit(1, f"{method} answered an error")
                return m["result"]
        raise Exit(1, f"no answer to {method} in {RPC_SECONDS} s")
    def mine(res):
        if not (rec := host_install("codex")):
            raise Exit(1, "no parsec record in Codex")
        root = os.path.normcase(os.path.realpath(rec[2])) + os.sep
        if not (found := list({h["key"]: h for d in res.get("data") or [] for h in d.get("hooks") or [] if h.get("pluginId") == "parsec@parsec" and str(h.get("key")).startswith("parsec@parsec:hooks/hooks.json:")
                               and os.path.normcase(os.path.realpath(str(h.get("sourcePath")))).startswith(root)}.values())):
            raise Exit(1, "no parsec entry")     # the read after the write too (Sol diff r2 F10)
        return found
    try:
        p = subprocess.Popen([shutil.which(cmd[0]), *cmd[1:], "app-server", "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=child_env(), creationflags=NO_WINDOW)
        threading.Thread(target=lambda: [lines.put(l) for l in iter(lambda: p.stdout.readline((1 << 20) + 1), b"") if len(l) <= 1 << 20], daemon=True).start()   # a line over 1 MiB is no answer, as codex_quota reads
        ask(1, "initialize", {"clientInfo": {"name": "parsec-doctor", "version": "0"}, "capabilities": {"experimentalApi": True}})
        p.stdin.write(b'{"method": "initialized"}\n'); p.stdin.flush()
        hooks = mine(ask(2, "hooks/list", {"cwds": [os.getcwd()]}))
        if write and (todo := [h for h in hooks if h.get("trustStatus") != "trusted"]):   # the two halves of currentHash, as Codex's hooks screen writes them (C1)
            ask(3, "config/batchWrite", {"edits": [{"keyPath": f"hooks.state.{json.dumps(h['key'])}.{k}", "mergeStrategy": "upsert", "value": v} for h in todo for k, v in zip(("trusted_hash", "trusted_content_hash"), h["currentHash"].split("/", 1))]})
            hooks = mine(ask(4, "hooks/list", {"cwds": [os.getcwd()]}))
        return [str(h.get("trustStatus")) for h in hooks], None
    except Exception as e:                       # no answer, an error answer, or a codex that cannot start, a broken pipe, an answer of another shape: not read, never a crash
        return None, str(e) if isinstance(e, Exit) else f"{type(e).__name__}: {e}"[:160]
    finally:
        if p:
            kill_tree(p)


def agy_quota(cmd):
    """The free quota read (agy usage --json, agy 1.5.22 or later; 2026-12-02 P1, P2: no conversation, no workspace hook), information only: never fails a pre-flight."""
    try:                                         # Q5-A (Brandon, 2026-10-17): a quota read that cannot start reads unavailable, never a crash (Sol design r1 F3 of 0.1.59)
        code, out = probe(cmd + ["usage", "--json"], env=child_env(), whole=True)
        if code != 0:                            # an agy before 1.5.22 exits 2 (C1), a timeout or a missing agy gives None
            return "unavailable"
        got = {b["id"]: b for g in json.loads(out)["command"]["data"]["groups"] for b in g["buckets"]}
        return ", ".join(f"{label} {int(got[i]['remaining_fraction'] * 100)}% left" for i, label in (("gemini-5h", "5 h"), ("gemini-weekly", "week")) if i in got) or "unavailable"   # rounded down, so a window under 20% prints under 20; a window with no remaining_fraction raises (C2 waived, Brandon)
    except Exception:                            # an answer of another shape, or a quota call that cannot start
        return "unavailable"


def preflight(args):
    primary = primary_of(args.repo)
    cfg = load_config(primary)
    lines, fail = [], []
    try:
        drv = host(args.driver)
    except Exit as e:                            # any-driver B4: the one cause; the host-gated checks below are skipped
        drv = None; fail.append(str(e))
    dm, swapped = driver_model(drv[0], args.driver_model) if drv else (None, None, None), None
    row = lane_row(args.lane) if args.lane in lanes() else None
    if row and drv:
        try:
            m, ef, swapped = lane_model(args.lane, row, drv[0], *dm[:2], "neon" if args.lane == cfg.get("reviewer", {}).get("codex_lane", "sol") else None)
            row = dict(row, model=m, effort=ef)  # the Model line and the agy models check name what the round will run
        except Exit as e:
            fail.append(str(e))
    cmd = list(row["command"]) if row else []
    if args.lane in ("astra", "sol"):
        code, ver = probe(cmd + ["--version"], env=child_env())
        if code != 0:
            fail.append(f"codex: {ver}")
        code, login = probe(cmd + ["login", "status"], env=child_env())
        if code != 0 or "not logged in" in login.lower():
            fail.append(f"login: {login or 'no answer'}")
        lines.append(f"- **CLI:** {ver}, {login}")
        lines.append(f"- **Quota:** {codex_quota(cmd) if code == 0 else 'not read'}")
        lines.append(f"- **Model:** {row['model']}, effort {row['effort']} (lanes.toml), {'fast' if args.fast else 'fast off'}")
    elif args.lane == "kimi":
        code, ver = probe(cmd + ["--version"], env=child_env())
        if code != 0:
            fail.append(f"kimi: {ver}")
        home = resolve_under(PLUGIN, row["home"])
        conf = read_text(home / "config.toml") if (home / "config.toml").is_file() else ""
        alias, effort = f'[models."{row["model"]}"]' in conf, "default_effort" in conf
        if not alias:
            fail.append(f"model {row['model']} is not in the lane home's config")
        lines.append(f"- **CLI:** kimi {ver}")
        lines.append(f"- **Lane home:** {home}, model alias {'present' if alias else 'MISSING'}, "
                     f"default_effort {'present' if effort else 'MISSING'} (effort lives in the lane home)")
    elif args.lane == "muse":
        code, ver = probe(cmd + ["--version"], env=child_env())   # 2026-10-12: a version call starts the launcher's update check
        auth = "present" if MUSE_AUTH().is_file() else "MISSING"
        fail += ([f"muse: {ver}"] if code != 0 else []) + ([f"login: no {MUSE_AUTH()}; run muse login"] if auth == "MISSING" else [])
        lines.append(f"- **CLI:** {ver}, auth.json {auth}")
        lines.append(f"- **Model:** {row['model']}, effort {row['effort']} (lanes.toml), contributor mode off")
    elif args.lane == "neon":
        (code, ver), (mcode, models) = probe(cmd + ["--version"], env=child_env()), probe(cmd + ["models"], env=child_env(), whole=True)
        known = mcode == 0 and re.search(rf"(?m)^{re.escape(row['model'])}[ \t]", models) is not None   # the id, then a space or tab on the same line (Astra F29); 2026-11-20 C5: "gemini-4-neon-high<TAB>Gemini 4 Neon (High)"; C6: no login check, an empty home still listed every model
        fail += ([f"agy: {ver}"] if code != 0 else []) + ([f"agy models failed (exit {mcode}): {models.splitlines()[0][:120] if models else 'no answer'}"] if mcode != 0 else [f"model {row['model']} is not in agy models: {models.splitlines()[0][:120] if models else 'no answer'}"] if not known else [])   # Astra F37: a failed call is not a missing model
        lines += [f"- **CLI:** agy {ver}, model {'known to agy' if known else 'NOT KNOWN to agy' if mcode == 0 else 'not checked (agy models failed)'}", f"- **Quota:** {agy_quota(cmd) if code == 0 else 'unavailable'}", f"- **Model:** {row['model']}, effort {row['effort']} (lanes.toml; the id picks the level); login not checked (C6: no logged-out run was possible)"]
    elif args.lane in AGENT_OF:
        model, effort, agent = agent_seat(args.lane)
        lines.append(f"- **Agent:** {agent}, model {model}, effort {effort} (agent file)")
        if drv and drv[0] != "claude":           # B15: the tool starts claude -p itself; never a fail for want of the driver's model
            code, ver = probe(CLAUDE + ["--version"], env=child_env())
            fail += [] if code == 0 else [f"claude: {ver}"]
            lines.append(f"- **CLI:** {ver}")
        if drv and drv[0] == "claude" and os.environ.get("CLAUDE_CODE_ENTRYPOINT") == "claude-desktop" and Path(git(["rev-parse", "--show-toplevel"], os.getcwd()).stdout.strip() or ".").resolve() in [p.resolve() for p in worktree_list(primary)[1:]] and resolve_under(primary, cfg["docs_root"]).is_relative_to(primary.resolve()):   # 2026-10-17 KitnUI: the desktop app's worktree guard denied reviewer-opus its reply.md; only a desktop session (Sol diff r1 F1) whose own folder, never --repo, is a worktree (r2 F1); an agy started from its terminal inherits the variable, and outside Claude Code the tool writes reply.md
            fail.append("the docs root is in the primary checkout and this session runs in a worktree, where the desktop app's file tools may not write: move docs_root outside the repo (setup)")
    else:
        raise Exit(64, f"lane {args.lane} is not a lane or a seat")   # 2026-09-22 review: a typo raised KeyError
    lines[0:0] = [f"- **Driver:** {f'{drv[1]} ({drv[2]})' if drv else 'unknown'}" + ("" if not drv or drv[0] == "claude" else f", model {dm[0]} ({dm[1]})" if dm[0] else ", model not read")] + [f"- **Warning:** {w}" for w in (dm[2], swapped) if w]   # the first bullet, under the heading and any FAILED line
    fdir = None
    if args.feature:
        try:
            fdir, _ = feature_dir(cfg, primary, args.feature, 1 if args.kind == "panel" else None)   # 2026-09-23: doctor accepted a --feature that round run then refused; a new panel only for a panel round (Sol)
        except Exit as e:
            fail.append(str(e))
    _, warnings, found, wanted, _ = context_lines(cfg, primary, None)
    fail += [w for w in warnings if "not found" in w]
    files = len([c for c in cfg.get("context", []) if c.get("role", "rubric") == "rubric"])
    rub = f"rubric {files} file{"s" * (files != 1)}, {found} of {wanted} sections found" if files else "rubric none configured"   # r3: a rubric without sections is still a rubric
    wt = resolve_under(primary, cfg["worktrees"])
    lines.append(f"- **Checks:** {rub} · worktrees folder {'ok' if wt.is_dir() else 'MISSING: ' + str(wt)}")
    if not wt.is_dir():
        fail.append("worktrees folder missing")
    title = f"Pre-flight: {args.lane.capitalize()} · {args.kind} debate"   # Markdown, posted as is (Brandon, 2026-09-23)
    left = min((float(x) for x in re.findall(r"(\d+(?:\.\d+)?)% left", "\n".join(lines))), default=100)   # G-Q2 (Brandon, 2026-10-16): amber below 20%, red below 10%, never a stop
    print(f"### 🔴 {title} · FAILED\n\n**{'; '.join(fail)}**" if fail else f"### {'🔴' if left < 10 else '🟡' if left < 20 else '🟢'} {title}" + (f" · quota {left:g}% left" if left < 20 else ""))
    print((f"\n**{args.feature}**\n" if args.feature else "") + "\n" + "\n".join(lines))
    pf, saved = fdir / "rounds" / f"preflight-{args.lane}.txt" if fdir else None, False
    try:
        if pf and (fail or left < 20):           # field audit 4: "week 4% left" read green and rode; a low quota is posted now
            pf.unlink(missing_ok=True)           # pre-review F2: an older green line never rides after a FAILED one
        elif pf and fdir.is_dir():               # pre-review F1: a new panel has no folder yet, so its pre-flight is posted
            pf.parent.mkdir(exist_ok=True)
            pf.write_text(f"🟢 Pre-flight ({now():%Y-%m-%d %H:%M}): " + " · ".join(re.sub(r"^- \*\*(.+?):\*\* ", r"\1 ", l) for l in lines) + "\n", encoding="utf-8")
            saved = True
    except OSError as e:
        print(f"warning: the pre-flight line was not saved: {e}")
    print(f"\nnext: post nothing now; this rides in the next {args.lane.capitalize()} summary" if saved else POST)
    return 64 if fail else 0


def doctor(args):
    if args.lane:
        return preflight(args)
    rows, review, wt, conf = lanes(), None, None, "🟢 **config:** ok"
    try:
        primary = primary_of(args.repo)
        cfg = load_config(primary)
        wt = resolve_under(primary, cfg["worktrees"])
        review = wt / "_review"
    except Exit as e:
        conf = f"🔴 **config:** {e}"            # the table still prints, the exit says setup is owed (2026-09-22 review)
    mkt, entry = installed_entry()
    known = Path.home() / ".claude" / "plugins" / "known_marketplaces.json"   # 2026-09-23: the cached copy is no git checkout, so /parsec:doctor always said STALE
    try:
        src = Path(read_json(known)[mkt or "parsec"]["installLocation"])   # the marketplace stays registered when Claude Code's plugin is removed (Sol diff r1 F3)
        head = git(["rev-parse", "HEAD"], src).stdout.strip() if (clone := src.is_dir()) else ""
    except Exception:                            # no marketplace record, or a malformed one (2026-09-23 pre-review)
        head, clone = "", False
    if not head:                                 # part two B18: the source's head, never PLUGIN's, which is Codex's or Antigravity's own clone when the doctor runs there
        code, line = probe(["git", "ls-remote", PARSEC_SOURCE, "HEAD"], env=child_env())
        head = line.split()[0] if code == 0 and re.fullmatch(r"[0-9a-f]{40}\tHEAD", line) else None   # None: offline, a timeout, no such source
    def install(ver, sha, fix):                  # old item 65; 2026-09-22 17:16
        return (f"- {'🟢' if sha == head else '🔴' if head else '⚪'} **plugin install:** {ver} at {sha[:8]}: "
                + ("ok" if sha == head else f"STALE (repo head {head[:8]}; {fix})" if head else "not compared (repo head unknown)"))   # unknown: neither red nor amber, and no update hint
    sha = entry.get("gitCommitSha") if isinstance(entry.get("gitCommitSha"), str) else ""   # a null commit crashed the doctor (2026-09-23, Astra r2)
    out = ["**Claude Code**", install(entry.get("version"), sha, "the cache is keyed by version: bump it, then claude plugin update") if entry else "- 🔴 **plugin install:** not installed"]
    code, ver = probe(CLAUDE + ["--version"], env=child_env())
    out += [f"- {'🟢' if code == 0 else '🔴'} **Claude Code:** {ver}" + freshness(code == 0, ver, CLAUDE_LATEST), f"- {conf}"]
    hosts = {k: rec for k in ("codex", "agy") if (rec := host_install(k))}
    ccmd, acmd = (rows[n]["command"] if k in hosts else None for k, n in (("codex", "sol"), ("agy", "neon")))   # read once, before any refresh replaces PLUGIN's lanes.toml (C10, C15)
    for k, cli in (("codex", ccmd), ("agy", acmd)):
        if k in hosts:
            code, ver = probe(cli + ["--version"], env=child_env())
            out += ["", f"**{HOSTS[k][0]}**", install(hosts[k][0], hosts[k][1], "doctor --update refreshes it"), f"- {'🟢' if code == 0 else '🔴'} **{HOSTS[k][0]} CLI:** {ver}"]
            if k == "codex":
                st, why = codex_trust(ccmd, False)
                out.append(f"- 🟢 **hook trust:** trusted ({len(st)} parsec entries)" if st and set(st) == {"trusted"} else f"- 🔴 **hook trust:** not read ({why})" if why
                           else f"- 🔴 **hook trust:** {', '.join(f'{st.count(x)} {x}' for x in sorted(set(st), key=lambda x: (-st.count(x), x)))}: parsec's hooks do not run in Codex until doctor --update re-trusts them")
    out += ["", "**Lane CLIs**"]                 # two groups (Brandon, 2026-10-17: "Q1-A Lane CLIs")
    groups = {}                                  # one row per CLI (Brandon, 2026-10-17): its lanes share the command the row runs and the update its amber line points to
    for name, row in rows.items(): groups.setdefault((tuple(row["command"]), tuple(row.get("update") or [name])), []).append(name)
    for names in groups.values():
        name, row = names[0], rows[names[0]]
        code, ver = probe(row["command"] + ["--version"], env=child_env())   # the whole command, as the pre-flight runs it; 2026-10-12: no muse update starts here
        lcode, login = probe(row["command"] + ["login", "status"], env=child_env()) if name in ("astra", "sol") else (0, "login in the first run's log") \
            if name == "neon" else (0, f"auth.json {'present' if MUSE_AUTH().is_file() else 'MISSING'}") if name == "muse" \
            else (0, f"credentials {'present' if (resolve_under(PLUGIN, row['home']) / 'credentials').exists() else 'MISSING'} in the lane home")
        good = code == 0 and lcode == 0 and "not logged in" not in login.lower() and "MISSING" not in login   # the login's own exit too (2026-09-23 pre-review)
        who = ", ".join(f"{n} ({rows[n]['model']}" + (f", {rows[n]['effort']})" if "effort" in rows[n] else ")") for n in names)
        out.append(f"- {'🟢' if good else '🔴'} {Path(row['command'][0]).stem + ' ' + ver if ver[:1].isdigit() else ver}, {login}: {who}" + freshness(good, ver, row.get("latest"), row.get("latest_after")))
    trees = [f"- **{label}:** {p.name}, {int((time.time() - p.stat().st_mtime) / 86400)} d old" for folder, label in ((wt, "worktrees"), (review, "_review"))
             if folder and folder.is_dir() for p in sorted(folder.iterdir()) if p.is_dir() and not p.name.startswith("_")]
    out += ["", "**Worktrees**", *trees] if trees else []
    print(f"### {'🔴' if any('🔴' in l for l in out) else '🟡' if any('🟡' in l for l in out) else '🟢'} parsec doctor\n\n" + "\n".join(out))   # Markdown, posted as is (Brandon, 2026-09-23)
    if any("🟡" in l for l in out) and not args.update:
        print("\nnext: run the doctor's update (`/parsec:doctor update` in Claude Code, `doctor --update` elsewhere): a CLI above is behind its latest release")
    if args.update:
        print("\nwarning: a debate may be open in another chat; its lane's update lands mid-debate\n")
        def update(name, argv, env=None):        # 2026-12-23: agy's first line was "Cloning plugin from ...", its reason, the plugin in use, a later one; every line prints, as each CLI words its error its own way
            code, msg = probe(argv, timeout=600, env=env or child_env(), errors=True)   # part two B19: no stray key reaches an update either
            print(f"- **update {name}:** exit 0, {msg}" if code == 0 else "\n  - ".join([f"- 🔴 **update {name}:** failed, " + (f"exit {code}" if code else msg), *(l for l in msg.splitlines() if code and l.strip())]))
            return code
        update("Claude Code", CLAUDE + ["update"])
        for k, cli in (("claude", CLAUDE), ("codex", ccmd), ("agy", acmd)):
            if k == "claude" and (entry or clone) or k in hosts:   # Astra diff r1 F2: the marketplace the rows compare with is refreshed, the plugin only when installed
                for tail in [t for t, on in zip(HOST_UPDATES[k], (clone or entry, entry)) if on] if k == "claude" else HOST_UPDATES[k]: code = update(f"{HOSTS[k][0]} plugin", cli + tail)
            if k == "codex" and k in hosts:      # Brandon, Q-T B: an upgrade drops Codex's trust in parsec's hooks (C1)
                st, why = codex_trust(ccmd, True) if code == 0 else (None, None)
                print("- **trust Codex hooks:** " + ("skipped, the refresh failed" if code != 0 else f"{len(st)} parsec entries trusted" if st and set(st) == {"trusted"}
                      else f"failed ({why or ', '.join(st)}): trust parsec's hooks in Codex's hooks screen"))
                if code == 0 and PLUGIN.resolve().is_relative_to((Path.home() / ".codex" / "plugins").resolve()) and (now_at := host_install("codex")) and now_at[2].resolve() != PLUGIN.resolve():
                    print("- **Codex session:** this session's parsec folder was replaced: start a new Codex session before the next parsec command")   # K1: behind() prints nothing under Codex
        lane_env = {k: v for k, v in child_env().items() if k != "MUSE_NO_AUTO_UPDATE"} | {"MUSE_SYNC_UPDATE": "1"}   # 2026-10-12: the update alone gets MUSE_SYNC_UPDATE, never with MUSE_NO_AUTO_UPDATE
        for upd, name in {tuple(r["update"]): ", ".join(m for m, s in rows.items() if s.get("update") == r["update"]) for r in rows.values() if r.get("update")}.items():   # one update per CLI, every lane named (2026-09-22 review, r3)
            update(name, list(upd), lane_env)    # 2026-10-12: muse has no update subcommand; its launcher updates in the foreground
    return 64 if conf.startswith("🔴") else 0


# ---------------------------------------------------------------- argparse and the one exit

def reason(text):
    """The one home of the reason cap: a reason reaches a ledger line (Sol design r1 F2; Brandon, 2026-09-23: "B1"; amendment 1's was about 150)."""
    if len(text) > 130:
        raise argparse.ArgumentTypeError(f"{len(text)} characters; a reason stays within 130, so put the detail in a file and name it")
    return text


def parser():
    p = argparse.ArgumentParser(prog="parsec", description="The debate round as a tool (plugin parsec).")
    p.add_argument("--repo", default=os.getcwd(), help="a checkout; the primary is found from it")
    sub = p.add_subparsers(dest="cmd", required=True)
    rnd = sub.add_parser("round", help="run, prepare, collect or close a review round").add_subparsers(dest="sub", required=True)
    for name, hint in (("run", "one round on a CLI lane (astra, sol, kimi, muse, neon), or on a seat (opus, fable) outside Claude Code"), ("prepare", "the package for an in-session lane (opus, fable)")):
        q = rnd.add_parser(name, help=hint)
        q.add_argument("--feature", required=True, help="feature folder under the docs root")
        q.add_argument("--kind", required=True, choices=KINDS)
        q.add_argument("--round", required=True, type=int)
        q.add_argument("--lane", required=name == "prepare", choices=CLI_LANES + tuple(AGENT_OF) if name == "run" else tuple(AGENT_OF), help="run: default the config's codex_lane; opus and fable outside Claude Code")   # 2026-09-22 r2 (Sol): prepare without --lane packaged a codex round
        q.add_argument("--brief", required=True, help="written with a file tool; copied byte for byte")
        q.add_argument("--head", help="required except for a panel, which takes the primary's HEAD")
        q.add_argument("--base", help="prereview, diff, lastlook")
        q.add_argument("--file", action="append", help="evidence, copied as evidence/<k>-<basename>")
        q.add_argument("--reference", help="one reference-code subfolder")
        q.add_argument("--fresh", action="store_true", help="do not resume")
        q.add_argument("--fast", action="store_true", help="codex service_tier=priority, on Brandon's word only")
        drivers(q)
        if name == "prepare":                    # 2026-09-23 (0.1.10 last look): an agent's confirming round was recorded as fresh
            q.add_argument("--resume", metavar="AGENT_ID", help="opus or fable: the agent this round resumes; its newest record must name it or no agent")
    q = rnd.add_parser("collect", help="finalise a pending round, or mark one degraded or closed on Minor")
    for a in ("--feature", "--kind", "--lane"):
        q.add_argument(a, required=True)
    q.add_argument("--round", required=True, type=int)
    for a in ("--degraded", "--close-minor"): q.add_argument(a, metavar="REASON", type=reason)
    q.add_argument("--agent-id", metavar="AGENT_ID", help="opus or fable: the agent that answered, recorded as the round's session")
    q.add_argument("--ran-ms", type=int, metavar="MS", help="opus or fable: duration_ms from the agent's notification; without it the minutes count since prepare")
    q = rnd.add_parser("close", help="remove the feature's review worktrees")
    q.add_argument("--feature", required=True)
    q.add_argument("--kind", choices=("panel",))  # 2026-09-22 r2 (Sol): a free string reached the name pattern; field audit 4: --kind lastlook left the diff tree
    q = sub.add_parser("author", help="the spec's author on claude -p, outside Claude Code (under Claude Code it is a subagent)")
    q.add_argument("--feature", required=True)
    q.add_argument("--prompt", required=True, help="written with a file tool; sent byte for byte")
    q.add_argument("--fresh", action="store_true", help="a new session")
    q.add_argument("--driver", choices=tuple(HOSTS), help="the driving host, when its marker cannot be read")
    q = sub.add_parser("verify", help="spec.md against the newest design record or amendment")
    q.add_argument("--feature", required=True)
    q.add_argument("--record-amendment", metavar="REASON", type=reason)
    q = sub.add_parser("remove-worktree", help="remove a non-primary worktree, links first")
    q.add_argument("path")
    q = sub.add_parser("doctor", help="the table, one lane's pre-flight, or the updates")
    q.add_argument("--lane")
    q.add_argument("--kind", default="design", choices=KINDS)   # Sol diff r1 F2: a free string ran a build pre-flight after the build path went
    q.add_argument("--feature")
    for a in ("--fast", "--update"):
        q.add_argument(a, action="store_true")
    drivers(q, " (the pre-flight only; the table and --update ignore it)")
    return p


def drivers(q, note=""):
    q.add_argument("--driver", choices=tuple(HOSTS), help="the driving host, when its marker cannot be read" + note)
    q.add_argument("--driver-model", metavar="ID", help="the driver's model, when it cannot be read" + note)


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):     # 2026-08-11: em dashes as ??? (a test's StringIO has no reconfigure)
        sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    args, late = parser().parse_args(argv), behind()
    try:
        if args.cmd == "round" and args.sub in ("run", "prepare"):
            return prepare(args, launch=args.sub == "run")
        if args.cmd == "round" and args.sub == "collect":
            return collect(args.repo, args.feature, args.kind, args.round, args.lane, args.degraded, args.close_minor, agent_id=args.agent_id, ran_ms=args.ran_ms)
        if args.cmd == "round":
            return close_rounds(args)
        if args.cmd == "verify":
            return verify(args)
        if args.cmd == "author":
            return author(args)
        if args.cmd == "remove-worktree":
            remove_worktree(primary_of(args.repo), Path(args.path)); print(f"removed {args.path}")
            return 0
        return doctor(args)
    except Exit as e:
        print(f"error: {e}", flush=True)
        return e.code
    finally:
        if late:                                 # field audit 4: grep -v "^warning" hid it in 71 of 78 calls; the last line survives that, sed and tail
            print(f"stale: {late}")


if __name__ == "__main__":
    sys.exit(main())
