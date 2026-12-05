"""python -I tools/update-2026-12-05-misfiled.py   (one-off, 2026-12-05)
Her words (2026-12-05): "[DistinctMoonVariety] ended up in scrap when it should be under moons"; "[SkelaahsWildMoons]
also ended up under scrap when it should be a moon"; "mobdrops should be under mod killing instead of scrap".
The two moon packs came in with the 2026-12-01 items intake (Thunderstore tags them "items" too, and intake.py's default
was scrap); intake.py now skips anything in skipped_compilations, and these rows now live in moons."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
MOVE = {
    "DistinctBlaze/DistinctMoonVariety": ("moons", "Adds 4 new moons (was misfiled in Scrap; her call, 2026-12-05)."),
    "TheWildSkelaah/SkelaahsWildMoons": ("moons", "Adds 12 moons (was misfiled in Scrap; her call, 2026-12-05)."),
    "MamboDancer/MobDrops": ("kill-monsters", "Killed monsters drop scrap (her call, 2026-12-05)."),
}
for m in d["mods"]:
    if m["id"] in MOVE:
        m["section"], m["why_here"] = MOVE[m["id"]]
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
