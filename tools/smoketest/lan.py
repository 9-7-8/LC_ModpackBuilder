"""Two-client LAN smoke test on one PC (added 2026-12-02). Test profiles only: every profile used here is called MP-something.

  python -I tools/smoketest/lan.py build MP-<Mod> <release.zip> [more.zip ...] [--also Ns-Name ...]
      Builds a fresh profile: the BepInExPack base and the zips' Thunderstore dependencies (latest, via
      lethal-company/tools/build_profile.py), then the local release zips themselves, and any --also mods from Thunderstore.
      The Core essentials (section core in data/mods.json; every test of our mods runs with them, her rule 2026-12-05) are
      always added (since 2026-12-07; --core is still accepted); --no-core leaves them out, only for a bare control run.
      Modpack Harmonizer is GitHub-only: pass its release zip, or tools/smoketest/core.py adds the newest one from
      ../modpack-harmonizer/release. `run` checks the host profile with core.py ensure too (MB_NO_CORE=1 skips). ShipInventoryUpdated is core since
      2026-12-07: use Modpack Harmonizer 0.1.13 or newer with it (its ShipInventory chute part removes the item from the slot
      it is really in, the belt slot 50 included).
  python -I tools/smoketest/lan.py run MP-<Mod> <output dir> [game args, e.g. --mb-moon=Vow --mb-find=Jar]
      Copies MP-<Mod> to MP-<Mod>-Client (so logs and configs don't collide), starts two copies of
      "Lethal Company.exe" directly (not through Steam, which allows only one) with doorstop arguments, one with
      --mb-lan-host and one with --mb-lan-join, waits for both to finish, closes only the processes it started (by PID),
      copies host-/client- LogOutput.log and mb-smoke.txt to the output dir, and compares the two sides' FACT lines.
      --mb-late-join (2026-12-06; the profile needs a late-join mod, e.g. VeryLateCompany): the client copy is started only once
      the host has landed and its heartbeat says "waiting for the late joiner"; the client joins mid-round, checks it is in the
      round (same seed, scrap, weather, quota, ship landed) and takes off with the host.
      Two-copy scenarios (2026-12-13, queue item 33; LanScenarios.cs; lines "MBL FACT|PASS|FAIL|SKIP ..." and "MBL RESULT ..." on
      each side, in the logs and mb-smoke.txt). Each replaces the usual run:
        --mb-lan-guest-crash   after landing the client logs "ready to be killed" (heartbeat); lan.py kills its PID (taskkill /F) and
                               writes the time to the host's BepInEx/mb-guest-killed.txt; the host times how long the guest stays in the
                               lobby (about 10 s with Host Lifeline 0.2.2). The killed copy's files are kept as client1-*.
        --mb-lan-rejoin        the same crash, in orbit BEFORE the first landing (the game refuses joins once started), then the host
                               waits ("waiting for the rejoiner"); lan.py starts a fresh client copy (--mb-lan-second) that joins the
                               same lobby: no "error while joining" (Modpack Harmonizer 0.1.35). Needs LethalLevelLoader + Tomb.
        --mb-lan-desk-leaver   at the Company (Gordion unless --mb-moon= says otherwise): the client puts the host's item on the sell
                               desk, drops the sale message and leaves; the host's desk must still finish the sale, paid once (Harmonizer 0.1.35).
        --mb-lan-teamwipe      needs KeepScrap: scrap, Extermination Crew bodies, a Smart Cupboard item (SelfSortingStorage) and a Ship
                               Inventory item are counted before and after both players die (missing mods are skipped with a line);
                               the host sets Ship Inventory's [Inventory] ClearOnWipe to false for the run (the pack's value).
      MB_LAN_BUDGET=<seconds>: return after that long even if the games are still running (they keep running; their PIDs are in
      <output dir>/lan-state.json), so each call stays short (LAN runs go in foreground calls under 10 minutes, her pick 2026-12-06).
  python -I tools/smoketest/lan.py resume <output dir>
      Carries on a run that returned on MB_LAN_BUDGET: starts the late joiner if it is still due, waits, collects, compares.

How two clients work: LAN mode needs no Steam, so the exe can be started twice. Each copy loads BepInEx from its own
profile (--doorstop-target-assembly), so each writes its own LogOutput.log, config and mb-smoke.txt. The host listens on
127.0.0.1:7777 and the client joins it. Saves (LocalLow) are shared, but the client never writes one.
Her settings (LCGeneralSaveData) and saves: `run` snapshots the LocalLow folder (save_guard.py) and the end of the run (also after
`resume`) puts back every file that changed (2026-12-07: after LAN runs her look sensitivity, volume, mic and online mode were wrong).
A run stopped before its end leaves the snapshot; the next guarded run restores it once the game is closed. MB_NO_GUARD=1 skips it.

Disk caches of two Core mods (added to core 2026-12-06; the laptop's disk is tight):
- BaconMemory copies sound bundles into <profile>/BepInEx/cache/BaconMemory on first launch (up to about 1.7 GB for the friends pack, less for
  a small profile; made in the background from the main menu). It lives inside the test profile, so deleting the MP-/MB- profile
  (and its -Client copy) at clean-up removes it. The client copy never copies it (copy_ignore).
- Faster Load AssetBundles Patcher writes LZ4 copies of bundles to the GAME folder's Cache/AssetBundles
  (Steam/steamapps/common/Lethal Company/Cache), shared by every profile, her own packs too, keyed by the bundle's hash
  (metadata.json); copies unused for 7 days are deleted by the mod. Test runs of mods she also plays reuse her copies, and a
  test-only mod's copies age out. Never delete that folder at clean-up: it is her cache too."""
