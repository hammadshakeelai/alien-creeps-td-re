<p align="center">
  <img src="assets/banner.jpg" alt="Alien Creeps TD — Reverse Engineering & Modding Suite" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Target-Alien%20Creeps%20TD%20v2.32.12-00F0FF?style=for-the-badge&logo=android&logoColor=white" alt="Target Version" />
  <img src="https://img.shields.io/badge/Engine-Cocos2d--x%20%2F%20libvsearth.so-00FF88?style=for-the-badge" alt="Engine" />
  <img src="https://img.shields.io/badge/Arch-ARM64%20ELF64-FF4F8B?style=for-the-badge" alt="Architecture" />
  <img src="https://img.shields.io/badge/Build-v4.0%20OMEGA%20SECTOR-blueviolet?style=for-the-badge" alt="Build v4.0 OMEGA SECTOR" />
  <img src="https://img.shields.io/badge/Custom%20Levels-10%20Mega%20Levels%20(51--60)-orange?style=for-the-badge" alt="Custom Levels 51-60" />
  <img src="https://img.shields.io/badge/Status-Complete%20%26%20Closed-success?style=for-the-badge" alt="Status Complete and Closed" />
  <img src="https://img.shields.io/badge/Obsidian-Knowledge%20Base-7C3AED?style=for-the-badge&logo=obsidian&logoColor=white" alt="Obsidian KB" />
</p>

# Alien Creeps TD — Reverse Engineering & Modding Suite

A complete binary reverse-engineering research repository, reproducible single-APK modding toolchain, **10-Level "OMEGA SECTOR" Custom Campaign Compiler (`Levels 51–60`)**, and **Obsidian Knowledge Base** for **Alien Creeps TD** (`com.outplayentertainment.aliencreeps`, v2.32.12 — internal engine codename `Outplay::VersusEarth`).

> **Phase 2 (`v4.0` — OMEGA SECTOR) is live on physical hardware** (Samsung Galaxy S23 Ultra `SM_S918U`, Android 16 / API 36): includes everything from Base Build `v2.0` **PLUS 10 brand-new extra-hard, marathon dynamic-route custom levels (`Pins 51–60`, 30 missions)**, **24–28 weapon circles**, **2–3 Super-Tesla Coils**, **4 extra green-bar controllable allied heroes (6 Heroes total!)**, **mid-game Dropship/TunnelBeast/Teleporter Portal route breaches**, and **guaranteed 3 Stars on ANY win** across all 247 maps!

---

## Key Reverse-Engineering Discoveries

| Area | Finding |
| :--- | :--- |
| **True Engine** | **Cocos2d-x (C++)** + custom `Outplay::VersusEarth` runtime in `lib/arm64-v8a/libvsearth.so` (`17.4 MB`, ELF64 PIE, `PT_LOAD` segment 0 `vaddr == file_offset`) |
| **`DataSecure` Cipher** | Disassembled at `0x009781C0` (NEON + scalar tail): length-seeded rolling offset **`plain[i] = (enc[i] - (len + 1 + i)) & 0xFF`** with `\n\x00` terminator and **zero CRC/checksum** |
| **Server Settings Lock** | Patched 1 ARM64 instruction at **`0x009546AC`** inside `SettingsService::onResponse` (`CBNZ W8, 0x009547E0` → `B 0x009547E0`, `A8090035` → `4D000014`) to bypass remote `v1.5/settings/sku/ab` overwrites while cleanly firing `SplashScreen` listeners |
| **Universal Save Bootstrap** | Disassembled `Player::applyStartingState` (`0x00A255C8`) and RTTI/vtables via `.rela.dyn` — proved all 5 DataStores (`Bank`, `HeroDataStore`, `MapProgressDataStore`, `ResearchDataStore`, `TowerModDataStore`) load directly from `DefaultSettings.json -> newUserExperience.startingState` |
| **Split APK Merging** | APKEditor 1.4.9 properly fuses `base` + `config.arm64_v8a` + `config.xxhdpi` (`resources.arsc`) into one monolithic APK; signing with `--v4-signing-enabled false` prevents broken ADB `.idsig` incremental mounts |

---

## Build Pipeline Architecture

