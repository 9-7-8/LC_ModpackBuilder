"""python -I tools/fetch-search.py "<search words>" <out.json>
Every package Thunderstore's site search returns for these words (most-downloaded first), in the shape fetch-top.py
writes, so tools/intake.py can take it. Same listing the site uses, so deprecated packages are hidden like on the site."""
import json, sys, urllib.request, urllib.parse
q, out = sys.argv[1], sys.argv[2]
rows, page = [], 1
while page < 40:
    url = (f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?ordering=most-downloaded"
           f"&q={urllib.parse.quote(q)}&page={page}")
    data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "mod-list-script"})))
    for r in data["results"]:
        cats = [c["slug"] for c in r["categories"]]
        rows.append({"namespace": r["namespace"], "name": r["name"], "description": r["description"],
                     "downloads": r["download_count"], "categories": cats, "modpack": "modpacks" in cats,
                     "deprecated": r["is_deprecated"], "last_updated": r["last_updated"], "icon": r["icon_url"]})
    if not data["next"]: break
    page += 1
json.dump(rows, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(rows), "results,", sum(r["modpack"] for r in rows), "modpacks")
