# Shorts for "Kargil War: Tiger Hill" (written 2026-11-18; **final 2026-11-24**)

Three vertical Shorts (1080x1920, 24 fps, about -14 LUFS). **Re-rendered vertical in Godot from the vertical staging tables below, never cut from the 16:9 beats** (`_channel-context/Production_Playbook.md` section 0a, 2026-11-24). Sound: the long video's narration takes plus the N openers:
- Motion in the first frame, with a hook in large on-screen text for the first 3 s.
- **One new spoken line at the start of each Short** (N1-N3 below) so it stands alone. Everything after it is the long video's beats.
- Burned-in captions timed to the voice; an end card pointing to the full video.
- About 50 to 55 s each, end card included.

## Voice
**Queued 2026-11-24.** N1-N3 are in `audio/shorts_lines.txt` (outside the daily job, which records only `lines.txt`). Record them by hand with Algieba once the beats are done (3 requests): `python _tools/tts.py "5.Kargil Tiger Hill/audio/N1.wav" "<text>" --voice Algieba`, the same for N2 and N3.

| Line | Text | Words | About |
|---|---|---|---|
| N1 | Kargil, July nineteen ninety-nine. Grenadier Yogendra Singh Yadav, nineteen years old, leads the night climb up Tiger Hill. Near the top, he is hit again and again. | 27 | 14 s |
| N2 | Kargil, July nineteen ninety-nine. Indian soldiers have climbed to the top of Tiger Hill, and Pakistani troops counter-attack on the ridges around it. | 23 | 12 s |
| N3 | Kargil, June nineteen ninety-nine. For three weeks, Indian attacks on a ridge called Tololing have failed. A major and a battalion's second-in-command are dead. | 24 | 12 s |

## The Shorts
| Short | Built from | Length (estimate) | Pictures (shot list keys) |
|---|---|---|---|
| 1, the medal | N1 + S29 + S42 (from its second sentence) | about 52 s (segments run their narration plus 1 s) | K14, K15 under N1 and S29; K16 and the empty summit (S42) for the twist |
| 2, the note | N2 + S33 + S34 | about 50 s | K17 under N2 and S33, K18 for the note, K12 to close |
| 3, Tololing | N3 + S18 + S19 | about 50 s | K08 under N3 and S18, K09 for the radio call |

### Short 1: the medal
- **Spoken:** N1. Then S29: "Accounts differ on the number, but most say more than a dozen bullets hit him. He keeps climbing, crawls to the first bunker and throws a grenade inside, and the firing from it stops. Then, with the few men left, he fights on toward the next." Then S42, **trimmed to start at its second sentence** (cut the opening question "And Yogendra Singh Yadav?" in the edit; there is a clean pause after it): "His Param Vir Chakra is first announced for a soldier killed in action. Then he is found alive, in a hospital bed. The man who died was another soldier with the same name. At nineteen, Yadav is its youngest ever recipient."
- **First frame:** the lone climber on the face, a flare bursting above him (K14/K15).
- **Hook on screen:** ANNOUNCED DEAD. / FOUND ALIVE IN HOSPITAL.
- **Title:** `India's highest medal was announced for a soldier who was still alive #shorts`
- **Description:**
```
Kargil War, 1999. Grenadier Yogendra Singh Yadav, 19, led the climb up Tiger Hill and was hit again and again. His Param Vir Chakra was first announced as posthumous. He was alive.

Full 3D battle analysis: [VIDEO LINK]

#shorts #kargilwar #indianarmy
```

- **Vertical staging (re-render, Playbook 0a):**

| Segment | Spoken | In the frame | Vertical camera | Changes from the long video |
|---|---|---|---|---|
| 1a | N1 | The cliff face in full height: the lead climber high in the frame fixing a rope, the line of climbers below him on the rope, summit bunkers at the top edge (below the hook-text zone); a flare bursts at second 0 | Starts low on the rope line, rises up the face to the lead climber | S26-S27's face shot turned tall: the climbers stacked in one column instead of spread across; flare added for motion at frame 0; "hit again and again" lands on a muzzle flash from the top |
| 1b | S29 | Yadav crawling up the snow toward one bunker slit, in the middle third; grenade flash in the slit; the firing stops; he moves on toward a second slit higher in the frame | Low behind him, slow push; tilt up to the next bunker at the end | The two bunkers placed one above the other (in 16:9 they sit side by side); no wide of the summit |
| 1c | S42 from "His Param Vir Chakra..." | The summit at dawn, empty; the ropes hanging down the face; on "found alive" a slow tilt down the ropes into the valley; the final line holds on the top lit pink | Slow vertical drift down the ropes, then back up to the top | The 16:9 S42 drift along the cliff edge becomes a vertical move down and up the ropes; text card "ANNOUNCED DEAD / FOUND ALIVE" stacked in two lines; the end card follows |

