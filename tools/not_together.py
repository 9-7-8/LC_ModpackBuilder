"""Mods that can't be in the same pack (her call, 2026-12-05: "Split and retest", after the one big Brutal Company
smoke test). derive.py writes `not_together` (the other ids) and `not_together_why` on each; the page says so on the
row and warns in the tray when two of a group are picked. Each group: (ids, why). Checked by opening each package."""

GROUPS = [
    (["DrinkableWater/Brutal_Company_Minus", "SoftDiamond/BrutalCompanyMinusExtraReborn", "funO/Chaotic_Company"],
     "all three ship their own BrutalCompanyMinus.dll (Extra Reborn and Chaotic Company are forks of Minus), so only one "
     "copy loads and the others' add-ons break (2026-12-05 smoke test: landing never finished). Pick one, with its own add-ons"),
]

def pairs():
    """id -> (other ids, why)"""
    out = {}
    for ids, why in GROUPS:
        for i in ids: out[i] = ([o for o in ids if o != i], why)
    return out
