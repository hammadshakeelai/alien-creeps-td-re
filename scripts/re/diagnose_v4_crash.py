import zipfile
import struct
import re

with zipfile.ZipFile("build/proper_merged.apk") as z:
    so = z.read("lib/arm64-v8a/libvsearth.so")
    wm = z.read("assets/Layouts/WorldMap.layout").decode("utf-8")

# Find strings referenced near 0x92f000..0x92f400 via ADRP+ADD
def dump_nearby_strings(start, end):
    for pc in range(start, end, 4):
        insn = struct.unpack_from("<I", so, pc)[0]
        if (insn & 0x9F000000) == 0x90000000:
            immlo = (insn >> 29) & 0x3
            immhi = (insn >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20):
                imm -= (1 << 21)
            page = (pc & ~0xFFF) + (imm << 12)
            rd = insn & 0x1F
            for d in range(4, 24, 4):
                insn2 = struct.unpack_from("<I", so, pc + d)[0]
                if (insn2 & 0xFFC00000) == 0x91000000:
                    rn = (insn2 >> 5) & 0x1F
                    imm12 = (insn2 >> 10) & 0xFFF
                    if rn == rd:
                        va = page + imm12
                        if 0x1000 < va < len(so) - 64:
                            raw = so[va:va+64].split(b"\x00")[0]
                            if raw and all(32 <= b < 127 for b in raw):
                                print(f"  0x{pc:08x} -> 0x{va:08x}: {raw.decode('ascii')}")

print("=== Strings referenced around crash PC 0x0092f1f8 ===")
dump_nearby_strings(0x92ef00, 0x92f400)
print("=== Strings referenced around caller #01 0x0093290c ===")
dump_nearby_strings(0x932600, 0x932b00)

# Also check M1 in WorldMap.layout vs MapNodeMiniboss!
import json
w = json.loads(wm)
for ch in w["children"][0]["children"]:
    if ch.get("name") == "Nodes":
        for n in ch["children"]:
            if n.get("placeholder-type") != "MapNode":
                print("Non-MapNode in WorldMap:", n)
