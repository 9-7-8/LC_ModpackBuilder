"""python -I tools/update-2026-12-07-core-shipinventory.py   (one-off, 2026-12-07; queue 5fh)
Her words (2026-12-06): "make ship inventory (the updated version) one of our core mods. It's just SO nice for clearing out
the ship in late game when we have a TON of scrap". LethalCompanyModding/ShipInventoryUpdated moves from scrap-storage to core.
Her explicit call, so the 10M rule isn't checked. Its dependencies (LethalLib, Interactive_Terminal_API, CSync) are core already.
Status is not changed (hers to set). Modpack Harmonizer's ShipInventory chute part (0.1.13+) goes with it: lan.py --core adds
both, since the harmonizer is core too."""
import json
D = "data/mods.json"
ID = "LethalCompanyModding/ShipInventoryUpdated"
d = json.load(open(D, encoding="utf-8"))
core = {m["id"] for m in d["mods"] if m["section"] == "core"}
row = next(m for m in d["mods"] if m["id"] == ID)
row["section"] = "core"
row.pop("subsection", None)
row["why_here"] = ("Core essentials (her call, 2026-12-06: so nice for clearing out the ship late in a run). A storage inventory "
                   "in the ship: store items and take them back out. Modpack Harmonizer's ShipInventory chute part goes with it.")
deps = json.load(open("data/packages.json", encoding="utf-8")).get(ID.replace("/", "-"), {}).get("deps", [])
missing = [x for x in deps if x.replace("-", "/", 1) not in core and x != "BepInEx-BepInExPack"]
print("deps not in core:", missing or "none")
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("core now:", sum(m["section"] == "core" for m in d["mods"]))
