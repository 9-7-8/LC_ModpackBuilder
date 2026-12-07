"""python -I tools/supersede.py [candidates [N] | apply]
Her supersede rules (2026-12-04). Superseded mods stay on the list (old pack codes still tick them) with
`superseded_by` + `superseded_why`; derive.py tags them `superseded` and the page hides them by default with the
deprecated ones. Three ways a pair gets marked, each with a one-line reason:
- "strict" (DECISIONS): same job, the other mod is newer (last_updated) AND more downloaded.
- "works" (DECISIONS with rule "works"): "Works on v81 should always supercede doesn't work, but this requires them both
  to be tested": same job, both tested by us (status works/broken or `tested` set), the old one broken on v81 and
  the new one works, whatever the dates and downloads. Untested mods are never superseded this way.
- "her" (DECISIONS with rule "her"): her explicit call after a code check; dates and downloads aren't checked.
- "variant" (VARIANTS): "Yes, all variants": content variants of the same thing (reskins, model swaps, sound packs
  of the same enemy/item/sound), grouped by what they change. Inside a group the strict rule applies pairwise; each
  beaten mod points at the most downloaded group member that beats it and isn't beaten itself.

candidates   lists likely pairs doing the same job (same section, close name/description, or a GROUPS entry)
             that pass the strict rule and aren't reviewed yet (DECISIONS / BORDERLINE). Review them by hand.
apply        (the default) writes all three into data/mods.json, checking the rules again, and clears marks this
             tool made that no longer hold. Run tools/derive.py after it. It also links `removed` entries whose why
             says "Superseded by ns/Name" to that mod (`superseded_by`), for the page's "Show alternates".

Never marks one of our mods (ours_mod) or a mod she put in the pack (in-pack / partial: listed for her instead),
and never points at a mod that is broken, deprecated or itself superseded."""
import json, re, sys, math, collections

