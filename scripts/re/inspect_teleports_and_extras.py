import zipfile
import json

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    names = sorted(z.namelist())
    print("=== ALL Level/Extra .plist in TabletHiDPI ===")
    for n in names:
        if n.startswith("assets/TabletHiDPI/") and n.endswith(".plist"):
            if any(k in n for k in ("Level", "Extra", "Hero", "Alien", "Tank", "Tunnel", "Human")):
                print(" ", n)

    print("\n=== C2_5e.map path points with extra keys (teleporter!) ===")
    c25 = dec(z.read("assets/DataSecure/Levels/Area2/C2_5e.map"))
    for i, p in enumerate(c25["path"]["points"]):
        if set(p.keys()) != {"x", "y", "w"}:
            print(f"  pt[{i}] = {p}")
    print("  sample connections:", c25["path"]["connections"][:20])
    # Also check connections with length > 2 or unusual jumps!
    pts = c25["path"]["points"]
    for u, v in c25["path"]["connections"]:
        dist = ((pts[u]["x"] - pts[v]["x"])**2 + (pts[u]["y"] - pts[v]["y"])**2) ** 0.5
        if dist > 150:
            print(f"  LONG JUMP conn [{u} -> {v}]: {pts[u]} -> {pts[v]} (dist={dist:.1f})")

    print("\n=== C1_11e.map scenery/bg objects (tb1cover, tb2cover, tb3cover!) ===")
    c11 = dec(z.read("assets/DataSecure/Levels/Area1/C1_11e.map"))
    print("  top-level keys:", list(c11.keys()))
    for k in c11:
        if k not in ("waves", "path", "objects"):
            print(f"  {k}: {str(c11[k])[:300]}")

    print("\n=== C1_5e.map non-wave keys (dropship_door, dropship_ramp!) ===")
    c5 = dec(z.read("assets/DataSecure/Levels/Area1/C1_5e.map"))
    for k in c5:
        if k not in ("waves", "path", "objects"):
            print(f"  {k}: {str(c5[k])[:350]}")

    print("\n=== WorldMap.layout ALL pins & total width ===")
    wm = json.loads(z.read("assets/Layouts/WorldMap.layout").decode("utf-8"))
    root = wm["children"][0]
    print("  root size:", root.get("size"))
    for ch in root.get("children", []):
        if ch.get("name") == "Nodes":
            print(f"  Total Nodes: {len(ch['children'])}")
            for n in ch["children"][:20]:
                print(f"    {n['name']:4s} ({n.get('placeholder-type'):16s}): x={n['position']['x']:6.1f}, y={n['position']['y']:6.1f}")
