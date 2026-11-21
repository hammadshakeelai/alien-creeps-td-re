---
title: Alien Creeps TD RE — Home (MOC)
aliases: [Home, MOC, Index]
tags: [moc, reverse-engineering, alien-creeps, android, arm64]
status: phase-1-complete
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

### Engineering Operations & Next Phases
- [[06 - Debugging & Postmortem Log]] — Chronological log of all 6 real-world hardware bugs diagnosed and solved via `adb logcat` on Samsung Galaxy S23 Ultra (`SM_S918U`).
- [[07 - Phase 2 Roadmap (Custom Levels 52+)]] — Blueprint for adding brand-new campaign maps (`52+`), custom world-map nodes, custom wave editors, and a level studio.
- [[08 - Playtest & Base Build v2.0 Manifest]] — Verified hardware playtest metrics, build hashes, and 1-command reproduction guide for Base Build `v2.0`.

---

## High-Level System Architecture

```mermaid
flowchart TD
    XAPK["Official XAPK (v2.32.12)<br/>base + arm64_v8a + xxhdpi"] --> MERGE["APKEditor 1.4.9<br/>Monolithic Merge + resources.arsc"]
    MERGE --> BINARY["lib/arm64-v8a/libvsearth.so<br/>Patch @ 0x009546AC: CBNZ -> B 0x009547E0"]
    MERGE --> ASSETS["assets/DataSecure/*<br/>Length-Seeded Rolling Cipher"]

    ASSETS --> SETTINGS["DefaultSettings.json<br/>All 5 DataStores + 0-Star Stargates"]
    ASSETS --> MAPS["All.maplist / All.challengeslist<br/>C1_1e.map (Custom Wave 4)"]
    ASSETS --> DEFS["16x .researchdef / 4x Call-In .upgradedef<br/>Objects.objdef / Guardians.objdef"]

    BINARY & SETTINGS & MAPS & DEFS --> PACK["src/build_clean_apk.py<br/>ZIP_STORED .so + zipalign -p 4 + apksigner (v1/v2/v3)"]
    PACK --> APK["AlienCreeps_Mod_v2.apk<br/>114.76 MB Standalone Build"]
```

---

## Current Project Status

| Phase | Scope | Status |
| :--- | :--- | :--- |
| **Phase 1** | Full RE, Crypto Crack, Server-Lock Patch, All Unlocks, Zero Cooldowns, Custom Level 1 Proof-of-Concept | **COMPLETE & VERIFIED ON DEVICE** |
| **Phase 2** | Brand-New Custom Levels (`52+`), World Map Node Injection, Custom Level Builder | **NEXT UP** |
| **Phase 3** | Interactive Visual Wave/Map Studio & Automated Mod Packager | **PLANNED** |
