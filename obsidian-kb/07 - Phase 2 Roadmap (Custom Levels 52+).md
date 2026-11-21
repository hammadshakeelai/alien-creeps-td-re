---
title: Phase 2 Roadmap (Custom Levels 52+)
tags: [roadmap, phase-2, level-editor, custom-levels, world-map]
status: complete
created: 2026-11-21
---

# 07 — Phase 2 Roadmap: Brand-New Custom Levels (`51–60`)

> Back to [[00 - Home (MOC)]] | Prev: [[06 - Debugging & Postmortem Log]] | Next: [[08 - Playtest & Base Build v2.0 Manifest]] | Details: [[09 - Phase 2 OMEGA SECTOR (Levels 51-60)]]

All core Phase 2 milestones are now **COMPLETE** in `v4.0` (**OMEGA SECTOR — 10 Custom Levels / 30 Missions**)!

---

## Phase 2 Milestones

### Milestone 2.1 — Reverse-Engineer World Map Node Placement
- [x] Inspected `assets/Layouts/WorldMap.layout` & `AltWorldMap.layout` (unencrypted JSON) and `WorldMapView` (`0x0092f1f8`) in `libvsearth.so`.
- [x] Verified `"Nodes"` panel `Place Holder` pins bind directly by `"name"` to `All.maplist` column `0`, using `"placeholder-type": "MapNode"`.
- [x] Verified appending 10 brand-new stages (`"51"`..`"60"` → `C1_12`..`C1_21`) reusing 10 locally-bundled Area 1 arenas (`Level2..5`, `Level_Challenge_1..2`, `Level_miniboss_area1`, `Extra1_1..3`) with zero DLC dependency.

### Milestone 2.2 — Decode Complete `.map` Entity & Enemy Hash Registry
- [x] Cracked the exact 31-bit masked SDBM hash (`sdbm_enemy_hash`) mapping all 14 locally-bundled enemies & `TheTank` (`6,000 HP` Boss).
- [x] Documented all wave scripting opcodes (`0..13`), `"u": true` teleporter warp links, `Teleport_effect.plist`, `TunnelBeast` commands, and `Towers.objdef` `TroopOwner` player-team spawning.
- [x] Built automated road-segment distance & HUD-safe geometry engine (`_find_safe_spots`) for collision-free `TowerPlot` expansion.

### Milestone 2.3 — OMEGA SECTOR 10-Level Custom Campaign (`Levels 51–60`)
- [x] Authored 10 distinct marathon dynamic-route mega-levels (`51–60`, 20–25 waves, 24–28 weapon circles, 2–3 Super-Teslas, 4 extra controllable green-bar heroes, Dropship breaches, TunnelBeasts, Live Teleporter Portals, 4–6 Ion Tank Bosses).
- [x] Enabled global **Always-3-Stars-On-Win** (`2stars: 0, 3stars: 0`) across all 247 maps in the APK.
- [x] Verified Level 51 live through Wave 19/20 and deployed `AlienCreeps_Mod_v4.apk` (`115.63 MB`) on Samsung Galaxy S23 Ultra.

### Milestone 2.4 — Custom Level Compiler
- [x] Built declarative Python level compiler (`src/custom_levels_builder.py`) integrated directly into `src/build_clean_apk.py`.
- [ ] Phase 3: Interactive browser-based visual wave/socket editor for drag-and-drop map authoring.

---

## Related Notes
- [[05 - Map, Wave & Cooldown Formats]]
- [[08 - Playtest & Base Build v2.0 Manifest]]
- [[09 - Phase 2 OMEGA SECTOR (Levels 51-60)]]
