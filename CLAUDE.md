# BattleField: instructions for Claude

This folder holds Dev's YouTube channel on battle history. Each video is a historical battle, told in a fixed narration style and animated in low-poly 3D. **The pipeline is Godot 4** (characters, staging, render), with Blender only for the rare complex prop and Google Flow stills (free, through the Flow MCP tool) as the reference for every scene. The main audience is English-speaking viewers in India; the US comes second, through crossover topics such as Alexander at the Hydaspes (decided after the competitor analysis, 2026-11-16). Each video is packaged as a **3D battle analysis**.

## Read these first
| File | What it is |
|---|---|
| `_channel-context/Style_Guide.md` | How the scripts are written (voice, structure, rules) |
| `_channel-context/Anti_Slop.md` | Writing patterns to avoid. Run both passes before handing over a script |
| `_channel-context/Visual_Style.md` | The low-poly 3D diorama look, and how text is handled |
| `_channel-context/Blender_Build_Rules.md` | How every Blender clip is built and checked (look, density, camera, timing) |
| `_channel-context/Production_Playbook.md` | Pipeline order, Blender/voice/render/edit/upload rules and mistakes learned from the first video. Read before starting any battle |
| `_channel-context/Growth_and_Scripting_Insights.md` | Growth and scripting lessons from 3 viral-channel case studies: pre-script checklist, conflict-arc structure, open-loop hooks, packaging, upload cadence, analytics. Read before writing any script |
| `_channel-context/Video_Roadmap.md` | Scored, ordered list of the next battles (batches), demand weighted first. Pick the next video from here and re-score after each upload |
| `_channel-context/Competitor_Analysis.md` | Why Battle Analysis outperforms us (topic fame, packaging, speed), our Colachel numbers, and the decisions taken. Read before choosing a topic, title or thumbnail |
| `_channel-context/Flow_Workflow.md` | Step by step: characters, stills, clips, narration, cut, and the no-cut rule |
| `style-refs/` | Example images of the look |

## Folder layout
```
BattleField/
  CLAUDE.md                  this file
  _channel-context/          style, visuals, Flow workflow
  style-refs/                look reference images
  <Battle name>/             one folder per video
    <Battle>_Script.md       narration with [Sxx] beat markers
    <Battle>_Shot_List.md    characters, keyframes, and a clip-by-clip table
    Sources.md               sources, plus a table of disputed points
    frames/  clips/  audio/  final/   (Flow outputs, created as you go)
```

## Rules
1. **Continuous camera by default, cuts allowed for drastic changes.** Within a location, each clip continues the camera from the one before. A clean cut is fine (and preferred) for a big change of scale or world, such as beach diorama to parchment map (decided by the user, 2026-10-15).
1a. **Flow images first, then the build.** For each clip, generate reference stills in Flow (free), get the user's approval, then build the clip in Godot to match them. Work one clip at a time and get sign-off before the next, to avoid rework.
2. **Free work first.** Characters and keyframe stills cost nothing. Get the user's approval on them before spending any credits on video.
3. **Ask before spending.** State the credit cost before each batch of clips. The default is 3 clips a day.
4. **Facts must be true.** Every claim needs a source in `Sources.md`. Hedge anything disputed in the narration itself ("Legend says", "Historians still argue"). Never invent numbers.
5. **Scripts run 10 to 13 minutes** (about 1,400-1,500 words in 40-45 beats; the voice reads about 132 words a minute and each beat has a 10 s minimum; see `Production_Playbook.md` section 0) unless the user asks otherwise.
6. **No text in generated images or clips.** Titles and labels are added in the edit. Tactical overlays are required there: army labels, movement arrows and callouts on the map and formation shots, because the video is sold as an analysis.
7. Keep the Flow Studio key (Google AI Studio) out of chats. It lives in `~/.flow-mcp/gemini-key`.
8. **Never play audio or video without the user's permission** (decided by the user, 2026-10-21). This covers YouTube pages in any browser, rendered clips, voice takes and media players. Read YouTube through text (page data, captions, comments) instead of opening watch pages. If playback is unavoidable, ask first, then mute and pause every media element and turn autoplay off before anything plays, so the user stays in control. Close media tabs when done. Every agent, including subagents and Gemini, follows this.
9. **Pick battles by demand, inside the Indian-history lane** (decided 2026-11-16). Famous battles first; an obscure battle needs a strong reason. Do not repeat a battle that Battle Analysis covered in the last 6 months. The order is in `Video_Roadmap.md`.
10. **Package as a 3D battle analysis.** Title: `Battle of X (year): How <number contrast or twist>`, no emojis. Thumbnail: the battlefield from above, both armies labelled, arrows, battle name and year in large text. Open the video inside the decisive moment, with the odds stated in the first 30 seconds.
11. **Speed over rebuilding.** The pipeline is frozen at the Godot pipeline that finished Hydaspes; aim for a video every one to two weeks. Do not start another pipeline rebuild without the user asking for it.

## Starting a new battle
1. Research it and write `Sources.md`, including the disputed-points table.
2. Write `<Battle>_Script.md` following the Style Guide, then do the anti-slop passes.
3. Write `<Battle>_Shot_List.md`: characters, keyframes, and clip rows timed at about 25 words per 10-second clip.
4. Follow `_channel-context/Flow_Workflow.md`.

