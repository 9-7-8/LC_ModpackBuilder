"""python -I tools/update-2026-12-05-boiled.py   (one-off, 2026-12-05)
Her words: "check The Boiled Ambience, it's likely a sound and not a weather". Checked: it only swaps sounds (the eclipse
ambience and the Ghost Girl's cry/"hey" lines for The Boiled One from Doctor Nowhere's analog horror), so it moves from
weather to sounds; it is a pop-culture reference (vibes.py POP)."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
for m in d["mods"]:
    if m["id"] == "RoidVoid335/The_Boiled_Ambience":
        m["section"] = "sounds"
        m["why_here"] = "Sound swap only: the eclipse ambience and the Ghost Girl's cry, as The Boiled One (Doctor Nowhere)."
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
