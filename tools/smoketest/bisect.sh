#!/bin/sh
# Usage: sh tools/smoketest/bisect.sh <mods.txt> <log pattern>
# Halves the list until one mod is left whose run still logs <pattern> (assumes one culprit).
# Each step builds a fresh MB-Bisect profile and runs the smoke test on it.
HERE="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$HERE/../.." && pwd)"
LIST="$1"; PAT="$2"
ROOT="$APPDATA/Thunderstore Mod Manager/DataFolder/LethalCompany/profiles"
DL="${TMPDIR:-/tmp}/mb-dl"
cp "$LIST" "$HERE/bisect-cur.txt"
while [ "$(wc -l < "$HERE/bisect-cur.txt")" -gt 1 ]; do
  n=$(wc -l < "$HERE/bisect-cur.txt"); h=$(( (n + 1) / 2 ))
  head -n $h "$HERE/bisect-cur.txt" > "$HERE/bisect-a.txt"; tail -n +$((h + 1)) "$HERE/bisect-cur.txt" > "$HERE/bisect-b.txt"
  rm -rf "$ROOT/MB-Bisect"
  python -I "$REPO/../lethal-company/tools/build_profile.py" MB-Bisect "$HERE/bisect-a.txt" "$DL" | grep -E "^(DONE|FAIL)"
  MB_NO_CORE=1 MB_MIN_FREE=${MB_MIN_FREE:-4800} sh "$HERE/run.sh" MB-Bisect | sed -n 3p
  c=$(grep -c "$PAT" "$ROOT/MB-Bisect/BepInEx/LogOutput.log")
  echo "first $h of $n: $c matches"
  if [ "$c" -gt 0 ]; then cp "$HERE/bisect-a.txt" "$HERE/bisect-cur.txt"; else cp "$HERE/bisect-b.txt" "$HERE/bisect-cur.txt"; fi
  sleep 10
done
echo "CULPRIT: $(cat "$HERE/bisect-cur.txt")"
