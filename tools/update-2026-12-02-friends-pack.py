"""One-off, 2026-12-02: hand placements after intaking the friends' pack (profile 2025.05.22.01, label friends-pack-2025-05)."""
import json
S = {
    "interiors": ["MonesMonesowicz/Abandoned_Cinema"],
    "interior-fixes": ["Sehelitar/HazardControl"],
    "cosmetics-3d": ["ItsJustAlex/PartyHats", "POTATOH/MoreCompanyCosmeticSorter"],
    "gear": ["Wataame/EternalFlashLights", "SlapItNow/LethalHands"],
    "monster-fixes": ["Wexop/RandomEnemiesSize"],
    "masked": ["CubeMathsTeam/Masked_Model_Replacement"],
    "hud": ["SHLUHA/minimapa_diman3012", "Yakka_Productions/LeadMeOut", "Ozone/Glow_Steps"],
    "after-death": ["ZetaArcade/SpectateEnemiesFork"],
    "quota": ["blink9803/AutoFlyToCompany", "LethalOrg/ProgressiveDeadline"],
    "performance": ["mrov/LightsOut"],
    "cosmetics-suits": ["nicolengo1/LegoYoda3DModel"],
}
WHY = {"Sehelitar/HazardControl": "About traps (mines, turrets): trap mods go in interior fixes.",
       "CubeMathsTeam/Masked_Model_Replacement": "Changes how masked enemies look."}
d = json.load(open("data/mods.json", encoding="utf-8"))
where = {i: s for s, ids in S.items() for i in ids}
for m in d["mods"]:
    if m["id"] in where:
        m["section"] = where[m["id"]]; m["why_here"] = WHY.get(m["id"], "")
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
def edit(path, a, b):
    t = open(path, encoding="utf-8").read()
    if b in t: return
    assert a in t, (path, a[:40]); open(path, "w", encoding="utf-8", newline="\n").write(t.replace(a, b, 1))
edit("tools/kinds.py", '''    "mr_hat/BasedDecorPlacement": TWEAK,''', '''    "mr_hat/BasedDecorPlacement": TWEAK, "SlapItNow/LethalHands": TWEAK, "Wataame/EternalFlashLights": TWEAK,
    "POTATOH/MoreCompanyCosmeticSorter": TWEAK, "CptDristyler/InsanityModV81": TWEAK, "LTGVE/VeryLateCompany": TWEAK,''')
print("ok")
