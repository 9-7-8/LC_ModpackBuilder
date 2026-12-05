# Modpack Builder — read this first

Loaded automatically in every session here. The user's working preferences are in `~/.claude/CLAUDE.md` and the memory index; this file is about this project.

## What this is
A hand-tested honors list of Lethal Company mods for v81, sorted into her sections, hosted with GitHub Pages. Not a Thunderstore release. Started 2026-12-01. Read `SPEC-raw.md` (her exact words; private, gitignored) first.

## Map
| Path | What's in it |
|---|---|
| `index.html` | The whole site; loads `data/mods.json` (house style inlined) |
| `mine.html` | Unlinked "Our mods" page (her ask, 2026-12-04): our mods in Content / Tweaks / Forks with icon, GitHub, release and Thunderstore links, one-sentence description, read live from `data/mods.json`. **Standing rule: every new repo or fork gets added in the same push** (add it to `tools/add-our-mods.py` OURS and re-run). Never link it from `index.html` |
| `data/mods.json` | Every listed mod: `section`, `status`, `notes`, `why_here`, Thunderstore stats |
| `tools/fetch-top.py` | Downloads Thunderstore's most-downloaded listing (cyberstorm API) to a JSON file |
| `tools/categories-first-pass.py` | The 2026-12-01 first pass: top 100 → `data/mods.json`. **Re-running it wipes statuses and notes** |

