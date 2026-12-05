"""python -I tools/add-patcher-mods.py <Modpack Harmonizer README.md>
Every mod our Modpack Harmonizer supports or fixes gets `patched_by` = the harmonizer and a short `patcher_note` (which
part, what it does for that mod, how it was checked there). The page ticks the harmonizer by default, and recommends it
to anyone who unticked it once they pick a mod it supports. Re-run after each harmonizer release (it reads the README's
current tables), then add-our-mods.py has already refreshed the harmonizer's own row.

Where it looks: the "Mods it makes work on v81" table (up to "Not fixed here"), and the tables inside each part
(<!-- part: x --> ... <!-- /part: x -->). Skipped: the "Mods that can't be used", "Other mods in the tests", "Not fixed" and
"Planned" sub-sections, rows marked "Not supported yet", and our own mods (they're tagged but never added).
Supported mods not on the list yet are added (her ask, 2026-12-01), unless deprecated on Thunderstore, on the `removed`
list, or missing there. Mods already listed are never dropped; a listed mod the harmonizer no longer supports loses its tag.

Each tagged mod also gets `harmonizer_parts` (her ask, 2026-12-04: "say exactly what parts of a mod Modpack Harmonizer
changes"): per part, the problem, which other mods it clashes with, the fix and every method it patches, all read from the
README's part sections and its "Every method it patches" tables by tools/harmonizer_parts.py. The page shows them under the
row's yellow note. New parts written in the README's usual shape are picked up on the next run."""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harmonizer_parts import Readme, anchor
UA = {"User-Agent": "mod-list-script"}
HARMONIZER = "9_7_8/Modpack_Harmonizer"
LINK = re.compile(r"thunderstore\.io/c/lethal-company/p/([^/)\s]+/[^/)\s]+)")
SKIP_SUB = re.compile(r"can't be used|Other mods in the tests|Not fixed|Planned", re.I)
PART = {"firing": "firing and team wipes part", "kills": "kill enemies part", "tweaks": "tweaks part", "suits": "suits part",
        "saving": "saving part", "startup": "startup part", "memesoundboard": "MemeSoundboard part", "mirrordecor": "MirrorDecor part"}
# what each part does for a mod, when its table has no "what" column
DOES = {"tweaks": "one setting for each tweak that several of your mods can do, so it doesn't happen twice",
        "suits": "every player gets the host's suit IDs, so everyone sees the same suits, and the host can order the rack",
        "saving": "stops its error when you quit the game from a lobby",
        "startup": "its splash-screen skip no longer gives up in big modpacks",
        "memesoundboard": "fills in its empty terminal page, which made DawnLib throw an error on every host",
        "mirrordecor": "stops its render texture error (with MoreCompany cosmetics)"}
# where new rows go
SECTION = {"firing": "fired-team-wipe", "kills": "kill-monsters", "tweaks": "broad", "suits": "cosmetics-suits", "quota": "quota",
           "killmoney": "kill-monsters"}
PLACE = {"AlexTheDragonnn/NoQuota": "quota", "ScienceBird/ScienceBird_Tweaks": "broad", "Mom_Llama/Lethal_Company_Enhancer": "broad",
         "WarperSan/ShipInventory": "other", "LethalCompanyModding/ShipInventoryUpdated": "other", "Zigzag/SelfSortingStorage": "other",
         "Snowlance/LethalWashing": "scrap"}

def clean(s):
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    return re.sub(r"\*\*|`", "", s).strip()

def short(s, n=150):
    s = clean(s)
    if len(s) <= n: return s
    if ". " in s[:n]: return s[:n].rsplit(". ", 1)[0].rstrip(".")
    return s[:n].rsplit(" ", 1)[0].rstrip(" ,;:(") + "..."

def tables(block):
    """(sub-heading, header cells, row cells) for every table row, skipping the sub-sections in SKIP_SUB."""
    sub, header, skip = "", None, False
    for line in block.split("\n"):
        if line.startswith("#"):
            sub = line.lstrip("#").strip(); skip = bool(SKIP_SUB.search(sub)); header = None; continue
        if not line.startswith("|"): header = None; continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None: header = cells; continue
        if set(line.replace("|", "").strip()) <= set("-: "): continue
        if not skip: yield sub, header, cells

def col(header, cells, pat):
    for h, c in zip(header, cells):
        if re.search(pat, h, re.I): return c
    return ""

readme = open(sys.argv[1], encoding="utf-8").read()
hz, AUTO = Readme(readme), set()
details = hz.entries()
HEADING = {pid: h for pid, h, _ in hz.parts}
for pid, h in HEADING.items():   # parts added after this script was written: label and "what" from the README itself
    PART.setdefault(pid, f"{h} part")
    if pid not in DOES and hz.whatsin.get(anchor(h)): DOES[pid] = hz.whatsin[anchor(h)]; AUTO.add(pid)
