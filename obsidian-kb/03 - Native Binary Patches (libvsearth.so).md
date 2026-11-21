---
title: Native Binary Patches (libvsearth.so)
tags: [arm64, elf, binary-patching, libvsearth, disassembly]
status: verified
created: 2026-11-21
---

# 03 — Native Binary Patches (`libvsearth.so`)

> Back to [[00 - Home (MOC)]] | Prev: [[02 - DataSecure Encryption Specification]] | Next: [[04 - DataStore Schemas & Save Architecture]]

---

## 1. ELF64 Memory Layout (`lib/arm64-v8a/libvsearth.so`)

Verified from ELF64 Program Headers (`PT_LOAD`):

| Segment | Flags | File Offset | Virtual Address (`vaddr`) | `vaddr - file_off` |
| :--- | :--- | :--- | :--- | :--- |
| **Segment 0 (`.text` / `.rodata`)** | `R-X (5)` | `0x000000` | `0x000000` | **`0x0`** |
| **Segment 1 (`.data.rel.ro`)** | `RW- (6)` | `0xFA7110` | `0xFAB110` | `0x4000` |
| **Segment 2 (`.data` / `.bss`)** | `RW- (6)` | `0x1090210` | `0x1098210` | `0x8000` |

> [!tip] Direct Offset Patching
> Because Segment 0 has `vaddr - file_off == 0x0`, every code address in `.text` maps **1:1** to its raw file offset inside `libvsearth.so`.

---

## 2. Active Patch: Server Settings Overwrite Lock (`0x009546AC`)

### The Problem
On startup, `SplashScreen` (`0x00994EF0`) registers a completion listener on `SettingsService` and calls `SettingsService::fetch` (`0x00953A0C`), which hits Outplay's endpoint `v1.5/settings/sku/ab`. When the server responds, `SettingsService::onResponse` overwrites our local `DefaultSettings.json` in memory **before** `Player::applyStartingState` executes.

### Why Patching `SettingsService::fetch` (`0x00953A0C -> RET`) Fails
Blocking `fetch()` completely prevents `SettingsService` from firing its listener loop at `0x009547E0`, causing `SplashScreen` to hang indefinitely on the loading screen. See [[06 - Debugging & Postmortem Log#Bug 6 Infinite SplashScreen Loading Hang]].

### The Surgical 1-Instruction Patch (`0x009546AC`)
Inside `SettingsService::onResponse`, Outplay left a built-in developer bypass branch at `0x009546AC`:

```arm64
; Original code in SettingsService::onResponse:
0x009546A4:  ADRP  X8, #0x10A8000
0x009546A8:  LDRB  W8, [X8, #0x598]   ; dev flag: ignore remote settings?
0x009546AC:  CBNZ  W8, 0x009547E0     ; <-- ORIGINAL: A8 09 00 35
; ... 0x009546B0..0x00954794 overwrites local settings & saves cache ...
0x009547E0:  ; <-- Fires ALL registered SplashScreen listeners + cleans up task!
```

| Field | Value |
| :--- | :--- |
| **File Offset / VA** | `0x009546AC` |
| **Original Instruction** | `CBNZ W8, #0x134` (`A8 09 00 35`) |
| **Patched Instruction** | `B #0x134` (`4D 00 00 14`) — unconditional jump to `0x009547E0` |
| **Effect** | Remote response is completely ignored (local `DefaultSettings.json` always wins), while `SplashScreen` listeners fire immediately so boot finishes in ~2 seconds! |

---

## 3. Reverse-Engineered Symbol & Vtable Index

Discovered by resolving `R_AARCH64_RELATIVE` (type `1027`) entries in `.rela.dyn` from RTTI typeinfo strings:

| Symbol / Function | Address (`vaddr` = file offset) | Purpose |
| :--- | :--- | :--- |
| `DataSecure::decryptAndParseJson` | `0x009781C0` | Length-seeded rolling decryption + `Json::Reader::parse` |
| `SettingsService::init` (`updatedAt` check) | `0x0095331C` | Compares local vs cached `updatedAt` |
| `SettingsService::fetch(bool)` | `0x00953A0C` | Sends `v1.5/settings/sku/ab` request |
| `SettingsService::onResponse` (skip branch) | `0x009546AC` | **PATCHED** (`CBNZ` → `B 0x009547E0`) |
| `SettingsService::notifyListeners` | `0x009547E0` | Invokes `SplashScreen` ready callback |
| `Player::applyStartingState` | `0x00A255C8` | Iterates every registered `DataStore` & calls `deserialize(d, v)` |
| `HeroDataStore` vtable | `0x00FC2E78` | `serialize`: `0x7A9D78`, `deserialize`: `0x7A9FEC`, `loadRoster`: `0x7AA5B4` |
| `MapProgressDataStore` vtable | `0x00FC2EF8` | `serialize`: `0x7AD63C`, `deserialize`: `0x7AD7E4` |
| `TowerModDataStore` vtable | `0x00FC3550` | `serialize`: `0x7CB5E4`, `deserialize`: `0x7CB870` |
| `Bank` balance handlers | `0x00A20B04` | `TransactionalDataStore` reading `balances` dict |

---

## Related Notes
- [[02 - DataSecure Encryption Specification]]
- [[04 - DataStore Schemas & Save Architecture]]
- [[06 - Debugging & Postmortem Log]]
