"""python -I tools/kinds.py
Sets `kind` on every mod: ["content"], ["tweak"] or both (her rule, 2026-12-01). Content = adds things (moons,
monsters, items, suits, sounds); tweak = changes how the game works. Section defaults, then per-mod exceptions.
derive.py turns `kind` into the first tags. Libraries count as tweaks: they add nothing you see, and every mod needs a tag."""
import json

DEFAULT = {
    "core": ["tweak"], "weather": ["content"], "ship-tweaks": ["tweak"], "scrap-storage": ["tweak"], "brutal-company": ["tweak"],
    "moons": ["content"], "interiors": ["content"], "new-monsters": ["content"], "scp": ["content"], "mascot-horror": ["content"], "unreal": ["content"], "oneshot-deltarune": ["content"], "minecraft": ["content"],
    "model-replacers": ["content"], "enemy-reskins": ["content"], "cosmetics-3d": ["content"], "cosmetics-suits": ["content"], "ship-looks": ["content"], "scrap": ["content"],
    "gear": ["tweak"], "sounds": ["content"], "boombox": ["content"], "emotes": ["content"],
    "moon-fixes": ["tweak"], "random-route": ["tweak"], "interior-fixes": ["tweak"], "monster-fixes": ["tweak"], "masked": ["tweak"],
    "kill-monsters": ["tweak"], "fired-team-wipe": ["tweak"], "game-modes": ["tweak"], "after-death": ["tweak"], "coroner": ["tweak"], "quota": ["tweak"],
    "hud": ["tweak"], "scan": ["tweak"], "performance": ["tweak"], "library": ["tweak"], "other": ["tweak"],
    "late-game": ["content", "tweak"], "broad": ["content", "tweak"],
}
BOTH, TWEAK, CONTENT = ["content", "tweak"], ["tweak"], ["content"]
EXCEPT = {
    # both: they add things and change how the game plays
    "malco/Lategame_Upgrades": BOTH, "mrgrm7/LethalCasino": BOTH, "loaforc/FacilityMeltdown": BOTH,
    "9_7_8/SellBodiesFixed_v81_Fork": BOTH, "9_7_8/CrewExpendable": BOTH, "doggosuki/Huntdown": BOTH, "Zehs/ToilHead": BOTH, "IntegrityChaos/Diversity": BOTH,
    "notnotnotswipez/MoreCompany": BOTH, "slayer6409/Emergency_Dice_Updated": BOTH, "DrinkableWater/Brutal_Company_Minus": BOTH, "SoftDiamond/BrutalCompanyMinusExtraReborn": BOTH, "DerplingDevelopments/SavageCompany": BOTH, "funO/Chaotic_Company": BOTH, "Sculas/BrutalCompanyAdditions": BOTH, "mr_hat/BCMERMoreEvents": BOTH, "SoftDiamond/BCMERDice": BOTH,
    "Skeleton_Studios/Welcome_To_Ooblterra": CONTENT, "NiceHairs/Symbiosis": TWEAK, "slayer6409/NightOfTheLivingMimic": BOTH,
    "ScienceBird/MoreCupboards": CONTENT,   # storage furniture in scrap-storage (2026-12-06)
    "Luck/LuckReservedBoombox": TWEAK, "Luck/LuckReservedPersonalBoombox": TWEAK, "DeathWrench/ReservedBoomboxSlot": TWEAK,  # boombox (2026-12-07)
    "CodeEnder/Custom_Boombox_Fix": TWEAK, "FutureSavior/Boombox_Sync_Fix": TWEAK,  # boombox libraries/fixes (2026-12-07)
    "Dio93/DuckMod": CONTENT,   # a pet duck (friends pack row, 2026-12-06)
    # tweak-only in content sections
    "MegaPiggy/BuyableShotgun": TWEAK, "MegaPiggy/BuyableShotgunShells": TWEAK, "Renegades/FlashlightToggle": TWEAK,
    "Renegades/WalkieUse": TWEAK, "Hardy/LCMaxSoundsFix": TWEAK, "Steven/Custom_Boombox_Music": TWEAK,
    "KoderTeh/Boombox_Controller": TWEAK, "KlutzyBubbles/BetterEmotes": TWEAK, "Hexnet111/SuitSaver": TWEAK,
    "BatTeam/LethalFashion": TWEAK, "x753/More_Suits": BOTH, "Verity/TooManySuits": TWEAK,
    "Crafty/LunarConfig": TWEAK, "ShaosilGaming/GeneralImprovements": TWEAK,
    # content in tweak sections
    "ButteryStancakes/MeleeFixes": TWEAK, "CTMods/KarmaForBeingAnnoying": TWEAK, "Entity378/BuyableShotgunPlus": TWEAK,
    "Hypick/BetterShotgun": TWEAK, "Entity378/HexiBetterShotgunFixed": TWEAK, "4902/Cruiser_Additions": TWEAK,
    "RedCrowbar/BuffedPresents": TWEAK, "Lega/CursedScraps": BOTH, "Toybox/LittleCompany": BOTH, "Electric131/OuijaBoard": BOTH,
    "Yoshify/DiscJockey": TWEAK, "kerotein/YPlayBoombox": TWEAK, "Alice/YourOwnPersonalBoombox": BOTH,
    "necrowing/DramaMask": BOTH, "SalakStudios/BetterShotgunShells": BOTH,
    "Kaza/GamblingMachineAtTheCompanyFork": BOTH, "InfectedCompany/InfectedCompany": BOTH, "Um_no/QualityCompany": TWEAK,
    "GuysNight/Balanced_Items": TWEAK, "zMods/DynamicScrapsAmount": TWEAK, "Spantle/BidenSoda": CONTENT,
    "DaXcess/LethalCompanyVR": TWEAK, "kerotein/TeleporterItems": TWEAK, "RKC/MoreItems": BOTH,
    "XuXiaolan/CodeRebirth": BOTH, "HQ_Team/LethalThingsReloaded": CONTENT, "zealsprince/Malfunctions": BOTH,
    "coderCleric/Poltergeist": BOTH, "Tubbbe/Mystery_Button": CONTENT, "IntegrityChaos/Frailty": BOTH,
    "FlipMods/MoreBlood": CONTENT, "Snowlance/LethalWashing": TWEAK, "KawaiiBone/Remnants": BOTH, "Zaggy1024/OpenBodyCams": BOTH, "quackandcheese/MirrorDecor": CONTENT,
    "mr_hat/BasedDecorPlacement": TWEAK, "mattymatty/FurnitureLock": TWEAK, "SlapItNow/LethalHands": TWEAK, "Wataame/EternalFlashLights": TWEAK,
    "POTATOH/MoreCompanyCosmeticSorter": TWEAK, "CptDristyler/InsanityModV81": TWEAK, "LTGVE/VeryLateCompany": TWEAK,
    # weather is content by default (new weathers, 2026-12-05); these change how weather works
    "mrov/WeatherRegistry": TWEAK, "mrov/WeatherTweaks": TWEAK, "ironthumb/BetterFog": TWEAK, "Zigzag/Combined_Weathers_Toolkit": BOTH,
    "ZetaArcade/WeatherInjector": TWEAK, "MillieTheSilly/SuperEclipse": TWEAK, "stormytuna/EclipseOnly": TWEAK,
    "ironbean/MeteorShowerChance": TWEAK, "WhiteSpike/Weather_Probe": TWEAK, "RobuxTRex/Weather_Gains": TWEAK,
    "Ozzymods/DisableStormyWeather": TWEAK,
    "RetrOxide/Cruiser_Radio_Classics": CONTENT, "MamboDancer/MobDrops": BOTH, "HQ_Team/abandonedcompanyassetsfork": CONTENT, "WhiteSpike/Lategame_Company_Cruiser_Upgrades": BOTH,
    # gear is tweaks by default (2026-12-02); these add new gear
    "9_7_8/PegasusInAJar": CONTENT, "Scoops/LethalPhones": CONTENT, "Flof/MemeSoundboard": CONTENT, "WhiteSpike/Shopping_Cart": CONTENT,
    "Jordo/BombCollar": CONTENT, "eXish/Batteries": CONTENT, "WhiteSpike/Wheelbarrow": CONTENT, "DuskWise/WiseWeapons": CONTENT,
    "MissileMann/EliteFlashlight": CONTENT, "DuskWise/DeadlyShotgun": CONTENT, "dopadream/Motion_Tracker_V3": CONTENT, "consequential/Oxygen": BOTH,
    "Scandal/Vandal_Electronics_Scanvan": CONTENT, "DevEisia/PiggyVarietyModFixed": CONTENT,
    "ButteryStancakes/ArtificeBlizzard": TWEAK, "Absolute_Lambda/Lambda_ExtraCoronerMessages": CONTENT, "Generic_GMD/Generic_Gordion_Overhaul": BOTH,
}
d = json.load(open("data/mods.json", encoding="utf-8"))
missing = []
for m in d["mods"]:
    k = EXCEPT.get(m["id"]) or DEFAULT.get(m["section"])
    if not k: missing.append(m["id"]); continue
    m["kind"] = k
assert not missing, missing
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
import collections
print(collections.Counter("+".join(m["kind"]) for m in d["mods"]))
