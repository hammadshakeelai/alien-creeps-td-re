import zipfile
import struct

with zipfile.ZipFile("build/proper_merged.apk") as z:
    so = z.read("lib/arm64-v8a/libvsearth.so")

# Find exact file offsets of "GuardianPlot", "GuardianPlot2", "TroopOwner"
for s in [b"GuardianPlot\x00", b"GuardianPlot2\x00", b"TroopOwner\x00", b"TowerPlot\x00"]:
    idx = 0
    hits = []
    while True:
        idx = so.find(s, idx)
        if idx == -1:
            break
        hits.append(hex(idx))
        idx += 1
    print(f"{s[:-1].decode():16s} -> {hits}")

# Also inspect how C1_5e.map's existing routes 0..5 are drawn on screen vs our extra tower plots!
import json
def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    c5 = dec(z.read("assets/DataSecure/Levels/Area1/C1_5e.map"))
    pts = c5["path"]["points"]
    conns = c5["path"]["connections"]
    print(f"\nC1_5e.map path points ({len(pts)}) & existing TowerPlots:")
    for o in c5["objects"]:
        if "TowerPlot" in o["t"] or "SuperTower" in o["t"] or "Guardian" in o["t"]:
            print(f"  {o['t']:20s} ({o['x']:4d}, {o['y']:4d})")
