---
title: Alien Creeps TD RE — Home (MOC)
aliases: [Home, MOC, Index]
tags: [moc, reverse-engineering, alien-creeps, android, arm64]
status: phase-2-complete
target_version: 2.32.12 (1788441680)
created: 2026-11-21
---

# Alien Creeps TD — Reverse Engineering Knowledge Base

> [!abstract] Project Mission
> Complete binary analysis, cryptographic specification, save-store architecture, and reproducible custom-level modding pipeline for **Alien Creeps TD** (`com.outplayentertainment.aliencreeps`, v2.32.12 — internal codename **`Outplay::VersusEarth`**).

---

## Knowledge Graph (Map of Content)

### Core Technical Research
- [[01 - Architecture & Split APK Pipeline]] — Engine discovery (`Cocos2d-x` + `libvsearth.so`), XAPK 3-split merging via APKEditor, `zipalign -p 4`, and signing without v4 `.idsig`.
- [[02 - DataSecure Encryption Specification]] — Full ARM64 disassembly (`0x009781C0`) and mathematical proof of Outplay's length-seeded rolling cipher (`plain[i] = (enc[i] - (len + 1 + i)) & 0xFF`).
- [[03 - Native Binary Patches (libvsearth.so)]] — ELF64 `PT_LOAD` mapping, RTTI/vtable extraction via `.rela.dyn`, and the surgical `SettingsService::onResponse` patch (`0x009546AC`).
- [[04 - DataStore Schemas & Save Architecture]] — Verified C++ `serialize`/`deserialize` formats for `Bank`, `HeroDataStore`, `MapProgressDataStore`, `ResearchDataStore`, and `TowerModDataStore`.
- [[05 - Map, Wave & Cooldown Formats]] — Complete `.map`, `All.maplist`, `All.challengeslist`, `Objects.objdef`, `Guardians.objdef`, `.researchdef`, and `.upgradedef` anatomy.

### Engineering Operations & Custom Campaigns
- [[06 - Debugging & Postmortem Log]] — Chronological log of all 8 real-world hardware bugs diagnosed and solved via `adb logcat` on Samsung Galaxy S23 Ultra (`SM_S918U`).
- [[07 - Phase 2 Roadmap (Custom Levels 52+)]] — Blueprint and completed milestones for adding brand-new custom stages (`51–60`), dynamic routes, and extra heroes.
- [[08 - Playtest & Base Build v2.0 Manifest]] — Verified hardware playtest metrics, build hashes, and 1-command reproduction guide for Base Build `v2.0`.
- [[09 - Phase 2 OMEGA SECTOR (Levels 51-60)]] — Full technical dossier for the 10-Level, 30-Mission **OMEGA SECTOR** expansion (`Pins 51–60`), 6-Hero Allied Command Pads, Live Teleporter Portals, TunnelBeast Bosses, and Global Always-3-Stars patch.

---

## High-Level System Architecture

```mermaid
flowchart TD
    XAPK["Official XAPK (v2.32.12)<br/>base + arm64_v8a + xxhdpi"] --> MERGE["APKEditor 1.4.9<br/>Monolithic Merge + resources.arsc"]
    MERGE --> BINARY["lib/arm64-v8a/libvsearth.so<br/>Patch @ 0x009546AC: CBNZ -> B 0x009547E0"]
    MERGE --> ASSETS["assets/DataSecure/*<br/>Length-Seeded Rolling Cipher"]

    ASSETS --> SETTINGS["DefaultSettings.json<br/>All 5 DataStores + 0-Star Stargates"]
    ASSETS --> MAPS["247 Maps (Always 3-Star) + 10 OMEGA SECTOR Levels<br/>Pins 51-60 / Dynamic Routes / Portals / TunnelBeasts"]
    ASSETS --> DEFS["16x .researchdef / 4x Call-In .upgradedef<br/>Towers.objdef + Troops.objdef (4 Extra Controllable Heroes)"]

    BINARY & SETTINGS & MAPS & DEFS --> PACK["src/build_clean_apk.py + custom_levels_builder.py<br/>ZIP_STORED .so + zipalign -p 4 + apksigner (v1/v2/v3)"]
    PACK --> APK["AlienCreeps_Mod_v4.apk<br/>115.63 MB Standalone Build"]
```

---

## Current Project Status

| Phase | Scope | Status |
| :--- | :--- | :--- |
| **Phase 1** | Full RE, Crypto Crack, Server-Lock Patch, All Unlocks, Zero Cooldowns, Custom Level 1 Proof-of-Concept | **COMPLETE & VERIFIED ON DEVICE** |
| **Phase 2** | **OMEGA SECTOR (`Levels 51–60`, 30 Missions)**: Dynamic Mid-Game Breaches, Live Teleporter Portals, TunnelBeasts, 24–28 Weapon Circles, 6 Controllable Heroes, Global Always-3-Stars | **COMPLETE & DEPLOYED (`v4.0`)** |
| **Phase 3** | Interactive Visual Wave/Map Studio & Automated Mod Packager | **PLANNED** |
