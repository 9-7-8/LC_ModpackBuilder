"""python -I tools/add-our-mods.py
Rebuilds the rows for our own mods and forks from their GitHub releases. Re-run it after every release.
Rules: the page always lists all of our current mods (2026-12-01), and our mods always come from their newest GitHub
release, pre-release or not, even when they're also on Thunderstore (2026-12-04). Packs made on the page take them from
GitHub: the Pack Launcher file lists them as `owner/repo@tag`, and the .r2z leaves them out and says to import them by hand.

For each mod in OURS it reads `gh release list` (needs the GitHub CLI, logged in), takes the newest release whose tag
belongs to that mod (LC_ModForks holds several mods: their tags start with the mod's name), downloads its zip to read the
manifest (description, dependencies) and writes:
- data/mods.json: title, description, version, github_repo / github_tag / github_url, prerelease, last_updated (release
  date), icon, status ("testing" while the release is a pre-release, else "works"), tested (TESTED below), ours_mod.
- data/packages.json: size (the zip), version and deps from the manifest, so the page adds up sizes and dependencies.
Rows for mods of ours that aren't in OURS any more move to `removed` (with RETIRED's reason).
Update TESTED from each repo's README Testing section / TESTING.md when a release is tested again."""
import json, os, re, subprocess, sys, tempfile, urllib.request, zipfile

