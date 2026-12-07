"""python -I tools/update-2026-12-06-d15-latejoin.py   (Claude, 2026-12-06, friends pack update D15, late join)
Late-join mods tried with the full friends pack in an automated two-copy LAN run where the second player joins after the ship
has landed (lan.py --mb-late-join):
- LTGVE/VeryLateCompany 0.1.9 (most downloads among mid-round join mods): the joiner got in but stayed in orbit on its own side
  (inShipPhase true, ship not landed, interior never finished), so it never played the round and was left behind at take-off.
  Also turns Harmony's debug log on for everyone (a 5 MB HarmonyLog.txt in the game folder at every start). Marked broken.
- Tweenz/LateLanding 1.0.5: passed (joined while landed, interior rebuilt from the host's seed, same scrap, monsters and doors,
  died and spectated, took off with the host, alive in orbit). Added to the list (it wasn't on it); status stays untested
  (only she moves a mod past untested); the run is in test_flags.
Then run add-our-mods.py, add-patcher-mods.py and derive.py as usual."""
import json
p = "data/mods.json"; raw = open(p, encoding="utf-8").read(); d = json.loads(raw)
have = {m["id"]: m for m in d["mods"]}
m = have["LTGVE/VeryLateCompany"]
m["status"] = "broken"; m["broken_v81"] = True
m["test_flags"] = ["Friends pack late-join run 2026-12-06 (D15, two copies on LAN, full pack): the player who joined while the ship was "
                   "landed got in, but on their side the ship never landed (still in orbit, interior generated twice and never finished), so "
                   "they never played the round and were left behind when the ship took off. It also turns Harmony's debug log on for "
                   "everyone: a 5 MB HarmonyLog.txt in the game folder at every start. Use Tweenz/LateLanding instead."]
m["tested"] = {"level": "group", "how": "2026-12-06: in the full friends pack (276 mods), two players on LAN, automated late join"}
assert "Tweenz/LateLanding" not in have
src = next(x for x in d["mods"] if x["section"] == "other")
d["mods"].append({
    "id": "Tweenz/LateLanding", "namespace": "Tweenz", "name": "LateLanding",
    "description": "Join a lobby any time, even while the ship is landed on a moon. Late joiners land with the crew and players already in the round are left untouched.",
    "downloads": 4463, "last_updated": "2026-11-02",
    "icon": "https://ccdn.thunderstore.io/live/repository/icons/Tweenz-LateLanding-1.0.5.png",
    "thunderstore_tags": ["performance", "tweaks-and-quality-of-life", "ai-generated"],
    "sources": ["friends-pack-d15"], "section": "other",
    "why_here": "Late join: friends can join while the ship is landed and play the round.",
    "status": "untested", "notes": "", "pre_v81": False,
    "kind": ["tweak"], "vibe": ["immersive"], "tags": ["tweak", "immersive"],
    "test_flags": ["Friends pack late-join run 2026-12-06 (D15, two copies on LAN, full pack, Blame Finder): joined while landed, the "
                   "interior was rebuilt from the host's seed (same 15 scrap worth 618, 3 monsters, 13 doors), died and spectated, took off "
                   "with the host, alive in orbit. Small: the joiner's quota screen shows one day less until take-off."],
    "tested": {"level": "group", "how": "2026-12-06: in the full friends pack (276 mods), two players on LAN, automated late join"},
})
open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
print("VeryLateCompany flagged broken; LateLanding added")
