"""One-off, 2026-12-02: hand placements after the LEPE CORE intake."""
import json
S = {
    "scrap": ["Tubbbe/Mystery_Button"],
    "monster-fixes": ["dragonmcmx/AudibleHydraulics"],
    "performance": ["4902/No_Console_Spam"],
    "quota": ["Azx/LethalCasinoAtmFix", "confusingus/LethalCasinoTweaks", "lethal_coder/Casino_v81_Patch"],
    "hud": ["DaXcess/NoMoreCompanyLogo", "ZaboomafooW/BetterLoadingScreen", "taffyko/NameplateTweaks"],
    "broad": ["SimonTendo/LCLocalFixes", "XuXiaolan/CodeRebirth", "mattymatty/Matty_Fixes", "HQ_Team/LethalThingsReloaded"],
    "late-game": ["WhiteSpike/Lategame_Company_Cruiser_Upgrades"],
    "interior-fixes": ["Zehs/ImmersiveEntrance"],
    "after-death": ["coderCleric/Poltergeist"],
    "moon-fixes": ["fiufki/Orbits"],
    "gear": ["MINE9289/BetterSprayPaintForkColors"],
    "other": ["seechela/First_Person_View"],
}
WHY = {"lethal_coder/Casino_v81_Patch": "Added automatically when you pick LethalCasino.",
       "XuXiaolan/CodeRebirth": "A content expansion: a moon, monsters, weathers, items and more.",
       "coderCleric/Poltergeist": "The dead roam as ghosts and can interact with things."}
d = json.load(open("data/mods.json", encoding="utf-8"))
where = {i: s for s, ids in S.items() for i in ids}
for m in d["mods"]:
    if m["id"] in where: m["section"] = where[m["id"]]
    if m["id"] in WHY: m["why_here"] = WHY[m["id"]]
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
def edit(path, a, b):
    t = open(path, encoding="utf-8").read(); assert a in t, (path, a[:40]); open(path, "w", encoding="utf-8", newline="\n").write(t.replace(a, b, 1))
edit("tools/kinds.py", '''    "FlipMods/MoreBlood": CONTENT,''', '''    "XuXiaolan/CodeRebirth": BOTH, "HQ_Team/LethalThingsReloaded": CONTENT, "zealsprince/Malfunctions": BOTH,
    "coderCleric/Poltergeist": BOTH, "Tubbbe/Mystery_Button": CONTENT, "IntegrityChaos/Frailty": BOTH,
    "FlipMods/MoreBlood": CONTENT,''')
edit("tools/vibes.py", '''    "Juustiiin/DIO_Thumper",''', '''    "Tubbbe/Mystery_Button", "SimonTendo/LCLegDayMod", "Generic_GMD/Blue",
    "Juustiiin/DIO_Thumper",''')
print("ok")
