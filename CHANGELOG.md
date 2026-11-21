# Changelog

All notable reverse engineering discoveries, patches, and modding builds for **Alien Creeps TD (v2.32.12)** are documented here.

---

## [v4.0.0 — Phase 2 OMEGA SECTOR (Levels 51–60)] — 2026-11-21

### Added
- **10-Level, 30-Mission "OMEGA SECTOR" Custom Campaign (`src/custom_levels_builder.py`):**
  - Added **Pins `51–60` (`C1_12–C1_21`)** across 10 distinct, 100% locally-bundled Area 1 arenas (`Level2..5`, `Level_miniboss_area1`, `Level_Challenge_1..2`, `Extra1_1..3`) with Campaign (`e`), Veteran (`n`), and Spec Ops (`h`) modes.
  - **20–25 marathon waves** per level, **24–28 open weapon circles (`TowerPlot`)**, **2–3 Super-Tesla Coils**, and **4–6 Ion Tank Bosses** on final waves.
  - **Dynamic Mid-Game Routes & Live Alien Teleporter Portals:** Dropship door/ramp openings (`Level 51`), Triple Burrowing `TunnelBeast` worm bosses (`Level 52`), live `"u": true` wormhole teleporters with `Teleport_effect.plist` (`Levels 53, 56, 57, 58, 59, 60`), exploding flank breaches, aerial corridors, and mid-battle route shifts.
- **6 Controllable Heroes on Screen (`Towers.objdef` + `Troops.objdef`):**
  - Added `AlliedHeroPad_Gatling`, `AlliedHeroPad_Drone`, and `AlliedHeroPad_Commando` (`TroopOwner` `freeUnits: true`, `range: 950`, `4s` auto-respawn) spawning 4 green-bar, player-team, map-wide selectable extra heroes (`OmegaGatlingHero`, `OmegaSkyDroneHero`, `2× OmegaCommandoHero`) alongside the 2 Level-20 HUD Heroes with zero HUD breakage.
- **Global Always-3-Stars-On-Win:** Set `2stars: 0, 3stars: 0` across all **247 maps** (217 vanilla + 30 custom) so winning with even 1 life remaining always awards 3 Stars.
- **Road-Safe & HUD-Safe Placement Engine:** Automated geometric validation (`>= 42px` off all road polylines, `>= 64px` object spacing, 4-corner HUD exclusion masks).
- **Obsidian KB Expansion:** Added `09 - Phase 2 OMEGA SECTOR (Levels 51-60).md`, updated `06 - Debugging & Postmortem Log.md` (Bugs 7 & 8), `00 - Home (MOC).md`, and `07 - Phase 2 Roadmap`.

### Fixed
- **Red-Bar Idle Extra Troops (`v3.0` → `v4.0`):** Replaced raw `map["objects"]` troop spawns with `Towers.objdef` `TroopOwner` Command Pads so extra heroes join Player Team with green HP bars and fight/respawn autonomously.
- **World Map `MapNodeMiniboss` Crash (`libvsearth.so @ 0x0092f1f8`):** Diagnosed NULL dereference on `getChildByName("StarGateMapNode")` for Pin `60` and standardized all custom World Map pins (`51–60`) to `"placeholder-type": "MapNode"`.

---

## [v2.0.0 — Base Build] — 2026-11-21

### Added
- **Universal `DataSecure` Codec (`src/build_clean_apk.py`):** Exact length-seeded rolling cipher (`plain[i] = (enc[i] - (len + 1 + i)) & 0xFF`, `\n\x00` terminator) with automatic round-trip verification.
- **Surgical ARM64 Binary Patch (`libvsearth.so @ 0x009546AC`):** Patched `SettingsService::onResponse` (`CBNZ W8, 0x009547E0` → `B 0x009547E0`) so Outplay's remote server never overwrites local modded settings while still firing `SplashScreen` ready listeners.
- **Full `newUserExperience.startingState` Bootstrap:**
  - `Bank`: 9,999,999 Credits, 999,999 Gems, 99,999 Energy, and 99,999 stock for all 4 support call-ins (`callin_bomb`, `callin_reinforcements`, `callin_cryobomb`, `callin_energyboost`).
  - `HeroDataStore`: All 10 Heroes unlocked (`iap: null`, event locks stripped), Level 20 MAX (`634,400` XP), all hero abilities researched, free level-ups, `0.5s` respawn (`Guardians.objdef`).
  - `MapProgressDataStore`: All 51 maps across Campaign/Veteran/Spec Ops + Tutorial unlocked & 3-starred (`462/255` stars).
  - `ResearchDataStore`: All 114 unique research nodes unlocked + all 16 `.researchdef` costs/timers set to `0`.
  - `TowerModDataStore`: All 31 Tower Mods unlocked at highest valid rarity & max bonus.
- **Zero Cooldowns & Wait Times:** `0.5s` cooldown for Jet Airstrike, Helicopter Backup, Cryo Bomb, and Energy Boost across both `Objects.objdef` and `*.upgradedef`; zeroed `All.maplist` prerequisites, `All.challengeslist` gates, `progression` & `v2.progression` Stargates, and disabled ads.
- **Custom Level 1 Proof-of-Concept (`C1_1e.map`):** 5,000 Starting Gold, 50 Lives, 100 Energy, and injected Custom Wave 4.
- **Obsidian Knowledge Base (`obsidian-kb/`):** Full 9-note interconnected vault with Graph View config, exact offsets, DataStore schemas, postmortem log, and Phase 2 roadmap.

### Fixed
- Merged all 3 XAPK splits (`base`, `config.arm64_v8a`, `config.xxhdpi`) properly via APKEditor 1.4.9 to prevent `Resources$NotFoundException` on `splash_background.xml`.
- Disabled APK v4 signing (`--v4-signing-enabled false`) so `adb` performs real full flash installs instead of broken `.idsig` IncFS incremental mounts.
- Resolved `SplashScreen` hang caused by early-returning `SettingsService::fetch`.

---

## [v1.0.0 — Initial Prototype] — 2026-11-21

### Added
- Initial reverse-engineering scaffold (`src/apk_analyzer.py`, `src/il2cpp_patcher.py`, `src/level_modifier.py`, `src/packager.py`, `src/pull_apk_from_device.py`, `src/workflow_runner.py`).
- First custom Level 1 (`C1_1e.map`) verification on Samsung Galaxy S23 Ultra (`SM_S918U`).
