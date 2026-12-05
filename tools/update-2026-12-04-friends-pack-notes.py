"""python -I tools/update-2026-12-04-friends-pack-notes.py
Problems found in the friends pack on 2026-12-04 (automated 5d runs with Blame Finder, and the evening play session),
written into each mod's `notes` (only fills or replaces the note this script wrote; leaves other notes alone).
Sources: the 5d Blame Finder reports, the play-session log and report, the queue and the mod-decisions log."""
import json

P = "Friends pack, 2026-12-04: "
NOTES = {
    "DrinkableWater/Brutal_Company_Minus":
        "0.13.22 logs harmless errors (see the warning above), plus \"Enemy prefab is null\" when an event adds an enemy, and on a "
        "client in someone else's lobby one \"Write permissions (Server) for this client instance is not allowed\" from its event text. "
        "It still runs; a Modpack Harmonizer fix is planned.",
    "doggosuki/Huntdown":
        "1.6.5 spawns its hunt target the moment the ship lands. Once a finished hunt gave no reward (NullReferenceException in "
        "SpawnMissionReward: it looks items up by name, so one a mod renamed isn't found); the next hunt paid out.",
    "Snowlance/Rats":
        "1.4.2 throws a NullReferenceException twice while quitting (its GrabbableObject.OnDestroy patch runs after the network is gone). "
        "Harmless; one quit froze in a run, but that run had other causes, so it isn't pinned on Rats.",
    "slayer6409/Emergency_Dice_Updated":
        "1.14.2 throws a NullReferenceException when leaving a lobby or quitting (ResetSettingsShared in its network despawn). Harmless.",
    "SoftDiamond/RollingGiant":
        "2.6.3 throws \"Error while disconnecting: NullReferenceException\" from its StartDisconnect patch when leaving or quitting. Harmless.",
    "slayer6409/NightOfTheLivingMimic":
        "1.2.1 logs an empty Fatal line at start-up (no text, so what failed is unknown). Taken out of the friends pack.",
    "Lega/TheDoctor":
        "1.0.6 ships a second DLL (TheDoctorAddon.dll) that needs Lega's AddonFusion, which isn't a dependency, so BepInEx skips the add-on "
        "at start-up; The Doctor itself loads. Taken out of the friends pack with LegaFusionCore (a suspect, unconfirmed, in a cabinet freeze).",
    "Lega/LegaFusionCore":
        "Its code uses the game's animated door trigger, so it was the main suspect (unconfirmed) when a client froze opening the ship's "
        "storage cabinet. Taken out of the friends pack with The Doctor.",
    "SurfacedTeam/Surfaced":
        "1.7.1: the clownfish's speed boost can stay for good (a player who got it and then died stayed fast; from reading its code, "
        "the boost is only undone in some cases and never on death). Also logs Nemo navmesh errors while the ship leaves (54 each in one session).",
    "Plotection/MoneyForKills":
        "1.4.4 with Progressive Deadline 2.0.0: the deadline never comes (\"1 day left\" three days running). Fixed in Modpack Harmonizer 0.1.4 "
        "(pre-release; checked in a simulation, not yet in game).",
    "LethalOrg/ProgressiveDeadline":
        "2.0.0 with Money For Kills 1.4.4: the deadline never comes (\"1 day left\" three days running). Fixed in Modpack Harmonizer 0.1.4 "
        "(pre-release; checked in a simulation, not yet in game).",
    "ProjectSCP/HeavyItemSCPs":
        "2.0.0: the Wendigo (SCP-323-1) spawns outside too early in the day, and so does a hunchback flesh monster we take to be its "
        "SCP-427-1. Both follow the moon's normal outside spawn times. Not fixed.",
    "Zingar/Atlas_Abyss":
        "1.2.6: landing in Foggy weather logged a LethalLevelLoader weather reset error. Suspected (not confirmed) of leaving black chunks "
        "on screen (trees, sky) that lasted after leaving the moon. Taken out of the friends pack.",
    "ProjectSCP/SCP939":
        "1.0.4: when SCP-939 bumps into a Bunker Spider, the spider throws a NullReferenceException in TriggerChaseWithPlayer (it chases with no player). Harmless so far.",
    "EliteMasterEric/Coroner":
        "2.4.2: its stun grenade patch threw a NullReferenceException once (caught, logged as an error), and one death by a moon's "
        "kill trigger couldn't be named. Harmless.",
    "bcs4313/Soul_Devourer_Enemy":
        "1.3.5: its sound throws \"An invalid seek position\" audio errors (3 in one session), and the game once complained its prefab has "
        "the wrong enemy type when spawning it outside. It still spawned.",
    "TeamXiaolan/DawnLib":
        "0.9.27: an ArgumentOutOfRangeException in its enemy pathfinding (ClearProximityNodes) and one \"Parent object is null\" for a ship "
        "object's placement collider. Harmless so far.",
    "IAmBatby/LethalLevelLoader":
        "1.7.13 logs \"Foggy ... Resetting For Safety!\" when a moon's fog settings are out of order (seen landing on Atlas Abyss). "
        "It fixes the values itself; the moon's data is the cause.",
    "KoderTeh/Boombox_Controller":
        "1.2.7: an IndexOutOfRangeException in its hover-tip patch (FirstEmptyItemSlot), 217 times in one session. No visible effect reported.",
}
d = json.load(open("data/mods.json", encoding="utf-8"))
by = {m["id"]: m for m in d["mods"]}
missing = set(NOTES) - set(by)
assert not missing, missing
for mid, text in NOTES.items():
    m = by[mid]
    old = m.get("notes", "")
    if old and not old.startswith(P):
        m["notes"] = old + " " + P + text
    else:
        m["notes"] = P + text
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print(len(NOTES), "notes set")
