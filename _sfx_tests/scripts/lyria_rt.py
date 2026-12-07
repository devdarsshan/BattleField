import asyncio, json, os, sys, base64, wave, websockets
out, prompt, secs = sys.argv[1], sys.argv[2], float(sys.argv[3])
key=open(os.path.expanduser("~/.flow-mcp/gemini-key")).read().split()[0]
URL="wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1alpha.GenerativeService.BidiGenerateMusic"
async def main():
    pcm=bytearray()
    async with websockets.connect(URL, additional_headers={"x-goog-api-key":key}, max_size=None) as ws:
        await ws.send(json.dumps({"setup":{"model":"models/lyria-realtime-exp"}}))
        print("setup:", (await ws.recv())[:200])
        await ws.send(json.dumps({"clientContent":{"weightedPrompts":[{"text":prompt,"weight":1.0}]}}))
        await ws.send(json.dumps({"musicGenerationConfig":{"bpm":80,"temperature":1.0}}))
        await ws.send(json.dumps({"playbackControl":"PLAY"}))
        need=int(48000*2*2*secs)
        while len(pcm)<need:
            m=json.loads(await asyncio.wait_for(ws.recv(),60))
            for ch in m.get("serverContent",{}).get("audioChunks",[]):
                pcm+=base64.b64decode(ch["data"])
            if "filteredPrompt" in m or "warning" in m: print(m)
    w=wave.open(out,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(bytes(pcm)); w.close()
    print("saved",out,len(pcm)/192000,"s")
asyncio.run(main())
