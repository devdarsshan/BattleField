# Kargil War: Tiger Hill: YouTube upload package (long video and three Shorts)

Ready to paste into YouTube Studio. Facts match `Sources.md` and the final script. Made 2026-11-26 from the 1080p finals.
Nothing here has been played; levels were checked with a loudness meter only.

## Files in this folder
| What | File |
|---|---|
| Video **with music and effects** (12:24, 1920x1080, 24 fps, -14 LUFS) | `1_long_video/with_music/Kargil_1080p_FINAL_MIX.mp4` |
| Video **narration only**, same picture | `1_long_video/no_music/Kargil_1080p_FINAL.mp4` |
| English subtitles, timed to the final cut (fits both versions) | `1_long_video/Kargil_EN.srt` |
| Thumbnails (1280x720, made in Flow, channel logo over Flow's corner mark) | `1_long_video/thumbnail_A.jpg`, `_B.jpg`, `_C.jpg` (one per test title); `thumbnail_clean.jpg` (no text); sheet `final/thumbnails_review.jpg` |
| Short 1, the medal (1080x1920) | `2_shorts/with_music/Kargil_Short_1_the_medal_MIX.mp4`, `2_shorts/no_music/Kargil_Short_1_the_medal.mp4` |
| Short 2, the note | `2_shorts/with_music/Kargil_Short_2_the_note_MIX.mp4`, `2_shorts/no_music/Kargil_Short_2_the_note.mp4` |
| Short 3, Tololing | `2_shorts/with_music/Kargil_Short_3_tololing_MIX.mp4`, `2_shorts/no_music/Kargil_Short_3_tololing.mp4` |

The music sits under the voice with mild ducking: it dips a few dB while the narrator speaks instead of going silent, and
the background sits about 8 dB under the voice (user note, 2026-11-26). If you upload the narration-only files, drop the
MUSIC and SOUND EFFECTS lines from the descriptions.

Rebuild: `python edit/sound_mix.py film` / `shorts` (music and effects), `python edit/make_package.py` (subtitles and
chapters), `python edit/make_thumbnail.py` (thumbnail).

---

## 1. Titles for Test & compare

| Test | Title | Characters | Thumbnail | Headline on the thumbnail |
|---|---|---|---|---|
| A | `Kargil War (1999): How India Took Back Tiger Hill \| 3D Battle Analysis` | 69 | `thumbnail_A.jpg`: the plan, day, massif from above, three blue arrows (west, east, the cliff) | KARGIL WAR 1999 |
| B | `Battle of Tiger Hill (1999): How a 19-Year-Old Climbed a Cliff Under Fire` | 73 | `thumbnail_B.jpg`: the climb, night, the Ghatak platoon on the rope, bursts on the bunkers above | 19 YEARS OLD. UP THE CLIFF. |
| C | `Kargil War (1999): How India Retook Mountains From Men Already on Top` | 68 | `thumbnail_C.jpg`: the odds, night, Pakistani bunkers on the summit looking down, Indian arrow climbing from below | THEY WERE ALREADY ON TOP |

Each test uses a different picture, not just different text, so the test measures which scene gets the click (user, 2026-11-26). Labels: PAKISTANI BUNKERS on all three; INDIA: 3 ATTACKS (A), GHATAK PLATOON (B), INDIAN ARMY (C).

"Kargil War" leads A and C: it is the search term (script header). Not yet approved by the user. Studio: `thumbnail_A.jpg` main, `_B` and `_C` in Test & compare.

---

## 2. Description

```
July 1999. Pakistani soldiers sit in stone bunkers on top of Tiger Hill, 5,000 metres above the only road to Ladakh. Every Indian attack has to come uphill, in the open. So how do you take a mountain from soldiers already standing on it?

A 3D battle analysis of the Kargil War, told through its most famous fight: the shepherds' report, Tololing, the Ghatak platoon's night climb up the cliff, Grenadier Yogendra Singh Yadav, the counter-attacks and Captain Karnal Sher Khan, and the meeting in Washington that ended the war.

CHAPTERS
0:00 Night on Tiger Hill
1:28 Kargil and the road
2:20 The shepherds' report
3:09 A war after Lahore
3:25 How do you attack a mountain?
4:00 The air war
4:17 Tololing
5:24 Point 5140
5:42 Tiger Hill
6:53 The assault
8:40 The counter-attacks
9:07 Captain Karnal Sher Khan
9:50 Washington
10:23 The last peaks and the cost
11:10 How India took the heights
11:49 Yogendra Singh Yadav

WHERE THE SOURCES DISAGREE
- When Tiger Hill fell: India announced it on 4 July and the Param Vir Chakra citation puts the top in Indian hands that morning; other accounts give 7 or 8 July for the top and its ridges.
- Yadav's wounds: 14, 15 or 17 bullets depending on the account; his citation says only "multiple injuries".
- How many reached the top: Yadav remembers a group of seven; the platoon was larger.
- Pakistan's dead: 453 (Pakistan Army list, 2010), 357 (Musharraf), over 4,000 (Nawaz Sharif). India's official count: 527 killed, 1,363 wounded.
- Tololing: regimental accounts give 13 June; one Wikipedia article gives early July.
- Who in Pakistan knew about the plan, and when, is still argued.
- Films (LOC Kargil, Lakshya, Shershaah) are dramatisations, not sources.

SOURCES
- Param Vir Chakra citation, Grenadier Yogendra Singh Yadav (via Wikipedia): https://en.wikipedia.org/wiki/Yogendra_Singh_Yadav
- Yogendra Singh Yadav interview (Rozana Spokesman): https://www.rozanaspokesman.com/punjabi-diaspora/personal-safety-last-on-soldier-s-mind-when-facing-enemy-kargil-hero.html
- The Hitavada (2023): https://www.thehitavada.com/Encyc/2023/11/14/The-youngest-recipient-of-PVC.html
- Brig Kushal Thakur, CO 18 Grenadiers (ETV Bharat): https://www.etvbharat.com/en/!state/operation-vijay-the-25th-anniversary-of-tiger-hill-recapture-by-india-during-kargil-war-enn24070405328
- "Capturing Tololing turning point in Kargil war" (The Tribune): https://www.tribuneindia.com/news/capturing-tololing-turning-point-in-kargil-war-says-ex-brigadier-267616
- Gen V. P. Malik on not crossing the LoC (India TV): https://www.indiatvnews.com/news/india-army-was-set-to-cross-loc-in-1999-but-vajpayee-stopped-us-former-army-chief-gen-vp-malik-351810
- ACM Anil Tipnis (The Tribune): https://www.tribuneindia.com/news/archive/nation/vajpayee-refused-permission-to-iaf-to-cross-loc-during-kargil-conflict-tipnis-794321
- Gen V. P. Malik, Kargil: From Surprise to Victory (HarperCollins, 2006)
- Kargil Review Committee, From Surprise to Reckoning (SAGE, 2000)
- Britannica, Kargil War: https://www.britannica.com/event/Kargil-War
- Wikipedia, Kargil War: https://en.wikipedia.org/wiki/Kargil_War
- Wikipedia, Battle of Tiger Hill: https://en.wikipedia.org/wiki/Battle_of_Tiger_Hill
- Government of India, Bharat Ranbhoomi Darshan, Tiger Hill: https://bharatrannbhoomidarshan.gov.in/shaurya_gatha/details/10/tiger-hill

MUSIC (Kevin MacLeod, incompetech.com, licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/)
"Hitman", "Oppressive Gloom", "Clash Defiant", "Eternal Hope", "Heroic Age"

SOUND EFFECTS (Freesound, CC0): swiftoid, craigsmith, mitchelk, qubodup, serøutōnin--deprivəd, nmscher, JovianSounds, Breviceps, Nice_Audio, PotatokingXII

Narration: AI voice. Animation: low-poly 3D, made in Godot. Maps are simplified and not to scale. Soldiers are shown as anonymous figures, not likenesses.

ABOUT THE CHANNEL
BattleField breaks down famous battles of Indian history in 3D, with the sources on screen. If you spot an error, tell us in the comments and we'll look into it.

#KargilWar #TigerHill #IndianArmy
```

Notes:
- Chapter times come from the real clip lengths (`edit/chapters.txt`): 16 chapters, starting at 0:00, each longer than 10 s.
- All five tracks are in the mix (`edit/sound_mix.py`); Asian Drums is not used. The effects list names only the sounds used.

---

## 3. Tags (under 500 characters)

```
kargil war, kargil war 1999, tiger hill, battle of tiger hill, tololing, yogendra singh yadav, param vir chakra, vikram batra, karnal sher khan, operation vijay, kargil vijay diwas, indian army, india pakistan war, 18 grenadiers, military history, battle analysis, 3d battle analysis, indian history, animated history
```

---

## 4. Studio settings (long video)

| Setting | Value |
|---|---|
| Visibility | **Private** first. Check subtitles and chapters once, then Public or Scheduled |
| Audience | Not made for kids |
| Category | Education |
| Language, caption language | English |
| Subtitles | Subtitles > Upload file > **With timing** > `Kargil_EN.srt`. Skim the names (Drass, Tololing, Bajwa, Karnal Sher Khan, Adhikari, Ravindranath) |
| Altered or synthetic content | **Yes**: the narration is an AI voice |
| Playlist | "Battles of India" |
| End screen | Over the last 20 s (S43, the rope and the summit at night). Subscribe and "Best for viewer" |
| Comments | On; expect comments from both countries, moderate for abuse only |

## 5. Pinned comment (long video)

```
Indian guns for 13 hours, then a rope up a cliff at night. Which part decided Tiger Hill: the artillery, the climb, or Delhi's choice not to cross the line? And which battle should we break down next?
```

---

## 6. The three Shorts

Upload one at a time, 48 hours apart, starting a day after the long video, in this order. For each: upload on desktop,
**Related video** = the long Kargil video, not made for kids, **altered or synthetic content: yes** (AI narration).
Replace `[VIDEO LINK]` with the long video's link. Each Short carries hook text, captions, name plates, a fact card and an
end card pointing to the full video.

### Short 1: the medal (`Kargil_Short_1_the_medal_MIX.mp4`, day 1)
Title: `India's highest medal was announced for a soldier who was still alive #shorts`
```
Kargil War, 1999. Grenadier Yogendra Singh Yadav, 19, led the climb up Tiger Hill and was hit again and again. His Param Vir Chakra was first announced as posthumous. He was alive.

Full 3D battle analysis: [VIDEO LINK]

Music: "Clash Defiant" Kevin MacLeod (incompetech.com), CC BY 4.0, http://creativecommons.org/licenses/by/4.0/
Sound effects: Freesound (CC0)

#shorts #kargilwar #indianarmy
```

### Short 2: the note (`Kargil_Short_2_the_note_MIX.mp4`, day 3)
Title: `Why an Indian brigadier praised a Pakistani captain at Kargil #shorts`
```
Kargil War, 1999. Captain Karnal Sher Khan led Pakistani counter-attacks near Tiger Hill and was killed. Brigadier M. P. S. Bajwa wrote a citation praising his courage, and it went back to Pakistan in his pocket.

Full 3D battle analysis: [VIDEO LINK]

Music: "Oppressive Gloom" Kevin MacLeod (incompetech.com), CC BY 4.0, http://creativecommons.org/licenses/by/4.0/
Sound effects: Freesound (CC0)

#shorts #kargilwar #history
```
Expect comments from both countries. Keep the pinned comment neutral.

### Short 3: Tololing (`Kargil_Short_3_tololing_MIX.mp4`, day 5)
Title: `Sir, I'm on Tololing Top: the night many call the turning point of Kargil #shorts`
```
Kargil War, June 1999. After three weeks of stalled attacks, 2 Rajputana Rifles went up Tololing behind heavy artillery. At 4:10 a.m. on 13 June their commanding officer radioed: "Sir, I'm on Tololing Top."

Full 3D battle analysis: [VIDEO LINK]

Music: "Clash Defiant" Kevin MacLeod (incompetech.com), CC BY 4.0, http://creativecommons.org/licenses/by/4.0/
Sound effects: Freesound (CC0)

#shorts #kargilwar #indianarmy
```

**Pinned comment (all three Shorts):** `Every claim here is sourced. The full Tiger Hill breakdown, from the shepherds' report to the last ridge: [VIDEO LINK]`

---

## 7. Pre-publish checklist
- [ ] You watch the long video and the three Shorts once (I checked them with stills and a loudness meter only; I never played them)
- [ ] Choose: with music or narration only (both are here); remove the music credit lines if you use narration only
- [ ] Titles chosen (A main, B and C in the test); thumbnails match
- [ ] `Sources.md` "Before publishing" items: Malik's chapters, the Rediff piece of 17 Aug 1999, Riedel on Blair House
- [ ] Subtitles uploaded with timing and spot-checked
- [ ] Altered-content answer: yes (AI narration), on the video and every Short
- [ ] End screen over the last 20 s
- [ ] Private, then Public or Scheduled
- [ ] Shorts: related video set, `[VIDEO LINK]` filled in, 48 hours apart
- [ ] After 48 hours: log views, CTR and average view duration in `PROGRESS.md`, then re-score `Video_Roadmap.md`
