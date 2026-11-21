---
title: Phase 2 Roadmap (Custom Levels 52+)
tags: [roadmap, phase-2, level-editor, custom-levels, world-map]
status: planned
created: 2026-11-21
---

# 07 — Phase 2 Roadmap: Brand-New Custom Levels (`52+`)

> Back to [[00 - Home (MOC)]] | Prev: [[06 - Debugging & Postmortem Log]] | Next: [[08 - Playtest & Base Build v2.0 Manifest]]

With **Phase 1 (Base Build v2.0)** verified live on hardware and Git-tracked, Phase 2 focuses on **true custom level creation** — adding completely new stages (`52`, `53`, ...) and building a reusable level authoring toolchain.

---

## Phase 2 Milestones

### Milestone 2.1 — Reverse-Engineer World Map Node Placement
- [ ] Inspect `assets/Layouts/` (`.layout` files) and `WorldMapView` in `libvsearth.so` to find how `All.maplist` entries (`"1"` .. `"50"`) bind to `(x, y)` coordinates on the World Map.
- [ ] Determine whether World Map pins are defined purely in a `.layout` / `.json` file or hardcoded per area (`Area1`..`Area5`).
- [ ] Verify whether `All.maplist` supports appending new stage rows (`["51", "C6_1", null, null, null, 0, 0]`) or reusing existing arena artwork (`Level1.plist`..`Level50.plist`) with brand-new paths, tower sockets, and wave scripts.

### Milestone 2.2 — Decode Complete `.map` Entity & Enemy Hash Registry
- [ ] Map every enemy hash ID (e.g. `1218609104` = Grunt, etc.) from `Enemies.objdef` to human-readable names (`Scout`, `Armored Brute`, `Flying Drone`, `Boss`, etc.).
- [ ] Document `path` waypoint spline format, `objects` (tower build sockets, spawn portals, base exits, drop pods), and `effects` particle emitters.
- [ ] Document `map.collision.png` walkability/placement masks.

### Milestone 2.3 — First Brand-New Level (`Level 51+` / Custom Campaign)
- [ ] Author 1 brand-new custom stage (new map ID, custom tower-socket placement, custom multi-lane boss-rush wave script, custom difficulty scaling across `e` / `n` / `h`).
- [ ] Register it in `All.maplist`, `MapProgressDataStore`, and `assets/Text/en/LevelDescription.tsv` (level name & briefing text!).
- [ ] Build `AlienCreeps_Mod_v3.apk` and playtest end-to-end on hardware.

### Milestone 2.4 — Custom Level Compiler & Visual Wave Editor
- [ ] Build a clean Python CLI (`src/level_compiler.py`) that compiles human-readable YAML/JSON custom level blueprints into encrypted `.map` files + updates `All.maplist` & `LevelDescription.tsv` automatically.
- [ ] Optionally build a lightweight local web visual editor to drag tower sockets, preview creep paths, and design wave timelines visually.

---

## Related Notes
- [[05 - Map, Wave & Cooldown Formats]]
- [[08 - Playtest & Base Build v2.0 Manifest]]
