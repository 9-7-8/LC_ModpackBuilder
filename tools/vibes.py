"""python -I tools/vibes.py
Sets `vibe` on mods players actually see: "immersive" (fits the game's horror tone) or "meme" (a joke, parody or
silly swap). Her rule (2026-12-01): shown right after CONTENT/TWEAK; libraries and mods nobody sees get neither.
Default for visible mods is immersive; MEME lists the jokes. Claude's first sorting, with her corrections (2026-12-01: FairAI and VileVendingMachine immersive, Football meme)."""
import json

UNSEEN_SECTIONS = {"library", "performance"}
UNSEEN = {"mrov/WeatherRegistry", "BepInEx/BepInExPack", "AinaVT/LethalConfig",
          # performance mods moved to Core essentials (2026-12-06; were in performance, which has no vibe)
          "baconya/BaconMemory", "DiFFoZ/BepInEx_Faster_Load_AssetBundles_Patcher",
          # libraries in Core essentials (2026-12-05)
          "Evaisa/LethalLib", "Rune580/LethalCompany_InputUtils", "IAmBatby/LethalLevelLoader", "Evaisa/HookGenPatcher", "MonoDetour/MonoDetour_BepInEx_5",
          "Evaisa/FixPluginTypesSerialization", "Sigurd/CSync", "WhiteSpike/Interactive_Terminal_API", "V0id/CoronerFix", "Zaggy1024/DunGenReferenceFixer", "9_7_8/ColliderFix", "9_7_8/Modpack_Harmonizer", "9_7_8/BlameFinder", "AudioKnight/StarlancerAIFix",
          "Hardy/LCMaxSoundsFix", "Fandovec03/SpiderPositionFix", "Crafty/LunarConfig", "Hexnet111/SuitSaver"}
