# The Uri Surgical Strike (2016): Shot List

One row per script beat (43 beats). Pipeline: **Flow reference stills (free) > user approval > Godot build to match > render > edit**, one clip at a time with sign-off (`CLAUDE.md` rule 1a; `../_channel-context/Production_Playbook.md`). The Godot project starts from the Saraighat v4 / Hydaspes kit (`../3.Battle of Saraighat v4/godot/`), plus the new modern kit below.

- **Estimated length: 12:34** including the 18 s end screen (limit 10 to 13 minutes). Each beat is its narration at about 132 words a minute plus about 1.8 s, minimum 10 s. The real Algieba takes re-time everything.
- **Hook check:** S01 is on screen at 0:00 with the strongest image: commandos in single file crossing a dark mountain slope, a Pakistani post's glow on the ridge ahead. The odds (19 men, two camps beside army posts, no helicopters, back before first light) and both questions land by about 1:05. Put a stakes overlay up by 0:30 ("URI: 19 SOLDIERS KILLED", "BACK BEFORE DAWN"). **Title card (under 2 s) between S04 and S05.**
- **Cuts:** continuous camera within a set; a clean cut when the place or scale changes (mountain to map, Kashmir to Delhi), as decided 2026-10-15.
- **No text** in any still or render. Names, dates, quotes, source names, unit names and map labels are added in the edit. Tactical overlays (labels, arrows, route lines, clocks) are listed in the script header and are required.
- **Facts:** every picture matches the script and `Sources.md`. Never show a number the script does not give. Where the sources disagree (kill counts, men, launch pads, depth), show the action plainly and let the narration carry the hedge. **Show only as many camps as Tango's account gives for his team (two)** in close shots; wide map shots use generic markers with no count implied.

## Look and colours
- Same channel look: low-poly, flat-shaded, matte, rich ACES grade (one grade per film in `film.gd look()`, as in Hydaspes); no faded looks.
- **India = blue** on the map and in overlays. **Pakistan = green** on the map. Militants = rust red markers. On the ground, uniforms keep realistic colours (below); the side colours live on the map and in the edit.
- **Night** (S01-S04, S22-S28, S43 start): deep blue-black, cool rim light, warm points from post lamps and fires; enough light that the figures always read. **Dawn** (S28-S29, S43 end): a pale band in the east over the ridges. **Uri camp at 5:30 a.m.** (S08-S10): blue pre-dawn turning orange with fire. Kashmir in late September: green and brown slopes, dark conifer forest, grey rock; snow only on the far peaks.

## Accuracy and safety notes for the stills (Flow tends to get these wrong)
- **Para SF commandos:** modern combat dress in a disruptive pattern simplified to two or three flat olive and brown tones, helmet or bandana, chest rig, small backpack, rifle. A few carry the **Carl Gustaf**: a thick tube on the shoulder, longer than an arm. **Faces painted or shadowed. Major Mike Tango is anonymous: never give him a clear face**, and give him no badge or name.
- **The raid is on foot.** No helicopters anywhere in S01-S29 (the script says so). No parachutes.
- **Militants at the launch pads:** civilian clothes (long tunics, jackets, caps), packs, rifles. Show them as small figures by shelters; no faces in close-up.
- **Launch pads:** a few rough shelters of stone, timber and tarpaulin among trees, close to a Pakistani army post. Not a large base.
- **Pakistani army posts:** stone-walled bunkers (sangars) with a low roof, on a ridge; khaki-uniformed sentries.
- **Uri camp:** a brigade headquarters below steep hills by the Jhelum: low barracks with tin roofs, rows of temporary canvas tents, sentry posts, tall uncut grass along the perimeter. Indian soldiers in olive.
- **No gore, no bodies.** Uri: tents burning and smoke, figures running, no casualties shown; the nineteen are honoured by an empty, quiet morning (S10-S11). The strike: flashes, smoke and burning shelters seen from a distance; no one is shown being hit. Keep within YouTube's guidance for non-graphic educational conflict coverage.
- **Living people are not shown as likenesses.** DGMO Ranbir Singh appears only from behind or far off at a table (S30-S31). Hooda, Nimbhorkar, Nawaz Sharif and politicians appear only as name plates or quote cards in the edit, over the set or the map. No film stills or frames from the 2018 video.

