# Saraighat v2: the plan (read this first, every agent)

v2 rebuilds the **first half of the film, S01-S21** (all 21 beats have recorded narration in `audio/`) in the shot grammar of
a competitor channel whose Haldighati video gets far more views than ours (decided by the user, 2026-10-28). v1 stays
untouched in `../Battle of Saraighat/`. **Picture only for now**: no on-screen text, labels, music or sound effects yet.
The user's words on the look: "Use the competitor style, but make sure to maintain the character clarity/difference all
properly so that it doesn't look bad! Do what's necessary to make it look good." This video decides the channel's future.

## 1. What the competitor does (study `refs/competitor/` before building)
- `sheet_all_every5s.jpg`: one frame every 5 s of their whole video. `sheet_0-90.jpg`, `sheet_320-380.jpg`,
  `sheet_400-550.jpg`: frames every 3-5 s. `c_NNN.jpg`: full frames at second NNN.
- **One 3D world filmed from three heights.** About 25% ground-level scenes (c_003 camp, c_022 gorge ride, c_032 archers,
  c_330-c_362 elephant duel, c_410 drummer, c_500/c_510 Pratap), about 50% the same world from high above with armies in
  formation (c_120, c_205, c_250, c_465), about 20% parchment map with 3D tokens (c_600, c_640).
- **Simple surroundings, strong subjects.** Flat ground with a few soft colour patches, a few rock piles, tents, two
  faceted gorge walls, a plain gradient sky. Almost no scatter. All the detail goes into the people and what they do.
- **Big, readable, colour-coded figures doing one clear action:** elephants pushing tusk to tusk, a soldier aiming a
  musket, a horse rearing, riders charging. In close shots the hero fills a third of the frame or more.
- **Short shots with cuts:** a ground scene of 4-10 s, cut up to the high view to show where it fits, cut back down.
  The camera always drifts, pushes or tracks a little; it is never locked off.
- **Tilt-shift depth of field:** near ground and far distance blurred, so the world reads as a toy diorama and the eye
  goes to the subject.
- **Crowds by the hundred:** armies are dense blocks of small animated figures, so scale is visible at a glance.

## 2. v2 rules (these replace the v1 rules where they differ)
1. **Three shot types.** Every shot in the shot list below is one of:
   - **G (ground):** camera 1.5-8 m up, 18-35 mm lens. The hero or group fills at least a third of the frame height.
     One clear action, readable in a 640x360 thumbnail.
   - **H (high):** the same world from 40-120 m up, looking down 35-65 degrees, 35-50 mm lens. Formations, fleets,
     the shape of the ground. Strong tilt-shift depth of field.
   - **M (map):** the parchment map with 3D tokens, camera tilted 25-45 degrees and close to the tokens.
