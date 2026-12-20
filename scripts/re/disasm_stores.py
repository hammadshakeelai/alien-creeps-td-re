import struct

with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

# Find all string literals & BL calls in a function range to reconstruct exact C++ logic
def analyze_func(name, start, end):
    print(f'\n==================== {name} (0x{start:X} - 0x{end:X}) ====================')
    adrp_pages = {}
    for a in range(start, end, 4):
        w = struct.unpack_from('<I', so, a)[0]
        # ADRP
        if (w & 0x9F000000) == 0x90000000:
            rd = w & 31
            immlo = (w >> 29) & 3
            immhi = (w >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20): imm -= (1 << 21)
            adrp_pages[rd] = (a & ~0xFFF) + (imm << 12)
        # ADD imm12
        elif (w & 0xFFC00000) == 0x91000000:
            rn = (w >> 5) & 31
            rd = w & 31
            imm12 = (w >> 10) & 0xFFF
            if rn in adrp_pages:
                target = adrp_pages[rn] + imm12
                if 0x350000 <= target < 0x420000:
                    s = so[target:target+80].split(b'\x00')[0]
                    if len(s) >= 1 and all(32 <= b < 127 for b in s):
                        print(f'  0x{a:08X}: STR X{rd} = "{s.decode()}" (@0x{target:X})')
        # BL
        elif (w & 0xFC000000) == 0x94000000:
            imm26 = w & 0x03FFFFFF
            if imm26 & (1 << 25): imm26 -= (1 << 26)
            tgt = a + (imm26 << 2)
            print(f'  0x{a:08X}: BL 0x{tgt:08X}')
        # RET
        elif w == 0xD65F03C0:
            print(f'  0x{a:08X}: RET')
        # B.cond / CBZ / CBNZ / TBZ / TBNZ
        elif (w & 0x7E000000) == 0x34000000: # CBZ/CBNZ
            op = 'CBNZ' if (w >> 24) & 1 else 'CBZ'
            rt = w & 31
            imm19 = (w >> 5) & 0x7FFFF
            if imm19 & (1 << 18): imm19 -= (1 << 19)
            print(f'  0x{a:08X}: {op} R{rt} -> 0x{a + (imm19<<2):08X}')
        elif (w & 0xFF000010) == 0x54000000: # B.cond
            conds = ['EQ','NE','CS','CC','MI','PL','VS','VC','HI','LS','GE','LT','GT','LE','AL','NV']
            c = conds[w & 15]
            imm19 = (w >> 5) & 0x7FFFF
            if imm19 & (1 << 18): imm19 -= (1 << 19)
            print(f'  0x{a:08X}: B.{c} -> 0x{a + (imm19<<2):08X}')

analyze_func('SettingsService_updatedAt', 0x9532A0, 0x953420)
analyze_func('SettingsService_fetch', 0x9539E0, 0x953BE0)
analyze_func('HeroDataStore_deserialize', 0x7A9FEC, 0x7AA440)
analyze_func('MapProgressDataStore_deserialize', 0x7AD7E4, 0x7ADB00)
analyze_func('StartingState_loader1', 0xA272E0, 0xA274A0)
