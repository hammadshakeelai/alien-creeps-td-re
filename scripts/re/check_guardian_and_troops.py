import zipfile
import re
import json

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    so = z.read("lib/arm64-v8a/libvsearth.so")
    for pat in [b"GuardianPlot", b"GuardianState", b"HeroView", b"TroopState", b"RangeMiniHero", b"miniTank", b"SuperTower", b"TowerPlot", b"InfantryTower", b"Reinforcement"]:
        hits = sorted(set(m.group(0).decode("ascii", "ignore") for m in re.finditer(rb"[A-Za-z0-9_:]*" + pat + rb"[A-Za-z0-9_:]*", so)))
        print(f"=== {pat.decode()} ({len(hits)} hits) ===")
        for h in hits[:30]:
            print(" ", h)

    # Check if any vanilla map has pre-placed InfantryTower, RangedTower, GuardianPlot3, etc.
    print("\n=== ALL UNIQUE OBJECT TYPES ACROSS ALL MAPS ===")
    types = {}
    for name in sorted(z.namelist()):
        if name.startswith("assets/DataSecure/Levels/") and name.endswith(".map"):
            try:
                m = dec(z.read(name))
                for o in m.get("objects", []):
                    t = o.get("t")
                    if t not in types:
                        types[t] = (name, o)
            except Exception:
                pass
    for t in sorted(types):
        print(f"  {t:30s} | sample={types[t][1]} ({types[t][0]})")
