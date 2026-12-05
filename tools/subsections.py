"""python -I tools/subsections.py   (run after kinds.py and fetch-sizes.py, before derive.py)
Sub-sections outside moons (moons: tools/moon-themes.py), her asks of 2026-12-02:
- cosmetics-suits: vanilla mesh (recolours/retextures of the game's own suit) vs new mesh (needs ModelReplacementAPI);
  suit tools (loaders, pagers, savers) get their own small group.
- gear: content (new gear), tweaks (changes to gear), and reserved slots (a gear tweak of their own).
  Her asks of 2026-12-05: "create a "shotgun" sub category under gear, which contains all the mods relating to the
  shotgun and/or shells" and "create a "flashlight" sub category under gear"; "create a cruiser subcategory under gear for
  modpack builder" (the Company Cruiser and the Scanvan vehicle). Reserved-slot mods stay in reserved slots,
  even the flashlight ones (Claude's call, asked of her 2026-12-05)."""
import json, re
d = json.load(open("data/mods.json", encoding="utf-8"))
P = json.load(open("data/packages.json", encoding="utf-8"))
# her ask, 2026-12-05: "create a sub category under ship looks for furniture, and move all the furniture there."
FURNITURE = {"quackandcheese/MirrorDecor", "Beaniebe/Beanies_Furniture", "Ratijas/HookahPlace", "ScienceBird/MoreCupboards",
             "MelanieMelicious/MelanieMelicious_Utility_Furniture_Pack", "mattymatty/FurnitureLock", "mr_hat/BasedDecorPlacement"}
SUIT_TOOLS = {"x753/More_Suits", "Verity/TooManySuits", "Hexnet111/SuitSaver", "BatTeam/LethalFashion", "9_7_8/SuitTailor"}
d["subsections"] = {
    "cosmetics-suits": ["vanilla-mesh", "new-mesh", "suit-tools"],
    "gear": ["gear-content", "gear-tweaks", "cruiser", "shotgun", "flashlight", "reserved-slots"],
    "ship-looks": ["ship-looks-main", "furniture"],
}
def deps(i):
    return " ".join(P.get(i.replace("/", "-"), {}).get("deps") or [])
for m in d["mods"]:
    s, i = m["section"], m["id"]
    if s == "cosmetics-suits":
        m["subsection"] = ("suit-tools" if i in SUIT_TOOLS else
                           "new-mesh" if "ModelReplacementAPI" in deps(i) else "vanilla-mesh")
    elif s == "gear":
        text = (m["name"] + " " + (m.get("description") or "")).lower()
        m["subsection"] = ("reserved-slots" if "reserved" in m["name"].lower() else
                           "shotgun" if re.search(r"shotgun|\bshells\b", text) else
                           "flashlight" if re.search(r"flash ?lights?", text) else
                           "cruiser" if re.search(r"cruiser|scanvan", text) else
                           "gear-content" if "content" in m.get("kind", []) else "gear-tweaks")
    elif s == "ship-looks":
        m["subsection"] = "furniture" if i in FURNITURE else "ship-looks-main"
    elif s != "moons":
        m.pop("subsection", None)
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
import collections
print(collections.Counter((m["section"], m["subsection"]) for m in d["mods"] if m["section"] in d["subsections"]))
