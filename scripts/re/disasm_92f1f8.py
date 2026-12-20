import zipfile
import struct

with zipfile.ZipFile("build/proper_merged.apk") as z:
    so = z.read("lib/arm64-v8a/libvsearth.so")

# Dump instructions + decode branches/loads/compares from 0x0092efd0 to 0x0092f240
def decode_simple(pc, w):
    # BL
    if (w & 0xFC000000) == 0x94000000:
        imm = w & 0x03FFFFFF
        if imm & 0x02000000: imm -= 0x04000000
        return f"bl   0x{pc + imm*4:08x}"
    # B
    if (w & 0xFC000000) == 0x14000000:
        imm = w & 0x03FFFFFF
        if imm & 0x02000000: imm -= 0x04000000
        return f"b    0x{pc + imm*4:08x}"
    # B.cond
    if (w & 0xFF000010) == 0x54000000:
        cond = ["eq","ne","cs","cc","mi","pl","vs","vc","hi","ls","ge","lt","gt","le","al","nv"][w & 0xF]
        imm = (w >> 5) & 0x7FFFF
        if imm & 0x40000: imm -= 0x80000
        return f"b.{cond} 0x{pc + imm*4:08x}"
    # CBZ/CBNZ
    if (w & 0x7E000000) == 0x34000000:
        sf = "x" if (w >> 31) else "w"
        op = "cbnz" if ((w >> 24) & 1) else "cbz"
        rt = w & 0x1F
        imm = (w >> 5) & 0x7FFFF
        if imm & 0x40000: imm -= 0x80000
        return f"{op:4s} {sf}{rt}, 0x{pc + imm*4:08x}"
    # LDR unsigned offset (64/32)
    if (w & 0xBFC00000) == 0xB9400000:
        is64 = (w >> 30) & 1
        imm = ((w >> 10) & 0xFFF) * (8 if is64 else 4)
        rn, rt = (w >> 5) & 0x1F, w & 0x1F
        return f"ldr  {'x' if is64 else 'w'}{rt}, [x{rn}, #{hex(imm)}]"
    # CMP imm
    if (w & 0x7F80001F) == 0x7100001F:
        sf = "x" if (w >> 31) else "w"
        rn = (w >> 5) & 0x1F
        imm = (w >> 10) & 0xFFF
        return f"cmp  {sf}{rn}, #{imm}"
    # ADRP
    if (w & 0x9F000000) == 0x90000000:
        immlo = (w >> 29) & 3
        immhi = (w >> 5) & 0x7FFFF
        imm = (immhi << 2) | immlo
        if imm & (1 << 20): imm -= (1 << 21)
        return f"adrp x{w&0x1F}, 0x{(pc & ~0xFFF) + (imm << 12):x}"
    # ADD imm
    if (w & 0x7F800000) == 0x11000000:
        sf = "x" if (w >> 31) else "w"
        rn, rd, imm = (w >> 5) & 0x1F, w & 0x1F, (w >> 10) & 0xFFF
        return f"add  {sf}{rd}, {sf}{rn}, #{hex(imm)}"
    # BLR
    if (w & 0xFFFFFC1F) == 0xD63F0000:
        return f"blr  x{(w>>5)&0x1F}"
    return f"raw  0x{w:08x}"

for pc in range(0x0092efd0, 0x0092f230, 4):
    w = struct.unpack_from("<I", so, pc)[0]
    mark = "  <=== CRASH" if pc == 0x0092f1f8 else ""
    print(f"0x{pc:08x}: {decode_simple(pc, w)}{mark}")
