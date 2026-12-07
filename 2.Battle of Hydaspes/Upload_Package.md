# Battle of the Hydaspes: YouTube upload package

Ready to paste into YouTube Studio. Facts match `Sources.md` and the script. Made 2026-11-18 from the 1080p final.

## Files to upload
| What | File |
|---|---|
| Video (12:19, 1920x1080, 24 fps, -14 LUFS) | `final/Hydaspes_1080p_FINAL.mp4` |
| English subtitles, timed to the final cut | `final/Hydaspes_EN.srt` |
| Thumbnails (1280x720, battlefield from above, made in Flow, channel logo over Flow's corner mark) | `final/thumbnail_A.jpg`, `_B.jpg`, `_C.jpg` (one per test title); `final/thumbnail_clean.jpg` (no text) |

Rebuild: `python edit/make_package.py` (subtitles and chapters, timed from the real clips) and `python edit/make_thumbnail.py`.

---

## 1. Titles and thumbnails for Test & compare (the user's choice, 2026-11-18)

Each thumbnail repeats or complements its title, with few words on screen.

| Test | Title | Characters | Thumbnail | Words on the thumbnail |
|---|---|---|---|---|
| A | `Battle of the Hydaspes: How Porus Lost the Battle but Kept His Kingdom` | 70 | `thumbnail_A.jpg` | LOST THE BATTLE / KEPT HIS KINGDOM |
| B | `He Lost to Alexander the Great… Yet Won His Respect!` | 52 | `thumbnail_B.jpg` | ALEXANDER vs PORUS, 326 BC |
| C | `He Lost to Alexander the Great… But His Story Didn't End There` | 62 | `thumbnail_C.jpg` | WHAT HAPPENED NEXT? HYDASPES 326 BC |

All three also carry two small army labels (PORUS, ALEXANDER) and one red arrow for the elephant charge.

Notes:
- B and C don't name the battle in the title, so they lean on the thumbnail and the description for search.
- If Studio's Test & compare only lets you test thumbnails, upload with title A and test the three thumbnails.

---

## 2. Description

YouTube shows the first two lines before "Show more", so they carry the hook.

```
Alexander the Great won the Battle of the Hydaspes in 326 BC. So why did King Porus keep his crown, and why did Alexander's march into India end a few weeks later?

A 3D battle analysis of Alexander vs Porus: the flooded Jhelum, the night crossing in a storm, the wall of war elephants, the meeting of the two kings, and the river Alexander never crossed. We use the ancient writers (Arrian, Plutarch, Diodorus, Curtius) and say where they disagree.

CHAPTERS
0:00 Who really won?
1:17 Two kings
2:48 The bluff
3:57 The storm crossing
5:20 The wall of elephants
6:20 The elephants charge
7:09 The king who stayed
7:57 "Treat me like a king"
9:13 The river he never crossed
10:31 Myths that don't hold up
11:08 The verdict

WHERE THE SOURCES DISAGREE
- How many elephants Porus had: from 85 to 200, depending on the writer.
- The size of the Indian army: Arrian gives 30,000 infantry; other writers give 20,000 to 50,000.
- How many died: Arrian gives about 300 Macedonians, Diodorus about 1,000. Many historians think Arrian's number is far too low.
- Attalus, Alexander's double left in the camp, is in Curtius only.
- "As a king treats a king" is in no ancient source. Porus's words in Arrian are "Treat me, Alexander, like a king."
- The name "Purushottam" comes from no ancient source; "Porus" probably comes from Paurava.
- Every account we have was written by Greeks and Romans, 300 to 450 years later. No Indian record from the time mentions the battle.

SOURCES
Ancient
- Arrian, Anabasis of Alexander, Book 5 (c. 130-150 CE): https://en.wikisource.org/wiki/The_Anabasis_of_Alexander/Book_V
- Plutarch, Life of Alexander 60-62 (c. 100 CE): https://www.perseus.tufts.edu/hopper/text?doc=Plut.+Alex.+60
- Diodorus Siculus, Library of History 17.87-95 (c. 30 BCE): https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Diodorus_Siculus/17E*.html
- Quintus Curtius Rufus, History of Alexander 8.13-14, 9.2-3 (1st century CE): https://www.thelatinlibrary.com/curtius/curtius8.shtml
Modern
- S. Sairam, The Battle of the Hydaspes: Alexander's last battle (University of Leeds, 2022): https://etheses.whiterose.ac.uk/32067/
- Jona Lendering, Livius.org, Hydaspes (326 BCE): https://www.livius.org/articles/battle/hydaspes/
- Wikipedia, Battle of the Hydaspes: https://en.wikipedia.org/wiki/Battle_of_the_Hydaspes

MUSIC (Kevin MacLeod, incompetech.com, licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/)
"Heroic Age", "Eternal Hope", "Asian Drums", "Oppressive Gloom", "Clash Defiant", "Hitman"

SOUND EFFECTS (Freesound, CC0): craigsmith, D.jones, Danjocross, ivolipa, _lynks, CVLTIV8R, Shark_Anthony, LukaCafuka, florianreichelt, peridactyloptrix

Narration: AI voice. Animation: low-poly 3D, made in Godot.

ABOUT THE CHANNEL
BattleField breaks down famous battles of Indian history in 3D, with the sources on screen. If you spot an error, tell us in the comments and we'll look into it.

#BattleOfHydaspes #AlexanderTheGreat #IndianHistory
```

Notes:
- The chapter times come from the real clip lengths (`edit/chapters.txt`). They start at 0:00, there are 11, and each is longer than 10 seconds.
- Only the first three hashtags show above the title.
- The music credit line is the format incompetech asks for. All six tracks are in the mix (`tools/sound_mix.py`).
- The description is about 2,900 characters, well under the 5,000 limit.

---

## 3. Tags (under 500 characters)

```
battle of hydaspes, hydaspes 326 bc, alexander vs porus, alexander the great, king porus, porus, alexander in india, jhelum, battle of the jhelum, war elephants, macedonian phalanx, indian history, ancient india, military history, battle analysis, 3d battle analysis, history documentary, animated history, arrian, hyphasis mutiny
```

---

## 4. Studio settings

| Setting | Value |
|---|---|
| Visibility | **Private** first. Check the subtitles and chapters once, then set it to Public or Scheduled |
| Audience | Not made for kids |
| Category | Education |
| Language, and caption language | English |
| Subtitles | Subtitles > Upload file > **With timing** > `final/Hydaspes_EN.srt`. Then skim the names (Hydaspes, Taxiles, Coenus, Meroes, Hyphasis) |
| Altered or synthetic content | **Yes**: the narration is an AI voice (Gemini TTS). Check Studio's current wording when you answer |
| Playlist | "Battles of India" (add Colachel too) |
| Thumbnail | `thumbnail_A.jpg` as the main one; in Test & compare add `_B` and `_C` (with titles B and C if Studio offers title testing) |
| End screen | The video has no silent tail, so the end screen sits over the last 20 s (S41, from about 11:59). Add Subscribe and "Best for viewer" (or the Colachel video). Keep the elements in the upper half: the picture is calm sky and river there |
| Comments | On |

---

## 5. Pinned comment

```
Who do you think really won: Alexander on the field, or Porus in what came after? And which battle should we break down next?
```

---

## 6. Pre-publish checklist
- [ ] You watch the final once (I checked it with stills and a loudness meter only; I never played it)
- [ ] Title A set (B and C go into the test)
- [ ] Subtitles uploaded with timing and spot-checked
- [ ] Thumbnails A, B, C set in Test & compare, paired with titles A, B, C
- [ ] Altered-content answer: yes (AI narration)
- [ ] End screen over the last 20 s
- [ ] Visibility changed from Private to Public (or scheduled)
- [ ] After 48 hours: log views, CTR and average view duration in `PROGRESS.md`, then re-score `Video_Roadmap.md`
