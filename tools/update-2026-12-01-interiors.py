"""One-off, 2026-12-01: top 100 interior-tagged mods. Writes overrides for tools/intake.py, records compilations
(an author's pack whose interiors are also uploaded one by one), and fetches those singles into a second file.
Usage: python -I tools/update-2026-12-01-interiors.py <interiors.json> <overrides out> <singles out>"""
import json, sys, urllib.request
src, over_out, singles_out = sys.argv[1:4]
UA = {"User-Agent": "mod-list-script"}
O = {
    "Zaggy1024/DunGenReferenceFixer": ["interior-fixes", "Fixes interiors made for older game versions (v80+ references)."],
    "IAmBatby/DynamicInteriorVariety": ["interior-fixes", "Changes how often each interior comes up."],
    "eigeen/NoMineshaft": ["interior-fixes", "Stops the Mineshaft interior generating."],
    "NotezyTeam/SelectableInteriors": ["interior-fixes", "Pick the interior from the terminal."],
    "TheWildSkelaah/SkelaahsInteriorsPlus": ["interiors", "Extra rooms mixed into the vanilla interiors."],
    "Swif2D/SuperAdminMenu": ["other", "In-game cheat/admin menu."],
    "Juustiiin/DIO_Thumper": ["sounds", ""],
    "ZeRowe/BeyondTheQuota": ["moons", "Moons plus interiors."],
    "Teaisnt/CharlottesLabyrinth": ["moons", "A moon with its own interior."],
    "Tony_Opic/Tonys_Moons_Remade": ["moons", "40 moons and 35 scrap."],
    "Jehlou/GottaGoLethal": ["scrap", "Sonic-themed scrap."],
}
COMP = {
    "DemonMae/ut99_interiors": "Pack of her Unreal Tournament interiors, each also uploaded alone.",
    "DemonMae/unreal_interiors": "Pack of her Unreal interiors, each also uploaded alone.",
    "DemonMae/oneshotinteriors": "Pack of her Oneshot interiors, each also uploaded alone.",
    "DemonMae/Dungeons_Ultimately_Lacking_Liveliness": "Pack of her vanilla-style interiors, each also uploaded alone.",
    "MonesMonesowicz/Mones_Interiors": "All of his interiors in one; each also uploaded alone.",
    "Beaniebe/Beanies_Interiors": "Pack of 7 of her interiors, each also uploaded alone.",
    "RosiePies/Rosies_Interiors": "Collection of her interiors; Sector-0's is also uploaded alone.",
}
d = json.load(open("data/mods.json", encoding="utf-8"))
known = {s["id"] for s in d["skipped_compilations"]}
for k, why in COMP.items():
    if k not in known: d["skipped_compilations"].append({"id": k, "why": why})
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
rows = [r for r in json.load(open(src, encoding="utf-8")) if f'{r["namespace"]}/{r["name"]}' not in COMP]
json.dump(rows, open(src, "w", encoding="utf-8"))
json.dump(O, open(over_out, "w"), indent=1)

# singles from those authors: every interior-tagged package of theirs that isn't a compilation
have = {m["id"] for m in d["mods"]} | set(COMP) | known
singles = []
for author in ("DemonMae", "MonesMonesowicz", "Beaniebe", "RosiePies"):
    page = 1
    while True:
        u = f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?q={author}&included_categories=767&page={page}"
        data = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA)))
        for r in data["results"]:
            k = f'{r["namespace"]}/{r["name"]}'
            cats = [c["slug"] for c in r["categories"]]
            if r["namespace"] != author or k in have: continue
            singles.append({"namespace": r["namespace"], "name": r["name"], "description": r["description"], "downloads": r["download_count"],
                            "categories": cats, "modpack": "modpacks" in cats, "deprecated": r["is_deprecated"], "last_updated": r["last_updated"], "icon": r["icon_url"]})
            have.add(k)
        if not data["next"]: break
        page += 1
json.dump(singles, open(singles_out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(rows), "top rows kept;", len(singles), "singles:", [s["name"] for s in singles])
