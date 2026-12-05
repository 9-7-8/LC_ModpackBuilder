"""python -I tools/update-2026-12-05-weather.py <search1.json> [search2.json ...]   (one-off, 2026-12-05)
Her ask (2026-12-05): "for modpack builder, we need a separate section for weather mods, and fill it in", and
"eclipse counts as weather, so anything that affects eclipse goes under weather".
Adds the "weather" section after moon-fixes, moves the weather mods already listed into it, and writes
intake-weather.json (+ -over.json, next to the first search file) with the popular missing ones for tools/intake.py."""
import json, os, sys

D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
if "weather" not in d["sections"]:
    d["sections"].insert(d["sections"].index("moon-fixes") + 1, "weather")

MOVE = {  # already listed
    "mrov/WeatherRegistry": "The weather library most weather mods need.",
    "mrov/WeatherTweaks": "", "Magic_Wesley/Wesleys_Weathers": "", "mrov/MrovWeathers": "", "Zigzag/LegendWeathers": "",
    "ironthumb/BetterFog": "Fog weather presets.", "Zigzag/Combined_Weathers_Toolkit": "", "DemonMae/Black_Fog_Weather": "",
    "ZetaArcade/WeatherInjector": "Which weathers each moon gets.", "rectorado/Kenjis_Weathers": "",
    "seechela/LethalElementsForky": "",
    "MillieTheSilly/SuperEclipse": "Every day eclipsed (her rule: eclipse counts as weather).",
}
# New: popular (about 20k+ downloads) weather and eclipse mods not on the list, 2026-12-05. Claude's picks.
NEW = {
    "stormytuna/EclipseOnly": "Every moon eclipsed (her rule: eclipse counts as weather).",
    "ironbean/MeteorShowerChance": "Meteor shower odds.",
    "WhiteSpike/Weather_Probe": "Change a moon's weather from the terminal.",
    "zeus1000/RealisticWeather": "Weather sounds.",
    "mrov/CompanyWeathers": "",
    "RobuxTRex/Weather_Gains": "Scrap value per weather.",
    "RoidVoid335/The_Boiled_Ambience": "The eclipse ambience sound (her rule: eclipse counts as weather).",
    "Ozzymods/DisableStormyWeather": "",
    "mr_hat/TemporalStorm": "",
    "Generic_GMD/Generic_Weathers": "",
}
have = {m["id"]: m for m in d["mods"]}
for i, why in MOVE.items():
    have[i]["section"] = "weather"; have[i]["why_here"] = why
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)

rows = {}
for f in sys.argv[1:]:
    for r in json.load(open(f, encoding="utf-8")):
        rows.setdefault(f'{r["namespace"]}/{r["name"]}', r)
missing = [i for i in NEW if i not in rows]
assert not missing, missing
out = os.path.dirname(sys.argv[1])
json.dump([rows[i] for i in NEW], open(os.path.join(out, "intake-weather.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump({i: ["weather", w] for i, w in NEW.items()}, open(os.path.join(out, "intake-weather-over.json"), "w", encoding="utf-8"), indent=1)
print("moved", len(MOVE), "; intake file has", len(NEW))
