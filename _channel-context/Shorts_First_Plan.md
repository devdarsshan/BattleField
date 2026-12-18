# Shorts-first plan (from 2026-12-07)

Why: see `Shorts_vs_Long_Analysis_2026-12-07.md`. Shorts brought 90% of views and 8 of 10 subscribers. Uri and Kargil long videos stalled at a 1.4-1.6% click-through rate (CTR). The user approved the direction on 2026-12-07 ("write a plan now, and start doing one by one").
Review date: **2027-01-07**.

## Rules for this plan
- Never delete and re-upload a published video. Fix its title and thumbnail in Studio instead.
- Shorts are re-rendered vertical (1080x1920) in Godot from the existing sets, never cropped from the 16:9 film (Playbook 0a).
- Lane: modern Indian army stories (1947 onwards). Hook pattern: one surprising fact about one soldier or a number, written as a statement or a question.
- Every fact in `Sources.md`; hedge anything disputed. No text in Flow images except thumbnails.
- Voice: Algieba at **1.2x speed** (about 164 words a minute, pitch kept; chosen by the user 2026-12-07), set per folder in `audio/voice.txt` (`tempo=1.2`); untouched takes stay in `audio/raw/`. 10 free requests a day per key. One Short is about 2 requests (opener plus body), or 1 if it is written as one take.
- Every Short gets a "Related video" pointing to the long video on the same topic.
- Uploading is publishing: show the user the files and texts first. Edits the user has asked for (titles, related video) can be done directly in Studio.

## Step 1. Repackage the long videos (this week, no build time)
| Video | Old title (live) | New title | Done |
|---|---|---|---|
| Uri | URI: How Indian Commandos Crossed the LoC and Came Home | Uri Surgical Strike (2016): How India Hit Back Across the LoC in 11 Days | |
| Kargil | Kargil War (1999): How India Took Back Tiger Hill | Kargil War (1999): The 19-Year-Old Who Climbed Tiger Hill and Was Declared Dead | |

Facts: Uri attack on 18 Sep 2016, raid on the night of 28-29 Sep (Uri `Sources.md` 1, 17). Yadav was 19, led the climb and was at first named for the medal as killed in action; the dead man was a namesake (Kargil `Sources.md` 26, 31).
- End the running A/B tests, then set the new titles.
- New tactical thumbnails in Flow (free) to match each new title, approved by the user before they go up.
- Read CTR and impressions again 7 days after the change.

## Step 2. Link Shorts to long videos
Set the Related video on all 12 published Shorts: Uri Shorts → Uri, Kargil Shorts → Kargil, Hydaspes Shorts → Hydaspes, Colachel Shorts → Colachel.

## Step 3. Series 1: "Param Vir Chakra" Shorts on the Kargil set (first 4)
| # | Soldier | Hook fact (to check in sources) | Set |
|---|---|---|---|
| P1 | Capt Vikram Batra, 13 JAK Rif | "Yeh dil maange more" at Point 5140; killed at Point 4875 | `set_ridge.gd` (5140/4875) |
| P2 | Lt Manoj Kumar Pandey, 1/11 GR | Khalubar / Jubar Top, killed clearing bunkers | ridge set, night |
| P3 | Rifleman Sanjay Kumar, 13 JAK Rif | Area Flat Top, Point 4875, took a machine gun from the enemy | `set_ridge.gd` |
| P4 | Grenadier Yogendra Singh Yadav | Already made as "the medal" (1,352 views): don't repeat; use as the series' model | none |

Each one: sources → 50-60 s script (one take) → voice → vertical staging and stills to the user → render → edit (hook text, captions, end card, music bed) → Flow thumbnail (9:16) → upload package. One Short a day once the pipeline is running.

## Step 4. Series 2: "How a few beat many" (after the first PVC batch)
Asal Uttar (Abdul Hamid, PVC; tanks), Rezang La (Shaitan Singh, PVC), Saragarhi (21 vs thousands), Op Khukri (2000), Kuwait airlift (1990), Op Cactus (1988). Order by kit reuse: Rezang La and the mountain stories first, then tanks, then aircraft.

## Step 5. Long videos
Paused except repackaging. The next long video is the topic of whichever Short first passes about 20K views. Saraighat and Khanwa stay paused.

