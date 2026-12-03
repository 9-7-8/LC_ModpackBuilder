# Poppy Playtime mods: smoke test (2026-12-03)

by: claude, reviewed: no. Lethal Company v81, one player, profile MB-Poppy: all 16 mods below at their latest versions plus their dependencies (25 packages). Driven by the Modpack Builder smoke test (`tools/smoketest/run.sh`, `--mb-kill`).

## Result: all 16 load and run; none needs a fork or patch
- Smoke run: main menu, new save, landed on Experimentation, died, ship left, alive in orbit. PASS (3 runs).
- Every Poppy enemy spawned inside and was hit by the player (kill test): the 9 that can die died (Dogday, Bobby, Bubba, Catnap, Crafty, Dogday, Hoppy, Kickin and Picky Critters). Huggy Wuggy, Miss Delight and Boxy Boo didn't, because their own mods mark them can't-die (like the game's Jester). That's by design, not a bug.
- 12 Poppy enemies in all; Lethargique Creatures replaced all 12 prefabs ("12 replacement prefabs registered").

## Errors seen (none from a mod failing)
| Error | Cause | What to do |
|---|---|---|
| `NetworkPrefab (CatNap) has a duplicate GlobalObjectIdHash` | Nuclear_Fox CatNap_Plushie (deprecated) adds the same CatNap item that SmilingCritters now has | Don't install CatNap_Plushie with SmilingCritters |
| ModelReplacementAPI "suit name catnap is already registered" | pokefranzi Catnap (deprecated) and Catnap_Adult_AU are the same mod (same GUID `com.pokefranzi.catnap`) | Install only Catnap_Adult_AU |
| ModelReplacementAPI "already registered" right after each own registration (Shadowie Catnap and DogDay, TsuShi DogDay and Bobby_Bearhug) | Each of these registers its model twice; the first one works | Harmless |
| `IngamePlayerSettings.waitToLoadSettings` NullReferenceException | The game's own; seen in every run that day | none |

## Not tested
- Wearing each player-model suit, the sound mods actually playing, two players. No human play.

## Content note
Shadowie-Catnap and Shadowie-DogDay name their suits and plugin "nsfw" (`ppcatnapnsfw`, `com.shadowie.dogdaynsfw`). The models weren't looked at.

## The 16
Nuclear_Fox SmilingCritters 2.1.2 (deprecated), LethalPlaytime 1.3.6 (deprecated), CatNap_Plushie 1.0.4 (deprecated); LethargiqueCompany Lethargique_Creatures 1.0.0 (v81 continuation of the two Nuclear_Fox mods; needs both); Shadowie Catnap, DogDay 1.0.0; funtime_freddy488 HuggyWuggyPlayermodel 0.1.0, DoctorSawyerModel 1.0.0; TsuShi DogDay, Bobby_Bearhug 0.1.0; pokefranzi Catnap_Adult_AU 0.1.0, Catnap 0.1.0 (deprecated); GooberTeam PoppyPlaytimeSound 1.0.0; pineapple3333 Bracken_Neck_UwU 1.0.2; Floppaladn HuggyWuggyPolish 1.0.2; DwaynePL HuggyWuggyGay 1.0.1.
Left out as not Poppy Playtime: the Deltarune interiors, the LeBron mods, Playtime with Percy (PalCompany, PlayfulEscape), Playtime Bunny.
