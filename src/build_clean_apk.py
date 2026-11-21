"""
Alien Creeps TD - Ultimate Mod Builder (v4 — OMEGA SECTOR 10-Level Expansion)
Builds a single clean, signed, conflict-free monolithic APK from APKEditor-merged base:
  - Patches libvsearth.so @ 0x009546AC (CBNZ -> B 0x009547E0) so remote settings never overwrite modded data
  - Unlocks ALL 10 heroes at Level 20 MAX with all abilities & 0.5s respawn
  - Unlocks ALL 51 Campaign/Veteran/SpecOps levels + 57 Challenges + all Stargates
  - Infinite Credits (9,999,999), Gems (999,999), Energy (99,999),
    Jet Airstrikes (99,999), Helicopter Reinforcements (99,999),
    Cryo Bombs (99,999), Energy Boosts (99,999)
  - Zero wait times & 0.5s call-in cooldowns (Airstrike, Chopper, Cryo, EnergyBoost, Research)
  - Unlocks ALL Research upgrades & ALL 31 Tower Mods at max rarity
  - ALWAYS 3 STARS ON WIN (2stars=0, 3stars=0) across EVERY level in the game (1-60 + M1 + Challenges!)
  - Injects 3 True Player-Team Extra Allied Heroes (Green HP Bars, Selectable, Map-Wide Movable!)
    via AlliedHeroPad_Gatling / AlliedHeroPad_Drone / AlliedHeroPad_Commando
  - Adds 10 Brand-New Ultra-Hard, Marathon Dynamic-Route Custom Levels (Pins 51-60 / C1_12-C1_21,
    30 total missions across Campaign, Veteran & Spec Ops) using 100% locally-bundled arenas!
  - Preserves Custom Level 1 (5,000 Gold, 50 Lives, 100 Energy, Custom Wave 4)
"""

