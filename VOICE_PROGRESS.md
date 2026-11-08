# Voice progress (Gemini TTS, voice Algieba)

The daily job `_tools/daily_voice.py` records the next missing beats of the first unfinished project in the queue, stops when the quota is
spent (10 requests a day per Google project; two keys in `~/.flow-mcp/` = 20 a day), refreshes the table and adds a line to the log.
A beat counts as recorded when `<project>/audio/Sxx.wav` exists. Text is read from `<project>/audio/lines.txt`.
Do not edit the table by hand (the job rewrites it). To change the order or add a battle, edit the queue.

## Queue (one project folder per line, in recording order)
<!-- queue -->
Battle of Saraighat
Battle of Hydaspes
<!-- /queue -->

## Status
<!-- status -->
| # | Project folder | Beats with text | Recorded | Last recorded | Next beat | Status |
|---|---|---|---|---|---|---|
| 1 | Battle of Saraighat | 42 | 42 | S42 | - | complete |
| 2 | Battle of Hydaspes | 41 | 41 | S41 | - | complete |

Table refreshed 2026-11-06 by `_tools/daily_voice.py` (the .wav files are the truth).
<!-- /status -->

## Notes
- Saraighat: all 42 beats (S01-S42) recorded as of 2026-10-28. The end-screen line (S43) is not in `lines.txt`: record it only after the Hydaspes video is published; until then the end screen is a silent fade.
- Hydaspes: 41 beats in `lines.txt`, none recorded yet. Its end-screen line points to the Sivaganga video; same rule as above.
- `Battle of Saraighat v2/audio/` holds copies of S01-S21 only; copy S22-S42 there when v2 grows past S21 (not yet done).
- Never use the voice quota for tests.

## Run log
- 2026-10-28 16:41 status table refreshed (no recording)
- 2026-10-28 17:00 Battle of Saraighat: recorded 21 new beat(s); now 42/42 (next -).
- 2026-10-29 12:24 Battle of Hydaspes: recorded 2 new beat(s); now 2/41 (next S03). Stopped: S03 FAILED: Gemini TTS refused key #2 (429): {   "error": {     "code": 429,     "message": "You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https
- 2026-11-02 11:41 Battle of Hydaspes: recorded 22 new beat(s); now 24/41 (next S25). Stopped: S25 FAILED: Gemini TTS refused key #2 (429): {   "error": {     "code": 429,     "message": "You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https
- 2026-11-03 11:25 Battle of Hydaspes: recorded 17 new beat(s); now 41/41 (next -).
- 2026-11-04 11:14 nothing to record: every project in the queue is complete
- 2026-11-05 11:14 nothing to record: every project in the queue is complete
- 2026-11-06 11:14 nothing to record: every project in the queue is complete
