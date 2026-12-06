"""python -I tools/update-2026-12-06-core-d5.py   (one-off, 2026-12-06; run after intake.py added baconya/BaconMemory to core)
Her words (2026-12-06): "if these memory fixes work, we should add them to our core mods. Also, more suits or whatever the mod
is that allows new suits + adds pages should also be a core mod(s)". The memory fixes (BaconMemory 1.1.0 + Faster Load
AssetBundles Patcher 1.2.0) passed a two-copy LAN run with the Core essentials (friends pack D3), so all four go in core.
Her explicit call, so the 10M rule isn't checked. Statuses are not changed (hers to set)."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
WHY = {
    "baconya/BaconMemory": "Core essentials (her call, 2026-12-06: the memory fixes passed a two-copy LAN run). Less RAM.",
    "DiFFoZ/BepInEx_Faster_Load_AssetBundles_Patcher": "Core essentials (her call, 2026-12-06: the memory fixes passed a two-copy LAN run). Faster start.",
    "x753/More_Suits": "Core essentials (her call, 2026-12-06): the mod that lets packs add new suits.",
    "Verity/TooManySuits": "Core essentials (her call, 2026-12-06): adds pages to the suit rack for More Suits.",
}
TESTED_D3 = {"level": "group", "how": "2026-12-06: two-copy LAN run (host + client) with the Core essentials, Faster Load AssetBundles "
             "Patcher, Enemy Sound Fixes and four moons, with Blame Finder: joined, landed on Outpost 31, same scrap on both sides, "
             "took off, no errors of its own"}
seen = set()
for m in d["mods"]:
    if m["id"] in WHY:
        m["section"] = "core"; m["why_here"] = WHY[m["id"]]; m.pop("subsection", None); seen.add(m["id"])
        if m["id"] == "baconya/BaconMemory":
            m["tested"] = TESTED_D3
            if not m.get("notes"):
                m["notes"] = ("Friends pack D3, 2026-12-06: added with Faster Load AssetBundles Patcher after a two-copy LAN run "
                              "(Outpost 31). Its sound-bundle copies go in each profile's BepInEx/cache/BaconMemory (about 1.7 GB "
                              "for the pack).")
assert seen == set(WHY), set(WHY) - seen
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("core now:", sum(m["section"] == "core" for m in d["mods"]))
