---
title: Phase 2 — OMEGA SECTOR Expansion (Levels 51–60)
tags: [phase-2, custom-levels, dynamic-routes, teleporters, extra-heroes, omega-sector]
status: complete
created: 2026-11-21
---

# 09 — Phase 2: OMEGA SECTOR Expansion (`Levels 51–60`)

> Back to [[00 - Home (MOC)]] | Prev: [[08 - Playtest & Base Build v2.0 Manifest]]

Phase 2 upgrades the mod from a single-level proof of concept into a **10-Level, 30-Mission Custom Mega-Campaign (`Pins 51–60` / `C1_12–C1_21`)** built by [custom_levels_builder.py](../src/custom_levels_builder.py) and compiled into **`AlienCreeps_Mod_v4.apk` (`115.63 MB`)**, using **100% locally-bundled Area 1 assets** (zero DLC downloads required, zero breakage to existing Levels `1–50` + `M1`).

---

## Core Phase 2 Engineering Systems

### 1. True Green-Bar Extra Heroes (6 Controllable Heroes on Screen!)
Placing a unit from `Troops.objdef` (e.g., `RangeMiniHero` or `miniTank`) directly inside `map["objects"]` leaves it without a `TroopOwner` parent, resulting in a **red HP bar** and an idle unit (verified live in `v3` playtesting).

**Solution (`inject_allied_hero_defs`):**
- Clones `ArtilleryTowerSpec2` (`BehaviourTree: troopTower` + `TowerView: ArtilleryTower4b` + `TroopOwner: freeUnits=true`) into 3 non-sellable, map-wide (`range: 950`) Command Pads in `Towers.objdef`:
  - `AlliedHeroPad_Gatling` → spawns **`OmegaGatlingHero`** (`1,500 HP`, `50 HP/s` regen, `28–38 dmg @ 0.14s` vs ground+air, `Selectable`)
  - `AlliedHeroPad_Drone` → spawns **`OmegaSkyDroneHero`** (flying rocket/flashbang drone at `height: 90`, `range: 220`, `Selectable`)
  - `AlliedHeroPad_Commando` → spawns **2× `OmegaCommandoHero`** (`1,250 HP`, `armour: 2`, `ShieldNegateLauncher` shield-stripper + `42–50` burst, `Selectable`)
- Because `TroopOwner` lives on a `Towers.objdef` entity, `libvsearth.so` automatically assigns **Player Team (green HP bars)**, full autonomous combat, `4s` auto-respawn, and map-wide tap-and-move control — giving **6 controllable Heroes** (2 HUD Heroes + 4 Extra Allied Heroes) with **zero HUD crash**.

### 2. Dynamic Mid-Game Route Opening & Route Shifting
- **Dropship Belly Breach (`Level 51`):** `code 7` slides `dropship_door` (`dy=+80`) and `dropship_ramp` (`dy=-64`) open on Wave 4 with quake (`code 6`), fireball (`code 3`), and SFX (`code 9`), then dynamically shifts Dropship spawns west on Wave 10.
- **Triple Burrowing `TunnelBeast` Bosses (`Level 52`):** Preserves `TB1`/`TB2`/`TB3` and their destructible ground covers (`tb1cover`/`tb2cover`/`tb3cover`), firing `code 11` (`DestroyCover`, `Emerge`, `AcidSpit`, `SpawnYoung`, `Retreat`) to tear open underground breach lanes mid-battle.
- **Live Alien Teleporter Portals (`Levels 53, 56, 57, 58, 59, 60`):**
  - Waypoints flagged `"u": true` (`w: 0.1`) connected across the arena warp aliens instantaneously from `TPEntrance` to `TPExit` mid-march.
  - Paired with `EnemiesAlertTriggerTeleporter` + `Teleport_effect` (`assets/Particles/Teleport_effect.plist`, 100% locally bundled) for automatic portal VFX & `"teleport"` audio whenever aliens warp through.
