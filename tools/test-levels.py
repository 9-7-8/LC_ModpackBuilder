"""python -I tools/test-levels.py
Sets each mod's `tested` = {"level", "how"} from our own runs, so the page can show how far each mod was tested.
Levels, weakest to strongest: group (loaded in a group run with no errors of its own), solo (the mod + its
dependencies only), lan (two game copies on one PC, host + client), people (played by people; only she sets that).
A mod that was untested and comes out clean is set to `works`; one with errors of its own is set to `broken` only
when listed in BROKEN below. Statuses she owns (in-pack, partial, rejected) are never changed.
Re-run after every test run: add the run to GROUPS / SOLO / LAN first."""
import json, os, re

ROOT = os.path.join(os.environ["APPDATA"], "Thunderstore Mod Manager", "DataFolder", "LethalCompany", "profiles")
RANK = {"group": 1, "solo": 2, "lan": 3, "people": 4}

def profile_mods(p):
    """The mods a group run had: its profile's mods.yml, else the copy saved with its logs, else (batch profiles deleted
    to save disk) the batch list plus every dependency, from data/packages.json."""
    import glob
    ymls = [os.path.join(ROOT, p, "mods.yml")] + sorted(glob.glob(os.path.join("tests", "runs", "*-" + p.replace("MB-Oldest-", "oldest"), "mods.yml")))
    for y in ymls:
        if os.path.exists(y):
            return [n.replace("-", "/", 1) for n in re.findall(r'^\s*name:\s*"([^"]+)"', open(y, encoding="utf-8").read(), re.M)]
    pk = json.load(open("data/packages.json", encoding="utf-8"))
    lst = os.path.join("tools", "smoketest", p.replace("MB-Oldest-", "oldest") + ".txt")
    if not os.path.exists(lst):   # profile deleted to save disk and no saved list: its mods keep the levels they already have
        print(f"note: no mod list left for {p}; its mods keep their earlier test levels"); return []
    seen, st = set(), open(os.path.join("tools", "smoketest", p.replace("MB-Oldest-", "oldest") + ".txt")).read().split()
    while st:
        k = st.pop()
        if k in seen: continue
        seen.add(k); st += pk.get(k, {}).get("deps", [])
    return [k.replace("-", "/", 1) for k in sorted(seen)]

