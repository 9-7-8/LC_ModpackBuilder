"""Keeps the player's real game files safe during a test run (queue 2026-12-07: after test runs her settings had look
sensitivity 0, volume 0, mic off and LAN mode). Every profile, test or real, shares one save folder:
%USERPROFILE%\\AppData\\LocalLow\\ZeekerssRBLX\\Lethal Company (settings LCGeneralSaveData, saves, mods' files).

    python -I save_guard.py begin <owner pid>    snapshot the folder (prints the snapshot path)
    python -I save_guard.py end <snapshot>       wait for the game to close, put back every changed or deleted file, check
    python -I save_guard.py selftest             tests this script in a temporary folder

Bash launchers use guard.sh (guard_begin / guard_end with a trap); lan.py imports this module.

Snapshots live in %LOCALAPPDATA%\\Temp\\lc-save-guard\\<owner pid>-<time>. If a run is killed before it can put files back
(e.g. the low-memory reaper), the next begin finds the snapshot, sees its owner is gone and restores it first.
If a snapshot's owner is still running (a guarded script calling another guarded launcher), begin does nothing and prints
"nested": the outer run restores at its end. New files are listed but never deleted; the game's logs are left alone."""
import ctypes
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time

LOGS = {'Player.log', 'Player-prev.log'}
GAME = 'Lethal Company.exe'


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def real_saves():
    return os.path.join(os.path.dirname(os.environ['LOCALAPPDATA']), 'LocalLow', 'ZeekerssRBLX', 'Lethal Company')


def guard_root():
    return os.path.join(os.environ['LOCALAPPDATA'], 'Temp', 'lc-save-guard')


def hashes(folder):
    found = {}
    for root, _, names in os.walk(folder):
        for n in names:
            path = os.path.join(root, n)
            rel = os.path.relpath(path, folder)
            if rel in LOGS:
                continue
            with open(path, 'rb') as f:
                found[rel] = hashlib.sha256(f.read()).hexdigest()
    return found


def alive(pid):
    if pid <= 0:
        return False
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    code = ctypes.c_ulong()
    ok = k.GetExitCodeProcess(h, ctypes.byref(code))
    k.CloseHandle(h)
    return bool(ok) and code.value == 259  # STILL_ACTIVE


def game_running():
    out = subprocess.run(['tasklist', '/FI', f'IMAGENAME eq {GAME}', '/NH'], capture_output=True, text=True).stdout
    return GAME.lower() in out.lower()


def wait_for_game(seconds=180):
    end = time.time() + seconds
    while game_running():
        if time.time() > end:
            return False
        time.sleep(2)
    time.sleep(2)  # let the game finish writing files
    return True


def snapshot(saves, snap):
    shutil.copytree(saves, snap)
    a, b = hashes(saves), hashes(snap)
    if not a or a != b:
        shutil.rmtree(snap, ignore_errors=True)
        return "the copy doesn't match"
    return None


def restore(saves, snap):
    was, now = hashes(snap), hashes(saves)
    if not was:
        return 'the snapshot is empty'
    changed = sorted(n for n in was if now.get(n) != was[n])
    for n in changed:
        log('save_guard: putting back', n, '(deleted)' if n not in now else '(changed)')
        target = os.path.join(saves, n)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(os.path.join(snap, n), target)
    for n in sorted(set(now) - set(was)):
        log('save_guard: new file left there:', n)
    end = hashes(saves)
    wrong = [n for n in was if end.get(n) != was[n]]
    if wrong:
        return 'these still do not match: ' + ', '.join(wrong)
    log(f"save_guard: all {len(was)} of the player's files match the snapshot ({len(changed)} put back)")
    return None


def owner_of(name):
    try:
        return int(name.split('-', 1)[0])
    except ValueError:
        return -1


