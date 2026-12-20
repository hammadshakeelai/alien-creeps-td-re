import zipfile
import json
import struct

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("AlienCreeps_Mod_v3.apk") as zv3, zipfile.ZipFile("AlienCreeps_Mod_v4.apk") as zv4:
    s3 = dec(zv3.read("assets/DataSecure/DefaultSettings.json"))
    s4 = dec(zv4.read("assets/DataSecure/DefaultSettings.json"))
    print("v3 stargates:", s3.get("progression", {}).get("stargates"))
    print("v3 v2.stargates:", s3.get("v2", {}).get("progression", {}).get("stargates"))

    ml3 = dec(zv3.read("assets/DataSecure/All.maplist"))
    ml4 = dec(zv4.read("assets/DataSecure/All.maplist"))
    print("v3 maplist len:", len(ml3["maps"]), "last 3:", ml3["maps"][-3:])
    print("v4 maplist len:", len(ml4["maps"]), "last 12:", ml4["maps"][-12:])

    # Check if ANY map node layout files exist in assets/Layouts/
    for n in sorted(zv4.namelist()):
        if "MapNode" in n or "WorldMap" in n or "StarGate" in n:
            print("  Layout:", n)
            if n.endswith(".layout"):
                raw = zv4.read(n).decode("utf-8")
                if "StarGateMapNode" in raw or "MapNode" in raw:
                    print("    contains StarGateMapNode:", raw.count("StarGateMapNode"), "MapNode:", raw.count("MapNode"))