# group runs: profile, date, mods with errors of their own (not marked works)
GROUPS = [
    ("MB-PreV81", "2026-12-01", {"Pooble/LCBetterSaves", "mrgrm7/LethalCasino", "Yorimor/CustomStoryLogs", "FlipMods/HotbarPlus",
                                 "IntegrityChaos/Diversity", "loaforc/loaforcsSoundAPI_LethalCompany"}),
    ("MB-Oldest50", "2026-12-01", {"MoonriseProject/Springfield", "HolographicWings/LethalExpansion", "YippieDev/LethalApertureDunGen",
                                   "Pooble/LCBetterSaves", "MaxWasUnavailable/LethalModDataLib"}),
    ("MB-Oldest-C", "2026-12-02", set()),
    ("MB-Oldest-D", "2026-12-02", set()),
    ("MB-Oldest-E", "2026-12-02", {"Yoshify/DiscJockey"}),
    ("MB-Oldest-F", "2026-12-02", set()),
    ("MB-Oldest-G", "2026-12-02", {"TheWeavers/LethalBestiary", "BaronDrakula/ReservedAnimalSlot", "FlipMods/ReservedItemSlotCore"}),
    ("MB-Oldest-H", "2026-12-02", set()),
    ("MB-Oldest-I", "2026-12-02", {"Jackexe/Lethal_Prop_Hunt", "skypenguin/Alpha_Warhead_Meltdown", "FlipMods/ReservedItemSlotCore"}),
    ("MB-Oldest-J", "2026-12-02", {"cl1ck/Xen_Interior", "HardyBrosFlightSchool/MinecraftInteriors", "MemeSCP/53_Alketras", "Kesomannen/CompetitiveCompany", "EliteMasterEric/Coroner"}),
    ("MB-Oldest-K", "2026-12-02", {"MrUnrealTeam/SchoolDungeon", "ProjectSCP/DevilDeal", "itekso/SCPCB_Soundpack", "mrov/LethalRichPresenceExperimental", "FlipMods/ReservedItemSlotCore"}),
    ("MB-Oldest-L", "2026-12-02", {"necrowing/DramaMask", "EliteMasterEric/Coroner", "FlipMods/ReservedItemSlotCore"}),
    # friends pack round 5d (2026-12-04, ~250 mods, with Blame Finder): the final copy; mods with errors of their own aren't credited
    ("MB-5d", "2026-12-04", {"DrinkableWater/Brutal_Company_Minus", "AntlerShed/EnemySkinRegistry", "Lega/TheDoctor", "x753/Peepers",
                             "Snowlance/Rats", "slayer6409/Emergency_Dice_Updated", "SoftDiamond/RollingGiant", "bcs4313/Soul_Devourer_Enemy",
                             "slayer6409/NightOfTheLivingMimic", "flerouwu/LC_FastStartup", "doggosuki/Huntdown"}),   # credit comes from tests/runs/2026-12-04-MB-5d/mods.yml
]
# 5bs audit (2026-12-05): runs whose profiles were deleted but whose Blame Finder report is kept. Credit comes from the
# report's plugin list ("... from Namespace-Name version"); mods it names under errors of their own get none.
# Paths are relative to the Claude folder. NOT_CREDITED: known problems Blame Finder doesn't count (mod-decisions.md).
BLAME_RUNS = [
    ("friends-pack/group-logs/5d-run3-blame.txt", "2026-12-04", "friends pack 5d, run 3"),
    ("friends-pack/group-logs/5d-run4-blame.txt", "2026-12-04", "friends pack 5d, run 4"),
    ("friends-pack/group-logs/5d-final-blame.txt", "2026-12-04", "friends pack 5d, final"),
    ("friends-pack/group-logs/next-2026-12-05-blame.txt", "2026-12-05", "friends pack update"),
    ("friends-pack/group-logs/hands-2026-12-05-blame.txt", "2026-12-05", "friends pack update with Lethal Hands"),
    ("friends-pack/group-logs/ffe-2026-12-05-blame.txt", "2026-12-05", "friends pack update with Fairer Fire Exits"),
    ("friends-pack/group-logs/D2-2026-12-06-blame.txt", "2026-12-06", "friends pack D2: landed on and took off from each of ten new moons"),
    ("friends-pack/group-logs/5m-test-run2/BlameFinder-report.txt", "2026-12-05", "5m re-test: core set + Haunted Harpist, Rolling Chair, SCP-999, SCP-087-B, CreepyGirl"),
    ("modpack-harmonizer/test-logs/2026-12-05-MB-MHCasino2/BlameFinder-report.txt", "2026-12-05", "Modpack Harmonizer's Lethal Casino run"),
    ("modpack-harmonizer/test-logs/2026-12-05-MB-MHSymb-fix1/BlameFinder-report.txt", "2026-12-05", "Modpack Harmonizer's Symbiosis run"),
    ("modpack-builder/tests/runs/2026-12-05-MB-BCMinus/BlameFinder-report.txt", "2026-12-05", "Brutal Company Minus with its add-ons"),
    ("modpack-builder/tests/runs/2026-12-05-MB-BCMER/BlameFinder-report.txt", "2026-12-05", "Brutal Company Minus Extra Reborn with its add-ons"),
]
NOT_CREDITED = {"AntlerShed/EnemySkinRegistry", "Lega/TheDoctor", "x753/Peepers", "ProjectSCP/SCP999"}   # SCP-999: its 5d error wasn't reproduced, not explained
# solo runs: mod -> date (the mod + its own dependencies)
SOLO = {
    "Pooble/LCBetterSaves": "2026-12-01", "FlipMods/HotbarPlus": "2026-12-01", "Yorimor/CustomStoryLogs": "2026-12-01",
    "mrgrm7/LethalCasino": "2026-12-01", "loaforc/loaforcsSoundAPI_LethalCompany": "2026-12-01",
    "PopleZoo/BetterItemScan": "2026-12-01", "matsuura/HealthMetrics": "2026-12-01", "299792458/ScanForEnemies": "2026-12-01",
    "Fusition/BetterSpectate": "2026-12-02", "Terraformer9x/JesterDoorSlam": "2026-12-02", "Hamunii/JetpackWarning": "2026-12-02",
    "jockie/LethalExpansionCore": "2026-12-02", "BMX/LobbyCompatibility": "2026-12-02", "WhiteSpike/Moon_Day_Speed_Multiplier_Patcher": "2026-12-02",
    "fiufki/Orbits": "2026-12-02", "2018/LC_API": "2026-12-02", "Badham_Mods/SCPFoundationDungeon": "2026-12-02", "TheWeavers/LethalBestiary": "2026-12-02", "Jackexe/Lethal_Prop_Hunt": "2026-12-02", "cl1ck/Xen_Interior": "2026-12-02", "HardyBrosFlightSchool/MinecraftInteriors": "2026-12-02", "MemeSCP/53_Alketras": "2026-12-02", "MrUnrealTeam/SchoolDungeon": "2026-12-02", "ProjectSCP/DevilDeal": "2026-12-02", "Ozone/Runtime_Netcode_Patcher": "2026-12-02", "sfDesat/ViewExtension": "2026-12-02",
    "Clementinise/CustomSounds": "2026-12-01", "no00ob/LCSoundTool": "2026-12-01",
    "Metrollen/FNAF_Moon": "2026-12-04", "Zingar/SecretLabs": "2026-12-04", "Guodan/Crest": "2026-12-04", "RosiePies/290_Summit": "2026-12-04",
    "quackandcheese/MirrorDecor": "2026-12-04", "FlipMods/ReservedFlashlightSlot": "2026-12-04",
    "funO/Chaotic_Company": "2026-12-05",
    "DerplingDevelopments/SavageCompany": "2026-12-05",
    "WaterGun/V70PoweredLights_Fix": "2026-12-05",
}
# two-copy LAN runs (tests/runs/2026-12-02-lan-*): same items, enemies and credits on host and client
LAN = {
    "9_7_8/CompanyRnD": "", "9_7_8/CrewExpendable": "", "9_7_8/PegasusInAJar": "", "9_7_8/ColliderFix": "",
    "9_7_8/SuitTailor": "", "9_7_8/LazyMoons": "",
    "9_7_8/loaforcsSoundAPI_LethalCompany_v81_Fork": "", "loaforc/loaforcsSoundAPI": "",
    "IntegrityChaos/Diversity": " (with our Diversity v81 Patch; the client saw one more Floppy Disk than the host)",
    "9_7_8/Diversity_v81_Patch": " (the client saw one more Floppy Disk than the host)",
    "MoonriseProject/Springfield": " (with our LethalExpansion v81 Fork)", "ViViKo/AllTheScrap": " (with our LethalExpansion v81 Fork)",
    "goblinfiend/Druggie": " (with our LethalExpansion v81 Fork)", "goblinfiend/Trophy": " (with our LethalExpansion v81 Fork)",
    "czech_lethal/AlltheScrapsMod": " (with our LethalExpansionCore v81 Fork)", "goblinfiend/PlushiesPlus": " (with our LethalExpansionCore v81 Fork)",
    "rainbow137/MikuScrap": " (with our LethalExpansionCore v81 Fork)",
}
# old verdicts that were only about the original LethalExpansion: cleared once a mod passes with our fork
LE_ONLY = {"MoonriseProject/Springfield"}
# tested and broken on v81 (errors of its own), with why
BROKEN = {
    "funO/Chaotic_Company": "Solo test 2026-12-05 (with Blame Finder): broken on v81. Its events fail to start (Method not found: SpawnableItemWithRarity constructor), a Toil-Head handler throws 3,671 TypeLoadExceptions, and after dying the ship never left (NullReferenceException in StartOfRound.ShipLeave). It also calls six game methods v81 changed (enemy AI, KillPlayer, nav mesh). Last updated 2024-10; Brutal Company Minus and Extra Reborn both work.",
    "NeatWolf/Tranquillity": "Tested 2026-12-04 (friends pack): broken on v81. Its moon bundle carries an interior built before v80's DunGen change: 490 \"referenced script (DunGen...) is missing\" warnings and LethalLevelLoader can't register its interior (\"Cannot Network Register ExtendedDungeonFlow ... Null DungeonFlow\"). Found in a run with only Tranquillity and 290 Summit; 290 Summit alone was clean. Content mod: flagged.",
    "MrUnrealTeam/SchoolDungeon": "Solo test 2026-12-02: broken on v81. LethalLevelLoader can't register its interior (School: null DungeonFlow, the DunGen change in v80). Content mod: flagged.",
    "ProjectSCP/DevilDeal": "Tested 2026-12-02: on its own it doesn't load (it needs LethalLib but doesn't list it). With LethalLib installed (oldest batch K), its save-data network message isn't registered (KeyNotFoundException in RequestLoadSaveDataServerRPC). Content mod: flagged.",
    "cl1ck/Xen_Interior": "Solo test 2026-12-02: broken on v81. LethalLevelLoader can't register its interior (Xen: null DungeonFlow, the DunGen change in v80), so it never appears. Content mod: flagged.",
    "HardyBrosFlightSchool/MinecraftInteriors": "Solo test 2026-12-02: broken on v81. LethalLevelLoader can't register any of its three interiors (End City, Stronghold, Woodland Mansion: null DungeonFlow, the DunGen change in v80). Content mod: flagged.",
    "MemeSCP/53_Alketras": "Solo test 2026-12-02: broken on v81. LethalLevelLoader rejects its moon (\"Null ExtendedContent ... Failed Validation Check\"), so it never appears. Content mod: flagged.",
    "Jackexe/Lethal_Prop_Hunt": "Solo test 2026-12-02: broken on v81. Its patches call two game methods v81 removed (PlayerControllerB.GetCurrentMaterialStandingOn, every time a player lands from a jump; RoundManager.GetRandomNavMeshPositionInBoxPredictable, when locked doors are set), and its five network messages aren't registered (KeyNotFoundException), so the game mode can't start a round. Gameplay mod; Thunderstore has no other prop hunt mod, so it's a candidate for us to update.",
    "TheWeavers/LethalBestiary": "Solo test 2026-12-02: broken on v81. Its terminal hook (Method not found: CompatibleNoun constructor) and its enemy registration (Method not found: SpawnableEnemyWithRarity constructor) both fail, so enemies registered through it never get added. Library: LethalLib does the same job and works on v81; every mod that needs LethalBestiary is red too.",
    "Badham_Mods/SCPFoundationDungeon": "Tested 2026-12-02: broken on v81. On its own it doesn't load (it needs HookGenPatcher's MMHOOK files but doesn't list HookGenPatcher). With HookGenPatcher installed (oldest batch F), its scrap-spawning hook throws a TypeLoadException, scrap never spawns and the landing never finishes; LethalLevelLoader also can't register its interior (null DungeonFlow). Content mod: flagged.",
    "2018/LC_API": "Solo test 2026-12-02: broken on v81. One of its patches fails to compile at start-up (Harmony IL compile error on PlayerControllerB), and when the player dies its Player.GetOrAdd throws (the object it copies is null), so the death never finishes. Deprecated library; every mod that needs it is red too.",
}
# originals that fail on v81 and that the list replaces with our fork (install_instead): the row describes the fork
FORKED = {
    "HolographicWings/LethalExpansion": ("9_7_8/LethalExpansion_v81_Fork", "LethalExpansion_v81_Fork-v81.0.0",
        "The original fails to load on v81 (TypeLoadException on DunGen types, and thousands of SoftMask errors), so picking it installs our LethalExpansion v81 Fork instead. The fork is a GitHub release only."),
    "jockie/LethalExpansionCore": ("9_7_8/LethalExpansionCore_v81_Fork", "LethalExpansionCore_v81_Fork-v81.0.0",
        "The original fails on v81 (about 6,800 SoftMask errors and a DunGen type that no longer loads), so picking it installs our LethalExpansionCore v81 Fork instead. The fork is a GitHub release only."),
}
# 2026-12-04: our fork / patch, tested in automated runs (one player, plus a host + client run for Vile)
FORKED["MeatBallDemon/VileVendingMachine"] = ("9_7_8/VileVendingMachine_v81_Fork", "VileVendingMachine_v81_Fork-v81.0.0",
    "The original fails on v81 (three game methods and a field it uses changed or were removed, so it threw as soon as it spawned and never placed itself), so picking it installs our Vile Vending Machine v81 Fork instead. The fork is a GitHub release only.",
    "2026-12-04: our v81 fork, automated one-player runs (alone and in the ~145-mod friends pack) and two game copies on one PC, host and client. Trading and the grab weren't exercised.")
