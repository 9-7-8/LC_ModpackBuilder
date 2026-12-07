"""python -I tools/update-2026-12-06-d12.py   (Claude, 2026-12-06, friends pack update D12)
score/MiscFixes 1.6.2 is a Risk of Rain 2 mod listed by mistake in Lethal Company's community: BepInEx refuses to load it
("missing dependencies: ___riskofthunder.RoR2BepInExPack") in our full-pack smoke run, so it does nothing in Lethal Company.
Marks it broken (our run) with that reason. Then run add-our-mods.py, add-patcher-mods.py and derive.py as usual."""
import json
p = "data/mods.json"; raw = open(p, encoding="utf-8").read(); d = json.loads(raw)
m = next(x for x in d["mods"] if x["id"] == "score/MiscFixes")
m["status"] = "broken"; m["broken_v81"] = True
m["test_flags"] = ["Friends pack smoke run 2026-12-06 (D12): BepInEx won't load it: \"missing dependencies: ___riskofthunder.RoR2BepInExPack\". It is a Risk of Rain 2 mod (its code needs Risk of Rain 2's BepInEx pack), so it does nothing in Lethal Company. Leave it out."]
m["tested"] = {"level": "group", "how": "2026-12-06: in the full friends pack (277 mods), one player, automated"}
open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
print("score/MiscFixes flagged")
