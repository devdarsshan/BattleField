# The Kargil War: Tiger Hill (1999): Shot List

One row per script beat (43 beats). Pipeline: **Flow reference stills (free) > user approval > Godot build to match > render > edit**, one clip at a time with sign-off (`CLAUDE.md` rule 1a). The Godot project starts from the **Uri project's modern kit** (`../4.Uri Surgical Strike/`, once built) on top of the Hydaspes/Saraighat kit. Build Uri first: almost every new part here (soldier figure, weapons, mountain terrain, bunkers, night and dawn light) is a Uri part re-dressed for snow and rock.

- **Estimated length: about 12:52** (final script, 2026-11-24) including the 18 s end screen (limit 10 to 13 minutes). Each beat is its narration at about 132 words a minute plus about 1.8 s, minimum 10 s. The real takes re-time everything.
- **Hook check:** S01 is on screen at 0:00 with the strongest image: a lone climber on a near-vertical snowy face at night, the rope below him, bunkers above. The odds (bunkers on top, weeks in place, attacks uphill in the open) and both questions land by about 1:10. **Title card (under 2 s) between S05 and S06.**
- **Cuts:** continuous camera within a set; clean cuts for changes of place or scale (mountain to map, Drass to Washington inset).
- **No text** in any still or render. Unit names, dates, quotes, ranks and map labels are added in the edit; tactical overlays are listed in the script header and are required.
- **Facts:** every picture matches the script and `Sources.md`. Never show a number the script does not give. Where accounts differ (who reached the top, wound counts, Tiger Hill dates), show the action and let the narration hedge.

## Look and colours
- Channel look: low-poly, flat-shaded, matte, rich ACES grade in `film.gd look()`; no faded looks.
- **India = blue**, **Pakistan = green** on the map and in overlays. On the ground, realistic uniforms (below).
- **High Himalaya in early summer:** bare grey-brown rock, scree, snowfields and cornices on the high ridges, no trees above the valley floor; Drass valley green along the river with the highway beside it. **Night** (S01-S04, S26-S29, S43): deep blue, snow catching faint light, artillery flashes lighting the peak in pulses. **Dawn** (S30): cold pink light on the summit. Day scenes clear and hard-lit, thin air, long views.

