---
title: Map, Wave & Cooldown Formats
tags: [maps, waves, cooldowns, level-design, json]
status: verified-on-device
created: 2026-11-21
---

# 05 — Map, Wave & Cooldown Formats

> Back to [[00 - Home (MOC)]] | Prev: [[04 - DataStore Schemas & Save Architecture]] | Next: [[06 - Debugging & Postmortem Log]]

---

## 1. Map File Anatomy (`.map`)

Every level lives under `assets/DataSecure/Levels/Area<1..5>/<Code><e|n|h>.map` (e.g. `C1_1e.map`).

### Top-Level Keys
```json
{
  "description": {
    "2stars": 15,
    "3stars": 20,
    "defaultSecondaryHero": "",
    "enemyAssets": ["Aliens1.plist"],
    "energy": 100,
    "fileVersion": 472,
    "formatVersion": 0,
    "gold": 5000,
    "lives": 50,
    "nClouds": 0,
    "research": 0,
    "scrollLayers": [],
    "sizeX": 1024,
    "sizeY": 768,
    "spriteSheetName": "Level1.plist",
    "themeId": 1
  },
  "effects": [...],
  "metaObjects": [...],
  "objects": [...],
  "overlay": [...],
  "path": [...],
  "upgrades": [...],
  "waves": [...]
}
```

### Wave Entry Format
Each element in `waves` defines one enemy wave:
```json
{
  "enemies": [
    [0.5, 1, 0, 0, 1218609104],
    [1.0, 1, 0, 1, 1218609104],
    [3.5, 10, "Target1", "Lvl1_DropPod_Object_1"],
    [15.0, 0, 0, 1, 1321273023]
  ],
  "prelaunchReward": 50
}
```
- Field `[0]`: Spawn timestamp in seconds from wave start (`float`)
- Field `[1]`: Event/spawn type (`1` = standard creep spawn, `10` = drop pod / special event, `0` = wave-end / special trigger)
- Field `[2]`: Path / route index (`int`) or target name (`string`)
- Field `[3]`: Lane/subpath index (`0`, `1`, `2`)
- Field `[4]`: Enemy template hash ID (`1218609104`, `1321273023`, etc.)

---

## 2. World Map Registry (`All.maplist` & `All.challengeslist`)

### `All.maplist` (51 Entries)
Each row in `maps` is a 7-tuple:
```json
["2", "C1_9", "C1_1", null, null, 0, 0]
```
| Index | Meaning | Mod Action |
| :---: | :--- | :--- |
| `0` | Display label on World Map (`"1"`, `"M1"`, ..., `"50"`) | Custom levels in Phase 2 will use `"51"`, `"52"`, ... |
| `1` | Map code prefix (`"C1_9"` → loads `C1_9e.map`, `C1_9n.map`, `C1_9h.map`) | Points to map files |
| `2` | **Prerequisite map code** (`"C1_1"`) | Set to **`null`** to unlock immediately |
| `3` | Boss marker (`"miniboss"` / `"boss"` / `null`) | Optional |
| `4` | Intro dialogue trigger (`"MiniBoss1Intro"` / `null`) | Optional |
| `5–6` | Flags / metadata | `0, 0` |

### `All.challengeslist` (57 Entries)
Set `"minCampaignLevel": ""` on every entry to remove campaign prerequisites for all challenges.

### Stargates (`DefaultSettings.json`)
Stargates exist in **TWO** places — both must be zeroed:
1. `progression.stargates[]` (`C2_1`, `C3_1`, `C4_6`, `C5_1`)
2. `v2.progression.stargates[]` (`C1_5`, `C2_5`, `C3_5`, `C4_5`)

---

## 3. Cooldowns & Wait Times (The `.upgradedef` Override Trap)

> [!warning] Don't Only Edit `Objects.objdef`!
> Support call-in base cooldowns live in `Objects.objdef` (`CommandAbilityHolder`), **BUT** when research upgrades are unlocked, `*.upgradedef` uses `"action": "set"` to **overwrite** those cooldowns back to 10s–120s! You MUST patch **both** files.

| System | Files Modified | Modded Value |
| :--- | :--- | :--- |
| **Jet Airstrike (`Bomb`)** | `Objects.objdef` + `Bomb.upgradedef` | `0.5s` (was `40s` / `20s`) |
| **Helicopter Backup (`Reinforce`)** | `Objects.objdef` + `Reinforcement.upgradedef` | `0.5s` (was `20s` / `10s`) |
| **Cryo Bomb (`CryoBomb`)** | `Objects.objdef` + `CryoBomb.upgradedef` | `0.5s` (was `55s` / `30s`) |
| **Energy Boost (`EnergyBoost`)** | `Objects.objdef` + `EnergyBoost.upgradedef` | `0.5s` (was `180s` / `120s`) |
| **Hero Respawn** | `Guardians.objdef` (`GuardianState.resurrectionTime`) | `0.5s` (was `5s+`) |
| **Research Timers & Costs** | All 16 `*.researchdef` files | `cost: 0`, `researchTime: 0` |
| **Gift / Ticket Timers** | `DefaultSettings.json` (`callins.appGift` + `v2.callins.appGift`) | `0s` |

*(We use `0.5s` rather than `0.0s` for active in-battle ability cooldowns — matching Outplay's own `Reinforce-Tutorial` cooldown of `0.5` — so cooldown progress-bar shaders never divide by zero.)*

---

## Related Notes
- [[02 - DataSecure Encryption Specification]]
- [[04 - DataStore Schemas & Save Architecture]]
- [[07 - Phase 2 Roadmap (Custom Levels 52+)]]
