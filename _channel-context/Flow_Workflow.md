# Making a video with Flow MCP

Flow MCP is installed at `C:\Users\sdevdarsshan\flow-mcp` and is connected to Claude Code (the Code tab).
Output files land in `~/flow-mcp-out/<project>/`. Copy the finished ones into the battle's folder here.

## Order of work
1. **Check.** Run `flow_status` to confirm sign-in, the open project and the credits left. Tell the user the balance.
2. **Characters (free).** Use `flow_character` for each main person in the battle's shot list. Show the portraits and edit them with `flow_character_edit` until the user approves.
3. **Keyframe stills (free).** Describe each keyframe in words first and wait for an OK. Then generate it as an image (`flow_generate`, image) or in bulk (`flow_agent_images`). Fix any that look wrong. No video until every keyframe is approved.
4. **Clips (cost credits).** Use `flow_generate` for video. Prices per generation (checked 2026-10-28): Veo 3.1 Lite 10 credits, Fast 20, Quality 100 (all fixed at 8 s); Omni 1.1 Flash 7 (4 s) to 12 (8 s), up to 10 s. Set `max_credits` to the model's price. Read Flow's price quote first and tell the user. Every account gets 50 free credits a day (= 5 Lite clips); the Pro plan adds 1,000 a month. Default to 5 Lite clips a day unless the user says otherwise. Pro exports carry a visible "Veo" mark bottom right (a centred 1.08x crop removes it), and stills must be free of the Gemini sparkle before animating.
5. **Narration (free).** Use `flow_narrate` with engine `gemini` (a key is stored in `~/.flow-mcp/gemini-key`; if it is missing, use the Windows voices) and a style note like: "Calm, clear documentary narrator, unhurried, short pauses between sentences."
6. **Cut (free).** Run `flow_assemble` with the clips in order and the narration on top. The footage must be at least as long as the narration, so the last frame never freezes.

## No-cut continuity (the channel rule)
- Every clip starts on the **real last frame** of the clip before it (`chain_previous`). This is the "exact join".
- Use the next approved keyframe as `last_frame` when a clip is meant to land on it.
- When a character appears for the first time, use `flow_continue`. It keeps the start frame and attaches the saved character.
- Before each new clip, check the last frame of the previous one: main faces should be visible and reasonably large. If not, regenerate that clip before moving on.
- To change location, never cut. Rise to map height, glide, and descend.

## Money rules
- Never generate video without the user's OK.
- Never regenerate something that already finished. Use `flow_download` to fetch it again for free.
- Avoid `flow_edit` (restyle) unless asked. It costs about 40 credits per edit.