# (old mod, mod that replaces it, one-line reason shown on the page[, rule]). Rule "strict" unless given. Reviewed by hand.
DECISIONS = [
    ("Ezio_Bugmaker/Lethal_Company_Secret_Laboratory_SCP_Sounds_and_Music", "Razz/Lethal_Company_Secret_Laboratory_SCP_Sounds_and_Music",
     "Same SCP: Secret Laboratory sound pack (same description and dependencies); Razz's is newer and more downloaded."),
    ("ZetaArcade/SpectateEnemiesFork", "AllToasters/SpectateEnemies",
     "A v81 fork of SpectateEnemies; the original has since been updated for v81 (same version, 2.9.1) and is newer."),
    ("pacoito/LethalLevelLoaderUpdated", "IAmBatby/LethalLevelLoader",
     "Deprecated stop-gap LethalLevelLoader build; the original is updated for v81."),
    ("Mugen/FreeJesterPlus", "atg/FreeJester",
     "Same Free Bird Jester music swap; FreeJester is the most downloaded of the three, so it's the main one", "her"),   # her call, 2026-12-06: "pick the one with the most downloads, that's the main"
    ("AriDev/JesterFree", "atg/FreeJester",
     "Same Free Bird Jester music swap (JesterFree: intro while cranking, solo when it pops); FreeJester is the most downloaded, so it's the main one", "her"),   # her call, 2026-12-06
    ("Badham_Mods/SCPFoundationDungeon", "TamTeam/SCPFoundationDungeonFork",
     "Same SCP Foundation dungeon; the original is broken on v81, TamTeam's fork works on v81 and is newer."),
    ("ButteryStancakes/VentSpawnFix", "ButteryStancakes/SpawnCycleFixes",
     "Its author merged all of it into SpawnCycleFixes and says to use that instead (the two conflict)."),
    ("Frostty/SCP173Coilhead", "raydenoir/SCP173CoilheadSFX",
     "Both replace the Coilhead with SCP-173; this one needs LC_API and is broken on v81, raydenoir's works and includes sounds."),
    ("gugger/LegacyDunGenFix", "Zaggy1024/DunGenReferenceFixer",
     "Same fix for interiors built before v80 moved DunGen into its own DLL; DunGenReferenceFixer is newer and far more downloaded."),   # her yes, 2026-12-04
    ("Hamunii/JetpackWarning", "ButteryStancakes/JetpackFixes",
     "JetpackFixes removes the random jetpack explosions this one only warns about; newer and more downloaded."),   # her yes, 2026-12-04
    ("Yorimor/CustomStoryLogs", "Magic_Wesley/CustomStoryLogsFixed",
     "Same library; ours tests: the original crashes on v81 (solo run), the fixed one works.", "works"),
    # her calls after the 2026-12-04 code check (rule "her": her explicit pick, so dates/downloads aren't checked)
    ("taffyko/BetterSprayPaint", "MINE9289/BetterSprayPaintForkColors",
     "Same mod plus 7 colours, the belt-slot fix and the v81 tank fix built in", "her"),
    ("Aspect/BetterSprayPaint_v80Fix", "MINE9289/BetterSprayPaintForkColors",
     "Same mod plus 7 colours, the belt-slot fix and the v81 tank fix built in", "her"),
    ("Renegades/FlashlightToggle", "FlipMods/ReservedFlashlightSlot",
     "Its F key works without the reserved slot; both on F would toggle twice", "her"),
    ("PixL/KeepFurniture", "ButteryStancakes/KeepUnlocks",
     "Covers it with KeepFurniture and KeepUpgrades on; lets the game's fired reset run (safer)", "her"),
    ("Orion/DontBlink", "CptDristyler/DontBlinkV81",
     "Same blinking mechanic; DontBlinkV81 is an unofficial rebuild for v81 (2026-05) and the one in the friends pack", "her"),   # her call, 2026-12-06
    ("TheFluff/EverythingCanDie", "Lutschlon/EverythingCanDieAlternative",
     "Both make every enemy killable with set health; the Alternative (in the friends pack) adds an in-game menu, health bars and corpse removal. EverythingCanDie adds death explosions and lets the shotgun set off mines", "her"),   # her call, 2026-12-06: "set EverythingCanDie as an alternate to EverythingCanDieAlternative"
    # fired/team-wipe audit 2026-12-05 (her ask: "there's no way none of those mods are alternates for the others"); code checked
    ("guy7cc/LCNoPropsLost", "Dammsugare/KeepScrap",
     "Same fix (skips the all-dead despawn in RoundManager.DespawnPropsAtEndOfRound); KeepScrap is newer, more downloaded, and also fixes the end-of-round stats and the game-over text."),
    ("RaspberryProgramming/NoDeathDespawn", "Dammsugare/KeepScrap",
     "Same patch; KeepScrap also fixes the end-of-round stats and the game-over text", "her"),   # her call, 2026-12-05
    ("neahyu_friends/PreventLoosingScrap", "MrHydralisk/SaveOurLoot",
     "Same per-item chance to keep each ship item after a wipe (SaveEachChance); SaveOurLoot is newer, more downloaded, needs no ConfigurableCompany, and adds save-all chance, value-based saving and belt bag/cruiser handling."),
    # shotgun audit 2026-12-05 (QUEUE 5bn, READMEs): BetterShotgun sells shells at the terminal AND spawns them as scrap on moons (all moons, rarity set in its config); BetterShotgunShells does only that (Rend, Dine, Titan)
    ("SalakStudios/BetterShotgunShells", "Hypick/BetterShotgun",
     "Same job (shells in the store and as scrap on moons); BetterShotgun is newer, more downloaded, works on any moon, and also improves the shotgun itself (no misfire, ammo count, reload options)."),
    # kill monsters audit 2026-12-05 (QUEUE 5bp, decompiled): MobDrops patches KillEnemy on 11 vanilla enemy classes only, each dropping one random scrap of the moon worth 75-250;
    # GetLootForKills patches EnemyAI.KillEnemyOnOwnerClient (every enemy, modded too) with per-enemy item, amount, value and chance settings
    ("MamboDancer/MobDrops", "TheFluff/GetLootForKills",
     "Same job (scrap drops when you kill an enemy); GetLootForKills is newer, more downloaded, covers modded enemies too (MobDrops only 11 vanilla ones, despite its page) and sets the item, amount, value and chance per enemy."),
    # her words, 2026-12-05: "cheaper fuel company and freeeeeeemoooooons likely do the same thing" (QUEUE 5cm). Decompiled: Cheaper Fuel 1.0.1 = a transpiler on
    # Terminal.LoadNewNodeIfAffordable that sets the route's cost to 0 (the confirm page still shows the old price); FreeMoons 1.2.0 = prefixes on the same method
    # (node.itemCost = 0 for moon routes) plus LoadNewNode (the confirm page shows 0)
    ("TimeMonkey/Cheaper_Fuel_Company", "SlushyRH/FreeeeeeMoooooons",
     "Same job (every moon route costs 0, checked in code); Free Moons is newer, far more downloaded, and also shows 0 on the confirm page, where Cheaper Fuel still shows the old price."),
]

