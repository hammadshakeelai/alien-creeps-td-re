import zipfile
import json

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    # Check min 2stars / 3stars values across ALL vanilla maps
    vals = set()
    for n in z.namelist():
        if n.startswith("assets/DataSecure/Levels/") and n.endswith(".map"):
            try:
                d = dec(z.read(n))["description"]
                vals.add((d.get("lives"), d.get("2stars"), d.get("3stars")))
            except Exception:
                pass
    print("Sample (lives, 2stars, 3stars) in vanilla maps:", sorted(vals)[:15])

    # Check C1_11e.map full overlay & metaObjects
    c11 = dec(z.read("assets/DataSecure/Levels/Area1/C1_11e.map"))
    print("\nC1_11e overlay:")
    for ov in c11.get("overlay", []):
        print(" ", ov)
    print("\nC1_11e waves non-spawn events (ALL waves):")
    for i, w in enumerate(c11["waves"]):
        ev = [e for e in w["enemies"] if e[1] not in (0, 1)]
        print(f"  W{i+1}: {ev}")
