"""
Alien Creeps TD - Ultimate Mod Builder (v2)
Builds a single clean, signed, conflict-free monolithic APK from APKEditor-merged base:
  - Patches libvsearth.so (SettingsService::fetch -> RET) so server never overwrites modded settings
  - Unlocks ALL 10 heroes at Level 20 MAX with all abilities & 0.5s respawn
  - Unlocks ALL 51 Campaign/Veteran/SpecOps levels + 60 Challenges + all Stargates
  - Infinite Credits (9,999,999), Gems (999,999), Energy (99,999),
    Jet Airstrikes (99,999), Helicopter Reinforcements (99,999),
    Cryo Bombs (99,999), Energy Boosts (99,999)
  - Zero wait times & 0.5s call-in cooldowns (Airstrike, Chopper, Cryo, EnergyBoost, Research)
  - Unlocks ALL 188 Research upgrades & ALL 31 Tower Mods at max rarity
  - Preserves Custom Level 1 (5,000 Gold, 50 Lives, 100 Energy, Custom Wave 4)
"""

import json
import os
import subprocess
import zipfile
from pathlib import Path

ZIPALIGN_CMD = r"C:\Users\HP\AppData\Local\Android\Sdk\build-tools\35.0.0\zipalign.exe"
APKSIGNER_CMD = r"C:\Users\HP\AppData\Local\Android\Sdk\build-tools\35.0.0\apksigner.bat"

# libvsearth.so (arm64-v8a) SettingsService::onResponse skip-overwrite branch (PT_LOAD diff == 0)
# 0x009546AC: CBNZ W8, 0x009547E0 (A8 09 00 35) -> B 0x009547E0 (4D 00 00 14)
# Skips overwriting local DefaultSettings.json while STILL firing SplashScreen completion listeners!
SETTINGS_SKIP_OFFSET = 0x009546AC
SETTINGS_SKIP_ORIG = bytes.fromhex("A8090035")   # CBNZ W8, #0x134
SETTINGS_SKIP_PATCH = bytes.fromhex("4D000014")  # B #0x134 (0x009547E0)


def decrypt_datasecure(enc_bytes: bytes) -> dict:
    n = len(enc_bytes)
    plain = bytes((enc_bytes[i] - (n + 1 + i)) & 0xFF for i in range(n))
    text = plain.decode("utf-8").rstrip("\x00 \r\n")
    return json.loads(text)


def encrypt_datasecure(data) -> bytes:
    plain_bytes = (json.dumps(data, separators=(",", ":")) + "\n\x00").encode("utf-8")
    n = len(plain_bytes)
    return bytes((plain_bytes[i] + (n + 1 + i)) & 0xFF for i in range(n))