## Pipeline: Godot 4 (the one we use; confirmed again 2026-11-16)
Why: on this PC (integrated graphics) Godot renders a beat in about 2 minutes against about 30 in Blender, it previews in real time, and the simple low-poly look that wins in this niche does not need Blender.
- Each battle has its own `<Battle>/godot/` project. Everything is built in code: `scripts/film/mb.gd` (flat-shaded mesh builder), `scripts/characters.gd` (named characters), a set script per location, and `scripts/film/film.gd` (beats, staging, cameras).
- Look test (stills, no playback): `godot --path godot res://film.tscn -- --beat=S01 --stills=0,6,12 --out=DIR`. Clip with narration: `bash tools/render_beat.sh S01` (720p; `RES=1920x1080` for finals).
- Start a new battle by copying the kit from the latest one. Hydaspes (`2.Battle of Hydaspes/godot/`) has the war elephant, Indian and Macedonian foot, tents, rain and a river set; Saraighat v4 (`3.Battle of Saraighat v4/godot/`) starts from that kit.
- Details and rules: `2.Battle of Hydaspes/PROGRESS.md` (the finished worked example) and `3.Battle of Saraighat v4/README.md` (how a new film is set up and built). Godot itself is in `_tools/godot/`.
- Wrap every Godot command in `timeout`: a script error leaves the window open and the command never returns.

## Old Blender pipeline (Colachel only; do not use for new videos)
Kept for reference and for modelling a complex prop. Project files live in `<Battle>/blender/`:
- `colachel_kit.py`: reusable low-poly assets (huts, palms, trees, boats, jetty, props, stockade, tents, royal canopy, East Indiaman ships, and figures: villagers, Dutch soldiers, Nair soldiers, commanders, the king; static crowds or walkers)
- `colachel_world.py`: the Colachel diorama (coastline terrain, faceted sea, sky, sun, haze box, village, Dutch stockade, Travancore camp, fleet)
- `film.py`: the whole film as one timeline. `CLIPS` holds each clip's frame range and narration file; `CAM_KEYS` holds the camera path (Z is metres above the ground). Run it in Blender over MCP with `exec(open(path).read())`; it rebuilds the scene and saves `Colachel.blend`
- `render_cli.py`: renders in a separate background Blender so the MCP session stays free (stills or mp4; pass absolute output paths)
- `kerala_geo.py` + `make_map_texture.py`: real Kerala coast, Ghats, rivers and lakes; the painter writes `textures/kerala_map.jpg` (the parchment map, no text). The diorama is a tile (`TILE`) standing on that map sheet at `MAP_Z`, so the camera can rise from the beach to the map without a cut
- Weather (`WEATHER` in `film.py`): storm build/hold/clear points drive the sun, sky, sea colour, haze, swells, clouds, rain and ship rocking. `shot` is the frame the Travancore gun fires
- Beats without a recording get an estimated length (`CHARS_PER_SEC`) and a Windows-voice placeholder (`make_placeholders.py`); recording the real take later re-times everything automatically
- `make_video.py`: lays the narration (`<Battle>/audio/Sxx.wav`) over the rendered picture using the `CLIPS` timings
- `renders/`: preview stills and videos
- Match the look against the Flow clips in `<Battle>/clips/`. Compare key frames side by side before rendering video.
- 24 fps, no cuts. Each clip lasts as long as its narration plus about 1 s (minimum 10 s); narration starts 0.8 s into its clip.
- Narration voice: **Algieba** (chosen by the user). Use `flow_narrate`; if it fails with "fetch failed", use `python _tools/tts.py OUT.wav "text" --voice Algieba`: the same call, and the key stays in its file.
- The Gemini free tier allows only **10 voice requests a day** (the Pro voice model allows 0). Don't spend them on tests. Beat texts live in `<Battle>/audio/lines.txt` as `Sxx|text`.
- `make_film.sh [VOICE] [NAME]` runs the whole job: record missing narration (waiting out the quota), rebuild `film.py` headless, render 1080p PNG frames (resumable), then encode with narration. Clip lengths come from the narration, so delete `renders/frames_1080p` whenever the narration changes.
- Render samples: 32 for finals (set in `film.py`), 16 is fine for previews. The PC has only Intel Arc integrated graphics: about 2.5–3.5 s per 1080p frame.
- Preview at 1280x720; re-render approved clips at 1920x1080 (re-render, never upscale).
- Never use a world volume for haze in EEVEE: it turns the render black. Use the bounded haze box.

## Current video
`CURRENT_PROJECT.md` names the battle in production and its tracker (`PROGRESS.md`). Keep the tracker updated after every beat (other agents, e.g. Gemini in Antigravity, continue from it).

**Battle of Colachel (1741)** is published (19 Oct 2026). **Battle of the Hydaspes (326 BC)** is finished (`2.Battle of Hydaspes/`, 2026-11-18), waiting for upload. **Battle of Saraighat (1671)** is in production again as a rebuild from scratch in `3.Battle of Saraighat v4/` (since 2026-11-18); v1-v3 are superseded. Khanwa and Tarain follow (`Video_Roadmap.md`).

<!-- claude-reflect: learned rules (saved from the band; edit freely) -->
## Learned rules
- Do not bring in v2 assets; build from scratch, preferring Godot and using Blender only for complex work before importing into Godot.
- Music plays softly under the narration in every video and Short: use mild ducking, with the background at -22 LUFS under the -14 LUFS voice, and never let the music go silent. Details are in `Production_Playbook.md` (decided by the user, 2026-11-26).
- For Shorts, re-render clips in vertical 9:16 size instead of the original clip size, and apply every change the script requires.
- For all future videos in this project, keep background music playing mildly under the narration, as in the Kargil music mix.
- Generate thumbnails for Shorts from Flow too, the same way as long-video thumbnails.
<!-- end claude-reflect -->
- Thumbnails: A/B/C are three different scenes, not one image with new text. Cover Flow's sparkle mark with `5.Kargil Tiger Hill/edit/make_thumbnail.py`, which finds the mark per image (its place varies), paints it out and centres the logo; never use a fixed position. Zoom into the corner of each thumbnail before delivering (2026-11-26).
