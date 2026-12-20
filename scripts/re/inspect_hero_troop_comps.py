import zipfile
import json

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    towers = dec(z.read("assets/DataSecure/Towers.objdef"))
    for o in towers["objects"]:
        if o["name"] in ("RangedTowerSpec2", "ArtilleryTowerSpec2", "InfantryTowerSpec2"):
            print(f"=== {o['name']} ===")
            for c in o["components"]:
                if c["name"] in ("TroopOwner", "TowerState", "AbilityHolder"):
                    print(" ", c["name"], "->", json.dumps(c)[:500])

    troops = dec(z.read("assets/DataSecure/Troops.objdef"))
    for o in troops["objects"]:
        if o["name"] in ("RangeMiniHero", "ArtilleryDrone", "miniTank"):
            print(f"=== TROOP {o['name']} (all components) ===")
            for c in o["components"]:
                print(" ", c["name"], "->", json.dumps(c)[:400])

    guards = dec(z.read("assets/DataSecure/Guardians.objdef"))
    for o in guards["objects"]:
        if o["name"] in ("HeroApache", "HeroFreeze"):
            print(f"=== GUARDIAN {o['name']} (components) ===")
            for c in o["components"]:
                print(" ", c["name"], "->", json.dumps(c)[:350])
