"""
Alien Creeps TD - Custom Level 1 & Full Unlocks Injector
Decrypts, modifies, and re-encrypts DefaultSettings.json and Level 1 (C1_1e.map)
"""

import json
import os
import shutil
from pathlib import Path


def decrypt_default_settings(enc_bytes: bytes, seed: int = 77) -> dict:
    dec = bytes((enc_bytes[i] - (seed + i)) % 256 for i in range(len(enc_bytes)))
    text = dec.decode("utf-8").rstrip("\x00 \r\n")
    return json.loads(text)


def encrypt_default_settings(data: dict, seed: int = 77) -> bytes:
    plain_str = json.dumps(data, separators=(",", ":"))
    plain_bytes = plain_str.encode("utf-8")
    return bytes((plain_bytes[i] + (seed + i)) % 256 for i in range(len(plain_bytes)))


def decrypt_map(enc_bytes: bytes, seed: int = 41) -> dict:
    step1 = bytes((enc_bytes[i] - (seed + i)) % 256 for i in range(len(enc_bytes)))
    plain = bytes((b - 3) % 256 for b in step1)
    text = plain.decode("utf-8").rstrip("\x00 \r\n")
    return json.loads(text)


def encrypt_map(data: dict, seed: int = 41) -> bytes:
    plain_str = json.dumps(data, separators=(",", ":"))
    plain_bytes = plain_str.encode("utf-8")
    step1 = bytes((b + 3) % 256 for b in plain_bytes)
    return bytes((step1[i] + (seed + i)) % 256 for i in range(len(plain_bytes)))


def apply_modifications(decompiled_dir: str = "build/aliencreeps_decompiled"):
    assets_dir = Path(decompiled_dir) / "assets" / "DataSecure"
    
    # -------------------------------------------------------------
    # 1. Modify DefaultSettings.json (Heroes, Currencies, Stargates)
    # -------------------------------------------------------------
    settings_path = assets_dir / "DefaultSettings.json"
    with open(settings_path, "rb") as f:
        settings_enc = f.read()

    settings = decrypt_default_settings(settings_enc)
    print("[+] Successfully decrypted DefaultSettings.json")

    # A. Unlock All Heroes
    all_heroes = [
        "HeroSarge", "HeroRoxie", "HeroApache", "HeroMech", 
        "HeroPsyker", "HeroElectro", "LaserHero", "HeroCyborg", 
        "HeroFreeze", "HeroGravitas"
    ]
    settings["heroes"]["available"] = [{"iap": None, "name": h} for h in all_heroes]
    for hero_entry in settings["heroes"]["roster"]:
        hero_entry["iap"] = None
        if "eventName" in hero_entry:
            hero_entry["eventName"] = None
    settings["heroes"]["levelUpPrices"] = [0] * len(settings["heroes"]["levelUpPrices"])
    print("[+] All 10 Heroes unlocked with free level-ups!")

    # B. Set Maximum Starting Currencies
    if "newUserExperience" in settings and "startingState" in settings["newUserExperience"]:
        bank = settings["newUserExperience"]["startingState"].get("Bank", {}).get("d", {}).get("balances", {})
        bank["credit"] = 999999
        bank["gem"] = 99999
        bank["energy"] = 9999
        print("[+] Starting currencies set: 999,999 Credits, 99,999 Gems, 9,999 Energy")

    # C. Remove all Stargate Level Locks
    if "progression" in settings and "stargates" in settings["progression"]:
        for sg in settings["progression"]["stargates"]:
            sg["required"] = 0
            sg["skipCost"] = 0
        print("[+] Stargate campaign barriers removed (all worlds accessible)!")

    # Re-encrypt and overwrite DefaultSettings.json
    modded_settings_enc = encrypt_default_settings(settings)
    with open(settings_path, "wb") as f:
        f.write(modded_settings_enc)
    print(f"[+] Re-encrypted DefaultSettings.json ({len(modded_settings_enc)} bytes)")

    # -------------------------------------------------------------
    # 2. Modify Level 1 Easy (C1_1e.map)
    # -------------------------------------------------------------
    map_path = assets_dir / "Levels" / "Area1" / "C1_1e.map"
    with open(map_path, "rb") as f:
        map_enc = f.read()

    level_map = decrypt_map(map_enc)
    print("[+] Successfully decrypted Level 1 (C1_1e.map)")

    # Set custom starting resources for Level 1
    level_map["description"]["gold"] = 5000
    level_map["description"]["lives"] = 50
    level_map["description"]["energy"] = 100

    # Add a custom 4th wave to Level 1 to easily verify in emulator!
    custom_wave_4 = {
        "enemies": [
            [0.5, 1, 0, 0, 1218609104],
            [1.0, 1, 0, 1, 1218609104],
            [1.5, 1, 0, 2, 1218609104],
            [3.0, 1, 0, 0, 1218609104],
            [4.0, 1, 0, 1, 1218609104],
            [5.0, 1, 0, 2, 1218609104],
            [8.0, 1, 0, 0, 1218609104],
            [10.0, 1, 0, 1, 1218609104],
            [15.0, 0, 0, 1, 1321273023]
        ],
        "prelaunchReward": 50
    }
    level_map["waves"].append(custom_wave_4)
    print(f"[+] Added Custom Wave 4 to Level 1! (Total Waves now: {len(level_map['waves'])})")

    # Re-encrypt and overwrite C1_1e.map
    modded_map_enc = encrypt_map(level_map)
    with open(map_path, "wb") as f:
        f.write(modded_map_enc)
    print(f"[+] Re-encrypted C1_1e.map ({len(modded_map_enc)} bytes)")


if __name__ == "__main__":
    apply_modifications()
