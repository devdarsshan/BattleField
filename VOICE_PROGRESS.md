# Voice progress (Gemini TTS, voice Algieba)

The daily job `_tools/daily_voice.py` records the next missing beats of the first unfinished project in the queue, stops when the quota is
spent (10 requests a day per Google project; two keys in `~/.flow-mcp/` = 20 a day), refreshes the table and adds a line to the log.
A beat counts as recorded when `<project>/audio/Sxx.wav` exists. Text is read from `<project>/audio/lines.txt`.
Do not edit the table by hand (the job rewrites it). To change the order or add a battle, edit the queue.

## Queue (one project folder per line, in recording order)
<!-- queue -->
7.PVC Mountain Shorts
5.Kargil Tiger Hill
4.Uri Surgical Strike
3.Battle of Saraighat v4
2.Battle of Hydaspes
<!-- /queue -->

## Status
<!-- status -->
| # | Project folder | Beats with text | Recorded | Last recorded | Next beat | Status |
|---|---|---|---|---|---|---|
| 1 | 7.PVC Mountain Shorts | 4 | 4 | M4 | - | complete |
| 2 | 5.Kargil Tiger Hill | 43 | 43 | S43 | - | complete |
| 3 | 4.Uri Surgical Strike | 43 | 43 | S43 | - | complete |
| 4 | 3.Battle of Saraighat v4 | 42 | 42 | S42 | - | complete |
| 5 | 2.Battle of Hydaspes | 41 | 41 | S41 | - | complete |

Table refreshed 2026-12-17 by `_tools/daily_voice.py` (the .wav files are the truth).
<!-- /status -->

## Notes
- PVC Mountain Shorts (queued 2026-12-07): four one-take Shorts M1-M4 in `7.PVC Mountain Shorts/audio/lines.txt` (4 requests, one day). Voice settings in its `audio/voice.txt` (voice, style, tempo; read by `record_batch.py`). Tempo 1.2 (chosen by the user 2026-12-07). Scripts approved by the user 2026-12-07; if the scripts or voice change before the run, edit `lines.txt` / `voice.txt`, and delete any take that must be redone.
- Kargil PVC Shorts P1-P3 (`6.Kargil PVC Shorts/`): recorded by hand 2026-12-07. To re-record them in a new voice, add a `voice.txt` there, move `audio/P*.wav` to `audio/old/`, and add the folder to the queue.
- Kargil (queued 2026-11-24): script final; 43 beats in `5.Kargil Tiger Hill/audio/lines.txt` (S01-S43), first in the queue because every other project is complete. At 20 requests a day about 3 days. The end-screen line (S44) waits until the next video is chosen. Shorts openers N1-N3 are in `audio/shorts_lines.txt`, outside the daily job: record them by hand once the beats are done (3 requests).
- Uri: script approved by the user 2026-11-18; 43 beats in `lines.txt` (S01-S43). The end-screen line (S44) is not in `lines.txt` until the next video is chosen. At 20 requests a day it takes about 3 days.
- Saraighat: all 42 beats (S01-S42) recorded as of 2026-10-28. The end-screen line (S43) is not in `lines.txt`: record it only after the Hydaspes video is published; until then the end screen is a silent fade.
- Hydaspes: 41 beats in `lines.txt`, none recorded yet. Its end-screen line points to the Sivaganga video; same rule as above.
- Saraighat's takes now live in `3.Battle of Saraighat v4/audio/` (copied 2026-11-18; v1-v3 are superseded and may be deleted).
- Uri Shorts openers: N1-N3 (`4.Uri Surgical Strike/audio/shorts_lines.txt` -> `audio/N1.wav`, `N2.wav`, `N3.wav`) **recorded and complete** 2026-11-24 (by hand at the user's request, Algieba, 3 requests). They are outside the daily job's table, which counts only `lines.txt` beats.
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
- 2026-11-10 10:20 nothing to record: every project in the queue is complete
- 2026-11-10 11:14 nothing to record: every project in the queue is complete
- 2026-11-11 11:14 nothing to record: every project in the queue is complete
- 2026-11-12 11:14 nothing to record: every project in the queue is complete
- 2026-11-13 11:14 nothing to record: every project in the queue is complete
- 2026-11-16 11:14 nothing to record: every project in the queue is complete
- 2026-11-17 11:14 nothing to record: every project in the queue is complete
- 2026-11-18 10:34 nothing to record: every project in the queue is complete
- 2026-11-18 10:59 nothing to record: every project in the queue is complete
- 2026-11-18 11:14 nothing to record: every project in the queue is complete
- 2026-11-18 15:30 4.Uri Surgical Strike: recorded 26 new beat(s); now 26/43 (next S27). Stopped: S27 FAILED: Gemini TTS refused key #2 (429): {   "error": {     "code": 429,     "message": "You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https
- 2026-11-19 11:17 4.Uri Surgical Strike: recorded 6 new beat(s); now 32/43 (next S33). Stopped: S33 FAILED: Gemini TTS refused key #2 (429): {   "error": {     "code": 429,     "message": "You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https
- 2026-11-20 11:20 4.Uri Surgical Strike: recorded 11 new beat(s); now 43/43 (next -).
- 2026-11-24 10:18 4.Uri Surgical Strike Shorts: recorded N1, N2, N3 (by hand, at the user's request); Shorts openers complete.
- 2026-11-24 11:14 nothing to record: every project in the queue is complete
- 2026-11-24 12:13 5.Kargil Tiger Hill: recorded 22 new beat(s); now 22/43 (next S23). Stopped: S23 FAILED: Gemini TTS refused key #2 (429): {   "error": {     "code": 429,     "message": "You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https
- 2026-11-25 11:27 5.Kargil Tiger Hill: recorded 21 new beat(s); now 43/43 (next -).
- 2026-11-26 11:14 nothing to record: every project in the queue is complete
- 2026-11-27 11:14 nothing to record: every project in the queue is complete
- 2026-11-30 11:14 nothing to record: every project in the queue is complete
- 2026-12-01 11:14 nothing to record: every project in the queue is complete
- 2026-12-02 11:13 nothing to record: every project in the queue is complete
- 2026-12-03 11:14 nothing to record: every project in the queue is complete
- 2026-12-07 18:21 nothing to record: every project in the queue is complete
- 2026-12-08 11:19 7.PVC Mountain Shorts: recorded 4 new beat(s); now 4/4 (next -).
- 2026-12-09 11:14 nothing to record: every project in the queue is complete
- 2026-12-10 11:14 nothing to record: every project in the queue is complete
- 2026-12-11 11:14 nothing to record: every project in the queue is complete
- 2026-12-14 11:14 nothing to record: every project in the queue is complete
- 2026-12-15 11:13 nothing to record: every project in the queue is complete
- 2026-12-16 11:14 nothing to record: every project in the queue is complete
- 2026-12-17 11:14 nothing to record: every project in the queue is complete
