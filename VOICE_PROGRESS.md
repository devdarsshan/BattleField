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
| 1 | Battle of Saraighat | 42 | 21 | S21 | S22 | in progress |
| 2 | Battle of Hydaspes | 41 | 0 | - | S01 | not started |

Table refreshed 2026-10-28 by `_tools/daily_voice.py` (the .wav files are the truth).
<!-- /status -->

## Notes
- Saraighat: S01-S21 recorded on 2026-10-27 (both keys used up); S22-S42 are next. The end-screen line (S43) is not in `lines.txt`: record it only after the Hydaspes video is published; until then the end screen is a silent fade.
- Hydaspes: 41 beats in `lines.txt`, none recorded yet. Its end-screen line points to the Sivaganga video; same rule as above.
- `Battle of Saraighat v2/audio/` holds copies of S01-S21 only; copy the new wavs there when v2 grows past S21.
- Never use the voice quota for tests.

## Run log
- 2026-10-28 16:41 status table refreshed (no recording)