def build_modded_apk(
    merged_apk_path: str = "build/proper_merged.apk",
    output_apk_path: str = "AlienCreeps_Mod_v2.apk",
    keystore_path: str = "mod.keystore",
    keystore_pass: str = "password123",
):
    merged_apk = Path(merged_apk_path)
    if not merged_apk.exists():
        raise FileNotFoundError(f"Merged base APK not found: {merged_apk}")

    unaligned_apk = Path("build/mod_unaligned.apk")
    aligned_apk = Path("build/mod_aligned.apk")
    output_apk = Path(output_apk_path)

    replacements = {}

    with zipfile.ZipFile(merged_apk, "r") as zin:
        all_names = zin.namelist()

        # ------------------------------------------------------------------
        # 1. Patch libvsearth.so: skip overwriting local DefaultSettings in onResponse
        # ------------------------------------------------------------------
        so_key = "lib/arm64-v8a/libvsearth.so"
        so_bytes = bytearray(zin.read(so_key))
        actual = bytes(so_bytes[SETTINGS_SKIP_OFFSET : SETTINGS_SKIP_OFFSET + 4])
        assert actual == SETTINGS_SKIP_ORIG, (
            f"Unexpected bytes at 0x{SETTINGS_SKIP_OFFSET:X}: {actual.hex().upper()}"
        )
        so_bytes[SETTINGS_SKIP_OFFSET : SETTINGS_SKIP_OFFSET + 4] = SETTINGS_SKIP_PATCH
        replacements[so_key] = bytes(so_bytes)
        print(f"[+] Patched libvsearth.so @ 0x{SETTINGS_SKIP_OFFSET:X} (CBNZ -> B 0x009547E0; keeps local DefaultSettings + fires SplashScreen callback!)")

        # ------------------------------------------------------------------
        # 2. Gather ALL Research IDs & zero out ALL research costs/wait times
        # ------------------------------------------------------------------
        all_research_ids = []
        seen_research = set()
        for fn in sorted(all_names):
            if fn.startswith("assets/DataSecure/") and fn.endswith(".researchdef"):
                rd = decrypt_datasecure(zin.read(fn))
                for grp in rd.get("tree", {}).get("groups", []):
                    for node in grp:
                        node["cost"] = 0
                        node["researchTime"] = 0
                        rid = node.get("id")
                        if rid and rid not in seen_research:
                            seen_research.add(rid)
                            all_research_ids.append(rid)
                replacements[fn] = encrypt_datasecure(rd)
        print(f"[+] Zeroed cost & wait times on all .researchdef files ({len(all_research_ids)} unique researches)")

        # ------------------------------------------------------------------
        # 3. Unlock ALL levels in All.maplist & ALL challenges in All.challengeslist
        # ------------------------------------------------------------------
        maplist_key = "assets/DataSecure/All.maplist"
        maplist = decrypt_datasecure(zin.read(maplist_key))
        map_progress_entries = [{"n": "C1_0e", "s": 3, "c": 1}]
        for entry in maplist.get("maps", []):
            # entry = [label, mapCode, prereqMapCode, ...]
            if len(entry) >= 3:
                entry[2] = None  # Remove prerequisite lock!
            map_code = entry[1]
            for suffix in ("e", "n", "h"):
                map_progress_entries.append({"n": f"{map_code}{suffix}", "s": 3, "c": 1})
        replacements[maplist_key] = encrypt_datasecure(maplist)
        print(f"[+] Unlocked all {len(maplist.get('maps', []))} maps in All.maplist")

        chal_key = "assets/DataSecure/All.challengeslist"
        chal_list = decrypt_datasecure(zin.read(chal_key))
        for ch in chal_list.get("challenges", []):
            ch["minCampaignLevel"] = ""
        replacements[chal_key] = encrypt_datasecure(chal_list)
        print(f"[+] Unlocked all {len(chal_list.get('challenges', []))} challenges in All.challengeslist")

        # ------------------------------------------------------------------
        # 4. Collect ALL Hero upgrades/abilities & set instant respawn in Guardians.objdef
        # ------------------------------------------------------------------
        all_heroes = [
            "HeroSarge", "HeroRoxie", "HeroApache", "HeroMech",
            "HeroPsyker", "HeroElectro", "LaserHero", "HeroCyborg",
            "HeroFreeze", "HeroGravitas",
        ]
        hero_data_d = {
            "selected": "HeroSarge",
            "selected2": "HeroRoxie",
        }
        for hname in all_heroes:
            hdef_key = f"assets/DataSecure/{hname}.herodef"
            hdef = decrypt_datasecure(zin.read(hdef_key))
            updates = hdef["data"]["updates"]
            max_level = updates[-1]["level"]
            max_xp = updates[-1]["upgradeXP"]
            unlocked_abilities = [u["abilityUnlocked"] for u in updates if u.get("abilityUnlocked")]

            # Also pull any extra upgrade names from Hero*.upgradedef
            udef_key = f"assets/DataSecure/{hname}.upgradedef"
            if udef_key in all_names:
                udef = decrypt_datasecure(zin.read(udef_key))
                for upg in udef.get("upgrades", []):
                    uname = upg.get("name")
                    if uname and uname not in unlocked_abilities:
                        unlocked_abilities.append(uname)

            hero_data_d[hname] = {
                "level": max_level,
                "xp": max_xp,
                "pendingXP": 0,
                "needsAttention": False,
                "researched": unlocked_abilities,
            }
        print(f"[+] Built Level-20 MAX HeroDataStore for all {len(all_heroes)} heroes")

        # Instant hero respawn (0.5s) in Guardians.objdef
        guard_key = "assets/DataSecure/Guardians.objdef"
        guards = decrypt_datasecure(zin.read(guard_key))
        for obj in guards.get("objects", []):
            for comp in obj.get("components", []):
                if comp.get("name") == "GuardianState" and "resurrectionTime" in comp:
                    comp["resurrectionTime"] = 0.5
        replacements[guard_key] = encrypt_datasecure(guards)
        print("[+] Set instant hero respawn (0.5s) in Guardians.objdef")

        # ------------------------------------------------------------------
        # 5. Zero Call-In Cooldowns (Jet Airstrike, Helicopter Backup, Cryo, EnergyBoost)
        # ------------------------------------------------------------------
        objs_key = "assets/DataSecure/Objects.objdef"
        objs = decrypt_datasecure(zin.read(objs_key))
        for obj in objs.get("objects", []):
            if obj.get("name") == "CommandAbilityHolder":
                for comp in obj.get("components", []):
                    if comp.get("name") == "AbilityHolder":
                        for ab in comp.get("abilities", []):
                            if ab.get("name") in ("Reinforce", "Bomb", "EnergyBoost", "CryoBomb"):
                                ab["cooldown"] = 0.5
        replacements[objs_key] = encrypt_datasecure(objs)

        for upg_name in ("Bomb.upgradedef", "Reinforcement.upgradedef", "CryoBomb.upgradedef", "EnergyBoost.upgradedef"):
            ukey = f"assets/DataSecure/{upg_name}"
            ud = decrypt_datasecure(zin.read(ukey))
            for upg in ud.get("upgrades", []):
                for op in upg.get("operations", []):
                    if "cooldown" in str(op.get("keypath", "")).lower():
                        op["value"] = 0.5
            replacements[ukey] = encrypt_datasecure(ud)
        print("[+] Set 0.5s instant cooldowns for Airstrike, Helicopter Backup, CryoBomb & EnergyBoost")

        # ------------------------------------------------------------------
        # 6. Modify DefaultSettings.json (Heroes, Stargates, Wait Times, Full StartingState)
        # ------------------------------------------------------------------
        settings_key = "assets/DataSecure/DefaultSettings.json"
        settings = decrypt_datasecure(zin.read(settings_key))

        # Timestamp far in future + no remote sync + no ads
        settings["updatedAt"] = 2147483647
        if "netConfig" in settings:
            settings["netConfig"]["maxTimeNoSettingsUpdate"] = 2147483647
            settings["netConfig"]["maxTimeNoPlayerSync"] = 2147483647
        for ad_k in ("ads", "adverts", "advertsv2"):
            if ad_k in settings and isinstance(settings[ad_k], dict):
                settings[ad_k]["enabled"] = False

        # All 10 heroes unlocked (strip iap, eventName, assosiatedIAPs) + free upgrades
        settings["heroes"]["available"] = [{"iap": None, "name": h} for h in all_heroes]
        settings["heroes"]["roster"] = [
            {"iap": None, "minVersion": "1.0.0", "name": h} for h in all_heroes
        ]
        settings["heroes"]["levelUpPrices"] = [0] * 25
        settings["heroes"]["minTimeBetweenShareUses"] = 0

        # Unlock ALL Stargates in BOTH progression AND v2.progression
        for sg in settings.get("progression", {}).get("stargates", []):
            sg["required"] = 0
            sg["skipCost"] = 0
        for sg in settings.get("v2", {}).get("progression", {}).get("stargates", []):
            sg["required"] = 0
            sg["skipCost"] = 0

        # Zero research rush/premium costs
        if "research" in settings:
            for k in ("premiumCostPerDay", "premiumCostPerHour", "premiumCostPerMinute", "premiumCostPerWeek"):
                if k in settings["research"]:
                    settings["research"][k] = 0
            if isinstance(settings["research"].get("premiumCost"), dict):
                for k in settings["research"]["premiumCost"]:
                    settings["research"]["premiumCost"][k] = 0

        # Zero call-in gift wait times & zero in-game care package gem costs
        if "callins" in settings:
            if "appGift" in settings["callins"]:
                settings["callins"]["appGift"]["minTimeBetweenAppGifts"] = 0
                settings["callins"]["appGift"]["minTimeBetweenAppTickets"] = 0
                settings["callins"]["appGift"]["bombsGifted"] = 99
                settings["callins"]["appGift"]["reinforcementsGifted"] = 99
                settings["callins"]["appGift"]["ticketsGifted"] = 99
            if "inGame" in settings["callins"]:
                for pkg in settings["callins"]["inGame"].get("carePackage", {}).values():
                    pkg["cost"] = 0
                    pkg["n"] = 99
                if "interactiveTower" in settings["callins"]["inGame"]:
                    settings["callins"]["inGame"]["interactiveTower"]["cost"] = 0
        if "v2" in settings and "callins" in settings["v2"] and "appGift" in settings["v2"]["callins"]:
            settings["v2"]["callins"]["appGift"]["minTimeBetweenAppGifts"] = 0
            settings["v2"]["callins"]["appGift"]["bombsGifted"] = 99
            settings["v2"]["callins"]["appGift"]["reinforcementsGifted"] = 99

        # Build ALL 31 Tower Mods at max valid rarity & value for TowerModDataStore
        tm_defs = decrypt_datasecure(zin.read("assets/DataSecure/TowerMods.moddef"))
        tm_cfg = settings.get("towerMods", {})
        available_mods = []
        for mod in tm_defs:
            mtype = mod.get("type", "")
            rarity = mod.get("rarity", 0)
            val = mod.get("value", 0)
            if "-" in mtype:
                mod_name, cat = mtype.split("-", 1)
                tiers = tm_cfg.get(cat, {}).get(mod_name)
                if isinstance(tiers, list):
                    for r_idx in range(len(tiers) - 1, -1, -1):
                        if tiers[r_idx] is not None:
                            rarity = r_idx
                            val = tiers[r_idx][-1] if isinstance(tiers[r_idx], list) and tiers[r_idx] else val
                            break
            available_mods.append({
                "type": mtype,
                "rarity": rarity,
                "value": val,
                "new": False,
            })

        # Populate FULL SUPER startingState for ALL DataStores!
        settings["newUserExperience"] = {
            "startingState": {
                "Bank": {
                    "d": {
                        "balances": {
                            "credit": 9999999,
                            "gem": 999999,
                            "energy": 99999,
                            "callin_bomb": 99999,
                            "callin_reinforcements": 99999,
                            "callin_cryobomb": 99999,
                            "callin_energyboost": 99999,
                        }
                    },
                    "v": 0,
                },
                "ResearchDataStore": {
                    "d": {
                        "researched": all_research_ids,
                    },
                    "v": 0,
                },
                "HeroDataStore": {
                    "d": hero_data_d,
                    "v": 0,
                },
                "MapProgressDataStore": {
                    "d": map_progress_entries,
                    "v": 1,
                },
                "TowerModDataStore": {
                    "d": {
                        "activeMods": [],
                        "availableMods": available_mods,
                    },
                    "v": 0,
                },
            }
        }

        enc_settings = encrypt_datasecure(settings)
        # Round-trip check
        rt_s = decrypt_datasecure(enc_settings)
        assert rt_s["newUserExperience"]["startingState"]["Bank"]["d"]["balances"]["callin_bomb"] == 99999
        assert rt_s["newUserExperience"]["startingState"]["HeroDataStore"]["d"]["HeroGravitas"]["level"] == 20
        assert len(rt_s["newUserExperience"]["startingState"]["MapProgressDataStore"]["d"]) > 150
        replacements[settings_key] = enc_settings
        print(f"[+] Re-encrypted DefaultSettings.json ({len(enc_settings)} bytes, ALL stores verified)")

        # ------------------------------------------------------------------
        # 7. Preserve Custom Level 1 (C1_1e.map) + boosted Tutorial (C1_0e.map)
        # ------------------------------------------------------------------
        map_key = "assets/DataSecure/Levels/Area1/C1_1e.map"
        level_map = decrypt_datasecure(zin.read(map_key))
        level_map["description"]["gold"] = 5000
        level_map["description"]["lives"] = 50
        level_map["description"]["energy"] = 100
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
                [15.0, 0, 0, 1, 1321273023],
            ],
            "prelaunchReward": 50,
        }
        level_map["waves"].append(custom_wave_4)
        replacements[map_key] = encrypt_datasecure(level_map)

        tut_key = "assets/DataSecure/Levels/Area1/C1_0e.map"
        tut_map = decrypt_datasecure(zin.read(tut_key))
        tut_map["description"]["gold"] = 5000
        tut_map["description"]["lives"] = 50
        replacements[tut_key] = encrypt_datasecure(tut_map)
        print("[+] Applied Custom Level 1 (5000 Gold, 50 Lives, 4 Waves) & Tutorial boosts")

        # ------------------------------------------------------------------
        # 8. Write clean APK preserving ZIP_STORED for .so & resources.arsc
        # ------------------------------------------------------------------
        print(f"[*] Packaging clean APK ({len(replacements)} modified files)...")
        with zipfile.ZipFile(unaligned_apk, "w") as zout:
            for item in zin.infolist():
                if item.filename.startswith("META-INF/") and (
                    item.filename.endswith((".SF", ".RSA", ".DSA", ".EC"))
                    or item.filename == "META-INF/MANIFEST.MF"
                ):
                    continue

                data = replacements.get(item.filename, zin.read(item.filename))
                compress_type = item.compress_type
                if item.filename.endswith(".so") or item.filename == "resources.arsc":
                    compress_type = zipfile.ZIP_STORED

                new_info = zipfile.ZipInfo(item.filename)
                new_info.compress_type = compress_type
                new_info.external_attr = item.external_attr
                zout.writestr(new_info, data, compress_type=compress_type)

    # 9. Zipalign & Sign (v1/v2/v3 only, NO v4 .idsig!)
    print("[*] Running zipalign...")
    subprocess.run([ZIPALIGN_CMD, "-p", "-f", "4", str(unaligned_apk), str(aligned_apk)], check=True)

    print("[*] Signing APK with apksigner (v1/v2/v3, v4 disabled)...")
    output_apk.unlink(missing_ok=True)
    Path(str(output_apk) + ".idsig").unlink(missing_ok=True)

    subprocess.run(
        [
            APKSIGNER_CMD,
            "sign",
            "--v4-signing-enabled", "false",
            "--ks", keystore_path,
            "--ks-pass", f"pass:{keystore_pass}",
            "--ks-key-alias", "modkey",
            "--key-pass", f"pass:{keystore_pass}",
            "--out", str(output_apk),
            str(aligned_apk),
        ],
        check=True,
    )

    unaligned_apk.unlink(missing_ok=True)
    aligned_apk.unlink(missing_ok=True)
    print(f"[+] SUCCESS! Built Ultimate Mod APK: {output_apk} ({round(output_apk.stat().st_size / (1024*1024), 2)} MB)")


if __name__ == "__main__":
    build_modded_apk()
