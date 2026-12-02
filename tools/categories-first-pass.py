"""Turns a Thunderstore top-downloads dump (from fetch_top.py) into data/mods.json.

First pass, 2026-12-01: the top 100 most-downloaded Lethal Company packages,
skipping anything Thunderstore tags as a modpack. Categories are Claude's first
guesses; every mod starts as "untested".

Usage: python -I tools/categories-first-pass.py <top.json> data/mods.json
"""
import json, sys

SECTIONS = [
    "moons", "interiors", "monsters", "cosmetics-3d", "cosmetics-suits",
    "fired-team-wipe", "after-death", "quota", "scrap", "gear", "hud",
    "late-game", "library", "other",
]

CAT = {
    "BepInEx/BepInExPack": "library",
    "ebkr/r2modman": "other",
    "notnotnotswipez/MoreCompany": "other",
    "Evaisa/LethalLib": "library",
    "FlipMods/ReservedItemSlotCore": "library",
    "Rune580/LethalCompany_InputUtils": "library",
    "FlipMods/TooManyEmotes": "other",
    "x753/More_Suits": "cosmetics-suits",
    "FlipMods/ReservedFlashlightSlot": "hud",
    "x753/Mimics": "monsters",
    "IAmBatby/LethalLevelLoader": "library",
    "FlipMods/ReservedWalkieSlot": "hud",
    "malco/Lategame_Upgrades": "late-game",
    "Evaisa/HookGenPatcher": "library",
    "BunyaPineTree/ModelReplacementAPI": "library",
    "loaforc/loaforcsSoundAPI": "library",
    "sunnobunno/YippeeMod": "other",
    "AinaVT/LethalConfig": "library",
    "Hamunii/DetourContext_Dispose_Fix": "library",
    "Hamunii/AutoHookGenPatcher": "library",
    "Verity/TooManySuits": "cosmetics-suits",
    "Gemumoddo/LethalEmotesAPI": "library",
    "Evaisa/FixPluginTypesSerialization": "library",
    "EliteMasterEric/Coroner": "after-death",
    "MonoDetour/MonoDetour": "library",
    "MonoDetour/MonoDetour_BepInEx_5": "library",
    "xilophor/LethalNetworkAPI": "library",
    "FlipMods/BetterStamina": "other",
    "NotAtomicBomb/TerminalApi": "library",
    "AudioKnight/StarlancerAIFix": "monsters",
    "qwbarch/Mirage": "monsters",
    "fumiko/CullFactory": "other",
    "Jordo/NeedyCats": "scrap",
    "AllToasters/SpectateEnemies": "after-death",
    "Lordfirespeed/OdinSerializer": "library",
    "FlipMods/HotbarPlus": "hud",
    "TwinDimensionalProductions/CoilHeadStare": "monsters",
    "sfDesat/Orion": "moons",
    "Hardy/LCMaxSoundsFix": "other",
    "MegaPiggy/BuyableShotgunShells": "gear",
    "Renegades/FlashlightToggle": "gear",
    "Sigurd/CSync": "library",
    "MaxWasUnavailable/LethalModDataLib": "library",
    "JacobG5/JLL": "library",
    "loaforc/FacilityMeltdown": "other",
    "MegaPiggy/BuyableShotgun": "gear",
    "KoderTeh/Boombox_Controller": "gear",
    "ButteryStancakes/EnemySoundFixes": "monsters",
    "sfDesat/Aquatis": "moons",
    "FlipMods/FasterItemDropship": "other",
    "mrgrm7/LethalCasino": "quota",
    "PopleZoo/BetterItemScan": "hud",
    "LethalResonance/LETHALRESONANCE": "other",
    "KlutzyBubbles/BetterEmotes": "other",
    "Gemumoddo/BadAssCompany": "other",
    "WhiteSpike/Interactive_Terminal_API": "library",
    "mrov/MrovLib": "library",
    "Hexnet111/SuitSaver": "cosmetics-suits",
    "Renegades/WalkieUse": "gear",
    "Zaggy1024/OpenBodyCams": "other",
    "KayNetsua/E_Gypt_Moon": "moons",
    "Pooble/LCBetterSaves": "other",
    "Zaggy1024/PathfindingLagFix": "other",
    "willis81808/LethalSettings": "library",
    "Zingar/SecretLabs": "moons",
    "TheFluff/FairAI": "monsters",
    "ShaosilGaming/GeneralImprovements": "other",
    "Magic_Wesley/Wesleys_Moons": "moons",
    "Bobbie/NAudio": "library",
    "Zingar/Atlas_Abyss": "moons",
    "Magic_Wesley/WesleysInteriors": "interiors",
    "FlipMods/MoreBlood": "other",
    "matsuura/HealthMetrics": "hud",
    "Entity378/SellBodiesFixed": "scrap",
    "xilophor/StaticNetcodeLib": "library",
    "IntegrityChaos/Diversity": "monsters",
    "qwbarch/MirageCore": "library",
    "mattymatty/AsyncLoggers": "other",
    "Vulf/GokuBracken": "cosmetics-3d",
    "Steven/Custom_Boombox_Music": "other",
    "quackandcheese/MirrorDecor": "cosmetics-3d",
    "ButteryStancakes/MaskFixes": "monsters",
    "Alice/DungeonGenerationPlus": "library",
    "Kittenji/Herobrine": "monsters",
    "mrov/WeatherRegistry": "library",
    "Zaggy1024/PathfindingLib": "library",
    "FutureSavior/Hold_Scan_Button": "hud",
    "TeamXiaolan/DawnLib": "library",
    "BatTeam/LethalFashion": "cosmetics-suits",
    "zealsprince/Locker": "monsters",
    "Yorimor/CustomStoryLogs": "library",
    "OrtonLongGaming/FreddyBracken": "cosmetics-3d",
    "Bobbie/UniTask": "library",
    "Alice/ScarletDevilMansion": "interiors",
    "HGG/JigglePhysicsPlugin": "library",
    "mrov/TerminalFormatter": "hud",
    "EladNLG/EladsHUD": "hud",
    "DiFFoZ/BepInEx_Faster_Load_AssetBundles_Patcher": "other",
    "IntegrityChaos/LCCutscene": "library",
    "sunnobunno/LandMineFartReverb": "other",
}