## Weekly check (every Monday)
Shorts: views by day 3, stayed-to-watch rate (aim for 60%+), subscribers per Short. Long: CTR and impressions after repackaging. Write the numbers in the log below.

## Log
- 2026-12-07: plan written.
- 2026-12-07: **titles changed in Studio** (both title A/B tests ended; Studio deletes the test when the title is edited). Uri: "Uri Surgical Strike (2016): How India Hit Back Across the LoC in 11 Days". Kargil: "Kargil War (1999): The 19-Year-Old Who Climbed Tiger Hill and Was Declared Dead". Before: Uri 310 impressions, 1.6% CTR, 22 views; Kargil 291 impressions, 1.4% CTR, 21 views.
- 2026-12-07: **Related video set on all 12 Shorts** (checked after reload).
- 2026-12-07: new thumbnails made in Flow (Nano Banana 2, 0 credits), logo over Flow's mark with `_tools/thumb_logo.py`: Uri `4.Uri Surgical Strike/final/repackage_2026-12-07/thumbnail_11_days.jpg` (new scene, base `refs/flow/thumb/T2_base_loc_crossing.png`), Kargil `5.Kargil Tiger Hill/final/repackage_2026-12-07/thumbnail_he_was_alive.jpg` (night cliff with a new headline). Waiting for the user's approval before upload.
- 2026-12-07: PVC Shorts research done: `6.Kargil PVC Shorts/Sources.md` (official citations read only through copies; gallantryawards.gov.in failed its certificate check, so read them in a normal browser before upload). Scripts drafted: `6.Kargil PVC Shorts/PVC_Shorts_Script.md` (P1 Batra 108 words, P2 Pandey 112, P3 Sanjay Kumar 116; one voice take each). Waiting for the user's approval before voice.
- 2026-12-07: scripts approved by the user; voice recorded (P1 50.3 s, P2 47.6 s, P3 49.1 s). Tracker: `6.Kargil PVC Shorts/PROGRESS.md`. Next: vertical staging on the Kargil kit.
- 2026-12-07: the user feels the voice got slower. Measured: it did not (new PVC takes 137 words a minute, Uri long 138, Kargil long 134); it is the calm long-form style, while top Shorts run about 160-180. Free speed tests (1.1x, 1.2x, 1.3x, pitch kept) in `6.Kargil PVC Shorts/audio/speed_test/`. `record_batch.py` now reads an optional `<project>/audio/voice.txt` (voice, style, tempo).
- 2026-12-07: Series 2 scripts drafted: `7.PVC Mountain Shorts/Mountain_Shorts_Script.md` (M1 Shaitan Singh, M2 Joginder Singh, M3 Thapa, M4 Bana Singh) and queued for tomorrow's voice job (4 requests). Waiting for the user's approval and voice choice.
- 2026-12-07: the user chose **1.2x** after the speed tests. P1-P3 sped up (41.9 / 39.6 / 41.0 s; originals in `audio/raw/`); `voice.txt` with `tempo=1.2` in `6.Kargil PVC Shorts` and `7.PVC Mountain Shorts`, so tomorrow's job records M1-M4 at 1.2x.
- 2026-12-07: M1-M4 scripts approved by the user; the daily job records them on 2026-12-08 at 1.2x.
- 2026-12-08: **M1-M4 recorded** (`7.PVC Mountain Shorts/audio/`), 4/4, by the daily voice job (`VOICE_PROGRESS.md`). Next: vertical staging and stills on the Kargil ridge kit, for the user's approval before build.
- 2026-12-07: **P3 (Sanjay Kumar) finished**: stills approved by the user, rendered 1080x1920 in Godot (`6.Kargil PVC Shorts/godot/`), edited with hook, captions, plates, card, end card and music bed: `6.Kargil PVC Shorts/final/P3_sanjay_kumar_1080x1920.mp4` (44.5 s). Next: its Flow 9:16 thumbnail, then the upload package for the user's OK.
- 2026-12-07: **P3 thumbnails made** in Flow 9:16 (two scenes, text and clean; logo over Flow's mark with `6.Kargil PVC Shorts/edit/make_vertical_thumb.py`, the 9:16 version of the logo step). Upload package: `6.Kargil PVC Shorts/final/UPLOAD/Upload_Package.md`. The user chose A (taxi street to Kargil ridge). Waiting for the citation check and the OK to upload.
