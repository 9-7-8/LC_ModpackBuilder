# Deprecated packages: which are worth forking (2026-12-02)

by: claude, reviewed: no. Follows `2026-12-01-deprecated.md`. LCSoundTool and CustomSounds are already forked (on Thunderstore since 2026-12-02), so 25 deprecated packages remain on the list.

**What makes one worth forking (Claude's reading):** it's broken on v81 or will be soon, listed mods still need it or lots of people use it, there's no live replacement, and its source is public under a licence that lets us (MIT / GPL / LGPL). With no source or no licence, the only route is a small patch on top of the original, like Diversity.

Downloads are all-time Thunderstore totals. "Solo test" = the mod plus its dependencies, alone, through `tools/smoketest/run-solo.sh` (new save, land, die, ship leaves, orbit), one player.

## Fork candidates

| Package | Downloads | Licence | Needed by | v81 solo test | Recommendation |
|---|---|---|---|---|---|
| HolographicWings/LethalExpansion | 9.2M | MIT | Springfield, AllTheScrap, Druggie, Trophy | broken (2026-12-01: SoftMask spam, DunGen moved in v80) | SOLO_LE |
| jockie/LethalExpansionCore | 3.6M | MIT | PlushiesPlus, AlltheScrapsMod, MikuScrap | SOLO_LEC | SOLO_LEC_R |
| Ozone/Runtime_Netcode_Patcher | 6.7M | unclear (GitHub says NOASSERTION) | BetterEmotes, ExtraDaysToDeadline | SOLO_RNP | SOLO_RNP_R |
| sfDesat/ViewExtension | 2.9M | none given | Celestria, SchalttafelMod | SOLO_VE | SOLO_VE_R |
| WhiteSpike/Moon_Day_Speed_Multiplier_Patcher | 1.1M | MIT | Siabudabu, Lunar_Lights | SOLO_MDS | SOLO_MDS_R |
| Hamunii/JetpackWarning | 548k | GPL-3.0 | (none) | SOLO_JW | SOLO_JW_R |
| Terraformer9x/JesterDoorSlam | 207k | MIT | (none) | SOLO_JDS | SOLO_JDS_R |
| XuXiaolan/CodeRebirth | 1.3M | MIT | (none) | SOLO_CR | SOLO_CR_R |
| BMX/LobbyCompatibility | 2.6M | LGPL-3.0 | SCP_Scrap_Breached | SOLO_LC | SOLO_LC_R |
| fiufki/Orbits | 203k | MIT | (none) | SOLO_OR | SOLO_OR_R |
| Fusition/BetterSpectate | 138k | none given | (none) | SOLO_BS | SOLO_BS_R |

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
