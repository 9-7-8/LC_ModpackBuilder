"""One-off, 2026-12-02: new "Game modes" section (her ask: Infected Company and similar mods).
Writes tools/_gm-fetch.json for intake.py, then edits sections, index.html, kinds.py and `removed`."""
import json, os
PICK = ["InfectedCompany/InfectedCompany", "Gogozooom/Hide_And_Seek", "Tormad/EvilPlayer_Imposter",
        "Azx/LethalTraitor", "zeeblo/LethalMystery", "Jackexe/Lethal_Prop_Hunt",
        "Kesomannen/CompetitiveCompany", "MillieTheSilly/SuperEclipse"]
SUPERSEDED = {  # supersede rule: newer AND more downloaded, same job
    "Tibnan/Lethal_Company_Hide_n_Seek": "Gogozooom/Hide_And_Seek",
    "OpJosMods/HideNSeek": "Gogozooom/Hide_And_Seek",
    "JaredIsCoding/FishInABarrel": "Gogozooom/Hide_And_Seek",
    "Vincenzo/ImpostorCompany": "Azx/LethalTraitor",
    "Sporekid/ImpostorMod": "Azx/LethalTraitor",
    "TinyTaurenTeam/TinyTaurenMurder": "Azx/LethalTraitor",
}
ts = {f"{p['owner']}/{p['name']}": p for p in json.load(open(os.path.join(os.environ["TEMP"], "ts.json"), encoding="utf-8"))}
rows = []
for k in PICK:
    p = ts[k]; v = p["versions"][0]
    rows.append({"namespace": p["owner"], "name": p["name"], "description": v["description"],
                 "downloads": sum(x["downloads"] for x in p["versions"]), "last_updated": p["date_updated"],
                 "icon": v["icon"], "categories": [c.lower().replace(" ", "-") for c in p["categories"]],
                 "modpack": "Modpacks" in p["categories"]})
json.dump(rows, open("tools/_gm-fetch.json", "w", encoding="utf-8"), indent=1)

d = json.load(open("data/mods.json", encoding="utf-8"))
if "game-modes" not in d["sections"]:
    d["sections"].insert(d["sections"].index("fired-team-wipe"), "game-modes")
for m in d["mods"]:
    if m["id"] == "InfectedCompany/InfectedCompany":
        m["section"] = "game-modes"; m["why_here"] = ""
have = {r["id"] for r in d["removed"]}
for k, by in SUPERSEDED.items():
    if k not in have:
        d["removed"].append({"id": k, "why": f"Superseded by {by}: newer, more downloads, same game mode."})
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)

def edit(path, a, b):
    t = open(path, encoding="utf-8").read()
    if b in t: return
    assert a in t, (path, a[:40]); open(path, "w", encoding="utf-8", newline="\n").write(t.replace(a, b, 1))
edit("index.html", '''  "fired-team-wipe": [''', '''  "game-modes": ["Game modes", "A different way to play: infected, traitors, hide and seek, prop hunt, PvP. Most need everyone in the lobby to have them."],
  "fired-team-wipe": [''')
edit("tools/kinds.py", '''"fired-team-wipe": ["tweak"],''', '''"fired-team-wipe": ["tweak"], "game-modes": ["tweak"],''')
print("ok")
