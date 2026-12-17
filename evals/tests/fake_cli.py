"""The fake CLI every parsec test runs instead of codex, kimi or agy: records what it was given and
replies as told through FAKE_* variables. One JSON array of arguments per call in FAKE_LOG."""
import json, os, subprocess, sys, time
from pathlib import Path

argv = sys.argv[1:]
env = os.environ
with open(env["FAKE_LOG"], "a", encoding="utf-8") as f:
    f.write(json.dumps(argv) + "\n")
if env.get("FAKE_ENV_LOG"):                              # every call's arguments, variable names, and the values of four flags (no other value is written)
    with open(env["FAKE_ENV_LOG"], "a", encoding="utf-8") as f:
        f.write(json.dumps({"args": argv, "names": sorted(env), **{k: env.get(k) for k in ("PARSEC_LANE", "MUSE_SYNC_UPDATE", "MUSE_NO_AUTO_UPDATE", "AGY_CLI_DISABLE_AUTO_UPDATE")}}) + "\n")
if env.get("FAKE_ENV_DUMP"):
    Path(env["FAKE_ENV_DUMP"]).write_text(json.dumps(dict(env)), encoding="utf-8")
if argv[:1] == ["--version"]:
    print(env.get("FAKE_VERSION", "fake-cli 1.0")); sys.exit(int(env.get("FAKE_VERSION_EXIT", "0")))   # a failed version call (Sol R4 F2, Astra F28)
if argv[:1] == ["usage"]:                                # agy usage --json: a synthetic P1-shaped answer, weekly listed first, another group's window to ignore
    print(env.get("FAKE_USAGE") or json.dumps({"command": {"data": {"groups": [{"buckets": [{"id": "gemini-weekly", "remaining_fraction": 0.898}, {"id": "gemini-5h", "remaining_fraction": 1}]}, {"buckets": [{"id": "3p-5h", "remaining_fraction": 0.01}]}]}}})); sys.exit(int(env.get("FAKE_USAGE_EXIT", "0")))
if argv[:2] == ["login", "status"]:
    print(env.get("FAKE_LOGIN", "Logged in using ChatGPT")); sys.exit(0)
if env.get("FAKE_STDIN_COPY"):
    Path(env["FAKE_STDIN_COPY"]).write_bytes(sys.stdin.buffer.read())
if env.get("FAKE_CHILD_PID_FILE"):                       # a grandchild that must die with the fake
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
    Path(env["FAKE_CHILD_PID_FILE"]).write_text(str(child.pid))
if argv[:1] == ["app-server"] and env.get("FAKE_RPC"):   # codex app-server for the doctor's hook trust: FAKE_RPC maps a method to its answers in turn (the last again once used up); null withholds one
    answers, used = json.loads(Path(env["FAKE_RPC"]).read_text(encoding="utf-8")), {}
    for line in sys.stdin:
        m = json.loads(line)
        with open(env["FAKE_LOG"], "a", encoding="utf-8") as f:
            f.write(json.dumps(["rpc", m.get("method"), m.get("params")]) + "\n")
        if "id" in m:
            got = answers.get(m["method"], [{"result": {}}]); used[m["method"]] = used.get(m["method"], -1) + 1
            if (a := got[min(used[m["method"]], len(got) - 1)]) is not None:
                print(json.dumps(dict(a, id=m["id"])), flush=True)
    sys.exit(0)
if argv[:1] == ["app-server"]:                           # codex app-server: one quota answer, then it stays open
    print(Path(env["FAKE_QUOTA"]).read_text(encoding="utf-8") if env.get("FAKE_QUOTA") else json.dumps({"id": 2, "result": {"rateLimits": {"primary": {"usedPercent": int(env.get("FAKE_USED", "40")), "windowDurationMins": 300}}}}), flush=True)   # FAKE_QUOTA: a file whose text is the answer line
    time.sleep(600)
if env.get("FAKE_WRITE"):                                # a reviewer that writes into the tree
    Path(env["FAKE_WRITE"]).write_bytes(b"written by the reviewer\n")   # bytes: write_text made CRLF on Windows (2026-09-22 review)
if env.get("FAKE_DELETE"):                               # an author that deletes a file
    Path(env["FAKE_DELETE"]).unlink(missing_ok=True)
if env.get("FAKE_SESSION") and (sid := next((argv[i + 1] for i, a in enumerate(argv) if a in ("--session-id", "--resume")), None)):   # claude's session file, which the author command reads for its Write and Edit calls
    (f := Path.home() / ".claude" / "projects" / "fake" / f"{sid}.jsonl").parent.mkdir(parents=True, exist_ok=True)
    with open(f, "a", encoding="utf-8") as out:
        out.write(Path(env["FAKE_SESSION"]).read_text(encoding="utf-8"))
if "--log-file" in argv:                                 # agy: the log the Neon checks read
    Path(argv[argv.index("--log-file") + 1]).write_text(env.get("FAKE_AGY_LOG", ""), encoding="utf-8")
time.sleep(float(env.get("FAKE_SLEEP", "0")))
sys.stdout.write(env.get("FAKE_STDOUT", ""))
sys.stderr.write(env.get("FAKE_STDERR", ""))
if "--output-last-message" in argv and env.get("FAKE_REPLY") is not None:
    Path(argv[argv.index("--output-last-message") + 1]).write_text(env["FAKE_REPLY"], encoding="utf-8")
sys.exit(int(env.get("FAKE_EXIT", "0")))
