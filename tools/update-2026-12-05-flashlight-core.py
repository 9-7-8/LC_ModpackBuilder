"""python -I tools/update-2026-12-05-flashlight-core.py   (one-off, 2026-12-05)
Her words: "add reserved flashlight slot to the core mod list". It has 16M+ downloads, so it also meets her 10M rule.
Its only dependency, ReservedItemSlotCore, is already in core."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
for m in d["mods"]:
    if m["id"] == "FlipMods/ReservedFlashlightSlot":
        m["section"] = "core"; m["why_here"] = "Core essentials (her call, 2026-12-05; 16M+ downloads)."
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
