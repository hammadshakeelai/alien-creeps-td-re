import struct, zipfile, json

with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

def dump_words(name, start, end):
    print(f'\n=== {name} (0x{start:X} - 0x{end:X}) ===')
    for a in range(start, end, 4):
        w = struct.unpack_from('<I', so, a)[0]
        extra = ''
        if (w & 0xFC000000) == 0x94000000:
            imm26 = w & 0x03FFFFFF
            if imm26 & (1 << 25): imm26 -= (1 << 26)
            extra = f'  ; BL 0x{a + (imm26<<2):08X}'
        elif (w & 0xFF000010) == 0x54000000:
            conds = ['EQ','NE','CS','CC','MI','PL','VS','VC','HI','LS','GE','LT','GT','LE','AL','NV']
            imm19 = (w >> 5) & 0x7FFFF
            if imm19 & (1 << 18): imm19 -= (1 << 19)
            extra = f'  ; B.{conds[w&15]} 0x{a + (imm19<<2):08X}'
        elif (w & 0x7E000000) == 0x34000000:
            op = 'CBNZ' if (w >> 24) & 1 else 'CBZ'
            imm19 = (w >> 5) & 0x7FFFF
            if imm19 & (1 << 18): imm19 -= (1 << 19)
            extra = f'  ; {op} R{w&31} -> 0x{a + (imm19<<2):08X}'
        elif (w & 0x7F000000) == 0x71000000: # SUBS imm12 (CMP imm)
            imm12 = (w >> 10) & 0xFFF
            rn = (w >> 5) & 31
            rd = w & 31
            if rd == 31:
                extra = f'  ; CMP R{rn}, #{imm12}'
        print(f'0x{a:08X}: {w:08X}{extra}')

dump_words('MapProgressDataStore_deserialize_hdr', 0x7AD7E4, 0x7AD8E4)
dump_words('SettingsService_onResponse', 0x9546E0, 0x954790)

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    print('\n=== HeroRoxie.upgradedef ===')
    print(json.dumps(dec('HeroRoxie.upgradedef'), indent=2)[:700])
    print('\n=== Reinforcement.upgradedef ===')
    print(json.dumps(dec('Reinforcement.upgradedef'), indent=2)[:700])
    print('\n=== CryoBomb.upgradedef ===')
    print(json.dumps(dec('CryoBomb.upgradedef'), indent=2)[:500])
    print('\n=== EnergyBoost.upgradedef ===')
    print(json.dumps(dec('EnergyBoost.upgradedef'), indent=2)[:500])

    # Check Objects.objdef for CommandAbilityHolder & Hero cooldowns
    objs = dec('Objects.objdef')
    print('\n=== Objects.objdef object names matching Command/Bomb/Reinforce/Cryo/Energy ===')
    for k, v in (objs.get('objects', {}).items() if isinstance(objs.get('objects'), dict) else []):
        if any(w in k.lower() for w in ['command', 'bomb', 'reinforce', 'cryo', 'energy', 'airstrike']):
            print(' ', k, '-> abilities:', [a.get('name') or a.get('id') for a in v.get('abilities', [])] if isinstance(v, dict) else type(v))
    if isinstance(objs.get('objects'), dict):
        print('Sample Objects.objdef keys:', list(objs['objects'].keys())[:20])