import json, os, re, shutil, subprocess, sys, time, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves the script's folder off sys.path
import save_guard  # her settings + saves are shared by every profile: snapshot before, put back after (2026-12-07)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.join(os.environ["APPDATA"], "Thunderstore Mod Manager", "DataFolder", "LethalCompany", "profiles")
GAME = r"C:\Program Files (x86)\Steam\steamapps\common\Lethal Company\Lethal Company.exe"
DLL = os.path.join(HERE, "bin", "Release", "netstandard2.1", "ModpackBuilderSmokeTest.dll")
BF_DLL = os.path.normpath(os.path.join(HERE, "..", "..", "..", "blame-finder", "src", "BlameFinder", "bin", "Release", "netstandard2.1", "BlameFinder.dll"))
MIN_FREE_MB = int(os.environ.get("MB_MIN_FREE", "6000"))


def check_name(p):
    if not p.startswith("MP-"): sys.exit("Only profiles called MP-something")


def lc_pids():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Lethal Company.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    return [int(m.group(1)) for m in re.finditer(r'^"Lethal Company\.exe","(\d+)"', out, re.M)]


def free_mb():
    out = subprocess.run(["powershell", "-NoProfile", "-Command", "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)"], capture_output=True, text=True).stdout
    return int(out.strip())


def install_zip(profile, zpath):
    """Lays a local release zip out the way the mod manager does (same as add_mod.py)."""
    with zipfile.ZipFile(zpath) as z:
        man = json.loads(z.read("manifest.json").decode("utf-8-sig"))
        key = "9_7_8-" + man["name"]
        tmp = os.path.join(os.environ.get("TEMP", "."), "mp-unzip", key)
        shutil.rmtree(tmp, ignore_errors=True)
        for m in z.namelist():
            if os.path.isabs(m) or ".." in m.replace("\\", "/").split("/"): sys.exit(f"bad path in zip: {m}")
        z.extractall(tmp)
    top = os.listdir(tmp); low = {t.lower(): t for t in top}
    base = os.path.join(tmp, low["bepinex"]) if "bepinex" in low else tmp
    sub = {t.lower(): t for t in os.listdir(base)}
    for kind in ("plugins", "patchers", "core"):
        if kind in sub: shutil.copytree(os.path.join(base, sub[kind]), os.path.join(profile, "BepInEx", kind, key), dirs_exist_ok=True)
    if "config" in sub: shutil.copytree(os.path.join(base, sub["config"]), os.path.join(profile, "BepInEx", "config"), dirs_exist_ok=True)
    dst = os.path.join(profile, "BepInEx", "plugins", key); os.makedirs(dst, exist_ok=True)
    for t in top:
        s = os.path.join(tmp, t)
        if os.path.isfile(s): shutil.copy2(s, dst)
        elif t.lower() not in ("bepinex", "plugins", "patchers", "config", "core"): shutil.copytree(s, os.path.join(dst, t), dirs_exist_ok=True)
    print("installed", key, man["version_number"], "(local release zip)")
    return man


