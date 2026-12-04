"""Modpack Builder pack codes (the page's Import / Copy pack code), from the command line.

python -I tools/pack-code.py encode <pack.json>     a Pack Launcher pack file -> a code (MB1....)
python -I tools/pack-code.py decode <code or file>  a code -> a Pack Launcher pack file on stdout

A code is "MB1." + base64url(deflate-raw(JSON)), JSON = {v:1, name, mods:["Author-Mod-1.2.3"], github:["owner/repo@tag"], replaces:{}}.
Same format as index.html (makeCode / readCode)."""
import base64, json, sys, zlib

def encode(o):
    raw = json.dumps(o, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(raw) + c.flush()
    return "MB1." + base64.urlsafe_b64encode(z).decode().rstrip("=")

def decode(code):
    code = "".join(code.split())
    if not code.startswith("MB1."): sys.exit("not a Modpack Builder pack code (they start with MB1.)")
    b = code[4:]; b += "=" * (-len(b) % 4)
    o = json.loads(zlib.decompress(base64.urlsafe_b64decode(b), -15).decode("utf-8"))
    if o.get("v") != 1: sys.exit("made by a newer version of the page")
    return o

def from_pack(p):
    mods, github = [], []
    for s in p.get("sources", []):
        if s.get("type") == "thunderstore": mods += s.get("mods", [])
        elif s.get("type") == "github": github += s.get("repos", [])
        else: sys.exit(f"source type {s.get('type')!r} can't go in a pack code (only thunderstore and github)")
    return {"v": 1, "name": p.get("name", ""), "mods": sorted(m for m in mods if not m.startswith("BepInEx-BepInExPack")),
            "github": github, "replaces": p.get("replaces", {})}

def to_pack(o):
    p = {"name": o.get("name") or "Modpack Builder pack", "description": "Made with Modpack Builder",
         "sources": [{"type": "thunderstore", "mods": o.get("mods", [])}]}
    if o.get("github"): p["sources"].append({"type": "github", "repos": o["github"]})
    if o.get("replaces"): p["replaces"] = o["replaces"]
    return p

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("encode", "decode"): sys.exit(__doc__)
    if sys.argv[1] == "encode":
        print(encode(from_pack(json.load(open(sys.argv[2], encoding="utf-8")))))
    else:
        arg = sys.argv[2]
        try: arg = open(arg, encoding="utf-8").read()
        except OSError: pass
        print(json.dumps(to_pack(decode(arg)), indent=2, ensure_ascii=False))
