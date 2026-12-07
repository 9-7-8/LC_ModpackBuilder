"""python -I tools/update-2026-12-06-paintings.py   (one-off, 2026-12-06)
Her words (2026-12-06): "custom paintings shouldn't go with the cosmetics, because it goes in the ship".
CustomPaintings and the paintings pack made for it (MPLCPP, which depends on it) move to Ship looks, next to the
poster mods (sub-section ship-looks-main, set by subsections.py). Statuses are not changed."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
WHY = {
    "Boniato/CustomPaintings": "Ship looks (her words, 2026-12-06: \"custom paintings shouldn't go with the cosmetics, because it goes in the ship\").",
    "super_fucking_cool_and_badass_team/MPLCPP": "Ship looks with CustomPaintings, the mod it adds paintings to (her words, 2026-12-06: \"custom paintings [...] goes in the ship\").",
}
seen = set()
for m in d["mods"]:
    if m["id"] in WHY:
        m["section"] = "ship-looks"; m["why_here"] = WHY[m["id"]]; m.pop("subsection", None); seen.add(m["id"])
assert seen == set(WHY), set(WHY) - seen
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("moved:", sorted(seen))