```mermaid
flowchart TD
    XAPK["Official XAPK (v2.32.12)<br/>base + config.arm64_v8a + config.xxhdpi"] --> MERGE["APKEditor 1.4.9<br/>Monolithic Merge + resources.arsc"]
    MERGE --> SO["lib/arm64-v8a/libvsearth.so<br/>Patch @ 0x009546AC (CBNZ -> B 0x009547E0)"]
    MERGE --> DS["assets/DataSecure/*<br/>Length-Seeded Rolling Cipher Codec"]

    DS --> SET["DefaultSettings.json<br/>5x DataStores + 0-Star Stargates + No Ads"]
    DS --> MAP["All.maplist / All.challengeslist<br/>C1_1e.map (5000 Gold, 50 Lives, Custom Wave 4)"]
    DS --> DEF["16x .researchdef / 4x Call-In .upgradedef<br/>Objects.objdef / Guardians.objdef (0.5s Cooldowns)"]

    SO & SET & MAP & DEF --> BUILD["src/build_clean_apk.py<br/>ZIP_STORED .so + zipalign -p 4 + apksigner (v1/v2/v3)"]
    BUILD --> OUT["AlienCreeps_Mod_v2.apk<br/>114.76 MB Standalone APK"]
```

---

## Base Build `v2.0` Feature Matrix

- **Infinite Currencies & Tactical Support Call-Ins (`Bank`):**
  - `9,999,999` Credits, `999,999` Gems, `99,999` Energy
  - `99,999` **Jet Airstrikes** (`callin_bomb`), `99,999` **Helicopter Backup** (`callin_reinforcements`), `99,999` **Cryo Bombs** (`callin_cryobomb`), `99,999` **Energy Boosts** (`callin_energyboost`)
  - `0` gem cost for in-game care packages & interactive tower refills
- **All 10 Heroes Unlocked & Maxed (`HeroDataStore` + `heroes.roster`):**
  - `HeroSarge`, `HeroRoxie`, `HeroApache`, `HeroMech`, `HeroPsyker`, `HeroElectro`, `LaserHero`, `HeroCyborg`, `HeroFreeze`, `HeroGravitas`
  - Every hero unlocked (`iap: null`, event gates removed), **Level 20 (MAX)**, `634,400` XP, all abilities researched, free level-ups (`0`), and **`0.5s` respawn** (`Guardians.objdef`)
- **All Levels & Modes Unlocked:**
  - All **51 Campaign / Veteran / Spec Ops maps** unlocked & 3-starred (`All.maplist` prerequisites cleared + `MapProgressDataStore` `462/255` stars)
  - All **57 Challenges** unlocked (`All.challengeslist`)
  - All Stargates zeroed across both `progression` and `v2.progression`
- **Zero Wait Times & Cooldowns:**
  - All **114 Research upgrades** unlocked + every `.researchdef` set to `cost: 0`, `researchTime: 0`
  - All **31 Tower Mods** unlocked at max valid rarity (`TowerModDataStore`)
  - **`0.5s` cooldown** for Airstrike, Helicopter Backup, Cryo Bomb, and Energy Boost across both `Objects.objdef` and `*.upgradedef`
  - Ad SDK flags disabled
- **Custom Level 1 Proof-of-Concept (`C1_1e.map`):**
  - **5,000 Gold**, **50 Lives**, **100 Energy**, and injected **Custom Wave 4**

---

## Phase 2 (`v4.0`) — OMEGA SECTOR Custom Expansion (`Levels 51–60`)

Built with [`src/custom_levels_builder.py`](src/custom_levels_builder.py) using **100% locally-bundled Area 1 arenas** (zero DLC downloads, zero breakage to Levels `1–50` + `M1`):

- **Always 3 Stars on Win (`2stars: 0, 3stars: 0`):** Applied globally across all **247 maps** (217 vanilla + 30 custom) — winning with even 1 life left always awards **3 Stars**.
- **6 Controllable Heroes on the Battlefield (Zero HUD Crash):** Injects 3 non-sellable `Towers.objdef` Command Pads (`AlliedHeroPad_Gatling`, `AlliedHeroPad_Drone`, `AlliedHeroPad_Commando`) spawning **4 player-team (green HP bar), map-wide selectable, auto-respawning Extra Heroes** (`OmegaGatlingHero`, `OmegaSkyDroneHero`, `2× OmegaCommandoHero`) alongside your 2 Level-20 HUD Heroes.
- **Dynamic Mid-Game Routes & Live Alien Teleporter Portals:** Animated Dropship doors/ramps (`code 7`), 3 Giant Burrowing `TunnelBeast` worm bosses (`code 11`), live `"u": true` wormhole teleporters (`Teleport_effect.plist`), exploding flank breaches, and mid-game route shifts across **10 unique mega-levels (30 missions)**:

