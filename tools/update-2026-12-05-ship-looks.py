"""python -I tools/update-2026-12-05-ship-looks.py <search1.json> [search2.json ...]   (one-off, 2026-12-05)
Her ask (2026-12-05): "add a section to modpack builder just for mods that change how the ship looks-- ship painter,
ship windows, 2nd story ship, wider ship, and then see if there's any other popular mods that should go in that
category that we're missing". Adds the "ship-looks" section after the suits, moves the listed ship-look mods into it,
and writes intake-ship-looks.json (+ -over.json, next to the first search file) (the new mods, from tools/fetch-search.py results) for tools/intake.py.
Also moves DeadlyShotgun (a shotgun sound) into gear for the shotgun sub-section (her ask: "all the mods relating to
the shotgun and/or shells")."""
import json, os, sys

D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
if "ship-looks" not in d["sections"]:
    d["sections"].insert(d["sections"].index("cosmetics-suits") + 1, "ship-looks")

MOVE = {  # already listed; Claude's reading of which ones change how the ship looks
    "9_7_8/ShipPainter": "", "TestAccount666/ShipWindows": "",
    "darmuh/ShipColors": "", "quackandcheese/MirrorDecor": "Ship decor (a mirror).",
    "Beaniebe/Beanies_Furniture": "Ship furniture.", "Ratijas/HookahPlace": "Ship decor (a hookah).",
    "seechela/CustomPosters": "The ship's posters.", "ScienceBird/MoreCupboards": "More cupboards in the ship.",
}
# New: her two named mods, and the other popular ship-look mods (200k+ downloads on Thunderstore, 2026-12-05) not on the list.
NEW = {
    "MelanieMelicious/MelanieMelicious_2_sToRy_ShIp__works_w_Wider_Ship_Mod": "",
    "mborsh/Wider_Ship_Mod": "",
    "MelanieMelicious/MelanieMelicious_Utility_Furniture_Pack": "Ship furniture.",
    "ZordAndCo/FunPosters": "The ship's posters.",
    "femboytv/FemboysAndFirearms": "The ship's posters and paintings.",
    "femboytv/LethalReynolds": "The ship's posters and paintings.",
    "femboytv/BoykisserPosters": "The ship's posters and paintings.",
    "femboytv/DeepRockPosters": "The ship's posters and paintings.",
}
have = {m["id"]: m for m in d["mods"]}
for i, why in MOVE.items():
    have[i]["section"] = "ship-looks"; have[i]["why_here"] = why
g = have["DuskWise/DeadlyShotgun"]
g["section"] = "gear"; g["why_here"] = "A shotgun sound; in gear with every shotgun mod (her ask, 2026-12-05)."
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)

rows = {}
for f in sys.argv[1:]:
    for r in json.load(open(f, encoding="utf-8")):
        rows.setdefault(f'{r["namespace"]}/{r["name"]}', r)
missing = [i for i in NEW if i not in rows]
assert not missing, missing
json.dump([rows[i] for i in NEW], open(os.path.join(os.path.dirname(sys.argv[1]), "intake-ship-looks.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump({i: ["ship-looks", w] for i, w in NEW.items()}, open(os.path.join(os.path.dirname(sys.argv[1]), "intake-ship-looks-over.json"), "w", encoding="utf-8"), indent=1)
print("moved", len(MOVE) + 1, "; intake file has", len(NEW))