# Pairs that pass the rule but aren't clear enough to mark: for her to decide (not applied).
BORDERLINE = [   # verdicts from the 2026-12-04 code check (decompiled DLLs vs v81); her call: leave unmarked
    ("N4ghtwolf/EnemyLoot", "TheFluff/GetLootForKills",
     "KEEP BOTH (her call, 2026-12-06). PARTLY: both drop loot from killed enemies, but GetLootForKills drops normal scrap set per enemy (modded too), while EnemyLoot drops its own power-up items (healing, teleport and speed orbs, a spoon)."),
    # fired/team-wipe audit 2026-12-05 (../modpack-builder-firing-audit-2026-12-05.md, local)
    ("ascendtv/ScrapLossBalancer", "MrHydralisk/SaveOurLoot",
     "KEEP BOTH (her call, 2026-12-05). PARTLY: SaveOurLoot's value-percent saving matches ScrapLossBalancer's TotalPercent mode, but not its per-player scaling (12.5% per player)."),
    ("Rudeman/SimpleTeamLives", "Dammsugare/KeepScrap",
     "KEEP BOTH (her call, 2026-12-05). PARTLY: SimpleTeamLives keeps the ship's scrap on a wipe by default (KeepScrap's job) and adds optional shared team lives; newer but far fewer downloads."),
    ("gamehog44/LethalRadiation", "loaforc/FacilityMeltdown",
     "KEEP BOTH (her call, 2026-12-05; both in Interior fixes > Apparatus with their differences). PARTLY: both punish pulling the apparatus (QUEUE 5bl: \"may be redundant\"), differently: FacilityMeltdown = 2-minute meltdown, explosion, Geiger counter; LethalRadiation = hourly damage and blur inside, apparatus value. FacilityMeltdown is in the friends pack."),
    ("dopadream/BarberMaterialTweaks", "ButteryStancakes/BarberFixes",
     "NO: BarberFixes only fixes AI and sound; it never touches the Barber's material, which is all BarberMaterialTweaks changes. Use both."),
    # Brutal Company audit 2026-12-05 (QUEUE 5e), READMEs: nothing passes the rule
    ("DrinkableWater/Brutal_Company_Minus", "SoftDiamond/BrutalCompanyMinusExtraReborn",
     "PARTLY: Extra Reborn is a fork (via Brutal Company Minus Extra) with far more events (200+), more mod integrations and its own add-ons; Brutal Company Minus is still maintained, is more downloaded, and has its own add-ons (High Quota module). Different event sets, so neither does the other's whole job; the rule fails anyway (Extra Reborn has fewer downloads)."),
    ("funO/Chaotic_Company", "DrinkableWater/Brutal_Company_Minus",
     "PARTLY: Chaotic Company is built on Brutal Company Minus but changes the monster events (no hordes, hidden monster types) for big modpacks, and has no event config yet (WIP)."),
    # quota audit 2026-12-05 (QUEUE 5cb part 1), READMEs/changelogs: nothing passes the rule (Configurable Quota covers the most but has the fewest downloads)
    ("Anubis/ExtraDaysToDeadline", "WhiteSpike/Extend_Deadline",
     "PARTLY: both sell extra deadline days at the terminal. Extra Days: one day per purchase, tries not to touch the deadline logic, and fixes enemy spawns and buy rate with long deadlines; Extend Deadline: pick how many days in an interactive menu, scaling costs. Extend Deadline is newer but less downloaded."),
    ("LethalOrg/ProgressiveDeadline", "seechela/Configurable_Quota",
     "PARTLY: Configurable Quota can also grow the deadline with the quota (plus much more), but it is far less downloaded, so the rule fails; Progressive Deadline's formula (quota / daily scrap) is its own."),
    ("AlexTheDragonnn/NoQuota", "seechela/Configurable_Quota",
     "PARTLY: Configurable Quota can turn the quota off entirely (the deadline reads NEVER), which is No Quota's whole job; less downloaded, so the rule fails."),
    ("SillySquad/CustomDeathPenalty", "seechela/Configurable_Quota",
     "PARTLY: both set credit fines and quota increases when crew die; Custom Death Penalty's quota-scaled scrap value and interior size are its own. Configurable Quota is newer but less downloaded."),
    # scan audit 2026-12-05 (QUEUE 5ce), READMEs/changelogs: nothing passes the rule
    ("ThePotato/scanForItemsFix", "Nebulaetrix/ScanFix",
     "PARTLY: both touch the terminal's scan command. scanForItemsFix only fixes the error that prints [scanForItems] (an item's min value above its max); ScanFix shows true scrap values and adds a scan in orbit. Not shown that ScanFix avoids that error, and scanForItemsFix is newer but less downloaded."),
    ("DaanSmoki/ShipLootTotal", "PopleZoo/BetterItemScan",
     "PARTLY: BetterItemScan can show the ship's total too (ShowShipTotalOnly), but it's older and more downloaded, so the rule can't mark ShipLootTotal; ShipLootTotal is the minimal one-popup version."),
    ("PopleZoo/BetterItemScan", "TestAccount666/GoodItemScan",
     "NO: both replace the scan, but for different things: BetterItemScan lists each scanned item's price, the total and which items meet the quota; GoodItemScan raises the node limit to 666, with animations, colours and better performance."),
    # kill monsters audit 2026-12-05 (QUEUE 5bp), READMEs + decompiled MobDrops 1.3.0 / GetLootForKills 1.2.5
    ("Pandemonius/BodyRemover", "Lutschlon/EverythingCanDieAlternative",
     "PARTLY: the Alternative also removes dead enemies' bodies (configurable), but only as a side part of making everything killable; BodyRemover does only that, host-side."),
    ("VELD/Enhanced_Monsters", "Entity378/SellBodiesFixed",
     "PARTLY: both let you sell dead enemies (and say they can't run together). Enhanced Monsters adds danger ranks on scan, and Nutcrackers/Masked dropping their shotgun/mask; Sell Bodies Fixed covers more enemies' bodies and is newer and far more downloaded, but doesn't do the rest."),
    # shotgun audit 2026-12-05 (QUEUE 5bn), from each README/changelog
    ("Entity378/BuyableShotgunPlus", "MegaPiggy/BuyableShotgun",
     "PARTLY: both sell a shotgun at the terminal; Plus also sells ammo (MegaPiggy needs its BuyableShotgunShells for that) and its shotgun is a different item (own name and texture, fires twice as fast, never misfires). Plus is newer but far fewer downloads, so the rule fails."),
    ("MegaPiggy/BuyableShotgun", "Hypick/BetterShotgun",
     "PARTLY: Hypick's BetterShotgun also sells the shotgun and shells (plus shells as scrap on moons, no misfire, ammo count, reload options), so it covers both MegaPiggy mods and more, but it is older and less downloaded, so the rule fails. The friends pack uses the two MegaPiggy mods."),
    ("Renegades/WalkieUse", "FlipMods/ReservedWalkieSlot",
     "PARTLY: the slot's X key only uses the walkie in your hand or in the bought slot; WalkieUse talks through any walkie in the normal inventory."),
    ("iyeq/IyeQs_Coroner_Edit", "EliteMasterEric/Coroner",
     "NO: a repack of Coroner 2.2.0 with ~30 extra English lines Coroner lacks; but it clashes with Coroner 2.4.2's text files (safer: Coroner + an add-on messages mod)."),
    ("DiFFoZ/CompanyCruiserFix", "DiggC/CruiserImproved",
     "NO: CompanyCruiserFix fixes the drop ship on pre-v56 custom moons; CruiserImproved never patches the drop ship. Different fixes."),
    ("Fudoki/SCPSL_ESCAPE_MELTDOWN", "sapphlre/SCPSecretLaboratoryEscapeMusic",
     "NO: two different PizzaTowerEscapeMusic packs that conflict (Fudoki's overwrites PTEM and FacilityMeltdown configs, has per-place alarms); pick one."),
    # enemy escape audit 2026-12-06 (her words: "audit then combine the other Like enemy escape mods"); decompiled LethalEscape.dll 2.5.0,
    # StarlancerEnemyEscape.dll 3.0.0, LethalDifficulty.dll 0.2.0, LethalEscapeThrottle.dll 1.1.0 + READMEs/changelogs. Same-job alternates of
    # LethalEscapeUpdated (all in `removed`): xCeezy/LethalEscape (the original) and woah25/UpdatedEscape (its own deprecated first upload).
    # pierre67/LethalEscapeThrottle is an add-on (patches LethalEscapeUpdated's FindClosestReachableEntrance), not an alternate.
    # Left out: Frozendevv/Modpack and ModpackUpdate (modpacks bundling LethalEscape 0.8.5, same DLL hash).
    ("AudioKnight/StarlancerEnemyEscape", "woah25/LethalEscapeUpdated",
     "PARTLY: both send enemies through the doors both ways. Starlancer is generic (prefix on EnemyAI.SetDestinationToPosition): one chance per enemy, modded enemies too, plus Eyeless Dogs, Giants, Snare Fleas, Leviathans and Tulip Snakes, presets, needs StarlancerAIFix. LethalEscapeUpdated is hand-tuned per vanilla enemy (Harmony on 17 enemy classes): spawn-outside chances, follow-the-player delays, Bracken nests outside, Hoarding Bug nests by the ship, Jester outside speed, Sapsucker eggs and Baboon scrap carried in and out; no modded enemies. The rule ties if she calls it the same job: Starlancer more downloaded, LethalEscapeUpdated newer, so Starlancer would be the main one."),
    ("TheDevNate/Lethal_Difficulty", "woah25/LethalEscapeUpdated",
     "PARTLY: Lethal Difficulty is a 2025 fork of the original LethalEscape (same per-enemy escapes for 11 inside enemies, which LethalEscapeUpdated also does, with more), but gates them behind a difficulty level (Easy to Extreme, or Gradual through the day) and adds vent modifiers (every vent holds an enemy, vents spawn at once) and optional enemy waves, which LethalEscapeUpdated doesn't do. LethalEscapeUpdated is newer and far more downloaded."),
]

