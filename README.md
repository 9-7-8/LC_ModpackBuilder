# Modpack Builder

**[Open the Modpack Builder](https://9-7-8.github.io/LC_ModpackBuilder/)**

A hand-sorted honors list of Lethal Company mods for **v81**: about 930 mods in 32 sections, sorted by what they do. Pick the ones you want, and the page builds a modpack file for r2modman or the Thunderstore Mod Manager.

## What it does
- **Sections:** moons, interiors, monsters, items, sounds, HUD and more. Moons have sub-sections, and franchise mods (SCP, mascot horror and others) are grouped under Pop culture.
- **Tags:**
  - **What a mod is:** CONTENT or TWEAK.
  - **How it feels:** IMMERSIVE, MEME or POP CULTURE.
  - **How it's doing:** POPULAR (10k+ downloads), NEW (first published in the last 12 months), DEPRECATED, NEEDS PATCH, PRE V81 (not updated since v81 came out) or broken on v81.
  - Every kind of tag can be hidden with a button.
- **Tested on v81:** mods marked "We tested on v81" went through a solo or pack run: new save, land, die, ship leaves, back in orbit. Broken mods, and mods that need them, show in red and are hidden by default.
- **Picking mods:**
  - Ticking a mod also ticks the mods it needs, and unticking drops any that nothing else needs.
  - Mods that need a v81 patch get it added automatically.
  - Each section has Check all / Uncheck all, and the tray shows the modpack's size.
- **Download modpack file:** makes an `.r2z` profile, the same format the mod managers export. To use it, go to *Import profile → From file*.

## Notes
- The list doesn't include modpacks. When an author also uploads moons one by one, the page lists the single moons instead of the compilation.
- When two mods do the same job, the newer one with more downloads replaces the other.
- Our v81 forks and patches of other creators' mods are linked from their rows. Their source is in [LC_ModForks](https://github.com/9-7-8/LC_ModForks).
- Mod data comes from Thunderstore's public API.

## For contributors
- The whole site is `index.html`, which loads `data/mods.json` and `data/packages.json`.
- The scripts in `tools/` do the intake, tagging and smoke tests. Run them in the order given in `CLAUDE.md`.

## Licence
GPL-3.0 (`LICENSE`). The mods listed belong to their creators.
