"""One-off, 2026-12-02 (her yes: "Swap + mark works"): deprecated packages with live replacements are swapped,
and the 8 that passed solo v81 tests are marked works. See reviews/2026-12-02-deprecated-forks.md.
Writes tools/_swap-fetch.json and tools/_swap-over.json for intake.py."""
import json, os
SWAP = {  # old -> new (same job, live)
    "theunknowncod3r/Scopophobia": "AuroraBytes/Scopophobia",
    "Woecust/Immersive_Visor": "SleepyMiles/ImmersiveVisorFork",
    "thej01/FearOverhauled": "HQ_Team/FearOverhauledFORK",
    "Nexor/GrabToSell": "Six_The_Dollar/GrabToSell_Without_NoSellLimit_Dependency",
}
DROP = {  # nothing listed needs them any more
    "mattymatty/Matty_Fixes_Experimental": "Merged back into mattymatty/Matty_Fixes (same author), which is listed.",
    "ViViKo/NoSellLimit": "Deprecated; only GrabToSell needed it, and that's swapped for the version without it.",
}
WORKS = ["Ozone/Runtime_Netcode_Patcher", "sfDesat/ViewExtension", "WhiteSpike/Moon_Day_Speed_Multiplier_Patcher",
         "Hamunii/JetpackWarning", "Terraformer9x/JesterDoorSlam", "BMX/LobbyCompatibility", "fiufki/Orbits",
         "Fusition/BetterSpectate"]
ts = {f"{p['owner']}/{p['name']}": p for p in json.load(open(os.path.join(os.environ["TEMP"], "ts.json"), encoding="utf-8"))}
d = json.load(open("data/mods.json", encoding="utf-8"))
by = {m["id"]: m for m in d["mods"]}
rows, over = [], {}
for old, new in SWAP.items():
    p = ts[new]; v = p["versions"][0]
    rows.append({"namespace": p["owner"], "name": p["name"], "description": v["description"],
                 "downloads": sum(x["downloads"] for x in p["versions"]), "last_updated": p["date_updated"],
                 "icon": v["icon"], "categories": [c.lower().replace(" ", "-") for c in p["categories"]],
                 "modpack": False})
    over[new] = [by[old]["section"], ""]
json.dump(rows, open("tools/_swap-fetch.json", "w", encoding="utf-8"), indent=1)
json.dump(over, open("tools/_swap-over.json", "w", encoding="utf-8"), indent=1)
gone = {**{o: f"Deprecated; replaced on the list by {n}, which is live and does the same job." for o, n in SWAP.items()}, **DROP}
d["mods"] = [m for m in d["mods"] if m["id"] not in gone]
have = {r["id"] for r in d["removed"]}
for k, why in gone.items():
    if k not in have: d["removed"].append({"id": k, "why": why})
for m in d["mods"]:
    if m["id"] in WORKS:
        m["status"] = "works"
        m["notes"] = (m.get("notes") or "") + ("" if "2026-12-02" in (m.get("notes") or "") else
                     " Deprecated, but works on v81: solo test 2026-12-02, 6/6 steps, 0 errors.").strip()
        m["notes"] = m["notes"].strip()
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("ok", len(gone), "gone")
