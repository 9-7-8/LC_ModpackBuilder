"""python -I tools/update-2026-12-05-brutal-split.py   (one-off, 2026-12-05, QUEUE 5e)
Brutal Company Minus Extra Reborn Current Events Command 1.0.1 hard-depends (BepInDependency) on LobbyCompatibility,
StaticNetcodeLib and TerminalApi but its Thunderstore manifest lists only Extra Reborn, so BepInEx refused to load it
in the 2026-12-05 smoke test. Picking it now also adds the three."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
for m in d["mods"]:
    if m["id"] == "Bknibb/BrutalCompanyMinusExtraRebornCurrentEventsCommand":
        m["auto_add"] = sorted(set(m.get("auto_add") or []) | {"BMX/LobbyCompatibility", "xilophor/StaticNetcodeLib", "NotAtomicBomb/TerminalApi"})
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
