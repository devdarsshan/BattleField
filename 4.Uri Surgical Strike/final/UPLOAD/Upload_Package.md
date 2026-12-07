# Uri Surgical Strike: YouTube upload package (long video and three Shorts)

Ready to paste into YouTube Studio. Facts match `Sources.md` and the approved script. Made 2026-11-26 from the 1080p finals.
Nothing here has been played; levels were checked with a loudness meter only.

## Files to upload
| What | File |
|---|---|
| Video (11:48, 1920x1080, 24 fps, music and effects, -14 LUFS) | `final/Uri_1080p_FINAL_MIX.mp4` |
| English subtitles, timed to the final cut | `final/Uri_EN.srt` |
| Thumbnails (1280x720, made in Flow, channel logo over Flow's corner mark) | `final/thumbnail_A.jpg`, `_B.jpg`, `_C.jpg` (one per test title); `final/thumbnail_clean.jpg` (no text) |
| Short 1, the leopard (52 s, 1080x1920) | `final/shorts/Uri_Short_1_leopard_MIX.mp4` |
| Short 2, the way back (46 s) | `final/shorts/Uri_Short_2_the_way_back_MIX.mp4` |
| Short 3, the numbers (51 s) | `final/shorts/Uri_Short_3_the_numbers_MIX.mp4` |

Upload the `_MIX` files. The files without `_MIX` are the same pictures with narration only.
Rebuild: `python edit/sound_mix.py film` / `shorts` (music and effects), `python edit/make_package.py` (subtitles and chapters), `python edit/make_thumbnail.py`.

---

## 1. Titles and thumbnails for Test & compare

The format follows CLAUDE.md rule 10 where it fits; no casualty or troop numbers (decision 2026-11-18: they are all disputed).

| Test | Title | Characters | Thumbnail | Headline on the thumbnail |
|---|---|---|---|---|
| A | `Uri Surgical Strike (2016): How Indian Commandos Crossed the LoC and Came Home` | 78 | `thumbnail_A.jpg` | URI 2016: IN AND OUT BEFORE DAWN |
| B | `Uri Surgical Strike (2016): Why India Told the World` | 52 | `thumbnail_B.jpg` | WHY INDIA TOLD THE WORLD |
| C | `The Night Indian Commandos Crossed the LoC: Uri Surgical Strike 3D Analysis` | 75 | `thumbnail_C.jpg` | URI SURGICAL STRIKE, 2016 |

All three carry two small labels (INDIAN COMMANDOS, LAUNCH PADS) and one red arrow from the team to the burning shelters.
Titles and thumbnails **approved by the user, 2026-11-26**.

---

## 2. Description

```
In September 2016, Indian commandos crossed the Line of Control on foot, hit militant launch pads and walked back before dawn. Then India did something it had never done before: it told the world.

A 3D battle analysis of the Uri surgical strike: the attack on the Uri camp, the choice in Delhi, the Para Special Forces and the leopard trick, the raid and the hardest part, the way back. Plus every casualty claim side by side, and what the movie got wrong.

CHAPTERS
0:00 Midnight on the Line of Control
1:25 The line and the camp
1:59 The attack at Uri
3:06 Delhi's choice
3:58 The launch pads
4:27 The commandos and their kit
5:15 The leopard trick
5:50 Crossing the line
6:38 The strike
6:56 The way back
7:52 Telling the world
8:46 Pakistan's answer
9:17 How many died?
9:50 Myths and the movie
10:42 Did it work?

WHERE THE SOURCES DISAGREE
- How many militants died: the Army gave no number at the briefing; Indian TV said 35 to 50; the Army later spoke of about 20; people across the line told the Indian Express of perhaps 8 to 10 at two sites; some analysts say a dozen or fewer; Pakistan says none.
- Pakistan says no raid happened, only Indian fire across the line that killed two of its soldiers.
- The leopard-urine story comes from one officer, Lt Gen Rajendra Nimbhorkar (2018). No one else has confirmed it.
- No official figure exists for how many commandos took part.
- Early reports of helicopters are wrong: the government said the raid was on the ground.
- The film "Uri: The Surgical Strike" (2019) is a dramatisation and changes many details.

SOURCES
- DGMO Lt Gen Ranbir Singh, press briefing, 29 Sep 2016 (full text): https://embed2.zeenews.com/news/india/surgical-strikes-across-loc-full-text-of-dgmo-lt-gen-ranbir-singh-s-press-briefing_1935077.html
- Shiv Aroor and Rahul Singh, India's Most Fearless (Penguin, 2017), ch. 1; summary in The Tribune: https://www.tribuneindia.com/news/archive/nation/return-part-was-most-difficult-says-major-who-led-surgical-strikes-464970/
- Lt Gen D. S. Hooda, Military Literature Festival, Dec 2018 (Business Standard/ANI): https://www.business-standard.com/article/news-ani/surgical-strike-was-overhyped-says-lt-gen-retd-ds-hooda-118120800112_1.html
- Lt Gen Rajendra Nimbhorkar, Sep 2018 (The Tribune): https://www.tribuneindia.com/news/archive/nation/leopard-urine-kept-dogs-off-surgical-strike-route-retd-gen-652066
- The Wire, "Surgical strikes: what we know and what we don't": https://thewire.in/69665/surgical-strikes-know-dont-know/
- IDSA, "Uri, Surgical Strikes and International Reactions": https://www.idsa.in/publisher/issuebrief/uri-surgical-strikes-and-international-reactions
- Wikipedia, 2016 Uri attack: https://en.wikipedia.org/wiki/2016_Uri_attack
- Wikipedia, 2016 Indian Line of Control strike: https://en.wikipedia.org/wiki/2016_Indian_Line_of_Control_strike

MUSIC (Kevin MacLeod, incompetech.com, licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/)
"Hitman", "Oppressive Gloom", "Clash Defiant", "Eternal Hope", "Heroic Age"

SOUND EFFECTS (Freesound, CC0): Vrymaa, swiftoid, craigsmith, mitchelk, qubodup, serøutōnin--deprivəd, nmscher, Heigh-hoo, JovianSounds, jdaniel1999, Breviceps, Nice_Audio, PotatokingXII, peridactyloptrix

Narration: AI voice. Animation: low-poly 3D, made in Godot. Maps are simplified and not to scale.

ABOUT THE CHANNEL
BattleField breaks down famous battles of Indian history in 3D, with the sources on screen. If you spot an error, tell us in the comments and we'll look into it.

#UriSurgicalStrike #IndianArmy #IndianHistory
```

Notes:
- Chapter times come from the real clip lengths (`edit/chapters.txt`): 15 chapters, starting at 0:00, each longer than 10 s.
- The music credit is the line incompetech asks for; all five tracks are in the mix (`edit/sound_mix.py`). Asian Drums is not used.
- About 3,300 characters, under the 5,000 limit.

---

## 3. Tags (under 500 characters)

```
uri surgical strike, surgical strike 2016, uri attack, uri attack 2016, indian army, para special forces, line of control, loc, kashmir, india pakistan, launch pads, major mike tango, ds hooda, military history, battle analysis, 3d battle analysis, indian history, animated history, uri the surgical strike, balakot
```

---

## 4. Studio settings (long video)

| Setting | Value |
|---|---|
| Visibility | **Private** first. Check subtitles and chapters once, then Public or Scheduled |
| Audience | Not made for kids |
| Category | Education |
| Language, caption language | English |
| Subtitles | Subtitles > Upload file > **With timing** > `final/Uri_EN.srt`. Skim the names (Nimbhorkar, Hooda, Jaish-e-Mohammed, Nowshera, Kupwara, Poonch) |
| Altered or synthetic content | **Yes**: the narration is an AI voice. Check Studio's current wording |
| Playlist | "Battles of India" |
| Thumbnail | `thumbnail_A.jpg` main; add `_B` and `_C` in Test & compare (with titles B and C if Studio offers title tests) |
| End screen | Over the last 20 s (S43, the column at dawn, from about 11:28). Subscribe and "Best for viewer". Keep elements in the upper half (sky) |
| Comments | On |

## 5. Pinned comment (long video)

```
India said the strike killed "significant" numbers; Pakistan says nothing happened. After seeing every claim side by side, what do you think? And which operation should we break down next?
```

---

## 6. The three Shorts

Upload one at a time, 48 hours apart, starting a day after the long video, in this order. For each: upload on desktop, **Related video** = the long Uri video, not made for kids, **altered or synthetic content: yes** (AI narration). Replace `[VIDEO LINK]` with the long video's link.
The music and effects are in each Short, so the credit line goes into every description.

### Short 1: the leopard (`Uri_Short_1_leopard_MIX.mp4`, day 1)
Title: `Why Indian commandos carried leopard urine across the LoC #shorts`
```
Uri surgical strike, 2016. Village dogs bark at strangers. According to Lt Gen Rajendra Nimbhorkar, the teams used leopard urine and droppings to keep them away. Only he tells this story.

Full 3D battle analysis: [VIDEO LINK]

Music: "Oppressive Gloom" Kevin MacLeod (incompetech.com), CC BY 4.0, http://creativecommons.org/licenses/by/4.0/
Sound effects: Freesound (CC0)

#shorts #urisurgicalstrike #indianarmy
```

### Short 2: the way back (`Uri_Short_2_the_way_back_MIX.mp4`, day 3)
Title: `The hardest part of the Uri surgical strike was getting home #shorts`
```
Uri surgical strike, 2016. The team leader known as Major Mike Tango later said the way back, under fire and racing the dawn, was harder than the attack itself.

Full 3D battle analysis: [VIDEO LINK]

Music: "Clash Defiant" Kevin MacLeod (incompetech.com), CC BY 4.0, http://creativecommons.org/licenses/by/4.0/
Sound effects: Freesound (CC0)

#shorts #urisurgicalstrike #indianarmy
```

### Short 3: the numbers (`Uri_Short_3_the_numbers_MIX.mp4`, day 5)
Title: `How many died in the Uri surgical strike? Nobody agrees #shorts`
```
Uri surgical strike, 2016. Every count of the dead is different, from 50 to none, depending on who you ask. All the sources are in the full video.

Full 3D battle analysis: [VIDEO LINK]

Music: "Oppressive Gloom" Kevin MacLeod (incompetech.com), CC BY 4.0, http://creativecommons.org/licenses/by/4.0/
Sound effects: Freesound (CC0)

#shorts #urisurgicalstrike #indianarmy
```
This one is the most likely to start comment fights: post it last and pin the comment below.

**Pinned comment (all three Shorts):** `Every claim in this Short is sourced. The full breakdown of the raid, minute by minute: [VIDEO LINK]`

---

## 7. Pre-publish checklist
- [ ] You watch the long video and the three Shorts once (I checked them with stills and a loudness meter only; I never played them)
- [ ] Titles chosen (A main, B and C in the test); thumbnails match
- [ ] Subtitles uploaded with timing and spot-checked
- [ ] Altered-content answer: yes (AI narration), on the video and every Short
- [ ] End screen over the last 20 s
- [ ] Private, then Public or Scheduled
- [ ] Shorts: related video set, `[VIDEO LINK]` filled in, 48 hours apart
- [ ] After 48 hours: log views, CTR and average view duration in `PROGRESS.md`, then re-score `Video_Roadmap.md`
