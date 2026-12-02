"""One-off, 2026-12-01: results of the six solo runs (each mod + its dependencies only), and her rule:
broken gameplay tweak -> suggest a newer mod that does the same, or mark it a candidate for us to update;
broken content mod -> just flag it."""
import json
p = "data/mods.json"
d = json.load(open(p, encoding="utf-8"))
R = {
    "Pooble/LCBetterSaves": (
        ["Solo test 2026-12-01: still broken on its own. Its save menu fails to set up (5 errors). Gameplay tweak; no newer mod that does the same turned up (LCBetterSavesFix is from 2024 and fixes something else)."],
        True, ""),
    "FlipMods/HotbarPlus": (
        ["Solo test 2026-12-01: on its own it still throws while the game saves on quit (SaveManager.OnSaveGameValues), and the game's settings loader errors at the menu. Gameplay tweak; no newer mod does the same (v80's own tool slot covers a little of it)."],
        True, ""),
    "Yorimor/CustomStoryLogs": (
        ["Solo test 2026-12-01: crashes on its own while starting up (NullReferenceException in its Awake). Library: try Magic_Wesley/CustomStoryLogsFixed instead (updated 2026-09-12, \"fixes a couple bugs until the original gets updated\"). Not tested yet."],
        False, "Magic_Wesley/CustomStoryLogsFixed"),
    "mrgrm7/LethalCasino": (
        ["Solo test 2026-12-01: errors on v81 on its own (its main-menu patch calls a method v81 removed). Content mod. Someone made lethal_coder/Casino_v81_Patch (2026-04-12) for it; not tested."],
        False, ""),
    "IntegrityChaos/Diversity": (
        ["Solo test 2026-12-01: errors on its own: DiversityDungeonGen.dll never loads (the mod looks for it in the wrong folder, a packaging bug rather than v81). The rest loaded."],
        False, ""),
    "loaforc/loaforcsSoundAPI": (
        ["Solo test 2026-12-01: its add-on loaforcsSoundAPI_LethalCompany 1.0.2 logs one failed patch on its own too (a report-only patch that expects LethalLevelLoader). Sounds still load; not really broken."],
        False, ""),
}
for m in d["mods"]:
    if m["id"] in R:
        flags, cand, repl = R[m["id"]]
        m["test_flags"] = flags
        m["update_candidate"] = cand
        if repl: m["replacement"] = repl
json.dump(d, open(p, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("ok")
