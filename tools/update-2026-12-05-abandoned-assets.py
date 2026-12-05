"""python -I tools/update-2026-12-05-abandoned-assets.py   (one-off, 2026-12-05)
Her words (2026-12-05): "this likely should go under gear. [abandonedcompanyassetsfork] check it". Its README: worn
versions of store gear (flashlights, walkie, candle, glowsticks, flares, lighter...) found in the facility or bought:
new gear, so Gear > New gear (content)."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
m = next(m for m in d["mods"] if m["id"] == "HQ_Team/abandonedcompanyassetsfork")
m["section"] = "gear"; m["why_here"] = "Worn versions of store gear and new light tools, found in the facility or bought (her call, 2026-12-05)."
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