FORKED["Mikusch/SkullEnemy"] = ("9_7_8/SkullEnemy_v81_Fork", "SkullEnemy_v81_Fork-v81.0.0",
    "The original can't kill a player it touches on v81 (it calls a KillPlayer overload v81 changed, and throws each time), so picking it installs our Skull Enemy v81 Fork instead. The fork is a GitHub release only.",
    "2026-12-04: our v81 fork, automated one-player runs and two game copies on one PC, host and client")
# originals that need our patch on top (auto_add): the patch comes along when the mod is picked
PATCHED = {
    "Bob123/Haunted_Harpist": ("V0id/HauntedHarpistFix",
        "Needs V0id's HauntedHarpistFix on v81 (added automatically): a preloader that fixes the 4 game members v81 removed. Without it the ghosts throw MissingMethodException / MissingFieldException.",
        "group", "2026-12-05 game run (MB-5mTest: the core set plus Haunted Harpist with V0id's fix, The Rolling Chair, EverythingCanDieAlternative, SCP-999, SCP-087-B Death Music and CreepyGirl, with Blame Finder; friends-pack/group-logs/5m-test-run2): each of its three ghosts (Harp, Bagpipe, Enforcer) spawned, ran its AI with a player near, was killed and removed; 0 errors"),
    "mattplays/HoarderBugUseItems": ("9_7_8/HoarderBugUseItems_v81_Patch",
        "Needs our HoarderBugUseItems v81 Patch on v81 (added automatically): without it a hoarding bug using a walkie-talkie throws (a game method it calls changed in v81), and its shotgun use throws every frame while it watches nobody. The patch is a GitHub release only.",
        "lan", "2026-12-04: with our HoarderBugUseItems v81 Patch, automated one-player runs and two game copies on one PC, host and client"),
    "Cantan/VoodooEnemy": ("9_7_8/VoodooEnemy_v81_Patch",
        "Needs our VoodooEnemy v81 Patch on v81 (added automatically): without it, its AI throws every frame (four game methods it calls changed in v81) and the ghost never moves. The patch is a GitHub release only.",
        "group", "2026-12-04: with our VoodooEnemy v81 Patch, automated one-player runs alone (it chased, teleported and killed a player) and in the ~145-mod friends pack"),
}
# marked deprecated by us (her call): broken on v81 and a newer mod does everything it does and more
DEPRECATED = {
    "stormytuna/RouteRandom": ("Index154/RouteRandomRedexed",
        "Deprecated here (her call, 2026-12-04): broken on v81 (MissingMethodException: CompatibleNoun constructor in the terminal's Awake, which can stop store items being added), and RouteRandomRedexed does everything it does and more, and works on v81. Pick that instead."),
}
FLAGS = {
    "DrinkableWater/Brutal_Company_Minus": "Tested 2026-12-05 with its add-ons (Blame Finder): landing, dying and leaving fine; its Warzone event logs \"Failed to destroy network objects\" 4 times when the ship leaves.",
    "Bknibb/BrutalCompanyMinusCurrentEventsCommand": "Tested 2026-12-05 with Brutal Company Minus (Blame Finder): a KeyNotFoundException twice in EventManager.ChooseEvents (its own patch), and its event descriptions are out of date (\"ChineseProduce\" vs \"CheapProduce\"). The round still played through.",
    "Sculas/BrutalCompanyAdditions": "Tested 2026-12-05 (Blame Finder, all Brutal Company mods together): calls MenuManager.DisplayMenuNotification(string, string), which v81 doesn't have (MissingMethodException at the main menu, in its \"patch failed\" message).",
    "Nips/Brutal_Company_Plus": "Tested 2026-12-05 (Blame Finder start-up scan): its lightning strike calls RoundManager.GetRandomNavMeshPositionInBoxPredictable, which v81 doesn't have, so that event would throw when it fires.",
    "mrgrm7/LethalCasino": "Tested 2026-12-04 (friends pack, with Blame Finder): calls MenuManager.DisplayMenuNotification(string, string), which v81 no longer has, so it logs a MissingMethodException at the main menu (twice), and its roulette uses HUDManager.loadingDarkenScreen, which is gone too, so the roulette's bet display would fail. That run had LethalCasino WITHOUT lethal_coder's Casino_v81_Patch (which this list adds automatically), so it says nothing about the pair; not tested with the patch yet.",
    "Caigan/Tokucade_Scrap": "Tested 2026-12-04 (friends pack): its Golden Cheese scrap has no scan node (\"Scan node is missing for item!: goldencheese\" when it spawns), so it can't be scanned. Fixed by Modpack Harmonizer 0.1.3 (its Tokucade Scrap part).",
    "Zingar/SecretLabs": "Solo test 2026-12-04: 29 \"Agent 'Manticoil' not on nav mesh when trying to set destination\" errors on Experimentation in one run (not seen in the 90-mod friends pack run). Landing, dying and leaving were fine.",
    "Flof/MemeSoundboard": "Friends pack 2026-12-04: its store item's info page has no text (null displayText), so DawnLib's terminal set-up throws a NullReferenceException every time you host. Unmaintained (2023): our MemeSoundboard v81 Patch fixes it.",
    "quackandcheese/MirrorDecor": "Friends pack 2026-12-04: with MoreCompany, its resolution setting releases the mirror's render texture while the mirror camera still uses it (\"Releasing render texture that is set as Camera.targetTexture!\"). Unmaintained (2024): our MirrorDecor v81 Patch fixes it.",
    "stormytuna/RouteRandom": "Friends pack 2026-12-04: breaks the terminal's Awake on v81 (MissingMethodException: CompatibleNoun constructor), which can stop store items being added. Use Index154/RouteRandomRedexed instead.",
    "FlipMods/FasterItemDropship": "Friends pack 2026-12-04: after landing it threw a NullReferenceException every frame (3,541 in one run) in DropshipUpdatePrefix.",
    "Renegades/WalkieUse": "Friends pack 2026-12-04: logs \"Terminal Walkie: False\" as an error at start-up. ReservedWalkieSlot already gives a talk key (X), so it isn't needed with that.",
    "flerouwu/LC_FastStartup": "Friends pack 2026-12-04: in big packs it logs \"Failed to remove splash screen: 15 seconds has passed since startup!\". Fix: Splashes / Duration = 90 in its config.",
    "necrowing/DramaMask": "Oldest batch L 2026-12-02: it needs LethalCompanyInputUtils but doesn't list it; without InputUtils its start-up stops while patching (ReflectionTypeLoadException in PatchExcept), so it likely does nothing. Install InputUtils with it.",
    "itekso/SCPCB_Soundpack": "Oldest batch K 2026-12-02: two of its sound files (Company building sounds, time-of-day sounds) point at settings that don't exist, so those two sets don't load. The rest loaded.",
    "mrov/LethalRichPresenceExperimental": "Oldest batch K 2026-12-02: one NullReferenceException in its Discord activity update (Discord wasn't running in the test). The rest was fine.",
    "Kesomannen/CompetitiveCompany": "Oldest batch J 2026-12-02: one of its player patches fails to apply on v81 (KeyNotFoundException inside its IL patch). The rest loaded; the game mode itself wasn't played.",
    "EliteMasterEric/Coroner": "Oldest batch J 2026-12-02: Coroner 2.0.0 logs 10 errors at start-up, \"Could not find PlayerControllerB.KillPlayer call ... Safely aborting\" (giants, kidnapper fox, cruiser, landmines, turrets, spike traps, falling out of bounds and more), so those deaths likely get no Coroner cause.",
    "skypenguin/Alpha_Warhead_Meltdown": "Oldest batch I 2026-12-02: its sound pack's warning.json has a comment in it, which SoundAPI can't read, so the warning announcer sounds aren't replaced. The rest loaded.",
    "TeamXiaolan/DawnLib": "Oldest batch I 2026-12-02: with 52 mods it logged a NullReferenceException while ordering terminal commands, and failed to parent one object (PC(Clone)). Cause found 2026-12-04: it calls Trim() on every info page's text, and a mod whose info page has none (MemeSoundboard) makes it throw.",
    "BaronDrakula/ReservedAnimalSlot": "Oldest batch G 2026-12-02: one load error of its own: its NeedyCats support patch runs even when NeedyCats isn't installed (TypeLoadException). The rest of the run was fine.",
    "FlipMods/ReservedItemSlotCore": "Oldest batches F and G 2026-12-02, and on its own 2026-12-04: throws a NullReferenceException in SessionManager.OnSaveGameValues when the game saves while quitting (NetworkManager is already gone). Our Modpack Harmonizer 0.1.1 (saving part) skips the hook only then.",
    "Yoshify/DiscJockey": "Oldest batch E 2026-12-02: one error of its own when leaving a game (its disconnect patch failed to destroy the NetworkManager). Everything else in the run was clean.",
    "PopleZoo/BetterItemScan": "Solo test 2026-12-01: clean apart from 2 errors in the game's own meteor shower code.",
}

