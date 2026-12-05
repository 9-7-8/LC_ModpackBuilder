"""python -I tools/update-2026-12-05-hud-subs.py <fov.json> <resolution.json>   (one-off, 2026-12-05)
Her words (2026-12-05): "VR + ultrawide mods (plus any other display mods) go in a subcategory under HUD labeled Display"
and "also create a sub category for loading screen mods" (read as under HUD too). Moves those mods into hud
(tools/subsections.py sets the sub-section) and writes intake-display.json (+ -over.json) next to the first search
file: the popular display mods (100k+ downloads) that weren't listed."""
import json, os, sys
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
MOVE = {
    "LethalCompanyModding/LCUltrawide_Community": "Display: ultrawide screens.",
    "DaXcess/LethalCompanyVR": "Display: play in VR.",
    "Bertogim/LoadingScreen": "Loading screen: the start-up loading screen.",
    "chuxiaaaa/LoadingInfo": "Loading screen: who hasn't finished loading.",
    "Darkbrewery/Emblem": "Loading screen: title and loading screen looks.",
}
for m in d["mods"]:
    if m["id"] in MOVE:
        m["section"] = "hud"; m["why_here"] = MOVE[m["id"]]
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
NEW = {"Rozebud/FOV_Adjust": "Display: field of view.", "Rumi/FixCameraResolution": "Display: camera resolution.",
       "nodelll/kruumys_FixResolution": "Display: renders at your screen's resolution."}
rows = {}
for f in sys.argv[1:]:
    for r in json.load(open(f, encoding="utf-8")):
        rows.setdefault(f'{r["namespace"]}/{r["name"]}', r)
out = os.path.dirname(sys.argv[1])
json.dump([rows[i] for i in NEW], open(os.path.join(out, "intake-display.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump({i: ["hud", w] for i, w in NEW.items()}, open(os.path.join(out, "intake-display-over.json"), "w", encoding="utf-8"), indent=1)
