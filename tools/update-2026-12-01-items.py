"""One-off, 2026-12-01: where the top 100 item-tagged mods go, plus their CONTENT/TWEAK and vibe exceptions.
Writes overrides for tools/intake.py (default section: scrap) and patches kinds.py / vibes.py lists."""
import json, sys
O = {}
def put(section, why, *ids):
    for i in ids: O[i] = [section, why]
put("gear", "", "Scoops/LethalPhones", "Toybox/LittleCompany", "Flof/MemeSoundboard", "WhiteSpike/Shopping_Cart", "Jordo/BombCollar",
    "eXish/Batteries", "WhiteSpike/Wheelbarrow", "DuskWise/WiseWeapons", "SalakStudios/BetterShotgunShells")
put("gear", "Fixes shovel and knife bugs.", "ButteryStancakes/MeleeFixes")
put("gear", "Annoying items (airhorn, clown horn...) can explode.", "CTMods/KarmaForBeingAnnoying")
put("gear", "Shotgun tweaks.", "Entity378/BuyableShotgunPlus", "Hypick/BetterShotgun", "Entity378/HexiBetterShotgunFixed")
put("gear", "Cruiser tweaks.", "4902/Cruiser_Additions")
put("after-death", "Lets the dead talk through a Ouija board.", "Electric131/OuijaBoard")
put("interior-fixes", "Set off landmines with the laser pointer (trap).", "Kittenji/LaserPointerDetonator")
put("interior-fixes", "Turn off turrets and landmines remotely (trap).", "SZAKI/RemoteRemastered")
put("interior-fixes", "Lock doors.", "ENZ/Lock_Doors_Mod")
put("masked", "Wear masks to blend in with the Masked.", "necrowing/DramaMask")
put("sounds", "Boombox music.", "Yoshify/DiscJockey", "kerotein/YPlayBoombox", "Alice/YourOwnPersonalBoombox")
put("hud", "", "RogueCodes/ReservedKeySlot")
put("hud", "Drop items faster.", "Nases/Quick_Drop")
put("quota", "Buy an extra day before the deadline.", "Anubis/ExtraDaysToDeadline")
put("library", "", "WhiteSpike/Custom_Item_Behaviour_Library", "Snowlance/WearableItemsAPI")
put("scrap", "Presents can hold store items or better scrap.", "RedCrowbar/BuffedPresents")
put("scrap", "Some scrap is cursed: worth more, with a catch.", "Lega/CursedScraps")
json.dump(O, open(sys.argv[1], "w"), indent=1)

def edit(path, a, b):
    t = open(path, encoding="utf-8").read(); assert a in t, (path, a[:40]); open(path, "w", encoding="utf-8", newline="\n").write(t.replace(a, b, 1))
edit("tools/kinds.py", '''    "FlipMods/MoreBlood": CONTENT,''', '''    "ButteryStancakes/MeleeFixes": TWEAK, "CTMods/KarmaForBeingAnnoying": TWEAK, "Entity378/BuyableShotgunPlus": TWEAK,
    "Hypick/BetterShotgun": TWEAK, "Entity378/HexiBetterShotgunFixed": TWEAK, "4902/Cruiser_Additions": TWEAK,
    "RedCrowbar/BuffedPresents": TWEAK, "Lega/CursedScraps": BOTH, "Toybox/LittleCompany": BOTH, "Electric131/OuijaBoard": BOTH,
    "Yoshify/DiscJockey": TWEAK, "kerotein/YPlayBoombox": TWEAK, "Alice/YourOwnPersonalBoombox": BOTH,
    "necrowing/DramaMask": BOTH, "SalakStudios/BetterShotgunShells": BOTH,
    "FlipMods/MoreBlood": CONTENT,''')
edit("tools/vibes.py", '''    "Juustiiin/DIO_Thumper",''', '''    "AinaVT/YippeeScrap", "Kittenji/Groan_Tube_Scrap", "Kittenji/Maxwell_ScrapItem", "Flof/MemeSoundboard",
    "Badham_Mods/CirnoFumoScrap", "silhygames/FumoCompany", "goblinfiend/Druggie", "CTMods/KarmaForBeingAnnoying", "Jordo/BombCollar",
    "Juustiiin/DIO_Thumper",''')
edit("tools/vibes.py", '''    "Sparble/FacelessStalker",''', '''    "Kittenji/Maxwell_ScrapItem", "Badham_Mods/CirnoFumoScrap", "silhygames/FumoCompany", "AinaVT/YippeeScrap",
    "Sparble/FacelessStalker",''')
print(len(O), "overrides")
