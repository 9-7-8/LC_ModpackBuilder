"""What Modpack Harmonizer changes in each mod it supports, read from its README (used by add-patcher-mods.py).

python -I tools/harmonizer_parts.py <README.md> [Namespace/Name ...]   prints the result for those mods (or a count of all)

For every mod (Thunderstore key) named in a part's tables (<!-- part: x --> ... <!-- /part: x -->) it gives one entry per
part, all text taken from the README, nothing written by hand:
  part, url        the part's heading and its link in the README on GitHub
  clashes_with     other mods named in that mod's problem, fix or rows, or that name it there (same part)
  problem          the part's "**The problem.**" text (intro + only the bullets about this mod, when some are), else the
                   "What it fixes" bullets that name it, else the part's line in "What's in it"
  broken / does    the "Mods it makes work on v81" table's two columns, when the mod is in it
  fix              "**What this part does**" text (same bullet filter), when the part has one
  rows             every row of the part's tables that names the mod: [sub-heading, text] (choices, fixes, picks...), or
                   [sub-heading, "", [items]] for a table of lines (tweaks: each line it shares, with the other mods)
  settings         what the part changes in other mods' settings files, when it says
  methods          [method, kind, why] from "Every method it patches": this mod's own methods and those of the mods it clashes
                   with (where the row names the mod), then the game methods the part patches
  checked          how it was checked (the part's own table)
New parts in the README's usual shape are picked up with no change here."""
import re, sys

REPO = "https://github.com/9-7-8/LC_ModpackHarmonizer#"
LINK = re.compile(r"\[([^\]]+)\]\(https://thunderstore\.io/c/lethal-company/p/([^/)\s]+/[^/)\s]+)/?\)")
SKIP_SUB = re.compile(r"can't be used|Other mods in the tests|Not fixed|Planned", re.I)
SETTINGS_SUB = re.compile(r"What it changes in your other mods|Other mods' settings", re.I)
# names the README uses for a mod besides its link text (link text and package name are always used)
ALIAS = {"Entity378/SellBodiesFixed": ["SellBodies"], "slayer6409/Emergency_Dice_Updated": ["Emergency Dice", "MysteryDice"],
         "Pandemonius/BodyRemover": ["CleanEnemies"], "malco/Lategame_Upgrades": ["LGU", "MoreShipUpgrades"],
         "Hypick/BetterShotgun": ["Hypick.BetterShotgun"], "x753/More_Suits": ["MoreSuits"],
         "flerouwu/LC_FastStartup": ["FastStartup"], "ProgressiveDeadline": ["ProgressiveDeadlineMod"]}
# mods the README names without a Thunderstore link (CamelCase names only, so they can't match ordinary words)
EXTRA = ["MoreCompany", "SimpleHats", "DawnLib", "LethalLevelLoader", "LethalLib", "TerminalFormatter", "ShipWindows",
         "InputUtils", "TooManySuits", "VeryLateCompany", "LobbyControl", "HexiBetterShotgun"]


def clean(s):
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    return re.sub(r"\*\*", "", s).strip()


def anchor(h):
    return re.sub(r"[^a-z0-9 _-]", "", h.lower()).replace(" ", "-")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def tables(block):
    """(sub-heading, header, row) for every table row; sub-sections in SKIP_SUB are left out."""
    sub, header, skip = "", None, False
    for line in block.split("\n"):
        if line.startswith("#"):
            sub = line.lstrip("#").strip(); skip = bool(SKIP_SUB.search(sub)); header = None; continue
        if not line.startswith("|"): header = None; continue
        if header is None: header = cells(line); continue
        if set(line.replace("|", "").strip()) <= set("-: "): continue
        if not skip: yield sub, header, cells(line)


def col(header, row, pat):
    for h, c in zip(header, row):
        if re.search(pat, h, re.I): return c
    return ""


def blocks(text):
    """Paragraphs and list items of a piece of markdown, as (is_item, text)."""
    out = []
    for line in text.split("\n"):
        if not line.strip(): out.append(None); continue
        m = re.match(r"\s*(?:- |\d+\. )(.*)", line)
        if m and not line.startswith("   "): out.append((True, m.group(1)))
        elif out and out[-1]: out[-1] = (out[-1][0], out[-1][1] + " " + line.strip())
        else: out.append((False, line.strip()))
    return [b for b in out if b]


def unparen(s):
    """'(only when X): text' -> 'Only when X: text'."""
    if not s.startswith("("): return s
    depth = 0
    for i, ch in enumerate(s):
        depth += ch == "("; depth -= ch == ")"
        if depth == 0:
            inner = s[1:i]
            return inner[:1].upper() + inner[1:] + s[i + 1:]
    return s


def section(body, start, stops):
    i = body.find(start)
    if i < 0: return None
    rest = body[i + len(start):]
    ends = [m.start() for m in re.finditer(stops, rest)]
    return rest[:min(ends)] if ends else rest


