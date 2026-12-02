# Tweak review: overlaps and likely obsolete mods (2026-12-01)

by: claude, reviewed: no. Claude's reading from the mods' descriptions and READMEs; nothing here was tested in game.

"Covers" means the newer or broader mod can do the same job, usually through its config.

| Group | Mods (last updated) | Claude's reading |
|---|---|---|
| Interior chances | NoMineshaft (2024-09), CustomInteriorRate (2024-09, not listed), DynamicInteriorVariety (2024-07), SelectableInteriors (2026-04), **LunarConfig** (2026-07) | SelectableInteriors forces one interior from the terminal; it can't just remove Mineshaft. LunarConfig has a dungeons config with per-moon settings, so it should cover NoMineshaft and CustomInteriorRate. DynamicInteriorVariety (repeat-avoidance) is a different idea. |
| Monster spawn counts | MoreMonsters (2023-12), **LunarConfig** | LunarConfig changes enemy settings per moon; MoreMonsters is the oldest mod on the list. |
| Moon prices | Cheaper_Fuel_Company (2023-12), FreeeeeeMoooooons (2026-01), LethalMoonUnlocks (2026-05), **LunarConfig** | Three ways to change route prices. LethalMoonUnlocks adds progression; the other two are one-setting jobs LunarConfig also does. |
| Monsters leaving the facility | StarlancerEnemyEscape (2026-04), LethalEscapeUpdated (2026-07) | Same idea; pick one. They'd likely fight if both are on. |
| Monsters and traps hurting each other | FairAI (2026-07), Symbiosis (2024-07), Natural_selection (2026-04) | Overlap (her FairAI + Symbiosis patch idea is in lc-mod-ideas.md). Natural_selection is monsters fighting each other, which FairAI doesn't do. |
| Loot when monsters die | MobDrops (2024-01), GetLootForKills (2024-07) | Same idea; GetLootForKills is newer and from FairAI's author. |
| Selling dead monsters | SellBodiesFixed (2026-10), Enhanced_Monsters (2026-05) | Enhanced_Monsters says it also lets you sell kills, plus ranks. Likely overlap. |
| Tool slots | ReservedFlashlightSlot (2025-02), ReservedWalkieSlot (2025-02), HotbarPlus (broken) | v80 added a vanilla slot so tools don't take loot space. These may now be redundant or clash. Worth one test. |
| Health on the HUD | HealthMetrics (2023-12), EladsHUD (2024-06) | EladsHUD shows health too. |
| Boombox music | Custom_Boombox_Music (2023-12), Boombox_Controller (2025-02) | Same job (your own music); Boombox_Controller is newer. |
| Coil Head behaviour | CoilHeadStare (2025-05), Scary_Coil_Head (2024-04) | Both make the Coil Head scarier; may overlap. |
| Keybind helpers | FlashlightToggle (2023-12), WalkieUse (2024-01) | Old; check against v80's tool slot and GeneralImprovements. |

Not overlaps, but very old tweaks worth a test before keeping: HoarderBugUseItems (2023-12), MolesterLootBug (2023-12), CreepyGirl (2024-01), HungryCompany (2024-01), IsThisTheWayICame (2024-01), Kill_It_With_Shovel (2024-01), StopBeesOpeningDoors (2024-04).

**Removed 2026-12-01 (her call):** NoMineshaft, MoreMonsters, MobDrops, Custom_Boombox_Music.