## Characters (Flow character refs first, then one kit figure each)
| Name | Look | First seen |
|---|---|---|
| Major Mike Tango | Para SF team leader; same kit as his men, slightly forward, hand signals; face always painted or in shadow | S02 |
| Para SF commando (generic) | See accuracy notes; variants: rifleman, Carl Gustaf gunner, radio man | S01 |
| Militant (generic) | Long tunic, jacket, cap, pack, rifle | S16 |
| Pakistani sentry (generic) | Khaki uniform, helmet, at a sangar | S02 (distant), S26 |
| Uri soldier (generic) | Olive uniform; some asleep in tents, cooks by a field kitchen | S08 |
| DGMO (anonymous) | Indian general in uniform seen from behind at a table with microphones | S30 |
| Foreign reporters | A group with cameras and notebooks, escorted by Pakistani soldiers | S34 |
| Village dog, leopard | Low-poly animals | S20-S21 |

## Sets (plan the batch before building; build the shared kit parts first)
| Set | What it is | Beats | New or reused |
|---|---|---|---|
| **A. The line at night** | A slice of steep forested mountains: the Indian side, a stream gully used as the route, the crossing area, two launch-pad sites about 500 m apart, Pakistani sangars on the ridge above them, open ground on the way back. Night, strike and dawn versions | S01-S04, S22-S29, S43 | **New** (main set) |
| **B. Maps** | Parchment map of Kashmir, north up, with the Line of Control as a drawn line (no text), the Jhelum, Uri, Kupwara, Poonch, Nowshera markers; India blue, Pakistan green. Insets: Manipur and Myanmar (S14), Pathankot (S12), Pulwama and Balakot (S41) | S06-S07, S12, S14-S15, S18, S35-S36, S41-S42 | **New map texture and geo data**; reuse the map pipeline |
| **C. Uri camp** | Brigade HQ by the Jhelum below steep hills: barracks, temporary tents, sentry posts, tall grass. Pre-dawn, fire, and quiet morning-after versions | S05, S08-S11 | New |
| **D. The launch pad** | Part of A in close-up at dusk: shelters, militants waiting with packs, a sangar close above | S16, S24-S25 | Part of A |
| **E. The village** | A few Kashmiri stone-and-timber houses with sloped tin roofs on a slope near the line, dogs; a leopard on a hillside at night | S20-S21 | New, small |
| **F. The kit table** | Gear laid out on a groundsheet in a tent: rifles, grenades, a Carl Gustaf, packs, by lamplight | S17, S19 | New, small |
| **G. Delhi press room** | A plain room: a table with microphones, an Indian flag behind, chairs of reporters; the general from behind | S30-S31 | New, small |
| **H. The line by day** | Set A in daylight from the Pakistani side: reporters walking with an escort; later the whole slice quiet | S34, S40, S42 | Day version of A |
| **I. Planning table** | The Kashmir map lying on a table under a lamp, markers and pencils (no papers with writing) | S13, S15 | Wraps set B |

