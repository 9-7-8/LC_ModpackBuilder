"""Queue 5eg (her ask, 2026-12-05 night: "we need a better way to store all of the scrap on the ship, is there any kind of mod
that exists that lets you deposit scrap?"). Searched and tested 2026-12-08 in copies of the friends pack (automated, one
player, Blame Finder + Core essentials). Her answer, 2026-12-08: no bank and no sorting mod for the pack (in-pack/rejected
stay hers to set; nothing is set here).
Sets status "works" + tested on the three that ran clean, and a test flag on Scrap_Magic, whose dependency failed a hook."""
import json, pathlib
path = pathlib.Path(__file__).resolve().parent.parent / "data" / "mods.json"
RUN_A = "2026-12-08: an automated one-player run (menu, new save, land, die, orbit) in a copy of the friends pack with ScrapBank + ShipSort, Blame Finder and the Core essentials: no errors from these mods. Commands not exercised."
RUN_C = "2026-12-08: an automated one-player run (menu, new save, land, die, orbit) in a copy of the friends pack with SimpleHQ, Blame Finder and the Core essentials: no errors from it. Commands not exercised."
WORKS = {"GyeongJi/ScrapBank": RUN_A, "baer1/ShipSort": RUN_A, "Chonkzilla/SimpleHQ": RUN_C}
FLAG = {"KyleTheScientist/Scrap_Magic": "2026-12-08, in a copy of the friends pack: its dependency SmartItemSaving 1.2.4 fails an IL hook on v81 (\"Failed IL hook for GameNetworkManager.SaveItemsInShip @ Get item position\"); the run also had 52 HDRP decal errors (no mod in the stack) that a run without it didn't."}
d = json.loads(path.read_text(encoding="utf-8"))
n = 0
for m in d["mods"]:
    if m["id"] in WORKS:
        if m.get("status") in (None, "untested", "testing"): m["status"] = "works"
        m["tested"] = {"level": "group", "how": WORKS[m["id"]]}; n += 1
    if m["id"] in FLAG:
        fl = m.get("test_flags") or []
        if FLAG[m["id"]] not in fl: fl.append(FLAG[m["id"]])
        m["test_flags"] = fl; n += 1
assert n == 4, n
path.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("updated", n)
