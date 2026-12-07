"""python -I tools/audited.py
Her rule (2026-12-05): "Make a note of every mod you've audited, and after you audit a mod, update its description on
the modpack builder page to state what it does uniquely compared to all the others in its category".
AUDITS lists every supersede/redundancy audit; AUDITED gives each mod it checked a line on what it does that no other
mod in its section/sub-section does (Claude's reading, from READMEs and, where noted, decompiled code). The page shows
the line under the row and marks the row "audited". Run after supersede.py, before derive.py."""
import json

AUDITS = {   # key: (date, what was audited, where the notes are)
    "firing": ("2026-12-05", "Fired / team wipe section (QUEUE 5bh)", "../modpack-builder-firing-audit-2026-12-05.md (local)"),
    "shotgun": ("2026-12-05", "Gear > Shotgun (QUEUE 5bn)", "tools/supersede.py DECISIONS/BORDERLINE, shotgun audit comments"),
    "kill": ("2026-12-05", "Kill monsters section (QUEUE 5bp)", "tools/supersede.py DECISIONS/BORDERLINE, kill monsters audit comments"),
    "scan": ("2026-12-05", "Scan section (QUEUE 5ce)", "tools/supersede.py BORDERLINE, scan audit comments"),
    "quota": ("2026-12-05", "Quota section (QUEUE 5cb part 1)", "tools/supersede.py BORDERLINE, quota audit comments"),
    "free-moons": ("2026-12-05", "Cheaper Fuel Company vs Free Moons (QUEUE 5cm)", "tools/supersede.py DECISIONS comment"),
    "brutal": ("2026-12-05", "Brutal Company section (QUEUE 5e)", "tools/supersede.py BORDERLINE, Brutal Company audit comments"),
    "apparatus": ("2026-12-05", "Facility Meltdown vs Lethal Radiation (QUEUE 5bl)", "../modpack-builder-firing-audit-2026-12-05.md (local)"),
    "poweredlights": ("2026-12-05", "V70PoweredLights Fix vs the interior fixes on the list and in the friends pack (QUEUE 5bo)", "decompiled V72LightFix.dll 1.2.2; QUEUE 5bo status line"),
    "escape": ("2026-12-06", "Enemy escape mods (enemies leaving / entering the facility)", "tools/supersede.py BORDERLINE, enemy escape audit comments; decompiled DLLs"),
}

