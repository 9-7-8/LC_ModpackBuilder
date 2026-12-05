"""python -I tools/derive.py
Recomputes the fields in data/mods.json that come from other data. Run it after any fetch or test.
- tags: "pre-v81" (pre_v81), "lll" (LethalLevelLoader anywhere in its dependencies, from data/packages.json),
  "errors" (has game-breaking test_flags; old flags move to test_flags_old, see tools/old_flags.py; harmless ones in tools/minor_flags.py get no tag), "superseded" (superseded_by, from tools/supersede.py), "leave-out" (notes start with "Leave it out"). New tags also need an entry in TAGS in index.html.
- broken_via: listed mods it depends on (at any depth) that are broken_v81; the page turns those rows red too.
- game_names: in-game moon names from data/moon-names.json (moons only)."""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_flags import is_old   # old, no longer relevant error flags (her ask, 2026-12-05)
from minor_flags import is_minor
from paid_service import PAID
from not_together import pairs as nt_pairs   # can't share a pack (her call, 2026-12-05)
NT = nt_pairs()   # harmless error flags: no ERRORS tag (her rule, 2026-12-05)
NEW_SINCE = (datetime.date.today() - datetime.timedelta(days=365)).isoformat()

d = json.load(open("data/mods.json", encoding="utf-8"))
pk = json.load(open("data/packages.json", encoding="utf-8")) if os.path.exists("data/packages.json") else {}
names = json.load(open("data/moon-names.json", encoding="utf-8")) if os.path.exists("data/moon-names.json") else {}

def closure(key):
    seen, stack = set(), [key]
    while stack:
        k = stack.pop()
        if k in seen: continue
        seen.add(k); stack += pk.get(k, {}).get("deps", [])
    return seen

broken = {m["id"].replace("/", "-", 1): m["id"] for m in d["mods"] if m.get("broken_v81") and not m.get("install_instead")}
for m in d["mods"]:
    key = m["id"].replace("/", "-", 1)
    via = sorted(broken[k] for k in closure(key) - {key} if k in broken)
    if via: m["broken_via"] = via
    else: m.pop("broken_via", None)
    flags = list(dict.fromkeys(m.get("test_flags", []) + m.get("test_flags_old", [])))   # test-levels.py re-adds flags each run: no duplicates
    cur = [f for f in flags if not is_old(m, f)]
    old = [f for f in flags if is_old(m, f)]
    if cur: m["test_flags"] = cur
    else: m.pop("test_flags", None)
    if old: m["test_flags_old"] = old
    else: m.pop("test_flags_old", None)
    tags = list(m.get("kind", []))   # CONTENT / TWEAK always first (her rule, 2026-12-01)
    tags += m.get("vibe", [])   # then IMMERSIVE / MEME (+ POP CULTURE), only on mods players see
    # her rule (2026-12-01): popular = 10k+ downloads; new = first published in the last 12 months
    if m.get("downloads", 0) >= 10000: tags.append("popular")
    if pk.get(key, {}).get("created", "") >= NEW_SINCE: tags.append("new")
    if m.get("deprecated") or pk.get(key, {}).get("deprecated"): tags.append("deprecated")
    if m.get("superseded_by"): tags.append("superseded")   # her supersede rule; set by tools/supersede.py
    if m.get("ours_mod"): tags.append("mine")
    if m.get("broken_v81") or m.get("broken_via"): tags.append("broken")
    if m.get("test_flags") and not m.get("broken_v81") and not is_minor(m): tags.append("errors")
    if m.get("needs_patch"): tags.append("needs-patch")
    if m.get("update_candidate"): tags.append("ours")
    dv = sorted(k for k in closure(key) - {key} if pk.get(k, {}).get("deprecated"))
    if dv: tags.append("needs-deprecated"); m["deprecated_via"] = dv
    else: m.pop("deprecated_via", None)
    if str(m.get("notes", "")).startswith("Leave it out"): tags.append("leave-out")   # hidden by default (her ask, 2026-12-05)
    if m["id"] in PAID: tags.append("paid-api"); m["paid_why"] = PAID[m["id"]]   # hidden by default (her rule, 2026-12-05)
    else: m.pop("paid_why", None)
    if m["id"] in NT: m["not_together"], m["not_together_why"] = NT[m["id"]]
    else: m.pop("not_together", None); m.pop("not_together_why", None)
    if m.get("pre_v81"): tags.append("pre-v81")
    if key != "IAmBatby-LethalLevelLoader" and "IAmBatby-LethalLevelLoader" in closure(key): tags.append("lll")
    m["tags"] = tags
    if m["section"] == "moons" and names.get(m["id"]): m["game_names"] = names[m["id"]]
    else: m.pop("game_names", None)
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
for m in d["mods"]:   # deprecated / superseded packages: which listed mods still need them
    if "deprecated" in m["tags"] or "superseded" in m["tags"]:
        k = m["id"].replace("/", "-", 1)
        m["needed_by"] = [x["id"] for x in d["mods"] if k in pk.get(x["id"].replace("/", "-", 1), {}).get("deps", [])]
    else:
        m.pop("needed_by", None)
moons = [m for m in d["mods"] if m["section"] == "moons"]
neither = [m["id"] for m in d["mods"] if "popular" not in m["tags"] and "new" not in m["tags"]]
d["neither_popular_nor_new"] = neither
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("popular:", sum("popular" in m["tags"] for m in d["mods"]), "| new:", sum("new" in m["tags"] for m in d["mods"]), "| neither:", len(neither))
print("hidden by default (deprecated or superseded):", sum("deprecated" in m["tags"] or "superseded" in m["tags"] for m in d["mods"]),
      "| superseded:", sum("superseded" in m["tags"] for m in d["mods"]))
print("lll:", sum("lll" in m["tags"] for m in d["mods"]), "| moons with names:", sum(bool(m.get("game_names")) for m in moons), "of", len(moons))
