import zipfile
import struct
import json

with zipfile.ZipFile("build/proper_merged.apk") as z:
    so = z.read("lib/arm64-v8a/libvsearth.so")
    wm = json.loads(z.read("assets/Layouts/WorldMap.layout").decode("utf-8"))
    awm = json.loads(z.read("assets/Layouts/AltWorldMap.layout").decode("utf-8"))

# Check ALL children of WorldMap.layout & AltWorldMap.layout (looking for StarGate, Nodes, routeTo, etc.!)
def inspect_layout(name, doc):
    print(f"=== {name} ===")
    for ch in doc["children"][0]["children"]:
        print(f"  child: name={ch.get('name')!r:20s} type={ch.get('type')!r:15s} n_children={len(ch.get('children', []))}")
        if ch.get("name") in ("Nodes", "StarGates", "Paths", "Routes"):
            types = {}
            for c in ch.get("children", []):
                pt = c.get("placeholder-type", c.get("type"))
                types[pt] = types.get(pt, 0) + 1
            print("    types:", types)

inspect_layout("WorldMap.layout", wm)
inspect_layout("AltWorldMap.layout", awm)

# Check what pins exist in WorldMap vs AltWorldMap!
wm_nodes = {c["name"] for ch in wm["children"][0]["children"] if ch.get("name") == "Nodes" for c in ch["children"]}
awm_nodes = {c["name"] for ch in awm["children"][0]["children"] if ch.get("name") == "Nodes" for c in ch["children"]}
print("In WorldMap only:", sorted(wm_nodes - awm_nodes))
print("In AltWorldMap only:", sorted(awm_nodes - wm_nodes))

# Also check if AlienCreeps_Mod_v4.apk's WorldMap.layout / AltWorldMap.layout / All.maplist look valid!
with zipfile.ZipFile("AlienCreeps_Mod_v4.apk") as zv4:
    wm4 = json.loads(zv4.read("assets/Layouts/WorldMap.layout").decode("utf-8"))
    awm4 = json.loads(zv4.read("assets/Layouts/AltWorldMap.layout").decode("utf-8"))
    for ch in wm4["children"][0]["children"]:
        if ch.get("name") == "Nodes":
            print("v4 WorldMap Nodes last 12:", [(c["name"], c.get("placeholder-type"), c["position"]) for c in ch["children"][-12:]])
    # Also check ALL occurrences of "StarGateMapNode" in WorldMap.layout & AltWorldMap.layout!
    raw_wm4 = zv4.read("assets/Layouts/WorldMap.layout").decode("utf-8")
    raw_awm4 = zv4.read("assets/Layouts/AltWorldMap.layout").decode("utf-8")
    print("StarGateMapNode in v4 WorldMap:", raw_wm4.count("StarGateMapNode"), "AltWorldMap:", raw_awm4.count("StarGateMapNode"))

# Print raw hex opcodes at 0x0092f1c0 .. 0x0092f220 so we can read every single instruction around crash PC 0x0092f1f8!
print("\n=== Opcodes around 0x0092f1f8 ===")
for pc in range(0x0092f1b0, 0x0092f224, 4):
    w = struct.unpack_from("<I", so, pc)[0]
    mark = " <-- CRASH PC" if pc == 0x0092f1f8 else ""
    print(f"  0x{pc:08x}: {w:08x}{mark}")
