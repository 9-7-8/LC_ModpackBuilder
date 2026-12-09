"""Core essentials in every test profile (her rule 2026-12-05: every test of our mods runs with Modpack Builder's Core essentials).

  python -I tools/smoketest/core.py check <profile name or folder>
      Lists the Core essentials (data/mods.json, section core) the profile is missing. Exit 0 when it has them all, 1 if not.
  python -I tools/smoketest/core.py ensure <profile name or folder>
      Adds whatever is missing, so a test can't run without them: the Thunderstore ones at their latest version with their
      dependencies (lethal-company/tools/add_to_profile.py), Modpack Harmonizer (GitHub only) from the newest release zip in the
      sibling modpack-harmonizer/release folder. Does nothing when the profile already has them all.
      MB_NO_CORE=1 skips it, only for a deliberately bare control run (e.g. "only this mod and what it needs"); it says so loudly.

Every test script calls ensure before it starts the game: modpack-builder tools/smoketest/run.sh and lan.py, and the self-test
scripts of Company R&D, Pegasus, Crew Expendable, Collider Fix and Modpack Harmonizer (each through the sibling folder, like
Blame Finder's tools/add-to-profile.sh). Only for test profiles: never point it at a real pack (they already have the set)."""
import glob, json, os, re, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
WORK = os.path.dirname(REPO)
ROOT = os.path.join(os.environ["APPDATA"], "Thunderstore Mod Manager", "DataFolder", "LethalCompany", "profiles")
# our own core mods that come from GitHub: the DLL that shows it is there, and where its release zips are
GITHUB = {"9_7_8-Modpack_Harmonizer": ("ModpackHarmonizer.dll", os.path.join(WORK, "modpack-harmonizer", "release"))}


def core():
    d = json.load(open(os.path.join(REPO, "data", "mods.json"), encoding="utf-8"))
    return [m["id"].replace("/", "-", 1) for m in d["mods"] if m["section"] == "core" and m["id"] != "BepInEx/BepInExPack"]


def folder(p):
    return p if os.path.isdir(os.path.join(p, "BepInEx")) else os.path.join(ROOT, p)


def missing(prof):
    yml = os.path.join(prof, "mods.yml")
    have = set(re.findall(r'(?m)^  name: "?([^"\r\n]+?)"?\s*$', open(yml, encoding="utf-8").read())) if os.path.exists(yml) else set()
    plugins = os.path.join(prof, "BepInEx", "plugins")
    dirs = set(os.listdir(plugins)) if os.path.isdir(plugins) else set()
    out = []
    for ident in core():
        if ident in GITHUB:
            if glob.glob(os.path.join(plugins, "**", GITHUB[ident][0]), recursive=True) and not stale(plugins, ident): continue
        elif ident in have or ident in dirs: continue
        out.append(ident)
    return out


def vkey(path):
    return [int(x) for x in re.findall(r"\d+", os.path.basename(path))]


def stale(plugins, ident):
    """True when the profile's copy (its manifest.json) is older than the newest release zip: always test the newest
    version (her rule, 2026-12-05). A self-test profile kept Modpack Harmonizer 0.1.20 after 0.1.24 was out (2026-12-08)."""
    man = os.path.join(plugins, ident, "manifest.json")
    zips = sorted(glob.glob(os.path.join(GITHUB[ident][1], "*.zip")), key=vkey)
    if not os.path.exists(man) or not zips: return False
    have = json.load(open(man, encoding="utf-8-sig")).get("version_number", "0")
    return [int(x) for x in re.findall(r"\d+", have)] < vkey(zips[-1])


def install_github(prof, ident):
    dll, rel = GITHUB[ident]
    zips = sorted(glob.glob(os.path.join(rel, "*.zip")), key=vkey)
    if not zips: return f"no release zip in {rel}"
    sys.path.insert(0, HERE)
    import lan  # its install_zip lays a release zip out the way the mod manager does
    lan.install_zip(prof, zips[-1])
    return None


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("check", "ensure"): sys.exit(__doc__)
    prof = folder(sys.argv[2])
    if not os.path.isdir(os.path.join(prof, "BepInEx")): sys.exit(f"Core essentials: no profile at {prof}")
    miss = missing(prof)
    if sys.argv[1] == "check":
        print("Core essentials: all there" if not miss else "Core essentials missing: " + ", ".join(miss))
        sys.exit(1 if miss else 0)
    if os.environ.get("MB_NO_CORE"):
        print("*** MB_NO_CORE=1: this run is WITHOUT the Core essentials (a bare control run only; her rule: every test of our mods uses them) ***")
        if miss: print("    (missing: " + ", ".join(miss) + ")")
        return
    if not miss:
        print("Core essentials: all there"); return
    print("Core essentials: adding", len(miss), "to this test profile:", ", ".join(miss))
    errors = []
    ts = [m for m in miss if m not in GITHUB]
    if ts:
        name = os.path.basename(os.path.normpath(prof))
        if os.path.normcase(os.path.join(ROOT, name)) != os.path.normcase(os.path.normpath(prof)):
            sys.exit("Core essentials: can only add mods to a profile in the mod manager's profiles folder")
        tmp = os.environ.get("TEMP", ".")
        lst = os.path.join(tmp, f"{name}-core.txt")
        open(lst, "w", encoding="utf-8").write("\n".join(ts) + "\n")
        r = subprocess.run([sys.executable, "-I", os.path.join(WORK, "lethal-company", "tools", "add_to_profile.py"), name, lst,
                            os.path.join(tmp, "mb-dl")], capture_output=True, text=True)
        print(r.stdout.strip()[-1500:])
        if r.returncode != 0: errors.append("add_to_profile.py failed: " + r.stderr.strip()[-300:])
    for m in miss:
        if m in GITHUB:
            e = install_github(prof, m)
            if e: errors.append(f"{m}: {e}")
    left = missing(prof)
    if left or errors:
        print("Core essentials NOT complete:", ", ".join(left), *errors, sep="\n  ")
        sys.exit(1)
    print("Core essentials: all there now")


if __name__ == "__main__":
    main()
