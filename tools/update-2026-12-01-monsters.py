"""One-off, 2026-12-01: sections for the monster intake, and where the top 100 monster-tagged mods go.
Run before tools/intake.py with the overrides this writes. Her asks: a Masked section, an SCP sub-section of monsters,
a "kill monsters" section (loot for kills), and Symbiosis beside FairAI ("basically just the same as fair ai")."""
import json, sys
p = "data/mods.json"; d = json.load(open(p, encoding="utf-8"))
s = d["sections"]
for new, after in (("scp-monsters", "new-monsters"), ("masked", "scp-monsters"), ("kill-monsters", "monster-fixes")):
    if new not in s: s.insert(s.index(after) + 1, new)
MOVE = {"qwbarch/Mirage": ("masked", "Voice mimicking for the Masked."),
        "ButteryStancakes/MaskFixes": ("masked", "Fixes for masks and the Masked."),
        "Entity378/SellBodiesFixed": ("kill-monsters", "Sell the bodies of monsters you kill.")}
for m in d["mods"]:
    if m["id"] in MOVE: m["section"], m["why_here"] = MOVE[m["id"]]
json.dump(d, open(p, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)

O = {}
def put(section, why, *ids):
    for i in ids: O[i] = [section, why]
put("scp-monsters", "", "ProjectSCP/SCP1507", "ProjectSCP/SCP966", "ProjectSCP/SCP999", "ProjectSCP/SCP3199", "ProjectSCP/SCP173", "ProjectSCP/PSCP106")
put("scp-monsters", "SCP items that come with a monster.", "ProjectSCP/HeavyItemSCPs")
put("scp-monsters", "Replaces the Coilhead with SCP-173 (model and sounds).", "raydenoir/SCP173CoilheadSFX")
put("masked", "Better AI for the Masked (experimental).", "VirusTLNR/LethalIntelligenceExperimental")
put("masked", "The Masked copy your friends' voices.", "Tim_Shaw/Wendigos_Voice_Cloning")
put("masked", "Dead bodies and mimics come back to life.", "slayer6409/NightOfTheLivingMimic")
put("kill-monsters", "Loot drops when monsters die.", "TheFluff/GetLootForKills", "MamboDancer/MobDrops")
put("kill-monsters", "A daily monster to hunt for a scrap reward.", "doggosuki/Huntdown")
put("kill-monsters", "Monster ranks, and killed monsters can be sold.", "VELD/Enhanced_Monsters")
put("interior-fixes", "Like FairAI: items, monsters and players can hurt each other.", "NiceHairs/Symbiosis")
put("interior-fixes", "Turrets can be disabled with a shovel (trap).", "MiffyL/Kill_It_With_Shovel")
put("interior-fixes", "Fire exits.", "Electric131/IsThisTheWayICame")
put("monster-fixes", "", "ButteryStancakes/BarberFixes", "SillySquad/Arachnophilia", "Fandovec03/SpiderPositionFix", "PureFPSZac/NestFix",
    "AudioKnight/StarlancerEnemyEscape", "woah25/LethalEscapeUpdated", "BaronDrakula/MoreCounterplay", "necrowing/StopBeesOpeningDoors")
put("monster-fixes", "Changes an existing monster (a tweak more than a fix).", "Caseuhdeeyuh/MolesterLootBug", "mattplays/HoarderBugUseItems",
    "nihl/HungryCompany", "Goobius/Scary_Coil_Head", "Astanpaeus/CreepyGirl", "Panton/Racist_Hoarding_Bugs")
put("monster-fixes", "How many of each monster spawn.", "QuokkaCrew/MoreMonsters")
put("monster-fixes", "Monsters fight each other.", "Fandovec03/Natural_selection")
put("monster-fixes", "Reworks the Barber as the Clay Surgeon.", "dopadream/ClaySurgeonOverhaul")
put("model-replacers", "Reskins of vanilla monsters.", "DistinctBlaze/ExtraEnemyVariety", "DistinctBlaze/ColorfulEnemyVariety")
put("model-replacers", "", "raydenoir/WeepingAngels", "CommanderJoJo/ThiccCoilHead", "swaptzy/SonicThumper")
put("sounds", "", "HoffmanTV/angry_british_bug", "atg/FreeJester", "AriDev/JesterFree", "Crazybloglog/Horrifying_Bracken",
    "J_Mods/CreepyBrackens", "Mugen/FreeJesterPlus", "SkrimpGang/AAAAAGHH", "gewdz/AmberAlert")
put("broad", "A dice scrap item that sets off random events.", "slayer6409/Emergency_Dice_Updated")
put("broad", "40+ random events each day.", "DrinkableWater/Brutal_Company_Minus")
put("library", "", "Fandovec03/NaturalSelectionLib")
put("hud", "Scan shows the type and number of monsters on the map.", "299792458/ScanForEnemies")
put("new-monsters", "Monster variants (some with turrets on their heads).", "Zehs/ToilHead")
put("new-monsters", "Variants of vanilla monsters, made for his moons.", "Magic_Wesley/Wesleys_Ememy_Variants")
json.dump(O, open(sys.argv[1], "w"), indent=1)
print(len(O), "overrides;", s)
