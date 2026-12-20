import zipfile
import json

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    objs = dec(z.read("assets/DataSecure/Objects.objdef"))
    print("=== GuardianPlot / Teleport / Spawner in Objects.objdef ===")
    for o in objs["objects"]:
        if any(k in o["name"] for k in ("Guardian", "Teleport", "DropPod", "SuperTower", "TowerPlot")):
            print(f"--- {o['name']} ---")
            print(json.dumps(o, indent=2)[:1200])

    towers = dec(z.read("assets/DataSecure/Towers.objdef"))
    print("\n=== Where RangeMiniHero / ArtilleryDrone / miniTank are spawned in Towers.objdef ===")
    for o in towers["objects"]:
        s = json.dumps(o)
        for kw in ("RangeMiniHero", "ArtilleryDrone", "miniTank", "InfantryTroop"):
            if kw in s:
                print(f"  {o['name']} spawns {kw}")
                for c in o.get("components", []):
                    if kw in json.dumps(c):
                        print("   ", json.dumps(c)[:700])
                break

    print("\n=== C2_5e.map Teleporter waves & paths ===")
    c25 = dec(z.read("assets/DataSecure/Levels/Area2/C2_5e.map"))
    print("  objects:", [o for o in c25["objects"] if "TowerPlot" not in o["t"]])
    print("  effects:", c25.get("effects", [])[:10])
    print("  wave non-spawn events:")
    for wi, w in enumerate(c25["waves"]):
        ev = [e for e in w["enemies"] if e[1] not in (0, 1)]
        if ev:
            print(f"    Wave {wi+1}: {ev[:8]}")

    print("\n=== C1_11e.map TunnelBeast waves ===")
    c11 = dec(z.read("assets/DataSecure/Levels/Area1/C1_11e.map"))
    print("  objects:", [o for o in c11["objects"] if "TowerPlot" not in o["t"]])
    for wi, w in enumerate(c11["waves"]):
        ev = [e for e in w["enemies"] if e[1] not in (0, 1)]
        if ev:
            print(f"    Wave {wi+1}: {ev[:10]}")