# Content variants of the same thing, by what they change (her rule: "Yes, all variants"). Reviewed by hand, 2026-12-04.
VARIANTS = {
    "Jester music swaps": ["atg/FreeJester", "AriDev/JesterFree", "Mugen/FreeJesterPlus", "Shabubu/JesterSCP"],
    "Bracken model swaps": ["Vulf/GokuBracken", "OrtonLongGaming/FreddyBracken"],
    "Bracken sound swaps": ["Crazybloglog/Horrifying_Bracken", "J_Mods/CreepyBrackens", "PersonalizedDevelopmentHell/FreddyBrackenSounds",
                            "pineapple3333/Bracken_Neck_UwU"],
    "Coilhead model swaps": ["raydenoir/SCP173CoilheadSFX", "raydenoir/WeepingAngels", "CommanderJoJo/ThiccCoilHead", "Frostty/SCP173Coilhead"],
    "Hoarding Bug voice swaps": ["sunnobunno/YippeeMod", "HoffmanTV/angry_british_bug", "JacuJ/YippeeTwo", "Pounderinos/MTFVoices"],
    "Thumper swaps": ["swaptzy/SonicThumper", "Juustiiin/DIO_Thumper"],
    "Apparatus / meltdown music": ["sapphlre/SCPSecretLaboratoryEscapeMusic", "Juustiiin/Alpha_Warhead_Meltdown_UPDATED",
                                   "skypenguin/Alpha_Warhead_Meltdown", "FxRbit_PixelParty/Custom_Meltdown", "AZoT22/Alpha_Warhead_Meltdown_Lightweight",
                                   "Lucah08/SCPSecretLaboratoryEscapeMusic", "novanator/CASSIEAparatusDetonationSequence",
                                   "BTW/SCPMeltdown1000QuotaStareEscapeMusic", "lilscp/musicacancerosa"],
    # Fudoki/SCPSL_ESCAPE_MELTDOWN left out (her call, 2026-12-04): not a variant; a different PTEM pack that
    # overwrites PTEM/FacilityMeltdown configs and conflicts with sapphlre's (see BORDERLINE).
    "SCP: Secret Laboratory sound packs": ["Ezio_Bugmaker/Lethal_Company_Secret_Laboratory_SCP_Sounds_and_Music",
                                           "Razz/Lethal_Company_Secret_Laboratory_SCP_Sounds_and_Music"],
    "Catnap player models": ["Shadowie/Catnap", "pokefranzi/Catnap", "pokefranzi/Catnap_Adult_AU"],
    "Dog Day player models": ["Shadowie/DogDay", "TsuShi/DogDay"],
    "Huggy Wuggy \"On cie zje\" sound": ["Floppaladn/HuggyWuggyPolish", "DwaynePL/HuggyWuggyGay"],
}

