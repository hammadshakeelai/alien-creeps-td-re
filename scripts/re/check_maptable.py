import struct, zipfile

with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

def dump_s(label, start, end):
    print(f'=== {label} (0x{start:X} - 0x{end:X}) ===')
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
                    if len(s) >= 2 and all(32 <= b < 127 for b in s):
                        print(f'  0x{a:X}: {s.decode()}')
        elif (w & 0xFC000000) == 0x94000000 and end - start < 0x300:
            imm26 = w & 0x03FFFFFF
            if imm26 & (1 << 25): imm26 -= (1 << 26)
            print(f'  0x{a:X}: BL 0x{a + (imm26<<2):X}')
        elif w == 0xD65F03C0 and end - start < 0x300:
            print(f'  0x{a:X}: RET')

dump_s('Start_of_MapTable', 0x780600, 0x780AA0)
dump_s('End_of_MapTable', 0x782280, 0x782460)

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    test_maps = [n for n in sorted(z.namelist()) if 'Levels/Test/' in n or 'Levels/Events/' in n]
    print(f'\n=== Extra/Test/Event maps in APK ({len(test_maps)}) ===')
    for tm in test_maps:
        print(' ', tm)