## Accuracy and safety notes for the stills
- **Indian infantry, 1999:** olive-green combat dress (not modern digital camouflage), steel or patka headgear, heavy packs, padded jackets on some, INSAS-type rifles; many without proper snow gear (S32). **Ghatak climbers:** light loads, ropes coiled over shoulders, no helmets lit.
- **Pakistani NLI defenders:** shalwar-kameez or khaki and grey, some in civilian layers (they posed as militants), in stone sangars with roofs of rock and timber; machine guns and rocket launchers.
- **Artillery:** towed field guns (Bofors type) firing from the valley at high angles; rocket launcher trucks rippling fire. Flashes and shell bursts on the peak, no bodies.
- **Air:** Mirage 2000 jets (delta wing) at height; the lost helicopter (S15) seen only far off with a smoke trail; no crash close-up.
- **No gore, no bodies.** S10 (Kalia's patrol): only footprints in snow leading up a ridge into cloud. S28-S29: muzzle flashes and men going down out of focus; Yadav's wounds shown by him slowing and clutching, no blood. S32: men huddled in snow, a wounded man covered with a jacket.
- **Living people are not shown as likenesses:** Yadav, Balwan Singh, Thakur, Bajwa, Ravindranath, Batra (deceased, but honoured; keep face soft and generic), Clinton and Sharif. Use generic figures with faces shadowed or turned away, plus name plates in the edit. Washington is a map inset, no people.
- No film stills or imitation of *Shershaah*, *LOC Kargil* or *Lakshya* scenes.

## Characters (Flow character refs first, then one kit figure each)
| Name | Look | First seen |
|---|---|---|
| Yogendra Singh Yadav | Very young, slight, olive combat dress, rope over shoulder; face shadowed or seen from behind and below | S01 |
| Ghatak climber (generic) | As above, varied builds | S01 |
| Indian infantryman, 1999 (generic) | Olive dress, pack, rifle; variants: Grenadier, Sikh (patka or turban under helmet), Rajputana Rifles | S16 |
| NLI defender (generic) | Khaki or grey, civilian layers, cap; in a sangar | S02 |
| Shepherds | Ladakhi herders with woollen caps and long coats, a flock of sheep and goats | S05, S09 |
| Officer with radio (generic) | Indian officer at night with a radio handset (Ravindranath beat, Batra beat), face away | S19, S20 |

## Sets (plan the batch before building; build the shared kit parts first)
| Set | What it is | Beats | New or reused |
|---|---|---|---|
| **A. Tiger Hill** | The massif above Drass: the summit with sangars, the north-eastern cliff (the climbing face), the western ridge, approach slopes; night, artillery-lit, dawn and day versions | S01-S04, S21-S34, S43 | **New** (main set; Uri terrain generator with snow and rock) |
| **B. Maps** | Parchment map of Kashmir and Ladakh, north up, the LoC line, Drass, Kargil, the Srinagar-Leh highway, Leh; India blue, Pakistan green; insets for Lahore (S12), and a world-map inset for Washington (S35-S36) | S06-S08, S10-S12, S14, S35-S36, S38-S41 | Kashmir map from Uri extended east to Ladakh; new world inset |
| **C. The valley and the highway** | Drass valley floor: river, the road, a convoy of army trucks, the town's flat roofs; peaks above; Indian gun lines firing (S25) | S03, S07, S13, S25 | New |
| **D. The shepherds' slope** | High summer pasture below the ridges: shepherds and flock looking up at distant figures on a ridge line | S05, S09 | New, small |
| **E. Tololing** | A rocky ridge near Drass at night: attack lines climbing, artillery bursts above; dawn on the top | S16-S19 | Re-dress of A (different ridge profile) |
| **F. Point 5140** | A rocky summit at first light: a few soldiers on top, an officer with a radio | S20 | Re-dress of A |
| **G. Point 4875** | A high ridge in day, smoke drifting; a memorial-quiet hold | S37 | Re-dress of A |

## New kit parts (on top of the Uri modern kit)
1. **High-altitude terrain:** snow and cornices, scree, sheer cliff faces, the Drass valley floor with a river and road (Uri terrain generator with a snow line and cliff tool).
2. **Climbing:** fixed-rope geometry and a climbing loop for the soldier figure (pull up, step, belay pose).
3. **1999 Indian uniform variant** (olive, steel helmets, padded jackets; Sikh patka variant) and the **NLI defender** variant.
4. **Artillery:** towed field gun with crew and recoil loop; rocket launcher truck; shell bursts and pulse lighting on the peak.
5. **Aircraft:** Mirage 2000 (delta), a distant helicopter with a smoke trail.
6. **Vehicles:** army trucks for the highway convoy.
7. **Animals:** sheep and goats (shepherds' flock).
8. **World-map inset** for Washington (no buildings, no people).

## Keyframe stills to approve first (Flow, free)
| Key | Used for | Image |
|---|---|---|
| K01 | S01, S43 | Hook: night, a lone young soldier on a near-vertical snowy rock face, fixing a rope; a line of climbers below on the rope; dark stone bunkers on the summit above |
| K02 | S02, S21 | From above at night: a snowy summit with stone-walled bunkers, defenders in khaki and grey looking down, the valley dark far below |
| K03 | S03, S07, S13 | Day: a deep valley with a river and a thin road, a convoy of army trucks; bare rocky peaks above with bunkers on the skyline |
| K04 | S05, S09 | Day: Ladakhi shepherds with a flock on a high pasture, pointing up at small figures on a distant ridge |
| K05 | S06, S08, S14, S38-S41 | Parchment map of Kashmir and Ladakh from above: small 3D peaks, a river and a road, a crooked drawn line, blue and green washes; no text |
| K06 | S10 | Footprints in snow leading up a ridge into low cloud; no people |
| K07 | S15 | Far off over the peaks: a delta-wing jet high up and a distant helicopter trailing smoke |
| K08 | S16-S18 | Night: a rocky ridge, a line of infantry climbing, artillery bursts lighting the crest |
| K09 | S19 | Dawn on the ridge top: a few soldiers among rocks, one officer with a radio handset, face turned away |
| K10 | S20 | First light on a rocky summit: soldiers on top, an officer with a radio raising a fist (face soft and generic) |
| K11 | S22-S23 | Day: soldiers dug in among rocks below a huge snowy peak, looking up; tents and sangars of their own |
| K12 | S24 | From above, Tiger Hill massif in clear light: summit bunkers, the western ridge, the steep north-eastern cliff; room for three arrows |
| K13 | S25 | Dusk: towed field guns in the valley firing at high angle, rocket trucks rippling fire; the peak above lit with bursts |
| K14 | S26-S27 | Night: the Ghatak platoon climbing a sheer snowy face on fixed ropes, bursts flashing on the summit far above |
| K15 | S28-S29 | Near the top at night: muzzle flashes from a bunker slit, a young soldier crawling forward over snow toward it (no blood) |
| K16 | S30 | Dawn: a few soldiers among broken sangars on the summit, pink light on the snow |
| K17 | S31-S32 | Day: a ridge in snow, men without proper cold gear huddled behind rocks, firing; a wounded man covered with a jacket |
| K18 | S33-S34 | Quiet: a stretcher with a covered body carried down a snowy track by Indian soldiers under a white flag (no face) |
| K19 | S35-S36 | World-map inset: an arc from South Asia to North America, a small 3D globe feel; no text, no buildings |
| K20 | S37 | Day: a high ridge with drifting smoke, empty of people, a single rifle and helmet resting on a rock |
| T1 | thumbnail | Tiger Hill massif from above in snow and rock, the highway a thin line in the valley; green-lit bunkers on top; space for blue arrows from west, east and up the north-east cliff; calm band across the top for the title |

## Beat table

| Beat | Starts | Length | Set | Join | Picture (time events to the words) | Camera | Ref |
|---|---|---|---|---|---|---|---|
| S01 | 0:00 | 18 s | A, night | open | **0:00:** the lone climber on the face, fixing a rope; on 'the men below him' tilt down the rope to the climbers | close on the climber, tilt down | K01 |
| S02 | 0:17 | 16 s | A, night | continuous | Rise past him up the face to the summit sangars and the defenders looking down | crane up the face to the top | K02 |
| S03 | 0:34 | 16 s | A > C | continuous | From the summit, look down into the valley: the river, the road, a truck convoy's lights | push over the edge, tilt down | K03 |
| S04 | 0:49 | 22 s | A, night | continuous | Back on the climber, small on the huge face; hold for both questions | slow pull back to show the scale | K01 |
| S05 | 1:11 | 15 s | D, day | cut | Spring day: shepherds and flock on a high pasture, one pointing up | low by the flock, tilt up to the ridge | K04 |
| (title) | 1:26 | under 2 s | - | cut | Title card | - | - |
| S06 | 1:27 | 19 s | B | cut | Map: India blue, Pakistan green, the LoC draws itself; on 'Drass and Kargil' two small 3D towns | top-down push in | K05 |
| S07 | 1:45 | 15 s | C, day | dissolve | The highway in the valley: trucks rolling east toward Ladakh | track with the convoy | K03 |
| S08 | 2:00 | 19 s | B | cut | Map: snow-capped 3D peaks rise; on 'Pakistani troops move' small green markers creep across the line onto the heights | top-down glide along the line | K05 |
| S09 | 2:19 | 16 s | D, day | cut | Shepherds point; tiny armed figures on the far ridge; on 'passes a thousand' more and more figures appear | push in past the shepherds to the ridge | K04 |
| S10 | 2:35 | 20 s | A, day | cut | Footprints in snow up a ridge into cloud (Kalia's patrol, no figures); then on 'more than a hundred posts' cut to the map lit with green markers | slow push up the tracks, cut to map | K06, K05 |
| S11 | 2:55 | 16 s | A, day | cut | A sangar from outside: defenders in civilian layers over uniforms (green tint in the grade); quote cards in the edit | slow orbit | K02 |
| S12 | 3:12 | 15 s | B, inset | cut | Map inset: a bus route line to Lahore, then a faint ring pulse in each country for the nuclear tests | top-down | K05 |
| S13 | 3:27 | 18 s | C > A | cut | From the valley, look up a long slope to bunkers on the skyline; tiny figures start the climb | ground level looking up, slow tilt | K03 |
| S14 | 3:45 | 17 s | B | cut | Map: the LoC glows; blue arrows stop dead at it ('DO NOT CROSS' overlay) | top-down | K05 |
| S15 | 4:02 | 18 s | A, day | cut | High over the peaks: a delta jet, then a far helicopter trailing smoke (no crash close-up) | wide, slow pan | K07 |
| S16 | 4:20 | 15 s | E, night | cut | Tololing at night: lines of infantry climbing, bursts on the crest | low behind the climbers | K08 |
| S17 | 4:35 | 15 s | E, night | continuous | A company close under the crest; firing from above; the line stops and goes to ground | rise above the company | K08 |
| S18 | 4:49 | 17 s | E, night | continuous | Heavy artillery bursts on the crest; a fresh battalion moves up; on 'killed leading' a figure falls out of focus | track with the advance | K08 |
| S19 | 5:06 | 19 s | E, dawn | continuous | Dawn on the top: an officer with a radio, face away; on 'again and again' rise and look west along the ridges | push in, then rise west | K09 |
| S20 | 5:25 | 17 s | F, first light | dissolve | Point 5140 at first light: soldiers on top, an officer with a radio raising a fist | slow orbit | K10 |
| S21 | 5:42 | 18 s | A, day | cut | Tiger Hill in full: the massif over Drass; on 'direct artillery' bursts in the valley far below | wide aerial drift around the peak | K12 |
| S22 | 6:00 | 17 s | A, day | continuous | 8 Sikh dug in among rocks below the peak, looking up | descend to the Sikh positions | K11 |
| S23 | 6:18 | 20 s | A, day | continuous | Fresh troops (18 Grenadiers) arriving up the track; on 'several directions' rise to show the massif | track the arrivals, then rise | K11 |
| S24 | 6:38 | 17 s | A, day | continuous | Top-down over the massif: three approach lines (arrows in the edit), the north-eastern cliff last | top-down, rotate to the cliff | K12 |
| S25 | 6:55 | 21 s | C > A, dusk | cut | Jets streak over; then the valley guns fire at 'quarter past five'; the peak lights up with bursts | from behind the guns, tilt up to the peak | K13 |
| S26 | 7:16 | 16 s | A, night | cut | The Ghatak platoon at the cliff foot, ropes; on 'fixed ropes' they start up, bursts flashing far above | low at the cliff foot, tilt up | K14 |
| S27 | 7:33 | 17 s | A, night | continuous | Yadav leading, fixing a rope; men following on it | climb alongside, close | K14 |
| S28 | 7:49 | 15 s | A, night | continuous | Near the top: a flare or burst reveals them; muzzle flashes from the bunker; men go down out of focus | whip up to the bunker, then back | K15 |
| S29 | 8:04 | 19 s | A, night | continuous | Yadav crawling over snow to the bunker slit; a grenade flash inside; the firing stops; he moves toward the next | low, behind him | K15 |
| S30 | 8:24 | 14 s | A, dawn | continuous | Dawn on the summit: a few soldiers among broken sangars | rise into the dawn light | K16 |
| S31 | 8:38 | 18 s | A, day | cut | The western ridge: green figures coming up; 8 Sikh climbing to hold it | high angle along the ridge | K17 |
| S32 | 8:56 | 15 s | A, day | continuous | Men huddled behind rocks in snow, firing; a wounded man covered with a jacket | low among the defenders | K17 |
| S33 | 9:10 | 17 s | A, day | continuous | Across the ridge: a Pakistani counter-attack line among rocks (name plate for Karnal Sher Khan in the edit, no face) | slow push across the ridge | K17 |
| S34 | 9:27 | 20 s | A, day | continuous | A covered stretcher carried down a snowy track under a white flag; on 'the top and its ridges' rise over the whole massif | follow the stretcher, then rise high | K18, K12 |
| S35 | 9:47 | 15 s | B, world inset | cut | World map: an arc from South Asia to Washington; '4 JULY' in the edit | top-down, follow the arc | K19 |
| S36 | 10:02 | 20 s | B | continuous | Back to Kashmir: green markers withdraw back over the line on 'back behind the line' | top-down | K05 |
| S37 | 10:22 | 17 s | G, day | cut | Point 4875: drifting smoke, a rifle and helmet resting on a rock; quiet | slow push in | K20 |
| S38 | 10:38 | 12 s | B | cut | Map: the last green markers vanish; the line steady | top-down, slow pull back | K05 |
| S39 | 10:51 | 20 s | B | continuous | Casualty cards appear over the map, each with its source (edit) | top-down, still | K05 |
| S40 | 11:10 | 19 s | B | continuous | Map callouts for the causes: guns, night climbs, several directions (edit) over the Tiger Hill and Tololing markers | top-down, push between the two | K05 |
| S41 | 11:29 | 20 s | B | continuous | The LoC glows (Delhi's rule); pressure arrows from outside the map toward Pakistan; then the winter overlay for the missed intrusion | top-down, pull back | K05 |
| S42 | 11:48 | 22 s | A, dawn | cut | The summit at dawn, empty and quiet; the ropes still hanging on the cliff | slow drift along the cliff edge | K16 |
| S43 | 12:11 | 14 s | A, night to dawn | cut | Echo of the hook: the lone climber on the face; light grows on the summit; hold into the end screen | slow rise from the climber to the top | K01 |
| End | 12:24 | 18 s | (last set) | continuous | Silent hold and slow fade under the YouTube end screen | continue the last move | - |

## Shorts (re-rendered vertical at 1080x1920 from their own staging tables in `Shorts_Plan.md`; not cut from these 16:9 beats)
1. **"The medal for a man who was still alive"** (S42 with S28-S29 behind it).
2. **"An Indian brigadier's note for a Pakistani captain"** (S33-S34).
3. **"Sir, I'm on Tololing Top"** (S18-S19).

## Order of work
1. Finish Uri first; its modern kit is the base for this film. The Flow stills (step 2) do not depend on it and start first (2026-11-24).
2. Characters and the 20 keyframe stills plus the thumbnail still in Flow (free); the user approves them one clip at a time.
3. Build the new kit parts (high-altitude terrain and climbing first), then set A (most beats), B, C, then the small sets.
4. Voice: `audio/lines.txt` written from the final script and queued 2026-11-24 (S01-S22 recorded that day; the daily job does the rest). Re-time the beat table from the real takes (`tools/make_beats.py`) when the Godot project starts.