# friends pack round 5d (2026-12-04): what Blame Finder found, in the ~250-mod pack (flags, not solo-confirmed)
_5D = "Friends pack 5d, 2026-12-04 (with Blame Finder): "
FLAGS.update({
    "Goobius/Scary_Coil_Head": _5D + "calls EnemyAI.PlayerIsTargetable and PlayerControllerB.HasLineOfSightToPosition with their pre-v81 parameters; it fails when a Coil Head moves. Left out.",
    "necrowing/DramaMask": _5D + "\"Undefined target method\" for its ItemActivatePatch at start-up, and a TypeLoadException (DunGen.CoroutineHelper) in HUDManager.Start. Left out.",
    "Orion/DontBlink": _5D + "calls the pre-v81 HasLineOfSightToPosition. CptDristyler/DontBlinkV81 is its v81 rebuild.",
    "ProjectSCP/SCP4666": _5D + "built against an older SnowyLib: MissingMethodException (NetworkHandler.ChangePlayerSizeRpc) in its KillPlayer postfix on every player death. Left out.",
    "ProjectSCP/SCP3199": _5D + "\"Tag: treat is not defined\" (UnityException) in its AI's Start when it spawns. Left out.",
    "ProjectSCP/SCP999": _5D + "a NullReferenceException in SnowyLib's TargetClosestEnemy on every AI interval (7,605 in one run, after other enemies were removed). Left out. 2026-12-05 re-test (MB-5mTest: the core set plus Haunted Harpist with V0id's fix, The Rolling Chair, EverythingCanDieAlternative, SCP-999, SCP-087-B Death Music and CreepyGirl, with Blame Finder; friends-pack/group-logs/5m-test-run2): it walked 90 m in 25 s after the other enemies were killed, with no error; not reproduced, so the cause is still open.",
    "Sconeys/AnomalousDucks": _5D + "its gnome AIs call 3 enemy/player methods with pre-v81 parameters. Left out.",
    "Bob123/Haunted_Harpist": _5D + "4 members gone in v81 (EnableEnemyMesh, ChooseFarthestNodeFromPosition, HasLineOfSightToPosition, EntranceTeleport.exitPoint). Left out.",
    "EliteMasterEric/CoronerMimics": _5D + "calls Coroner.API.SetCauseOfDeath(PlayerControllerB, AdvancedCauseOfDeath?), gone in Coroner 2.4.2: a MissingMethodException every frame (with the other Turkeysteaks standalones). Left out.",
    "Turkeysteaks/CoronerBiodiversity": _5D + "calls a Coroner API method gone in Coroner 2.4.2, every frame (53,911 errors in one run). Turkeysteaks/CoronerIntegrations covers Biodiversity.",
    "Turkeysteaks/CoronerScopophobia": _5D + "calls a Coroner API method gone in Coroner 2.4.2. Turkeysteaks/CoronerIntegrations covers Scopophobia.",
    "Turkeysteaks/CoronerTheCabinet": _5D + "calls a Coroner API method gone in Coroner 2.4.2. Turkeysteaks/CoronerIntegrations covers The Cabinet.",
    "elmish/LCJailbird": _5D + "same asset bundle as ProjectSCP/SCPequipment's jailbird: \"another AssetBundle with the same files is already loaded\" and \"JAILBIRD BUNDLE IS NULL\". Don't use both.",
    "Inculta/SCP087B_Death_Music_Replacement": _5D + "ships its own CustomSounds.dll, which loads instead of the CustomSounds you installed (e.g. our v81 fork).",
    "mrgrm7/LethalCasino": "Friends pack 5d, 2026-12-04: with lethal_coder's Casino_v81_Patch the main-menu error is skipped, but the roulette still uses HUDManager.loadingDarkenScreen (gone in v81), so betting would throw. Left out.",
    "Ccode_lang/The_Rolling_Chair": _5D + "after it died the log filled with \"Start coroutine B!!!\" (4,164 lines). That line is the vanilla game's own log (an enemy's search ending), and showed in a 5d run without the chair too, so the chair was wrongly blamed (broken-mods-plan.md #15). No errors of its own in run 3. 2026-12-05 re-test (MB-5mTest: the core set plus Haunted Harpist with V0id's fix, The Rolling Chair, EverythingCanDieAlternative, SCP-999, SCP-087-B Death Music and CreepyGirl, with Blame Finder; friends-pack/group-logs/5m-test-run2): it lived 5 s with a player near, was killed, and in the 30 s after its death the log had no \"Start coroutine B!!!\" line and no errors.",
    "Snowlance/Rats": "Friends pack runs 2026-12-04/05 (with Blame Finder): a NullReferenceException in GrabbableObject.OnDestroy, twice, only while the game quits.",
    "slayer6409/Emergency_Dice_Updated": "Friends pack runs 2026-12-04/05 (with Blame Finder): a NullReferenceException in NetworkManager.ShutdownInternal, once, only while the game quits.",
    "SoftDiamond/RollingGiant": "Friends pack runs 2026-12-04/05 (with Blame Finder): a NullReferenceException in GameNetworkManager.StartDisconnect, once, only while the game quits.",
    "MikuOreo/Fairer_Fire_Exits": "Friends pack run 2026-12-05 (with Blame Finder): a NullReferenceException in its GameNetworkManager.Disconnect prefix, once, when the game is closed while hosting (it skips that call's other patches).",
    "slayer6409/NightOfTheLivingMimic": "Friends pack 5d, 2026-12-04 (with Blame Finder): logs its ASCII-art banner as a Fatal line at load; nothing fails.",
    "doggosuki/Huntdown": "Friends pack 5d, 2026-12-04 (with Blame Finder): \"Failed to get networkobject reference for scrap\" 5 times on landing (RoundManager.SyncScrapValuesClientRpc), so some scrap values may not reach other players.",
    "bcs4313/Soul_Devourer_Enemy": "Friends pack 5d, 2026-12-04 (with Blame Finder): one Unity audio error (invalid seek position) on the moon.",
    "Reiko88/Observer": _5D + "a NullReferenceException in ObserversAI.PlayAtmosphereClientRpc (4 times). Left out.",
    "ProjectSCP/SCP966": _5D + "after another enemy hit it (EverythingCanDieAlternative), a NullReferenceException in its DoAIInterval every AI interval (32 times). Left out.",
    "DrinkableWater/Brutal_Company_Minus": _5D + "(1) NullReferenceException at start-up: it reads Mimics' spawn-weight NetworkVariables as static fields (Mimics 2.7.4 has them per instance), so its compatibility events after Mimics are never added; (2) \"Failed to destroy network objects.\" twice per ship leave; (3) when it restores a moon's enemy list as the ship leaves, a vent already set to spawn an enemy it had added throws ArgumentOutOfRangeException every frame until the moon unloads (193 in one run). It still runs.",
})

