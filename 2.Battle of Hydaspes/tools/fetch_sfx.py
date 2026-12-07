"""Freesound CC0 search and download (128 kbps previews). Nothing is played. The key stays in ~/.flow-mcp/freesound-key.

    python tools/fetch_sfx.py list "elephant trumpet" "horse neigh"     # show the top candidates
    python tools/fetch_sfx.py get NAME ID [NAME ID ...]                 # save audio/sfx/NAME.mp3 and add to credits.txt
"""
import json, os, sys, urllib.parse, urllib.request
KEY = open(os.path.expanduser("~/.flow-mcp/freesound-key"), encoding="utf-8-sig").read().strip()
HDR = {"Authorization": f"Token {KEY}"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio", "sfx")
FIELDS = "id,name,username,license,duration,avg_rating,num_ratings,num_downloads,previews,url"
def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=60)
if sys.argv[1] == "list":
    for q in sys.argv[2:]:
        u = "https://freesound.org/apiv2/search/text/?" + urllib.parse.urlencode({"query": q,
            "filter": 'license:"Creative Commons 0" duration:[1 TO 60]', "sort": "downloads_desc", "fields": FIELDS, "page_size": 6})
        d = json.load(get(u))
        print(f"== {q} ({d['count']} found)")
        for x in d["results"]:
            print(f"  {x['id']:>7} {x['duration']:5.1f}s  rating {x.get('avg_rating', 0):.1f} ({x.get('num_ratings', 0)})  dl {x.get('num_downloads', 0):>6}  {x['name'][:60]}")
else:
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv[2:]
    with open(os.path.join(OUT, "credits.txt"), "a", encoding="utf8") as cr:
        for name, sid in zip(a[0::2], a[1::2]):
            x = json.load(get(f"https://freesound.org/apiv2/sounds/{sid}/?fields={FIELDS}"))
            if "Creative Commons 0" not in x["license"] and "publicdomain/zero" not in x["license"]:
                print("SKIP (not CC0)", name, x["license"]); continue
            open(os.path.join(OUT, name + ".mp3"), "wb").write(get(x["previews"]["preview-hq-mp3"]).read())
            cr.write(f"{name}.mp3 | {x['name']} by {x['username']} | CC0 | {x['url']}\n")
            print("OK", name, f"{x['duration']:.1f}s", x["name"][:50])
