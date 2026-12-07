"""Her words (2026-12-06): "audit then combine the other Like enemy escape mods".
Enemy escape audit (decompiled DLLs + READMEs; verdicts in tools/supersede.py BORDERLINE and tools/audited.py):
- woah25/LethalEscapeUpdated is the main row. Same-job alternates, both in `removed` with replaced_by (shown under its
  "Show alternates", not tickable): xCeezy/LethalEscape (the original, added earlier) and woah25/UpdatedEscape
  (0.8.6, 2024-09-02, the fork's own first upload, deprecated, 29 downloads).
- pierre67/LethalEscapeThrottle (added as a row by intake.py) is an add-on, not an alternate: noted, not auto_add
  (it changes retry timing and logs by default, untested by us).
- AudioKnight/StarlancerEnemyEscape and TheDevNate/Lethal_Difficulty (added as a row) only partly overlap: BORDERLINE.
- Left out: Frozendevv/Modpack and ModpackUpdate (Thunderstore modpacks bundling LethalEscape 0.8.5)."""
import json, pathlib
p = pathlib.Path(__file__).resolve().parent.parent / "data" / "mods.json"
d = json.loads(p.read_text(encoding="utf-8"))
if not any(e.get("id") == "woah25/UpdatedEscape" for e in d["removed"]):
    d["removed"].append({"id": "woah25/UpdatedEscape",
        "why": "The first upload of the LethalEscape fork by the same author (0.8.6, 2024-09-02), deprecated on Thunderstore; LethalEscapeUpdated is the maintained one.",
        "replaced_by": "woah25/LethalEscapeUpdated"})
WHY = {
    "pierre67/LethalEscapeThrottle": "Add-on for LethalEscapeUpdated (needs it): a performance fix, not an alternate.",
    "TheDevNate/Lethal_Difficulty": "A fork of the original LethalEscape with difficulty levels; next to the other escape mods.",
}
for m in d["mods"]:
    if m["id"] in WHY:
        m["section"] = "monster-fixes"; m["why_here"] = WHY[m["id"]]
p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
