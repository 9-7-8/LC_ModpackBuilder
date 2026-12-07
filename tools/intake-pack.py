"""python -I tools/intake-pack.py <Namespace/Name> [version] <source label>
Adds every mod a Thunderstore modpack requires (its dependencies) that isn't listed yet, skipping modpacks, compilations
and mods already removed. Each is placed by its Thunderstore categories (first match in ORDER), then her franchise rules
(SCP, mascot horror, Minecraft) override. Prints what it added so the placements can be reviewed."""
import json, re, sys, time, urllib.request, urllib.parse
UA = {"User-Agent": "mod-list-script"}
pack = sys.argv[1]; ver = sys.argv[2] if len(sys.argv) > 3 else None; label = sys.argv[-1]
ORDER = [("modpacks", None), ("libraries", "library"), ("moons", "moons"), ("interiors", "interiors"), ("suits", "cosmetics-suits"),
         ("emotes", "emotes"), ("asset-replacements", "model-replacers"), ("monsters", "new-monsters"), ("weather", "moon-fixes"),
         ("boombox", "boombox"), ("audio", "sounds"), ("cosmetics", "cosmetics-3d"), ("posters", "cosmetics-3d"), ("furniture", "cosmetics-3d"),
         ("vehicles", "gear"), ("equipment", "gear"), ("items", "scrap"), ("hazards", "interior-fixes"), ("performance", "performance"),
         ("bug-fixes", "other"), ("tweaks-and-quality-of-life", "other"), ("tools", "library"), ("misc", "other")]
SCP = re.compile(r"\bscp|secret ?lab", re.I)
MASCOT = re.compile(r"fnaf|freddy|fazbear|five nights|animatronic|springtrap|poppy playtime|huggy|bendy|banban|catnap", re.I)
MINE = re.compile(r"minecraft|herobrine|creeper", re.I)
def get(u):
    for a in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except Exception as e:
            err = e; time.sleep(3 + a * 5)
    raise err
if pack.endswith(".r2z"):   # a mod manager profile export (2026-12-02): its enabled mods
    import zipfile
    y = zipfile.ZipFile(pack).read("export.r2x").decode("utf-8")
    deps = [m[0] + "-0.0.0" for m in re.findall(r"^\s*- name: (\S+)\n(?:.*\n){4}?\s*enabled: (true)", y, re.M)]
else:
    ns, nm = pack.split("/")
    p = get(f"https://thunderstore.io/api/experimental/package/{ns}/{nm}/" + (f"{ver}/" if ver else ""))
    deps = (p if ver else p["latest"])["dependencies"]
d = json.load(open("data/mods.json", encoding="utf-8"))
have = {m["id"] for m in d["mods"]}
gone = {x["id"] for x in d.get("removed", [])} | {x["id"] for x in d.get("skipped_compilations", [])}
added, skipped = [], []
for dep in deps:
    key = "/".join(dep.rsplit("-", 1)[0].split("-", 1))
    if key in have or key in gone or key.startswith("BepInEx/"): continue
    dns, dnm = key.split("/")
    res = get(f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?q={urllib.parse.quote(dnm)}&page=1")["results"]
    r = next((x for x in res if x["namespace"] == dns and x["name"] == dnm), None)
    time.sleep(0.3)
    if r is None:   # deprecated or hidden from the listing: take what the package API has
        pp = get(f"https://thunderstore.io/api/experimental/package/{dns}/{dnm}/")
        r = {"description": pp["latest"]["description"], "download_count": 0, "last_updated": pp["date_updated"], "icon_url": pp["latest"]["icon"],
             "categories": [], "is_deprecated": pp.get("is_deprecated", False)}
    cats = [c["slug"] for c in r["categories"]]
    section = next((s for c, s in ORDER if c in cats), "other")
    if section is None: skipped.append((key, "modpack")); continue
    text = dnm + " " + r["description"]
    if SCP.search(text): section = "scp"
    elif MASCOT.search(text): section = "mascot-horror"
    elif MINE.search(text): section = "minecraft"
    d["mods"].append({"id": key, "namespace": dns, "name": dnm, "description": r["description"], "downloads": r["download_count"],
        "last_updated": r["last_updated"][:10], "icon": r["icon_url"], "thunderstore_tags": [c for c in cats if c not in ("mods", "bepinex")],
        "sources": [label], "section": section, "why_here": "", "status": "untested", "notes": "",
        "pre_v81": r["last_updated"][:10] < d["v81_cutoff"], "test_flags": [], **({"deprecated": True} if r.get("is_deprecated") else {})})
    have.add(key); added.append((section, key, r["download_count"], r["last_updated"][:7], r["description"][:70]))
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print(f"{pack}: {len(deps)} required, {len(added)} added, skipped {skipped}")
for a in sorted(added): print("  ", a[0].ljust(15), a[1], a[2], a[3], "|", a[4])
