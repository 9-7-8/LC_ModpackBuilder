"""python -I tools/update-2026-12-06-scrap-storage.py   (one-off, 2026-12-06)
Her words (2026-12-06): "update the modpack builder website so that Scrap Storage has its own category, which is all
the furniture/ship tweaks relating to storing scrap". New section `scrap-storage` after ship-tweaks; the rows below
move there (Claude's picks: mods whose main job is storing, banking or sorting scrap/items on the ship).
Left out on purpose: mods about LOSING scrap (CupboardWipeProtection, SaveOurLoot, KeepScrap-style rules stay in
fired-team-wipe), general furniture packs (MelanieMelicious Utility Furniture Pack: some storage pieces, mostly other
furniture; stays in Ship looks > Furniture), furniture placement tools, the SmartItemSaving library (a dependency),
selling (SellMyScrap), carrying (Shopping_Cart, Wheelbarrow) and scan totals (ShipLootTotal).
Then run kinds.py, subsections.py, derive.py."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
if "scrap-storage" not in d["sections"]:
    d["sections"].insert(d["sections"].index("ship-tweaks") + 1, "scrap-storage")
MOVE = {
    "LethalCompanyModding/ShipInventoryUpdated": "A storage inventory in the ship: store items and take them back out.",
    "Zigzag/SelfSortingStorage": "A buyable storage container that sorts what you put in it.",
    "ScienceBird/MoreCupboards": "More storage cupboards to buy for the ship.",
    "baer1/ShipSort": "Sorts and lines up every item on the ship.",
    "frostsama/ShipSortNexus": "Add-on for ShipSort: bulk-pull scrap and tools into place, keeping their spots.",
    "KyleTheScientist/Scrap_Magic": "Organises (and sells) the ship's items with chat commands.",
    "GyeongJi/ScrapBank": "Banks ship scrap as Scrap Money in the terminal, so fewer items lie around.",
    "Chonkzilla/SimpleHQ": "Banks ship scrap with /bank to cut lag (plus a tournament mode).",
    "Um_no/LethalCredit": "Banks loot instead of keeping it on the ship floor; autobank at the end of the round.",
}
seen = set()
for m in d["mods"]:
    if m["id"] in MOVE:
        m["section"] = "scrap-storage"; m["why_here"] = MOVE[m["id"]]; seen.add(m["id"])
missing = set(MOVE) - seen
assert not missing, missing
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("moved", len(seen))
