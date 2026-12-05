"""python -I tools/update-2026-12-05-blink.py   (one-off, 2026-12-05)
Her words (2026-12-05): "blinking mechanics don't technically count as SCP mods, and should go into a normal category".
The blinking mods make you blink, and the Coilhead moves while your eyes are shut: Monster fixes (changes to a monster
already in the game). Still tagged POP CULTURE (vibes.py POP): the idea comes from SCP: Containment Breach."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
for m in d["mods"]:
    if m["id"] in ("Orion/DontBlink", "CptDristyler/DontBlinkV81"):
        m["section"] = "monster-fixes"
        m["why_here"] = "A blinking mechanic: Coilheads move while your eyes are shut (out of SCP, her call, 2026-12-05)."
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