blocks = []
top = readme[readme.index("## Mods it makes work on v81"):]
blocks.append(("v81", top[:top.index("**Not fixed here:**")]))
for part, body in re.findall(r"<!-- part: (\w+) -->(.*?)<!-- /part: \1 -->", readme, re.S):
    blocks.append((part, body))

support = {}   # key -> {part: (what, how)}
for part, block in blocks:
    for sub, header, cells in tables(block):
        if not re.match(r"Mods?\b", header[0]): continue
        if any("not supported yet" in c.lower() for c in cells): continue
        keys = LINK.findall(cells[0])
        if not keys: continue
        how = short(col(header, cells, r"check|tested"), 90)
        what = col(header, cells, r"What Modpack Harmonizer does|What we do|What you can choose|What's in the menu|^Settings$|The fix")
        for key in keys:
            if part == "v81":
                support.setdefault(key, {})["v81"] = (short(what, 120), how)
            else:
                if part == "firing":
                    when = {"When you team wipe": "after a team wipe", "When you're fired": "when you're fired"}.get(sub, "")
                    w = f"{when}, the host can pick this mod's way at the terminal: {short(what, 110)}" if what and sub.startswith("When") \
                        else (short(what, 110) if what else "works with the other firing and team wipe mods")
                elif part == "kills": w = short(what, 140)
                else: w = DOES.get(part) or short(what, 120)
                support.setdefault(key, {}).setdefault(part, (w, how))

# the v81 fixes table and the startup/saving/MemeSoundboard/MirrorDecor parts describe the same fix once
for key, parts in support.items():
    if "v81" in parts:   # a part with nothing to add to the v81 line (its table has no "what" column) isn't repeated
        for p in [p for p, (w, _) in parts.items() if p != "v81" and (not w or p in AUTO)]: del parts[p]
    if "v81" in parts and any(p in parts for p in ("startup", "memesoundboard", "mirrordecor", "saving")):
        p = next(p for p in ("startup", "memesoundboard", "mirrordecor", "saving") if p in parts)
        parts["v81"] = (DOES[p], parts["v81"][1]); del parts[p]

def note(parts):
    bits = []
    for p, (what, how) in parts.items():
        label = "Modpack Harmonizer fixes it on v81" if p == "v81" else f"Modpack Harmonizer's {PART.get(p, p)}"
        bits.append(f"{label}: {what if what.endswith('...') else what.rstrip('.')}" + (f" (checked: {how})" if how else ""))
    return ". ".join(bits) + "."

d = json.load(open("data/mods.json", encoding="utf-8"))
have = {m["id"]: m for m in d["mods"]}
removed = {r["id"] for r in d.get("removed", [])}
added, tagged, skipped = [], [], []
for key, parts in sorted(support.items()):
    n = note(parts)
    if key in have:
        have[key]["patched_by"] = HARMONIZER; have[key]["patcher_note"] = n; tagged.append(key)
        if key in details: have[key]["harmonizer_parts"] = details[key]
        else: have[key].pop("harmonizer_parts", None)
        continue
    if key.startswith("9_7_8/") or key in removed:
        skipped.append((key, "ours" if key.startswith("9_7_8/") else "on the removed list")); continue
    ns, nm = key.split("/")
    try:
        p = json.load(urllib.request.urlopen(urllib.request.Request(f"https://thunderstore.io/api/experimental/package/{ns}/{nm}/", headers=UA), timeout=60))
    except Exception as e:
        skipped.append((key, str(e))); continue
    if p.get("is_deprecated"):
        skipped.append((key, "deprecated")); continue
    v = p["latest"]
    lst = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?q={nm}&page=1", headers=UA), timeout=60))["results"]
    r = next((x for x in lst if x["namespace"] == ns and x["name"] == nm), None)
    upd = (r["last_updated"] if r else v["date_created"])[:10]
    first = next(iter(parts))
    d["mods"].append({"id": key, "namespace": ns, "name": nm, "description": v["description"],
        "downloads": r["download_count"] if r else p.get("total_downloads", 0), "last_updated": upd, "icon": v["icon"],
        "thunderstore_tags": [c["slug"] for c in r["categories"] if c["slug"] not in ("mods", "bepinex")] if r else [],
        "sources": ["harmonizer"], "section": PLACE.get(key, SECTION.get(first, "other")), "why_here": "", "status": "untested",
        "notes": "", "pre_v81": upd < d["v81_cutoff"], "test_flags": [], "patcher_note": n, "patched_by": HARMONIZER,
        **({"harmonizer_parts": details[key]} if key in details else {})})
    added.append(key)
untagged = []
for m in d["mods"]:
    if m.get("patched_by") == HARMONIZER and m["id"] not in support:
        m.pop("patched_by"); m.pop("patcher_note", None); m.pop("harmonizer_parts", None); untagged.append(m["id"])
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("added", added); print("already listed, tagged", len(tagged), tagged); print("skipped", skipped); print("no longer supported, tag removed", untagged)
