"""python -I tools/add-deps.py
Her rule (2026-12-01): every dependency of a listed mod is on the list too, so ticking a mod can tick everything it needs.
Adds each missing package from data/packages.json (run fetch-sizes.py first). Default section: library; PLACE for the rest.
Packages we never want as rows (rejected or superseded uploads) are in SKIP."""
import json, time, urllib.request
UA = {"User-Agent": "mod-list-script"}
SKIP = {"9_7_8-Diversity_v81_Fork": "Our rejected Diversity re-upload; replaced by the Diversity v81 Patch.",
        "lethal_coder-Casino_v81_Patch": "Added automatically with LethalCasino (auto_add)."}
PLACE = {
    "Nips-Brutal_Company_Plus": ("brutal-company", "Brutal Company Plus (deprecated by its author); Brutal Company Additions needs it."),
    "AuroraBytes-Scopophobia": ("scp", "Adds Shy Guy (SCP-096)."),
    "Nikki-USC_Vortex": ("moons", ""),
    "Magic_Wesley-Decrepit_Store": ("interiors", ""),
    "Magic_Wesley-Wesleys_Weathers": ("weather", "Five new weathers."),
    "ButteryStancakes-ButteryFixes": ("broad", "Many fixes for the base game."),
    "ButteryStancakes-ButteRyBalance": ("broad", "Balance changes across the game."),
    "ButteryStancakes-JetpackFixes": ("gear", "Jetpack fixes."),
    "ButteryStancakes-WeedKillerFixes": ("gear", "Weed killer fixes."),
    "ButteryStancakes-SpawnCycleFixes": ("monster-fixes", "Fixes monster spawn cycles."),
    "ButteryStancakes-VentSpawnFix": ("monster-fixes", "Fixes monsters spawning from vents."),
    "Dev1A3-YesFox": ("monster-fixes", "The Kidnapper Fox."),
    "Zaggy1024-SmartEnemyPathfinding": ("monster-fixes", "Smarter monster pathfinding."),
    "VirusTLNR-MaskedInvisFix": ("masked", "Fixes invisible Masked on v81."),
    "DiFFoZ-CompanyCruiserFix": ("gear", "Cruiser fixes."),
    "AMRV-ConfigurableCompany": ("broad", "Configure much of the game."),
    "Scandal-Scandals_Tweaks": ("broad", ""),
    "score-MiscFixes": ("other", "Small fixes."),
    "WhiteSpike-Moon_Day_Speed_Multiplier_Patcher": ("moon-fixes", "Day length per moon."),
    "loaforc-loaforcsSoundAPI_LethalCompany": ("library", "The original; our v81 fork (also listed) replaces it when both are installed."),
}
d = json.load(open("data/mods.json", encoding="utf-8"))
pk = json.load(open("data/packages.json", encoding="utf-8"))
ids = {m["id"].replace("/", "-", 1) for m in d["mods"]}
added = []
for key, v in sorted(pk.items()):
    if key in ids or key in SKIP or not v: continue
    ns, nm = key.split("-", 1)
    dl = 0
    try:
        res = json.load(urllib.request.urlopen(urllib.request.Request(
            f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?q={nm}&page=1", headers=UA), timeout=60))["results"]
        r = next((x for x in res if x["namespace"] == ns and x["name"] == nm), None)
        dl = r["download_count"] if r else 0
    except Exception as e:
        print("no downloads for", key, e)
    time.sleep(0.4)
    section, why = PLACE.get(key, ("library", ""))
    d["mods"].append({"id": f"{ns}/{nm}", "namespace": ns, "name": nm, "description": v.get("description", ""),
        "downloads": dl, "last_updated": v.get("updated", ""), "icon": v.get("icon", ""), "thunderstore_tags": [],
        "sources": ["dependency"], "section": section, "why_here": why or "Needed by mods on this list.",
        "status": "untested", "notes": "", "pre_v81": v.get("updated", "") < d["v81_cutoff"], "test_flags": [],
        **({"deprecated": True} if v.get("deprecated") else {})})
    added.append(key)
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print(len(added), "added")