# Known groups of mods for the same fix or job, for `candidates` (any section).
GROUPS = [
    ["atg/FreeJester", "AriDev/JesterFree", "Mugen/FreeJesterPlus"],
    ["Badham_Mods/SCPFoundationDungeon", "Entity378/SCPFoundationDungeonPatched", "TamTeam/SCPFoundationDungeonFork"],
    ["taffyko/BetterSprayPaint", "Aspect/BetterSprayPaint_v80Fix", "MINE9289/BetterSprayPaintForkColors"],
    ["PixL/KeepFurniture", "ButteryStancakes/KeepUnlocks"],
    ["RaspberryProgramming/NoDeathDespawn", "Dammsugare/KeepScrap", "guy7cc/LCNoPropsLost", "MrHydralisk/SaveOurLoot", "neahyu_friends/PreventLoosingScrap",
     "ascendtv/ScrapLossBalancer", "Rudeman/SimpleTeamLives"],
    ["gamehog44/LethalRadiation", "loaforc/FacilityMeltdown"],
    ["gugger/LegacyDunGenFix", "Zaggy1024/DunGenReferenceFixer"],
    ["Hamunii/JetpackWarning", "ButteryStancakes/JetpackFixes"],
    ["ButteryStancakes/VentSpawnFix", "ButteryStancakes/SpawnCycleFixes"],
    ["woah25/LethalEscapeUpdated", "AudioKnight/StarlancerEnemyEscape", "TheDevNate/Lethal_Difficulty"],
]

