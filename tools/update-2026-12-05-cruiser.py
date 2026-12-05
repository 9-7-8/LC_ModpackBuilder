"""python -I tools/update-2026-12-05-cruiser.py   (one-off, 2026-12-05)
Her words (2026-12-05): "create a cruiser subcategory under gear for modpack builder". Cruiser mods in other sections
move to gear (tools/subsections.py puts every gear mod that names the cruiser in the "cruiser" sub-section)."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
MOVE = {"Mellowdy/CruiserTunes": "sounds", "RetrOxide/Cruiser_Radio_Classics": "sounds",
        "WhiteSpike/Lategame_Company_Cruiser_Upgrades": "late-game"}
for m in d["mods"]:
    if m["id"] in MOVE:
        assert m["section"] == MOVE[m["id"]], m["id"]
        m["section"] = "gear"; m["why_here"] = f"A Company Cruiser mod (was in {MOVE[m['id']]}; her ask, 2026-12-05)."
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
