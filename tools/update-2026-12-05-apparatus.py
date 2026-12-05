"""python -I tools/update-2026-12-05-apparatus.py   (one-off, 2026-12-05)
Her words (2026-12-05) on Facility Meltdown vs Lethal Radiation: "keep both, but create a new "aparatus" category, and
note the differences between the mods." The apparatus mods sit in interior-fixes; tools/subsections.py puts them in
its "apparatus" sub-section. Each row's why_here says how it differs (from their READMEs, 2026-12-05).
SCP apparatus music stays in SCP (franchise rule); general sound packs stay in sounds."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
WHY = {
    "loaforc/FacilityMeltdown": "Pulling the apparatus starts a 2-minute meltdown, then the facility explodes; adds a Geiger counter and a \"reactor health\" terminal command. Unlike Lethal Radiation: no hourly damage or blur.",
    "gamehog44/LethalRadiation": "Pulling the apparatus irradiates the facility: damage every hour to everyone inside (rising each hour), screen blur, a warning on the doors; sets the apparatus value. Unlike Facility Meltdown: no countdown or explosion.",
    "lethal_coder/PizzaProbabilityUpdated": "Add-on for Facility Meltdown: a per-moon chance that a meltdown happens, and better PizzaTowerEscapeMusic support.",
}
for m in d["mods"]:
    if m["id"] in WHY:
        assert m["section"] == "interior-fixes", m["id"]
        m["why_here"] = WHY[m["id"]]
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
