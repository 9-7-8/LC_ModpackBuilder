"""Queue 5dt (her ask, 2026-12-05 night: "We also need something that gives better juice/visual feedback when you damage
enemies"). Her pick, 2026-12-08: Zehs/Hitmarker, with everyone's kill messages ("Add, everyone's kills"). It ran in a copy of
the friends pack (automated, one player, three kills by the player) with no errors of its own; EverythingCanDieAlternative
has built-in support for it and passed each kill to it.
Step 1 (no argument) writes tools/fetched-2026-12-08-hitmarker.json from the site's listing; then tools/intake.py adds the
row; then step 2 ("post") sets section, why_here, status and tested. in-pack is hers to set."""
import json, sys, urllib.request, urllib.parse, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ID = "Zehs/Hitmarker"
WHY = "Hit feedback (her pick 2026-12-08, 5dt): a hitmarker and hit sound on each hit, a damage line, kill messages. EverythingCanDieAlternative supports it."
RUN = "2026-12-08: an automated one-player run (menu, new save, land, three kills by the player, die, orbit) in a copy of the friends pack with Blame Finder and the Core essentials: no errors from it; EverythingCanDieAlternative passed each kill to it."
UA = {"User-Agent": "mod-list-script"}
url = "https://thunderstore.io/api/cyberstorm/listing/lethal-company/?ordering=most-downloaded&q=Hitmarker"
r = next(x for x in json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))["results"]
         if x["namespace"] == "Zehs" and x["name"] == "Hitmarker")
if len(sys.argv) < 2:
    cats = [c["slug"] for c in r["categories"]]
    rows = [{"namespace": "Zehs", "name": "Hitmarker", "description": r["description"], "downloads": r["download_count"],
             "categories": cats, "modpack": False, "deprecated": r["is_deprecated"], "last_updated": r["last_updated"], "icon": r["icon_url"]}]
    json.dump(rows, open(HERE / "fetched-2026-12-08-hitmarker.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote 1")
else:
    path = HERE.parent / "data" / "mods.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    m = next(m for m in d["mods"] if m["id"] == ID)
    m["downloads"] = r["download_count"]
    m["thunderstore_tags"] = [c["slug"] for c in r["categories"] if c["slug"] not in ("mods", "bepinex")]
    m["section"] = "kill-monsters"; m["why_here"] = WHY
    if m.get("status") in (None, "untested", "testing"): m["status"] = "works"
    m["tested"] = {"level": "group", "how": RUN}
    path.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("updated", ID)
