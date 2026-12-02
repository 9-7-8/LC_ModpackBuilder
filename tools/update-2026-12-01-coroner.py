"""One-off, 2026-12-01: a Coroner section (her ask) with Coroner and the add-ons that make sense in a pack.
Left out: translations (KR, KOR, Russian, Spanish, the Korean custom, the Russian Mimics fix), personal "for my friends"
message edits, and modpack-specific customisation packs."""
import json, urllib.request
UA = {"User-Agent": "mod-list-script"}
KEEP = {
    "EliteMasterEric/Coroner": "",
    "EliteMasterEric/CoronerMimics": "Coroner + Mimics.",
    "Turkeysteaks/CoronerIntegrations": "Coroner + many monster mods (list in its README).",
    "Turkeysteaks/CoronerScopophobia": "Coroner + Scopophobia (Shy Guy).",
    "Turkeysteaks/CoronerTheCabinet": "Coroner + The Cabinet.",
    "Turkeysteaks/CoronerSirenHead": "Coroner + Siren Head.",
    "Turkeysteaks/CoronerBiodiversity": "Coroner + Biodiversity.",
    "ZTM/KilledByAFake": "The report names who the Masked was copying.",
    "V0id/CoronerFix": "Stops Coroner's log spam.",
    "Absolute_Lambda/Lambda_ExtraCoronerMessages": "More death messages.",
    "WompProductions/CoronerCustomMessages": "Edit the death messages in the config.",
    "HT/honeysedit": "An edited, rebuilt Coroner (an alternative to the original).",
    "iyeq/IyeQs_Coroner_Edit": "An edited Coroner with messages for modded monsters (an alternative to the original).",
}
d = json.load(open("data/mods.json", encoding="utf-8"))
s = d["sections"]
if "coroner" not in s: s.insert(s.index("after-death") + 1, "coroner")
have = {m["id"]: m for m in d["mods"]}
rows, page = {}, 1
while page < 5:
    u = f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?ordering=most-downloaded&q=coroner&page={page}"
    data = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA)))
    for r in data["results"]: rows[f'{r["namespace"]}/{r["name"]}'] = r
    if not data["next"]: break
    page += 1
added = []
for key, why in KEEP.items():
    r = rows[key]
    if key in have:
        have[key]["section"] = "coroner"; have[key]["why_here"] = why; continue
    d["mods"].append({"id": key, "namespace": r["namespace"], "name": r["name"], "description": r["description"],
        "downloads": r["download_count"], "last_updated": r["last_updated"][:10], "icon": r["icon_url"],
        "thunderstore_tags": [c["slug"] for c in r["categories"] if c["slug"] not in ("mods", "bepinex")],
        "sources": ["coroner-search"], "section": "coroner", "why_here": why, "status": "untested", "notes": "",
        "pre_v81": r["last_updated"][:10] < d["v81_cutoff"], "test_flags": []})
    added.append(r["name"])
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("added", added)
