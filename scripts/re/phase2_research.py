import zipfile, json, zlib

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    # 1. Inspect WorldMap layouts to see how pins on WorldMap are defined!
    world_layouts = [n for n in z.namelist() if 'world' in n.lower() or 'map' in n.lower() and n.endswith('.layout')]
    print('=== World/Map .layout files ===')
    for wl in sorted(world_layouts):
        print(' ', wl)

    # Read WorldMap layout if present
    for wl in sorted(world_layouts):
        if 'worldmap' in wl.lower():
            raw = z.read(wl).decode('utf-8', errors='ignore')
            print(f'\n--- {wl} (len={len(raw)}) preview ---')
            print(raw[:900])
            break

    # 2. Inspect ALL unique wave event codes (enemy[1]) and unique object templates across ALL maps!
    wave_types = {}
    obj_names = set()
    meta_types = set()
    max_paths = (0, '')
    max_waves = (0, '')
    max_towers = (0, '')
    sample_complex_map = None

    for fn in sorted(z.namelist()):
        if fn.startswith('assets/DataSecure/Levels/') and fn.endswith('.map'):
            short = fn.replace('assets/DataSecure/', '')
            try:
                m = dec(short)
            except Exception:
                continue
            # waves
            waves = m.get('waves', [])
            if len(waves) > max_waves[0]:
                max_waves = (len(waves), short)
            for w in waves:
                for e in w.get('enemies', []):
                    if len(e) >= 2:
                        t = e[1]
                        if t not in wave_types:
                            wave_types[t] = (short, e)
            # paths
            paths = m.get('path', [])
            if len(paths) > max_paths[0]:
                max_paths = (len(paths), short)
            # objects
            t_count = 0
            for o in m.get('objects', []):
                on = o.get('type') or o.get('name') or o.get('templateName') or str(list(o.keys()))
                obj_names.add(str(on))
                if 'tower' in str(o).lower() or 'slot' in str(o).lower() or 'pad' in str(o).lower() or 'build' in str(o).lower():
                    t_count += 1
            if t_count > max_towers[0]:
                max_towers = (t_count, short)
            for mo in m.get('metaObjects', []):
                meta_types.add(str(mo.get('type', mo.get('name', list(mo.keys())))))

    print('\n=== Map Extremes across ALL campaign maps ===')
    print('  Max waves:', max_waves)
    print('  Max paths:', max_paths)
    print('  Max tower-like objects:', max_towers)

    print('\n=== ALL unique wave event codes (enemy[1]) ===')
    for k in sorted(wave_types.keys()):
        print(f'  code {k:3d}: example from {wave_types[k][0]} -> {wave_types[k][1]}')

    print('\n=== ALL unique metaObject types ===')
    print(' ', sorted(meta_types)[:30])

    print('\n=== Sample object types across maps (first 40) ===')
    print(' ', sorted(obj_names)[:40])

    # 3. Inspect Enemies.objdef & hash mapping!
    enemies = dec('Enemies.objdef')['objects']
    print(f'\n=== Enemies.objdef count: {len(enemies)} ===')
    # Test what hash function gives 1218609104 for any enemy name!
    def fnv1a_32(s):
        h = 0x811c9dc5
        for b in s.encode('utf-8'):
            h ^= b
            h = (h * 0x01000193) & 0xFFFFFFFF
        return h
    def djb2(s):
        h = 5381
        for b in s.encode('utf-8'):
            h = ((h << 5) + h + b) & 0xFFFFFFFF
        return h
    def sdbm(s):
        h = 0
        for b in s.encode('utf-8'):
            h = (b + (h << 6) + (h << 16) - h) & 0xFFFFFFFF
        return h

    target_hash = 1218609104
    for en in enemies:
        nm = en.get('name', '')
        for hname, hval in [
            ('crc32', zlib.crc32(nm.encode()) & 0xFFFFFFFF),
            ('fnv1a', fnv1a_32(nm)),
            ('djb2', djb2(nm)),
            ('sdbm', sdbm(nm)),
        ]:
            if hval == target_hash:
                print(f'  HASH MATCH! {hname}("{nm}") == {target_hash}')
    print('  First 15 enemy names:', [e.get('name') for e in enemies[:15]])