# Claude's short reasons where the section isn't obvious from the name.
WHY = {
    "ebkr/r2modman": "The mod manager app itself, not something that goes in the pack.",
    "notnotnotswipez/MoreCompany": "Bigger lobbies; also has its own cosmetics.",
    "FlipMods/TooManyEmotes": "Emotes (no emotes section yet).",
    "AudioKnight/StarlancerAIFix": "Fixes how modded enemies pick inside/outside AI.",
    "ButteryStancakes/EnemySoundFixes": "Bug fixes for enemy sounds.",
    "ButteryStancakes/MaskFixes": "Bug fixes for masks and Masked.",
    "loaforc/FacilityMeltdown": "Apparatus event: pulling it starts a meltdown.",
    "mrgrm7/LethalCasino": "Gambling scrap for money, so it changes how quota gets met.",
    "Zaggy1024/OpenBodyCams": "Ship monitor body cam.",
    "Vulf/GokuBracken": "Replaces a monster's model.",
    "OrtonLongGaming/FreddyBracken": "Replaces a monster's model.",
    "quackandcheese/MirrorDecor": "Ship decoration.",
    "Alice/ScarletDevilMansion": "Interior; its page also lists items, monsters and moons tags.",
    "Magic_Wesley/Wesleys_Moons": "Moons plus a progression story mode.",
    "KoderTeh/Boombox_Controller": "Boombox music from a link.",
    "ShaosilGaming/GeneralImprovements": "Many fixes and QoL bits, some of them HUD.",
}

def main(src, dst):
    rows = json.load(open(src, encoding="utf-8"))
    mods, skipped = [], []
    for r in rows:
        key = f'{r["namespace"]}/{r["name"]}'
        if r["modpack"]:
            skipped.append(key)
            continue
        if len(mods) == 100:
            break
        mods.append({
            "id": key,
            "namespace": r["namespace"],
            "name": r["name"],
            "description": r["description"],
            "downloads": r["downloads"],
            "last_updated": r["last_updated"][:10],
            "icon": r["icon"],
            "thunderstore_tags": [c for c in r["categories"] if c not in ("mods", "bepinex")],
            "rank": len(mods) + 1,
            "section": CAT[key],
            "why_here": WHY.get(key, ""),
            "status": "untested",
            "notes": "",
        })
    out = {
        "updated": "2026-12-01",
        "game_version": "v81",
        "sections": SECTIONS,
        "skipped_modpacks": skipped,
        "mods": mods,
    }
    json.dump(out, open(dst, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    print(len(mods), "mods; skipped", skipped)

main(sys.argv[1], sys.argv[2])
