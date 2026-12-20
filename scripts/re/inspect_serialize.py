import struct

with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

def analyze_func(name, start, end):
    print(f'\n==================== {name} (0x{start:X} - 0x{end:X}) ====================')
    adrp_pages = {}
    for a in range(start, end, 4):
        w = struct.unpack_from('<I', so, a)[0]
        if (w & 0x9F000000) == 0x90000000:
            rd = w & 31
            immlo = (w >> 29) & 3
            immhi = (w >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20): imm -= (1 << 21)
            adrp_pages[rd] = (a & ~0xFFF) + (imm << 12)
        elif (w & 0xFFC00000) == 0x91000000:
            rn = (w >> 5) & 31
            rd = w & 31
            imm12 = (w >> 10) & 0xFFF
            if rn in adrp_pages:
                target = adrp_pages[rn] + imm12
                if 0x350000 <= target < 0x420000:
                    s = so[target:target+80].split(b'\x00')[0]
                    if len(s) >= 1 and all(32 <= b < 127 for b in s):
                        print(f'  0x{a:08X}: STR X{rd} = "{s.decode()}"')
        elif (w & 0xFC000000) == 0x94000000:
            imm26 = w & 0x03FFFFFF
            if imm26 & (1 << 25): imm26 -= (1 << 26)
            print(f'  0x{a:08X}: BL 0x{a + (imm26 << 2):08X}')
        elif w == 0xD65F03C0:
            print(f'  0x{a:08X}: RET')

analyze_func('HeroDataStore_serialize', 0x7A9D78, 0x7A9FEC)
analyze_func('HeroDataStore_loadRoster', 0x7AA5B4, 0x7AAA80)
analyze_func('MapProgressDataStore_serialize', 0x7AD63C, 0x7AD7E4)
analyze_func('Player_applyStartingState', 0xA255C8, 0xA25800)
analyze_func('TowerModDataStore_deserialize', 0x7CB870, 0x7CBE20)
