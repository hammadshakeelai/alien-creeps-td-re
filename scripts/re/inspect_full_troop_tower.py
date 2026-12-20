import zipfile
import json

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    towers = dec(z.read("assets/DataSecure/Towers.objdef"))
    for o in towers["objects"]:
        if o["name"] == "ArtilleryTowerSpec2":
            print("=== FULL ArtilleryTowerSpec2 ===")
            print(json.dumps(o, indent=2))

    troops = dec(z.read("assets/DataSecure/Troops.objdef"))
    for o in troops["objects"]:
        if o["name"] in ("RangeMiniHero", "ArtilleryDrone", "MOD_InfantryTroop4b"):
            print(f"\n=== FULL TROOP {o['name']} ===")
            print(json.dumps(o, indent=2)[:2500])

    # Check if PIL/Pillow is available so we can inspect collision PNGs too!
    try:
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(z.read("assets/DataSecure/Levels/Area1/C1_5.map.collision.png")))
        print(f"\nPillow available! C1_5.map.collision.png size={img.size}, mode={img.mode}")
    except Exception as e:
        print(f"\nPillow check: {e}")
