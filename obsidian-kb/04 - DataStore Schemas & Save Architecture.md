---
title: DataStore Schemas & Save Architecture
tags: [datastores, save-format, heroes, bank, json-schema]
status: verified-on-device
created: 2026-11-21
---

# 04 — DataStore Schemas & Save Architecture

> Back to [[00 - Home (MOC)]] | Prev: [[03 - Native Binary Patches (libvsearth.so)]] | Next: [[05 - Map, Wave & Cooldown Formats]]

---

## 1. How `newUserExperience.startingState` Works

Disassembly of `Player::applyStartingState` (`0x00A255C8`) proved that on fresh player initialization, the engine loops over **every registered `DataStore`** and deserializes its exact JSON payload directly from `DefaultSettings.json`:

```cpp
for (DataStore* store : this->dataStores) {
    const char* name = store->getName();           // vtable +0x20
    Json::Value& entry = startingState[name];
    store->deserialize(entry["d"], entry["v"].asInt()); // vtable +0x38
}
```

This lets us cleanly bootstrap a 100%-unlocked game state purely via `DefaultSettings.json` without risky save-file injection or root access.

---

## 2. Verified DataStore Schemas

### A. `Bank` (`v: 0`) — Currencies & Support Call-Ins
All currencies and in-battle tactical support call-ins live inside `Bank.d.balances`:

```json
"Bank": {
  "d": {
    "balances": {
      "credit": 9999999,
      "gem": 999999,
      "energy": 99999,
      "callin_bomb": 99999,
      "callin_reinforcements": 99999,
      "callin_cryobomb": 99999,
      "callin_energyboost": 99999
    }
  },
  "v": 0
}
```

| Currency Key | In-Game Item |
| :--- | :--- |
| `credit` | Gold Coins / Credits |
| `gem` | Premium Gems |
| `energy` | Mission / Tesla Energy |
| `callin_bomb` | **Jet Airstrike** |
| `callin_reinforcements` | **Helicopter Backup / Reinforcements** |
| `callin_cryobomb` | **Cryo Bomb** |
| `callin_energyboost` | **Energy Boost / Fusion Cell** |

---

### B. `HeroDataStore` (`v: 0`) — All 10 Heroes at Max Level 20
Verified from `HeroDataStore::serialize` (`0x007A9D78`) and `HeroDataStore::deserialize` (`0x007A9FEC`):

- All 10 heroes (`HeroSarge`, `HeroRoxie`, `HeroApache`, `HeroMech`, `HeroPsyker`, `HeroElectro`, `LaserHero`, `HeroCyborg`, `HeroFreeze`, `HeroGravitas`) max out at **`level: 20`** and **`xp: 634400`** in their `.herodef` files.
- To remove all paywalls/event locks, strip `eventName` and `assosiatedIAPs` from `DefaultSettings.json -> heroes.roster` and set `"iap": null` on every entry.

```json
"HeroDataStore": {
  "d": {
    "selected": "HeroSarge",
    "selected2": "HeroRoxie",
    "HeroSarge": {
      "level": 20,
      "xp": 634400,
      "pendingXP": 0,
      "needsAttention": false,
      "researched": [
        "HeroSargeBodyArmor",
        "HeroSargeGrenadeCoolDUpgrade",
        "HeroSargeRage",
        "HeroSargeGrenadeUpgrade",
        "HeroSargeBountyHunter"
      ]
    }
  },
  "v": 0
}
```

---

### C. `MapProgressDataStore` (`v: 1`) — All Campaign, Veteran & Spec Ops Maps
Verified from `MapProgressDataStore::deserialize` (`0x007AD7E4`, `v <= 1` path at `0x007AD87C`):

```json
"MapProgressDataStore": {
  "d": [
    { "n": "C1_0e", "s": 3, "c": 1 },
    { "n": "C1_1e", "s": 3, "c": 1 },
    { "n": "C1_1n", "s": 3, "c": 1 },
    { "n": "C1_1h", "s": 3, "c": 1 }
  ],
  "v": 1
}
```
- `n`: Map code + difficulty suffix (`e` = Campaign/Easy, `n` = Veteran, `h` = Spec Ops)
- `s`: Stars earned (`3`)
- `c`: Completions count (`1`)

> [!note] Star Count Result
> Pre-populating all 51 maps across `e`, `n`, `h` + `C1_0e` yields **`462/255` stars** on the World Map HUD, opening every region, mode, and achievement instantly.

---

### D. `ResearchDataStore` (`v: 0`) — All 114 Tower & Support Upgrades
```json
"ResearchDataStore": {
  "d": {
    "researched": ["ArtilleryStarting", "ArtilleryBoost1", "...114 unique IDs..."]
  },
  "v": 0
}
```

---

### E. `TowerModDataStore` (`v: 0`) — All 31 Tower Mods
Verified from `TowerModDataStore::deserialize` (`0x007CB870` – `0x007CBD94`):

```json
"TowerModDataStore": {
  "d": {
    "activeMods": [],
    "availableMods": [
      { "type": "critChance-ArtilleryTower", "rarity": 2, "value": 15, "new": false },
      { "type": "firestormBomb-Airstrikes", "rarity": 0, "value": 0, "new": false }
    ]
  },
  "v": 0
}
```
> [!tip] Safe Rarity Resolution
> Cross-reference each mod's `type` (`<modName>-<category>`) against `DefaultSettings.json -> towerMods[category][modName]` to pick the highest non-null rarity tier and max bonus value without causing out-of-bounds rarity crashes.

---

## Related Notes
- [[03 - Native Binary Patches (libvsearth.so)]]
- [[05 - Map, Wave & Cooldown Formats]]
- [[08 - Playtest & Base Build v2.0 Manifest]]
