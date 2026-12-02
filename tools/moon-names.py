"""python -I tools/moon-names.py <work dir>
For every mod in the "moons" section: downloads its zip into <work dir> (one at a time, deleted after), opens every Unity
bundle in it with UnityPy and collects the PlanetName of each SelectableLevel (the name the game shows, like "41 Experimentation").
Writes data/moon-names.json: {"Namespace/Name": ["57 Harbringer", ...]}. Mods already in that file are skipped, so it can resume.
Reads only; nothing from the zips is run."""
import io, json, os, shutil, sys, urllib.request, zipfile
import UnityPy

work = sys.argv[1]
UA = {"User-Agent": "mod-list-script"}
OUT = "data/moon-names.json"
names = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
d = json.load(open("data/mods.json", encoding="utf-8"))
moons = [m for m in d["mods"] if m["section"] == "moons" and m["id"] not in names][: int(sys.argv[2]) if len(sys.argv) > 2 else None]
print(len(moons), "to do", flush=True)

def planets(blob):
    found = []
    env = UnityPy.load(blob)
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        try:
            tree = obj.read_typetree()
        except Exception:
            continue
        pn = tree.get("PlanetName") if isinstance(tree, dict) else None
        if isinstance(pn, str) and pn.strip() and "sceneName" in tree:
            found.append(pn.strip())
    return found

for i, m in enumerate(moons, 1):
    ns, nm = m["namespace"], m["name"]
    got = []
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://thunderstore.io/api/experimental/package/{ns}/{nm}/", headers=UA), timeout=60) as r:
            url = json.load(r)["latest"]["download_url"]
        zpath = os.path.join(work, "mod.zip")
        with urllib.request.urlopen(urllib.request.Request(url.rstrip("/") + "/", headers=UA), timeout=600) as r, open(zpath, "wb") as f:
            shutil.copyfileobj(r, f)
        with zipfile.ZipFile(zpath) as z:
            for info in z.infolist():
                if info.file_size < 1024:
                    continue
                with z.open(info) as f:
                    if f.read(8) != b"UnityFS\0":
                        continue
                try:
                    got += planets(z.read(info))
                except Exception as e:
                    print("   bundle error", info.filename, type(e).__name__, flush=True)
        os.remove(zpath)
    except Exception as e:
        print("FAILED", m["id"], type(e).__name__, e, flush=True)
        continue
    names[m["id"]] = sorted(set(got))
    print(f"{i}/{len(moons)} {m['id']}: {names[m['id']]}", flush=True)
    json.dump(names, open(OUT, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False, sort_keys=True)
