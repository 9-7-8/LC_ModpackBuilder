"""Mods whose error flags are harmless background noise (her rule, 2026-12-05: "mods should only have the "errors on v81"
tag if they have truly game-breaking errors, not harmless background noise"). derive.py gives the ERRORS tag only to
rows with a current test flag that isn't listed here; the flag text still shows under the row as a note.

Game-breaking (keeps the tag): errors every frame or AI tick, endless log spam, a feature or the whole mod not
working, a missing/changed game or library method it calls, or it breaking other mods. Harmless (listed here): a
one-off error at start-up or on leaving, errors that don't stop anything working, a few missing sound files.
Each entry is the mod id with why it's harmless (Claude's reading of the flag, 2026-12-05)."""

MINOR = {
    "KyleTheScientist/Scrap_Magic": "one failed hook in its dependency SmartItemSaving at start-up (item positions when saving); the run played through",
    "Tweenz/LateLanding": "no error of its own in the late-join run; the only note is the joiner's quota screen showing one day less until take-off",
    "DrinkableWater/Brutal_Company_Minus": "4 log lines when the ship leaves after its Warzone event; the round played through",
    "Bknibb/BrutalCompanyMinusCurrentEventsCommand": "2 errors while events were chosen and stale event descriptions; the round played through",
    "MaxWasUnavailable/LethalModDataLib": "one error at start-up registering compatibility types; everything else loaded",
    "PopleZoo/BetterItemScan": "the 2 errors were in the game's own meteor shower code",
    "Renegades/WalkieUse": "logs a status line (\"Terminal Walkie: False\") at error level",
    "Zingar/SecretLabs": "nav mesh warnings logged as errors on one moon; landing, dying and leaving were fine",
    "Yoshify/DiscJockey": "one error when leaving a game",
    "Reiko88/Observer": "4 errors in its ambience sound call",
    "mrov/LethalRichPresenceExperimental": "one error because Discord wasn't running",
    "BaronDrakula/ReservedAnimalSlot": "one load error for its NeedyCats support when NeedyCats isn't installed",
    "itekso/SCPCB_Soundpack": "two of its sound sets don't load; the rest work",
    "Snowlance/Rats": "an error only while the game quits",
    "slayer6409/Emergency_Dice_Updated": "an error only while the game quits",
    "SoftDiamond/RollingGiant": "an error only while the game quits",
    "MikuOreo/Fairer_Fire_Exits": "an error only when the game is closed while hosting",
    "slayer6409/NightOfTheLivingMimic": "its start-up banner logged at Fatal level",
    "bcs4313/Soul_Devourer_Enemy": "one audio seek error on the moon",
    "Ccode_lang/The_Rolling_Chair": "the log flood was the vanilla game's own line, not the chair",
    "Bob123/Haunted_Harpist": "the note says it needs V0id's HauntedHarpistFix, which is added automatically; with it, no errors (2026-12-05)",
    "skypenguin/Alpha_Warhead_Meltdown": "the warning announcer sounds aren't replaced; the rest work",
}

def is_minor(m):
    return m["id"] in MINOR
