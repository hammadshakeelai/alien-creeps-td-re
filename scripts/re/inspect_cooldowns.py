import struct, zipfile, json

with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

# 1. Inspect 0x9539E0 - 0x953A60 and 0x954580 - 0x954720
print('=== SettingsService::fetch prologue (0x9539DC - 0x953A60) ===')
for a in range(0x9539DC, 0x953A60, 4):
    w = struct.unpack_from('<I', so, a)[0]
    print(f'0x{a:08X}: {w:08X}')

# 2. Check where CommandAbilityHolder & cooldowns live across ALL .objdef files!
with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    for fn in sorted(z.namelist()):
        if fn.endswith('.objdef'):
            short = fn.split('/')[-1]
            d = dec(short)
            objs = d.get('objects', [])
            matches = []
            if isinstance(objs, list):
                for o in objs:
                    name = o.get('name', o.get('id', o.get('templateName', '')))
                    if any(k in str(name).lower() for k in ['command', 'bomb', 'reinforce', 'cryo', 'energy', 'hero']):
                        matches.append((name, o))
            print(f'=== {short}: total={len(objs)}, matches={len(matches)} ===')
            for name, o in matches[:10]:
                print(' ', name, 'keys:', list(o.keys())[:8])
                if 'abilities' in o:
                    for ab in o['abilities']:
                        print('    ability:', ab.get('name', ab.get('id')), 'cooldown:', ab.get('cooldown'), 'maxUses:', ab.get('maxUses'))
                elif 'components' in o:
                    for c in o['components']:
                        if 'cooldown' in str(c).lower() or 'ability' in str(c).lower():
                            print('    comp:', c.get('type', c.get('name')), str(c)[:160])

    # 3. Also check HeroDataStore 'available' vs 'roster' vs Hero* files
    print('\n=== Check Hero*.herodef abilityUnlocked list ===')
    for fn in sorted(z.namelist()):
        if fn.endswith('.herodef'):
            short = fn.split('/')[-1]
            h = dec(short)
            abs_list = [u.get('abilityUnlocked') for u in h['data']['updates'] if u.get('abilityUnlocked')]
            print(f'  {short:22s}: abilities={abs_list}')

    # 4. Also check ALL upgrade names in Hero*.upgradedef
    print('\n=== Check Hero*.upgradedef upgrade names ===')
    for fn in sorted(z.namelist()):
        if fn.endswith('.upgradedef') and 'Hero' in fn:
            short = fn.split('/')[-1]
            u = dec(short)
            names = [x.get('name') for x in u.get('upgrades', [])]
            print(f'  {short:25s}: {names}')
