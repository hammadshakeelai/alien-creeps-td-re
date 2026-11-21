---
title: Debugging & Postmortem Log
tags: [debugging, postmortem, android, adb, logcat]
status: resolved
created: 2026-11-21
---

# 06 — Debugging & Postmortem Log

> Back to [[00 - Home (MOC)]] | Prev: [[05 - Map, Wave & Cooldown Formats]] | Next: [[07 - Phase 2 Roadmap (Custom Levels 52+)]]

All bugs below were encountered and verified on real hardware (**Samsung Galaxy S23 Ultra `SM_S918U`**, Android 16 / API 36).

---

## Bug 1: `INSTALL_PARSE_FAILED_MANIFEST_MALFORMED` (`@null` meta-data)
- **Symptom:** `adb install` rejected the APK at `AndroidManifest.xml` line 109 (`<meta-data android:resource="@null"/>`).
- **Root Cause:** `apktool` decoded `default_notification_icon` as `@null` because `notification.png` lived in the unmerged `config.xxhdpi.apk` split.
- **Fix:** Switched from naive ZIP merging + `apktool` to **APKEditor 1.4.9**, which properly merges split `resources.arsc` tables without corrupting manifest metadata.

---

## Bug 2: Broken ADB Incremental Install (`.idsig`)
- **Symptom:** A 140 MB APK "installed" in `1011 ms`, never showed up properly on the home screen, and caused UI/launcher hangs after ADB closed.
- **Root Cause:** Android SDK Build-Tools 35's `apksigner` generates a v4 signature sidecar (`*.apk.idsig`) by default. When `adb install` sees `.idsig`, it mounts an **IncFS incremental stream** that reads APK blocks over USB from the PC's ADB daemon. When the command shell exited and closed ADB, every file read from the APK hung/failed.
- **Fix:**
  1. Always sign with `--v4-signing-enabled false` (v1/v2/v3 only — zero `.idsig`).
  2. Always install with `adb install --no-incremental --user 0 -r <apk>`.

---

## Bug 3: Broken Split Resource Table (`splash_background.xml`)
- **Symptom:** App crashed on first frame; Android popped up *"This app has a bug. Try clearing cache."*
- **Logcat Proof:**
  ```text
  Caused by: android.content.res.Resources$NotFoundException: File res/drawable/splash_background.xml
  Caused by: XmlPullParserException: Binary XML file line #8: <bitmap> requires a valid 'src' attribute
  ```
- **Root Cause:** Raw ZIP merging of `config.xxhdpi.apk` copied PNGs without merging `config.xxhdpi.apk`'s `resources.arsc` entries for `splash.jpg` and `ic_launcher.png`.
- **Fix:** Proper split merge with `APKEditor.jar m` + preserving `ZIP_STORED` on `resources.arsc` and `lib/**/*.so`.

---

## Bug 4: Fixed-Seed `DataSecure` Encryption Mismatch
- **Symptom:** Re-encrypting modified `DefaultSettings.json` or `.map` files with a fixed seed (`77` or `41`) broke decryption whenever byte length changed.
- **Root Cause:** Disassembly of `0x009781C0` revealed `AND W9, W21, #0xFF` followed by `ADD W9, W9, #1` — the seed is dynamically computed as **`(len(file) + 1) % 256`**, NOT a fixed constant.
- **Fix:** Updated `encrypt_datasecure()` to compute `n = len(plain_bytes)` dynamically and append `\n\x00`. Verified with automated round-trip assertions.

---

## Bug 5: Remote Server Overwriting `DefaultSettings.json`
- **Symptom:** Custom Level 1 (`C1_1e.map` — 5,000 Gold, 50 Lives, 4 Waves) worked immediately, but Bank balances and Heroes on the World Map stayed at default values.
- **Root Cause:** `SettingsService::fetch` (`0x00953A0C`) queried `v1.5/settings/sku/ab` during the splash screen, downloaded Outplay's live config, and overwrote our local `DefaultSettings.json` before `Player::applyStartingState` ran.
- **Fix:** Patched `SettingsService::onResponse` (`0x009546AC`) to skip applying remote settings + locked `updatedAt: 2147483647`.