AUDITED = {   # id: (audit key, unique line)
    # firing (fired-team-wipe)
    "RaspberryProgramming/NoDeathDespawn": ("firing", "Nothing beyond Keep Scrap: the same patch, without Keep Scrap's stats-screen and game-over text fixes."),
    "Dammsugare/KeepScrap": ("firing", "Keeps all scrap on a wipe and also fixes the end-of-round stats and the game-over text."),
    "guy7cc/LCNoPropsLost": ("firing", "Nothing beyond Keep Scrap: the same result, done as a transpiler."),
    "MrHydralisk/SaveOurLoot": ("firing", "The only configurable one: save-all chance, per-item chance, value-based saving, belt bags and the cruiser, optional hoarding-bug theft."),
    "ascendtv/ScrapLossBalancer": ("firing", "The only one that scales the loss with the number of players (12.5% of value per player)."),
    "ButteryStancakes/SafeSoloScrap": ("firing", "The only one that keeps exactly the scrap you had before that day (only the day's finds are lost)."),
    "neahyu_friends/PreventLoosingScrap": ("firing", "Nothing beyond Save Our Loot: its one setting is Save Our Loot's per-item chance."),
    "PixL/KeepFurniture": ("firing", "Nothing beyond Keep Unlocks: furniture and upgrades, which Keep Unlocks also keeps."),
    "ButteryStancakes/KeepUnlocks": ("firing", "The only one about getting fired: keeps suits, furniture and/or ship upgrades when the run resets."),
    "Snowlance/LethalWashing": ("firing", "A washing machine that turns scrap into coins; only 0-value items survive a wipe."),
    "WhiteSpike/Scrap_Insurance": ("firing", "The only one you buy: insurance at the terminal for the next landing."),
    "KawaiiBone/Remnants": ("firing", "Not a keep-scrap mod: bodies of earlier crews and store items found as scrap on moons."),
    "TheWilczur/CupboardWipeProtection": ("firing", "The only one that keeps just what's in the ship cupboard, with value limits."),
    "Rudeman/SimpleTeamLives": ("firing", "The only one with shared team lives (off by default); keeps the ship's scrap on a wipe."),
    # apparatus (interior-fixes > apparatus)
    "loaforc/FacilityMeltdown": ("apparatus", "A 2-minute meltdown and explosion after the apparatus is pulled, with a Geiger counter."),
    "gamehog44/LethalRadiation": ("apparatus", "Damage every hour and screen blur inside after the apparatus is pulled, and it sets the apparatus value."),
    "lethal_coder/PizzaProbabilityUpdated": ("apparatus", "An add-on for Facility Meltdown: a per-moon chance of the meltdown."),
    # shotgun (gear > shotgun)
    "MegaPiggy/BuyableShotgun": ("shotgun", "The vanilla shotgun in the store, nothing else (pair it with Buyable Shotgun Shells)."),
    "MegaPiggy/BuyableShotgunShells": ("shotgun", "Vanilla shells in the store, nothing else."),
    "Entity378/BuyableShotgunPlus": ("shotgun", "Its own store shotgun (new name and texture, fires twice as fast, never misfires) and its ammo; saves both properly."),
    "Hypick/BetterShotgun": ("shotgun", "The most complete: store shotgun and shells, shells as scrap on moons, no misfire, ammo count, infinite ammo/reload and friendly-fire options."),
    "Entity378/HexiBetterShotgunFixed": ("shotgun", "The only one that changes how it hits: 10 pellets with tracers instead of vanilla's odd hit area, Nutcrackers included."),
    "SalakStudios/BetterShotgunShells": ("shotgun", "Nothing beyond Better Shotgun: shells in the store and on Rend, Dine and Titan."),
    "dopadream/HexiShotgunTweaks": ("shotgun", "An add-on for Hexi Better Shotgun: tracer colours, or no tracers."),
    "itekso/SlipperyShotgun": ("shotgun", "The only joke one: a chance to drop the gun after a shot, with silly extras (confetti, explosion)."),
    "DuskWise/DeadlyShotgun": ("shotgun", "Sound only: a deeper, heavier blast."),
    # kill monsters
    "Lutschlon/EverythingCanDieAlternative": ("kill", "Every enemy killable, with an in-game menu per enemy, health bars and corpse removal."),
    "TheFluff/EverythingCanDie": ("kill", "Every enemy killable, with death explosions; the shotgun can set off mines and Boombas."),
    "chillosopher/DeathAnimations": ("kill", "An add-on: real death animations for enemies that had none (Old Bird, Ghost Girl, Barber, Spore Lizard, Coilhead, Jester)."),
    "Entity378/SellBodiesFixed": ("kill", "Dead enemies leave bodies you can sell (modded enemies too), plus a store easter egg."),
    "9_7_8/SellBodiesFixed_v81_Fork": ("kill", "Our fork of Sell Bodies Fixed: the same gameplay with a much lighter asset bundle (less memory, faster start)."),
    "VELD/Enhanced_Monsters": ("kill", "Sell dead enemies, plus danger ranks on scan and Nutcrackers/Masked dropping their shotgun/mask."),
    "TheFluff/GetLootForKills": ("kill", "Configurable drops for every enemy, modded too: which item, how many, value and chance."),
    "MamboDancer/MobDrops": ("kill", "Nothing beyond Get Loot For Kills: one random moon scrap from 11 vanilla enemies."),
    "N4ghtwolf/EnemyLoot": ("kill", "The only one with its own drop items that do things: healing, teleport and speed orbs, a spoon for semi-invincibility."),
    "Plotection/MoneyForKills": ("kill", "The only one that pays credits (to the bank and/or the quota) per kill."),
    "doggosuki/Huntdown": ("kill", "The only one with missions: a daily target enemy (some special variants) with a reward."),
    "Pandemonius/BodyRemover": ("kill", "Host-only: despawns dead enemies after a set time, against lag."),
    # scan
    "PopleZoo/BetterItemScan": ("scan", "Lists each scanned item's price, their total, and which items would meet the quota."),
    "FutureSavior/Hold_Scan_Button": ("scan", "The only one that lets you hold the scan button instead of pressing it again and again."),
    "299792458/ScanForEnemies": ("scan", "The only enemy scan: a terminal command listing which enemies are on the moon and how many."),
    "fivetoofive/DetailedScan": ("scan", "A terminal command listing every scrap item still outside the ship, with its value."),
    "Nebulaetrix/ScanFix": ("scan", "The terminal's scan shows true scrap values, and works in orbit for the ship's total."),
    "ThePotato/scanForItemsFix": ("scan", "Only fixes the terminal scan printing [scanForItems] instead of results."),
    "DaanSmoki/ShipLootTotal": ("scan", "Just one popup with the ship's scrap total when you scan inside it."),
    "DBJ/BetterScanVision": ("scan", "The only one that lights up the dark around you with each scan."),
    "XuXiaolan/ScannableLuck": ("scan", "Shows a luck scan node on furniture that gives luck."),
    "TestAccount666/GoodItemScan": ("scan", "Replaces the scan itself: up to 666 nodes, animations, colours, better performance."),
    "TestAccount666/ScannableTools": ("scan", "The only one that makes tools (flashlights, shovels... modded too) scannable."),
    # quota
    "mrgrm7/LethalCasino": ("quota", "A whole casino at the Company to gamble your scrap (roulette, blackjack, slots...)."),
    "Kaza/GamblingMachineAtTheCompanyFork": ("quota", "Just gambling machines at the Company (a v73 fork of the original)."),
    "Azx/LethalCasinoAtmFix": ("quota", "A fix for Lethal Casino: its ATM can set an item's value to exactly 0."),
    "lethal_coder/Casino_v81_Patch": ("quota", "A v81 fix for Lethal Casino's main-menu error only; not needed with Modpack Harmonizer 0.1.6, which fixes that and the roulette."),
    "confusingus/LethalCasinoTweaks": ("quota", "A fix for Lethal Casino's blackjack: the deck is shuffled only when needed."),
    "AlexTheDragonnn/NoQuota": ("quota", "Only stops you being fired, nothing else."),
    "Anubis/ExtraDaysToDeadline": ("quota", "Buy one extra day at a time; also fixes enemy spawns and the buy rate with long deadlines."),
    "WhiteSpike/Extend_Deadline": ("quota", "Buy several deadline days at once in an interactive terminal menu, with scaling costs."),
    "seechela/Configurable_Quota": ("quota", "The everything-quota mod: start, growth, rollover, random or growing deadlines, death penalties, wipe losses, buy rate, player-count scaling, or no quota."),
    "LethalOrg/ProgressiveDeadline": ("quota", "The deadline grows with the quota (quota divided by a rising daily-scrap figure)."),
    "SillySquad/CustomDeathPenalty": ("quota", "Fines and quota increases for dead crew, plus quota-scaled scrap value and interior size."),
    "Zehs/SellMyScrap": ("quota", "Terminal commands to sell scrap from the ship or the cruiser without carrying it."),
    "Six_The_Dollar/GrabToSell_Without_NoSellLimit_Dependency": ("quota", "Grab To Sell (pick scrap to sell by grabbing it) without its NoSellLimit dependency."),
    "blink9803/AutoFlyToCompany": ("quota", "The only one that flies the ship to the Company by itself on the last day."),
    # free moons (moon-fixes)
    "SlushyRH/FreeeeeeMoooooons": ("free-moons", "Every moon route costs 0, and the confirm page says so."),
    "TimeMonkey/Cheaper_Fuel_Company": ("free-moons", "Nothing beyond Free Moons: routes cost 0, but the confirm page still shows the old price."),
    # brutal company
    "DrinkableWater/Brutal_Company_Minus": ("brutal", "The original-line mod: 40+ random events per landing, highly configurable, with events for other mods; kept up by new maintainers."),
    "SoftDiamond/BrutalCompanyMinusExtraReborn": ("brutal", "The biggest event set (200+), many mod integrations, a website/API, and the most add-ons."),
    "DerplingDevelopments/SavageCompany": ("brutal", "The only one with moon heat, a points system and its own on-screen UI."),
    "funO/Chaotic_Company": ("brutal", "Brutal Company Minus reworked for big modpacks: no monster hordes, monster types hidden (WIP, no event config)."),
    "Sculas/BrutalCompanyAdditions": ("brutal", "Extra events for Brutal Company Plus, which its author deprecated."),
    "Nips/Brutal_Company_Plus": ("brutal", "The older Brutal Company Plus; deprecated by its author."),
    "Tomatobird/BCMHQModule": ("brutal", "Add-on for Brutal Company Minus: tunes it for High Quota runs."),
    "Bknibb/BrutalCompanyMinusCurrentEventsCommand": ("brutal", "Add-on for Brutal Company Minus: an 'events' terminal command listing today's events."),
    "Bknibb/BrutalCompanyMinusExtraRebornCurrentEventsCommand": ("brutal", "The same 'events' command, for Extra Reborn."),
    "mr_hat/BCMERMoreEvents": ("brutal", "Add-on for Extra Reborn: more events (Nutcrackers shooting eggs, time loops, healing mines...)."),
    "SoftDiamond/BCMERDice": ("brutal", "Add-on for Extra Reborn: a die that forces good or bad events for the next day."),
    "SoftDiamond/BCMERTwitch": ("brutal", "Add-on for Extra Reborn: Twitch chat can trigger events (host only)."),
    "PikaTeam/WeightedCategoryPatch": ("brutal", "Add-on for Extra Reborn: keeps event categories when custom weights are on."),
    "erockuli/BCMERMoreExitsLadderPatch": ("brutal", "Add-on for Extra Reborn: fits its More Exits ladders to the floor."),
    # poweredlights (decompiled V72LightFix.dll 1.2.2)
    "WaterGun/V70PoweredLights_Fix": ("poweredlights", "The only one that makes the lights in the Manor rooms added in v70 (kitchen, bedrooms, bathroom, pool, garage, birthday room) go dark, with the off/flicker sounds, when the breaker or the apparatus cuts the power; vanilla leaves them on."),
    # enemy escape (monster-fixes; decompiled LethalEscape.dll 2.5.0, StarlancerEnemyEscape.dll 3.0.0, LethalDifficulty.dll 0.2.0, LethalEscapeThrottle.dll 1.1.0)
    "woah25/LethalEscapeUpdated": ("escape", "Hand-tuned escapes per vanilla enemy: spawn-outside chances, enemies following you out after a delay, Bracken nests outside, Hoarding Bug nests by the ship, a faster Jester outside, Sapsuckers carrying eggs and Baboon Hawks carrying scrap in and out. Vanilla enemies only. Add-on: LethalEscapeThrottle (performance fix)."),
    "AudioKnight/StarlancerEnemyEscape": ("escape", "The only generic one: every enemy, modded ones too, can go in or out (Eyeless Dogs, Giants, Snare Fleas, Leviathans and Tulip Snakes included), one chance per enemy plus presets. Needs StarlancerAIFix."),
    "TheDevNate/Lethal_Difficulty": ("escape", "The only one with difficulty levels (Easy to Extreme, or rising through the day) that decide which enemies may escape, plus vent modifiers and optional enemy waves. A 2025 fork of the original LethalEscape, older than v81."),
    "pierre67/LethalEscapeThrottle": ("escape", "Not an alternate: an add-on that makes LethalEscapeUpdated's enemies stop re-searching for an exit every frame when none is reachable (adaptive cooldown). Logs a summary every 30 s unless turned off."),
}

if __name__ == "__main__":
    D = "data/mods.json"
    d = json.load(open(D, encoding="utf-8"))
    by = {m["id"]: m for m in d["mods"]}
    for m in d["mods"]:
        m.pop("audited", None); m.pop("unique", None)
    missing = []
    for mid, (key, line) in AUDITED.items():
        if mid not in by: missing.append(mid); continue
        date, what, _ = AUDITS[key]
        by[mid]["audited"] = f"{date}: {what}"; by[mid]["unique"] = line
    json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    print(f"audited: {len(AUDITED) - len(missing)} rows", "| not on the list:", missing)
