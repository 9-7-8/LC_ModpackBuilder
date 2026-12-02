"""One-off, 2026-12-02: Scan tweaks section, reserved-slot mods into gear (and every reserved-slot mod on the list),
sub-section support on the page. Writes tools/_rs-fetch.json for intake.py."""
import json, os
SCAN = ["PopleZoo/BetterItemScan", "FutureSavior/Hold_Scan_Button", "299792458/ScanForEnemies", "fivetoofive/DetailedScan",
        "Nebulaetrix/ScanFix", "ThePotato/scanForItemsFix", "DaanSmoki/ShipLootTotal", "DBJ/BetterScanVision",
        "XuXiaolan/ScannableLuck", "TestAccount666/GoodItemScan", "TestAccount666/ScannableTools"]
RESERVED_LISTED = ["FlipMods/ReservedItemSlotCore", "FlipMods/ReservedFlashlightSlot", "FlipMods/ReservedWalkieSlot",
                   "RogueCodes/ReservedKeySlot", "JacobG5/ReservedJsonSlots", "Moroxide/ReservedCustomPosition",
                   "HQ_Team/ReservedSlotPositionsForInventory"]
RESERVED_NEW = ["FlipMods/ReservedWeaponSlot", "FlipMods/ReservedSprayPaintSlot", "FlipMods/ReservedUtilitySlot",
                "Squid/ReservedBeltBagSlot", "Luck/LuckReservedBoombox", "Luck/LuckReservedPersonalBoombox",
                "DeathWrench/ReservedBoomboxSlot", "DeathWrench/ReservedTZPSlot", "BaronDrakula/ReservedAnimalSlot",
                "Enchanted_Games/ReservedSoundboardSlot", "Zel/ReservedFlashPlus", "Shlygly/ReservedVitaminDetectorSlot",
                "Niro/LethalMonReservedSlot", "IceLCMods/MoreReservedItemSlots", "SnackSBR/ReservedRadarBoosterSlot",
                "SnackSBR/ReservedPeeperSlot", "Azx/ReservedItemSlotCore_PlusNonScrapSlots", "Vanilly/ReservedCustomScrapPosition"]
LEFT_OFF = {
    "DeathWrench/ReservedKeySlot": "Superseded by RogueCodes/ReservedKeySlot: newer, more downloads, same slot.",
    "Graze/ReservedShotGunSlot": "Superseded by FlipMods/ReservedWeaponSlot: newer, more downloads, holds shotguns too.",
}
for k in ["riverbible/ReservedFlashlightSlotKR", "Viator/ReservedWalkieSlotKR", "samcha19/ReservedFlashlightSlotKR2",
          "Piggy/ReservedFlashlightSlotKR", "Piggy/ReservedSprayPaintSlotKR", "Piggy/ReservedWalkieSlotKR",
          "Piggy/ReservedUtilitySlotKR", "Piggy/ReservedWeaponSlotKR"]:
    LEFT_OFF[k] = "A Korean-translation variant of a FlipMods slot (language packs are left off)."

ts = {f"{p['owner']}/{p['name']}": p for p in json.load(open(os.path.join(os.environ["TEMP"], "ts.json"), encoding="utf-8"))}
rows = []
for k in RESERVED_NEW:
    p = ts[k]; v = p["versions"][0]
    rows.append({"namespace": p["owner"], "name": p["name"], "description": v["description"],
                 "downloads": sum(x["downloads"] for x in p["versions"]), "last_updated": p["date_updated"],
                 "icon": v["icon"], "categories": [c.lower().replace(" ", "-") for c in p["categories"]],
                 "modpack": "Modpacks" in p["categories"]})
json.dump(rows, open("tools/_rs-fetch.json", "w", encoding="utf-8"), indent=1)

d = json.load(open("data/mods.json", encoding="utf-8"))
if "scan" not in d["sections"]:
    d["sections"].insert(d["sections"].index("hud") + 1, "scan")
for m in d["mods"]:
    if m["id"] in SCAN: m["section"] = "scan"; m["why_here"] = ""
    if m["id"] in RESERVED_LISTED: m["section"] = "gear"; m["why_here"] = ""
have = {r["id"] for r in d["removed"]}
for k, why in LEFT_OFF.items():
    if k not in have: d["removed"].append({"id": k, "why": why})
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)

def edit(path, a, b):
    t = open(path, encoding="utf-8").read()
    if b in t: return
    assert a in t, (path, a[:50]); open(path, "w", encoding="utf-8", newline="\n").write(t.replace(a, b, 1))
edit("index.html", '''const SUB_INFO = { "clown": "Clown",''', '''const SUB_INFO = { "vanilla-mesh": "Vanilla mesh (recolours of the game's suit)", "new-mesh": "New mesh (new models)", "suit-tools": "Suit tools",
  "gear-content": "New gear", "gear-tweaks": "Gear tweaks", "reserved-slots": "Reserved slots (gear tweaks)", "clown": "Clown",''')
edit("index.html", '''    const groups = key === "moons" && data.moon_subsections
      ? data.moon_subsections.map(sk => [sk, mods.filter(m => (m.subsection || "other") === sk)]).filter(g => g[1].length)
      : [[null, mods]];''', '''    const subs = key === "moons" ? data.moon_subsections : (data.subsections || {})[key];
    const groups = subs
      ? subs.map(sk => [sk, mods.filter(m => (m.subsection || subs[subs.length - 1]) === sk)]).filter(g => g[1].length)
      : [[null, mods]];''')
edit("index.html", '''  "fired-team-wipe": [''', '''  "scan": ["Scan tweaks", "Changes to scanning: what the scan shows, how it works, and the terminal's scan command."],
  "fired-team-wipe": [''')
print("ok")