---

## Bug 6: Infinite SplashScreen Loading Hang
- **Symptom:** After patching `SettingsService::fetch` (`0x00953A0C`) directly to `RET`, the game froze indefinitely on the loading screen.
- **Root Cause:** `SplashScreen` (`0x00994EF0`) registers a listener callback onto `SettingsService` and waits for `SettingsService::notifyListeners` (`0x009547E0`) before transitioning to the World Map. Early `RET` prevented `0x009547E0` from ever executing.
- **Fix:** Reverted `0x00953A0C` and patched `0x009546AC` (`CBNZ W8, 0x009547E0` → `B 0x009547E0`), using Outplay's own skip-overwrite jump straight into the listener callback loop. Boot time dropped to ~2 seconds with all modded DataStores active (`462/255` stars, `10,000,699` credits, `1,199,997` gems).

---

## Bug 7: Red-Bar Idle Extra Troops Placed Directly in `map["objects"]` (`v3.0`)
- **Symptom:** Placing `RangeMiniHero` and `miniTank` directly in `C1_12e.map -> objects` spawned them visually on the map, but their HP bars turned **red** and they did not fight alongside the player's heroes.
- **Root Cause:** Direct `map["objects"]` troop spawns lack a `TroopOwner` parent component, so `libvsearth.so` never binds them to the Player Team or a rally controller.
- **Fix:** Added 3 custom non-sellable `Towers.objdef` Command Pads (`AlliedHeroPad_Gatling`, `AlliedHeroPad_Drone`, `AlliedHeroPad_Commando`, cloned from `ArtilleryTowerSpec2` with `TroopOwner` `freeUnits: true`, `range: 950`, `timeToRespawn: 4`) spawning 3 custom `Selectable` hero-tier units in `Troops.objdef` (`OmegaGatlingHero`, `OmegaSkyDroneHero`, `OmegaCommandoHero`). Because `Towers.objdef` entities belong to the Player Team, all 4 extra heroes spawn with **green HP bars**, fight autonomously, respawn every 4s, and move map-wide.

---

## Bug 8: `SIGSEGV` NULL Dereference on World Map (`0x0092f1f8`) via `MapNodeMiniboss`
- **Symptom:** App crashed with `Fatal signal 11 (SIGSEGV), fault addr 0x0` at `libvsearth.so + 0x0092f1f8` right after accepting TOS when Pin `60` (`C1_21`) used `"placeholder-type": "MapNodeMiniboss"`.
- **Root Cause:** ARM64 disassembly at `0x0092f1d8..0x0092f204`:
  ```asm
  0x0092f1d8: ldr  x8, [x19, #0x360]      ; mapInfo
  0x0092f1dc: ldr  w8, [x8, #0xb0]        ; 1 if All.maplist[3] == "miniboss", else 0
  0x0092f1e0: cmp  w8, #1
  0x0092f1e4: b.eq 0x0092f208             ; skip StarGateMapNode lookup for true minibosses
  0x0092f1e8: adrp/add x1, "StarGateMapNode"
  0x0092f1f4: bl   findChildByName        ; returns NULL on MapNodeMiniboss.layout!
  0x0092f1f8: ldr  x8, [x0]               ; CRASH: NULL deref!
  ```
  `MapNode.layout` contains a `"StarGateMapNode"` child, whereas `MapNodeMiniboss.layout` does **not** — it is only safe when `All.maplist` column 3 is `"miniboss"`.
- **Fix:** Switched Pin `60` to `"placeholder-type": "MapNode"`. World Map loaded cleanly with all 61 pins (`1–50`, `M1`, `51–60`) and zero crashes.

---

## Related Notes
- [[01 - Architecture & Split APK Pipeline]]
- [[02 - DataSecure Encryption Specification]]
- [[03 - Native Binary Patches (libvsearth.so)]]
- [[09 - Phase 2 OMEGA SECTOR (Levels 51-60)]]
