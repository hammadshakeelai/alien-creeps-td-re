import zipfile, json, re

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    def sdbm_masked(s):
        h = 0
        for b in s.encode('utf-8'):
            h = (h * 65599 + b) & 0xFFFFFFFF
        return h & 0x7FFFFFFF

    # 1. Check ALL Aliens*.plist files in the APK
    alien_plists = sorted(set(n.split('/')[-1] for n in z.namelist() if 'Aliens' in n and n.endswith('.plist')))
    print('=== All Aliens*.plist files ===', alien_plists)

    # 2. Map EVERY enemy hash used in ALL existing maps -> enemy name + which enemyAssets plists loaded it!
    enemies = dec('Enemies.objdef')['objects']
    hash_to_name = {sdbm_masked(e['name']): e['name'] for e in enemies}
    enemy_to_plists = {}

    for fn in sorted(z.namelist()):
        if fn.startswith('assets/DataSecure/Levels/Area') and fn.endswith('.map'):
            short = fn.replace('assets/DataSecure/', '')
            m = dec(short)
            ea = m.get('description', {}).get('enemyAssets', [])
            for w in m.get('waves', []):
                for ev in w.get('enemies', []):
                    if len(ev) >= 5 and ev[1] == 1 and isinstance(ev[4], int):
                        ename = hash_to_name.get(ev[4], f'UNKNOWN_{ev[4]}')
                        if ename not in enemy_to_plists:
                            enemy_to_plists[ename] = set(ea)
                        else:
                            enemy_to_plists[ename] &= set(ea)

    print(f'\n=== Enemy -> Exact required Aliens*.plist ({len(enemy_to_plists)} enemies) ===')
    for ename in sorted(enemy_to_plists.keys()):
        hp = next((c.get('health') for e in enemies if e['name'] == ename for c in e.get('components', []) if c.get('name') == 'Health'), '?')
        print(f'  {ename:26s} hash={sdbm_masked(ename):11d}  hp={str(hp):6s}  plist={sorted(enemy_to_plists[ename])}')

    # 3. Check ALL animdef files to verify exact plist for MonsterMech & Area5 enemies
    print('\n=== Check MonsterMech / Boss / Area5 plists in *.animdef ===')
    for fn in sorted(z.namelist()):
        if fn.endswith('.animdef') and ('Alien' in fn or 'Boss' in fn or 'Mech' in fn or 'Tunnel' in fn):
            short = fn.split('/')[-1]
            ad = dec(short)
            # extract frame prefix names
            frames = set()
            for item in (ad if isinstance(ad, list) else []):
                if isinstance(item, dict) and 'name' in item:
                    frames.add(item['name'].split('_')[0])
            print(f'  {short:28s}: prefixes={sorted(frames)[:10]}')

    # 4. Check Troops.objdef & Guardians.objdef names (for extra allied heroes/troops on map!)
    troops = dec('Troops.objdef')['objects']
    guards = dec('Guardians.objdef')['objects']
    print('\n=== Troops.objdef names ===', [t['name'] for t in troops])
    print('=== Guardians.objdef names ===', [g['name'] for g in guards])

    # 5. Check C5_10e.map FULL path graph & objects + C5_10 collision image size!
    c5 = dec('Levels/Area5/C5_10e.map')
    print('\n=== C5_10e.map overlay, effects, metaObjects ===')
    print('  overlay:', c5.get('overlay'))
    print('  effects:', c5.get('effects'))
    print('  metaObjects:', c5.get('metaObjects'))

    # 6. Check if C5_10 exists in LevelDescription.tsv and Missions.tsv
    for tsv in ['assets/Text/en/LevelDescription.tsv', 'assets/Text/en/Missions.tsv', 'assets/Text/en/UI.tsv']:
        lines = [l for l in z.read(tsv).decode('utf-8', errors='ignore').splitlines() if 'C5_10' in l]
        print(f'\n=== {tsv} refs to C5_10 ===')
        for l in lines[:8]:
            print(' ', l[:140])