HERS = {"in-pack", "partial"}
STOP = set("""a an the and or of to in on for with without from by is are be it its this that you your their they
them as at can will mod mods adds add added lets makes make game lethal company v81 v80 v70 v50 v49 v45 config
configurable more new also all any into when which not no so up out just only now has have like some one each
other than then there these those what who how all players player""".split())

def words(s):
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s or "")
    return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2]

def rule_ok(old, new):
    return new.get("last_updated", "") > old.get("last_updated", "") and new.get("downloads", 0) > old.get("downloads", 0)

def tested(m):
    return m["status"] in ("works", "broken") or bool(m.get("tested"))

def bad_target(m):
    if m.get("broken_v81") or m.get("broken_via"): return "broken on v81"
    if m.get("deprecated") or "deprecated" in m.get("tags", []): return "deprecated"
    if m.get("superseded_by") and "superseded_why" not in m: return "itself superseded"   # marks made outside this tool
    return None

def blocked(old, new, rule="strict"):
    """Why a pair can't be marked, or None."""
    if old.get("ours_mod") or new.get("ours_mod"): return "one of ours"
    if old["status"] in HERS: return f"status {old['status']} (hers)"
    b = bad_target(new)
    if b: return f"the replacement is {b}"
    if rule == "her": return None   # her explicit call: dates and downloads not checked
    if rule == "works":
        if not (tested(old) and tested(new)): return "not both tested by us"
        if not (old["status"] == "broken" or old.get("broken_v81")): return "the old one isn't tested broken on v81"
        if new["status"] != "works": return "the replacement isn't tested works"
        return None
    if not rule_ok(old, new): return "fails the rule (newer AND more downloads)"
    return None

def load():
    return json.load(open("data/mods.json", encoding="utf-8"))

