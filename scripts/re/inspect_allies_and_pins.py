import zipfile
import json

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    troops = dec(z.read("assets/DataSecure/Troops.objdef"))
    for o in troops["objects"]:
        if o["name"] in ("RangeMiniHero", "ArtilleryDrone", "miniTank", "Dog", "Rocketeers"):
            print(f"=== {o['name']} ===")
            print(json.dumps(o, indent=2)[:1800])

    # Also check WorldMap.layout Area 1 pin positions so we know exact safe spots for Levels 51, 52, 53!
    wm = json.loads(z.read("assets/Layouts/WorldMap.layout").decode("utf-8"))
    print("\n=== WORLDMAP AREA 1 PINS (x < 1400) ===")
    for ch in wm.get("children", [{}])[0].get("children", []):
        if ch.get("name") == "Nodes":
            for n in ch.get("children", []):
                pos = n.get("position", {})
                if pos.get("x", 9999) < 1500:
                    print(f"  Pin {n['name']:6s} | type={n.get('placeholder-type'):18s} | x={pos.get('x'):7.1f} y={pos.get('y'):7.1f}")