def core_ids():
    """Modpack Builder's Core essentials (data/mods.json section core), as Ns-Name. BepInExPack comes with every profile;
    our own mods there (Modpack Harmonizer) come from GitHub, so pass their release zip."""
    d = json.load(open(os.path.join(REPO, "data", "mods.json"), encoding="utf-8"))
    ids = []
    for m in d["mods"]:
        if m["section"] != "core" or m["id"] == "BepInEx/BepInExPack": continue
        if m.get("github_repo"): print("core: give the release zip of", m["id"], "(GitHub only)"); continue
        ids.append(m["id"].replace("/", "-", 1))
    print("core:", len(ids), "mods from Thunderstore")
    return ids


def build(profile, args):
    check_name(profile)
    zips = [a for a in args if a.lower().endswith(".zip")]
    also = [a for a in (args[args.index("--also") + 1:] if "--also" in args else []) if a not in ("--core", "--no-core")]
    use_core = "--no-core" not in args
    if use_core: also += [c for c in core_ids() if c not in also]
    mans = [json.load(zipfile.ZipFile(z).open("manifest.json")) for z in zips]
    ours = {m["name"] for m in mans}
    deps = []
    for m in mans:
        for d in m["dependencies"]:
            ident = d.rsplit("-", 1)[0]
            if ident == "BepInEx-BepInExPack" or ident.split("-", 1)[1] in ours: continue
            if ident not in deps: deps.append(ident)
    deps += [a for a in also if a not in deps]
    lst = os.path.join(os.environ.get("TEMP", "."), f"{profile}-mods.txt")
    open(lst, "w", encoding="utf-8").write("\n".join(deps) + "\n")
    r = subprocess.run([sys.executable, "-I", os.path.join(REPO, "..", "lethal-company", "tools", "build_profile.py"), profile, lst,
                        os.path.join(os.environ.get("TEMP", "."), "mb-dl")], capture_output=True, text=True)
    print(r.stdout.strip()); print(r.stderr.strip()[-500:])
    if r.returncode != 0: sys.exit("build_profile failed")
    for z in zips: install_zip(os.path.join(ROOT, profile), z)
    if use_core: ensure_core(profile)
    else: print("*** --no-core: this profile has NO Core essentials (bare control run only) ***")


def ensure_core(profile):
    """Core essentials in every test profile (tools/smoketest/core.py); MB_NO_CORE=1 skips it, loudly."""
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "core.py"), "ensure", profile])
    if r.returncode != 0: sys.exit("Core essentials missing and could not be added: not starting.")


def facts(path):
    d = {}
    try:
        for line in open(path, encoding="utf-8", errors="replace"):
            m = re.match(r"FACT (\S+) = (.*)", line.rstrip("\n"))
            if m: d[m.group(1)] = m.group(2)
    except FileNotFoundError:
        pass
    return d


def done_file(path):
    try: return not open(path, encoding="utf-8", errors="replace").read().startswith("RUNNING")
    except FileNotFoundError: return False