### Short 2: the note
- **Spoken:** N2. Then S33 and S34 as recorded (Captain Karnal Sher Khan's counter-attacks and death on 5 July, Brigadier Bajwa's citation sent back in the pocket of his uniform, the Nishan-e-Haider, the top and its ridges secured by about 8 July).
- **First frame:** green figures coming up the snowy western ridge, rifles firing (K17).
- **Hook on screen:** AN INDIAN BRIGADIER'S NOTE / FOR A PAKISTANI CAPTAIN
- **Title:** `Why an Indian brigadier praised a Pakistani captain at Kargil #shorts`
- **Description:**
```
Kargil War, 1999. Captain Karnal Sher Khan led Pakistani counter-attacks near Tiger Hill and was killed. Brigadier M. P. S. Bajwa wrote a citation praising his courage, and it went back to Pakistan in his pocket.

Full 3D battle analysis: [VIDEO LINK]

#shorts #kargilwar #history
```
- **Note:** expect comments from both countries. Keep the pinned comment neutral; the facts are in `Sources.md` (fact 30).

- **Vertical staging (re-render, Playbook 0a):**

| Segment | Spoken | In the frame | Vertical camera | Changes from the long video |
|---|---|---|---|---|
| 2a | N2 | Green-clad figures coming up the snowy western ridge toward the camera, rifles firing; Indian figures behind rocks in the foreground, the summit above | Low, looking up the ridge, slight push | S31's side-on ridge shot turned to face down the ridge, so the attack comes top to bottom; muzzle flash at frame 0 |
| 2b | S33 | The Pakistani counter-attack line among rocks, one officer in front (no face; name plate stacked under him in the edit) | Slow push up the ridge to the officer | Only one group in frame instead of the whole ridge; name plate in the middle third, above the caption zone |
| 2c | S34 | A covered stretcher carried down a snowy track under a white flag, the flag high in the frame; on "the top and its ridges" rise up the massif to the summit | Follow the stretcher down, then a vertical rise up the peak | The 16:9 rise over the whole massif becomes a climb up the peak's height; "a citation in his pocket" gets a close detail of the folded paper (no face) |

### Short 3: Tololing
- **Spoken:** N3. Then S18 and S19 as recorded (2 Rajputana Rifles take over, Major Vivek Gupta killed leading, "Sir, I'm on Tololing Top" at 4:10 a.m., the method that India repeats).
- **First frame:** artillery bursts lighting a rocky crest at night (K08).
- **Hook on screen:** "SIR, I'M ON TOLOLING TOP."
- **Title:** `Sir, I'm on Tololing Top: the night many call the turning point of Kargil #shorts`
- **Description:**
```
Kargil War, June 1999. After three weeks of stalled attacks, 2 Rajputana Rifles went up Tololing behind heavy artillery. At 4:10 a.m. on 13 June their commanding officer radioed: "Sir, I'm on Tololing Top."

Full 3D battle analysis: [VIDEO LINK]

#shorts #kargilwar #indianarmy
```

- **Vertical staging (re-render, Playbook 0a):**

| Segment | Spoken | In the frame | Vertical camera | Changes from the long video |
|---|---|---|---|---|
| 3a | N3 | Artillery bursts lighting the Tololing crest at the top of the frame; the dark slope below with a few men pinned behind rocks | Static, slow push up toward the crest | Bursts at frame 0; the crest placed high, the slope fills the frame below it |
| 3b | S18 | A fresh column climbing in single file up the slope toward the crest, under the bursts; on "killed leading" the front figure falls out of focus | Behind the column, rising with it | The 16:9 tracking shot becomes a climb straight up the frame; column stacked top to bottom |
| 3c | S19 | Dawn on the top: an officer with a radio handset, face turned away, framed waist up; on "again and again" rise above him to the ridges beyond | Push in to the radio, then rise | Closer than the long video; the quote "SIR, I'M ON TOLOLING TOP" as a stacked card in the upper middle; the westward look turns into a rise |

**Pinned comment (all three):** `Every claim here is sourced. The full Tiger Hill breakdown, from the shepherds' report to the last ridge: [VIDEO LINK]`

## Upload order (one at a time, 48 hours apart, starting a day after the long video)
1. **Short 1, the medal.** The strongest twist; needs no context.
2. **Short 3, Tololing.** The famous radio call.
3. **Short 2, the note.** The most respectful and the most argued; post it last.

## Studio settings for each Short
- Upload on desktop. **Related video:** the full Kargil video. **Audience:** not made for kids. **Altered or synthetic content:** yes (AI narration).
- Music: if the long video uses licensed music, paste its credit line into every description.

## Notes
- All facts come from the script and `Sources.md`; N1-N3 add none. "Three weeks" in N3 is 22 May to 12 June (facts 14-16).
- No likenesses of Yadav, Bajwa, Sher Khan or the Tololing officers; name plates only.
- Never play the Shorts without the user's permission; check with preview frames and a loudness meter.
- Build order (Playbook 0a): vertical stills of every segment to the user first, then the 1080x1920 clips, then overlays, captions and the end card.
- After 48 hours, log each Short's views, swipe-through and average view duration in `PROGRESS.md`.
