"""Mods whose error flags are harmless background noise (her rule, 2026-12-05: "mods should only have the "errors on v81"
tag if they have truly game-breaking errors, not harmless background noise"). derive.py gives the ERRORS tag only to
rows with a current test flag that isn't listed here; the flag text still shows under the row as a note.

Game-breaking (keeps the tag): errors every frame or AI tick, endless log spam, a feature or the whole mod not
working, a missing/changed game or library method it calls, or it breaking other mods. Harmless (listed here): a
one-off error at start-up or on leaving, errors that don't stop anything working, a few missing sound files.
Each entry is the mod id with why it's harmless (Claude's reading of the flag, 2026-12-05)."""

MINOR = {
    "MaxWasUnavailable/LethalModDataLib": "one error at start-up registering compatibility types; everything else loaded",
    "PopleZoo/BetterItemScan": "the 2 errors were in the game's own meteor shower code",
    "Renegades/WalkieUse": "logs a status line (\"Terminal Walkie: False\") at error level",
    "Zingar/SecretLabs": "nav mesh warnings logged as errors on one moon; landing, dying and leaving were fine",
    "Yoshify/DiscJockey": "one error when leaving a game",
    "Reiko88/Observer": "4 errors in its ambience sound call",
    "mrov/LethalRichPresenceExperimental": "one error because Discord wasn't running",
    "BaronDrakula/ReservedAnimalSlot": "one load error for its NeedyCats support when NeedyCats isn't installed",
    "itekso/SCPCB_Soundpack": "two of its sound sets don't load; the rest work",
    "skypenguin/Alpha_Warhead_Meltdown": "the warning announcer sounds aren't replaced; the rest work",
}

def is_minor(m):
    return m["id"] in MINOR
