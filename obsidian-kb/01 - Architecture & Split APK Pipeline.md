---
title: Architecture & Split APK Pipeline
tags: [architecture, cocos2dx, apk, xapk, apkeditor, android]
status: verified
created: 2026-11-21
---

# 01 — Architecture & Split APK Pipeline

> Back to [[00 - Home (MOC)]] | Next: [[02 - DataSecure Encryption Specification]]

---

## 1. Engine Discovery (Myth vs Reality)

Public modding forums frequently assume *Alien Creeps TD* runs on Unity (`libil2cpp.so`). Direct binary inspection of **v2.32.12** (`versionCode: 1788441680`) proved otherwise:

| Component | Actual Value |
| :--- | :--- |
| **Engine** | **Cocos2d-x (C++)** + Outplay proprietary framework (`Outplay::VersusEarth` & `Outplay::CocosKit`) |
| **Main Native Binary** | `lib/arm64-v8a/libvsearth.so` (`17,413,960` bytes, ELF64 AArch64 PIE) |
| **Launcher Activity** | `com.outplayentertainment.aliencreeps.AlienCreepsActivity` (extends `OutplayActivity` → `Cocos2dxActivity`) |
| **Audio Engine** | Cricket Audio 1.6.6 (`.ckb` banks in `assets/Audio/`) |
| **Game Data Store** | `assets/DataSecure/` — 500+ encrypted JSON definitions (`.map`, `.challenge`, `.herodef`, `.researchdef`, `.upgradedef`, `.objdef`, `.moddef`, `.json`) |
| **SDK Targets** | `minSdkVersion: 23`, `targetSdkVersion: 36` |

> [!tip] Why Cocos2d-x + `DataSecure` Is Huge for Modding
> Unlike compiled Unity `AssetBundles`, every single map, wave table, hero curve, tower stat, research node, and call-in cooldown is a **clean JSON document** encrypted with a lightweight cipher inside `assets/DataSecure/`. See [[02 - DataSecure Encryption Specification]].

---

## 2. XAPK Split Bundle Anatomy

The APKPure distribution (`Alien+Creeps+TD_2.32.12_APKPure.xapk`, ~130 MB) is a Google Play App Bundle split into 3 APKs:

1. `com.outplayentertainment.aliencreeps.apk` (`116.3 MB`) — `classes*.dex`, `assets/`, base `res/`, base `resources.arsc`
2. `config.arm64_v8a.apk` (`19.3 MB`) — `lib/arm64-v8a/*.so` (`libvsearth.so`, `libcrashlytics*.so`, `libdatastore_shared_counter.so`, `libunitycoherencenative.so`)
3. `config.xxhdpi.apk` (`374 KB`) — density-specific drawables (`splash.jpg`, `ic_launcher.png`, `notification.png`) + **its own `resources.arsc` table**

---

## 3. Monolithic Single-APK Build Pipeline

> [!warning] Never Merge Split APKs via Raw ZIP Copy
> Copying `res/` from `config.xxhdpi.apk` into `base.apk` without merging `resources.arsc` leaves `@drawable/splash` resolving to `@null`, causing an immediate `Resources$NotFoundException` crash on launch. See [[06 - Debugging & Postmortem Log#Bug 3 Broken Split Resource Table]].

### Correct Build Sequence (`src/build_clean_apk.py`)
1. **Merge splits cleanly with APKEditor 1.4.9:**
   ```bash
   java -jar APKEditor.jar m -i Alien+Creeps+TD_2.32.12_APKPure.xapk -o build/proper_merged.apk -f
   ```
   Merges all 3 modules, fuses `resources.arsc`, and strips `isSplitRequired` / `requiredSplitTypes` from `AndroidManifest.xml`.
2. **Patch & inject assets directly into the ZIP stream:**
   - Replace `lib/arm64-v8a/libvsearth.so` (patched) and modified `assets/DataSecure/*` entries.
   - Strip old `META-INF/*.SF`, `*.RSA`, `MANIFEST.MF`.
   - **Critical for Android 11–16 (`extractNativeLibs=false`):** Force `ZIP_STORED` (uncompressed) on all `*.so` files and `resources.arsc`.
3. **4KB Page-Align:**
   ```bash
   zipalign -p -f 4 build/mod_unaligned.apk build/mod_aligned.apk
   ```
4. **Sign (v1 + v2 + v3 ONLY — Disable v4!):**
   ```bash
   apksigner sign --v4-signing-enabled false --ks mod.keystore ... --out AlienCreeps_Mod_v2.apk build/mod_aligned.apk
   ```
   Disabling v4 signing prevents `.idsig` generation, eliminating broken ADB Incremental Installs. See [[06 - Debugging & Postmortem Log#Bug 2 Broken ADB Incremental Install (.idsig)]].
5. **Deploy cleanly to device:**
   ```bash
   adb install --no-incremental --user 0 -r AlienCreeps_Mod_v2.apk
   ```

---

## Related Notes
- [[02 - DataSecure Encryption Specification]]
- [[03 - Native Binary Patches (libvsearth.so)]]
- [[06 - Debugging & Postmortem Log]]