def begin(owner, saves=None, root=None):
    """Returns (snapshot path or 'nested', problem or None)."""
    saves, root = saves or real_saves(), root or guard_root()
    os.makedirs(root, exist_ok=True)
    for name in sorted(os.listdir(root), key=lambda n: os.path.getmtime(os.path.join(root, n))):
        snap = os.path.join(root, name)
        if alive(owner_of(name)):
            log(f'save_guard: nested inside run {owner_of(name)}; it puts the files back at its end')
            return 'nested', None
        if game_running():
            return None, f'a leftover snapshot ({name}) exists and the game is running; close it first'
        log(f'save_guard: leftover snapshot {name} from a run that was stopped; putting its files back first')
        problem = restore(saves, snap)
        if problem:
            return None, 'leftover snapshot: ' + problem
        shutil.rmtree(snap)
    if game_running():
        return None, 'the game is running; close it before a test'
    snap = os.path.join(root, f'{owner}-{time.strftime("%Y%m%d-%H%M%S")}')
    problem = snapshot(saves, snap)
    if problem:
        return None, problem
    log(f'save_guard: snapshot taken ({len(hashes(snap))} files)')
    return snap, None


def end(snap, saves=None):
    if not snap or snap == 'nested':
        return None
    saves = saves or real_saves()
    if not os.path.isdir(snap):
        return 'there is no snapshot at ' + snap
    if not wait_for_game():
        return f'the game is still running; snapshot kept at {snap} (the next begin restores it)'
    problem = restore(saves, snap)
    if problem:
        return problem + f' (snapshot kept at {snap})'
    shutil.rmtree(snap)
    return None


def selftest():
    top = tempfile.mkdtemp()
    failed = 0

    def check(name, ok):
        nonlocal failed
        print('pass' if ok else 'FAIL', name)
        failed += not ok

    def write(path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            f.write(text)

    def read(path):
        with open(path) as f:
            return f.read()

    global game_running, wait_for_game
    real_running, real_wait = game_running, wait_for_game
    game_running = lambda: False
    wait_for_game = lambda seconds=0: True
    try:
        saves, root = os.path.join(top, 'saves'), os.path.join(top, 'guard')
        for name, text in (('LCGeneralSaveData', 'sens 10'), ('LCSaveFile1', 'one'), (os.path.join('Mod', 'a.json'), 'mod'), ('Player.log', 'old log')):
            write(os.path.join(saves, name), text)
        snap, p = begin(os.getpid(), saves, root)
        check('takes a snapshot', p is None and snap and os.path.isdir(snap))
        nested, p = begin(12345678, saves, root)
        check('a second begin while the owner lives is nested', nested == 'nested' and p is None)
        write(os.path.join(saves, 'LCGeneralSaveData'), 'sens 0')
        os.remove(os.path.join(saves, 'Mod', 'a.json'))
        write(os.path.join(saves, 'New'), 'new')
        write(os.path.join(saves, 'Player.log'), 'new log')
        check('nested end does nothing', end('nested', saves) is None and read(os.path.join(saves, 'LCGeneralSaveData')) == 'sens 0')
        check('end puts files back without an error', end(snap, saves) is None)
        check('a changed file is put back', read(os.path.join(saves, 'LCGeneralSaveData')) == 'sens 10')
        check('a deleted file is put back', read(os.path.join(saves, 'Mod', 'a.json')) == 'mod')
        check('a new file is left there', read(os.path.join(saves, 'New')) == 'new')
        check("the game's log isn't put back", read(os.path.join(saves, 'Player.log')) == 'new log')
        check('the snapshot is removed after', not os.listdir(root))
        # killed run: snapshot left behind by a dead owner
        dead = os.path.join(root, '4-20000101-000000')
        snapshot(saves, dead)
        write(os.path.join(saves, 'LCGeneralSaveData'), 'sens 0')
        snap2, p = begin(os.getpid(), saves, root)
        check("a dead run's snapshot is restored first", p is None and read(os.path.join(saves, 'LCGeneralSaveData')) == 'sens 10')
        check('and removed', not os.path.exists(dead))
        end(snap2, saves)
        check('a missing snapshot is an error', end(os.path.join(top, 'none'), saves) is not None)
    finally:
        game_running, wait_for_game = real_running, real_wait
        shutil.rmtree(top)
    print('ALL PASSED' if not failed else f'{failed} FAILED')
    return 'its own tests failed' if failed else None


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else ''
    problem = None
    if what == 'selftest':
        problem = selftest()
    elif what == 'begin' and len(sys.argv) == 3:
        snap, problem = begin(int(sys.argv[2]))
        if snap:
            print(snap)
    elif what == 'end' and len(sys.argv) == 3:
        problem = end(sys.argv[2])
    else:
        problem = 'use begin <owner pid>, end <snapshot> or selftest'
    if problem:
        print('save_guard FAILED:', problem, file=sys.stderr)
        sys.exit(1)
