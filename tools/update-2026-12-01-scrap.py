"""One-off, 2026-12-01: top 100 "scrap" search. Sections, kind/vibe exceptions and supersedes (newer AND more downloads)."""
import json, sys
O = {}
def put(section, why, *ids):
    for i in ids: O[i] = [section, why]
put("hud", "", "NutNutty/SellTracker", "fivetoofive/DetailedScan", "LethalCompanyModding/RuntimeIcons", "Swaggies/BetterPaycheck",
    "Nebulaetrix/ScanFix", "ThePotato/scanForItemsFix", "granny/ScrapCalculator", "DaanSmoki/ShipLootTotal", "SillySquad/BetterTotalScrap",
    "Swaggies/AccurateClockItem")
put("quota", "Selling scrap.", "Zehs/SellMyScrap", "Nexor/GrabToSell")
put("quota", "Fines and quota changes when players die.", "SillySquad/CustomDeathPenalty")
put("quota", "A gambling machine at the Company.", "Kaza/GamblingMachineAtTheCompanyFork")
put("other", "Play in VR.", "DaXcess/LethalCompanyVR")
put("other", "Keep your items through the inverse teleporter.", "kerotein/TeleporterItems")
put("sounds", "", "Spantle/BidenSoda", "debit_card_debit/UniqueItemSounds")
put("minecraft", "Minecraft scrap.", "4902/Minecraft_Scraps")
put("scp", "SCP scrap.", "Badham_Mods/SCP_Scrap_Breached")
put("moons", "", "RealeStudios/WhompsFortress", "RealeStudios/ShiftingSandLand", "WiderStein/SchalttafelMod")
put("broad", "A social-deduction game mode: infected crewmates.", "InfectedCompany/InfectedCompany")
put("broad", "Many features: inventory values, ammo counter and more.", "Um_no/QualityCompany")
put("new-monsters", "Angered when players collect scrap.", "Reiko88/Observer")
put("gear", "", "RKC/MoreItems")
put("scrap", "Customize item weights, values and spawns.", "GuysNight/Balanced_Items")
put("scrap", "More scrap spawns once the quota is passed.", "zMods/DynamicScrapsAmount")
json.dump(O, open(sys.argv[1], "w"), indent=1)
SUPER = {"stormytuna/SellFromTerminal": "Superseded by Zehs/SellMyScrap (sell from the terminal; newer and more downloads).",
         "Nebulaetrix/BetterPresents": "Superseded by RedCrowbar/BuffedPresents (better presents; newer and more downloads)."}
d = json.load(open("data/mods.json", encoding="utf-8"))
known = {x["id"] for x in d.get("removed", [])}
for k, why in SUPER.items():
    if k not in known: d.setdefault("removed", []).append({"id": k, "why": why})
d["mods"] = [m for m in d["mods"] if m["id"] not in SUPER]
json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
def edit(path, a, b):
    t = open(path, encoding="utf-8").read(); assert a in t, (path, a[:40]); open(path, "w", encoding="utf-8", newline="\n").write(t.replace(a, b, 1))
edit("tools/kinds.py", '''    "FlipMods/MoreBlood": CONTENT,''', '''    "Kaza/GamblingMachineAtTheCompanyFork": BOTH, "InfectedCompany/InfectedCompany": BOTH, "Um_no/QualityCompany": TWEAK,
    "GuysNight/Balanced_Items": TWEAK, "zMods/DynamicScrapsAmount": TWEAK, "Spantle/BidenSoda": CONTENT,
    "DaXcess/LethalCompanyVR": TWEAK, "kerotein/TeleporterItems": TWEAK, "RKC/MoreItems": BOTH,
    "FlipMods/MoreBlood": CONTENT,''')
edit("tools/vibes.py", '''    "Juustiiin/DIO_Thumper",''', '''    "Spantle/BidenSoda", "Wexop/ColorfulJarOfPickles", "lvnqa/GojoScrap", "Zehs/TakeyPlush", "Taker/CannabisCompany",
    "MoonJuice/RubberChicken", "bcs4313/Lethal_Nuke", "Zehs/BlahajPlush", "MarshMan/DeezNuts", "DullHorses/MithzanScrap",
    "Juustiiin/DIO_Thumper",''')
edit("tools/vibes.py", '''POP = {
''', '''POP = {
    "Spantle/BidenSoda", "TestAccount666/VoidLeak", "lvnqa/GojoScrap", "rainbow137/MikuScrap", "BoboBoba/XIVItems",
    "Pikmanfan2002/PikminScrap", "RealeStudios/SM64Scrap", "Canigou_Sudio/Sonic_Scraps", "RealeStudios/WhompsFortress",
    "RealeStudios/ShiftingSandLand", "Zehs/BlahajPlush",
''')
print(len(O), "overrides")