class Readme:
    def __init__(self, text):
        self.text = text
        self.names = {}                      # key -> [aliases]
        for name, key in LINK.findall(text):
            name = re.sub(r"\s*\(.*?\)", "", name).strip()
            al = self.names.setdefault(key, [])
            for a in [name, key.split("/")[1].replace("_", " ")] + ALIAS.get(key, []) + ALIAS.get(key.split("/")[1], []):
                for v in (a, a.replace(" ", "")):
                    if len(v) >= 4 and v not in al: al.append(v)
        for e in EXTRA:
            if not any(e in al for al in self.names.values()): self.names["~" + e] = [e]
        self.res = {k: re.compile(r"(?<![A-Za-z])(?:" + "|".join(re.escape(a) for a in sorted(al, key=len, reverse=True)) + r")(?![A-Za-z])")
                    for k, al in self.names.items()}
        self.parts = []                      # (pid, heading, body)
        for m in re.finditer(r"^## ([^\n]+)\n<!-- part: (\w+) -->(.*?)<!-- /part: \2 -->", text, re.S | re.M):
            self.parts.append((m.group(2), m.group(1).strip(), m.group(3)))
        self.whatsin = {}
        wi = section(text, "## What's in it", r"\n## |\n### ")
        for _, header, row in tables(wi or ""):
            a = re.search(r"\(#([^)]+)\)", row[0])
            if a: self.whatsin[a.group(1)] = clean(col(header, row, "makes work together"))
        self.v81 = {}
        top = section(text, "## Mods it makes work on v81", r"\*\*Not fixed here|\n## ")
        for _, header, row in tables(top or ""):
            for key in LINK.findall(row[0]):
                self.v81[key[1]] = (clean(col(header, row, "What was broken")), clean(col(header, row, "What Modpack Harmonizer does")))
        self.methods = []                    # (kind of table, header, row)
        ev = section(text, "## Every method it patches", r"\n## ")
        for sub, header, row in tables(ev or ""):
            self.methods.append((sub, header, row))

    def named(self, s, skip=()):
        return [k for k, r in self.res.items() if k not in skip and r.search(s)]

    def pid_of(self, label):
        n = norm(label)
        for pid, heading, _ in self.parts:
            h = norm(heading)
            if n in (pid, h) or h.startswith(n) or (n.startswith(pid) and len(pid) > 4): return pid
        return None

    def display(self, k):
        return self.names[k][0]

    def entries(self):
        """{key: [entry per part]}"""
        out = {}
        for pid, heading, body in self.parts:
            mods = {}                        # key -> {"rows": [], "checked": ""}
            # tables whose first column is the mod
            for sub, header, row in tables(body):
                keys = [k for _, k in LINK.findall(row[0])]
                if re.match(r"Mods?\b", header[0]) and keys:
                    if any("not supported yet" in c.lower() for c in row): continue
                    what = col(header, row, r"What Modpack Harmonizer does|What we do|What you can choose|What's in the menu|^Settings$|The fix")
                    prob = col(header, row, r"The problem|What was broken")
                    chk = col(header, row, r"How we checked|How it was checked|^Checked$|Tested in the game")
                    tested = col(header, row, r"What we tested")
                    for k in keys:
                        e = mods.setdefault(k, {"rows": [], "checked": ""})
                        txt = (f"Problem: {clean(prob)} Fix: {clean(what)}" if prob else clean(what))
                        if len(keys) > 1:
                            others = [self.display(o) for o in keys if o != k]
                            txt = f"With {', '.join(others)}. " + txt
                        if txt: e["rows"].append([sub or "Supported mods", txt + (f" (tested: {clean(chk)})" if prob and chk else "")])
                        if chk and not prob and not e["checked"]:
                            e["checked"] = clean(chk) + (f"; tested: {clean(tested)}" if tested and tested != "All of these" else "")
            # tables of lines/picks that name mods in a later column (tweaks)
            for sub, header, row in tables(body):
                if re.match(r"Mods?\b", header[0]) or not any(re.search(r"Mods|Choices", h) for h in header[1:]): continue
                text = " | ".join(row[1:])
                for k in self.named(text):
                    if k in mods: mods[k].setdefault("lines", {}).setdefault(sub, []).append((clean(row[0]), clean(" · ".join(row[1:]))))
            if not mods: continue
            problem_txt = section(body, "**The problem.**", r"\*\*What this part does\*\*|\n### ")
            fix_txt = section(body, "**What this part does**", r"\n\*\*[A-Z][^*]*\*\*|\n### |\nFiles:")
            fixes_bullets = section(body, "### What it fixes", r"\n### ")
            settings_txt = next((section(body, m.group(0), r"\n### |\n#### ") for m in re.finditer(r"#+ [^\n]*\n", body)
                                 if SETTINGS_SUB.search(m.group(0))), None)
            for m in re.finditer(r"\n#+ (Warning[^\n]*)\n(.*?)(?=\n#|\Z)", body, re.S):
                for k in self.named(m.group(1)):
                    if k in mods: mods[k]["rows"].append([clean(m.group(1)) + " (not fixed)", clean(" ".join(m.group(2).split()))])
            part_keys = set(mods)
            for k, e in mods.items():
                mine = self.res[k]
                def pick(txt):
                    bl = blocks(txt)
                    items = [b for b in bl if b[0]]
                    keep = [b for b in items if mine.search(b[1])]
                    if not keep and len(part_keys) > 1:   # bullets that name none of the part's mods are about all of them
                        keep = [b for b in items if not self.named(b[1]) or not any(o in part_keys for o in self.named(b[1]))]
                    if not keep: keep = items
                    return [unparen(clean(t)) for is_item, t in bl if not is_item or (is_item, t) in keep]
                ent = {"part": heading, "url": REPO + anchor(heading)}
                if problem_txt: ent["problem"] = pick(problem_txt)
                elif fixes_bullets:
                    hit = [clean(t) for is_item, t in blocks(fixes_bullets) if is_item and mine.search(t)]
                    if hit: ent["problem"] = hit
                if "problem" not in ent:
                    w = self.whatsin.get(anchor(heading))
                    if w: ent["problem"] = [w]
                if k in self.v81: ent["broken"], ent["does"] = self.v81[k]
                if fix_txt: ent["fix"] = [re.sub(r"\s*Files: .*$", "", t) for t in pick(fix_txt) if not t.startswith("Files:")]
                if e["rows"]: ent["rows"] = e["rows"]
                for sub, lines in e.get("lines", {}).items():
                    ent.setdefault("rows", []).append([sub, "", [f"{a} ({b})" if b else a for a, b in lines]])
                if settings_txt: ent["settings"] = [unparen(clean(t)) for _, t in blocks(settings_txt)]
                if e["checked"]: ent["checked"] = e["checked"]
                # clashes: mods named in its own texts, and part mods whose own texts name it
                own = " ".join(sum([ent.get(f, []) for f in ("problem", "fix")], []) + [r[1] + " ".join(r[2] if len(r) > 2 else []) for r in ent.get("rows", [])]
                               + [ent.get("broken", ""), ent.get("does", "")])
                cw = [o for o in self.named(own, skip=(k,))]
                for o, oe in mods.items():
                    if o != k and o not in cw and any(mine.search(r[1]) for r in oe["rows"]): cw.append(o)
                ent["_cw"] = cw
                out.setdefault(k, []).append((pid, ent))
        # mods of one part whose own patches are switched in the same row clash there too (the team wipe deciders)
        for sub, header, row in self.methods:
            where = col(header, row, r"Whose patches") or col(header, row, r"^Method$")
            hit = [k for k in out if self.res[k].search(where)]
            for k in hit:
                for pid, ent in out[k]:
                    for o in hit:
                        if o != k and o not in ent["_cw"] and any(p == pid for p, _ in out[o]): ent["_cw"].append(o)
        # methods, now that clashes are known
        for k, lst in out.items():
            for pid, ent in lst:
                cw = ent.pop("_cw")
                ent["clashes_with"] = [self.display(o) for o in cw]
                own, other, game = [], [], []
                for sub, header, row in self.methods:
                    part_cell = col(header, row, r"^Part$")
                    meth = col(header, row, r"^Method$|^Game method$")
                    kind = col(header, row, r"^Kind$")
                    why = col(header, row, r"^Why$|What it does")
                    whose = col(header, row, r"Whose patches")
                    if part_cell: in_part = any(self.pid_of(p) == pid for p in part_cell.split(","))
                    else:   # the switches table: the part whose name is in the row, else the mod's first part
                        named_parts = [p for p, h, _ in self.parts if re.search(r"(?<![A-Za-z])" + re.escape(h.split()[0]), why)]
                        in_part = pid in named_parts or (not named_parts and pid == lst[0][0])
                    if not in_part: continue
                    where = whose or meth
                    if re.match(r"Game methods", sub):
                        when = col(header, row, r"^When$")
                        w = why + (f" (when: {when})" if when and when != "always" and not when.startswith("with ") else "")
                        game.append([clean(meth), clean(kind), clean(w)])
                        continue
                    if self.res[k].search(where): bucket = own
                    elif any(self.res[o].search(where) for o in cw): bucket = other
                    else: continue
                    m = re.search(r"(?:" + self.res[k].pattern + r")\s*(\([^)]*\))", meth) if bucket is own else None
                    shown = (clean(meth) if not m else clean(m.group(0))) if meth else ""
                    if whose: shown = f"{clean(meth)} ({clean(whose) if bucket is other else 'its patches'})"
                    bucket.append([shown, clean(kind) or "switched", clean(why)])
                ent["methods"] = {"own": own, "clashing": other, "game": game}
        return {k: [e for _, e in lst] for k, lst in out.items() if not k.startswith("~")}


if __name__ == "__main__":
    import json
    r = Readme(open(sys.argv[1], encoding="utf-8").read())
    res = r.entries()
    if len(sys.argv) > 2:
        for k in sys.argv[2:]: print(k, json.dumps(res.get(k), indent=1, ensure_ascii=False))
    else:
        print(len(res), "mods;", sum(len(v) for v in res.values()), "part entries")
        for k, v in sorted(res.items()): print(k, [(e["part"], len(e["methods"]["own"]), len(e["methods"]["game"]), e["clashes_with"]) for e in v])
