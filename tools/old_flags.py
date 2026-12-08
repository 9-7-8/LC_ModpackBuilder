"""Error flags that are old and no longer relevant (her ask, 2026-12-05: "modpack builder shouldn't list old, no longer
relevant errors"). derive.py (which runs last) moves them from test_flags to test_flags_old, so the page doesn't show
them and they don't earn the ERRORS tag; the text is kept in the data.

A flag is old when:
  - the row installs our fork instead (install_instead) or adds our own patch/fork with it (auto_add, 9_7_8/ only): picking it never shows the error (automatic);
  - Modpack Harmonizer fixes it (the row's "Exactly what Modpack Harmonizer changes" fold says how), listed in OLD below;
  - a later flag on the same row says the same thing, or it was seen on an older version than the one listed (OLD below).
Add a row to OLD when a fix lands; each entry is a piece of the flag's text that picks it out, with the reason."""

OLD = {
    "FlipMods/ReservedItemSlotCore": [("SessionManager.OnSaveGameValues", "Modpack Harmonizer's saving part fixes it")],
    "EliteMasterEric/Coroner": [("Coroner 2.0.0 logs", "seen on Coroner 2.0.0; the list has 2.4.2, which works in the friends pack")],
    "FlipMods/FasterItemDropship": [("DropshipUpdatePrefix", "Modpack Harmonizer's FasterItemDropship part fixes it")],
    "mrgrm7/LethalCasino": [("Tested 2026-12-04 (friends pack, with Blame Finder)", "repeated by the later 5d line"), ("loadingDarkenScreen", "Modpack Harmonizer's Lethal Casino part fixes it (game run 2026-12-05, MB-MHCasino2: a roulette bet, 0 errors)")],
    "quackandcheese/MirrorDecor": [("Releasing render texture", "Modpack Harmonizer's MirrorDecor part fixes it")],
    "TeamXiaolan/DawnLib": [("ordering terminal commands", "caused by MemeSoundboard's empty page, which Modpack Harmonizer fills in")],
    "Flof/MemeSoundboard": [("null displayText", "Modpack Harmonizer's MemeSoundboard part fixes it")],
    "Caigan/Tokucade_Scrap": [("goldencheese", "Modpack Harmonizer's Tokucade Scrap part fixes it")],
    "flerouwu/LC_FastStartup": [("Failed to remove splash screen", "Modpack Harmonizer's Startup part fixes it")],
    "ProjectSCP/SCP3199": [("Tag: treat is not defined", "Modpack Harmonizer's SCP-3199 part fixes it (game run 2026-12-05, MB-MHSmall rerun 3: 0 exceptions)")],
    "ProjectSCP/SCP966": [("NullReferenceException in its DoAIInterval", "Modpack Harmonizer's SCP-966 part fixes it (game run 2026-12-05, MB-MHSmall rerun 3: 0 exceptions)")],
    "MikuOreo/Fairer_Fire_Exits": [("GameNetworkManager.Disconnect prefix", "Modpack Harmonizer's Fairer Fire Exits part fixes it (game run 2026-12-05, MB-MHApparatus-value: closed while hosting, 0 errors; Harmonizer 0.1.7)")],
    "ProjectSCP/SCP999": [("TargetClosestEnemy", "Modpack Harmonizer 0.1.23's SnowyLib: enemies with no eyes part fixes it (cause: enemies with no eye, e.g. Prototax; game runs 2026-12-08 in a friends-pack copy: 2,243 errors off, 0 on)")],
    "ProjectSCP/SCP4666": [("ChangePlayerSizeRpc", "Modpack Harmonizer's SCP-4666 part fixes it (game run 2026-12-05, MB-MHSmall rerun 3: 0 exceptions)")],
    "necrowing/DramaMask": [("Undefined target method", "Modpack Harmonizer's v81 call fixer fixes it (game run 2026-12-05, MB-MHSmall rerun 3: 0 exceptions)")],
    "Sconeys/AnomalousDucks": [("pre-v81 parameters", "Modpack Harmonizer's v81 call fixer fixes it (game run 2026-12-05, MB-MHSmall rerun 3: 0 exceptions)")],
    "Goobius/Scary_Coil_Head": [("pre-v81 parameters", "Modpack Harmonizer's v81 call fixer fixes it (game run 2026-12-05, MB-MHSmall rerun 3: 0 exceptions)")],
    "Tubbbe/Mystery_Button": [("never unsubscribes its join handler", "Modpack Harmonizer's Join and leave handlers part fixes it (Harmonizer 0.1.12; automated two-copy LAN runs 2026-12-06: with it on the client joined after the re-host)")],
    "Bob123/Haunted_Harpist": [("4 members gone in v81", "V0id's HauntedHarpistFix (added automatically) fixes it (game run 2026-12-05, MB-5mTest: all three ghosts ran and died, 0 errors)")],
    "Inculta/SCP087B_Death_Music_Replacement": [("ships its own CustomSounds.dll", "our CustomSounds v81 Fork 81.2.0 ignores that copy (game run 2026-12-05, MB-5mTest: its 3 death-music sounds replaced, 0 errors)")],
}


def is_old(m, flag):
    ours = [x for x in [m.get("install_instead") or ""] + list(m.get("auto_add") or []) if x.startswith("9_7_8/")]
    if ours:   # our own fork or patch comes with it
        return True
    return any(piece in flag for piece, _ in OLD.get(m["id"], []))