d = json.load(open("data/mods.json", encoding="utf-8"))
by = {m["id"]: m for m in d["mods"]}
def give(mid, level, how):
    m = by.get(mid)
    if not m: return
    cur = m.get("tested")
    if m.get("ours_mod"): return   # our own mods get their levels from add-our-mods.py (their Testing sections)
    if cur and RANK.get(cur["level"], 0) >= RANK[level]: return
    m["tested"] = {"level": level, "how": how}

for prof, date, bad in GROUPS:
    mods = profile_mods(prof)
    for mid in mods:
        if mid in bad: continue
        give(mid, "group", f"{date}: loaded in a group of {len(mods)} mods, with no errors of its own")
        if by.get(mid, {}).get("status") == "untested": by[mid]["status"] = "works"
_reports = [(open(os.path.join("..", p), encoding="utf-8", errors="replace").read(), date, label) for p, date, label in BLAME_RUNS]
own = set()   # errors of its own in ANY of these runs: no credit from any of them
for s, _, _ in _reports:
    own |= {f"{a}/{b}" for a, b in re.findall(r"^=== .*?\(([\w.]+?)-([\w.]+?) [\d.]+\):", s, re.M)}
for s, date, label in _reports:
    loaded = {f"{a}/{b}" for a, b in re.findall(r" from ([\w.]+?)-([\w.]+?) [\d.]+$", s, re.M)}
    for mid in loaded - own - NOT_CREDITED:
        give(mid, "group", f"{date}: loaded in a group of {len(loaded)} mods ({label}), with no errors of its own")
        if by.get(mid, {}).get("status") == "untested": by[mid]["status"] = "works"
