"""One-off, 2026-12-02: the forks and patches are on Thunderstore now."""
import json
p = "data/mods.json"
t = open(p, encoding="utf-8").read()
R = [
    ('"url": "https://github.com/9-7-8/LC_ModForks/tree/main/CustomSounds",',
     '"url": "https://thunderstore.io/c/lethal-company/p/9_7_8/CustomSounds_v81_Fork/",\n    "github": "https://github.com/9-7-8/LC_ModForks/tree/main/CustomSounds",'),
    ('"url": "https://github.com/9-7-8/LC_ModForks/tree/main/LCSoundTool",',
     '"url": "https://thunderstore.io/c/lethal-company/p/9_7_8/LCSoundTool_v81_Fork/",\n    "github": "https://github.com/9-7-8/LC_ModForks/tree/main/LCSoundTool",'),
    (" Not on Thunderstore yet.", ""),
    ("The 81.0.x now on Thunderstore only works without FixPluginTypesSerialization; 81.1.0 goes up next.",
     "Older 81.0.x versions only worked without FixPluginTypesSerialization; update to 81.1.0."),
]
for a, b in R:
    assert a in t, a[:50]
    t = t.replace(a, b)
json.loads(t)
open(p, "w", encoding="utf-8", newline="\n").write(t)
print("ok")
