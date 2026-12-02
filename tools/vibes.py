"""python -I tools/vibes.py
Sets `vibe` on mods players actually see: "immersive" (fits the game's horror tone) or "meme" (a joke, parody or
silly swap). Her rule (2026-12-01): shown right after CONTENT/TWEAK; libraries and mods nobody sees get neither.
Default for visible mods is immersive; MEME lists the jokes. Claude's first sorting, with her corrections (2026-12-01: FairAI and VileVendingMachine immersive, Football meme)."""
import json

UNSEEN_SECTIONS = {"library", "performance"}
UNSEEN = {"Zaggy1024/DunGenReferenceFixer", "9_7_8/ColliderFix", "9_7_8/Firing_And_Team_Wipe_Patcher", "AudioKnight/StarlancerAIFix",
          "Hardy/LCMaxSoundsFix", "Fandovec03/SpiderPositionFix", "Crafty/LunarConfig", "Hexnet111/SuitSaver"}
MEME = {
    # monsters and models
    "Vulf/GokuBracken", "OrtonLongGaming/FreddyBracken", "CommanderJoJo/ThiccCoilHead", "swaptzy/SonicThumper",
    "AmesBoys/ImmortalSnail", "bcs4313/Moai_Enemy", "XuXiaolan/PjonkGoose", "Sconeys/Gnomes", "Kittenji/Herobrine",
    "Snowlance/Rats", "MadCows/LinkStatue", "347956/JPOGTrex", "Kittenji/Football",
    "Caseuhdeeyuh/MolesterLootBug", "Panton/Racist_Hoarding_Bugs", "necrowing/StopBeesOpeningDoors", "nihl/HungryCompany",
    # sounds
    "sunnobunno/YippeeMod", "sunnobunno/LandMineFartReverb", "HoffmanTV/angry_british_bug", "atg/FreeJester",
    "AriDev/JesterFree", "Mugen/FreeJesterPlus", "SkrimpGang/AAAAAGHH", "J_Mods/CreepyBrackens", "gewdz/AmberAlert",
    # emotes and odds
    "Gemumoddo/BadAssCompany", "FlipMods/TooManyEmotes", "mrgrm7/LethalCasino", "slayer6409/Emergency_Dice_Updated",
    "Juustiiin/DIO_Thumper", "YippieDev/LethalApertureDunGen", "Jehlou/GottaGoLethal",
    # moons
    "Repyl/PeterGriffinHouse", "Magic_Wesley/MorvDonalds", "Magic_Wesley/Facto", "Dafini/Dafis_Mega_Moon_Pack_Emporium",
    "SolidStone/LethalMinecraftVillage", "MoonriseProject/Springfield", "RealeStudios/CastleGrounds", "RealeStudios/BigBoosHaunt",
    "SlushyRH/FreeeeeeMoooooons", "TimeMonkey/Cheaper_Fuel_Company",
}
d = json.load(open("data/mods.json", encoding="utf-8"))
counts = {"immersive": 0, "meme": 0, "none": 0}
for m in d["mods"]:
    if m["section"] in UNSEEN_SECTIONS or m["id"] in UNSEEN:
        m.pop("vibe", None); counts["none"] += 1; continue
    m["vibe"] = "meme" if m["id"] in MEME else "immersive"
    counts[m["vibe"]] += 1
missing = MEME - {m["id"] for m in d["mods"]}
assert not missing, missing
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print(counts)
