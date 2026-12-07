"""python -I tools/update-2026-12-07-boombox.py   (one-off, 2026-12-07)
Her words (2026-12-06): "boombox mods should get their own section on modpack builder". New section `boombox`, right after
`sounds`. Claude's picks: every row whose main job is the boombox: music packs and players, boombox controllers and fixes,
personal boomboxes, the reserved boombox slots (a row lives in one section only, so they leave gear > Reserved slots), and the
boombox music libraries (they were in Library only because other mods need them; picking a mod still pulls them in).
Left out on purpose: ButteryStancakes/UpturnedVariety (mostly item reskins, one boombox track: stays in sounds); cruiser radio
music (stays in gear > Cruiser); franchise music packs stay in their franchise section (none found).
tools/intake-pack.py now places a pack's "boombox" category here. Then run kinds.py, subsections.py, supersede.py, audited.py,
derive.py."""
import json
D = "data/mods.json"
d = json.load(open(D, encoding="utf-8"))
if "boombox" not in d["sections"]:
    d["sections"].insert(d["sections"].index("sounds") + 1, "boombox")
MOVE = {
    "KoderTeh/Boombox_Controller": "Play a track on the boombox from a link.",
    "Yoshify/DiscJockey": "All-in-one custom boombox: download songs, load your own, stream in real time.",
    "kerotein/YPlayBoombox": "YouTube audio on the boombox (and the cruiser) for everyone in the lobby.",
    "Alice/YourOwnPersonalBoombox": "A second, personal boombox to order, with your own songs.",
    "GhostCN/SCPGHOST_Boombox_Pack": "Extra boombox music (10+ tracks). The SCP in its name is the author's, not the franchise.",
    "Luck/LuckReservedBoombox": "A reserved hotbar slot for the boombox.",
    "Luck/LuckReservedPersonalBoombox": "A reserved hotbar slot for the personal boombox.",
    "DeathWrench/ReservedBoomboxSlot": "A reserved hotbar slot for the boombox (updated for the new ReservedItemSlotCore).",
    "CodeEnder/Custom_Boombox_Fix": "Library: lets content mods add songs to Custom Boombox Music.",
    "FutureSavior/Boombox_Sync_Fix": "Fixes a game bug: a boombox already spawned plays a different song for host and clients.",
    "Steven/Custom_Boombox_Music": "Library and loader: put your own music on the boombox.",
}
seen = set()
for m in d["mods"]:
    if m["id"] in MOVE:
        m["section"] = "boombox"; m["why_here"] = MOVE[m["id"]]; m.pop("subsection", None); seen.add(m["id"])
missing = set(MOVE) - seen
assert not missing, missing
json.dump(d, open(D, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("moved", len(seen))
