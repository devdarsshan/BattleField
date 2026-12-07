# Downloads only (CC0 previews). Nothing is played.
import json, os, re, urllib.request, urllib.parse
KEY = open(os.path.expanduser("~/.flow-mcp/freesound-key"), encoding="utf-8-sig").read().strip()
H = {"Authorization": f"Token {KEY}"}
def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60)
credits = []
for q in ["cannon shot", "musket volley", "ocean waves beach", "war drums", "thunder storm rain", "crowd battle shouting", "wooden ship creaking", "fire crackling large"]:
    u = "https://freesound.org/apiv2/search/text/?" + urllib.parse.urlencode({
        "query": q, "filter": 'license:"Creative Commons 0" duration:[2 TO 90]', "sort": "rating_desc",
        "fields": "id,name,username,license,duration,avg_rating,num_downloads,previews,url", "page_size": 3})
    try: d = json.load(get(u))
    except Exception as e: print("FAIL search", q, str(e)[:200], flush=True); continue
    if not d["results"]: print("none", q); continue
    x = d["results"][0]; name = "fs_" + re.sub(r"\W+", "_", q)
    open(f"out/freesound/{name}.mp3", "wb").write(get(x["previews"]["preview-hq-mp3"]).read())
    print(f"OK {name} total={d['count']} '{x['name'][:40]}' {x['duration']:.1f}s rating={x.get('avg_rating')} dl={x.get('num_downloads')}", flush=True)
    credits.append(f"{name}.mp3 | {x['name']} by {x['username']} | CC0 | {x['url']}")
open("out/freesound/credits.txt", "w", encoding="utf8").write("\n".join(credits) + "\n")
