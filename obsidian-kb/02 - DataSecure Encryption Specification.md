---
title: DataSecure Encryption Specification
tags: [cryptography, reverse-engineering, arm64, datasecure, json]
status: cracked-100-percent
created: 2026-11-21
---

# 02 — `DataSecure` Encryption Specification

> Back to [[00 - Home (MOC)]] | Prev: [[01 - Architecture & Split APK Pipeline]] | Next: [[03 - Native Binary Patches (libvsearth.so)]]

---

## 1. Discovery in `libvsearth.so`

Every game definition inside `assets/DataSecure/` (`.json`, `.map`, `.herodef`, `.researchdef`, `.upgradedef`, `.objdef`, `.moddef`, `.animdef`, `.achdef`, `.challenge`, `.maplist`, `.challengeslist`) is encrypted using an identical custom rolling-offset cipher implemented in `lib/arm64-v8a/libvsearth.so` at **`0x009781C0`**.

### Key Disassembly Highlights (`0x009781C0` – `0x00978310`)

```arm64
; X0 = context, X1 = buffer_len (moved to X21), X2 = buffer_ptr
0x009781F8:  AND   W9, W21, #0xFF     ; 12001EA9 — initial seed = len(file) & 0xFF
...
; NEON vectorized loop processes 16 bytes/iteration using index ramp [0..15] + step 16
; Scalar tail loop (0x009782B0 - 0x009782C8):
0x009782B0:  ADD   W9, W9, #1         ; 11000529 — seed starts at (len + 1) & 0xFF!
0x009782B4:  LDRB  W11, [X8]          ; 3940010B — load encrypted byte
0x009782BC:  SUB   W11, W11, W9       ; 4B09016B — plain[i] = (enc[i] - (len + 1 + i)) & 0xFF
0x009782C0:  STRB  W11, [X8], #1      ; 3800150B — write decrypted byte in-place
0x009782C4:  ADD   W9, W9, #1         ; 11000529 — increment rolling key
0x009782C8:  B.NE  0x009782B4
...
0x009782D0:  BL    0x009A6320         ; Json::Reader::Reader()
0x009782F8:  BL    0x009A63E0         ; Json::Reader::parse(buffer, root)
0x00978310:  ...                      ; Re-encrypts RAM buffer in-place after parsing (NO CRC/checksum!)
```

> [!important] Crucial Gotcha: Length-Dependent Seed
> Because `seed = (len(data) + 1) % 256`, **modifying a file's length changes its seed!**
> Always compute `n = len(plain_bytes)` dynamically when re-encrypting — never reuse the original file's seed.

---

## 2. Exact Mathematical Specification

Given a file buffer of length $n$:

### Decryption
$$\text{plain}[i] = (\text{enc}[i] - (n + 1 + i)) \bmod 256 \quad \text{for } 0 \le i < n$$

### Encryption
$$\text{enc}[i] = (\text{plain}[i] + (n + 1 + i)) \bmod 256 \quad \text{for } 0 \le i < n$$

### Trailing Terminator Convention
Every original encrypted JSON file in `assets/DataSecure/` ends with exact trailing bytes **`\n\x00`** (`0x0A 0x00`) for the C++ `Json::Reader` parser.

---

## 3. Verified Test Vectors (v2.32.12)

| File | Exact Length (`n`) | `n % 256` | True Seed `(n+1) % 256` | Plaintext Prefix |
| :--- | ---: | ---: | ---: | :--- |
| `DefaultSettings.json` | 398,412 | 76 | 77 | `{"achievements":{"default":...` |
| `HeroSarge.herodef` | 4,246 | 150 | 151 | `{"data":{"level":1,"nDeads":0,...` |
| `Levels/Area1/C1_1e.map` | 7,979 | 43 | 44 | `{"description":{"2stars":15,...` |
| `Aliens1.animdef` | 33,582 | 46 | 47 | `[{"autoMargin":{"b":13,"l":0,...` |
| `AchievementsA.achdef` | 17,626 | 218 | 219 | `{"achievements":[{"groups":{...` |

---

## 4. Reference Python Implementation

```python
import json

def decrypt_datasecure(enc_bytes: bytes) -> dict:
    n = len(enc_bytes)
    plain = bytes((enc_bytes[i] - (n + 1 + i)) & 0xFF for i in range(n))
    return json.loads(plain.decode("utf-8").rstrip("\x00 \r\n"))

def encrypt_datasecure(data) -> bytes:
    plain_bytes = (json.dumps(data, separators=(",", ":")) + "\n\x00").encode("utf-8")
    n = len(plain_bytes)
    return bytes((plain_bytes[i] + (n + 1 + i)) & 0xFF for i in range(n))
```

Implemented in `src/build_clean_apk.py` with automated round-trip assertions on every build.

---

## Related Notes
- [[01 - Architecture & Split APK Pipeline]]
- [[03 - Native Binary Patches (libvsearth.so)]]
- [[05 - Map, Wave & Cooldown Formats]]