# moon tours: moons with no plugin of their own (pure LethalLevelLoader bundles) never show in a Blame Finder plugin list,
# so the tour credits them by hand: mod -> (date, note). friends-pack/group-logs/D2-2026-12-06-smoke.txt (+ -blame.txt).
MOON_TOURS = {
    m: ("2026-12-06", "in the ~222-mod friends pack (D2 moon tour, with Blame Finder): landed, interior built, took off again, no errors of its own")
    for m in ("Magic_Wesley/Junic", "DemonMae/Halation_moon", "DemonMae/Amantia_Moon", "DemonMae/Makron_moon",
              "TheWildSkelaah/81Deadlock", "Magic_Wesley/Asteroid13", "Magic_Wesley/Dreck", "Nikki/130_Gorgonzola")}
MOON_TOURS["Beaniebe/5_Halcyon"] = ("2026-12-06", "in the ~222-mod friends pack (D2 moon tour, with Blame Finder): landed, interior built, took off again. "
                                    "One Baboon hawk from Brutal Company Minus' Baboon Horde event logged \"eliminated all possible nodes\" 150 times (stood still); not seen on other moons")
MOON_TOURS["Tolian/Crystallum"] = ("2026-12-06", "in the ~222-mod friends pack (D2 moon tour, with Blame Finder): landed, interior built, took off again. "
                                   "One harmless error of its own on landing (its LavaEmissionMove: the lava material has no _EmissionMap)")
