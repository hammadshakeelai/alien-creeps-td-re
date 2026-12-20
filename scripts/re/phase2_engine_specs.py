import zipfile, json, re

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    # 1. Exact WorldMap.layout Place Holder 50 structure & canvas dimensions
    wm = json.loads(z.read('assets/Layouts/WorldMap.layout').decode('utf-8'))
    content = wm['children'][0]
    print('=== WorldMap.layout content size ===', content.get('size'))
    for ch in content.get('children', []):
        if ch.get('name', '').startswith('background'):
            print('  bg:', ch.get('name'), 'pos:', ch.get('position'), 'size:', ch.get('size'), 'graphic:', ch.get('graphic'))
        if ch.get('name') == 'Nodes':
            print('  Nodes sample [49] (Pin 50):', json.dumps(ch['children'][-1], indent=2))
            print('  All 51 node names in WorldMap.layout:', [x.get('name') for x in ch['children']])

    # 2. Check LevelDescription.tsv format
    ld = z.read('assets/Text/en/LevelDescription.tsv').decode('utf-8', errors='ignore').splitlines()
    print(f'\n=== LevelDescription.tsv ({len(ld)} lines, last 8) ===')
    for line in ld[-8:]:
        print(' ', line[:140])

    # 3. Check ALL enemy hash IDs used across ALL maps and correlate with CT_allenemies1.map & Enemies.objdef
    enemies = dec('Enemies.objdef')['objects']
    enemy_names = [e['name'] for e in enemies]
    print(f'\n=== Enemies.objdef ({len(enemy_names)} enemies) ===')
    for e in enemies:
        hp = next((c.get('health') for c in e.get('components', []) if c.get('name') == 'Health'), None)
        arm = next((c.get('normalArmour') for c in e.get('components', []) if c.get('name') == 'Health'), None)
        fly = any(c.get('unitKind') == 2 or 'fly' in str(c).lower() for c in e.get('components', []))
        print(f"  {e['name']:32s} hp={str(hp):6s} arm={str(arm):5s} fly={fly}")

    # Collect every unique enemy hash ID across all maps + where it appears
    hash_to_maps = {}
    for fn in sorted(z.namelist()):
        if fn.startswith('assets/DataSecure/Levels/') and fn.endswith('.map'):
            short = fn.replace('assets/DataSecure/', '')
            try:
                m = dec(short)
            except Exception:
                continue
            assets = m.get('description', {}).get('enemyAssets', [])
            for w in m.get('waves', []):
                for ev in w.get('enemies', []):
                    if len(ev) >= 5 and ev[1] == 1 and isinstance(ev[4], int):
                        hid = ev[4]
                        if hid not in hash_to_maps:
                            hash_to_maps[hid] = (short, assets)
    print(f'\n=== Unique enemy hashes across ALL maps: {len(hash_to_maps)} ===')
    for hid, (mp, assets) in list(sorted(hash_to_maps.items()))[:25]:
        print(f'  {hid:12d} (0x{hid:08X}) -> {mp:32s} assets={assets}')

    # 4. Inspect C1_11e.map waves (how TunnelBeast + code 2/7/11 dynamic routes work!)
    c11 = dec('Levels/Area1/C1_11e.map')
    print('\n=== C1_11e.map non-spawn wave events (code != 1) ===')
    for wi, w in enumerate(c11['waves']):
        evs = [e for e in w['enemies'] if len(e) >= 2 and e[1] != 1]
        if evs:
            print(f'  Wave {wi+1}: {evs}')

# 5. Check how libvsearth.so maps All.maplist codes (e.g. C5_10) to file paths!
with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

print('\n=== Map path resolution strings in libvsearth.so ===')
for m in re.finditer(rb'Levels/Area[0-9a-zA-Z_%./-]*', so):
    print(f'  0x{m.start():X}:', m.group().decode())
    if m.start() > 0x370000:
        break
print('  Count of Levels/Area strings:', len(re.findall(rb'Levels/Area', so)))
for pat in [rb'GuardianPlot[0-9a-zA-Z_]*', rb'All\.maplist', rb'WorldMap\.layout', rb'Levels/%', rb'Area%']:
    hits = sorted(set(x.decode() for x in re.findall(pat, so)))
    print(f'  Pattern {pat.decode()}: {hits}')
