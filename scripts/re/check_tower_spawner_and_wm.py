import zipfile
import json

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    # 1. Inspect C1_9e.map objects (uses pre-placed InfantryTower1 & RangedTower1)
    c9 = dec(z.read("assets/DataSecure/Levels/Area1/C1_9e.map"))
    print("=== C1_9e.map objects ===")
    for o in c9["objects"]:
        print(" ", o)

    # 2. Check full JSON of ArtilleryTowerSpec2 (so we see its exact TowerView / Sprite / TroopOwner schema)
    towers = dec(z.read("assets/DataSecure/Towers.objdef"))
    for o in towers["objects"]:
        if o["name"] in ("ArtilleryTowerSpec2", "InfantryTower1"):
            print(f"\n=== Towers.objdef :: {o['name']} ===")
            print(json.dumps(o, indent=2)[:2200])

    # 3. Check all Animation/Sprite setNames in DataSecure to see what CharacterView supports
    anim_files = [n for n in z.namelist() if "anim" in n.lower() or "set" in n.lower()]
    print("\n=== Anim/Set files ===")
    for a in sorted(anim_files)[:25]:
        print(" ", a)

    # 4. Check ALL WorldMap pins (1..50, M1) so we can map out a super clean 10-pin OMEGA SECTOR (51..60)
    wm = json.loads(z.read("assets/Layouts/WorldMap.layout").decode("utf-8"))
    for ch in wm["children"][0]["children"]:
        if ch.get("name") == "Nodes":
            print("\n=== ALL 51 WorldMap Nodes sorted by X ===")
            nodes = sorted(ch["children"], key=lambda n: n["position"]["x"])
            for n in nodes:
                print(f"  {n['name']:4s} ({n.get('placeholder-type'):16s}): x={n['position']['x']:6.1f}, y={n['position']['y']:6.1f}")