def compare(out):
    h, c = facts(os.path.join(out, "host-mb-smoke.txt")), facts(os.path.join(out, "client-mb-smoke.txt"))
    lines = []
    # what both sides must agree on; enemies and credits can legitimately lag on a client, so they're listed, not judged
    # (ship state is listed too: a late joiner records its moments later, so the lever may fall between the two records)
    must = [k for k in h if k in c and re.search(r"\.(moon|seed|players|scrap_on_moon|scrap_on_moon_value|scrap_in_ship|items_total|item_names|weather|quota)$|\.objects\[", k)]
    for k in sorted(h.keys() | c.keys()):
        hv, cv = h.get(k, "-"), c.get(k, "-")
        verdict = ("SAME" if hv == cv else "DIFFERENT") if k in must else "info"
        lines.append(f"{verdict:9} {k}: host {hv} | client {cv}")
    bad = [l for l in lines if l.startswith("DIFFERENT")]
    open(os.path.join(out, "compare.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"COMPARE: {len(bad)} differences")
    return len(bad)


def copy_ignore(d, names):
    """What the client copy leaves out: the host's logs, and BaconMemory's bundle copies (BepInEx/cache/BaconMemory, up to
    ~1.7 GB; the client makes its own in the background, so copying them only costs disk)."""
    skip = {n for n in names if n.startswith("LogOutput.log") or n == "mb-smoke.txt"}
    if os.path.basename(d).lower() == "cache" and os.path.basename(os.path.dirname(d)).lower() == "bepinex" and "BaconMemory" in names:
        skip.add("BaconMemory")
    return skip


def run(profile, out, extra):
    check_name(profile)
    host_dir, client = os.path.join(ROOT, profile), profile + "-Client"
    # MB_LAN_CLIENT_PROFILE=MP-<other>: the client runs that profile as it is, instead of a copy of the host's
    # (a big pack on the client only, with a light host, when two big instances don't fit in memory; 2026-12-04)
    own_client = os.environ.get("MB_LAN_CLIENT_PROFILE")
    if own_client: check_name(own_client); client = own_client
    client_dir = os.path.join(ROOT, client)
    if not os.path.isdir(host_dir): sys.exit(f"No {profile} profile")
    if lc_pids(): sys.exit("Lethal Company is already running: not starting.")
    free = free_mb(); print("Memory available:", free, "MB")
    if free < MIN_FREE_MB: sys.exit(f"Not enough memory ({MIN_FREE_MB} MB needed): not starting.")
    ensure_core(profile)
    if own_client:
        if not os.path.isdir(client_dir): sys.exit(f"No {client} profile")
        ensure_core(client)
        print("client profile:", client)
    else:
        shutil.rmtree(client_dir, ignore_errors=True)
        shutil.copytree(host_dir, client_dir, ignore=copy_ignore)
    # MB_LAN_CLIENT_EXTRA=<folder>: its subfolders go into the client's plugins only (to give the two sides different mods)
    extra_dir = os.environ.get("MB_LAN_CLIENT_EXTRA")
    if extra_dir:
        for sub in os.listdir(extra_dir):
            shutil.copytree(os.path.join(extra_dir, sub), os.path.join(client_dir, "BepInEx", "plugins", sub), dirs_exist_ok=True)
            print("client only:", sub)
    # MB_LAN_CLIENT_REMOVE=a;b: paths under the client's BepInEx to delete (so the client lacks the host's settings or files)
    for rel in filter(None, os.environ.get("MB_LAN_CLIENT_REMOVE", "").split(";")):
        target = os.path.normpath(os.path.join(client_dir, "BepInEx", rel))
        if not target.startswith(os.path.join(client_dir, "BepInEx")): sys.exit(f"MB_LAN_CLIENT_REMOVE outside BepInEx: {rel}")
        if os.path.isdir(target): shutil.rmtree(target)
        elif os.path.exists(target): os.remove(target)
        print("client without:", rel)
    results = {}
    for side, d in (("host", host_dir), ("client", client_dir)):
        pdir = os.path.join(d, "BepInEx", "plugins", "ModpackBuilderSmokeTest"); os.makedirs(pdir, exist_ok=True)
        shutil.copy2(DLL, pdir)
        # Blame Finder in every mod test (her rule, 2026-12-04, widened 2026-12-05), unless already there or MB_NO_BLAME=1
        plug = os.path.join(d, "BepInEx", "plugins"); bdir = os.path.join(plug, "BlameFinderTest")
        if os.path.isdir(bdir): shutil.rmtree(bdir)
        has_bf = any("BlameFinder.dll" in fs for _, _, fs in os.walk(plug))
        nmods = len([n for n in os.listdir(plug) if n not in ("ModpackBuilderSmokeTest", "BlameFinderTest")])
        if not os.environ.get("MB_NO_BLAME") and nmods >= 1 and os.path.isfile(BF_DLL) and not has_bf:
            os.makedirs(bdir); shutil.copy2(BF_DLL, bdir); print(side, "+ Blame Finder")
        bf_rep = os.path.join(d, "BepInEx", "BlameFinder-report.txt")
        if os.path.exists(bf_rep): os.remove(bf_rep)
        res = os.path.join(d, "BepInEx", "mb-smoke.txt")
        if os.path.exists(res): os.remove(res)
        for f in ("mb-heartbeat.txt", "mb-guest-killed.txt", "mb-killed-at.txt"):   # the last two: --mb-lan-guest-crash
            hb = os.path.join(d, "BepInEx", f)
            if os.path.exists(hb): os.remove(hb)
        for f in [f for f in os.listdir(os.path.join(d, "BepInEx")) if f.startswith("mb-prefabs-")]: os.remove(os.path.join(d, "BepInEx", f))
        results[side] = res
    os.makedirs(out, exist_ok=True)
    guard = None
    if os.environ.get("MB_NO_GUARD") != "1":
        guard, problem = save_guard.begin(os.getpid())
        if problem: sys.exit("save_guard: " + problem + ": not starting.")
    state = {"guard": guard, "profile": profile, "host_dir": host_dir, "client_dir": client_dir, "results": results, "extra": extra,
             "late": "--mb-late-join" in extra, "pids": {}, "t0": time.time(), "host_end": None, "frozen": {},
             "rejoin": "--mb-lan-rejoin" in extra, "crash": "--mb-lan-guest-crash" in extra or "--mb-lan-rejoin" in extra,
             "killed": None, "second": False}
    start_side(state, "host")
    if not state["late"]:
        time.sleep(25); start_side(state, "client")
    save_state(out, state)
    wait_and_collect(out, state)


def start_side(state, side, second=False):
    d = state["host_dir"] if side == "host" else state["client_dir"]
    args = [GAME, "--doorstop-enabled", "true", "--doorstop-target-assembly", os.path.join(d, "BepInEx", "core", "BepInEx.Preloader.dll"),
            "--mb-smoke", "--mb-lan-" + ("host" if side == "host" else "join"),
            "-screen-fullscreen", "0", "-screen-width", "960", "-screen-height", "540"] + state["extra"] + (["--mb-lan-second"] if second else [])
    p = subprocess.Popen(args, cwd=os.path.dirname(GAME), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    state["pids"][side] = p.pid; print(f"started {side} (PID {p.pid})", flush=True)


def save_state(out, state):
    json.dump(state, open(os.path.join(out, "lan-state.json"), "w", encoding="utf-8"), indent=1)


def alive(pid):
    return pid is not None and pid in lc_pids()


def crash_step(out, state):
    """--mb-lan-guest-crash / --mb-lan-rejoin: kill the client once its heartbeat says "ready to be killed" and tell the host when;
    with --mb-lan-rejoin, start a fresh client copy once the host waits for it."""
    host_bep, client_bep = os.path.join(state["host_dir"], "BepInEx"), os.path.join(state["client_dir"], "BepInEx")
    def beat(bep):
        try: return open(os.path.join(bep, "mb-heartbeat.txt"), encoding="utf-8", errors="replace").read()
        except OSError: return ""
    pid = state["pids"].get("client")
    if state["killed"] is None and pid is not None:
        killed_at = None
        if "ready to be killed" in beat(client_bep) and alive(pid):
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
            killed_at = time.time()
            print(f"guest crash: killed the client (PID {pid}) at {killed_at:.3f}", flush=True)
        elif not alive(pid):   # it crashed itself (its Environment.FailFast fallback) or died some other way
            try: killed_at = float(open(os.path.join(client_bep, "mb-killed-at.txt"), encoding="utf-8").read().strip())
            except (OSError, ValueError): killed_at = time.time()
            print(f"guest crash: the client (PID {pid}) was already gone; using {killed_at:.3f}", flush=True)
        if killed_at is not None:
            state["killed"] = killed_at
            open(os.path.join(host_bep, "mb-guest-killed.txt"), "w", encoding="utf-8").write(f"{killed_at:.3f}\n")
            time.sleep(2)
            for f in ("LogOutput.log", "mb-smoke.txt", "BlameFinder-report.txt"):
                src = os.path.join(client_bep, f)
                if os.path.exists(src): shutil.copy2(src, os.path.join(out, "client1-" + f))
            save_state(out, state)
    if state.get("rejoin") and state["killed"] is not None and not state["second"] and "waiting for the rejoiner" in beat(host_bep):
        for f in ("mb-smoke.txt", "mb-heartbeat.txt", "mb-killed-at.txt", "BlameFinder-report.txt"):
            p = os.path.join(client_bep, f)
            if os.path.exists(p): os.remove(p)
        open(os.path.join(client_bep, "mb-smoke.txt"), "w", encoding="utf-8").write("RUNNING\n")
        print(f"rejoin: the host waits in orbit ({time.time() - state['t0']:.0f} s): starting a fresh client copy", flush=True)
        start_side(state, "client", second=True); state["second"] = True; save_state(out, state)


def resume(out):
    state = json.load(open(os.path.join(out, "lan-state.json"), encoding="utf-8"))
    wait_and_collect(out, state)


def wait_and_collect(out, state):
    """Waits for both sides (starting a late joiner when the host asks for it), then collects and compares. Returns early,
    leaving the games running, once MB_LAN_BUDGET seconds have passed in this call (carry on with lan.py resume)."""
    budget = int(os.environ.get("MB_LAN_BUDGET", "0")); call_start = time.time()
    results, host_dir, client_dir = state["results"], state["host_dir"], state["client_dir"]
    def out_of_budget():
        if budget and time.time() - call_start > budget:
            save_state(out, state)
            print(f"STILL RUNNING after {time.time() - state['t0']:.0f} s (this call's budget is {budget} s): carry on with lan.py resume {out}")
            return True
        return False
    if state["late"] and "client" not in state["pids"]:
        hb = os.path.join(host_dir, "BepInEx", "mb-heartbeat.txt")
        while True:
            try: last = open(hb, encoding="utf-8", errors="replace").read()
            except OSError: last = ""
            if "waiting for the late joiner" in last: break
            if not alive(state["pids"]["host"]) or done_file(results["host"]):
                print("the host stopped before it was ready for the late joiner"); break
            if time.time() - state["t0"] > 1200: print("the host never got ready for the late joiner (20 min)"); break
            if out_of_budget(): return
            time.sleep(3)
        if "waiting for the late joiner" in last:
            print(f"host landed and waiting ({time.time() - state['t0']:.0f} s): starting the late joiner", flush=True)
            free = free_mb(); print("Memory available:", free, "MB")
            start_side(state, "client"); save_state(out, state)
    def procs(): return [(side, state["pids"].get(side)) for side in ("host", "client")]

    def done(side): return done_file(results[side])
    # FROZE: a running side whose heartbeat (written every 2 s from the test plugin's Update) is older than MB_FROZE_AFTER seconds
    # has a stuck main thread: record it and close only that PID (2026-12-04, storage closet freeze)
    froze_after = int(os.environ.get("MB_FROZE_AFTER", "60"))
    frozen = state["frozen"]
    def heartbeat(side):
        f = os.path.join(host_dir if side == "host" else client_dir, "BepInEx", "mb-heartbeat.txt")
        try: return time.time() - os.path.getmtime(f), open(f, encoding="utf-8", errors="replace").read().strip()
        except (FileNotFoundError, OSError): return None, ""
    t0 = state["t0"]
    while time.time() - t0 < 1500 + (900 if state["late"] else 0) + (600 if state.get("rejoin") else 0):
        if state.get("crash"): crash_step(out, state)
        for side, pid in procs():
            if side in frozen or not alive(pid) or done(side): continue
            age, last = heartbeat(side)
            if age is not None and age > froze_after:
                frozen[side] = last
                print(f"FROZE: {side} (PID {pid}) has not ticked for {age:.0f} s; last heartbeat: {last}; closing PID {pid}")
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
        if all(done(s) or not alive(pid) for s, pid in procs()) and not (state.get("rejoin") and not state.get("second") and alive(state["pids"]["host"])): break
        if state["host_end"] is None and (done("host") or not alive(procs()[0][1])): state["host_end"] = time.time()
        if state["host_end"] and time.time() - state["host_end"] > 120: print("the host finished 2 minutes ago: stopping the wait"); break
        if out_of_budget(): return
        time.sleep(5)
    time.sleep(20)
    for side, pid in procs():
        if alive(pid):
            print(f"{side} still open: closing PID {pid}")
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    time.sleep(3)
    for side, d in (("host", host_dir), ("client", client_dir)):
        for f in [f for f in os.listdir(os.path.join(d, "BepInEx")) if f.startswith("mb-prefabs-")]:
            shutil.copy2(os.path.join(d, "BepInEx", f), os.path.join(out, f))
        for f, name in (("LogOutput.log", "LogOutput.log"), ("mb-smoke.txt", "mb-smoke.txt"), ("BlameFinder-report.txt", "BlameFinder-report.txt")):
            src = os.path.join(d, "BepInEx", f)
            if os.path.exists(src): shutil.copy2(src, os.path.join(out, f"{side}-{name}"))
        try: print(f"--- {side}:", "".join(open(results[side], encoding="utf-8", errors="replace").readlines()[:2]).strip().replace("\n", " / "))
        except FileNotFoundError: print(f"--- {side}: no result")
    with open(os.path.join(out, "frozen.txt"), "w", encoding="utf-8") as f:
        for side, last in frozen.items(): f.write(f"FROZE {side}: last heartbeat {last}\n")
    print("FROZEN:", ", ".join(f"{k} ({v})" for k, v in frozen.items()) if frozen else "none")
    guard = state.get("guard")
    if guard and guard != "nested":
        if os.path.isdir(guard):
            problem = save_guard.end(guard)
            print("save_guard:", problem or "her settings and saves are as before the run")
        else:
            print("save_guard: snapshot already restored by another guarded run")
    compare(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build": build(sys.argv[2], sys.argv[3:])
    elif cmd == "run": run(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif cmd == "resume": resume(sys.argv[2])
    elif cmd == "compare": compare(sys.argv[2])
    elif cmd == "add":   # lan.py add MP-<Mod> <zip or Ns-Name> ...: one more local zip, or a Thunderstore mod (latest; its dependencies must be there)
        check_name(sys.argv[2])
        for a in sys.argv[3:]:
            if a.lower().endswith(".zip"): install_zip(os.path.join(ROOT, sys.argv[2]), a)
            else:
                ns, nm = a.split("-", 1)
                r = subprocess.run([sys.executable, "-I", os.path.join(REPO, "..", "lethal-company", "tools", "add_mod.py"), ns, nm,
                                    os.path.join(os.environ.get("TEMP", "."), "mb-dl")], env=dict(os.environ, RND_PROFILE=sys.argv[2]), capture_output=True, text=True)
                print(r.stdout.strip() or r.stderr.strip()[-300:])
    else: sys.exit(__doc__)
