"""python -I tools/update-2026-12-05-littlecompany.py   (one-off, 2026-12-05)
Her words (2026-12-05): "littlecompany probably needs to be under broad". LittleCompany changes player and enemy size,
adds a shrink ray and potions (gear), enemy behaviours and events: many parts of the game, so Broad."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
m = next(m for m in d["mods"] if m["id"] == "Toybox/LittleCompany")
m["section"] = "broad"; m["why_here"] = "Size changes for players and enemies, a shrink ray, potions, enemy behaviours and events (her call, 2026-12-05)."
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
