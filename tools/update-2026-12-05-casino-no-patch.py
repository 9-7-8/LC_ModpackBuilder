"""python -I tools/update-2026-12-05-casino-no-patch.py   (one-off, 2026-12-05, QUEUE 5ca)
Modpack Harmonizer 0.1.6 fixes Lethal Casino on v81 (main-menu check and roulette bet list). Checked in a one-player
run 2026-12-05 (Lethal Casino 1.1.3 + Modpack Harmonizer 0.1.6 release, no Casino v81 Patch): 0 errors, a bet of 40
on 7 placed at the Company's roulette and shown on the HUD. The Harmonizer is ticked for everyone by default, so picking
Lethal Casino no longer adds lethal_coder's Casino_v81_Patch."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
for m in d["mods"]:
    if m["id"] == "mrgrm7/LethalCasino":
        m["auto_add"] = [x for x in m.get("auto_add") or [] if x != "lethal_coder/Casino_v81_Patch"]
        if not m["auto_add"]: m.pop("auto_add")
        m.pop("needs_patch", None)
        m["tested"] = {"level": "solo", "how": "2026-12-05: with Modpack Harmonizer 0.1.6 and no Casino v81 Patch: 0 errors, a roulette bet placed and shown"}
    if m["id"] == "lethal_coder/Casino_v81_Patch":
        m["why_here"] = "Not needed any more: Modpack Harmonizer 0.1.6 fixes Lethal Casino (no longer added with it)."
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
