# 978's Performance Modpack

**Big modpack, 16 GB of RAM, and the game freezes or crashes when you land?** This pack installs the performance mods
that measurably helped a 379-mod Lethal Company pack, already set up, plus one stability mod, and nothing else. It adds
no content and changes no gameplay.

On our test pack, memory in use (commit) in the ship went from **10.9 GB to 8.0 GB**, the 13 second freeze when landing on
Vow went to about 1 second, and the main menu came up about 25 seconds sooner.

## What is in it

| Mod | What it does for you | What we measured | Setting this pack ships |
|---|---|---|---|
| 978's Performance Fixes | Stops Universal Radar's landing freeze, loads suit pictures only when needed, shrinks oversized textures, moves the loading banner out of the way, speeds up start-up | Vow landing: 10.7 s freeze to 1.2 s, +1,511 MB to +54 MB. Suits: 0.7 GB less. Texture cap: 0.8 GB less at the default, 2.3 GB at Half. Main menu about 25 s sooner | texture cap `Half`; everything else at its defaults (all on) |
| BaconMemory | Keeps long sounds compressed or streamed | 0.5 GB less in the ship and 0.75 GB less landed (one run with it off) | defaults |
| Lazy Cosmetics | MoreCompany cosmetics load when somebody wears them | about 475 MB less at the menu (its own tests, 2026-12-06) | defaults |
| LazyMoons | New moons don't all load on the first launch | its own tests | defaults |
| Faster Load AssetBundles Patcher | Keeps unpacked copies of mod files | 0.3 to 0.4 GB less memory in three runs. It made start-up about 11 s slower in our pack, so it is here for memory, not speed | defaults |
| LethalPerformance | Many small speed-ups | 82 to 100 fps with it against 66 to 85 without (two runs), slow frames 11 to 14 ms against 17 to 25 ms, lobby 13 s sooner | defaults |
| FastStartup | Skips the start-up splash screens | main menu about 5 s sooner (two comparisons) | defaults |
| Host Lifeline | Keeps the lobby together when the host freezes for a long moment | stability, not speed: its orbit clean-up freed nothing in our runs, so the pack turns that part off | `FreeMemoryInOrbit = false` |

## Left out, and why

- **LethalSponge**: with it removed, memory, frame rate and start-up were the same within our noise, and the log had two fewer errors per landing. Its texture resize overlaps with the texture cap above.
- **CullFactory**: three comparisons in two interiors (Vow's and Titan's large one), walking through them: 76 to 93 fps with it, 82 to 97 without. No gain on our test laptop (RTX 3050 Ti). It saves drawing work, so it may still help on a weaker graphics card; we could not show that. Left out until a test shows a clear gain.
- **PathfindingLagFix**: one comparison with 40 monsters roaming, taken on a busy machine, showed nothing clear. Left out until a repeat on a quiet machine shows a gain.
- **SmartEnemyPathfinding**: a feature mod (masked use elevators), not a performance mod.
- **Universal Radar** is not installed by this pack. The radar fix only acts if you have it.
- **Matty's Fixes**: fixes, not performance; it adds memory.

## What it changes when you install it

This pack has no code of its own. It installs the mods above and these settings files in `BepInEx/config`:

- `nine78.performancefixes.cfg` (texture cap `Half`)
- Host Lifeline's config (`FreeMemoryInOrbit = false`)
- (others only where our setting differs from that mod's default)

A mod manager **replaces your own copy of these files** when you install or update the pack. If you have changed one of
them, note your values first.

## If your PC has less memory

Set `Texture cap` to `Quarter` in 978's Performance Fixes. It looks noticeably worse, and saves about another 0.5 GB.

## Testing

Tested solo (host alone) on a 379-mod pack and in two-copy LAN runs on a small pack. Not yet played with a real second
player. The table of runs follows once the measurements are in.