| Pin | Code | Title | Arena | Waves | Plots | Teslas | Routes | Highlight Mechanic |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| **51** | `C1_12` | **OMEGA BREACH** | `Level5.plist` | 20 | 25 | 2 | 10 | Dropship door/ramp breach + West shift + NW/East flank breaches + 4 Ion Tanks |
| **52** | `C1_13` | **SUBTERRANEAN RIFT** | `Level_miniboss_area1.plist` | 20 | 24 | 2 | 8 | **3 Burrowing `TunnelBeast` Worm Bosses** smashing covers mid-game + 4 Ion Tanks |
| **53** | `C1_14` | **PORTAL OVERDRIVE** | `Level_Challenge_1.plist` | 20 | 26 | 2 | 6 | **Live Mid-Game Alien Teleporter Portals** warping armies across lanes + 4 Ion Tanks |
| **54** | `C1_15` | **SKYLINE APOCALYPSE** | `Level_Challenge_2.plist` | 20 | 25 | 2 | 6 | Twin-Bridge siege + North/South breaches + Mid-Bridge shift + heavy aerial armadas |
| **55** | `C1_16` | **IRON CITADEL** | `Level4.plist` | 20 | 26 | 2 | 7 | 4 mid-game canyon bypass & flank breaches converging on the Western Gate |
| **56** | `C1_17` | **CRIMSON CANYON** | `Extra1_1.plist` | 20 | 25 | 2 | 6 | Twin-flank gorge + Summit breach + **Live Mid-Canyon Warp Portal** |
| **57** | `C1_18` | **VORTEX VALLEY** | `Extra1_2.plist` | 20 | 24 | 2 | 7 | Forward Outpost + **Live Teleporter Warp** + North Overpass & South Riverbed breaches |
| **58** | `C1_19` | **PHANTOM CORRIDOR** | `Level3.plist` | 22 | 25 | 2 | 6 | Stealth/Teleporter Jungle Nightmare + **Live Portal** + 5 Ion Tank Bosses |
| **59** | `C1_20` | **TITAN GAUNTLET** | `Level2.plist` | 22 | 25 | 3 | 12 | **Triple Super-Tesla** Highway Fortress + **Live Portal** + 5 Ion Tank Bosses |
| **60** | `C1_21` | **HYPERION FINAL STAND** | `Extra1_3.plist` | **25** | **28** | **3** | 7 | **Ultimate Boss Finale:** **Live Portal**, 28 plots, 3 Teslas, **6 Ion Tank Bosses** |

---

## Obsidian Knowledge Base (`obsidian-kb/`)

This repository includes a complete, graph-linked **Obsidian Vault** in [`obsidian-kb/`](obsidian-kb/):

1. Open **Obsidian** → **Open folder as vault** → select `obsidian-kb/`.
2. Start at [`00 - Home (MOC).md`](obsidian-kb/00%20-%20Home%20(MOC).md) or open **Graph View** (`Ctrl+G`) to browse color-coded technical notes:
   - [`01 - Architecture & Split APK Pipeline.md`](obsidian-kb/01%20-%20Architecture%20%26%20Split%20APK%20Pipeline.md)
   - [`02 - DataSecure Encryption Specification.md`](obsidian-kb/02%20-%20DataSecure%20Encryption%20Specification.md)
   - [`03 - Native Binary Patches (libvsearth.so).md`](obsidian-kb/03%20-%20Native%20Binary%20Patches%20(libvsearth.so).md)
   - [`04 - DataStore Schemas & Save Architecture.md`](obsidian-kb/04%20-%20DataStore%20Schemas%20%26%20Save%20Architecture.md)
   - [`05 - Map, Wave & Cooldown Formats.md`](obsidian-kb/05%20-%20Map%2C%20Wave%20%26%20Cooldown%20Formats.md)
   - [`06 - Debugging & Postmortem Log.md`](obsidian-kb/06%20-%20Debugging%20%26%20Postmortem%20Log.md)
   - [`07 - Phase 2 Roadmap (Custom Levels 52+).md`](obsidian-kb/07%20-%20Phase%202%20Roadmap%20(Custom%20Levels%2052%2B).md)
   - [`08 - Playtest & Base Build v2.0 Manifest.md`](obsidian-kb/08%20-%20Playtest%20%26%20Base%20Build%20v2.0%20Manifest.md)
   - [`09 - Phase 2 OMEGA SECTOR (Levels 51-60).md`](obsidian-kb/09%20-%20Phase%202%20OMEGA%20SECTOR%20(Levels%2051-60).md)

---

## Repository Structure

