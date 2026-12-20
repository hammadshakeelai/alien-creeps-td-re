import zipfile, json, zlib

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    # 1. Inspect WorldMap.layout nodes
    wm = json.loads(z.read('assets/Layouts/WorldMap.layout').decode('utf-8'))
    nodes = []
    def walk_layout(node):
        name = node.get('name', '')
        if 'node' in name.lower() or 'level' in name.lower() or 'c5_' in name.lower() or 'c1_' in name.lower() or node.get('tag'):
            nodes.append((node.get('type'), name, node.get('tag'), node.get('position')))
        for ch in node.get('children', []):
            walk_layout(ch)
    walk_layout(wm)
    print(f'=== WorldMap.layout tagged/node children ({len(nodes)}) ===')
    for n in nodes[:15]:
        print(' ', n)
    print('  ... last 10:')
    for n in nodes[-10:]:
        print(' ', n)

    # 2. Scan ALL maps for wave event codes, metaObjects, object templates, and dynamic route mechanics!
    wave_types = {}
    obj_types = set()
    meta_types = {}
    for fn in sorted(z.namelist()):
        if fn.startswith('assets/DataSecure/Levels/') and fn.endswith('.map'):
            short = fn.replace('assets/DataSecure/', '')
            try:
                m = dec(short)
            except Exception:
                continue
            for w in m.get('waves', []):
                for e in w.get('enemies', []):
                    if len(e) >= 2:
                        t = str(e[1])
                        if t not in wave_types:
                            wave_types[t] = (short, e)
            for o in m.get('objects', []):
                obj_types.add(str(o.get('templateName', o.get('type', o.get('name', list(o.keys()))))))
            for mo in m.get('metaObjects', []):
                mt = str(mo.get('type', mo.get('name', list(mo.keys()))))
                if mt not in meta_types:
                    meta_types[mt] = (short, mo)

    print('\n=== ALL unique wave event codes (enemy[1]) ===')
    for k in sorted(wave_types.keys()):
        print(f'  code {k:20s}: {wave_types[k][0]} -> {wave_types[k][1]}')

    print('\n=== ALL unique metaObject types ===')
    for k in sorted(meta_types.keys()):
        print(f'  meta {k:25s}: {meta_types[k][0]} -> {str(meta_types[k][1])[:180]}')

    print(f'\n=== ALL unique object templates in maps ({len(obj_types)}) ===')
    for ot in sorted(obj_types):
        print(' ', ot)

    # 3. Inspect a complex map (C5_10e.map) structure: objects, path, metaObjects, description
    c5 = dec('Levels/Area5/C5_10e.map')
    print('\n=== C5_10e.map summary ===')
    print('  description:', json.dumps(c5['description']))
    print('  paths count:', len(c5.get('path', [])), 'path keys:', [list(p.keys()) if isinstance(p, dict) else f'list[{len(p)}]' for p in c5.get('path', [])])
    if c5.get('path'):
        print('  path[0] sample:', str(c5['path'][0])[:300])
    print('  objects count:', len(c5.get('objects', [])))
    for o in c5.get('objects', [])[:6]:
        print('   obj:', str(o)[:200])

    # 4. Find the exact hash algorithm used for enemy IDs (e.g. 1218609104)!
    enemies = dec('Enemies.objdef')['objects']
    print(f'\n=== Testing hash functions on Enemies.objdef ({len(enemies)} enemies) ===')
    def fnv1a_32(s):
        h = 0x811c9dc5
        for b in s.encode('utf-8'):
            h ^= b
            h = (h * 0x01000193) & 0xFFFFFFFF
        return h
    def fnv1_32(s):
        h = 0x811c9dc5
        for b in s.encode('utf-8'):
            h = (h * 0x01000193) & 0xFFFFFFFF
            h ^= b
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
    def java_hash(s):
        h = 0
        for b in s.encode('utf-8'):
            h = (h * 31 + b) & 0xFFFFFFFF
        return h
    def jenkins_oaat(s):
        h = 0
        for b in s.encode('utf-8'):
            h = (h + b) & 0xFFFFFFFF
            h = (h + (h << 10)) & 0xFFFFFFFF
            h ^= (h >> 6)
        h = (h + (h << 3)) & 0xFFFFFFFF
        h ^= (h >> 11)
        h = (h + (h << 15)) & 0xFFFFFFFF
        return h

    targets = {1218609104, 1321273023}
    for en in enemies:
        nm = en.get('name', '')
        for hname, hfn in [('crc32', lambda s: zlib.crc32(s.encode()) & 0xFFFFFFFF),
                           ('adler32', lambda s: zlib.adler32(s.encode()) & 0xFFFFFFFF),
                           ('fnv1a', fnv1a_32), ('fnv1', fnv1_32), ('djb2', djb2),
                           ('sdbm', sdbm), ('java31', java_hash), ('jenkins', jenkins_oaat)]:
            if hfn(nm) in targets or (hfn(nm) & 0x7FFFFFFF) in targets:
                print(f'  MATCH!! {hname}("{nm}") = {hfn(nm)}')
