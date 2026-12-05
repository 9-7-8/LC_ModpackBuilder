"""python -I tools/intake.py <fetched.json> <source label> <default section> <count> [overrides.json]
Adds packages from a fetch (fetch-top.py / fetch-category.py) to data/mods.json: the first <count> that aren't modpacks.
Mods already listed only get the source label added. New ones start "untested", with pre_v81 set from v81_cutoff.
overrides.json: {"Namespace/Name": ["section", "why_here"]} for mods that don't belong in the default section."""
import json, sys

src, label, default, count = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
over = json.load(open(sys.argv[5], encoding="utf-8")) if len(sys.argv) > 5 else {}
DATA = "data/mods.json"
d = json.load(open(DATA, encoding="utf-8"))
have = {m["id"]: m for m in d["mods"]}
skipped = {x["id"] for x in d.get("skipped_compilations", [])}
added, seen, n = [], [], 0
for r in json.load(open(src, encoding="utf-8")):
    if r["modpack"]:
        continue
    n += 1
    if n > count:
        break
    key = f'{r["namespace"]}/{r["name"]}'
    if key in skipped:   # an author's compilation (her rule: prefer single moons); never re-add it in another section
        continue
    if key in have:
        have[key].setdefault("sources", ["top100"])
        if label not in have[key]["sources"]:
            have[key]["sources"].append(label)
        seen.append(key)
        continue
    section, why = over.get(key, [default, ""])
    assert section in d["sections"], (key, section)
    m = {
        "id": key, "namespace": r["namespace"], "name": r["name"], "description": r["description"],
        "downloads": r["downloads"], "last_updated": r["last_updated"][:10], "icon": r["icon"],
        "thunderstore_tags": [c for c in r["categories"] if c not in ("mods", "bepinex")],
        "sources": [label], "section": section, "why_here": why, "status": "untested", "notes": "",
        "pre_v81": r["last_updated"][:10] < d["v81_cutoff"], "test_flags": [],
    }
    d["mods"].append(m); have[key] = m; added.append(key)
for m in d["mods"]:
    m.setdefault("sources", ["top100"])
json.dump(d, open(DATA, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print(f"added {len(added)}, already listed {len(seen)}: {seen}")
