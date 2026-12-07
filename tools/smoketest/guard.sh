# Source this from a bash test launcher, then call guard_begin before the first game start.
# It snapshots the shared save folder (settings LCGeneralSaveData, saves, mods' files) and puts every changed or deleted
# file back when the script exits, also on an error or Ctrl+C (trap). If the script is killed outright, the next guarded
# run restores the leftover snapshot first. See save_guard.py. MB_NO_GUARD=1 skips it (never for runs before she plays).
SAVE_GUARD_PY="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/save_guard.py"
SAVE_GUARD_SNAP=""

guard_end() {
  [ -n "$SAVE_GUARD_SNAP" ] || return 0
  python -I "$(cygpath -w "$SAVE_GUARD_PY")" end "$SAVE_GUARD_SNAP" || echo "save_guard: could NOT put the player's files back; check LCGeneralSaveData by hand"
  SAVE_GUARD_SNAP=""
}

guard_begin() {
  [ "${MB_NO_GUARD:-0}" = 1 ] && { echo "save_guard: skipped (MB_NO_GUARD=1)"; return 0; }
  local owner
  owner="$(cat /proc/$$/winpid 2>/dev/null || echo $$)"
  SAVE_GUARD_SNAP="$(python -I "$(cygpath -w "$SAVE_GUARD_PY")" begin "$owner")" || { echo "save_guard: no snapshot, not starting."; return 1; }
  [ "$SAVE_GUARD_SNAP" = nested ] && SAVE_GUARD_SNAP=""
  trap 'guard_end' EXIT
  trap 'exit 130' INT TERM
  return 0
}