import json
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from custom_levels_builder import (
    CUSTOM_LEVEL_SPECS,
    add_worldmap_pins,
    build_all_custom_levels,
    inject_allied_hero_defs,
)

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
    output_apk_path: str = "AlienCreeps_Mod_v4.apk",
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
    additions = {}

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
        print(f"[+] Patched libvsearth.so @ 0x{SETTINGS_SKIP_OFFSET:X} (CBNZ -> B 0x009547E0)")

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
        # 3. Unlock ALL levels in All.maplist & register ALL 10 OMEGA SECTOR Levels (51-60)!
        # ------------------------------------------------------------------
        maplist_key = "assets/DataSecure/All.maplist"
        maplist = decrypt_datasecure(zin.read(maplist_key))
        map_progress_entries = [{"n": "C1_0e", "s": 3, "c": 1}]
        for entry in maplist.get("maps", []):
            if len(entry) >= 3:
                entry[2] = None  # Remove prerequisite lock!
            map_code = entry[1]
            for suffix in ("e", "n", "h"):
                map_progress_entries.append({"n": f"{map_code}{suffix}", "s": 3, "c": 1})

        existing_pins = {row[0] for row in maplist["maps"]}
        for sp in CUSTOM_LEVEL_SPECS:
            if sp["pin"] not in existing_pins:
                maplist["maps"].append([sp["pin"], sp["code"], None, None, None, 0, 0])
                existing_pins.add(sp["pin"])
        replacements[maplist_key] = encrypt_datasecure(maplist)
        print(f"[+] Unlocked all vanilla maps & registered {len(CUSTOM_LEVEL_SPECS)} new OMEGA SECTOR levels in All.maplist ({len(maplist['maps'])} total)")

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

        guard_key = "assets/DataSecure/Guardians.objdef"
        guards = decrypt_datasecure(zin.read(guard_key))
        for obj in guards.get("objects", []):
            for comp in obj.get("components", []):
                if comp.get("name") == "GuardianState" and "resurrectionTime" in comp:
                    comp["resurrectionTime"] = 0.5
        replacements[guard_key] = encrypt_datasecure(guards)
        print("[+] Set instant hero respawn (0.5s) in Guardians.objdef")

        # ------------------------------------------------------------------
        # 4B. Inject True Player-Team Extra Allied Heroes (Towers.objdef + Troops.objdef)
        # ------------------------------------------------------------------
        towers_key = "assets/DataSecure/Towers.objdef"
        troops_key = "assets/DataSecure/Troops.objdef"
        towers_json = decrypt_datasecure(zin.read(towers_key))
        troops_json = decrypt_datasecure(zin.read(troops_key))
        towers_mod, troops_mod = inject_allied_hero_defs(towers_json, troops_json)
        replacements[towers_key] = encrypt_datasecure(towers_mod)
        replacements[troops_key] = encrypt_datasecure(troops_mod)
        # Round-trip sanity check
        assert any(o["name"] == "AlliedHeroPad_Gatling" for o in decrypt_datasecure(replacements[towers_key])["objects"])
        assert any(o["name"] == "OmegaCommandoHero" for o in decrypt_datasecure(replacements[troops_key])["objects"])
        print("[+] Injected 3 True Green-Bar Controllable Extra Allied Heroes (OmegaGatlingHero, OmegaSkyDroneHero, OmegaCommandoHero) & Command Pads!")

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

        settings["updatedAt"] = 2147483647
        if "netConfig" in settings:
            settings["netConfig"]["maxTimeNoSettingsUpdate"] = 2147483647
            settings["netConfig"]["maxTimeNoPlayerSync"] = 2147483647
        for ad_k in ("ads", "adverts", "advertsv2"):
            if ad_k in settings and isinstance(settings[ad_k], dict):
                settings[ad_k]["enabled"] = False

        settings["heroes"]["available"] = [{"iap": None, "name": h} for h in all_heroes]
        settings["heroes"]["roster"] = [
            {"iap": None, "minVersion": "1.0.0", "name": h} for h in all_heroes
        ]
        settings["heroes"]["levelUpPrices"] = [0] * 25
        settings["heroes"]["minTimeBetweenShareUses"] = 0

        for sg in settings.get("progression", {}).get("stargates", []):
            sg["required"] = 0
            sg["skipCost"] = 0
        for sg in settings.get("v2", {}).get("progression", {}).get("stargates", []):
            sg["required"] = 0
            sg["skipCost"] = 0

        if "research" in settings:
            for k in ("premiumCostPerDay", "premiumCostPerHour", "premiumCostPerMinute", "premiumCostPerWeek"):
                if k in settings["research"]:
                    settings["research"][k] = 0
            if isinstance(settings["research"].get("premiumCost"), dict):
                for k in settings["research"]["premiumCost"]:
                    settings["research"]["premiumCost"][k] = 0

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
        rt_s = decrypt_datasecure(enc_settings)
        assert rt_s["newUserExperience"]["startingState"]["Bank"]["d"]["balances"]["callin_bomb"] == 99999
        assert rt_s["newUserExperience"]["startingState"]["HeroDataStore"]["d"]["HeroGravitas"]["level"] == 20
        assert len(rt_s["newUserExperience"]["startingState"]["MapProgressDataStore"]["d"]) > 150
        replacements[settings_key] = enc_settings
        print(f"[+] Re-encrypted DefaultSettings.json ({len(enc_settings)} bytes, ALL stores verified)")

        # ------------------------------------------------------------------
        # 7. GLOBAL ALWAYS-3-STARS-ON-WIN across EVERY vanilla .map + Custom Level 1!
        # ------------------------------------------------------------------
        patched_vanilla_maps = 0
        for fn in sorted(all_names):
            if fn.startswith("assets/DataSecure/Levels/") and fn.endswith(".map"):
                try:
                    lmap = decrypt_datasecure(zin.read(fn))
                except Exception:
                    continue
                if not isinstance(lmap, dict) or "description" not in lmap:
                    continue
                # Guarantee 3 stars on ANY win (even with 1 life left!)
                lmap["description"]["2stars"] = 0
                lmap["description"]["3stars"] = 0

                # Preserve Custom Level 1 (C1_1e.map) & Tutorial (C1_0e.map) boosts
                if fn == "assets/DataSecure/Levels/Area1/C1_1e.map":
                    lmap["description"]["gold"] = 5000
                    lmap["description"]["lives"] = 50
                    lmap["description"]["energy"] = 100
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
                    lmap["waves"].append(custom_wave_4)
                elif fn == "assets/DataSecure/Levels/Area1/C1_0e.map":
                    lmap["description"]["gold"] = 5000
                    lmap["description"]["lives"] = 50

                replacements[fn] = encrypt_datasecure(lmap)
                patched_vanilla_maps += 1
        print(f"[+] Enabled ALWAYS-3-STARS-ON-WIN across all {patched_vanilla_maps} vanilla maps + preserved Custom Level 1")

        # ------------------------------------------------------------------
        # 7B. Build ALL 10 OMEGA SECTOR Mega-Levels (Pins 51-60 / C1_12-C1_21)!
        # ------------------------------------------------------------------
        custom_files, summary_rows = build_all_custom_levels(zin, decrypt_datasecure)
        for fpath, payload in custom_files.items():
            if fpath.endswith(".map"):
                enc_map = encrypt_datasecure(payload)
                # Round-trip verification
                rt_m = decrypt_datasecure(enc_map)
                assert rt_m["description"]["3stars"] == 0 and rt_m["description"]["2stars"] == 0
                additions[fpath] = enc_map
            else:
                additions[fpath] = payload

        print(f"[+] Compiled {len(summary_rows)} OMEGA SECTOR Custom Mega-Levels (30 .map files + 10 collision maps):")
        for r in summary_rows:
            print(
                f"    Pin {r['pin']:2s} ({r['code']}) {r['title']:22s} | "
                f"{r['waves']:2d} waves | {r['plots']:2d} plots | {r['teslas']} Teslas | "
                f"{r['hero_pads']} HeroPads | {r['routes']} routes | {r['portals']} portals"
            )

        # Add ALL 10 WorldMap Pins (51..60) into WorldMap.layout & AltWorldMap.layout!
        for wm_key in ("assets/Layouts/WorldMap.layout", "assets/Layouts/AltWorldMap.layout"):
            wm_json = json.loads(zin.read(wm_key).decode("utf-8"))
            wm_updated = add_worldmap_pins(wm_json, CUSTOM_LEVEL_SPECS)
            replacements[wm_key] = json.dumps(wm_updated, separators=(",", ":")).encode("utf-8")
        print("[+] Added WorldMap Pins 51-60 to WorldMap.layout & AltWorldMap.layout (zero overlap verified!)")

        # Add custom mission titles & briefings in Missions.tsv & LevelDescription.tsv
        missions_key = "assets/Text/en/Missions.tsv"
        missions_txt = zin.read(missions_key).decode("utf-8").rstrip("\r\n")
        for sp in CUSTOM_LEVEL_SPECS:
            code = sp["code"]
            if f"{code}_NAME" not in missions_txt:
                missions_txt += (
                    f"\n{code}_NAME\t{sp['title']}"
                    f"\n{code}_DESC\t{sp['desc']}"
                    f"\n{code}_V_DESC\t{sp['v_desc']}"
                    f"\n{code}_SO_DESC\t{sp['so_desc']}"
                )
        replacements[missions_key] = (missions_txt + "\n").encode("utf-8")

        ld_key = "assets/Text/en/LevelDescription.tsv"
        ld_txt = zin.read(ld_key).decode("utf-8").rstrip("\r\n")
        for sp in CUSTOM_LEVEL_SPECS:
            code = sp["code"]
            if f"{code}_NAME_NEW" not in ld_txt:
                ld_txt += (
                    f"\n{code}_NAME_NEW\t{sp['title']}"
                    f"\n{code}_CONVO_1\t"
                    f"\n{code}_CONVO_2\t"
                    f"\n{code}_CONVO_3\t"
                )
        replacements[ld_key] = (ld_txt + "\n").encode("utf-8")
        print("[+] Injected mission titles & briefings for all 10 custom levels into Missions.tsv & LevelDescription.tsv")

        # ------------------------------------------------------------------
        # 8. Write clean APK preserving ZIP_STORED for .so & resources.arsc
        # ------------------------------------------------------------------
        print(f"[*] Packaging clean APK ({len(replacements)} modified, {len(additions)} new files)...")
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

            for new_name, new_data in additions.items():
                new_info = zipfile.ZipInfo(new_name)
                new_info.compress_type = zipfile.ZIP_DEFLATED
                zout.writestr(new_info, new_data, compress_type=zipfile.ZIP_DEFLATED)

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
    print(f"[+] SUCCESS! Built OMEGA SECTOR Mod APK: {output_apk} ({round(output_apk.stat().st_size / (1024*1024), 2)} MB)")


if __name__ == "__main__":
    build_modded_apk()
