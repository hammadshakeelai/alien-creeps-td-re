---
title: Playtest & Base Build v2.0 Manifest
tags: [release, build-manifest, playtest, v2]
status: verified-on-device
created: 2026-11-21
---

# 08 — Playtest & Base Build v2.0 Manifest

> Back to [[00 - Home (MOC)]] | Prev: [[07 - Phase 2 Roadmap (Custom Levels 52+)]]

---

## Base Build v2.0 Specifications

| Property | Value |
| :--- | :--- |
| **Target Base Version** | Alien Creeps TD `2.32.12` (`versionCode: 1788441680`) |
| **Output Artifact (local, `.gitignore`d)** | `AlienCreeps_Mod_v2.apk` (`114.76 MB`) |
| **Builder Script** | `src/build_clean_apk.py` |
| **Modified Files in APK** | `28` (1 native `.so` + 27 `DataSecure` encrypted JSON files) |
| **Signing Scheme** | APK Signature Scheme v1 + v2 + v3 (v4 disabled to avoid `.idsig`) |
| **Test Device** | Samsung Galaxy S23 Ultra (`SM_S918U`, Android 16 / API 36, `arm64-v8a`) |

---

## Verified Hardware Results (Samsung Galaxy S23 Ultra)

- [x] Installs cleanly via `adb install --no-incremental --user 0 -r AlienCreeps_Mod_v2.apk`
- [x] Proper launcher icon & app entry in Home Screen / App Drawer
- [x] Loads cleanly past Splash Screen in ~2s (no hang, zero crashes)
- [x] World Map HUD verified live:
  - **Stars:** `462 / 255` (all 51 Campaign/Veteran/Spec Ops stages + 57 Challenges open)
  - **Credits:** `10,000,699`
  - **Gems:** `1,199,997`
- [x] Custom Level 1 (`C1_1e.map`) verified live by user: **5,000 Gold**, **50 Lives**, **100 Energy**, **Custom Wave 4**
- [x] All 10 Heroes configured at Level 20 MAX (`634,400` XP, all abilities unlocked, `0.5s` respawn)
- [x] All 4 Support Call-Ins (`callin_bomb`, `callin_reinforcements`, `callin_cryobomb`, `callin_energyboost`) configured at `99,999` stock & `0.5s` cooldown
- [x] All 114 Research nodes unlocked & zeroed (`cost: 0`, `researchTime: 0`)
- [x] All 31 Tower Mods unlocked at max valid rarity
- [x] Ads disabled (`ads`, `adverts`, `advertsv2`)

---

## How to Reproduce Base Build v2.0 Locally

> [!note] Why `.apk` Binaries Are Not Committed to Git
> Proprietary base APKs/XAPKs and `mod.keystore` are excluded via `.gitignore` both to respect Outplay Entertainment's copyright and to stay under GitHub's 100 MB per-file limit. This repo tracks **100% of the reproducible build logic**.

1. Place your legally obtained base XAPK (`Alien+Creeps+TD_2.32.12_APKPure.xapk`) on disk and merge it once with APKEditor:
   ```powershell
   java -jar C:\tools\apkeditor\APKEditor.jar m -i "<path-to-xapk>" -o build\proper_merged.apk -f
   ```
2. Generate a local signing keystore once:
   ```powershell
   keytool -genkey -v -keystore mod.keystore -alias modkey -keyalg RSA -keysize 2048 -validity 10000 -storepass password123 -keypass password123 -dname "CN=AlienCreepsMod, OU=Gaming, O=ModCommunity, C=US"
   ```
3. Run the 1-command builder:
   ```powershell
   python src/build_clean_apk.py
   ```
4. Deploy cleanly onto a connected Android device:
   ```powershell
   adb shell pm clear --user 0 com.outplayentertainment.aliencreeps
   adb install --no-incremental --user 0 -r AlienCreeps_Mod_v2.apk
   ```
