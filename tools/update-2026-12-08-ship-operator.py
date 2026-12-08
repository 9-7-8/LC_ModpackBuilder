"""Queue 5ee (her ask, 2026-12-05: "there should also be more useful stuff on the map for ship guy to help navigate people out.
Can you see if there's mods that improve ship guy/the map in the terminal?"). Her picks, 2026-12-08: NoLostSignal and
Monitor Label Continued; then, after "Look for one's which also improve the terminal, like swapping who you're watching with
arrow keys": FastSwitchPlayerViewInRadar, CrewMonitors and CrackedTerminal. All five ran together in a copy of the friends pack
(automated, one player) with no errors of their own.
Adds the five as rows in ship-tweaks (status "works" from that run; in-pack is hers to set), and writes a test flag on the two
tried and left out (darmuhsTerminalStuff, GeneralImprovements), which broke a patch of a mod already in the pack.
Step 1 writes tools/fetched-2026-12-08-ship-operator.json from Thunderstore's API; then tools/intake.py adds the rows; then
step 2 (this script with "post") sets section, why_here, status and flags."""
import json, sys, urllib.request, pathlib
HERE = pathlib.Path(__file__).resolve().parent
PICKS = {
    "Tomatobird/NoLostSignal": "Ship operator (her pick 2026-12-08, 5ee): the radar keeps showing players in the Mineshaft caves instead of \"No signal\".",
    "Legoman/Monitor_Label_Continued": "Ship operator (her pick 2026-12-08, 5ee): names on the radar icons (players, radar boosters, enemies, scrap).",
    "kRYstall9/FastSwitchPlayerViewInRadar": "Ship operator (her pick 2026-12-08, 5ee): left/right arrows at the terminal switch who the radar follows.",
    "MrGlim/CrewMonitors": "Ship operator (her pick 2026-12-08, 5ee): four OpenBodyCams panels on the ship wall; click one to make the big radar follow that player.",
    "Tweenz/CrackedTerminal": "Ship operator (her pick 2026-12-08, 5ee): a clickable terminal (moons, store cart, bestiary, radar with player switching).",
}
RUN = "2026-12-08: an automated one-player run (menu, new save, land, die, orbit) in a copy of the friends pack with all five ship-operator picks, Blame Finder and the Core essentials: no errors from these mods."
LEFT_OUT = {
    "darmuh/darmuhsTerminalStuff": "2026-12-08, in a copy of the friends pack: Buttery Fixes' order-capacity patch fails with it installed (12x \"Order capacity transpiler failed\").",
    "ShaosilGaming/GeneralImprovements": "2026-12-08, in a copy of the friends pack: DawnLib's patch of PlayerControllerB.DestroyItemInSlot fails with it installed (\"Couldn't match ... IL\"; GeneralImprovements patches that method too).",
}
UA = {"User-Agent": "mod-list-script"}

if len(sys.argv) < 2:
    rows = []
    for key in PICKS:
        ns, nm = key.split("/")
        p = json.load(urllib.request.urlopen(urllib.request.Request(f"https://thunderstore.io/api/experimental/package/{ns}/{nm}/", headers=UA), timeout=30))
        cats = [c for cl in p.get("community_listings", []) for c in cl.get("categories", [])]
        rows.append({"namespace": ns, "name": nm, "description": p["latest"]["description"], "downloads": p.get("total_downloads", 0),
                     "categories": cats, "modpack": False, "deprecated": p["is_deprecated"], "last_updated": p["date_updated"],
                     "icon": p["latest"]["icon"]})
    json.dump(rows, open(HERE / "fetched-2026-12-08-ship-operator.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote", len(rows))
else:
    path = HERE.parent / "data" / "mods.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    n = 0
    import urllib.parse
    def listing(ns, nm):   # the site's listing has download counts and category slugs (the package API has neither)
        url = f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?ordering=most-downloaded&q={urllib.parse.quote(nm)}"
        for r in json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))["results"]:
            if r["namespace"] == ns and r["name"] == nm: return r
    for m in d["mods"]:
        if m["id"] in PICKS:
            r = listing(m["namespace"], m["name"])
            if r:
                m["downloads"] = r["download_count"]
                m["thunderstore_tags"] = [c["slug"] for c in r["categories"] if c["slug"] not in ("mods", "bepinex")]
            m["section"] = "ship-tweaks"; m["why_here"] = PICKS[m["id"]]
            if m.get("status") in (None, "untested", "testing"): m["status"] = "works"
            m["tested"] = {"level": "group", "how": RUN}; n += 1
        if m["id"] in LEFT_OUT:
            fl = m.setdefault("test_flags", []) or []
            if LEFT_OUT[m["id"]] not in fl: fl.append(LEFT_OUT[m["id"]])
            m["test_flags"] = fl; n += 1
    assert n == 7, n
    path.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("updated", n)
