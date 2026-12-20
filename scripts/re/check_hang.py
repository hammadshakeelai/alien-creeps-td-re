import struct

with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

# 1. Find all BL callers to 0x00953A0C (SettingsService::fetch) and 0x00954C60
for target_name, target in [('SettingsService::fetch', 0x00953A0C), ('SettingsService::notify?', 0x00954C60)]:
    callers = []
    for a in range(0x400000, 0xFA0000, 4):
        w = struct.unpack_from('<I', so, a)[0]
        if (w & 0xFC000000) == 0x94000000:
            imm26 = w & 0x03FFFFFF
            if imm26 & (1 << 25): imm26 -= (1 << 26)
            if a + (imm26 << 2) == target:
                callers.append(hex(a))
    print(f'Callers of {target_name} (0x{target:X}): {callers}')

# 2. Disassemble 0x954580 - 0x954760 (SettingsService::onResponse full body!)
print('\n=== SettingsService::onResponse (0x954580 - 0x954760) ===')
adrp = {}
for a in range(0x954580, 0x954760, 4):
    w = struct.unpack_from('<I', so, a)[0]
    info = ''
    if (w & 0x9F000000) == 0x90000000:
        rd = w & 31
        immlo = (w >> 29) & 3
        immhi = (w >> 5) & 0x7FFFF
        imm = (immhi << 2) | immlo
        if imm & (1 << 20): imm -= (1 << 21)
        adrp[rd] = (a & ~0xFFF) + (imm << 12)
        info = f'ADRP X{rd}, 0x{adrp[rd]:X}'
    elif (w & 0xFFC00000) == 0x91000000:
        rn, rd = (w >> 5) & 31, w & 31
        imm12 = (w >> 10) & 0xFFF
        if rn in adrp:
            t = adrp[rn] + imm12
            if 0x350000 <= t < 0x420000:
                s = so[t:t+60].split(b'\x00')[0]
                if all(32 <= b < 127 for b in s):
                    info = f'STR X{rd} = "{s.decode()}"'
    elif (w & 0xFC000000) == 0x94000000:
        imm26 = w & 0x03FFFFFF
        if imm26 & (1 << 25): imm26 -= (1 << 26)
        info = f'BL 0x{a + (imm26<<2):08X}'
    elif (w & 0xFF000010) == 0x54000000:
        conds = ['EQ','NE','CS','CC','MI','PL','VS','VC','HI','LS','GE','LT','GT','LE','AL','NV']
        imm19 = (w >> 5) & 0x7FFFF
        if imm19 & (1 << 18): imm19 -= (1 << 19)
        info = f'B.{conds[w&15]} 0x{a + (imm19<<2):08X}'
    elif (w & 0x7E000000) == 0x34000000:
        op = 'CBNZ' if (w >> 24) & 1 else 'CBZ'
        imm19 = (w >> 5) & 0x7FFFF
        if imm19 & (1 << 18): imm19 -= (1 << 19)
        info = f'{op} R{w&31} -> 0x{a + (imm19<<2):08X}'
    elif (w & 0xFC000000) == 0x14000000:
        imm26 = w & 0x03FFFFFF
        if imm26 & (1 << 25): imm26 -= (1 << 26)
        info = f'B 0x{a + (imm26<<2):08X}'
    elif w == 0xD65F03C0:
        info = 'RET'
    if info:
        print(f'  0x{a:08X}: {w:08X}  ; {info}')
