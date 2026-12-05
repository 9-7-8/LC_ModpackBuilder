"""python -I tools/update-2026-12-05-core.py   (one-off, 2026-12-05)
Her ask (2026-12-05): "modpack manager, at the top, should have a section labeled "core essentials" with a curated list
of mods which most people should be running: lethalconfig, bepin, coroner, more company, modpack harmonizer, and LGU.
[...] This is also the core mods we will test all of our mods against, and make sure they all work. Like, these are the
mods we're assuming everyone is running."
A row lives in one section only (the page has no way to show it twice), so these move to the new top section "core".
Other candidates wait for her call (CORE below is the whole list; add to it only on her say)."""
import json

CORE = ["BepInEx/BepInExPack", "AinaVT/LethalConfig", "EliteMasterEric/Coroner", "notnotnotswipez/MoreCompany",
        "9_7_8/Modpack_Harmonizer", "malco/Lategame_Upgrades"]
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
if "core" not in d["sections"]:
    d["sections"].insert(0, "core")
have = {m["id"]: m for m in d["mods"]}
for i in CORE:
    have[i]["section"] = "core"
    have[i]["why_here"] = "Core essentials (her list, 2026-12-05)."
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("core:", CORE)