```text
├── assets/
│   └── banner.jpg                  # Custom sci-fi HUD repository banner
├── custom_levels/
│   └── stage_51_custom_waves.json  # Template custom stage blueprint
├── obsidian-kb/                    # Full Obsidian Vault (open directly in Obsidian)
│   ├── .obsidian/graph.json        # Pre-configured Graph View tag colors
│   ├── 00 - Home (MOC).md
│   └── 01..09 *.md
├── scripts/
│   └── re/                         # 41 standalone RE inspection, ARM64 disasm & APK verification scripts
├── src/
│   ├── build_clean_apk.py          # Primary 1-command v4.0 OMEGA SECTOR compiler & signer
│   ├── custom_levels_builder.py    # 10-Level (51-60) dynamic-route, portal & 6-Hero level compiler
│   ├── apply_level1_mod.py         # Standalone Level 1 & DefaultSettings modifier
│   ├── apk_analyzer.py             # APK / XAPK inspector
│   ├── il2cpp_patcher.py           # ARM64/ARMv7 native binary patch helper
│   ├── level_modifier.py           # Procedural wave generator & schema helper
│   ├── packager.py                 # APKTool / zipalign / apksigner wrapper
│   ├── fix_manifest.py             # AndroidManifest sanitizer
│   ├── pull_apk_from_device.py     # ADB base APK extractor
│   ├── workflow_runner.py          # End-to-end automation runner
│   └── test_on_emulator.bat        # 1-click AVD boot + install helper
├── CHANGELOG.md
├── LICENSE
└── README.md
```

---

## Quick Start — Reproducing `v4.0` OMEGA SECTOR Build

> **Legal Notice:** No proprietary game binaries (`.apk`, `.xapk`, `.so`), extracted assets, or private signing keystores are included in this repository (see `.gitignore`). Supply your own legally obtained copy of Alien Creeps TD `v2.32.12` to build locally.

### Prerequisites
- Python 3.10+
- Java JDK 17+ (`keytool`)
- Android SDK Build-Tools (`zipalign`, `apksigner`) & Platform-Tools (`adb`)
- [REAndroid/APKEditor](https://github.com/REAndroid/APKEditor/releases) (`APKEditor.jar`)

### Build & Install Steps
```powershell
# 1. Merge your legally obtained v2.32.12 XAPK into a clean monolithic base APK
java -jar C:\tools\apkeditor\APKEditor.jar m -i "<path-to-xapk>" -o build\proper_merged.apk -f

# 2. Generate a local signing keystore (first time only)
keytool -genkey -v -keystore mod.keystore -alias modkey -keyalg RSA -keysize 2048 -validity 10000 -storepass password123 -keypass password123 -dname "CN=AlienCreepsMod, OU=Gaming, O=ModCommunity, C=US"

# 3. Build, align, and sign AlienCreeps_Mod_v4.apk (v1/v2/v3, NO v4 .idsig)
python src/build_clean_apk.py

# 4. Install cleanly onto your Android device via USB (fresh data so startingState applies)
adb shell pm clear --user 0 com.outplayentertainment.aliencreeps
adb install --no-incremental --user 0 -r AlienCreeps_Mod_v4.apk
```

---

## Project Closure & Roadmap

> **Project Closed (`v4.0.0-omega-sector`):** All research, tooling, custom campaign expansion (`Levels 51–60`), and Obsidian documentation goals are complete and archived.

- [x] **Phase 1 (Complete):** Reverse-engineer `libvsearth.so`, crack `DataSecure` crypto, bypass remote settings overwrite without hanging `SplashScreen`, unlock all 51 levels + 57 challenges + 10 Level-20 heroes + 114 researches + 31 tower mods + infinite call-ins with 0.5s cooldowns, verify Custom Level 1 on real hardware, build Obsidian Knowledge Base.
- [x] **Phase 2 (Complete — `v4.0` OMEGA SECTOR):** Reverse-engineered World Map layouts (`WorldMap.layout` / `AltWorldMap.layout`), cracked the 31-bit SDBM enemy hash registry, engineered 6-Hero player-team `TroopOwner` Command Pads + Live Teleporter Portals + Triple TunnelBeasts + automated road-safe `TowerPlot` geometry, shipped **10 brand-new mega-levels (`Pins 51–60`, 30 missions)** and global **Always-3-Stars-On-Win**.
- [ ] **Future Idea (Deferred):** Visual drag-and-drop wave/socket editor for designing and packaging custom levels.

---

## Disclaimer

This project is created strictly for **educational, personal interoperability, and game reverse-engineering research**. All trademarks, game names, and original assets belong to **Outplay Entertainment Ltd.** No copyrighted game files are distributed in this repository.
