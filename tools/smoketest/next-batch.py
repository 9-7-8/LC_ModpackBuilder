"""python -I tools/smoketest/next-batch.py <out.txt> [count=25]
Writes the next `count` oldest mods that no test run has covered yet (no `tested`, no test flags), one Namespace-Name
per line, for build_profile.py. Skips mods that need a package in HOLD (at any depth): those wait until that package
has its own verdict."""
import json, sys

HOLD = set()   # packages whose dependents wait for their own verdict (LC_API: broken, 2026-12-02; its dependents are red)
out, count = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 25
d = json.load(open("data/mods.json", encoding="utf-8"))
pk = json.load(open("data/packages.json", encoding="utf-8"))

def closure(k):
    seen, st = set(), [k]
    while st:
        x = st.pop()
        if x in seen: continue
        seen.add(x); st += pk.get(x, {}).get("deps", [])
    return seen

picked, held = [], []
for m in sorted(d["mods"], key=lambda x: x.get("last_updated") or ""):
    if m.get("broken_via") or m["status"] != "untested" or m.get("tested") or m.get("test_flags") or m.get("install_instead"): continue
    key = m["id"].replace("/", "-", 1)
    if key in HOLD or closure(key) & HOLD: held.append(key); continue
    picked.append(key)
    if len(picked) == count: break
open(out, "w", encoding="utf-8").write("\n".join(picked) + "\n")
print(f"{len(picked)} picked ({picked[0]} .. {picked[-1]}); held back for {sorted(HOLD)}: {held}")
