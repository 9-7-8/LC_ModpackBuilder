"""python -I tools/moon-themes.py [--dry]
Sets `subsection` on every mod in the "moons" section: clown, forest, desert, pop-culture or other (her list, 2026-12-01).
Keyword rules on the name, in-game names and description, then hand overrides. Moons whose page says nothing about
their look fall into "other" until someone checks them."""
import json, re, sys

SUBS = ["clown", "forest", "desert", "pop-culture", "other"]
RULES = [
    ("pop-culture", r"\b(scp|half[- ]?life|black mesa|xen\b|minecraft|peter griffin|family guy|fnaf|freddy|pizzeria|simpsons|springfield|mario|peach'?s castle|big boo|deltarune|unreal tournament|unreal\b|oneshot|touhou|crocs|mcdonald|morvdonalds|the thing|outpost 31|portal\b|zelda|majora|pokemon|sonic|star wars|backrooms|egypt)"),
    ("clown", r"\b(clown|circus|carnival|carnate|jester|bozo)"),
    ("desert", r"\b(desert|sand|dune|arid|oasis|mesa|dust|cact)"),
    ("forest", r"\b(forest|woods?|woodland|jungle|taiga|grove|birch|pine|canopy|trees?)\b"),
]
OVERRIDE = {
    "LethalMatt/Bozoros": "clown",
    "Zingar/SecretLabs": "pop-culture",
    "Plastered_Crab/Black_Mesa_Half_Life_Moon_Interior": "pop-culture",
    "cl1ck/Xen_Moon": "pop-culture",
    "Repyl/PeterGriffinHouse": "pop-culture",
    "quackandcheese/MinecraftTaigaMoon": "pop-culture",
    "SolidStone/LethalMinecraftVillage": "pop-culture",
    "Metrollen/FNAF_Moon": "pop-culture",
    "MoonriseProject/Springfield": "pop-culture",
    "MrUnrealTeam/SchoolMoon": "other",
    "DemonMae/Hometown_Moon": "pop-culture",
    "DemonMae/DOM_Condemned_Moon": "pop-culture",
    "DemonMae/CTF_Face_Moon": "pop-culture",
    "DemonMae/DM_Morpheus_Moon": "pop-culture",
    "DemonMae/Mazon_moon": "pop-culture",
    "DemonMae/oneshotmoons": "pop-culture",
    "LethalMatt/Outpost_31": "pop-culture",
    "Magic_Wesley/MorvDonalds": "pop-culture",
    "Magic_Wesley/Facto": "pop-culture",
    "Magic_Wesley/Carnate": "clown",
    "KayNetsua/E_Gypt_Moon": "desert",
    "Magic_Wesley/Berunah": "desert",
    "Teaisnt/CharlottesLabyrinth": "pop-culture",
}
d = json.load(open("data/mods.json", encoding="utf-8"))
by = {s: [] for s in SUBS}
for m in d["mods"]:
    if m["section"] != "moons":
        m.pop("subsection", None); continue
    text = " ".join([m["name"].replace("_", " "), m["description"], " ".join(m.get("game_names", []))]).lower()
    sub = OVERRIDE.get(m["id"])
    if not sub:
        sub = next((s for s, rx in RULES if re.search(rx, text)), "other")
    m["subsection"] = sub
    by[sub].append((m.get("game_names") or [m["name"]])[0] + " — " + m["description"][:60])
d["moon_subsections"] = SUBS
if "--dry" not in sys.argv:
    json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
for s in SUBS:
    print(f"== {s} ({len(by[s])})")
    if s != "other" or "--all" in sys.argv:
        for x in by[s]: print("   ", x)
