"""python -I tools/moon-themes.py [--dry]
Sets `subsection` on every mod in the "moons" section: clown, forest, desert, cold, swamp, volcanic, island-ocean, urban,
pop-culture or other (her list, 2026-12-01; cold, urban/suburban, swamp, volcanic and island/ocean added 2026-12-04, with her rule:
"only use Other if absolutely no categories make ANY sense").
Keyword rules on the name, in-game names and description, then hand overrides. Moons whose page says nothing about
their look fall into "other" until someone checks them."""
import json, re, sys

SUBS = ["clown", "forest", "desert", "cold", "swamp", "volcanic", "island-ocean", "urban", "pop-culture", "other", "compilations"]
# her words, 2026-12-05: "Keep, prefer singles, create a new "compilations" category under moons"
RULES = [
    ("pop-culture", r"\b(scp|half[- ]?life|black mesa|xen\b|minecraft|peter griffin|family guy|fnaf|freddy|pizzeria|simpsons|springfield|mario|peach'?s castle|big boo|deltarune|unreal tournament|unreal\b|oneshot|touhou|crocs|mcdonald|morvdonalds|the thing|outpost 31|portal\b|zelda|majora|pokemon|sonic|star wars|backrooms|egypt)"),
    ("clown", r"\b(clown|circus|carnival|carnate|jester|bozo)"),
    ("volcanic", r"\b(volcan\w*|lava|magma|obsidian|ash\b|sulfur\w*|scorch\w*)"),
    ("cold", r"\b(snow\w*|ic[ye]\b|frozen|frost\w*|glacier|arctic|tundra|winter\w*|alpine|polar)"),
    ("swamp", r"\b(swamp\w*|bog|marsh\w*|mire|fen)\b"),
    ("island-ocean", r"\b(ocean\w*|island\w*|archipel\w*|sea|tropical|coast\w*|tides?|oilrig|harbou?r|port\w*)\b"),
    ("urban", r"\b(city|cities|suburb\w*|town|urban|street\w*|downtown|megaplex)\b"),
    ("desert", r"\b(desert|sand|dune|arid|oasis|mesa|dust|cact|wasteland|canyon|salt)"),
    ("forest", r"\b(forest\w*|woods?|wooded|woodland|jungles?|taiga|grove|birch|pine|canopy|trees?|lush|grass\w*)\b"),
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
    # 2026-12-04, Claude's reading of each page for her new sub-sections ("my guess" where the page says little)
    "sfDesat/Aquatis": "island-ocean", "Magic_Wesley/Atlantica": "island-ocean", "Magic_Wesley/Thalasso": "island-ocean",
    "Magic_Wesley/Alcatras": "island-ocean", "DemonMae/Lament_moon": "island-ocean", "Generic_GMD/GM_Hydro": "island-ocean",
    "Generic_GMD/GM_Deluge": "island-ocean", "Beaniebe/45_Brine": "island-ocean", "DemonMae/Trepidation_moon": "island-ocean",
    "Magic_Wesley/Glace": "cold", "Beaniebe/109_Intervention": "cold", "DemonMae/Calypso_moon": "cold", "DemonMae/Ultimatum_moon": "cold",
    "rectorado/84_Ascension": "cold", "Generic_GMD/GC_Cordillera": "cold",
    "Magic_Wesley/Core": "volcanic", "DemonMae/Praetor_moon": "volcanic", "Generic_GMD/GM_Vaporization": "volcanic",
    "Generic_GMD/GM_Incineration": "volcanic",
    "Magic_Wesley/Crowd": "urban", "DemonMae/Halation_moon": "urban", "Magic_Wesley/Trite": "urban", "Magic_Wesley/Empra": "urban",
    "Magic_Wesley/Centrus": "urban", "rectorado/164_Hollowed": "urban", "TheWildSkelaah/874Obscura": "urban",
    "DemonMae/Flicker_moon": "urban", "DemonMae/Shutter_moon": "urban", "DemonMae/Syndication_moon": "urban",
    "DemonMae/Pareidolia_moon": "urban", "rectorado/65_Nostalgia": "urban", "Tolian/Budapest": "urban",
    "MrUnrealTeam/SchoolMoon": "urban", "Magic_Wesley/Repress": "urban", "Magic_Wesley/Galetry": "urban",
    "TheWildSkelaah/81Deadlock": "urban", "WiderStein/SchalttafelMod": "urban",
    "Magic_Wesley/Gloom": "forest", "Magic_Wesley/Calist": "forest", "Magic_Wesley/Faith": "forest", "Magic_Wesley/Chasm": "forest",
    "DemonMae/Amantia_Moon": "forest", "rectorado/42_Kiri": "forest", "s1ckboy/Seichi": "forest", "RosiePies/127_Eden": "forest",
    "RosiePies/87_Haul": "forest", "Beaniebe/5_Halcyon": "forest", "atapono02/Xenos": "forest",
    "Magic_Wesley/Dreck": "desert", "Magic_Wesley/Dormant": "desert", "DemonMae/Esoterica_Moon": "desert", "DemonMae/Makron_moon": "desert",
    "DistinctBlaze/98_Retinue": "desert", "DistinctBlaze/16_Attenuation": "desert", "Beaniebe/81_Atrophy": "desert",
    "DemonMae/Cabal_moon": "desert", "Magic_Wesley/Oldred": "desert", "Magic_Wesley/Desolation": "desert",
    "RealeStudios/WhompsFortress": "pop-culture", "DemonMae/Abaddon_moon": "pop-culture",
    # from each one's Thunderstore README (theme words counted, Magic_Wesley's boilerplate "grass" ignored), 2026-12-04
    "sfDesat/Orion": "desert", "sfDesat/Celest": "forest", "Tolian/Maritopia": "island-ocean", "Tolian/Zenit": "cold",
    "Tolian/Celestria": "forest", "Tolian/Harloth": "desert", "RosiePies/59_Affliction": "desert", "Tolian/PsychSanctum": "forest",
    "RosiePies/Gordion_Sect0": "urban", "Tolian/EchoReach": "desert", "luakite/Vacuity_Moon": "desert",
    "DemonMae/Nightmare_Moons": "urban", "Tolian/Nyx": "desert", "Tolian/Spectralis": "forest", "Tolian/Sanguine": "forest",
    "Magic_Wesley/Fission": "urban", "Tolian/CaltPrime": "urban", "Tolian/Argent": "urban", "RosiePies/607_Tunere": "cold",
    "WaterGun/57_Harbringer": "island-ocean", "Magic_Wesley/Demetrica": "island-ocean", "Magic_Wesley/Lecaro": "volcanic",
    "Tolian/Nimbus": "island-ocean", "DemonMae/Lithium_moon": "island-ocean", "DemonMae/Silence_moon": "desert",
    "DemonMae/Kaleidos_moon": "desert", "DemonMae/Frahg_Moon": "swamp", "rectorado/25_Manuland": "island-ocean",
    "Generic_GMD/Legacy_Collateral": "desert", "TheWildSkelaah/02PhobosDeimos": "desert", "Autumnis/355_Victory": "desert",
}
d = json.load(open("data/mods.json", encoding="utf-8"))
by = {s: [] for s in SUBS}
for m in d["mods"]:
    if m["section"] != "moons":
        if m["section"] not in d.get("subsections", {}): m.pop("subsection", None)  # keep gear/suits sub-sections (subsections.py)
        continue
    text = " ".join([m["name"].replace("_", " "), m["description"], " ".join(m.get("game_names", []))]).lower()
    sub = "compilations" if m["id"] in {x["id"] for x in d.get("skipped_compilations", [])} else OVERRIDE.get(m["id"])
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
