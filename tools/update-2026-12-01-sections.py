"""One-off, 2026-12-01: her new sections and the pre-v81 flag. Edits data/mods.json in place
(keeps statuses and notes).

- "monsters" becomes "new-monsters"; changes to existing monsters go in "monster-fixes".
- New "model-replacers" and "broad" (touches many parts of the game; prime candidates to split into her own mods).
- pre_v81: last updated before 2026-04-08. v80 left beta on 2026-04-05; the first mod saying [V81]
  (VirusTLNR/MaskedInvisFix 0.0.3) is dated 2026-04-08, so v81 was out by then.
Usage: python -I tools/update-2026-12-01-sections.py data/mods.json
"""
import json, sys

V81_CUTOFF = "2026-04-08"
SECTIONS = [
    "moons", "interiors", "new-monsters", "monster-fixes", "model-replacers", "cosmetics-3d", "cosmetics-suits",
    "fired-team-wipe", "after-death", "quota", "scrap", "gear", "hud", "late-game", "broad", "library", "other",
]
MOVE = {
    "AudioKnight/StarlancerAIFix": ("monster-fixes", "Fixes how modded enemies pick inside/outside AI."),
    "ButteryStancakes/EnemySoundFixes": ("monster-fixes", "Bug fixes for enemy sounds."),
    "ButteryStancakes/MaskFixes": ("monster-fixes", "Bug fixes for masks and Masked."),
    "TheFluff/FairAI": ("monster-fixes", "Changes existing monsters (a tweak more than a fix)."),
    "TwinDimensionalProductions/CoilHeadStare": ("monster-fixes", "Changes an existing monster (a tweak more than a fix)."),
    "qwbarch/Mirage": ("monster-fixes", "Changes the Masked (voice mimicking), no new monster."),
    "Vulf/GokuBracken": ("model-replacers", ""),
    "OrtonLongGaming/FreddyBracken": ("model-replacers", ""),
    "IntegrityChaos/Diversity": ("broad", "Reworks several monsters plus sounds and other bits."),
    "ShaosilGaming/GeneralImprovements": ("broad", "Many fixes and QoL bits across the game, some of them HUD."),
    "notnotnotswipez/MoreCompany": ("broad", "Bigger lobbies plus its own cosmetics."),
}

path = sys.argv[1]
d = json.load(open(path, encoding="utf-8"))
d["sections"] = SECTIONS
d["v81_cutoff"] = V81_CUTOFF
for m in d["mods"]:
    if m["section"] == "monsters":
        m["section"] = "new-monsters"
    if m["id"] in MOVE:
        m["section"], m["why_here"] = MOVE[m["id"]]
    m["pre_v81"] = m["last_updated"] < V81_CUTOFF
    assert m["section"] in SECTIONS, m["id"]
json.dump(d, open(path, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print(sum(m["pre_v81"] for m in d["mods"]), "pre-v81 of", len(d["mods"]))