## New kit parts (build once, before any scene)
1. **Modern soldier figure** (the most important asset): combat dress, helmet or bandana, chest rig, pack, rifle; poses and loops for walking in single file, crouching, aiming, firing (muzzle flash), throwing a grenade, running in pairs, climbing. Variants: Para SF, Uri soldier (no rig), Pakistani sentry (khaki).
2. **Weapons and effects:** rifle, Carl Gustaf (shoulder tube with back-blast), grenade flash, rocket streak, tracers, smoke, burning shelter, artillery flashes on a far ridge (S22).
3. **Militant figure:** tunic, jacket, cap, pack, rifle; waiting and sitting poses.
4. **Mountain terrain generator:** steep ridges and gullies (adapt `river.gd`'s height field), conifer forest (new tree type in `flora.gd`), rocks, grass; far snowy peaks.
5. **Structures:** sangar bunker; launch-pad shelter (stone, timber, tarpaulin); army barracks with tin roof; modern canvas army tent; sentry post; Kashmiri village house.
6. **Night and dawn lighting presets** in `film.gd look()`.
7. **Animals:** dog, leopard (`beasts.gd`).
8. **Kashmir map texture:** new geo data for the LoC, the Jhelum and the main ridges, painted as parchment (as Hydaspes did for Punjab).

## Keyframe stills to approve first (Flow, free)
| Key | Used for | Image |
|---|---|---|
| K01 | S01, S03, S22 | Hook: night, steep forested mountain slope; a column of modern commandos in single file climbing, faces painted; a faint lamp glow from a stone bunker on the ridge ahead |
| K02 | S02, S24 | From above at night: two clusters of rough shelters among trees, a few hundred metres apart, each with a stone bunker on the ridge just above; a small team approaching from below |
| K03 | S04, S43 | Night: commandos crouched in a gully looking up at the ridge; a pale band of dawn just showing behind distant peaks |
| K04 | S05, S08 | Pre-dawn: an army camp in a narrow valley by a river below steep hills; low barracks with tin roofs and rows of canvas tents; tall grass at the fence |
| K05 | S09 | The same camp at first light: several tents on fire, smoke rising, soldiers running (no casualties shown) |
| K06 | S10-S11 | Quiet morning after: blackened tent frames in thin smoke, the valley still, soldiers standing at a distance |
| K07 | S06-S07, S18, S42 | Parchment map of Kashmir from above: mountains as small 3D peaks, a river, a crooked drawn line across it, the land on one side washed blue and the other green; no text |
| K08 | S14 | Parchment map inset of north-east India and Myanmar: a small convoy in a jungle valley, a blue arrow crossing a border line |
| K09 | S13, S15 | A map of Kashmir on a planning table under a lamp, small markers and pencils, no writing |
| K10 | S16 | Dusk: a launch pad among pines, rough shelters, men in tunics and caps with packs and rifles waiting, a stone bunker just above |
| K11 | S17, S19 | Lamplit tent: rifles, grenades, a thick shoulder-fired rocket tube and packs laid out on a groundsheet; hands checking gear |
| K12 | S20 | Night: a small Kashmiri village of stone-and-timber houses with sloped tin roofs on a hillside, a dog lifting its head; shadowy figures passing on the path beyond |
| K13 | S21 | Night: a leopard on a rocky hillside, village dogs keeping their distance below |
| K14 | S22 | Night: far ridges lit by distant artillery flashes; in the foreground commandos moving out down a gully |
| K15 | S23 | Steep dark slope: commandos climbing between rocks and pines; one kneeling, helped by another (no blood) |
| K16 | S25 | From a distance: flashes and smoke among the shelters, a rocket streak, shelters starting to burn; the bunker above lighting up |
| K17 | S26-S27 | Commandos moving fast downhill on a different path, tracer lines overhead from the ridge bunker |
| K18 | S28 | Open slope at the first grey of dawn: two commandos sprinting across while others crouch at the treeline |
| K19 | S29 | Dawn: the team back on the Indian side among trees, counting heads, the far ridge behind them |
| K20 | S30-S31 | A plain press room: a general in uniform seen from behind at a table with microphones, an Indian flag, reporters' chairs |
| K21 | S34 | Day: a group of reporters with cameras walking a mountain path behind khaki-uniformed escorts, a quiet slope with trees |
| K22 | S40, S42 | Day: the same mountain slice calm in clear light, the far ridge with its bunker, no people |
| T1 | thumbnail | From above, a slice of mountain at night: a dashed line across it (drawn in the edit, keep a clear band), blue-lit commando teams with space for arrows crossing toward red-lit shelters beside green-lit bunkers, a dawn glow on one edge. Readable small; calm band across the top for the title |

## Beat table

| Beat | Starts | Length | Set | Join | Picture (time events to the words) | Camera | Ref |
|---|---|---|---|---|---|---|---|
| S01 | 0:00 | 16 s | A, night | open | **0:00:** the column of commandos climbing in single file on the dark slope; on 'into land held by Pakistan' the camera rises to show the ridge and a bunker's glow ahead | low behind the column, then rise | K01 |
| S02 | 0:15 | 17 s | A, night | continuous | Find Tango near the front, hand raised to halt (face in shadow); on 'two militant camps' tilt up and over to the two shelter clusters with the bunkers above | push in on Tango, then crane over the ridge | K02 |
| S03 | 0:32 | 15 s | A, night | continuous | Empty dark sky (no helicopter); down to the ground between rocks; on 'before first light' look east to the far peaks | tilt up to the sky, then down and east | K01 |
| S04 | 0:48 | 18 s | A, night | continuous | Commandos crouched in the gully looking up at the ridge; a pale hint of dawn far east. Hold for the two questions | slow push in on the crouched team | K03 |
| (title) | 1:05 | under 2 s | - | cut | Title card | - | - |
| S05 | 1:05 | 19 s | C, pre-dawn | cut | Uri camp from high: barracks, rows of tents by the river under the hills. On 'a camp full of tents' descend toward the tents | high drift, then descend | K04 |
| S06 | 1:24 | 19 s | B | cut | Kashmir map: on 'a crooked line' the Line of Control draws itself across | top-down, slow push | K07 |
| S07 | 1:43 | 16 s | B | continuous | India washes blue, Pakistan green; on 'Uri' push in to a small 3D camp on the Jhelum beside the line | top-down push in | K07 |
| S08 | 1:59 | 16 s | C, pre-dawn | dissolve | The camp at ground level: one unit's trucks unloading, soldiers in tents; tall grass at the fence | low glide along the tent rows | K04 |
| S09 | 2:15 | 17 s | C | continuous | Shapes in the grass; flashes; on 'tents catch fire' the tents blaze, soldiers run (no casualties) | low, then rise above the fire | K05 |
| S10 | 2:32 | 18 s | C, morning | continuous | Smoke over the valley as the light grows; on 'nineteen' the camera settles on the blackened, empty tent frames | slow pull back and up | K06 |
| S11 | 2:50 | 16 s | C, morning | continuous | The still valley; soldiers stand at a distance with heads bowed; on 'based in Pakistan' look west over the hills toward the line | slow pan west | K06 |
| S12 | 3:06 | 19 s | B | cut | Map: on 'Pathankot' a pin far south of Kashmir pulses; back to the line on 'our own choosing' | top-down, glide south and back | K07 |
| S13 | 3:25 | 20 s | I | dissolve | Planning table: the map under a lamp; flashes along the line on 'shelling', a larger glow on 'air strike' (overlays) | high angle over the table, slow orbit | K09 |
| S14 | 3:45 | 19 s | B, inset | cut | North-east map: a convoy in a jungle valley; on 'Five days later' a blue arrow crosses into Myanmar | top-down, push in | K08 |
| S15 | 4:03 | 16 s | I | cut | Planning table again; on 'launch pads' small red markers appear just across the line | push in on the markers | K09 |
| S16 | 4:19 | 18 s | D, dusk | dissolve | Down into a launch pad at dusk: shelters, militants waiting with packs, the bunker above | descend from the map into the set | K10 |
| S17 | 4:37 | 17 s | F | cut | Lamplit tent: commandos gearing up; on '4 Para and 9 Para' (labels in the edit) two groups | slow glide across the gear | K11 |
| S18 | 4:54 | 19 s | B | cut | Map: blue arrows at Kupwara (north) and Poonch (south); on 'at the same moment' markers along the line flash together | top-down, pull back to show both | K07 |
| S19 | 5:13 | 16 s | F | cut | Close on the kit: rifles, grenades, the Carl Gustaf lifted onto a shoulder; packs swung on | close push along the groundsheet | K11 |
| S20 | 5:29 | 19 s | E, night | cut | The village at night; a dog lifts its head; shadow figures pass on the path beyond and the dog lies back down | slow drift past the houses | K12 |
| S21 | 5:48 | 18 s | E, night | continuous | A leopard on the rocks above; the dogs stay away. On 'extreme secrecy' the camera rises into darkness | tilt up to the leopard, then rise | K13 |
| S22 | 6:05 | 15 s | A, night | cut | Far ridges flicker with artillery flashes; commandos move out down the gully; on 'they cross' they pass the line (overlay) | track with the column | K14 |
| S23 | 6:21 | 18 s | A, night | continuous | Steep slope; on 'steps on a mine' a flash and a man down, helped by another (no blood); the team moves on | low beside the climbers | K15 |
| S24 | 6:39 | 18 s | A/D, night | continuous | Rise above the trees: the two shelter clusters, the bunkers above; the team in position below | crane up to a high angle | K02 |
| S25 | 6:57 | 19 s | A/D, night | continuous | Flashes, a rocket streak, shelters burn; the bunker above lights up; the team pulls back | hold high and wide, slight push | K16 |
| S26 | 7:16 | 15 s | A, night | continuous | Tracer lines from the ridge; commandos moving fast downhill | follow behind the team | K17 |
| S27 | 7:30 | 17 s | A, night | continuous | A different path through the trees; rounds kick up dirt near them | low, tracking alongside | K17 |
| S28 | 7:47 | 15 s | A, first grey | continuous | The open slope: pairs sprint across while others crouch at the treeline; the east goes pale | high angle over the open ground | K18 |
| S29 | 8:03 | 15 s | A, dawn | continuous | Back on the Indian side among trees: the team together; on 'comes home' rise to the dawn over the ridges | slow rise into the dawn | K19 |
| S30 | 8:18 | 15 s | G | cut | Delhi press room: the general walks to the table (from behind) | slow push from the back of the room | K20 |
| S31 | 8:34 | 17 s | G | continuous | He sits and reads; reporters' heads turn (quote cards in the edit). On 'no questions' he stands and leaves | hold, slight push | K20 |
| S32 | 8:51 | 20 s | B | cut | Map: the line glows; on 'a message' ripples spread blue over India and across into green Pakistan | top-down, pull back | K07 |
| S33 | 9:11 | 16 s | B | continuous | Green side: a pulse along the line on 'firing'; quote card for Nawaz Sharif in the edit | top-down glide along the line | K07 |
| S34 | 9:27 | 17 s | H, day | cut | Reporters walk a quiet mountain path behind escorts | track behind the group | K21 |
| S35 | 9:44 | 15 s | B | cut | Map with the casualty claim cards stacking up in the edit (Indian channels 35-50, Army about 20) | top-down, still | K07 |
| S36 | 9:58 | 17 s | B | continuous | More cards: eyewitnesses perhaps 8-10, analysts a dozen or fewer, Pakistan none, each with its source | top-down, slow push | K07 |
| S37 | 10:16 | 19 s | A, night | cut | Empty night sky over the slope (no helicopter), then down to footprints on the path | tilt down to the ground | K01 |
| S38 | 10:34 | 17 s | H, day | cut | The quiet line by day; then a dark room glow on 'Bollywood film' (no film frames; plain screen light on silhouettes) | slow drift | K22 |
| S39 | 10:52 | 18 s | H, day | continuous | The slope by day; on 'the officers' own accounts' settle on the path the team took | slow push along the path | K22 |
| S40 | 11:09 | 21 s | H, day | continuous | The calm mountain slice; Hooda name plate and quote card in the edit | slow high orbit | K22 |
| S41 | 11:31 | 17 s | B, inset | cut | Map: on 'Pulwama' a red pulse south of Srinagar; on 'Balakot' a blue arc into Pakistan; on 'clash' sparks over the line | top-down, follow the arc | K07 |
| S42 | 11:48 | 15 s | B | continuous | Pull back to all of Kashmir; the line steady | top-down, slow pull back | K07 |
| S43 | 12:02 | 14 s | A, night to dawn | cut | Echo of the hook: the column on the dark slope; first light grows behind the ridge; hold into the end screen | rise slowly toward the dawn | K03, K01 |
| End | 12:16 | 18 s | (last set) | continuous | Silent hold and slow fade under the YouTube end screen (or the next-video line once that video exists) | continue the last move | - |

## Shorts (re-rendered vertical at 1080x1920 from their own staging tables in `Shorts_Plan.md`; not cut from these 16:9 beats)
1. **"Why commandos carried leopard urine"** (S20-S21): the dog problem and the general's trick, attributed.
2. **"The hardest part was getting back"** (S26-S29): tracer fire, pairs across open ground, home before first light.
3. **"How many died? Nobody agrees"** (S35-S36): the five claims side by side, each with its source.

## Order of work
1. Characters and the 22 keyframe stills plus the thumbnail still in Flow (free). Get the user's approval, one clip's stills at a time (rule 1a).
2. Build the shared kit parts first (the modern soldier figure above all), then set A (the most beats), then B (the Kashmir map), C, then the small sets (D-I).
3. Voice: recording from `audio/lines.txt` (queued 2026-11-18). The takes re-time the beat table.
4. Build and review beat by beat in story order, as in `2.Battle of Hydaspes/PROGRESS.md` and `3.Battle of Saraighat v4/README.md`.
