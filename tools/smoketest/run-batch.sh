#!/bin/sh
# Usage: sh tools/smoketest/run-batch.sh <Letter> [count=25]
# One oldest-untested batch: picks the list (next-batch.py) unless tools/smoketest/oldest<Letter>.txt exists, builds
# MB-Oldest-<Letter>, swaps in our LethalExpansion forks, runs the smoke test, saves the logs to
# tests/runs/<date>-oldest<Letter>/, then deletes the profile and the download cache (the disk is nearly full).
# Refuses to start with less than 6 GB free on C:.
L="$1"; N="${2:-25}"
HERE="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$HERE/../.." && pwd)"; cd "$REPO" || exit 2
ROOT="$APPDATA/Thunderstore Mod Manager/DataFolder/LethalCompany/profiles"; P="MB-Oldest-$L"; DL="${TMPDIR:-/tmp}/mb-dl"
FREE=$(df -B1M /c | tail -1 | awk '{print $4}')
[ "$FREE" -ge 6000 ] || { echo "Only $FREE MB free on C: (6000 needed): not starting."; exit 3; }
LIST="$HERE/oldest$L.txt"
[ -f "$LIST" ] || python -I "$HERE/next-batch.py" "$LIST" "$N"
# Thunderstore rate-limits (HTTP 429): rebuild from scratch after a pause, up to 4 tries; never run with mods missing
for TRY in 1 2 3 4; do
  [ -d "$ROOT/$P" ] && break
  python -I "$REPO/../lethal-company/tools/build_profile.py" "$P" "$LIST" "$DL" > "$DL.build.txt" 2>&1
  grep -E "^(RESOLVED|DONE)" "$DL.build.txt"
  grep -q "^DONE .*, 0 failed" "$DL.build.txt" && break
  echo "build try $TRY had failures; waiting 90 s"; rm -rf "$ROOT/$P"; sleep 90
done
[ -d "$ROOT/$P" ] || { echo "Could not build $P without failures."; exit 4; }
python -I "$HERE/swap-forks.py" "$P"
sh "$HERE/run.sh" "$P"
OUT="$REPO/tests/runs/$(date +%Y-%m-%d)-oldest$L"; mkdir -p "$OUT"
cp "$ROOT/$P/BepInEx/mb-smoke.txt" "$ROOT/$P/BepInEx/LogOutput.log" "$ROOT/$P/mods.yml" "$OUT/" 2>/dev/null
rm -rf "$ROOT/$P" "$DL"
echo "free now: $(df -B1M /c | tail -1 | awk '{print $4}') MB"
