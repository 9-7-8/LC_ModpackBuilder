"""python -I tools/fetch-sizes.py
Writes data/packages.json: for every listed mod and everything it depends on (all the way down), the latest version's
zip size in bytes (Content-Length of its download) and its dependencies. The page uses it to estimate how big a picked modpack is.
Zip size, not unpacked size: most of a mod's weight is asset bundles, which barely compress, so it's close.
Our own mods come from their GitHub releases (rows with `github_repo`): their entries are written by add-our-mods.py and
kept as they are here; only their dependencies are fetched."""
import json, os, urllib.request, concurrent.futures as cf, time

UA = {"User-Agent": "mod-list-script"}
d = json.load(open("data/mods.json", encoding="utf-8"))
old = json.load(open("data/packages.json", encoding="utf-8")) if os.path.exists("data/packages.json") else {}
out = {m["id"].replace("/", "-", 1): old[m["id"].replace("/", "-", 1)] for m in d["mods"] if m.get("github_repo") and m["id"].replace("/", "-", 1) in old}

def get(key):
    ns, nm = key.split("-", 1)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"https://thunderstore.io/api/experimental/package/{ns}/{nm}/", headers=UA), timeout=60) as r:
                pkg = json.load(r)
            v = pkg["latest"]
            req = urllib.request.Request(v["download_url"].rstrip("/") + "/", headers=UA, method="HEAD")
            with urllib.request.urlopen(req, timeout=60) as h:   # follows the redirect to the CDN
                size = int(h.headers.get("Content-Length") or 0)
            return key, {"size": size, "version": v["version_number"], "created": pkg.get("date_created", "")[:10],
                         "updated": pkg.get("date_updated", "")[:10], "downloads": pkg.get("total_downloads", 0),
                         "deprecated": pkg.get("is_deprecated", False), "description": v.get("description", ""), "icon": v.get("icon", ""),
                         "deps": [x.rsplit("-", 1)[0] for x in v["dependencies"]]}
        except Exception as e:
            err = e; time.sleep(2 + attempt * 3)
    print("FAILED", key, err)
    return key, None

todo = {x.replace("/", "-", 1) for m in d["mods"] for x in [m["id"], *m.get("auto_add", []), *([m["install_instead"]] if m.get("install_instead") else [])]} | {"BepInEx-BepInExPack"}
todo = (todo | {dep for v in out.values() for dep in v["deps"]}) - set(out)
with cf.ThreadPoolExecutor(6) as pool:
    while todo:
        for key, info in pool.map(get, sorted(todo)):
            out[key] = info or {"size": 0, "version": "?", "deps": []}
        todo = {dep for v in out.values() for dep in v["deps"]} - set(out)
json.dump(out, open("data/packages.json", "w", encoding="utf-8", newline="\n"), separators=(",", ":"), sort_keys=True)
print(len(out), "packages,", round(sum(v["size"] for v in out.values()) / 1e9, 2), "GB in all")
