"""python -I tools/supersede.py [candidates [N] | apply]
Her supersede rule: a mod that's newer (later last_updated) AND more downloaded than one doing the same job
supersedes it. Superseded mods stay on the list (old pack codes still tick them) but get `superseded_by` +
`superseded_why`; derive.py tags them `superseded` and the page hides them by default with the deprecated ones.

candidates   lists likely pairs doing the same job (same section, close name/description, or a GROUPS entry)
             that pass the rule and aren't in DECISIONS or BORDERLINE yet. Review them; confident ones go in DECISIONS by hand.
apply        (the default) writes DECISIONS into data/mods.json, checking the rule again for each pair, and
             clears marks this tool made that are no longer in DECISIONS. Run tools/derive.py after it.

Never marks one of our mods (ours_mod), a mod she put in the pack (in-pack / partial: listed for her instead),
or a pair whose newer mod is broken, deprecated or itself superseded."""
import json, re, sys, math, collections

# (old mod, newer mod that replaces it, one-line reason shown on the page). Reviewed by hand, 2026-12-04.
DECISIONS = [
    ("Ezio_Bugmaker/Lethal_Company_Secret_Laboratory_SCP_Sounds_and_Music", "Razz/Lethal_Company_Secret_Laboratory_SCP_Sounds_and_Music",
     "Same SCP: Secret Laboratory sound pack (same description and dependencies); Razz's is newer and more downloaded."),
    ("ZetaArcade/SpectateEnemiesFork", "AllToasters/SpectateEnemies",
     "A v81 fork of SpectateEnemies; the original has since been updated for v81 (same version, 2.9.1) and is newer."),
    ("pacoito/LethalLevelLoaderUpdated", "IAmBatby/LethalLevelLoader",
     "Deprecated stop-gap LethalLevelLoader build; the original is updated for v81."),
    ("Mugen/FreeJesterPlus", "AriDev/JesterFree",
     "Both turn the Jester's music into Free Bird with the guitar solo when it pops; JesterFree is newer and more downloaded."),
    ("Badham_Mods/SCPFoundationDungeon", "TamTeam/SCPFoundationDungeonFork",
     "Same SCP Foundation dungeon; the original is broken on v81, TamTeam's fork works on v81 and is newer."),
    ("ButteryStancakes/VentSpawnFix", "ButteryStancakes/SpawnCycleFixes",
     "Its author merged all of it into SpawnCycleFixes and says to use that instead (the two conflict)."),
    ("Frostty/SCP173Coilhead", "raydenoir/SCP173CoilheadSFX",
     "Both replace the Coilhead with SCP-173; this one needs LC_API and is broken on v81, raydenoir's works and includes sounds."),
]

# Pairs that pass the rule but aren't clear enough to mark: for her to decide (not applied).
BORDERLINE = [
    ("gugger/LegacyDunGenFix", "Zaggy1024/DunGenReferenceFixer", "Same fix for pre-v80 interiors, one day apart; gugger's is aimed at the SCP Foundation Dungeon case."),
    ("PixL/KeepFurniture", "ButteryStancakes/KeepUnlocks", "Same job, but KeepFurniture is in the friends pack and Modpack Harmonizer offers both as choices."),
    ("taffyko/BetterSprayPaint", "MINE9289/BetterSprayPaintForkColors", "Original is deprecated; two routes to v81 (this fork, or Aspect's v80Fix that needs the original)."),
    ("Hamunii/JetpackWarning", "ButteryStancakes/JetpackFixes", "JetpackFixes removes the random explosions the warning warns about; different approach."),
    ("dopadream/BarberMaterialTweaks", "ButteryStancakes/BarberFixes", "Overlap on Barber fixes, not clear BarberFixes covers the materials."),
    ("SalakStudios/BetterShotgunShells", "MegaPiggy/BuyableShotgunShells", "Both sell shells; BetterShotgunShells also spawns them on T3 moons."),
    ("Renegades/WalkieUse", "FlipMods/ReservedWalkieSlot", "The slot also gives a talk key, but WalkieUse works without the reserved slots."),
    ("Renegades/FlashlightToggle", "FlipMods/ReservedFlashlightSlot", "The slot also gives a toggle key, but FlashlightToggle works without the reserved slots."),
    ("iyeq/IyeQs_Coroner_Edit", "EliteMasterEric/Coroner", "An edit of Coroner with modded-monster messages; Coroner now has an API and integration mods."),
    ("DiFFoZ/CompanyCruiserFix", "DiggC/CruiserImproved", "Not checked that CruiserImproved fixes the dropship error on custom moons."),
    ("Fudoki/SCPSL_ESCAPE_MELTDOWN", "sapphlre/SCPSecretLaboratoryEscapeMusic", "Same idea (SCP:SL escape music), different takes: taste."),
]

