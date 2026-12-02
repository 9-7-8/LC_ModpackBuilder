"""One-off, 2026-12-01: a Random route section (her ask) with every random-moon/routing mod, each with a line on why
you'd pick it and what it does that the others don't. Her rule: a mod that is newer AND has more downloads supersedes
an older one that does the same job; superseded mods are recorded in `removed`, not listed."""
import json, urllib.request, urllib.parse
UA = {"User-Agent": "mod-list-script"}
WHY = {
    "stormytuna/RouteRandom": "The classic: 'route random' terminal commands, modded moons included, with filters (e.g. free only, by weather). Pick it if you choose when to go random. The most downloaded by far, but last updated 2024.",
    "Index154/RouteRandomRedexed": "RouteRandom brought up to date (2026) and works with LethalConstellations. Same commands; pick it over the original for a current version, though it has fewer downloads.",
    "Index154/RandomRouteOnly": "Takes the choice away: the ship goes to a random moon every day, with a limited number of rerolls per player. Pick it for a full roguelike run.",
    "Friteus/RandomRouteTweaked": "A tweak of RandomRouteOnly that its author made mostly for personal use. Only if RandomRouteOnly's limits don't suit you.",
    "Zigzag/RandomMoonFX": "Picks a new random moon each day when the lever is pulled, with free moons configurable (handy for testing a pack). Automatic, no terminal command.",
    "4902/Random_Moons": "A 'random' option in the terminal, modded moons included, with extra challenges for going random. Pick it for random routing with a reward or twist.",
    "Lega/CycleRandomizer": "A random-moon command that also cycles through every moon and interior, so you see them all before any repeats. Pick it to tour a big moon pack.",
    "KF/LCRandomMoons": "Travel the moons in a random order while keeping vanilla balance (difficulty still rises sensibly).",
    "Skit/BinaryMoonsOverhaul": "Offers 2 random FREE moons each day to choose between, with a reroll and a terminal sell command. A middle ground between choosing and pure random.",
}
SUPERSEDED = {
    "Beepsterr/RandomMoon": "Superseded by Zigzag/RandomMoonFX (random moon on lever pull; newer and more downloads).",
    "Weables/WeablesMod": "Superseded by stormytuna/RouteRandom (random free moon from the terminal; newer and more downloads).",
    "InnohvaCorp/RandomMoons": "Superseded by 4902/Random_Moons (random moon from the terminal; newer and more downloads).",
}
d = json.load(open("data/mods.json", encoding="utf-8"))
s = d["sections"]
if "random-route" not in s: s.insert(s.index("moon-fixes") + 1, "random-route")
have = {m["id"]: m for m in d["mods"]}
for key, why in WHY.items():
    if key in have:
        have[key]["section"] = "random-route"; have[key]["why_here"] = why; continue
    ns, nm = key.split("/")
    res = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://thunderstore.io/api/cyberstorm/listing/lethal-company/?q={urllib.parse.quote(nm)}&page=1", headers=UA)))["results"]
    r = next(x for x in res if x["namespace"] == ns and x["name"] == nm)
    d["mods"].append({"id": key, "namespace": ns, "name": nm, "description": r["description"], "downloads": r["download_count"],
        "last_updated": r["last_updated"][:10], "icon": r["icon_url"],
        "thunderstore_tags": [c["slug"] for c in r["categories"] if c["slug"] not in ("mods", "bepinex")],
        "sources": ["random-route-search"], "section": "random-route", "why_here": why, "status": "untested", "notes": "",
        "pre_v81": r["last_updated"][:10] < d["v81_cutoff"], "test_flags": []})
known = {x["id"] for x in d.get("removed", [])}
for k, why in SUPERSEDED.items():
    if k not in known: d.setdefault("removed", []).append({"id": k, "why": why})
d["mods"] = [m for m in d["mods"] if m["id"] not in SUPERSEDED]
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("ok")