def candidates(d, top):
    mods = [m for m in d["mods"] if not m.get("ours_mod") and not m.get("superseded_by")]
    decided = {t[0] for t in DECISIONS + BORDERLINE}   # reviewed already
    docs = {m["id"]: words(m["name"]) * 3 + words(m.get("description", "")) for m in mods}
    df = collections.Counter(w for t in docs.values() for w in set(t))
    n = len(docs)
    def vec(t):
        c = collections.Counter(t); v = {w: k * math.log(n / df[w]) for w, k in c.items()}
        z = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / z for w, x in v.items()}
    vs = {k: vec(t) for k, t in docs.items()}
    out = []
    by_sec = collections.defaultdict(list)
    for m in mods: by_sec[(m["section"], m.get("subsection"))].append(m)
    for grp in by_sec.values():
        for i, a in enumerate(grp):
            for b in grp[i + 1:]:
                s = sum(x * vs[b["id"]].get(w, 0) for w, x in vs[a["id"]].items())
                if s < 0.25: continue
                old, new = (a, b) if rule_ok(a, b) else (b, a) if rule_ok(b, a) else (None, None)
                if not old or old["id"] in decided: continue
                out.append((s, old, new))
    byid = {m["id"]: m for m in d["mods"]}
    for g in GROUPS:
        ms = [byid[i] for i in g if i in byid]
        for a in ms:
            for b in ms:
                if a is not b and rule_ok(a, b) and a["id"] not in decided: out.append((1.0, a, b))
    out.sort(key=lambda x: -x[0])
    for s, o, nw in out[:top]:
        why = blocked(o, nw)
        print(f"{s:.2f} [{o['section']}] {o['id']} ({o['downloads']}, {o['last_updated']}, {o['status']}) -> "
              f"{nw['id']} ({nw['downloads']}, {nw['last_updated']}, {nw['status']}){'  BLOCKED: ' + why if why else ''}")
        print(f"      old: {o.get('description', '')[:110]}\n      new: {nw.get('description', '')[:110]}")

def variant_pairs(byid):
    """(old, new, why) for every content variant beaten by another in its group."""
    out = []
    for group, ids in VARIANTS.items():
        ms = [byid[i] for i in ids if i in byid]
        ok = [o for o in ms if not bad_target(o)]   # possible replacements
        beaten = {m["id"] for m in ms if any(rule_ok(m, o) for o in ok)}
        for m in ms:
            top = [o for o in ok if rule_ok(m, o) and o["id"] not in beaten]
            if not top: continue
            n = max(top, key=lambda o: o["downloads"])
            out.append((m["id"], n["id"], f"Another take on the same thing ({group}); {n['name'].replace('_', ' ')} is newer and more downloaded.", "variant"))
    return out

def apply(d):
    byid = {m["id"]: m for m in d["mods"]}
    want, problems = {}, []
    for t in DECISIONS + variant_pairs(byid):
        old, new, why, rule = (t + ("strict",))[:4]
        if old in want: continue   # a hand decision wins over a variant pair
        if old not in byid or new not in byid: problems.append(f"{old} -> {new}: not on the list"); continue
        b = blocked(byid[old], byid[new], rule)
        if b: problems.append(f"{old} -> {new} ({rule}): {b}"); continue
        want[old] = (new, why, rule)
    for old in [o for o, (n, _, _) in want.items() if n in want]:   # never point at a mod that is itself superseded
        problems.append(f"{old} -> {want[old][0]}: the replacement is itself superseded"); want.pop(old)
    marked = cleared = 0; by_rule = collections.Counter()
    for m in d["mods"]:
        if m["id"] in want:
            m["superseded_by"], m["superseded_why"], rule = want[m["id"]]; marked += 1; by_rule[rule] += 1
        elif "superseded_why" in m:   # made by this tool earlier, no longer holds
            m.pop("superseded_by", None); m.pop("superseded_why", None); cleared += 1
    linked = 0
    for r in d.get("removed", []):   # older superseded mods kept in `removed`: link them for "Show alternates"
        mm = re.search(r"Superseded by ([A-Za-z0-9_]+/[A-Za-z0-9_]+)", r.get("why", ""))
        if mm and mm.group(1) in byid and not r.get("replaced_by"): r["superseded_by"] = mm.group(1); linked += 1
    json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    print(f"marked {marked} {dict(by_rule)}, cleared {cleared}; superseded in all: {sum(bool(m.get('superseded_by')) for m in d['mods'])}; removed linked: {linked}")
    for o, (n, w, r) in sorted(want.items()):
        print(f"  [{r}] {o} -> {n}" + ("  (status " + byid[o]["status"] + ")" if byid[o]["status"] not in ("untested", "works", "broken", "testing") else ""))
    for p in problems: print("NOT MARKED:", p)

if __name__ == "__main__":
    a = sys.argv[1:] or ["apply"]
    if a[0] == "candidates": candidates(load(), int(a[1]) if len(a) > 1 else 80)
    elif a[0] == "apply": apply(load())
    else: sys.exit(__doc__)