2. **Cuts are allowed inside a beat and between shots** (v2 decision; v1's continuous-camera rule does not apply).
   Cut on the sentence breaks found in the narration wav. Shots 4-10 s. One camera object per shot, switched with
   timeline markers bound to cameras (`marker.camera`). Inside a shot the camera moves slowly and smoothly.
3. **Simple surroundings.** A few big shapes per shot: hills as large faceted forms, tree *clumps* (5-15 trees each,
   not forests of thousands), a few rocks, the river, huts or tents where the story needs them. Ground in flat colours
   with soft patches. A plain gradient sky with at most a few soft clouds far away. Nothing in front of the subject.
4. **Character clarity (the user's top concern).** Every figure must read instantly at 640x360:
   - **Faction colours, never mixed:** Ahom = white cotton with red sash and red borders, white turban, red banners.
     Mughal = green coat, white turban, green banners. Rajput (fighting for the Mughals) = saffron and white, saffron
     turban, under green banners. Choose ground and background colours so each faction stands out against them.
   - **Named characters have one unique silhouette, identical in every shot** (same kit function everywhere):
     Lachit Borphukan (lean, thin moustache, white jacket, red sash, white turban with a red band, gold-handled hengdang
     sword; pale and wrapped in a shawl when sick), King Chakradhwaj Singha (white and gold silk, tall white turban,
     gold necklace, a red royal umbrella held over him), Raja Ram Singh (full black beard, saffron jama, jewelled turban
     with a plume, white horse), Lachit's uncle in S18 (older Ahom officer, grey moustache, plainer white), Ahom nobles
     (white with gold trim). Cast portraits for reference: `refs/cast/`.
   - **Readable faces and shapes:** large head (about 1.2-1.3x real), big turbans, eye dots, beards and moustaches,
     thick limbs, simple clean silhouettes. No tiny fussy parts.
5. **Everything moves.** Walking, marching, rowing in time, galloping with dust, digging, carrying, idling, banners
   waving. The key action of each shot must be obvious (sword raised, oars sweeping, a charge hitting a line).
6. **Light and colour:** keep the film's rich grade, `saraighat_look.apply(scene, mode)` called last (memory rule: never
   dull or faded; no world-volume haze in EEVEE). Soft warm sun, gentle shadows, light pale-blue haze in the distance.
   Depth of field on every camera: `look.dof(cam, target, fstop)` once the kit agent adds it, else set
   `cam.data.dof` directly (H shots f/0.8-1.4 at the subject distance for tilt-shift, G shots f/2-4).
7. **No text anywhere in the picture.** Keep the top 15% of each frame calm so title cards can be added in the edit later.
8. **Facts and sensitivities** (from `Saraighat_Shot_List.md`): Guru Tegh Bahadur is never shown as a figure (S15: a
   separate small camp of tents only). The uncle (S18): the sword rises, the camera turns away to the wall; no strike,
   no blood. Alaboi (S21): no gore; falling banners, dust, a slumped figure. The princess (S09): a closed palanquin only.
   No religious buildings as symbols for either side. Everything shown must match `Saraighat_Script.md` and `Sources.md`.
9. **Timing:** each beat lasts 0.8 s lead + its narration (`audio/Sxx.wav`) + 0.6 s tail, minimum 10 s, 24 fps. Find the
   sentence breaks from the wav's pauses (the v1 `*_film.py` scripts show the RMS-silence method; reuse it). Write
   `renders/timing_<set>.json` in the v1 format (fps, lead, clips with clip/beat/first/last/wav/seconds) so
   `encode_review.py` can lay the narration over the render later.
10. **Machine limits (one PC for everyone):** Intel Arc integrated GPU, 31 GB RAM shared with the user's apps, about 7 GB
    free on C:.
    - **Always launch Blender through `blender/bl.sh`** (same arguments as blender.exe, it adds `--factory-startup`).
      It lets at most 3 Blender processes run at once across all agents and waits for a free slot otherwise.
    - Stills for iteration: 960x540, 16 samples, at most 5 per round. Target under 4 s per 720p frame at 24 samples
      (simple surroundings make this possible).
    - Keep each `.blend` under 150 MB. Save stills as JPEG. Delete scratch renders you no longer need.
    - **Never play audio or video** (project rule). Read wavs with Python or ffprobe only.
    - **No video renders yet.** The user starts the 720p render after the build is finished and reviewed.

## 3. Shared code (in `blender/`)
- Copied from v1 and importable as-is: `saraighat_kit.py` (figures, boats, horses, rampart, fort, shelter, tents, palace,
  hall parts), `saraighat_look.py`, `assam_flora.py`, `assam_geo.py`, `map_world.py`, `make_map_texture.py`,
  `narrows_world.py`, `hook_world.py`, `garhgaon_world.py`, `court_world.py`, the v1 `*_film.py` scripts (as examples of
  timing, camera keys and retiming), `review_cli.py`, `encode_review.py`, `render_review.sh`, `textures/`.
- **Only the kit agent edits `saraighat_kit.py`, `saraighat_look.py` and `crowd.py`.** It upgrades them in place and keeps
  every existing function name and argument working, so scenes built today get the better figures automatically.
  Scene agents never copy figure code; if a scene needs a new character, pose, action or prop shared by other sets,
  ask for it in your report and use a stand-in meanwhile. Set-only props (a desk, a rock pile) go in your own world file.
- New v2 files are named `v2_<set>_world.py` and `v2_<set>_film.py`. Each film script rebuilds its scene headless, saves
  `v2_<set>.blend`, writes `renders/timing_v2_<set>.json`, and has a stills mode:
  `bash bl.sh -b -P v2_<set>_film.py -- stills F1,F2,... [res=960x540] [samples=16]` writing
  `renders/stills/<set>_fNNNN.jpg`.
- Review sheets go in `renders/compare/`: your still on the left, the closest competitor frame (for grammar) and the
  Flow still of the same beat (`refs/flow/`, for content, where one exists) on the right.

## 4. Sets and owners (one agent per row; never two agents on one file)
| Set | Owner | Beats | Files |
|---|---|---|---|
| Kit: characters, actions, crowds, depth of field | kit agent | all | `saraighat_kit.py`, `saraighat_look.py`, `crowd.py`, `kit_lineup.py` |
| River narrows (Itakhuli hill with Lachit's shelter, both fleets) | narrows agent | S01, S02, S05, S17 | `v2_narrows_world.py`, `v2_narrows_film.py` |
| Itakhuli fort and the earth walls | walls agent | S12, S16, S18, S19 | `v2_walls_world.py`, `v2_walls_film.py` |
| Garhgaon capital and the Ahom court | court agent | S08, S10, S11 | `v2_court_world.py`, `v2_court_film.py` |
| Ram Singh's camp and the Alaboi plain | camp agent | S13, S14, S20, S21 | `v2_camp_world.py`, `v2_camp_film.py`, `v2_plain_world.py`, `v2_plain_film.py` |
| Valley map | map agent | S03, S04, S06, S07, S09, S15 | `v2_map_film.py` (imports `map_world.py`; map texture unchanged) |

## 5. Shot list S01-S21
Durations: lead 0.8 s + narration + 0.6 s tail. Split each beat at its sentence breaks; the times below are rough.
Read each beat's full line in `audio/lines.txt` and time events to the words.

| Beat | Length | Shots |
|---|---|---|
| S01 | 19.1 s | **G** close on Lachit lying sick on a mat under a thatched shelter on the hilltop, pale, an attendant wiping his brow, a clay pot (0-6 s, "A commander lies sick... above a great river"). **G** over his shoulder past the shelter edge, down to the river far below (6-13 s, "his own war boats are turning and rowing away"). **H** the Ahom boats turning upstream, oars sweeping, then the Mughal fleet as a wall of big green-flagged boats with cannon smoke filling the downstream river (13-19 s, "Behind them comes the war fleet...") |
| S02 | 10.7 s | **G** six or seven small Ahom boats at the bank under the hill, rowers waiting, looking up the hill (0-5 s). **H** from high: that handful of boats against the huge fleet filling the river (5-10.7 s, "...against an empire?") |
| S03 | 23.0 s | **M** valley map, push toward Guwahati where hills pinch the river; red Lachit token on "Lachit"; green fleet token downstream on "Aurangzeb" |
| S04 | 17.8 s | **M** green horsemen blocks gather in the west (small 3D cavalry figures, many); on "took its capital" a green column sweeps up the valley to the palace token in the east |
| S05 | 21.7 s | **H** high over the narrows: hills press in on both banks, the river barely a kilometre wide. **G** low over the water, flying downstream between the hills ("The whole war will come down to this one stretch of water"). **H** wide, the light dims on "It starts with a defeat" |
| S06 | 26.8 s | **M** the whole valley, Ahom land washes red, Garhgaon palace token in the east; a closed chronicle book token (no text) on "Buranjis" |
| S07 | 21.3 s | **M** green spreads over the west; on "Mir Jumla" a long column of green troop figures and boats starts up the river; close on the column |
| S08 | 17.7 s | **H** green Mughal troops massed at the palace gate of Garhgaon. **G** the king under a red umbrella with guards leaving by the forest road. **G** rain: Mughal tents sag, soldiers huddle |
| S09 | 21.9 s | **M** a closed palanquin, four young hostages, chests and elephants travel west along the river; on "Guwahati" the red there turns green |
| S10 | 19.1 s | **G** the hall: King Chakradhwaj on his raised seat. **G** nobles kneeling, pleading (close, hands raised). **G** the king stands. **G** on "Meet Lachit" Lachit steps forward from the side, close, strong |
| S11 | 19.3 s | **G** Lachit kneels before the king. **G** the king hands him the gold-handled hengdang. **G** close on the sword in Lachit's hands |
| S12 | 17.5 s | **G** night: Ahom soldiers climb the hill with torches and ladders. **H** the Mughal-held fort on Itakhuli, torches converging. **G** dawn: a red banner rises over the fort. **H** turn west down the river ("the news reaches Aurangzeb... take it back") |
| S13 | 14.8 s | **G** tracking beside Raja Ram Singh on his white horse riding into camp. **H** the camp: rows of green tents, horse lines, Rajput horsemen in saffron |
| S14 | 21.6 s | **G** inside his tent at dusk: Ram Singh alone at a low desk, head down (no figure of Shivaji). **G** past him to the tent door: rain, forest, mist on the hills ("...to the rain and forests of Assam") |
| S15 | 21.1 s | **M** the army moves east along the river: horse, foot, archers, cannon, a fleet; a separate small camp of tents far behind at Dhubri, **no figure of the Guru** |
| S16 | 18.9 s | **H** the Guwahati hills from above, long earth walls being raised between them, many workers. **G** close: workers digging, carrying baskets of earth, setting bamboo stakes. **H** glide along the wall line |
| S17 | 20.3 s | **G** a big Mughal boat, rows of cannon, gun crews (close, low). **G** small fast Ahom boats, rowers sweeping in time (close). **H** across the river: both kinds on one stretch of water, the width visible ("barely one kilometre") |
| S18 | 14.8 s | **G** night, torchlight on an unfinished stretch of wall; Lachit faces his older uncle. **G** Lachit's sword rises; the camera turns away to the wall (no strike, no blood) |
| S19 | 17.8 s | **G** dawn: the wall finished, workers resting along it. **H** rise along the finished wall between the hills |
| S20 | 18.9 s | **H** the open Alaboi plain: a long Ahom infantry line in white and red under the king's banner. **G** Lachit arguing with the king's envoy, then turning away |
| S21 | 20.8 s | **H** saffron Rajput cavalry charges into the Ahom line, dust. **G** low and close: horsemen gallop through. **G** fallen red banners in the dust (no gore). **G** Lachit, head bowed |

## 6. Definition of done (per set)
- Every shot in the table has a key still that passes the checklist below, with a review sheet in `renders/compare/`.
- The film script builds the whole set headless without errors, the timing json is written, the `.blend` is saved.
- `PROGRESS.md` row updated (status, frames, files, known gaps).

**Checklist for every still:** Is the subject obvious in under a second? Can you tell Ahom, Mughal and Rajput apart at
640x360? Is each named character recognisable? Is the action clear? Are the surroundings simple, with nothing in front of
the subject? Is the colour rich (not faded) and is the depth of field doing its job? Does it look as good as or better
than the matching competitor frame?
