"""python -I tools/add-patcher-mods.py <Firing & Team Wipe Patcher README.md>
Her ask (2026-12-01): every mod the Firing & Team Wipe Patcher patches goes on the list unless it's deprecated or
doesn't work on v81 (the patcher's own "Mods that can't be used" table). Each gets `patched_by`, which the page uses to
recommend the patcher when you pick two or more. How the patcher checked each mod is copied into its note."""
import json, re, sys, urllib.request
UA = {"User-Agent": "mod-list-script"}
PATCHER = "9_7_8/Firing_And_Team_Wipe_Patcher"
readme = open(sys.argv[1], encoding="utf-8").read()
cant = readme[readme.index("## Mods that can't be used"):readme.index("## Other mods in the tests")]
blocked = set(re.findall(r"thunderstore\.io/c/lethal-company/p/([^/)]+/[^/)]+)", cant))
body = readme[:readme.index("## Mods that can't be used")]
rows = {}
for line in body.split("\n"):
    if line.startswith("|"):
        for key in re.findall(r"thunderstore\.io/c/lethal-company/p/([^/)]+/[^/)]+)", line):
            cells = [c.strip() for c in line.strip("|").split("|")]
            rows.setdefault(key, cells)
PLACE = {"AlexTheDragonnn/NoQuota": "quota", "ScienceBird/ScienceBird_Tweaks": "broad", "Mom_Llama/Lethal_Company_Enhancer": "broad",
         "WarperSan/ShipInventory": "other", "LethalCompanyModding/ShipInventoryUpdated": "other", "Zigzag/SelfSortingStorage": "other",
         "Snowlance/LethalWashing": "scrap"}
d = json.load(open("data/mods.json", encoding="utf-8"))
have = {m["id"]: m for m in d["mods"]}
added, tagged, skipped = [], [], []
for key, cells in rows.items():
    if key in blocked or key.startswith("9_7_8/"): continue
    how = next((c for c in cells if re.search(r"in game|code|scan|test", c, re.I)), "")
    how = re.sub(r"\*\*|\[|\]\([^)]*\)", "", how)[:120]
    note = "Supported by our Firing & Team Wipe Patcher" + (f" (checked there: {how})." if how else ".")
    if key in have:
        have[key]["patched_by"] = PATCHER
        have[key]["patcher_note"] = note
        tagged.append(key); continue
    ns, nm = key.split("/")
    try:
        p = json.load(urllib.request.urlopen(urllib.request.Request(f"https://thunderstore.io/api/experimental/package/{ns}/{nm}/", headers=UA)))
    except Exception as e:
        skipped.append((key, str(e))); continue
    if p.get("is_deprecated"):
        skipped.append((key, "deprecated")); continue
    v = p["latest"]
    lst = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?q={nm}&page=1", headers=UA)))["results"]
    r = next((x for x in lst if x["namespace"] == ns and x["name"] == nm), None)
    d["mods"].append({"id": key, "namespace": ns, "name": nm, "description": v["description"],
        "downloads": r["download_count"] if r else sum(x.get("downloads", 0) for x in p.get("versions", [])) if "versions" in p else 0,
        "last_updated": (r["last_updated"] if r else v["date_created"])[:10], "icon": v["icon"],
        "thunderstore_tags": [c["slug"] for c in r["categories"] if c["slug"] not in ("mods", "bepinex")] if r else [],
        "sources": ["firing-patcher"], "section": PLACE.get(key, "fired-team-wipe"), "why_here": "", "status": "untested",
        "notes": "", "pre_v81": (r["last_updated"] if r else v["date_created"])[:10] < d["v81_cutoff"], "test_flags": [], "patcher_note": note,
        "patched_by": PATCHER})
    added.append(nm)
for m in d["mods"]:
    if m["id"] == PATCHER: m["pinned"] = True; m["highlight"] = "yellow"
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("added", added); print("already listed, tagged", tagged); print("skipped", skipped)
