import json, sys, urllib.request
out = sys.argv[1]
rows = []
page = 1
while len([r for r in rows if not r["modpack"]]) < 100 and page < 20:
    url = f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?ordering=most-downloaded&page={page}"
    req = urllib.request.Request(url, headers={"User-Agent": "mod-list-script"})
    data = json.load(urllib.request.urlopen(req))
    for r in data["results"]:
        cats = [c["slug"] for c in r["categories"]]
        rows.append({
            "namespace": r["namespace"], "name": r["name"],
            "description": r["description"], "downloads": r["download_count"],
            "categories": cats, "modpack": "modpacks" in cats,
            "deprecated": r["is_deprecated"], "last_updated": r["last_updated"],
            "icon": r["icon_url"],
        })
    page += 1
rank = 0
for r in rows:
    rank += 1
    r["rank"] = rank
json.dump(rows, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for r in rows:
    print(r["rank"], "MP" if r["modpack"] else "  ", f'{r["namespace"]}/{r["name"]}', r["downloads"], r["last_updated"][:10], "|", ",".join(r["categories"]), "|", r["description"][:110])
