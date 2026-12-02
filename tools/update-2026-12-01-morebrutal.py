"""One-off, 2026-12-01: hand placements after the MoreBrutalLethalCompanyMain intake (tools/intake-pack.py places by category)."""
import json
REMOVE = {f"mod_divider/{x}": "A divider label inside a modpack, not a mod." for x in ("CONTENT", "CORE", "DEPENDENCIES", "EXTRA", "QOL")}
REMOVE["debit_card_debit/RuntimeIcons_BetterRotations"] = "Its page says it moved and should be uninstalled."
S = {
    "hud": ["DBJ/BetterScanVision", "MikuOreo/LCStatsTracker", "CTNOriginals/CrossHair", "Rminin/FinallyCorrectKeys", "s1ckboy/LethalHUD",
            "Toshizuno/HideNotifications", "Woecust/Immersive_Visor", "SysFAB/LCZoom", "TestAccount666/GoodItemScan", "Zaggy1024/TwoRadarMaps",
            "giosuel/ToiletPaperNormalizer", "Enova/LoadingTips", "XuXiaolan/ScannableLuck", "ButteryStancakes/LethalCompletionist"],
    "interior-fixes": ["Entity378/Lethal_Doors_Fixed", "TestAccount666/DoorBreach", "TestAccount666/MalfunctioningDoors", "MikuOreo/Fairer_Fire_Exits",
            "Tomatobird/InteriorFogConfig", "Tomatobird/MineshaftRescaler", "WaterGun/V70PoweredLights_Fix", "gamehog44/LethalRadiation",
            "lethal_coder/PizzaProbabilityUpdated"],
    "monster-fixes": ["SoftDiamond/LethalPresents", "TestAccount666/PoisonPuffer", "WhiteSpike/Maneater_Damage_Patch", "dopadream/BarberMaterialTweaks",
            "Terraformer9x/JesterDoorSlam", "vy/JesterFearEffects"],
    "kill-monsters": ["Lutschlon/EverythingCanDieAlternative", "chillosopher/DeathAnimations"],
    "moon-fixes": ["Tomatobird/CompanyMoonConfig", "WhiteSpike/Moon_Scrap_Limits_Patch", "Zigzag/Combined_Weathers_Toolkit", "dopadream/Atlas"],
    "gear": ["DiggC/CruiserImproved", "Lunxara/BetterLaddersFixed", "Hamunii/JetpackWarning", "dopadream/HexiShotgunTweaks", "taffyko/BetterSprayPaint",
            "Aspect/BetterSprayPaint_v80Fix", "AtomicStudio/Moved_Magnet_Switch"],
    "quota": ["WhiteSpike/Extend_Deadline", "seechela/Configurable_Quota"],
    "after-death": ["Fusition/BetterSpectate"],
    "broad": ["Dev1A3/LethalFixes", "mattymatty/LobbyControl", "mattymatty/Matty_Fixes_Experimental", "chuxiaaaa/ChuxiaFixes", "mr_hat/NicheTweaks",
            "lethal_coder/Advance_Features", "DiFFoZ/DiFFoZTweaks"],
    "performance": ["flerouwu/LC_FastStartup", "DiFFoZ/LethalPerformance", "chuxiaaaa/LethalError", "mattymatty/AdditionalNetworking"],
    "cosmetics-3d": ["Boniato/CustomPaintings", "seechela/CustomPosters", "darmuh/ShipColors"],
    "sounds": ["Ardie/Ardies_Ambient_Music"],
    "library": ["mr_hat/HatLib"],
    "other": ["quackandcheese/ToggleMute", "HQ_Team/abandonedcompanyassetsfork"],
}
d = json.load(open("data/mods.json", encoding="utf-8"))
where = {i: s for s, ids in S.items() for i in ids}
have = {m["id"] for m in d["mods"]}
missing = [i for i in where if i not in have]
for m in d["mods"]:
    if m["id"] in where: m["section"] = where[m["id"]]
known = {x["id"] for x in d.get("removed", [])}
for k, why in REMOVE.items():
    if k not in known: d.setdefault("removed", []).append({"id": k, "why": why})
d["mods"] = [m for m in d["mods"] if m["id"] not in REMOVE]
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("placed", len(where) - len(missing), "| not on list:", missing)
