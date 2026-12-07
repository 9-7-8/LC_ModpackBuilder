#!/bin/sh
# Usage: sh tools/smoketest/run.sh <profile>   (only profiles called MB- or KEH-something, so it can never touch a real pack)
# One run: main menu, new save, land, die, ship leaves, quit. Results: <profile>/BepInEx/mb-smoke.txt and LogOutput.log.
# Core essentials are added to the profile before each run (core.py ensure; her rule 2026-12-05); MB_NO_CORE=1 skips them.
# Never runs while the game is open, or with less than 5.5 GB of memory free.
# Core essentials cache (2026-12-06): BaconMemory fills <profile>/BepInEx/cache/BaconMemory (goes when the test profile is deleted);
# Faster Load AssetBundles Patcher fills the game folder's Cache/AssetBundles, shared with her own packs: never delete it. See lan.py.
PROFILE="$1"; shift; EXTRA="$*"   # extra args go to the game, e.g. --mb-moon=CompanyBuilding --mb-find=Casino
case "$PROFILE" in MB-*|KEH-*) ;; *) echo "Only profiles called MB- or KEH-something"; exit 2;; esac
BASE="$APPDATA/Thunderstore Mod Manager/DataFolder/LethalCompany/profiles/$PROFILE"
OUT="$BASE/BepInEx/mb-smoke.txt"
STEAM="/c/Program Files (x86)/Steam/steam.exe"
running() { tasklist //FI "IMAGENAME eq Lethal Company.exe" //NH | grep -qi "lethal company"; }

if running; then echo "Lethal Company is already running: not starting."; exit 2; fi
# Her settings and saves are shared by every profile: snapshot them now, put them back when this script exits (guard.sh, 2026-12-07).
GUARD="$(dirname "$0")/guard.sh"
if [ -f "$GUARD" ]; then . "$GUARD"; guard_begin || exit 4; else echo "WARNING: $GUARD not found, so her settings file is NOT protected"; fi
[ -d "$BASE" ] || { echo "No $PROFILE profile"; exit 2; }
FREE=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d '\r')
echo "Memory available: $FREE MB"
MIN="${MB_MIN_FREE:-5500}"   # small one-mod profiles can use MB_MIN_FREE=4500
[ "$FREE" -ge "$MIN" ] || { echo "Not enough memory ($MIN MB needed): not starting."; exit 3; }
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$BASE/BepInEx/plugins/ModpackBuilderSmokeTest"
cp "$HERE/bin/Release/netstandard2.1/ModpackBuilderSmokeTest.dll" "$BASE/BepInEx/plugins/ModpackBuilderSmokeTest/" || exit 2
# Blame Finder in every mod test (her rule, 2026-12-04, widened 2026-12-05: "All mod tests need to run with my mod blame mod"), unless the profile already has it or MB_NO_BLAME=1 (only for Blame Finder's own clean run).
BF="$HERE/../../../blame-finder/src/BlameFinder/bin/Release/netstandard2.1/BlameFinder.dll"
NMODS=$(ls "$BASE/BepInEx/plugins" | grep -v -x -e ModpackBuilderSmokeTest -e BlameFinderTest | wc -l)
rm -rf "$BASE/BepInEx/plugins/BlameFinderTest"
if [ -z "$MB_NO_BLAME" ] && [ "$NMODS" -ge 1 ] && [ -f "$BF" ] && ! find "$BASE/BepInEx/plugins" -name BlameFinder.dll | grep -q .; then
  mkdir -p "$BASE/BepInEx/plugins/BlameFinderTest" && cp "$BF" "$BASE/BepInEx/plugins/BlameFinderTest/" && echo "Blame Finder added for this run"
fi
# Core essentials in every test (her rule, 2026-12-05): core.py adds whatever the profile is missing. MB_NO_CORE=1 skips it, only for
# runs that must isolate one mod (run-solo.sh and bisect.sh set it: "that mod + its dependencies only").
python -I "$HERE/core.py" ensure "$PROFILE" || { echo "Core essentials missing: not starting."; exit 2; }
rm -f "$OUT" "$BASE/BepInEx/BlameFinder-report.txt"
PRELOADER="$(cygpath -w "$BASE/BepInEx/core/BepInEx.Preloader.dll")"
echo "Starting Lethal Company ($PROFILE)..."
"$STEAM" -applaunch 1966720 --doorstop-enabled true --doorstop-target-assembly "$PRELOADER" --mb-smoke $EXTRA >/dev/null 2>&1 </dev/null &

for i in $(seq 1 90); do running && break; sleep 2; done
running || { echo "The game didn't start."; exit 1; }
for i in $(seq 1 "${MB_WAIT_STEPS:-600}"); do   # 2 s each; MB_WAIT_STEPS=900 for a --mb-moons tour
  if [ -f "$OUT" ] && ! grep -q '^RUNNING' "$OUT"; then break; fi
  running || break
  sleep 2
done
for i in $(seq 1 30); do running || break; sleep 2; done
running && echo "WARNING: the game is still open."
head -12 "$OUT" 2>/dev/null || { echo "No result (the game closed early?). See $BASE/BepInEx/LogOutput.log"; exit 1; }
[ -f "$BASE/BepInEx/BlameFinder-report.txt" ] && { echo "--- Blame Finder report: $BASE/BepInEx/BlameFinder-report.txt"; head -40 "$BASE/BepInEx/BlameFinder-report.txt"; }
