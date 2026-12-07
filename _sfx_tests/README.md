# Sound and music tests (2026-10-27)

Free options for sound effects and music, each tested once. **None of these files has been played.** Every check was silent: loudness and timing numbers from ffmpeg, plus spectrogram pictures in `spectrograms/`. Listen when you're ready.

Keys used (never printed): Gemini `~/.flow-mcp/gemini-key`, Hugging Face `~/.flow-mcp/hf-token` (free account), Freesound `~/.flow-mcp/freesound-key`.

## Results

| Option | Works free? | What it gave | Limits found |
|---|---|---|---|
| **MMAudio video→sound** (Hugging Face Space, token) | **Yes** | `video_to_sound/clip58_S48_8s_mmaudio.mp4` (gun fires), `clip60-61_S50_8s_mmaudio.mp4` (barrel explodes): your Blender clip with matching sound | About 8 s per call, 15–40 s to generate. Daily free GPU allowance (amount not measured) |
| **HunyuanVideo-Foley video→sound** (Space, token) | **Yes** | `video_to_sound/hunyuan_S50_8s.mp4` | Same allowance. Louder output than MMAudio |
| **Lyria RealTime** (`lyria-realtime-exp`, Gemini key) | **Yes** | 30–40 s music, 48 kHz stereo: `war_drums`, `calm_bed`, `ocean_storm` | Experimental. It is a music model, so the "storm" is probably music-like |
| Lyria 3 Clip / 3 Pro / 3.5 | **No** | — | Free-tier limit is 0 on both keys. Needs billing (~$0.04 per clip) |
| **Freesound CC0** (API key) | **Yes** | 8 real recordings in `freesound_cc0/` (titles and links in `credits.txt`) | The free key gives 128 kbps MP3 previews. Full-quality originals need a one-time OAuth login. Top search results need picking by hand: "fire" returned a stove, "war drums" returned general percussion |
| **Woosh** (Space on a free CPU) | **Yes, no limit seen** | 7 effects (`woosh_*`) | Fixed 5 s, mono. `ship_creak` is very quiet |
| **MOSS-SoundEffect v2** (Space, token) | **Yes** | `moss_cannon.wav`, 6 s | Uses the GPU allowance. Was blocked without a token |
| **Stable Audio 3** `small-sfx` (Space) | Yes | `sa3_sfx_cannon.wav` | Uses the GPU allowance. Can go up to 380 s, so it suits long ambience |
| **TangoFlux** (Space) | Yes | `tangoflux_cannon.wav` | Uses the GPU allowance |
| **MMAudio** text→sound (Space) | Yes | `mmaudio_cannon.flac` | Uses the GPU allowance |
| Running a model on this PC | Skipped | — | C: drive 98% full (12 GB free), no NVIDIA GPU. Kaggle (`_tools/kaggle`) is the fallback |

## ElevenLabs (free account, tested 2026-11-06)
Key: `~/.flow-mcp/elevenlabs-key1`. Files: `elevenlabs_free_NOT_FOR_PUBLISHING/`. The free plan is **non-commercial**, so these are for comparing quality only. Making publishable versions needs Starter ($6 a month, $1 the first month).

| File | Length | Credits charged | Notes |
|---|---|---|---|
| `el_cannon.mp3` | 2 s (auto) | 50 | Same prompt as the other cannons |
| `el_musket_volley.mp3` | 3 s (auto) | 50 | |
| `el_explosion_fire.mp3` | 8 s | 80 | Loud (-8 dB average) |
| `el_ocean_waves.mp3` | 15 s | 150 | |
| `el_war_drums.mp3` | 10 s | 100 | Loud (-9 dB average) |
| Music (30 s) | — | — | **Refused: "Music API is not available for free users"** |

- Billing is about 10 credits per second, with about 50 as the minimum: 430 credits for all five. That is much cheaper than the "200 per generation" on the pricing page. At that rate, 10,000 free credits make about 15 minutes of effects, and Starter's 30,000 about 50 minutes.
- Output is 44.1 kHz stereo MP3. Duration can be set up to at least 15 s.
- It can't add sound to a video clip; it only works from text.

## Timing check (silent): is the boom on the flash?
`scripts/sync.py` compares the loudest 0.1 s of audio with the biggest jump in picture brightness:

| File | Loudest audio | Picture flash | Gap |
|---|---|---|---|
| MMAudio S48 (gun fires) | 4.9 s | 4.62 s | ~0.3 s |
| MMAudio S50 (barrel explodes) | 0.4 s | 0.17 s | ~0.2 s |
| Hunyuan S50 | 0.3 s | 0.17 s | ~0.1 s |

Both models put the bang where the picture flashes. Only Hunyuan's licence allows the channel to use it (see Licences). The measurement only has 0.1 s steps, so judge the exact sync by ear.

## What to listen to first
1. `video_to_sound/`: the three clips with generated sound (muted until you unmute them).
2. The cannon from 6 sources: `huggingface/*_cannon.*` and `freesound_cc0/fs_cannon_shot.mp3`.
3. `lyria_realtime/lyria_rt_calm_bed.wav`: a possible bed under the narration.

## Licences (checked on each model's Hugging Face card)
A monetised YouTube channel counts as commercial use.

| Model | Licence | OK for the channel? |
|---|---|---|
| Freesound CC0 | CC0 | **Yes**, no credit needed (`credits.txt` kept anyway) |
| MOSS-SoundEffect v2 | Apache-2.0 | **Yes** |
| HunyuanVideo-Foley | Tencent Hunyuan Community | **Yes** for India/US. The licence excludes the EU, UK and South Korea |
| Stable Audio 3 small-sfx | Stability Community | **Yes**, while revenue is under $1M a year |
| Lyria RealTime | Gemini API terms | Yes, but experimental. Output carries a SynthID watermark |
| **MMAudio** | **CC-BY-NC 4.0** | **No**: non-commercial only |
| **Woosh** (Space) | **CC-BY-NC 4.0** | **No**: non-commercial only |
| TangoFlux | not stated on the card | Unclear. Don't use it until checked |
| ElevenLabs free plan | ElevenLabs terms | **No**: non-commercial. Paid Starter+ is OK |

Scripts: `scripts/`. They save to `out/` relative to where you run them.