UA = {"User-Agent": "mod-list-script"}
# id: (repo, tag prefix ("v" = plain v1.2.3 tags), title, section, kind, why_here, icon path in the repo for mods not on Thunderstore)
OURS = {
    "9_7_8/Modpack_Harmonizer": ("9-7-8/LC_ModpackHarmonizer", "v", "Modpack Harmonizer", "core", ["tweak"],
        "Makes the mods in a pack work together; on by default here.", "release/icon.png"),
    "9_7_8/CompanyRnD": ("9-7-8/company-rnd", "v", "Company R&D", "late-game", ["content", "tweak"], "Upgrade every item by researching scrap.", None),
    "9_7_8/SuitTailor": ("9-7-8/LC_SuitTailor", "v", "Suit Tailor", "cosmetics-suits", ["content"], "", None),
    "9_7_8/LazyMoons": ("9-7-8/LC_LazyMoons", "v", "LazyMoons", "performance", ["tweak"], "Less RAM on the first launch after adding moons.", None),
    "9_7_8/LazyCosmetics": ("9-7-8/LC_LazyCosmetics", "v", "Lazy Cosmetics", "performance", ["tweak"],
        "MoreCompany cosmetics load only when worn: faster launch, less RAM with big cosmetic packs.", "release/icon.png"),
    "9_7_8/CrewExpendable": ("9-7-8/LC_CrewExpendable", "v", "Crew Expendable", "fired-team-wipe", ["content", "tweak"],
        "Earlier crews' bodies, gear and letters turn up on moons.", None),
    "9_7_8/PegasusInAJar": ("9-7-8/LC_Pegasus", "v", "Pegasus", "gear", ["content"], "A rideable pegasus that stays where you leave it and comes when you whistle (was Pegasus in a Jar).", None),
    "9_7_8/ColliderFix": ("9-7-8/LC_ColliderFix", "v", "Collider Fix", "other", ["tweak"], "Fixes the cause of BoxCollider warnings.", None),
    "9_7_8/ShipPainter": ("9-7-8/LC_ShipPainter", "v", "Ship Painter", "ship-looks", ["content"],
        "Paint the ship inside and out: the closest cosmetics section.", "release/icon.png"),
    "9_7_8/BlameFinder": ("9-7-8/LC_BlameFinder", "v", "Blame Finder", "other", ["tweak"],
        "For finding which mod in a pack causes an error.", "release/icon.png"),
    "9_7_8/No_Unfair_Traps": ("9-7-8/LC_NoUnfairTraps", "v", "No Unfair Traps", "interior-fixes", ["tweak"],
        "An on/off switch for every trap (turrets and spike roof traps off by default); host only.", "release/icon.png"),
    "9_7_8/No_Deadly_Jumps": ("9-7-8/LC_NoDeadlyJumps", "v", "No Deadly Jumps", "interior-fixes", ["tweak"],
        "Takes deadly jumping puzzles and unguarded deadly drops out of interiors (another room is built instead); a switch per room, any room by name, and a settings editor with pictures; everyone needs it.", "release/icon.png"),
    "9_7_8/Trail_Lines": ("9-7-8/LC_TrailLines", "v", "Trail Lines", "hud", ["content"],
        "Scan to see glowing arrows on the ground showing the way back: to the main entrance (green) and on to the ship (blue); fire exit lines (red) optional; the ship's monitor shows the ways to the ship and the fire exits; lines avoid very steep slopes; replaces exit-line mods.", "release/icon.png"),
    "9_7_8/Death_Notice": ("9-7-8/LC_DeathNotice", "v", "Death Notice", "hud", ["tweak"],
        "A pop-up when anyone in the crew dies: who died and how, with Coroner's cause; spectators see it too; optional Signal Translator lock.", "release/icon.png"),
    "9_7_8/Host_Lifeline": ("9-7-8/LC_HostLifeline", "v", "Host Lifeline", "other", ["tweak"],
        "A frozen host no longer kicks the whole lobby: everyone stays connected up to 60 s, guests see a 'host not responding' pop-up, low-memory warning and clean-up in orbit, freeze recorder. Install on every player.", "release/icon.png"),
    "9_7_8/978s_Performance_Fixes": ("9-7-8/LC_PerformanceFixes", "v", "978's Performance Fixes", "performance", ["tweak"],
        "Memory and freeze fixes the other performance mods don't cover: Universal Radar's terrain rebuild on moons like Vow (10.7 s and +1.5 GB down to 1.2 s and +54 MB) suit pictures that load only when seen or worn (0.7 GB less with 136 suits), and an optional texture cap, off by default. Each player chooses for themselves.", "release/icon.png"),
    "9_7_8/Company_Armor": ("9-7-8/LC_CompanyArmor", "v", "Company Armor", "gear", ["content"],
        "Armor you wear, bought per player from the store (its own section) or researched with Company R&D: eight tiers drawn on your body, pieces against knockback, lifting, head grabs and webs, and wards against one-shot kills (with Company R&D).", "release/icon.png"),
    "9_7_8/Armor_Tailor": ("9-7-8/LC_ArmorTailor", "v", "Armor Tailor", "cosmetics-suits", ["content"],
        "Recolour Company Armor's armor like Suit Tailor's suits: an Armor tab next to Suits with main and trim colours, patterns, glow and Match my suit; everyone sees your looks. Needs Suit Tailor and Company Armor.", "release/icon.png"),
    "9_7_8/Extermination_Crew": ("9-7-8/LC_ExterminationCrew", "v", "Extermination Crew", "kill-monsters", ["content"],
        "Kill monsters for scrap: every kill drops vanilla scrap and leaves a body to sell, half the floor scrap, monsters stop spawning at 10 PM, and clearing a moon earns a reward by dropship at the Company; `monsters` on the terminal.", "release/icon.png"),
    "9_7_8/Monster_Framework": ("9-7-8/LC_MonsterFramework", "v", "Monster Framework", "library", ["content"],
        "A base for monster mods: rigged models move without animations, shared health and damage with a public API, per-monster settings, Coroner and Extermination Crew support. Adds no monsters on its own.", "release/icon.png"),
    "9_7_8/Virox_Drone": ("9-7-8/LC_ViroxDrone", "v", "Virox Drone", "new-monsters", ["content"],
        "A weak glowing drone that turns every body and corpse into more drones; swarms follow their oldest, flee what they can't beat, then hunt monsters and crews. Built on Monster Framework.", "release/icon.png"),
    "9_7_8/Goss_Whale": ("9-7-8/LC_GossWhale", "v", "Goss Whale", "new-monsters", ["content"],
        "A huge glowing whale drifts over the moons and rests on the ground now and then. It leaves everyone alone, and fights back only against whoever hurts it, Old Birds included. Built on Monster Framework.", "release/icon.png"),
    "9_7_8/Goss_Eel": ("9-7-8/LC_MonsterFramework", "Goss_Eel-v", "Goss Eel", "new-monsters", ["content"],
        "A truck-length eel that swims through the air: it circles above the edge of the map and dives on baboon hawks, manticoils and tulip snakes. It leaves the crew alone unless they crowd its prey, hit it, or it has gone hungry. Built on Monster Framework.", "monsters/GossEel/release/icon.png"),
    "9_7_8/Ship_Arcade": ("9-7-8/LC_ShipArcade", "v", "Ship Arcade", "ship-looks", ["content"],
        "A Game Boy arcade cabinet on the ship: a free game comes with it, your own ROMs stay on your PC, and the crew shares high scores.", "release/icon.png"),
    "9_7_8/Ship_Trampoline": ("9-7-8/LC_ShipTrampoline", "v", "Ship Trampoline", "ship-looks", ["content"],
        "A trampoline as ship furniture: hold jump to bounce higher, up to the ceiling.", "release/icon.png"),
    "9_7_8/Penny_Slot": ("9-7-8/LC_PennySlot", "v", "Penny Slot", "other", ["content"],
        "One LethalCasino slot machine on the ship: it takes credits and pays in silver bars. Needs LethalCasino and Silver Bars.", "release/icon.png"),
    "9_7_8/Quiet_Logs": ("9-7-8/LC_QuietLogs", "v", "Quiet Logs", "other", ["tweak"],
        "Mutes the game's own puma and hoarding bug debug lines (over 140,000 lines in ten minutes in one session); never hides warnings, errors or other mods' lines.", "release/icon.png"),
    "9_7_8/Unstuck": ("9-7-8/LC_Unstuck", "v", "Unstuck", "other", ["tweak"],
        "A /stuck chat command that moves you to the nearest solid ground you can walk from; the host checks it and it has a cooldown.", "release/icon.png"),
    "9_7_8/VileVendingAtCompany": ("9-7-8/LC_ModForks", "VileVendingAtCompany-v", "Vile Vending At The Company", "other", ["tweak"],
        "The Vile Vending Machine never spawns on moons; exactly one stands at the Company each time the ship lands there. Our own add-on for the Vile Vending Machine v81 Fork.", "VileVendingAtCompany/thunderstore/icon.png"),
    "9_7_8/Lazy_Monsters": ("9-7-8/LC_LazyMonsters", "v", "Lazy Monsters", "performance", ["tweak"],
        "A proof of concept: frees the textures of monsters that aren't around and brings them back before they are seen. Saves little (about 58 MB in orbit in a 379-mod pack with the texture cap at Half); off until you turn Report only off.", "release/icon.png"),
    "9_7_8/Lategame_Research": ("9-7-8/LC_LategameResearch", "v", "Lategame Research", "late-game", ["content"],
        "Every Lategame Upgrades upgrade becomes a Company R&D research project: research it with scrap instead of buying it, with no level cap; Company R&D projects a Lategame Upgrade does the same as are hidden.", "release/icon.png"),
    "9_7_8/Swimming_Lessons": ("9-7-8/LC_SwimmingLessons", "v", "Swimming Lessons", "gear", ["content"],
        "Swim in water, climb out of ditches and float up out of quicksand, once the crew buys Swimming Lessons and Sand Lessons (store or Lategame Upgrades' menu).", "release/icon.png"),
    "9_7_8/loaforcsSoundAPI_LethalCompany_v81_Fork": ("9-7-8/LC_ModForks", "loaforcsSoundAPI_LethalCompany_v81_Fork-v",
        "loaforcsSoundAPI LethalCompany v81 Fork", "library", ["tweak"], "Our v81 fork of loaforc's SoundAPI add-on.", None),
    "9_7_8/VoodooEnemy_v81_Patch": ("9-7-8/LC_ModForks", "VoodooEnemy_v81_Patch-v", "VoodooEnemy v81 Patch", "library", ["tweak"],
        "Added automatically when you pick VoodooEnemy.", "VoodooEnemy/thunderstore/icon.png"),
    "9_7_8/VileVendingMachine_v81_Fork": ("9-7-8/LC_ModForks", "VileVendingMachine_v81_Fork-v", "Vile Vending Machine v81 Fork", "library", ["content"],
        "Installed instead of Vile Vending Machine, which fails on v81.", "VileVendingMachine/thunderstore/icon.png"),
    "9_7_8/SkullEnemy_v81_Fork": ("9-7-8/LC_ModForks", "SkullEnemy_v81_Fork-v", "Skull Enemy v81 Fork", "library", ["content"],
        "Installed instead of Skull Enemy, which can't kill on v81.", "SkullEnemy/thunderstore/icon.png"),
    "9_7_8/HoarderBugUseItems_v81_Patch": ("9-7-8/LC_ModForks", "HoarderBugUseItems_v81_Patch-v", "HoarderBugUseItems v81 Patch", "library", ["tweak"],
        "Added automatically when you pick HoarderBugUseItems.", "HoarderBugUseItems/thunderstore/icon.png"),
    "9_7_8/Diversity_v81_Patch": ("9-7-8/LC_ModForks", "Diversity_v81_Patch-v", "Diversity v81 Patch", "library", ["tweak"],
        "Added automatically when you pick Diversity.", "Diversity/thunderstore/icon.png"),
    "9_7_8/LCSoundTool_v81_Fork": ("9-7-8/LC_ModForks", "LCSoundTool_v81_Fork-v", "LCSoundTool v81 Fork", "library", ["tweak"],
        "Our v81 fork of no00ob's LCSoundTool (deprecated); replaces the original when both are installed.", "LCSoundTool/thunderstore/icon.png"),
    "9_7_8/CustomSounds_v81_Fork": ("9-7-8/LC_ModForks", "CustomSounds_v81_Fork-v", "CustomSounds v81 Fork", "library", ["tweak"],
        "Our v81 fork of Clementinise's CustomSounds (deprecated); replaces the original when both are installed.", "CustomSounds/thunderstore/icon.png"),
    "9_7_8/LethalExpansion_v81_Fork": ("9-7-8/LC_ModForks", "LethalExpansion_v81_Fork-v", "LethalExpansion v81 Fork", "library", ["tweak"],
        "Installed instead of LethalExpansion, which fails on v81.", "LethalExpansion/thunderstore/icon.png"),
    "9_7_8/LethalExpansionCore_v81_Fork": ("9-7-8/LC_ModForks", "LethalExpansionCore_v81_Fork-v", "LethalExpansionCore v81 Fork", "library", ["tweak"],
        "Installed instead of LethalExpansionCore, which fails on v81.", "LethalExpansion/Core/thunderstore/icon.png"),
    "9_7_8/CosmeticsAsScrap": ("9-7-8/LC_CosmeticsAsScrap", "v", "Cosmetics As Scrap", "cosmetics-suits", ["content"],
        "MoreCompany cosmetics turn up as scrap you find on moons; add the piece to the save's closet at the suit rack, then wear it from there.", "release/icon.png"),
    "9_7_8/No_Locked_Doors": ("9-7-8/LC_NoLockedDoors", "v", "No Locked Doors", "interior-fixes", ["tweak"],
        "No locked doors inside the facility, so no keys or lockpickers needed; lock upgrades and research are hidden. Every player needs it.", "release/icon.png"),
    "9_7_8/Spectate_Bodies": ("9-7-8/LC_SpectateBodies", "v", "Spectate Bodies", "hud", ["tweak"],
        "When you're dead you can spectate the crew's bodies, not only the living.", "release/icon.png"),
    "9_7_8/Store_Sections": ("9-7-8/LC_StoreSections", "v", "Store Sections", "hud", ["tweak"],
        "The terminal store sorted into sections, weapons on top.", "release/icon.png"),
    "9_7_8/Silver_Bars": ("9-7-8/LC_SilverBars", "v", "Silver Bars", "scrap", ["content"],
        "Silver bars worth $1 to $10,000 that always keep their value; mods pay out in bars (delivered at the Company) and the store sells them at face value.", "release/icon.png"),
}
# Why we made each fork (her ask, 2026-12-04): the mods that need it, or the feature we like, plus what v81 broke.
# Shown under each fork on mine.html. Every fork in OURS (id ending _v81_Fork / _v81_Patch) needs a line here.
FORK_WHY = {
    "9_7_8/loaforcsSoundAPI_LethalCompany_v81_Fork": "Needed by: LETHALRESONANCE, Ardie's Ambient Music and PowerSounds (on the list); the add-on was in our 2026.11.27.01 pack. The original threw an error at every landing on v81.",
    "9_7_8/VoodooEnemy_v81_Patch": "Kept for: the Voodoo Enemy monster (in the friends pack). On v81 the original's AI never ran.",
    "9_7_8/VileVendingMachine_v81_Fork": "Kept for: the Vile Vending Machine monster (in the friends pack). On v81 the original never finished setting up.",
    "9_7_8/SkullEnemy_v81_Fork": "Kept for: the Skull Enemy monster (in the friends pack). On v81 the original threw an error every frame it touched a player and never killed anyone.",
    "9_7_8/HoarderBugUseItems_v81_Patch": "Kept for: hoarding bugs that use the items they pick up (in the friends pack). On v81 a bug holding a walkie-talkie threw an error every frame and its AI stopped.",
    "9_7_8/Diversity_v81_Patch": "Kept for: Diversity: Remastered's monsters and reworks (Walker, Watcher, the Void, revamped Bracken and more), one of the most downloaded mods. On v81 the original does nothing at all.",
    "9_7_8/LCSoundTool_v81_Fork": "Needed by: Creepy Girl and Freddy Bracken Sounds (in the friends pack), CustomSounds and 24 more sound mods on the list. The original still works on v81 but is deprecated.",
    "9_7_8/CustomSounds_v81_Fork": "Needed by: Creepy Girl and Freddy Bracken Sounds (in the friends pack) and 23 more sound packs on the list. The original still works on v81 but is deprecated; ours also wins over old copies bundled inside sound packs.",
    "9_7_8/LethalExpansion_v81_Fork": "Needed by: Springfield, AllTheScrap, Druggie and Trophy (on the list). On v81 the original fails (about 17,600 errors a session).",
    "9_7_8/LethalExpansionCore_v81_Fork": "Needed by: PlushiesPlus, AlltheScrapsMod and MikuScrap (on the list). On v81 the original fails (about 6,800 errors a session).",
}
# the original each fork comes from (her ask, 2026-12-04: show when the original was last updated; the page
# reads that original row's last_updated / deprecated, which fetch-sizes.py keeps current)
FORK_ORIGINAL = {
    "9_7_8/loaforcsSoundAPI_LethalCompany_v81_Fork": "loaforc/loaforcsSoundAPI_LethalCompany",
    "9_7_8/Diversity_v81_Patch": "IntegrityChaos/Diversity",
    "9_7_8/LethalExpansionCore_v81_Fork": "jockie/LethalExpansionCore",
    "9_7_8/LethalExpansion_v81_Fork": "HolographicWings/LethalExpansion",
    "9_7_8/LCSoundTool_v81_Fork": "no00ob/LCSoundTool",
    "9_7_8/CustomSounds_v81_Fork": "Clementinise/CustomSounds",
    "9_7_8/VoodooEnemy_v81_Patch": "Cantan/VoodooEnemy",
    "9_7_8/VileVendingMachine_v81_Fork": "MeatBallDemon/VileVendingMachine",
    "9_7_8/SkullEnemy_v81_Fork": "Mikusch/SkullEnemy",
    "9_7_8/HoarderBugUseItems_v81_Patch": "mattplays/HoarderBugUseItems",
}
for _mid in OURS:
    if re.search(r"_v81_(Fork|Patch)$", _mid) and _mid not in FORK_WHY: sys.exit(f"{_mid} is a fork but has no FORK_WHY line")
    if re.search(r"_v81_(Fork|Patch)$", _mid) and _mid not in FORK_ORIGINAL: sys.exit(f"{_mid} is a fork but has no FORK_ORIGINAL entry")
