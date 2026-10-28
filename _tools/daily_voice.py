"""Daily voice run: record the next narration beats until the Gemini quota is spent, then update VOICE_PROGRESS.md.

  python _tools/daily_voice.py             # record the next beats of the first unfinished project in VOICE_PROGRESS.md
  python _tools/daily_voice.py --dry-run   # only show what would be recorded (spends no quota)
  python _tools/daily_voice.py --refresh   # only refresh the status table from the .wav files

How it decides (the files are the truth, not the tables):
  * the project order is the list between <!-- queue --> and <!-- /queue --> in VOICE_PROGRESS.md (one folder name per line);
  * a beat is recorded when <project>/audio/Sxx.wav exists; beats come from <project>/audio/lines.txt (lines with text only);
  * it records the missing beats in order with record_batch.py (Algieba, 25 s apart) and stops at the first quota refusal
    (tts.py tries every key in ~/.flow-mcp/ first), so running it twice a day is safe;
  * it then rewrites the status table between <!-- status --> and <!-- /status --> and appends a line to the run log.
It never plays audio and never commits. Needs ffmpeg on PATH (tts.py uses it).
"""
import datetime
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROG = os.path.join(ROOT, "VOICE_PROGRESS.md")
DRY = "--dry-run" in sys.argv
LOCK = os.path.join(ROOT, "_tools", ".voice.lock")


def read_between(text, tag):
    m = re.search(rf"<!-- {tag} -->\n(.*?)\n<!-- /{tag} -->", text, re.S)
    return m.group(1) if m else ""


def beats(project):
    """[(beat, has_wav)] in order for every line with text in audio/lines.txt."""
    aud = os.path.join(ROOT, project, "audio")
    out = []
    p = os.path.join(aud, "lines.txt")
    if not os.path.exists(p):
        return out
    for ln in open(p, encoding="utf8"):
        if "|" in ln:
            b, t = ln.rstrip("\n").split("|", 1)
            if t.strip():
                out.append((b.strip(), os.path.exists(os.path.join(aud, b.strip() + ".wav"))))
    return out


def summary(project):
    bs = beats(project)
    if not bs:
        return dict(total=0, done=0, nxt="-", last="-", status="no lines.txt")
    done = [b for b, ok in bs if ok]
    missing = [b for b, ok in bs if not ok]
    return dict(total=len(bs), done=len(done), nxt=missing[0] if missing else "-", last=done[-1] if done else "-",
                status="complete" if not missing else ("in progress" if done else "not started"))


def write_progress(text, queue, note):
    today = datetime.date.today().isoformat()
    rows = ["| # | Project folder | Beats with text | Recorded | Last recorded | Next beat | Status |", "|---|---|---|---|---|---|---|"]
    for i, p in enumerate(queue, 1):
        s = summary(p)
        rows.append(f"| {i} | {p} | {s['total']} | {s['done']} | {s['last']} | {s['nxt']} | {s['status']} |")
    table = "\n".join(rows) + f"\n\nTable refreshed {today} by `_tools/daily_voice.py` (the .wav files are the truth)."
    text = re.sub(r"(<!-- status -->\n).*?(\n<!-- /status -->)", lambda m: m.group(1) + table + m.group(2), text, flags=re.S)
    text = text.rstrip("\n") + f"\n- {datetime.datetime.now():%Y-%m-%d %H:%M} {note}\n"
    open(PROG, "w", encoding="utf8").write(text)


def main():
    text = open(PROG, encoding="utf8").read()
    queue = [l.strip() for l in read_between(text, "queue").splitlines() if l.strip() and not l.startswith("#")]
    if "--refresh" in sys.argv:
        write_progress(text, queue, "status table refreshed (no recording)")
        return
    target = next((p for p in queue if summary(p)["status"] != "complete"), None)
    if not target:
        print("Every project in the queue is fully recorded.")
        if not DRY:
            write_progress(text, queue, "nothing to record: every project in the queue is complete")
        return
    missing = [b for b, ok in beats(target) if not ok]
    print(f"Project: {target}; {len(missing)} beats missing; next {missing[0]}")
    if DRY:
        print("Dry run, would record in order:", " ".join(missing[:20]), "..." if len(missing) > 20 else "")
        return
    before = summary(target)["done"]
    r = subprocess.run([sys.executable, os.path.join(ROOT, "_tools", "record_batch.py"), "--battle", target] + missing,
                       capture_output=True, text=True)
    print(r.stdout)
    if r.stderr.strip():
        print(r.stderr[-600:])
    after = summary(target)
    n = after["done"] - before
    failed = [l for l in r.stdout.splitlines() if "FAILED" in l]
    reason = ""
    if failed:
        reason = " Stopped: " + failed[-1][:220]
    write_progress(text, queue, f"{target}: recorded {n} new beat(s); now {after['done']}/{after['total']} (next {after['nxt']}).{reason}")
    print(f"Recorded {n}; {after['done']}/{after['total']} done for {target}.")


if __name__ == "__main__":
    if os.path.exists(LOCK) and (datetime.datetime.now().timestamp() - os.path.getmtime(LOCK)) < 3 * 3600:
        sys.exit("Another voice run is in progress (lock file younger than 3 hours); exiting.")
    open(LOCK, "w").write(str(os.getpid()))
    try:
        main()
    finally:
        if os.path.exists(LOCK):
            os.remove(LOCK)
