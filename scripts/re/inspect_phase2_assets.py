import zipfile
import json

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    for fn in ("assets/DataSecure/Troops.objdef", "assets/DataSecure/Guardians.objdef"):
        print(f"=== {fn} ===")
        data = dec(z.read(fn))
        for o in data.get("objects", []):
            comps = {c["name"]: c for c in o.get("components", [])}
            hp = comps.get("Health", {}).get("maxHealth")
            sprite = comps.get("Sprite", {}).get("spriteSheet") or comps.get("Animation", {}).get("spriteSheet")
            print(f"  {o['name']:24s} | hp={str(hp):6s} | sheet={str(sprite):20s} | comps={list(comps.keys())[:7]}")

    print("\n=== C1_5e.map OBJECTS & SCENERY ===")
    c5 = dec(z.read("assets/DataSecure/Levels/Area1/C1_5e.map"))
    for o in c5.get("objects", []):
        print("  OBJ:", o)
    print("  EFFECTS:", c5.get("effects", []))
    print("  SCENERY count:", len(c5.get("scenery", [])))
    for s in c5.get("scenery", []):
        if s.get("n") or s.get("e"):
            print("  NAMED SCENERY:", s)

    print("\n=== LOCAL BUNDLED LEVEL MAPS (Area1 & Challenges) ===")
    for name in sorted(z.namelist()):
        if name.startswith("assets/DataSecure/Levels/") and name.endswith("e.map"):
            m = dec(z.read(name))
            d = m.get("description", {})
            sheet = d.get("spriteSheetName", "")
            # Check if sheet exists locally in APK!
            has_local = any(sheet and sheet in x for x in z.namelist())
            if has_local:
                plots = sum(1 for o in m.get("objects", []) if "TowerPlot" in o.get("t", ""))
                st = sum(1 for o in m.get("objects", []) if o.get("t") == "SuperTower")
                objs = sorted(set(o.get("t", "") for o in m.get("objects", [])))
                print(f"  {name:48s} | sheet={sheet:26s} | plots={plots:2d} | ST={st} | pts={len(m['path']['points']):2d} | objs={objs}")
