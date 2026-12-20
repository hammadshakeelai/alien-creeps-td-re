import zipfile
import json
import struct

with zipfile.ZipFile("build/proper_merged.apk") as z:
    so = z.read("lib/arm64-v8a/libvsearth.so")

# Check if capstone is available for quick clean disassembly of 0x869410 (GuardianPlot) and 0x7405c4 (TroopOwner)
try:
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    for label, start, length in [("GuardianPlot_area", 0x8693E0, 0x200), ("TroopOwner_area", 0x740580, 0x160)]:
        print(f"\n=== {label} ({hex(start)}) ===")
        for ins in md.disasm(so[start:start+length], start):
            print(f"  0x{ins.address:08x}: {ins.mnemonic:8s} {ins.op_str}")
except ImportError:
    print("capstone not installed; checking strings near GuardianPlot/TroopOwner & Teleport_effect")

# Also check Teleport_effect & Teleport_effect2 in Objects.objdef AND verify whether their sprites are locally bundled!
def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    names = set(z.namelist())
    # Check what local plists exist in assets!
    plists = sorted(n for n in names if n.endswith(".plist") and "Levels" not in n)
    print(f"\n=== Local non-level plists ({len(plists)}) ===")
    for p in plists:
        if any(k in p.lower() for k in ("hero", "alien", "human", "tower", "effect", "particle", "teleport", "drop", "tank", "tunnel", "boss", "level")):
            print(" ", p)

    # Check if Teleport_effect uses local particles/sprites
    objs = dec(z.read("assets/DataSecure/Objects.objdef"))
    for o in objs["objects"]:
        if o["name"] in ("Teleport_effect", "Teleport_effect2", "EnemiesAlertTriggerTeleporter"):
            print(f"\n=== Objects.objdef :: {o['name']} ===")
            print(json.dumps(o, indent=2))
