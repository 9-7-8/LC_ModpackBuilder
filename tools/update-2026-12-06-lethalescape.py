"""Her words (2026-12-06): "LethalEscape also has an updated version, it may be the alternate of that".
xCeezy/LethalEscape 0.8.5 (2024-01-08, deprecated on Thunderstore) is the original; woah25/LethalEscapeUpdated
is its maintained fork. The original goes in `removed` with replaced_by, so it shows under the fork's
"Show alternates" (not tickable) and old codes that name it tick the fork."""
import json, pathlib
p = pathlib.Path(__file__).resolve().parent.parent / "data" / "mods.json"
d = json.loads(p.read_text(encoding="utf-8"))
if not any(e.get("id") == "xCeezy/LethalEscape" for e in d["removed"]):
    d["removed"].append({"id": "xCeezy/LethalEscape",
        "why": "The original LethalEscape (0.8.5, 2024-01-08), deprecated on Thunderstore; LethalEscapeUpdated is its maintained fork for v81 (her call, 2026-12-06).",
        "replaced_by": "woah25/LethalEscapeUpdated"})
p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