for mid, (date, note) in MOON_TOURS.items():
    give(mid, "group", f"{date}: {note}")
    if by.get(mid, {}).get("status") == "untested": by[mid]["status"] = "works"
for mid, date in SOLO.items():
    give(mid, "solo", f"{date}: tested on its own (with only its dependencies)")
for mid, note in LAN.items():
    give(mid, "lan", f"2026-12-02: two game copies on one PC, host and client{note}")
for mid, why in BROKEN.items():
    m = by[mid]; m["status"] = "broken"; m["broken_v81"] = True
    if why not in m.setdefault("test_flags", []): m["test_flags"].append(why)
    lvl = "solo" if mid in SOLO else "group"
    if m.get("tested") and "no errors of its own" in m["tested"]["how"]: m.pop("tested")   # an older clean group run doesn't stand
    give(mid, lvl, why.split(":")[0].replace("Oldest-50 test ", "").replace("Solo test ", "") + ": tested")
for mid in LE_ONLY:
    m = by[mid]; m.pop("broken_v81", None); m["status"] = "works"
    m["test_flags"] = [f for f in m.get("test_flags", []) if "LethalExpansion" not in f]
for mid in ("YippieDev/LethalApertureDunGen",):
    give(mid, "group", "2026-12-01: tested in a group of 71 mods (see the warning)")
