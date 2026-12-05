"""python -I tools/update-2026-12-05-brutal.py <folder with fetch-search.py br-*.json results>   (one-off, 2026-12-05, QUEUE 5e)
Her words: "investigate all the brutal company mods, add them into their own section in modpack builder, and check which
ones run and which need fixes." New section `brutal-company`: Brutal Company Minus (moved from broad), the forks and
Brutal-style rewrites, and their add-ons. Left out (Claude's call): translations (only change event names), friends' personal
re-uploads (their own pages say not to use them), modpacks. Writes intake-brutal.json (+ -over.json) for intake.py."""
import glob, json, os, sys
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
if "brutal-company" not in d["sections"]:
    d["sections"].insert(d["sections"].index("broad") + 1, "brutal-company")
WHY = {
    "DrinkableWater/Brutal_Company_Minus": "The base mod: random events each landing (40+); now kept up by new maintainers.",
    "SoftDiamond/BrutalCompanyMinusExtraReborn": "A fork of Brutal Company Minus with 200+ events and many mod integrations.",
    "Sculas/BrutalCompanyAdditions": "Events for Brutal Company Plus (deprecated).",
    "Nips/Brutal_Company_Plus": "Brutal Company Plus (deprecated by its author); Brutal Company Additions needs it.",
    "DerplingDevelopments/SavageCompany": "Its own Brutal-style mod: moon heat, a points system and its own UI.",
    "funO/Chaotic_Company": "Built on Brutal Company Minus, aimed at big modpacks (WIP).",
    "Tomatobird/BCMHQModule": "Add-on for Brutal Company Minus: High Quota run support.",
    "Bknibb/BrutalCompanyMinusCurrentEventsCommand": "Add-on for Brutal Company Minus: an 'events' terminal command.",
    "Bknibb/BrutalCompanyMinusExtraRebornCurrentEventsCommand": "Add-on for Extra Reborn: an 'events' terminal command.",
    "mr_hat/BCMERMoreEvents": "Add-on for Extra Reborn: more events.",
    "SoftDiamond/BCMERDice": "Add-on for Extra Reborn: a die that forces events.",
    "SoftDiamond/BCMERTwitch": "Add-on for Extra Reborn: Twitch chat triggers events.",
    "PikaTeam/WeightedCategoryPatch": "Add-on for Extra Reborn: category-aware custom weights.",
    "erockuli/BCMERMoreExitsLadderPatch": "Add-on for Extra Reborn: fixes its More Exits ladders.",
}
for m in d["mods"]:
    if m["id"] in WHY:
        m["section"] = "brutal-company"; m["why_here"] = WHY[m["id"]]
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
rows = {}
for f in glob.glob(os.path.join(sys.argv[1], "br-*.json")):
    for r in json.load(open(f, encoding="utf-8")):
        rows[f'{r["namespace"]}/{r["name"]}'] = r
have = {m["id"] for m in d["mods"]}
new = [rows[k] for k in WHY if k not in have]
json.dump(new, open(os.path.join(sys.argv[1], "intake-brutal.json"), "w", encoding="utf-8"), indent=1)
json.dump({k: ["brutal-company", v] for k, v in WHY.items()}, open(os.path.join(sys.argv[1], "intake-brutal-over.json"), "w", encoding="utf-8"), indent=1)
print("to add:", len(new))
