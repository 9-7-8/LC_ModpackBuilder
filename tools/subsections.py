"""python -I tools/subsections.py   (run after kinds.py and fetch-sizes.py, before derive.py)
Sub-sections outside moons (moons: tools/moon-themes.py), her asks of 2026-12-02:
- cosmetics-suits: vanilla mesh (recolours/retextures of the game's own suit) vs new mesh (needs ModelReplacementAPI);
  suit tools (loaders, pagers, savers) get their own small group.
- gear: content (new gear), tweaks (changes to gear), and reserved slots (a gear tweak of their own)."""
import json
d = json.load(open("data/mods.json", encoding="utf-8"))
P = json.load(open("data/packages.json", encoding="utf-8"))
SUIT_TOOLS = {"x753/More_Suits", "Verity/TooManySuits", "Hexnet111/SuitSaver", "BatTeam/LethalFashion", "9_7_8/SuitTailor"}
d["subsections"] = {
    "cosmetics-suits": ["vanilla-mesh", "new-mesh", "suit-tools"],
    "gear": ["gear-content", "gear-tweaks", "reserved-slots"],
}
def deps(i):
    return " ".join(P.get(i.replace("/", "-"), {}).get("deps") or [])
for m in d["mods"]:
    s, i = m["section"], m["id"]
    if s == "cosmetics-suits":
        m["subsection"] = ("suit-tools" if i in SUIT_TOOLS else
                           "new-mesh" if "ModelReplacementAPI" in deps(i) else "vanilla-mesh")
    elif s == "gear":
        m["subsection"] = ("reserved-slots" if "reserved" in m["name"].lower() else
                           "gear-content" if "content" in m.get("kind", []) else "gear-tweaks")
    elif s != "moons":
        m.pop("subsection", None)
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
import collections
print(collections.Counter((m["section"], m["subsection"]) for m in d["mods"] if m["section"] in d["subsections"]))