for mid, (fork, tag, why, *how) in FORKED.items():
    m = by[mid]; m["status"] = "works"; m.pop("broken_v81", None)
    m["install_instead"] = fork
    m["github_only"] = f"https://github.com/9-7-8/LC_ModForks/releases/tag/{tag}"
    m["test_flags"] = [f for f in m.get("test_flags", []) if not f.startswith(("Oldest-50 test", "Solo test"))]
    m["tested"] = {"level": "lan", "how": how[0] if how else "2026-12-02: our v81 fork, two game copies on one PC, host and client"}
    m["test_flags"] = [f for f in m["test_flags"] if "broken on v81" not in f]
    if why not in m["test_flags"]: m["test_flags"].append(why)
for mid, (patch, why, lvl, how) in PATCHED.items():
    m = by[mid]; m["status"] = "works"; m.pop("broken_v81", None)
    m["auto_add"] = sorted(set(m.get("auto_add") or []) | {patch})
    m["test_flags"] = [f for f in m.get("test_flags", []) if "broken on v81" not in f]
    if why not in m["test_flags"]: m["test_flags"].append(why)
    m["tested"] = {"level": lvl, "how": how}
for mid, f in FLAGS.items():
    if mid == "ProjectSCP/SCP999":   # the 2026-12-05 re-test line replaces the older text of the same flag
        by[mid]["test_flags"] = [x for x in by[mid].get("test_flags", []) if "TargetClosestEnemy" not in x or x == f]
    if mid == "Ccode_lang/The_Rolling_Chair":
        by[mid]["test_flags"] = [x for x in by[mid].get("test_flags", []) if "Start coroutine B" not in x or x == f]
    if f not in by[mid].setdefault("test_flags", []): by[mid]["test_flags"].append(f)
for mid, (by_, why) in DEPRECATED.items():
    m = by[mid]; m["status"] = "broken"; m["broken_v81"] = True; m["deprecated"] = True; m["superseded_by"] = by_
    m["test_flags"] = [f for f in m.get("test_flags", []) if f != why and "Use Index154/RouteRandomRedexed" not in f] + [why]
# solo runs that came out clean
for mid in list(SOLO) + list(LAN):
    if by.get(mid, {}).get("status") == "untested": by[mid]["status"] = "works"

json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
import collections
print(collections.Counter(m["status"] for m in d["mods"]), collections.Counter(m.get("tested", {}).get("level") for m in d["mods"]))
untagged = [m["id"] for m in d["mods"] if m["status"] in ("works", "broken") and not m.get("tested")]
print("works/broken with no level:", untagged)
