# Deprecated packages: which are worth forking (2026-12-02)

by: claude, reviewed: no. Follows `2026-12-01-deprecated.md`. LCSoundTool and CustomSounds are already forked (on Thunderstore since 2026-12-02), so 25 deprecated packages remain on the list.

**What makes one worth forking (Claude's reading):** it's broken on v81 or will be soon, listed mods still need it or lots of people use it, there's no live replacement, and its source is public under a licence that lets us (MIT / GPL / LGPL). With no source or no licence, the only route is a small patch on top of the original, like Diversity.

Downloads are all-time Thunderstore totals. "Solo test" = the mod plus its dependencies, alone, through `tools/smoketest/run-solo.sh` (new save, land, die, ship leaves, orbit), one player.

## Verdict (tests 2026-12-02)
- **Worth forking: LethalExpansion + LethalExpansionCore.** Both are broken on v81, both MIT, 12.8M downloads together, and 7 listed mods need them (Springfield, AllTheScrap, Druggie, Trophy, PlushiesPlus, AlltheScrapsMod, MikuScrap). One fork can cover both.
- **Maybe: CodeRebirth.** It's broken, but probably only through a DawnLib version mismatch. Try a pinned DawnLib first.
- **The other 8 tested all still work on v81** (6/6 steps, 0 errors), so they don't need a fork. They stay marked deprecated, and they could be marked "works".
- 7 have live replacements to swap in, 4 are covered by the base game or ButteryFixes, and 3 aren't worth it (tables below).

## Fork candidates

| Package | Downloads | Licence | Needed by | v81 solo test | Recommendation |
|---|---|---|---|---|---|
| HolographicWings/LethalExpansion | 9.2M | MIT | Springfield, AllTheScrap, Druggie, Trophy | broken (2026-12-01: SoftMask spam, DunGen moved in v80) | **Fork, top pick** (see Core) |
| jockie/LethalExpansionCore | 3.6M | MIT | PlushiesPlus, AlltheScrapsMod, MikuScrap | **broken**: same DunGen TypeLoadException, 6,800 SoftMask errors | **Fork, top pick** (with LethalExpansion: one v81 fork of the MIT code, keeping both GUIDs, would bring back 7 listed mods) |
| Ozone/Runtime_Netcode_Patcher | 6.7M | unclear (GitHub says NOASSERTION) | BetterEmotes, ExtraDaysToDeadline | works (6/6, 0 errors) | No fork: still works |
| sfDesat/ViewExtension | 2.9M | none given | Celestria, SchalttafelMod | works (6/6, 0 errors) | No fork: still works |
| WhiteSpike/Moon_Day_Speed_Multiplier_Patcher | 1.1M | MIT | Siabudabu, Lunar_Lights | works (6/6, 0 errors) | No fork: still works |
| Hamunii/JetpackWarning | 548k | GPL-3.0 | (none) | works (6/6, 0 errors) | No fork: still works |
| Terraformer9x/JesterDoorSlam | 207k | MIT | (none) | works (6/6, 0 errors) | No fork: still works |
| XuXiaolan/CodeRebirth | 1.3M | MIT | (none) | **broken**: MissingMethodException in DawnLib's `DuskMod.RegisterMod`, so its content never registers | **Maybe.** First check whether pinning an older DawnLib fixes it (no code needed). If not, it's a big content mod: fork only if you want it |
| BMX/LobbyCompatibility | 2.6M | LGPL-3.0 | SCP_Scrap_Breached | works (6/6, 0 errors) | No fork: still works |
| fiufki/Orbits | 203k | MIT | (none) | works (6/6, 0 errors) | No fork: still works |
| Fusition/BetterSpectate | 138k | none given | (none) | works (6/6, 0 errors) | No fork: still works |

## Not worth forking: a live replacement exists
| Package | Replacement | What to do on the page |
|---|---|---|
| mattymatty/Matty_Fixes_Experimental | mattymatty/Matty_Fixes (same author, 1.6M, 2026-07) | Merged back; remove (supersede rule) |
| pacoito/LethalLevelLoaderUpdated | IAmBatby/LethalLevelLoader (13.4M, 2026-09) | Its work went back into LLL. The 4 moons that need it: test them with LLL |
| theunknowncod3r/Scopophobia | AuroraBytes/Scopophobia (82k, 2026-07) | Swap in the live one |
| Woecust/Immersive_Visor | SleepyMiles/ImmersiveVisorFork (2026-11-29) | Swap in the fork |
| thej01/FearOverhauled | HQ_Team/FearOverhauledFORK (2026-07) | Swap in the fork |
| taffyko/BetterSprayPaint | Aspect/BetterSprayPaint_v80Fix (2026-04), MINE9289/BetterSprayPaintForkColors (2026-04, already listed) | Swap in the v80 fix |
| ViViKo/NoSellLimit (only GrabToSell needs it) | Six_The_Dollar/GrabToSell_Without_NoSellLimit_Dependency | Swap GrabToSell for that version |

## Not worth forking: the base game or a listed mod does it now
| Package | Why |
|---|---|
| ButteryStancakes/VentSpawnFix | ButteryFixes (same author) covers vent spawns |
| Dev1A3/YesFox | v80 brought the Kidnapper Fox and vain shrouds back |
| DiFFoZ/CompanyCruiserFix | Cruiser fixes are in the base game and ButteryFixes; test FNAF_Moon without it |
| dopadream/LLLHotreloadPatch | Only RebalancedMoonsBeta needs it; LLL fixed scene loading |

## Not worth forking: no source, too small, or ours can't help
| Package | Why |
|---|---|
| NiceHairs/NuclearLibrary | No public source; only Symbiosis needs it (part of the FairAI + Symbiosis patch idea) |
| SimonTendo/LCLocalFixes | No public source; a tweak collection (split-up candidate instead) |
| HQ_Team/ReservedSlotPositionsForInventory | 23k downloads; made for v81 already |