- **Multi-Axis Flank Breaches & Aerial Corridors:** Every level adds 3–5 brand-new polyline routes terminating cleanly at the base map's real exit node, unlocked dynamically in mid-game waves with explosions & camera shake.

### 3. Automated Road-Safe & HUD-Safe Weapon Circle Engine
`_find_safe_spots()` evaluates a 24 px candidate grid across `1024×768` and verifies:
- `>= 42–48 px` minimum point-to-segment distance from every base road segment (no plot ever sits on top of a dirt road)
- `>= 64 px` minimum spacing between every `TowerPlot`, `SuperTower`, `AlliedHeroPad`, `GuardianPlot`, and `TunnelBeast`
- Strict exclusion masks for all 4 HUD corners (Hearts/Wave/`NEW`, Fast-Forward/Pause, Hero Portraits, 4 Call-In buttons)

### 4. Global Always-3-Stars-On-Win Patch
Every single `.map` file in the APK (**217 vanilla maps + 30 custom maps = 247 maps total**) has:
```json
"2stars": 0,
"3stars": 0
```
Winning **any** Campaign, Veteran, Spec Ops, or Custom level with even **1 life remaining** is guaranteed to award **3 Stars**.

---

## OMEGA SECTOR Level Roster (`Pins 51–60`)

| Pin | Map Code | Title | Local Arena | Waves | Plots | Teslas | Extra Heroes | Routes | Live Portals | Bosses (Final Wave) |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **51** | `C1_12` | **OMEGA BREACH** | `Level5.plist` (Dropship) | 20 | 25 | 2 | 4 | 10 | — | 4× Ion Tank |
| **52** | `C1_13` | **SUBTERRANEAN RIFT** | `Level_miniboss_area1.plist` | 20 | 24 | 2 | 4 | 8 | — | 3× TunnelBeast + 4× Ion Tank |
| **53** | `C1_14` | **PORTAL OVERDRIVE** | `Level_Challenge_1.plist` | 20 | 26 | 2 | 4 | 6 | 1 | 4× Ion Tank |
| **54** | `C1_15` | **SKYLINE APOCALYPSE** | `Level_Challenge_2.plist` | 20 | 25 | 2 | 4 | 6 | — | 4× Ion Tank |
| **55** | `C1_16` | **IRON CITADEL** | `Level4.plist` | 20 | 26 | 2 | 4 | 7 | — | 4× Ion Tank |
| **56** | `C1_17` | **CRIMSON CANYON** | `Extra1_1.plist` | 20 | 25 | 2 | 4 | 6 | 1 | 4× Ion Tank |
| **57** | `C1_18` | **VORTEX VALLEY** | `Extra1_2.plist` | 20 | 24 | 2 | 4 | 7 | 1 | 4× Ion Tank |
| **58** | `C1_19` | **PHANTOM CORRIDOR** | `Level3.plist` | 22 | 25 | 2 | 4 | 6 | 1 | 5× Ion Tank |
| **59** | `C1_20` | **TITAN GAUNTLET** | `Level2.plist` | 22 | 25 | 3 | 4 | 12 | 1 | 5× Ion Tank |
| **60** | `C1_21` | **HYPERION FINAL STAND** | `Extra1_3.plist` | 25 | 28 | 3 | 4 | 7 | 1 | 6× Ion Tank |

> [!tip] World Map Pin Safety (`0x0092f1f8`)
> Always set `"placeholder-type": "MapNode"` (never `"MapNodeMiniboss"`) for custom pins with `All.maplist` field `3 == null`. See [[06 - Debugging & Postmortem Log]] Bug 8 for the ARM64 disassembly proof.

---

## Related Notes
- [[05 - Map, Wave & Cooldown Formats]]
- [[06 - Debugging & Postmortem Log]]
- [[07 - Phase 2 Roadmap (Custom Levels 52+)]]
