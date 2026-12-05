"""python -I tools/update-2026-12-05-ship-tweaks.py <MonitorDoorButtons search.json>   (one-off, 2026-12-05)
Her answers (2026-12-05): Malfunctions goes in a new "Ship tweaks" section with the other ship-system mods (asked:
"a Ship tweaks section?", her pick); and for the moon packs: "Keep, prefer singles, create a new "compilations"
category under moons" (moon-themes.py puts every listed compilation in moons > compilations; each gets a line naming
the singles listed). Writes intake-ship-tweaks.json (+ -over.json) next to the search file for intake.py."""
import json, os, sys
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
if "ship-tweaks" not in d["sections"]:
    d["sections"].insert(d["sections"].index("ship-looks") + 1, "ship-tweaks")
MOVE = {   # Claude's picks: mods that change how the ship's own systems work
    "zealsprince/Malfunctions": "Random ship breakdowns: routing, teleporter, comms, door, lever, power.",
    "LethalCompanyModding/ShipInventoryUpdated": "A storage inventory in the ship.",
    "Zaggy1024/OpenBodyCams": "Body cams on the ship's monitor.",
    "Zaggy1024/TwoRadarMaps": "A second radar map on the terminal.",
    "AtomicStudio/Moved_Magnet_Switch": "Moves the ship's magnet switch to the front.",
    "MrHydralisk/MajorityVote": "Votes needed for the ship to leave early.",
    "MelanieMelicious/Save_Before_Landing_MelanieMelicious": "Autosaves when the ship's lever is pulled.",
    "kerotein/TeleporterItems": "The inverse teleporter keeps your items.",
}
for m in d["mods"]:
    if m["id"] in MOVE:
        m["section"] = "ship-tweaks"; m["why_here"] = MOVE[m["id"]]
# compilations in moons: a line pointing at the singles of the same author on the list
comp = {x["id"] for x in d.get("skipped_compilations", [])}
for m in d["mods"]:
    if m["id"] in comp and m["section"] == "moons":
        singles = sorted((x.get("game_names") or [x["name"].replace("_", " ")])[0] for x in d["mods"]
                         if x["section"] == "moons" and x["namespace"] == m["namespace"] and x["id"] not in comp)
        m["why_here"] = ("A compilation; single moons are preferred (her rule)." +
                         (f" Listed singly by the same author: {', '.join(singles)}." if singles else " None of its moons is listed singly yet."))
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
rows = {f'{r["namespace"]}/{r["name"]}': r for r in json.load(open(sys.argv[1], encoding="utf-8"))}
out = os.path.dirname(sys.argv[1])
json.dump([rows["CTNOriginals/MonitorDoorButtons"]], open(os.path.join(out, "intake-ship-tweaks.json"), "w", encoding="utf-8"), indent=1)
json.dump({"CTNOriginals/MonitorDoorButtons": ["ship-tweaks", "Door buttons on the ship's main monitor."]},
          open(os.path.join(out, "intake-ship-tweaks-over.json"), "w", encoding="utf-8"), indent=1)
