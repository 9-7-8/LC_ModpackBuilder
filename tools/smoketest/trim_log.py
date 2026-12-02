"""python -I tools/smoketest/trim_log.py <LogOutput.log> [keep]   (added 2026-12-02)
Shrinks a log with an exception repeated thousands of times, in place, so it fits on GitHub: each identical log entry
(the line plus its stack trace) is kept the first <keep> times (default 5), later copies are dropped, and a table at
the end says how many copies of which entry were dropped. Nothing else changes. Prints the sizes before and after."""
import os, re, sys

path = sys.argv[1]
keep = int(sys.argv[2]) if len(sys.argv) > 2 else 5
before = os.path.getsize(path)
lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
entries, cur = [], []
for l in lines:
    if re.match(r"^\[(Info|Debug|Message|Warning|Error|Fatal)\s*:", l) and cur:
        entries.append(cur); cur = []
    cur.append(l)
if cur: entries.append(cur)
seen, dropped, out = {}, {}, []
for e in entries:
    key = "\n".join(e).strip()
    n = seen.get(key, 0) + 1; seen[key] = n
    if n <= keep: out.extend(e)
    else: dropped[key] = dropped.get(key, 0) + 1
if dropped:
    out.append("")
    out.append(f"=== trim_log.py: identical entries after the first {keep} copies were removed to keep this file small ===")
    for key, n in sorted(dropped.items(), key=lambda kv: -kv[1]):
        out.append(f"{n} more copies of: {key.splitlines()[0][:200]}")
open(path, "w", encoding="utf-8", newline="").write("\n".join(out))
print(f"{os.path.basename(path)}: {before // 1024} KB -> {os.path.getsize(path) // 1024} KB, {sum(dropped.values())} entries dropped")
