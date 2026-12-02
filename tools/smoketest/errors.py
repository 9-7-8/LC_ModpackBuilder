"""python -I tools/smoketest/errors.py <LogOutput.log>
Groups a BepInEx log's errors by where they come from: the log source, plus the first stack frame that isn't the
game's or Unity's, so repeats collapse into one line with a count."""
import collections, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
lines = open(sys.argv[1], encoding="utf-8", errors="replace").read().split("\n")
SKIP = re.compile(r"^(UnityEngine\.|System\.|\(wrapper|Unity\.|GameNetcodeStuff\.|RoundManager|StartOfRound|HUDManager|MonoMod\.|HarmonyLib\.|BepInEx\.|DMD<|Stack trace:)")
groups, examples = collections.Counter(), {}
i = 0
while i < len(lines):
    m = re.match(r"^\[(Error|Fatal)\s*:\s*([^\]]+)\]\s*(.*)", lines[i])
    if not m:
        i += 1; continue
    source, msg = m.group(2).strip(), m.group(3).strip()
    frame, j = "", i + 1
    while j < len(lines) and not lines[j].startswith("["):
        l = lines[j].strip()
        if l and not frame and not SKIP.match(l) and "(" in l:
            frame = re.sub(r"\s*\(at .*$|\s*\[0x[0-9a-f]+\].*$", "", l)
        j += 1
    key = f"{source} | {msg[:110]} | {frame[:120]}"
    groups[key] += 1; examples.setdefault(key, i + 1)
    i = j
for k, n in groups.most_common():
    print(f"{n:6}  line {examples[k]:<6} {k}")
