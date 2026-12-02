"""python -I tools/smoketest/swap-forks.py <profile>
Her rule (2026-12-02): test profiles never run the original LethalExpansion or LethalExpansionCore, only our v81 forks.
Removes each original's plugin folder from the profile and unpacks the fork zip (mod-forks/LethalExpansion/dist,
Core/dist) in its place, laid out the way the mod manager lays out a package."""
import glob, os, shutil, sys, zipfile

ROOT = os.path.join(os.environ["APPDATA"], "Thunderstore Mod Manager", "DataFolder", "LethalCompany", "profiles")
FORKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "mod-forks", "LethalExpansion")
SWAPS = {"HolographicWings-LethalExpansion": ("9_7_8-LethalExpansion_v81_Fork", "dist/LethalExpansion_v81_Fork-*.zip"),
         "jockie-LethalExpansionCore": ("9_7_8-LethalExpansionCore_v81_Fork", "Core/dist/LethalExpansionCore_v81_Fork-*.zip")}

plugins = os.path.join(ROOT, sys.argv[1], "BepInEx", "plugins")
if not sys.argv[1].startswith(("MB-", "MP-")): sys.exit("only MB- or MP- test profiles")
for orig, (fork, pattern) in SWAPS.items():
    if not os.path.isdir(os.path.join(plugins, orig)): continue
    zips = sorted(glob.glob(os.path.join(FORKS, pattern)))
    if not zips: sys.exit(f"no fork zip for {orig}")
    shutil.rmtree(os.path.join(plugins, orig))
    dest = os.path.join(plugins, fork)
    shutil.rmtree(dest, ignore_errors=True)
    with zipfile.ZipFile(zips[-1]) as z:
        for n in z.namelist():
            if n.endswith("/"): continue
            rel = n.split("BepInEx/plugins/", 1)[1] if n.startswith("BepInEx/plugins/") else n
            out = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "wb") as f: f.write(z.read(n))
    print(f"SWAPPED {orig} -> {os.path.basename(zips[-1])}")