# Live multi-player: played by real people together (her definition, 2026-12-04: "a session like we had tonight").
# Versions in her Friends Pack profile during the 2026-12-04 friends session (5-8 players). mine.html shows these
# plus the test level of the newest version (TESTED, or live if the newest version is one of these).
LIVE = {
    "9_7_8/CompanyRnD": "0.5.5", "9_7_8/CrewExpendable": "0.1.4", "9_7_8/SuitTailor": "0.3.2",
    "9_7_8/LazyMoons": "0.1.0", "9_7_8/PegasusInAJar": "0.1.3", "9_7_8/ColliderFix": "0.1.2",
    "9_7_8/ShipPainter": "0.1.0", "9_7_8/BlameFinder": "0.2.0", "9_7_8/Modpack_Harmonizer": "0.1.3, 0.1.4",
    "9_7_8/No_Unfair_Traps": "0.2.0 (as No Turrets)", "9_7_8/CustomSounds_v81_Fork": "81.1.0",
    "9_7_8/LCSoundTool_v81_Fork": "81.1.0", "9_7_8/HoarderBugUseItems_v81_Patch": "81.0.0",
    "9_7_8/SkullEnemy_v81_Fork": "81.0.0",
    "9_7_8/VileVendingMachine_v81_Fork": "81.0.0", "9_7_8/VoodooEnemy_v81_Patch": "81.0.0",
}
LIVE_DATE = "2026-12-04"
# Our test records (each repo's README Testing section / TESTING.md). Nothing here has been played by two people yet.
NOBODY = " Nobody has played it with a second player yet."
TESTED = {
    "9_7_8/Monster_Framework": ("lan", "2026-12-10 (0.1.0): in-game self-test 63 of 63 with the Core essentials, Blame Finder, Coroner, Extermination Crew and EverythingCanDie Alternative, with three monsters on rigged models; an automated host + client run (two game copies on one PC) passed." + NOBODY),
    "9_7_8/Virox_Drone": ("lan", "2026-12-17 (0.1.0): solo design suite 97 of 97 (bodies, corpses, swarm, flee, killable rule, 30-drone stress at 60 fps) and an automated host + client run (two game copies on one PC) 12/12 and 14/14 with the Core essentials, Blame Finder, Monster Framework, Extermination Crew and Crew Expendable." + NOBODY),
    "9_7_8/Goss_Whale": ("lan", "2026-12-17 (0.1.2): automated host + client run (two game copies on one PC) 8 of 8 + 9 of 9 (same size, height and glow colour on both; a joiner's hit makes it go after the joiner only); solo self-test 19 of 19 on Experimentation with the Core essentials and Blame Finder (size against the ship, flying height, colour-cycling glow, leaves players alone, blast damage and blame, chases and hits only the player who hurt it, dies and falls). Not yet over LAN; the Old Bird check was skipped (none spawned)." + NOBODY),
    "9_7_8/Modpack_Harmonizer": ("lan", "0.1.16 (2026-12-06: ShipInventory chute blocked tip, light cookie overflow, GetLootForKills values for guests, SCP-939 path requests): automated one-player and two-copy LAN runs, parts off and on. 0.1.15 (2026-12-06: SCP-498 mute, Loudness cap), 0.1.14 (2026-12-06: the Boombox Controller belt slot part now really patches its slot check) and 0.1.13 (2026-12-06: ShipInventory chute, item slot guard, Boombox Controller belt slot) were not run in a game by us before release; the user tests them live. 2026-12-06 (0.1.12): automated two-copy LAN runs (off and on) checked its join and leave handlers, terminal after a leaver and LethalHands tulip snakes parts; 2026-12-05: its dropship, fines window, moon filter, SCP-427-1 and sea mine parts in automated one-player runs (off and on). 2026-12-03: two automated host + client runs (two game copies on one PC) checked its suits part; 2026-12-04: 0.1.2's startup, MemeSoundboard and MirrorDecor fixes in automated one-player runs of a ~125-mod pack. The firing and kill parts were tested as the older separate mods; the tweaks part has never been run." + NOBODY),
    "9_7_8/CompanyRnD": ("lan", "2026-12-09 (0.14.0, more API for other mods and a scrap share for projects with no recipe): in-game self-test 233 of 233 with the Core essentials and Blame Finder; the new API ran in Lategame Research's self-test (34 of 34) and two-copy LAN run (0 differences). 2026-12-09 (0.13.0, research with levels for other mods): in-game self-test 233 of 233 with the Core essentials and Blame Finder; the new API also ran in Company Armor's self-test and two-copy LAN run. 2026-12-09 (0.12.0, Wider Ship / 2 Story Ship fix and an item API for other mods): in-game self-test 233 of 233 with the Core essentials and Blame Finder, again with Wider Ship and 2 Story Ship installed, and the release zip in an automated two-copy LAN run (0 differences). 2026-12-09 (0.11.0, unlocked gear in the game's store, even scrap spread): in-game self-test 225 of 225 with the Core essentials and Blame Finder, and the release zip in an automated two-copy LAN run (0 differences). 2026-12-09 (0.10.0, CRD SCRAP): in-game self-test 216 of 216 with the Core essentials and Blame Finder, and the release zip in an automated two-copy LAN run (0 differences). 2026-12-09 (0.9.0, set packed-up traps back down): in-game self-test 202 of 202 with the Core essentials and Blame Finder, and the release zip in an automated two-copy LAN run (0 differences). 2026-12-09 (0.8.0, weapons research and the mines fix): in-game self-tests with the Core essentials and Blame Finder (full 187 of 187, weapons 16 of 16 and 28 of 28 with WiseWeapons and SCPWeapons, three landings in the mines) and the release zip in an automated two-copy LAN run (0 differences). 2026-12-06 (0.6.0): in-game self-test 174 of 174 with the Core essentials and Blame Finder, and an automated two-copy LAN run at the Company (a guest hands scrap to the robot and confirms the finished research; host 12 of 12, guest 10 of 10, 0 differences)." + NOBODY),
    "9_7_8/SuitTailor": ("lan", "2026-12-10 (0.5.0, add-on tabs): main-menu test 17 of 17 with Armor Tailor's tab added, and Armor Tailor's self-tests with and without MoreCompany and over LAN. 2026-12-03: 0.3.0 in automated host + client runs (its own self-test, with and without MoreCompany); 0.3.1's menu checks and 0.3.2 in the friends pack run, one player." + NOBODY),
    "9_7_8/LazyCosmetics": ("lan", "2026-12-06 (0.1.0): measured one-player runs with the Core essentials, Sluka-CosmeticMegapack and Blame Finder (about 475 MB less at the menu, 390 MB less in orbit; menu preview, Masked and dead body checks passed with and without it), and two automated two-copy LAN runs (both with it, and a client without it: each saw the other's cosmetics, on the body and a Masked; 0 differences)." + NOBODY),
    "9_7_8/LazyMoons": ("lan", "2026-12-02: an automated host + client run (two game copies on one PC) passed; 2026-11-28: memory and landing runs, one player." + NOBODY),
    "9_7_8/CrewExpendable": ("lan", "2026-12-12 (0.3.0): in-game self-test 82 of 82 with the Core essentials, Suit Tailor, Modpack Harmonizer and Blame Finder, incl. the new gear-weight API checks. 2026-12-06 (0.2.0): in-game self-test 79 of 79 with the Core essentials, Suit Tailor and Blame Finder, and the release build in an automated two-copy LAN run with them (0 host/client differences, no errors from the mod)." + NOBODY),
    "9_7_8/PegasusInAJar": ("lan", "2026-12-09 (0.5.0, the haynet calls wild pegasi): in-game self-tests with the Core essentials and Blame Finder (features 197 of 197, plain 55 of 55) and the release zip in an automated two-copy LAN run (0 differences). 2026-12-08 (0.4.0, public API, wild pegasi on every moon): in-game self-tests with the Core essentials and Blame Finder (features 191 of 191 with the API checks, basics 55 of 55, leaving 36 of 36) and the release zip in an automated two-copy LAN run (0 differences). 2026-12-07 (0.3.0): in-game self-tests with the Core essentials and Blame Finder (Crystallum 13 of 13, basics 55 of 55, features 169 of 169, hazards 40 of 40, leaving 36 of 36, with Company R&D 87 of 87), a copy of a real 0.2.0 save loading cleanly, and the release zip in an automated two-copy LAN run (0 differences). 0.2.0 was played by two people on 2026-12-06 (taming and the figurine worked; the Crystallum bug they found is fixed in 0.3.0)."),
    "9_7_8/ColliderFix": ("lan", "2026-12-02: 0.1.1 alone in an automated host + client run (passed); measuring runs with the build that became 0.1.0, one player. 0.1.2 is 0.1.1 without the test code and hasn't been run in the game." + NOBODY),
    "9_7_8/ShipPainter": ("lan", "2026-12-03: in-game self-tests (66 of 66, one player, also with ShipWindows, Wider Ship and 2 Story Ship) and an automated host + client run." + NOBODY),
    "9_7_8/No_Unfair_Traps": ("lan", "2026-12-09 (0.4.1): automated solo runs on Titan with the Core essentials and Blame Finder, without Company R&D on the default modes (turrets and spike traps off, the rest as in the game), and a two-copy LAN run (0 differences). 2026-12-08 (0.4.0): solo runs on Titan and Artifice, with Company R&D, and a two-copy LAN run, all checks passing. " + NOBODY),
    "9_7_8/No_Deadly_Jumps": ("lan", "2026-12-09 (0.1.0): automated one-player game test on Experimentation with the Core essentials and Blame Finder (six Facility rooms taken out, none built; all loaded layouts checked) and a two-copy LAN run (the client used the host's list, same interior, 0 differences). Modded interiors' rooms not built in a test yet. " + NOBODY),
    "9_7_8/Death_Notice": ("lan", "2026-12-08 (0.1.0): automated two-copy LAN runs on Experimentation with Coroner, the Core essentials and Blame Finder: the living host and the spectating dead client both showed the pop-up with the same Coroner line (pictures checked); with NeedsSignalTranslator on, no pop-up without the translator and a pop-up once it was bought; 0 differences, nothing from it in Blame Finder's report." + NOBODY),
    "9_7_8/Lategame_Research": ("lan", "2026-12-09 (0.1.0): in-game self-test with the Core essentials (Lategame Upgrades 3.14.3), Blame Finder and Company R&D 0.14.0: 34 of 34 (all 63 upgrades are projects with scrap, the hidden pairs, both cap modes, the lgu store refusing to sell them, research levelling Stimpack past its cap with the health, a kept cap, a one-time upgrade, Lategame Upgrades' save), and an automated two-copy LAN run (9 of 9: the joiner got the levels and the health; 0 differences)." + NOBODY),
    "9_7_8/Extermination_Crew": ("lan", "2026-12-10 (0.2.0, monster bodies; takes over the Sell Bodies v81 Fork): in-game self-test 78 of 78 with the Core essentials, Blame Finder and EverythingCanDie Alternative, and an automated two-copy LAN run (host 3 of 3, joiner 8 of 8: the joiner builds the same body with the host's value; 0 differences). 2026-12-09 (0.1.0): in-game self-tests with the Core essentials, Blame Finder and EverythingCanDie Alternative (the Friends Pack's monster settings): Experimentation 63 of 63 (which monsters can hurt, kills and drops, the lists, the 10 PM cut-off, clearing the moon, the terminal page, the end-of-day line, the reward saved), the Company 6 of 6 (the reward on the dropship), and an automated two-copy LAN run (12 of 12: the joiner saw the count, the drop's value and the end-of-day line; 0 differences)." + NOBODY),
    "9_7_8/Armor_Tailor": ("lan", "2026-12-10 (0.1.0): in-game self-tests on Experimentation with the Core essentials and Blame Finder, with MoreCompany (27 of 27) and without (27 of 27: the Armor tab in Suit Tailor's own screen), and an automated two-copy LAN run (25 of 25 on each side: each saw the other's armor in their look; 0 differences)." + NOBODY),
    "9_7_8/Company_Armor": ("lan", "2026-12-10 (0.3.0, look API for Armor Tailor): ran in Armor Tailor's self-tests (27, 27 and 25 + 25 of the same, 0 fail). 2026-12-09 (0.2.0, Company R&D optional; the game's store without it): in-game self-tests on Experimentation with the Core essentials and Blame Finder, without Company R&D (31 of 31: the store section, BUY, the dropship, putting it on, no wards) and with it (98 of 98). 2026-12-09 (0.1.0): in-game self-test on Experimentation with Company R&D 0.13.0, the Core essentials and Blame Finder (98 of 98: every tier, piece and ward, wear, breaking, saving, the HUD, armor drawn on the body) and an automated two-copy LAN run (host 8 of 8, guest 12 of 12: each saw the other's armor, wear and breaking stayed in step; 0 differences)." + NOBODY),
    "9_7_8/Swimming_Lessons": ("lan", "2026-12-08 (0.1.0): automated one-player runs on March (Rainy) with the Core essentials and Blame Finder, with and without Lategame Upgrades (all 17 and 21 checks), with Company R&D and Modpack Harmonizer in each of its three swimming choices, and a two-copy LAN run where the guest buys and floats; 0 differences, nothing from it in Blame Finder's report." + NOBODY),
    "9_7_8/978s_Performance_Fixes": ("lan", "2026-12-24 (0.3.2; LAN runs on 0.3.1): two-copy LAN runs on one PC with a small pack (a Vow landing, suit changes while the client joins): same state on both sides, no errors from it. Also measured one-player runs on a 379-mod pack with Blame Finder, one landing on Vow each: without the mod, terrain detail Medium, texture cap Off and Half, lazy suits off and on, and a scripted suit-rack test on a copy of a real save (four pages, a suit change); 0.3.0: texture cap Max1024, Half and Quarter with pictures on a fixed map seed, fast type lookups off against on, the loading banner with the Esc menu opened; no errors from it, Universal Radar, TerraMesh or More Suits." + NOBODY),
    "9_7_8/Host_Lifeline": ("lan", "2026-12-12 (0.1.0): automated two-copy LAN runs on Experimentation with the Core essentials and Blame Finder, host frozen 40 s: the guest stayed connected and saw 'host not responding' then 'host is back', the freeze was recorded, the low-memory pop-up and clean-up in orbit worked (all checks passed on both sides); a control run with the game's own 30 s wait kicked the guest. Not tested over Steam or with a real out-of-memory freeze." + NOBODY),
    "9_7_8/CosmeticsAsScrap": ("group", "2026-12-12 (0.1.1): loads in an automated full-pack solo run (Extermination Company Modpack D24) with Blame Finder; no errors from it. Not played by people."),
    "9_7_8/Goss_Eel": ("group", "2026-12-25 (0.1.1): loaded in automated full-pack solo runs (379 mods) with Blame Finder, with no error of its own; the eel itself was not watched in those runs. Not played by people."),
    "9_7_8/Ship_Arcade": ("group", "2026-12-25 (0.2.0): loaded in automated full-pack solo runs (379 mods) with Blame Finder; one error line per run from DawnLib about the cabinet (\"Parenting of object: ShipArcade(Clone) failed\"); the cabinet was not played in those runs. Not played by people."),
    "9_7_8/Ship_Trampoline": ("group", "2026-12-25: loaded in automated full-pack solo runs (379 mods) with Blame Finder, with no error of its own; its features were not exercised in those runs. Not played by people."),
    "9_7_8/Penny_Slot": ("group", "2026-12-25: loaded in automated full-pack solo runs (379 mods) with Blame Finder, with no error of its own; its features were not exercised in those runs. Not played by people."),
    "9_7_8/Quiet_Logs": ("group", "2026-12-25: loaded in automated full-pack solo runs (379 mods) with Blame Finder, with no error of its own; its features were not exercised in those runs. Not played by people."),
    "9_7_8/Unstuck": ("group", "2026-12-25: loaded in automated full-pack solo runs (379 mods) with Blame Finder, with no error of its own; its features were not exercised in those runs. Not played by people."),
    "9_7_8/VileVendingAtCompany": ("group", "2026-12-25: loaded in automated full-pack solo runs (379 mods) with Blame Finder, with no error of its own; its features were not exercised in those runs. Not played by people."),
    "9_7_8/Lazy_Monsters": ("lan", "2026-12-24 (0.1.0): automated full-pack solo runs (379 mods) with Blame Finder: 107 textures of 25 monsters freed and brought back over three landings, longest frame 8 ms, four monsters pictured with their textures; one automated host + client run on a small pack with no differences. The shipped defaults with only Report only switched off were not run." + NOBODY),
    "9_7_8/No_Locked_Doors": ("group", "2026-12-12 (0.1.1): automated full-pack solo run (D24) with Blame Finder: 3 doors the game would have locked stayed unlocked on Experimentation; lockpicker research and Lategame Upgrades lock upgrades hidden. Not played by people."),
    "9_7_8/Spectate_Bodies": ("group", "2026-12-12 (0.1.0): loads in an automated full-pack solo run (D24) with Blame Finder; no errors from it. Not checked by hand yet."),
    "9_7_8/Store_Sections": ("group", "2026-12-12 (0.1.0): loads in an automated full-pack solo run (D24) with Blame Finder; the store page wasn't opened in that run."),
    "9_7_8/Silver_Bars": ("group", "2026-12-13 (0.1.5): solo delivery test 27/27 with Blame Finder; loads in an automated full-pack solo run (D25)."),
    "9_7_8/Trail_Lines": ("lan", "2026-12-12 (0.4.0): solo self-test on Titan (24 of 24): markers off the ground 752 -> 6 of 5,021, metres of very steep slope on the lines 225 -> 1.8; arrows checked in pictures inside and outside. 2026-12-08 (0.2.0): the lines on the ship's monitor, solo on March (19 of 19, twice) and a two-copy LAN run on Vow (monitor checks passed on both sides; client 19 of 19, host 17 of 19 because the smoke test took the host back to the ship mid-test). 2026-12-06 (0.1.1): new default lines and colours, solo on March in rain (15 of 15, a 0.1.0 settings file moved to the new defaults) and a two-copy LAN run on Vow (15 of 15 each side, 0 differences). (0.1.0): in-game self-tests with the Core essentials and Blame Finder, solo on March and Vow in rain and on Experimentation (all checks passed; plain paths' metres in hazards cut from 2,677 to 653 on March and 440 to 21 on Vow), and an automated two-copy LAN run on Vow (15 of 15 each side, 0 differences); a client without it was refused." + NOBODY),
    "9_7_8/BlameFinder": ("group", "2026-12-04: three automated one-player runs with mod lists; it now runs in every multi-mod smoke test here." + NOBODY),
    "9_7_8/loaforcsSoundAPI_LethalCompany_v81_Fork": ("lan", "2026-12-02: an automated host + client run (two game copies on one PC); one-player runs alone and with LETHALRESONANCE." + NOBODY),
    "9_7_8/VoodooEnemy_v81_Patch": ("group", "2026-12-04: automated one-player runs alone (the ghost chased, teleported and killed a player; Coroner named it) and in the ~145-mod friends pack." + NOBODY),
    "9_7_8/VileVendingMachine_v81_Fork": ("lan", "2026-12-04: automated one-player runs alone and in the ~145-mod friends pack, and two automated host + client runs; trading and the grab weren't exercised." + NOBODY),
    "9_7_8/SkullEnemy_v81_Fork": ("lan", "2026-12-04: automated one-player runs alone and with Coroner, LethalConfig and FixPluginTypesSerialization (the Skull killed the player; Coroner named it), and a host + client run." + NOBODY),
    "9_7_8/HoarderBugUseItems_v81_Patch": ("lan", "2026-12-04: automated one-player runs (a hoarding bug used a walkie, 0 errors; shot the player, Coroner named it) and a host + client run." + NOBODY),
    "9_7_8/Diversity_v81_Patch": ("lan", "2026-12-02: automated host + client runs (two game copies on one PC; the client saw one more Floppy Disk than the host); one-player runs alone and in a 70-mod pack." + NOBODY),
    "9_7_8/LCSoundTool_v81_Fork": ("lan", "2026-12-02: an automated host + client run (two game copies on one PC); one-player runs alone, with the original and in a large pack." + NOBODY),
    "9_7_8/CustomSounds_v81_Fork": ("lan", "2026-12-02: an automated host + client run (two game copies on one PC); one-player runs alone, with the original and in a large pack." + NOBODY),
    "9_7_8/LethalExpansion_v81_Fork": ("lan", "2026-12-02: an automated host + client run (two game copies on one PC); one-player runs alone, with the original and with mods that need it." + NOBODY),
    "9_7_8/LethalExpansionCore_v81_Fork": ("lan", "2026-12-02: an automated host + client run (two game copies on one PC); one-player runs alone, with the original and with mods that need it." + NOBODY),
}
# ours, but not listed any more: why, what replaces it (pack codes that name it tick that instead), its GitHub repo
RETIRED = {
    "9_7_8/SellBodiesFixed_v81_Fork": ("Retired 2026-12-10: our Extermination Crew 0.2.0 leaves a body for every kill (made from the monster's own model). For Sell Bodies itself, use Entity378's maintained original.",
        "9_7_8/Extermination_Crew", "9-7-8/LC_ModForks"),
    "9_7_8/No_Turrets": ("Renamed 2026-12-04 to No Unfair Traps (same GitHub repo, now LC_NoUnfairTraps).",
        "9_7_8/No_Unfair_Traps", "9-7-8/LC_NoUnfairTraps"),
    "9_7_8/Firing_And_Team_Wipe_Patcher": ("Deprecated 2026-12-03: merged into our Modpack Harmonizer (its firing and team wipes part); its GitHub repo is archived.",
        "9_7_8/Modpack_Harmonizer", "9-7-8/LC_FiringAndTeamWipePatcher"),
}

