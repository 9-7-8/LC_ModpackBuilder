"""python -I tools/fetch-category.py <category id> <count> <out.json>
Most-downloaded packages in one Thunderstore category (690 = moons), skipping modpacks, as a JSON list
in the same shape fetch-top.py writes."""
import json, sys, urllib.request
cat, want, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
rows, page = [], 1
while len([r for r in rows if not r["modpack"]]) < want and page < 40:
    url = f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?ordering=most-downloaded&included_categories={cat}&page={page}"
    data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "mod-list-script"})))
    for r in data["results"]:
        cats = [c["slug"] for c in r["categories"]]
        rows.append({"namespace": r["namespace"], "name": r["name"], "description": r["description"],
                     "downloads": r["download_count"], "categories": cats, "modpack": "modpacks" in cats,
                     "deprecated": r["is_deprecated"], "last_updated": r["last_updated"], "icon": r["icon_url"]})
    if not data["next"]: break
    page += 1
json.dump(rows, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
n = 0
for r in rows:
    if r["modpack"]: print("SKIP modpack", r["namespace"], r["name"]); continue
    n += 1
    if n > want: break
    print(n, f'{r["namespace"]}/{r["name"]}', r["last_updated"][:10], "|", ",".join(c for c in r["categories"] if c not in ("mods", "bepinex")), "|", r["description"][:100])
