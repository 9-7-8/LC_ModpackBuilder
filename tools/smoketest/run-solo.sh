#!/bin/sh
# Usage: sh tools/smoketest/run-solo.sh Namespace-Name [...]
# For each mod: builds profile MB-Solo-<Name> (that mod + its dependencies, latest versions) if missing, runs the smoke test,
# and saves mb-smoke.txt + LogOutput.log to tests/runs/<date>-<Name>/ (gitignored: logs carry local paths).
HERE="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$HERE/../.." && pwd)"
DL="${TMPDIR:-/tmp}/mb-dl"
ROOT="$APPDATA/Thunderstore Mod Manager/DataFolder/LethalCompany/profiles"
for MOD in "$@"; do
  NAME="${MOD#*-}"; P="MB-Solo-$NAME"
  if [ ! -d "$ROOT/$P" ]; then
    echo "$MOD" > "$HERE/solo.txt"
    python -I "$REPO/../lethal-company/tools/build_profile.py" "$P" "$HERE/solo.txt" "$DL" | grep -E "^(RESOLVED|DONE|FAIL)"
  fi
  echo "== $MOD"
  MB_NO_CORE=1 sh "$HERE/run.sh" "$P"   # a broken-on-v81 check is the mod + its dependencies only (no Core essentials)
  OUT="$REPO/tests/runs/$(date +%Y-%m-%d)-$NAME"; mkdir -p "$OUT"
  cp "$ROOT/$P/BepInEx/mb-smoke.txt" "$ROOT/$P/BepInEx/LogOutput.log" "$ROOT/$P/mods.yml" "$OUT/" 2>/dev/null
  rm -rf "$ROOT/$P" "$DL"   # the laptop has little disk: never leave test profiles or downloads behind
  sleep 10
done