def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8").stdout

def ts_json(url):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
    except Exception: return None

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
d = json.load(open("data/mods.json", encoding="utf-8"))
pk = json.load(open("data/packages.json", encoding="utf-8"))
have = {m["id"]: m for m in d["mods"]}
listed, page = {}, 1   # our packages Thunderstore shows (hidden ones aren't listed)
while True:
    lst = ts_json(f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?q=9_7_8&page={page}") or {"results": [], "next": None}
    listed.update({r["name"]: r for r in lst["results"] if r["namespace"] == "9_7_8"})
    if not lst["next"]: break
    page += 1
releases = {}
tmp = tempfile.mkdtemp(prefix="mb-ours-")
added, updated = [], []
for mid, (repo, prefix, title, section, kind, why, icon_path) in OURS.items():
    if repo not in releases:
        releases[repo] = json.loads(gh("release", "list", "-R", repo, "--limit", "200", "--json", "tagName,isPrerelease,isDraft,publishedAt"))
    pat = re.compile(r"^v\d" if prefix == "v" else "^" + re.escape(prefix) + r"\d")
    fam = sorted((r for r in releases[repo] if not r["isDraft"] and pat.match(r["tagName"])), key=lambda r: r["publishedAt"])
    if not fam: sys.exit(f"no release for {mid} in {repo}")
    rel = fam[-1]; tag = rel["tagName"]
    info = json.loads(gh("release", "view", tag, "-R", repo, "--json", "assets,url"))
    zips = [a for a in info["assets"] if a["name"].endswith(".zip")]
    if len(zips) != 1: sys.exit(f"{mid} {tag}: expected one zip, found {[a['name'] for a in info['assets']]}")
    z = zips[0]
    out = os.path.join(tmp, z["name"])
    gh("release", "download", tag, "-R", repo, "-p", z["name"], "-D", tmp, "--clobber")
    with zipfile.ZipFile(out) as zf:
        man = json.loads(zf.read("manifest.json").decode("utf-8-sig"))
        icon_bytes = zf.read("icon.png") if "icon.png" in zf.namelist() else None
    os.remove(out)
    ns, nm = mid.split("/")
    if man["name"] != nm: sys.exit(f"{mid}: the release's manifest says {man['name']}")
    key = f"{ns}-{nm}"
    ts = ts_json(f"https://thunderstore.io/api/experimental/package/{ns}/{nm}/")
    # an icon path starting with "main:" is read from the main branch (CAS v0.1.2's tag points at an old draft commit without the icon)
    ref, path = ("main", icon_path[5:]) if icon_path and icon_path.startswith("main:") else (tag, icon_path)
    icon = ts["latest"]["icon"] if ts else f"https://raw.githubusercontent.com/{repo}/{ref}/{path}"
    # 2026-12-25: raw.githubusercontent.com answers "503 Backend.max_conn reached" to about half of a page's icon requests
    # (her phone showed many missing pictures), so a mod that isn't on Thunderstore gets its icon from its release zip,
    # kept in data/icons/ and served by this site
    if not ts and icon_bytes:
        os.makedirs("data/icons", exist_ok=True)
        with open(f"data/icons/{key}.png", "wb") as f: f.write(icon_bytes)
        icon = f"data/icons/{key}.png"
    lr = listed.get(nm)
    m = have.get(mid)
    if not m:
        m = {"id": mid, "namespace": ns, "name": nm, "notes": "", "test_flags": [], "sources": ["ours"], "thunderstore_tags": []}
        d["mods"].append(m); have[mid] = m; added.append(nm)
    else:
        updated.append(nm)
    level, how = TESTED[mid]
    m.update({"title": title, "description": man["description"], "version": man["version_number"],
              "github_repo": repo, "github_tag": tag, "github_url": info["url"], "prerelease": rel["isPrerelease"],
              "last_updated": rel["publishedAt"][:10], "icon": icon, "section": section, "why_here": why,
              "ours_mod": True, "pre_v81": False, "status": "testing" if rel["isPrerelease"] else "works",
              "tested": {"level": level, "how": how}, "downloads": lr["download_count"] if lr else (m.get("downloads") or 0),
              "on_thunderstore": f"https://thunderstore.io/c/lethal-company/p/{ns}/{nm}/" if lr else ""})
    if mid in FORK_WHY: m["fork_why"] = FORK_WHY[mid]
    else: m.pop("fork_why", None)
    if mid in LIVE: m["live_tested"] = {"versions": LIVE[mid], "date": LIVE_DATE}
    else: m.pop("live_tested", None)
    if mid in FORK_ORIGINAL: m["fork_original"] = FORK_ORIGINAL[mid]
    else: m.pop("fork_original", None)
    if lr: m["thunderstore_tags"] = [c["slug"] for c in lr["categories"] if c["slug"] not in ("mods", "bepinex")]
    # uploaded but not listed (hidden): only the unlinked "our mods" page (mine.html) links it, marked hidden
    m.pop("thunderstore_hidden", None)
    if not lr:
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://thunderstore.io/api/experimental/package/{ns}/{nm}/", headers=UA), timeout=30).read()
            m["thunderstore_hidden"] = f"https://thunderstore.io/c/lethal-company/p/{ns}/{nm}/"
        except Exception: pass
    m.setdefault("kind", kind)   # tools/kinds.py has the last word
    if "ours" not in m.setdefault("sources", []): m["sources"].append("ours")
    m.pop("thunderstore_version", None)
    pk[key] = {"size": z["size"], "version": man["version_number"], "deps": [x.rsplit("-", 1)[0] for x in man["dependencies"]],
               "created": fam[0]["publishedAt"][:10], "updated": rel["publishedAt"][:10], "downloads": m["downloads"],
               "deprecated": False, "description": man["description"], "icon": icon, "github": f"{repo}@{tag}"}
    print(f"{nm}: {tag}{' (pre-release)' if rel['isPrerelease'] else ''} {rel['publishedAt'][:10]}, {z['size']} bytes, deps {pk[key]['deps']}")
# the Modpack Harmonizer is pinned and yellow, and the page ticks it for everyone unless they untick it
for m in d["mods"]:
    if m["id"] == "9_7_8/Modpack_Harmonizer": m["pinned"] = True; m["highlight"] = "yellow"
    elif m.get("ours_mod"): m.pop("pinned", None); m.pop("highlight", None)
# originals whose "Use instead" points at one of ours: link its GitHub release
for m in d["mods"]:
    f = m.get("fork")
    if f:
        r = re.search(r"/p/9_7_8/([^/]+)/", f.get("url", ""))
        o = have.get(f"9_7_8/{r.group(1)}") if r else None
        if o and o.get("github_url"): f["url"] = o["github_url"]
    if m.get("install_instead") and m.get("github_only") and have.get(m["install_instead"], {}).get("github_url"):
        m["github_only"] = have[m["install_instead"]]["github_url"]
# retired mods of ours leave the list
gone = []
for m in [m for m in d["mods"] if m["id"].startswith("9_7_8/") and m["id"] not in OURS]:
    if m["id"] not in RETIRED: sys.exit(f"{m['id']} is ours but not in OURS or RETIRED: add it to one of them")
    d["mods"].remove(m); gone.append(m["id"])
for mid, (why, by, repo) in RETIRED.items():
    d["removed"] = [r for r in d["removed"] if r["id"] != mid] + [{"id": mid, "why": why, "replaced_by": by, "github_repo": repo}]
for m in d["mods"]:   # nothing points at a retired mod any more
    if m.get("patched_by") in RETIRED: m.pop("patched_by"); m.pop("patcher_note", None)
    if m.get("auto_add"): m["auto_add"] = [x for x in m["auto_add"] if x not in RETIRED]
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
json.dump(pk, open("data/packages.json", "w", encoding="utf-8", newline="\n"), separators=(",", ":"), sort_keys=True)
print("added", added, "| updated", updated, "| removed", gone)
