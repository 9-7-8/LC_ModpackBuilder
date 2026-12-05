"""python -I tools/audited.py
Her rule (2026-12-05): "Make a note of every mod you've audited, and after you audit a mod, update its description on
the modpack builder page to state what it does uniquely compared to all the others in its category".
AUDITS lists every supersede/redundancy audit; AUDITED gives each mod it checked a line on what it does that no other
mod in its section/sub-section does (Claude's reading, from READMEs and, where noted, decompiled code). The page shows
the line under the row and marks the row "audited". Run after supersede.py, before derive.py."""
import json

AUDITS = {   # key: (date, what was audited, where the notes are)
    "firing": ("2026-12-05", "Fired / team wipe section (QUEUE 5bh)", "../modpack-builder-firing-audit-2026-12-05.md (local)"),
    "apparatus": ("2026-12-05", "Facility Meltdown vs Lethal Radiation (QUEUE 5bl)", "../modpack-builder-firing-audit-2026-12-05.md (local)"),
}

AUDITED = {   # id: (audit key, unique line)
    # firing (fired-team-wipe)
    "RaspberryProgramming/NoDeathDespawn": ("firing", "Nothing beyond Keep Scrap: the same patch, without Keep Scrap's stats-screen and game-over text fixes."),
    "Dammsugare/KeepScrap": ("firing", "Keeps all scrap on a wipe and also fixes the end-of-round stats and the game-over text."),
    "guy7cc/LCNoPropsLost": ("firing", "Nothing beyond Keep Scrap: the same result, done as a transpiler."),
    "MrHydralisk/SaveOurLoot": ("firing", "The only configurable one: save-all chance, per-item chance, value-based saving, belt bags and the cruiser, optional hoarding-bug theft."),
    "ascendtv/ScrapLossBalancer": ("firing", "The only one that scales the loss with the number of players (12.5% of value per player)."),
    "ButteryStancakes/SafeSoloScrap": ("firing", "The only one that keeps exactly the scrap you had before that day (only the day's finds are lost)."),
    "neahyu_friends/PreventLoosingScrap": ("firing", "Nothing beyond Save Our Loot: its one setting is Save Our Loot's per-item chance."),
    "PixL/KeepFurniture": ("firing", "Nothing beyond Keep Unlocks: furniture and upgrades, which Keep Unlocks also keeps."),
    "ButteryStancakes/KeepUnlocks": ("firing", "The only one about getting fired: keeps suits, furniture and/or ship upgrades when the run resets."),
    "Snowlance/LethalWashing": ("firing", "A washing machine that turns scrap into coins; only 0-value items survive a wipe."),
    "WhiteSpike/Scrap_Insurance": ("firing", "The only one you buy: insurance at the terminal for the next landing."),
    "KawaiiBone/Remnants": ("firing", "Not a keep-scrap mod: bodies of earlier crews and store items found as scrap on moons."),
    "TheWilczur/CupboardWipeProtection": ("firing", "The only one that keeps just what's in the ship cupboard, with value limits."),
    "Rudeman/SimpleTeamLives": ("firing", "The only one with shared team lives (off by default); keeps the ship's scrap on a wipe."),
    # apparatus (interior-fixes > apparatus)
    "loaforc/FacilityMeltdown": ("apparatus", "A 2-minute meltdown and explosion after the apparatus is pulled, with a Geiger counter."),
    "gamehog44/LethalRadiation": ("apparatus", "Damage every hour and screen blur inside after the apparatus is pulled, and it sets the apparatus value."),
    "lethal_coder/PizzaProbabilityUpdated": ("apparatus", "An add-on for Facility Meltdown: a per-moon chance of the meltdown."),
}

if __name__ == "__main__":
    D = "data/mods.json"
    d = json.load(open(D, encoding="utf-8"))
    by = {m["id"]: m for m in d["mods"]}
    for m in d["mods"]:
        m.pop("audited", None); m.pop("unique", None)
    missing = []
    for mid, (key, line) in AUDITED.items():
        if mid not in by: missing.append(mid); continue
        date, what, _ = AUDITS[key]
        by[mid]["audited"] = f"{date}: {what}"; by[mid]["unique"] = line
    json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    print(f"audited: {len(AUDITED) - len(missing)} rows", "| not on the list:", missing)
