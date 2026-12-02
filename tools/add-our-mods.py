"""python -I tools/add-our-mods.py
Adds (or refreshes) every mod published by team 9_7_8 on Thunderstore. Her rule (2026-12-01): the page always
lists all of her mods, and every new mod she makes gets added. Run it after each new release.
Forks that a listed original already installs (`install_instead`) aren't added as their own row."""
import json, urllib.request

UA = {"User-Agent": "mod-list-script"}
PLACE = {   # section and kind for each of her mods; add new ones here
    "CompanyRnD": ("late-game", ["content", "tweak"], "Upgrade every item by researching scrap."),
    "SuitTailor": ("cosmetics-suits", ["content"], ""),
    "LazyMoons": ("performance", ["tweak"], "Less RAM on the first launch after adding moons."),
    "CrewExpendable": ("fired-team-wipe", ["content", "tweak"], "Earlier crews' bodies, gear and letters turn up on moons."),
    "PegasusInAJar": ("gear", ["content"], "A rideable pegasus kept in a jar."),
    "ColliderFix": ("other", ["tweak"], "Fixes the cause of BoxCollider warnings."),
    "Firing_And_Team_Wipe_Patcher": ("fired-team-wipe", ["tweak"], "Makes firing and team-wipe mods work together."),
    "loaforcsSoundAPI_LethalCompany_v81_Fork": ("library", ["tweak"], "Our v81 fork of loaforc's SoundAPI add-on."),
}
d = json.load(open("data/mods.json", encoding="utf-8"))
installed_instead = {m.get("install_instead") for m in d["mods"]}
rows, page = [], 1
while True:
    url = f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?q=9_7_8&page={page}"
    data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA)))
    rows += [r for r in data["results"] if r["namespace"] == "9_7_8"]
    if not data["next"]: break
    page += 1
have = {m["id"]: m for m in d["mods"]}
added, updated, unplaced = [], [], []
for r in rows:
    key = f'9_7_8/{r["name"]}'
    if key in installed_instead: continue
    if r["name"] not in PLACE: unplaced.append(r["name"]); continue
    section, kind, why = PLACE[r["name"]]
    m = have.get(key) or {"id": key, "namespace": "9_7_8", "name": r["name"], "status": "works", "notes": "", "test_flags": [], "sources": ["ours"]}
    m.update({"description": r["description"], "downloads": r["download_count"], "last_updated": r["last_updated"][:10],
              "icon": r["icon_url"], "thunderstore_tags": [c["slug"] for c in r["categories"] if c["slug"] not in ("mods", "bepinex")],
              "section": section, "kind": kind, "why_here": why, "ours_mod": True, "pre_v81": r["last_updated"][:10] < d["v81_cutoff"]})
    if key in have: updated.append(r["name"])
    else: d["mods"].append(m); added.append(r["name"])
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("added", added, "| updated", updated, "| NOT PLACED (add to PLACE):", unplaced)
