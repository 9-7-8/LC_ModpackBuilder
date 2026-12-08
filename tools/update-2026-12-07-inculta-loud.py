"""python -I tools/update-2026-12-07-inculta-loud.py   (one-off, 2026-12-07; QUEUE 5el)
Her words (2026-12-05 night, live play): "did a mod add scarier noises when you see deaths and such? cause those are SUPER loud",
then on the finding: "Remove it next update". The row's notes say so (status left as it is: only she sets statuses).
Measured: friends-pack/loudness-2026-12-05.md. Then run derive.py."""
import json
D = "data/mods.json"
ID = "Inculta/SCP087B_Death_Music_Replacement"
NOTE = ('Too loud (her words, 2026-12-05: "those are SUPER loud"; out of her pack). Swaps the game\'s three fear stings '
        '(what plays when you see a death or a monster up close) for one 7.8 s clip mastered to the maximum '
        '(peak 0 dBFS, about 27-30 dB louder than the stings it replaces). No volume setting.')
d = json.load(open(D, encoding="utf-8"))
rows = [m for m in d["mods"] if m["id"] == ID]
assert len(rows) == 1, rows
rows[0]["notes"] = NOTE
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("noted", ID)
