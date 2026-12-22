#!/usr/bin/env python3
"""Stop hook: append a one-line summary of the last turn to _STATE.md.

Continuity lives in that file, not in the transcript (ADR 0004). Runs a
detached haiku call so the hook returns at once. `--test` runs a self-check.
"""
import json, os, re, subprocess, sys
from datetime import datetime
from pathlib import Path

STATE = Path(__file__).resolve().parent.parent / "_STATE.md"
HEADER = ("# State\n\nAuto-appended after each turn by `scripts/state_update.py` "
          "(Stop hook). Newest last. Read this at session start, don't hand-edit.\n\n")
KEEP = 40  # entries kept, older ones drop off


def last_turn(lines):
    """(user text, assistant text) of the last real user turn in a transcript."""
    def text(d):
        c = d.get("message", {}).get("content")
        if isinstance(c, list):
            c = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
        c = re.sub(r"<system-reminder>.*?</system-reminder>", "", c or "", flags=re.S).strip()
        return c
    user, asst = "", []
    for l in lines:
        try:
            d = json.loads(l)
        except ValueError:
            continue
        if d.get("isSidechain") or d.get("type") not in ("user", "assistant"):
            continue
        t = text(d)
        if d["type"] == "user" and t and not t.startswith("<"):
            user, asst = t, []
        elif d["type"] == "assistant" and t:
            asst.append(t)
    return user, "\n".join(asst)


def append(entry):
    old = STATE.read_text() if STATE.exists() else HEADER
    head, _, body = old.partition("\n\n- ")
    rows = (("- " + body).splitlines() if body else []) + [entry]
    STATE.write_text(HEADER + "\n".join(rows[-KEEP:]) + "\n")


def summarize(user, asst):
    prompt = ("Summarize this work step in one sentence (max 200 chars, English, "
              "only decisions, results, open items, no filler, no em dash):\n\n"
              f"USER: {user[:1500]}\n\nASSISTANT: {asst[:3000]}")
    env = dict(os.environ, DIO_STATE_CHILD="1")
    r = subprocess.run(["claude", "-p", "--model", "haiku", "--tools", "", "--no-session-persistence", prompt],
                       capture_output=True, text=True, timeout=90, env=env)
    return " ".join(r.stdout.split())[:300]


LOG = Path.home() / ".cache" / "vault-state.log"


def log(msg):
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a") as f:
        f.write(f"{datetime.now():%F %T} {msg}\n")


def work(transcript, final=""):
    try:
        user, asst = last_turn(Path(transcript).read_text(errors="ignore").splitlines())
        # the final reply may not be flushed to the transcript yet, the hook payload has it
        asst = final or asst
        s = summarize(user, asst) if user and asst else ""
        log(f"summary len={len(s)}")
        if s:
            append(f"- {datetime.now():%Y-%m-%d %H:%M} {s}")
    except Exception as e:  # a hook that fails silently is how this went unnoticed
        log(f"error {e!r}")


def main():
    if os.environ.get("DIO_STATE_CHILD"):  # the summary call must not trigger itself
        return
    d = json.load(sys.stdin)
    log(f"fired active={d.get('stop_hook_active')}")
    if d.get("stop_hook_active"):
        return
    # new session before the hook returns, so the harness cannot kill the worker with it
    subprocess.Popen([sys.executable, __file__, "--work", d["transcript_path"],
                      d.get("last_assistant_message") or ""], start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        t = [json.dumps({"type": "user", "message": {"content": "question"}}),
             json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "answer"}]}}),
             json.dumps({"type": "user", "message": {"content": [{"type": "tool_result"}]}})]
        assert last_turn(t) == ("question", "answer"), last_turn(t)
        seen = []
        summarize, append, log = lambda u, a: seen.append(a) or "", None, lambda m: None
        import tempfile
        p = Path(tempfile.mkdtemp()) / "transcript"
        p.write_text("\n".join(t))
        work(p, "final")
        p.unlink()
        assert seen == ["final"], seen
        print("ok")
    elif sys.argv[1:2] == ["--work"]:
        work(*sys.argv[2:4])
    else:
        main()