# Known groups of mods for the same fix or job, for `candidates` (any section).
GROUPS = [
    ["atg/FreeJester", "AriDev/JesterFree", "Mugen/FreeJesterPlus"],
    ["Badham_Mods/SCPFoundationDungeon", "Entity378/SCPFoundationDungeonPatched", "TamTeam/SCPFoundationDungeonFork"],
    ["taffyko/BetterSprayPaint", "Aspect/BetterSprayPaint_v80Fix", "MINE9289/BetterSprayPaintForkColors"],
    ["PixL/KeepFurniture", "ButteryStancakes/KeepUnlocks"],
    ["gugger/LegacyDunGenFix", "Zaggy1024/DunGenReferenceFixer"],
    ["Hamunii/JetpackWarning", "ButteryStancakes/JetpackFixes"],
    ["ButteryStancakes/VentSpawnFix", "ButteryStancakes/SpawnCycleFixes"],
]

HERS = {"in-pack", "partial"}
STOP = set("""a an the and or of to in on for with without from by is are be it its this that you your their they
them as at can will mod mods adds add added lets makes make game lethal company v81 v80 v70 v50 v49 v45 config
configurable more new also all any into when which not no so up out just only now has have like some one each
other than then there these those what who how all players player""".split())

def words(s):
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s or "")
    return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2]

def rule_ok(old, new):
    return new.get("last_updated", "") > old.get("last_updated", "") and new.get("downloads", 0) > old.get("downloads", 0)

def blocked(old, new):
    """Why a pair can't be marked automatically, or None."""
    if old.get("ours_mod") or new.get("ours_mod"): return "one of ours"
    if old["status"] in HERS: return f"status {old['status']} (hers)"
    if new.get("broken_v81") or new.get("broken_via"): return "the newer one is broken on v81"
    if new.get("deprecated") or "deprecated" in new.get("tags", []): return "the newer one is deprecated"
    if new.get("superseded_by"): return "the newer one is itself superseded"
    if not rule_ok(old, new): return "fails the rule (newer AND more downloads)"
    return None

def load():
    return json.load(open("data/mods.json", encoding="utf-8"))

def candidates(d, top):
    mods = [m for m in d["mods"] if not m.get("ours_mod") and not m.get("superseded_by")]
    decided = {o for o, _, _ in DECISIONS + BORDERLINE}   # reviewed already
    docs = {m["id"]: words(m["name"]) * 3 + words(m.get("description", "")) for m in mods}
    df = collections.Counter(w for t in docs.values() for w in set(t))
    n = len(docs)
    def vec(t):
        c = collections.Counter(t); v = {w: k * math.log(n / df[w]) for w, k in c.items()}
        z = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / z for w, x in v.items()}
    vs = {k: vec(t) for k, t in docs.items()}
    out = []
    by_sec = collections.defaultdict(list)
    for m in mods: by_sec[(m["section"], m.get("subsection"))].append(m)
    for grp in by_sec.values():
        for i, a in enumerate(grp):
            for b in grp[i + 1:]:
                s = sum(x * vs[b["id"]].get(w, 0) for w, x in vs[a["id"]].items())
                if s < 0.25: continue
                old, new = (a, b) if rule_ok(a, b) else (b, a) if rule_ok(b, a) else (None, None)
                if not old or old["id"] in decided: continue
                out.append((s, old, new))
    byid = {m["id"]: m for m in d["mods"]}
    for g in GROUPS:
        ms = [byid[i] for i in g if i in byid]
        for a in ms:
            for b in ms:
                if a is not b and rule_ok(a, b) and a["id"] not in decided: out.append((1.0, a, b))
    out.sort(key=lambda x: -x[0])
    for s, o, nw in out[:top]:
        why = blocked(o, nw)
        print(f"{s:.2f} [{o['section']}] {o['id']} ({o['downloads']}, {o['last_updated']}, {o['status']}) -> "
              f"{nw['id']} ({nw['downloads']}, {nw['last_updated']}, {nw['status']}){'  BLOCKED: ' + why if why else ''}")
        print(f"      old: {o.get('description', '')[:110]}\n      new: {nw.get('description', '')[:110]}")

def apply(d):
    byid = {m["id"]: m for m in d["mods"]}
    want, problems = {}, []
    for old, new, why in DECISIONS:
        if old not in byid or new not in byid: problems.append(f"{old} -> {new}: not on the list"); continue
        b = blocked(byid[old], byid[new])
        if b: problems.append(f"{old} -> {new}: {b}"); continue
        want[old] = (new, why)
    marked = cleared = 0
    for m in d["mods"]:
        if m["id"] in want:
            m["superseded_by"], m["superseded_why"] = want[m["id"]]; marked += 1
        elif "superseded_why" in m:   # made by this tool earlier, no longer decided
            m.pop("superseded_by", None); m.pop("superseded_why", None); cleared += 1
    json.dump(d, open("data/mods.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    print(f"marked {marked}, cleared {cleared}; superseded in all: {sum(bool(m.get('superseded_by')) for m in d['mods'])}")
    for p in problems: print("NOT MARKED:", p)

if __name__ == "__main__":
    a = sys.argv[1:] or ["apply"]
    if a[0] == "candidates": candidates(load(), int(a[1]) if len(a) > 1 else 80)
    elif a[0] == "apply": apply(load())
    else: sys.exit(__doc__)
