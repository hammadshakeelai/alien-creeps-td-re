import struct

with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

# 1. Inspect the function containing 0x780C88 (where Levels/Area1/C1_10e.map is used!)
# Look backward from 0x780AA0 to find its start & strings
def dump_strings(label, start, end):
    print(f'\n=== {label} (0x{start:X} - 0x{end:X}) ===')
    adrp = {}
    for a in range(start, end, 4):
        w = struct.unpack_from('<I', so, a)[0]
        if (w & 0x9F000000) == 0x90000000:
            rd = w & 31
            immlo, immhi = (w >> 29) & 3, (w >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20): imm -= (1 << 21)
            adrp[rd] = (a & ~0xFFF) + (imm << 12)
        elif (w & 0xFFC00000) == 0x91000000:
            rn, rd = (w >> 5) & 31, w & 31
            if rn in adrp:
                t = adrp[rn] + ((w >> 10) & 0xFFF)
                if 0x350000 <= t < 0x420000:
                    s = so[t:t+70].split(b'\x00')[0]
                    if len(s) >= 1 and all(32 <= b < 127 for b in s):
                        print(f'  0x{a:X}: "{s.decode()}"')

dump_strings('Before_0x780AA0', 0x780400, 0x780800)
dump_strings('After_0x781B00', 0x781B00, 0x782500)

# 2. Find xrefs to 'All.maplist' (0x368807) using broader ADD lookahead (up to 20 instructions)
def find_wide(pos):
    tp, to = pos & ~0xFFF, pos & 0xFFF
    refs = []
    for i in range(0x400000, 0xFA0000, 4):
        w1 = struct.unpack_from('<I', so, i)[0]
        if (w1 & 0x9F000000) == 0x90000000:
            immlo, immhi = (w1 >> 29) & 3, (w1 >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20): imm -= (1 << 21)
            if (i & ~0xFFF) + (imm << 12) == tp:
                rd = w1 & 31
                for j in range(1, 20):
                    if i + j*4 >= len(so): break
                    w2 = struct.unpack_from('<I', so, i + j*4)[0]
                    if (w2 & 0xFFC00000) == 0x91000000 and ((w2 >> 5) & 31) == rd and ((w2 >> 10) & 0xFFF) == to:
                        refs.append(i)
                        break
    return refs

for name, pos in [('All.maplist', 0x368807), ('Nodes_1', 0x374973), ('Nodes_2', 0x38d59d), ('MapNode', 0x3701c4)]:
    refs = find_wide(pos)
    print(f'{name} (@0x{pos:X}) -> {[hex(r) for r in refs]}')
    if refs and name == 'All.maplist':
        dump_strings('Around_All.maplist', refs[0] - 0x200, refs[0] + 0x500)
    if refs and name.startswith('Nodes'):
        dump_strings(f'Around_{name}', refs[0] - 0x150, refs[0] + 0x350)
