"""python -I tools/smoketest/publish_lan.py <run dir> <dest test-logs dir> <Mod display name> <MP- profile> [notes file]   (added 2026-12-02)
Copies one lan.py run into <dest>/<date>-automated-2client-lan/ (host-/client- LogOutput.log and mb-smoke.txt), scrubs them
(scrub.py), and writes summary.md: the profile's mods and versions, game version, what was checked, result, exceptions.
A notes file (markdown) is pasted in under "Notes" (per-mod observations written by hand)."""
import json, os, re, shutil, subprocess, sys, time, glob

run, dest, mod, profile = sys.argv[1:5]
notes = open(sys.argv[5], encoding="utf-8").read().strip() if len(sys.argv) > 5 else ""
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.environ["APPDATA"], "Thunderstore Mod Manager", "DataFolder", "LethalCompany", "profiles")
date = time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(os.path.join(run, "host-mb-smoke.txt"))))
out = os.path.join(dest, f"{date}-automated-2client-lan" + os.environ.get("MB_LAN_SUFFIX", ""))   # e.g. -combined-pack
os.makedirs(out, exist_ok=True)
files = []
for f in ("host-LogOutput.log", "client-LogOutput.log", "host-mb-smoke.txt", "client-mb-smoke.txt"):
    if os.path.exists(os.path.join(run, f)):
        shutil.copy2(os.path.join(run, f), os.path.join(out, f)); files.append(os.path.join(out, f))
print(subprocess.run([sys.executable, "-I", os.path.join(HERE, "scrub.py")] + files, capture_output=True, text=True).stdout)
trimmed = []
for f in files:
    if f.endswith(".log") and os.path.getsize(f) > 5 * 1024 * 1024:
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "trim_log.py"), f], capture_output=True, text=True).stdout.strip()
        print(r); trimmed.append(r)

def read(f):
    try: return open(os.path.join(out, f), encoding="utf-8", errors="replace").read()
    except FileNotFoundError: return ""
host, client = read("host-mb-smoke.txt"), read("client-mb-smoke.txt")

# mod list from the profile's manifests
mods = []
for kind in ("plugins", "patchers"):
    for d in sorted(glob.glob(os.path.join(ROOT, profile, "BepInEx", kind, "*"))):
        m = os.path.join(d, "manifest.json")
        if os.path.basename(d) == "ModpackBuilderSmokeTest": continue
        if os.path.exists(m):
            j = json.load(open(m, encoding="utf-8-sig"))
            ns = os.path.basename(d).split("-", 1)[0] + "-" if "-" in os.path.basename(d) else ""   # hand-copied folders have no namespace
            line = f"- {ns}{j['name']} {j['version_number']}" + (" (patcher)" if kind == "patchers" else "")
            if line not in mods and f"- {ns}{j['name']} {j['version_number']} (patcher)" not in mods: mods.append(line)
bep = re.search(r"BepInEx (5\.\d+\.\d+(?:\.\d+)?)", read("host-LogOutput.log"))
game = re.search(r"FACT game_version = (\d+)", host)

def head(t): return (t.splitlines() or ["(no result)"])[0]
def counts(t): return (t.splitlines() + ["", ""])[1]
def steps(t):
    s = t.split("\n\n", 1)[1] if "\n\n" in t else ""
    return s.split("\n--- ")[0].strip()

def exceptions(t):
    body = t.split("--- errors and exceptions ---", 1)[1] if "--- errors and exceptions ---" in t else ""
    groups = {}
    for m in re.finditer(r"^\[([^\]]*)\] (Exception|Error|Assert): (.*)$", body, re.M):
        key = (m.group(2), m.group(3)[:200])
        groups.setdefault(key, [0, m.group(1)])[0] += 1
    return [f"- {n}x {kind} (first during '{phase}'): `{msg.replace('`', chr(39))}`" for (kind, msg), (n, phase) in sorted(groups.items(), key=lambda kv: -kv[1][0])]

compare = open(os.path.join(run, "compare.txt"), encoding="utf-8").read().strip() if os.path.exists(os.path.join(run, "compare.txt")) else "(no compare.txt)"
diffs = sum(1 for l in compare.splitlines() if l.startswith("DIFFERENT"))
ok = head(host).startswith("DONE") and head(client).startswith("DONE") and "FAIL" not in steps(host) + steps(client) and diffs == 0
result = "PASS" if ok else "PROBLEMS (see below)"

eh, ec = exceptions(host), exceptions(client)
summary = f"""# {mod}: automated two-client LAN check, {date}

**This is an automated check, not human play.** Two copies of Lethal Company ran on one PC, connected over LAN
(127.0.0.1), each driven by the Modpack Builder smoke-test plugin (`tools/smoketest` in LC_ModpackBuilder; test profiles only,
never part of a release). It catches basic multiplayer errors before a real two-player session; it doesn't replace one.

## Setup
- Game: Lethal Company v81 (the game's internal version number: {game.group(1) if game else '?'}), BepInEx {bep.group(1) if bep else '?'}, LAN mode, no Steam
- Two profile copies (host and client), so each has its own config and log. Mods in the profile:
{chr(10).join(mods)}
- Plus `ModpackBuilderSmokeTest` (the driver, test profiles only).

## What was checked
- Host: hosts a LAN lobby, waits for the client, lands, moves to the nearest scrap item, picks it up, carries it to the ship, drops it, pulls the lever.
- Client: joins 127.0.0.1:7777, follows along, dies on the moon (spectates), is alive again in orbit, leaves.
- Both record the same facts at the same moments (moon, map seed, players, scrap count and value on the moon, scrap in the ship,
  items, enemies, credits, mod objects where counted) and every error and exception their game logged.

## Result: {result}
- Host: {head(host)}, {counts(host)}
- Client: {head(client)}, {counts(client)}
- Host and client facts that differ: {diffs}

### Host steps
```
{steps(host)}
```

### Client steps
```
{steps(client)}
```

### Host vs client
```
{compare}
```

## Exceptions and errors
Host:
{chr(10).join(eh) if eh else '- none'}

Client:
{chr(10).join(ec) if ec else '- none'}
{('## Notes' + chr(10) + notes + chr(10)) if notes else ''}
## Files
- `host-LogOutput.log`, `client-LogOutput.log`: BepInEx logs. `host-mb-smoke.txt`, `client-mb-smoke.txt`: the driver's steps, facts and errors.
- Logs are scrubbed: the user folder is `%USERPROFILE%`, players are "Host" and "Client".
{chr(10).join('- Too big for GitHub, so repeated identical entries were cut after 5 copies (counts at the end of the file): ' + t for t in trimmed)}
"""
open(os.path.join(out, "summary.md"), "w", encoding="utf-8", newline="\n").write(summary)
print("wrote", out, "result:", result)
