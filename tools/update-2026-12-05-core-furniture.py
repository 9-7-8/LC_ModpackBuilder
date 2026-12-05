"""python -I tools/update-2026-12-05-core-furniture.py   (one-off, 2026-12-05, her answers)
1. Core essentials, her words: "for the other options here, other than mirage, only add them in if they have at least
   10M downloads / something in the core has 10m+ downloads and depends on them, ReservedItemSlotCore". Adds the
   suggested mods with 10M+ downloads, then every direct dependency of a 10M+ core mod (from data/packages.json).
2. Posters, her words: "remove femboytv (nsfw, we don't need nsfw) but you can keep the other posters. We might need to
   make our own fork of lethalposters." The four femboytv poster packs and LethalPaintings (only they needed it) go to
   `removed`, so intakes skip them.
3. Her words: "create a sub category under ship looks for furniture, and move all the furniture there." The decor
   placement tools move from cosmetics-3d into ship-looks; tools/subsections.py sets the sub-section."""
import json

D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
P = json.load(open("data/packages.json", encoding="utf-8"))
have = {m["id"]: m for m in d["mods"]}

def to_core(i, why):
    if have[i]["section"] != "core":
        have[i]["section"] = "core"; have[i]["why_here"] = why; print("core +", i, "|", why)

for i in ["Evaisa/LethalLib", "Rune580/LethalCompany_InputUtils", "IAmBatby/LethalLevelLoader", "FlipMods/ReservedItemSlotCore"]:
    assert have[i]["downloads"] >= 10_000_000, i
    to_core(i, "Core essentials: 10M+ downloads (her rule, 2026-12-05).")
for m in [m for m in d["mods"] if m["section"] == "core" and m["downloads"] >= 10_000_000]:
    for dep in P.get(m["id"].replace("/", "-"), {}).get("deps") or []:
        i = dep.replace("-", "/", 1)
        if i in have and i != m["id"]:
            to_core(i, f"Core essentials: {m['title'] if m.get('title') else m['name']} (10M+ downloads, core) needs it (her rule, 2026-12-05).")

NSFW = ["femboytv/FemboysAndFirearms", "femboytv/LethalReynolds", "femboytv/BoykisserPosters", "femboytv/DeepRockPosters", "femboytv/LethalPaintings"]
gone = {x["id"] for x in d["removed"]}
for i in NSFW:
    if i in have:
        d["mods"].remove(have.pop(i))
    if i not in gone:
        d["removed"].append({"id": i, "why": "Removed 2026-12-05, her call: \"remove femboytv (nsfw, we don't need nsfw)\"" +
                             (" (LethalPaintings: only those packs needed it)." if i.endswith("LethalPaintings") else ".")})

for i in ["mattymatty/FurnitureLock", "mr_hat/BasedDecorPlacement"]:
    have[i]["section"] = "ship-looks"; have[i]["why_here"] = "Ship furniture placement."
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