## Tools (run in this order after any intake)
1. Intake: `tools/intake.py <fetched.json> <label> <default section> <count> [overrides]` (from `fetch-category.py`), `tools/intake-pack.py <ns/Name> [version] <label>` (a modpack's required mods, placed by category + franchise rules), `tools/add-our-mods.py` (our mods from their GitHub releases), `tools/add-patcher-mods.py <harmonizer README>`.
2. `tools/kinds.py` (CONTENT/TWEAK), `tools/vibes.py` (IMMERSIVE/MEME/POP CULTURE), `tools/moon-themes.py` (moon sub-sections), `tools/moon-names.py <workdir>` for new moons.
3. `tools/fetch-sizes.py` (sizes, deps, created dates; re-run after 429s), `tools/add-deps.py` (every dependency on the list), then kinds/vibes/fetch-sizes again.
4. `tools/subsections.py` (suits and gear sub-sections), `tools/supersede.py` (her supersede rule), then `tools/derive.py` last: tags (popular, new, deprecated, needs-deprecated, needs-patch, broken...), `broken_via`, `needed_by`, `neither_popular_nor_new`.
Batches of the oldest untested: `tools/smoketest/next-batch.py <list> 25`, build the profile, then `swap-forks.py <profile>` (our LethalExpansion forks), run, add the run to `tools/test-levels.py`.
Tests: `tools/smoketest/run.sh MB-<profile> [--mb-moon=Scene --mb-find=name]`, `run-solo.sh`, `bisect.sh <list> <log pattern>`, `errors.py <LogOutput.log>`. Two-client LAN check on one PC: `python -I tools/smoketest/lan.py build MP-<Mod> <zip>` then `lan.py run MP-<Mod> <out dir> [--mb-moon= --mb-find=a,b]` (host + client, both exe copies started directly; see the docstring). Automated checks, never "tested by players".

## How the list works
- Sections, in her order, are in `data/mods.json` → `sections`. She may add more.
- `status`: `untested`, `testing`, `works` / `broken` (set from our own test runs, 2026-12-01), `in-pack`, `partial` (she likes some of it: candidate for her own stand-alone mod), `rejected`. `in-pack`, `partial` and `rejected` are hers to decide.
- `broken_v81` turns the row red; `derive.py` also reds every listed mod that needs it (`broken_via`). Broken rows are hidden by default so "Check all" skips them. `auto_add` lists patches that come along when a mod is picked.
- `notes` holds her verdicts; `why_here` holds my reason for a non-obvious section (Claude's guess).
- Skip anything Thunderstore tags as a modpack.
- **Prefer single moons over an author's compilation** (her rule, 2026-12-01): compilations go in `skipped_compilations` in `data/mods.json`, with why. Themed sets the author doesn't also split up (Nightmare_Moons, oneshotmoons) and packs with no single versions stay.
- Moon tweaks (prices, routing, weather, looks, landing) go in `moon-fixes`.
- `pre_v81`: last updated before 2026-04-08 (v80 left beta 2026-04-05; first mod saying [V81] is dated 2026-04-08). A flag, not proof it's broken. Remove a mod only on evidence it fails on v81.
- Anything about traps (mines, turrets) goes in `interior-fixes`, except pure sound mods, which go in `sounds` (her rules, 2026-12-01).
- **Broken on v81 (her rule, 2026-12-01):** confirm with a solo run (`tools/smoketest/run-solo.sh`: the mod + its dependencies only). Then: a *gameplay tweak* → look for a newer mod that does the same and suggest it; none → prime candidate for us to update. A *content mod* (cosmetics, monsters, moons…) → just flag it as erroring on v81.
- **Every mod is CONTENT, TWEAK or both** (her rule, 2026-12-01), shown as the first tags: `kind` set by `tools/kinds.py` (section defaults + exceptions). Libraries count as TWEAK.
- `install_instead`: picking the mod installs that package instead (Diversity -> our fork).
- **LethalExpansion and LethalExpansionCore: only ever our v81 forks, never the originals** (her rule, 2026-12-02), on the page, in packs and in test profiles. `github_only` = the fork is a GitHub release, so the .r2z leaves it out and tells you to import it by hand; any mod needing the original gets the fork (`swapKey`). Test profiles: swap the original's folder for the fork zip (`mod-forks/LethalExpansion/dist`, `Core/dist`).
- `tested` = {level, how}: group / solo / lan / people, shown under the status; `tools/test-levels.py` sets it (re-run after each test run).
- **Franchise sections (SCP, mascot horror, Unreal/UT, Oneshot & Deltarune, Minecraft) each get one section for everything of theirs**, whatever kind of mod (her rule, 2026-12-01).
- Tags after CONTENT/TWEAK: IMMERSIVE or MEME, plus POP CULTURE for references to other properties, only on mods players see (`tools/vibes.py`; her corrections are in there).
- `patched_by` / `patcher_note`: mods our **Modpack Harmonizer** supports or fixes (`tools/add-patcher-mods.py ../modpack-harmonizer/README.md`: reads the "Mods it makes work on v81" table and each part's tables; re-run after each harmonizer release). It also writes `harmonizer_parts` (her ask, 2026-12-04: exactly what it changes in each mod): per part the problem, the other mods involved, the fix, its rows, other mods' settings it writes and every method it patches, all from the README (`tools/harmonizer_parts.py`, which `python -I tools/harmonizer_parts.py <README> [ns/Name]` prints); the page shows it in a fold under the yellow note. New parts in the README's usual shape (`<!-- part: x -->`, `**The problem.**`, `**What this part does**`, a Supported mods table, rows in "Every method it patches") need no change there. The harmonizer is `pinned` + yellow, and **ticked for everyone by default** (her rule, 2026-12-04): first visit, after Reset modpack and after importing a code, unless they untick it (remembered in localStorage `mb-harmonizer-off` until they tick it again). The tray recommends it only when it's off and a supported mod is picked. Firing & Team Wipe Patcher (merged into it 2026-12-03) is in `removed` with `replaced_by`, so old codes that name it tick the harmonizer.
- **Our mods come from GitHub (her rule, 2026-12-04):** every mod and fork of ours is a row with `ours_mod`, `title`, `version`, `github_repo`, `github_tag`, `github_url`, `prerelease` and `on_thunderstore` (the Thunderstore page, if it's visible there), from its newest GitHub release, pre-release or not. `tools/add-our-mods.py` rebuilds them all (needs `gh`): re-run it after every release, add new mods to its `OURS`, retired ones to `RETIRED`, and update `TESTED` from each repo's Testing section. Pre-releases get status `testing`, releases `works`. Its packages.json entries (zip size, manifest deps) are kept by `fetch-sizes.py`. Exports: the Pack Launcher file lists them in its `github` source as `owner/repo@tag`, the .r2z leaves them out and the alert lists them with their release links, pack codes put them under `github` (a code's GitHub release of one of our mods ticks that row, at the row's newest release). None is ever listed twice.
- **Supersede rule (her rule):** a mod that's newer AND more downloaded than one doing the same job supersedes it. Random route mods each carry a "why pick this one" line.
- **Hide deprecated and superseded (her ask, 2026-12-04: "start hiding anything that's a depcreated/superceded by a newer mod. This should slowly cull down the mod count"):** superseded mods now stay on the list with `superseded_by` (the newer mod's id) + `superseded_why`; `derive.py` tags them `superseded`, and the page hides them with the deprecated ones under one toggle, "Show deprecated / superseded (N)", with a "Superseded by X: why" line on the row. They stay rows (not `removed`) so old pack codes still tick them, and a mod that needs one still pulls it in. `tools/supersede.py candidates` lists likely pairs (same section/sub-section + close name/description, plus its `GROUPS`) that pass the rule; reviewed pairs go in its `DECISIONS` (one-line reason each) and doubtful ones in `BORDERLINE` (her call); `python -I tools/supersede.py` applies DECISIONS (re-checks the rule, never ours, never in-pack/partial, never toward a broken/deprecated mod), then run `derive.py`. Re-run both after each fetch: a pair that stops passing the rule is cleared. Older superseded mods (before 2026-12-04) are still in `removed`.
- `broad` = touches many parts of the game; her prime candidates to split into her own mods.

## End goal: an import code (her ask, 2026-12-01)
The site should produce a code you paste into r2modman / Thunderstore Mod Manager ("Import profile → From code").
- How codes work: the manager uploads `#r2modman\n` + base64(zip with `export.r2x`, a YAML list of `Author-Mod` + version) to `https://thunderstore.io/api/experimental/legacyprofile/create/` and gets back a key.
- **That endpoint sends no CORS header** (checked 2026-12-01), so the GitHub Pages page can't make the code in the browser. Plan: a local script (or later a GitHub Action) builds the profile from `in-pack` mods and makes the code; the page shows the latest code, plus a downloadable `.r2z` file as a fallback. Making a code uploads to Thunderstore, so each one needs her yes.
- Needs a pinned `version` on each in-pack mod (the one she tested). **Built 2026-12-01:** the page's "Download modpack file" makes a .r2z (export.r2x, same format as the mod manager's own export; checked against her HomeBase-dev export) from the picks + patches + dependencies at their listed versions. `tools/make-code.py <r2z> --yes` turns it into a share code; that uploads to Thunderstore, so only with her yes. Not yet tried in the mod manager by hand.

## Pack codes (her ask, 2026-12-04)
"Import pack code" / "Copy pack code" on the page: the picks as one line, `MB1.` + base64url(deflate-raw(JSON {v:1, name, mods:["Author-Mod-1.2.3"], github:["owner/repo@tag"], replaces})). Mods on the list get ticked (versions kept as pins); others are kept as extras with their version. "Download Pack Launcher file" writes a pack.json for our Pack Launcher. `tools/pack-code.py encode|decode` does the same from the command line (Pack Launcher pack file <-> code). Codes are page-only: nothing is uploaded. The friends pack's code is in `../friends-pack/pack-code.txt` (made from her profile's full list, 2026-12-04).

## House rules
- Same as the top-level `CLAUDE.md`. Never name her in any file that goes to GitHub (`SPEC-raw.md` is gitignored for that reason); run the name check from memory (`no-name-in-github-files`) before each commit.
- Push after every change (public repo 9-7-8/LC_ModpackBuilder, her standing rule); anonymous identity, name check first.