MEME = {
    # ship poster packs (2026-12-05)
    "ZordAndCo/FunPosters",
    # monsters and models
    "Vulf/GokuBracken", "OrtonLongGaming/FreddyBracken", "CommanderJoJo/ThiccCoilHead", "swaptzy/SonicThumper",
    "AmesBoys/ImmortalSnail", "bcs4313/Moai_Enemy", "XuXiaolan/PjonkGoose", "Sconeys/Gnomes", "Kittenji/Herobrine",
    "MadCows/LinkStatue", "347956/JPOGTrex", "Kittenji/Football", "reindogfan1372/ReindogAndFriends",
    "Caseuhdeeyuh/MolesterLootBug", "Panton/Racist_Hoarding_Bugs", "necrowing/StopBeesOpeningDoors", "nihl/HungryCompany",
    # sounds
    "sunnobunno/YippeeMod", "sunnobunno/LandMineFartReverb", "HoffmanTV/angry_british_bug", "atg/FreeJester",
    "AriDev/JesterFree", "Mugen/FreeJesterPlus", "SkrimpGang/AAAAAGHH", "J_Mods/CreepyBrackens", "gewdz/AmberAlert",
    # emotes and odds
    "Gemumoddo/BadAssCompany", "FlipMods/TooManyEmotes", "mrgrm7/LethalCasino", "slayer6409/Emergency_Dice_Updated",
    "AinaVT/YippeeScrap", "Kittenji/Groan_Tube_Scrap", "Kittenji/Maxwell_ScrapItem", "Flof/MemeSoundboard",
    "Badham_Mods/CirnoFumoScrap", "silhygames/FumoCompany", "goblinfiend/Druggie", "CTMods/KarmaForBeingAnnoying", "Jordo/BombCollar",
    "Spantle/BidenSoda", "Wexop/ColorfulJarOfPickles", "lvnqa/GojoScrap", "Zehs/TakeyPlush", "Taker/CannabisCompany",
    "MoonJuice/RubberChicken", "bcs4313/Lethal_Nuke", "Zehs/BlahajPlush", "MarshMan/DeezNuts", "DullHorses/MithzanScrap",
    "Pee_John_Labs/Lethal_Ugandan", "happyfrosty/FrostySuits", "ExioMadeThis/Ahegao_Suit", "PizzaTissa/Gen2Replacement", "Pee_John_Labs/Fortnite_Fishstick",
    "Tubbbe/Mystery_Button", "SimonTendo/LCLegDayMod", "Generic_GMD/Blue",
    "Juustiiin/DIO_Thumper", "YippieDev/LethalApertureDunGen", "Jehlou/GottaGoLethal",
    # moons
    "Repyl/PeterGriffinHouse", "Magic_Wesley/MorvDonalds", "Magic_Wesley/Facto", "Dafini/Dafis_Mega_Moon_Pack_Emporium",
    "SolidStone/LethalMinecraftVillage", "MoonriseProject/Springfield", "RealeStudios/CastleGrounds", "RealeStudios/BigBoosHaunt",
    "SlushyRH/FreeeeeeMoooooons", "TimeMonkey/Cheaper_Fuel_Company",
}
# her third tag (2026-12-01): anything that references another property (games, films, comics, SCP, internet memes),
# on top of immersive or meme. Moons in the pop-culture sub-section get it automatically.
POP = {
    "RoidVoid335/The_Boiled_Ambience",   # The Boiled One, Doctor Nowhere's analog horror (2026-12-05)
    "JoshPack/Kratos", "My_Little_Team/Arctic_Survival_Suit", "Pee_John_Labs/Fortnite_Fishstick", "Pee_John_Labs/LethalIsaac", "Pee_John_Labs/Lethal_Master_Chief", "Pee_John_Labs/Lethal_Ugandan", "doppelwrangler/Gabriel_Suit", "doppelwrangler/V1_and_V2_Suits", "happyfrosty/FrostySuits", "MordenX/KanamiReplacementMod",
    "Spantle/BidenSoda", "TestAccount666/VoidLeak", "lvnqa/GojoScrap", "rainbow137/MikuScrap", "BoboBoba/XIVItems",
    "Pikmanfan2002/PikminScrap", "RealeStudios/SM64Scrap", "Canigou_Sudio/Sonic_Scraps", "RealeStudios/WhompsFortress",
    "RealeStudios/ShiftingSandLand", "Zehs/BlahajPlush",
    "Kittenji/Maxwell_ScrapItem", "Badham_Mods/CirnoFumoScrap", "silhygames/FumoCompany", "AinaVT/YippeeScrap",
    "Vulf/GokuBracken", "OrtonLongGaming/FreddyBracken", "Kittenji/Herobrine", "Ccode_lang/SirenHead", "Kittenji/Football",
    "reindogfan1372/ReindogAndFriends", "Sparble/FacelessStalker", "Kittenji/Dont_Touch_Me", "MadCows/LinkStatue",
    "swaptzy/SonicThumper", "raydenoir/WeepingAngels", "347956/JPOGTrex", "raydenoir/SCP173CoilheadSFX",
    "atg/FreeJester", "AriDev/JesterFree", "Mugen/FreeJesterPlus", "J_Mods/CreepyBrackens", "Juustiiin/DIO_Thumper",
    "HoffmanTV/angry_british_bug", "sunnobunno/YippeeMod", "Jehlou/GottaGoLethal", "Alice/ScarletDevilMansion",
    "Teaisnt/Tartarus", "MonesMonesowicz/Haunted_Hotel", "HardyBrosFlightSchool/MinecraftInteriors",
    "YippieDev/LethalApertureDunGen", "theMenagerie/LiminalPools", "Nikki/Slaughterhouse", "cl1ck/Xen_Interior",
    "Entity378/SCPFoundationDungeonPatched", "Soul_Rayner/Site112",
    "DemonMae/Gothic_Monastery_Interior", "DemonMae/CIDOM_Metro_Interior", "DemonMae/Dreary_Pipeworks_Interior",
    "DemonMae/Guardia_Fortress_Interior", "DemonMae/Niven_Reactor_Interior", "DemonMae/Gearbolt_Foundry_Interior",
    "DemonMae/Accursed_Crypts_Interior", "DemonMae/Chizra_Temple_Interior", "DemonMae/Rrajigar_Mine_Interior",
    "DemonMae/Skaarj_Outpost_Interior", "DemonMae/Nali_Haven_Interior", "DemonMae/Abandoned_Foundry_Interior",
    "DemonMae/Red_Apartments_Interior", "DemonMae/Green_Ruins_Interior", "DemonMae/Blue_Mines_Interior",
    "DemonMae/Gray_Apartments_Interior", "DemonMae/Darkworld_Interior", "DemonMae/Cyberworld_Interior", "DemonMae/TV_World_Interior",
    "mr_hat/TemporalStorm", "Orion/DontBlink", "CptDristyler/DontBlinkV81",
}
d = json.load(open("data/mods.json", encoding="utf-8"))
counts = {"immersive": 0, "meme": 0, "pop-culture": 0, "none": 0}
for m in d["mods"]:
    if m["section"] in UNSEEN_SECTIONS or m["id"] in UNSEEN:
        m.pop("vibe", None); counts["none"] += 1; continue
    v = ["meme" if m["id"] in MEME else "immersive"]
    if m["id"] in POP or m["section"] in ("scp", "mascot-horror", "unreal", "oneshot-deltarune", "minecraft") or m.get("subsection") == "pop-culture":
        v.append("pop-culture")
    m["vibe"] = v
    for x in v: counts[x] += 1
missing = (MEME | POP) - {m["id"] for m in d["mods"]}
assert not missing, missing
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print(counts)
