import zipfile
import struct

with zipfile.ZipFile("build/proper_merged.apk") as z:
    so = z.read("lib/arm64-v8a/libvsearth.so")

# Quick ADRP+ADD xref finder for AArch64 (PT_LOAD diff == 0)
def find_xrefs(target_va, start=0x500000, end=0xE00000):
    target_page = target_va & ~0xFFF
    target_off = target_va & 0xFFF
    hits = []
    for pc in range(start, min(end, len(so) - 8), 4):
        insn = struct.unpack_from("<I", so, pc)[0]
        # ADRP: op=1 (bit 31), bits 28..24 = 10000
        if (insn & 0x9F000000) == 0x90000000:
            immlo = (insn >> 29) & 0x3
            immhi = (insn >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20):
                imm -= (1 << 21)
            page = (pc & ~0xFFF) + (imm << 12)
            if page == target_page:
                rd = insn & 0x1F
                # Look ahead up to 6 instructions for ADD Xd, Xrd, #target_off
                for delta in range(4, 28, 4):
                    insn2 = struct.unpack_from("<I", so, pc + delta)[0]
                    if (insn2 & 0xFFC00000) == 0x91000000:
                        rn = (insn2 >> 5) & 0x1F
                        imm12 = (insn2 >> 10) & 0xFFF
                        if rn == rd and imm12 == target_off:
                            hits.append(hex(pc))
                            break
    return hits

for name, va in [("GuardianPlot", 0x39567A), ("GuardianPlot2", 0x3926B6), ("TroopOwner", 0x395283)]:
    print(f"{name:16s} @ {hex(va)} -> xrefs: {find_xrefs(va)}")
