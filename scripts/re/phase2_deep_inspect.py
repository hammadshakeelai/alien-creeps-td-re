import zipfile, json, re

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    # 1. Inspect WorldMap.layout -> Nodes panel children!
    for wfile in ['assets/Layouts/WorldMap.layout', 'assets/Layouts/AltWorldMap.layout']:
        wm = json.loads(z.read(wfile).decode('utf-8'))
        def find_panel(node, pname):
            if node.get('name') == pname:
                return node
            for ch in node.get('children', []):
                res = find_panel(ch, pname)
                if res: return res
            return None
        nodes_panel = find_panel(wm, 'Nodes')
        if nodes_panel:
            children = nodes_panel.get('children', [])
            print(f'=== {wfile} -> Nodes children ({len(children)}) ===')
            for ch in children[:5]:
                print(' ', ch.get('type'), ch.get('name'), 'pos:', ch.get('position'), 'tag:', ch.get('tag'))
            print('  ... last 8:')
            for ch in children[-8:]:
                print(' ', ch.get('type'), ch.get('name'), 'pos:', ch.get('position'), 'tag:', ch.get('tag'))

    # 2. Inspect C1_11e.map and C5_10e.map exact structure (objects 't', path format, dynamic events)
    for mname in ['Levels/Area1/C1_11e.map', 'Levels/Area5/C5_10e.map', 'Levels/Test/FutureEventLevels/Rider/E4e.map']:
        m = dec(mname)
        print(f'\n=== {mname} ===')
        print('  desc:', {k: m['description'][k] for k in ['gold', 'lives', 'spriteSheetName', 'enemyAssets', 'themeId', 'sizeX', 'sizeY'] if k in m['description']})
        print('  path keys:', list(m['path'].keys()) if isinstance(m['path'], dict) else type(m['path']))
        if isinstance(m['path'], dict):
            for pk, pv in list(m['path'].items())[:3]:
                print(f'    path["{pk}"]: len={len(pv)}, first 2={pv[:2]}')
        obj_t_counts = {}
        for o in m.get('objects', []):
            t = o.get('t', '?')
            obj_t_counts[t] = obj_t_counts.get(t, 0) + 1
        print('  object types (t):', obj_t_counts)
        # show sample TowerSpot & Barrier/Cover objects
        for o in m.get('objects', []):
            if any(k in str(o.get('t','')).lower() for k in ['tower', 'base', 'hero', 'cover', 'drop', 'spot', 'pad']):
                print('    sample obj:', o)
                if sum(1 for _ in [1]) > 0:
                    pass
        # limit printing
        print('  total waves:', len(m.get('waves', [])))

    # 3. Inspect CT_allenemies1.map (DEVELOPER TEST MAP WITH ALL ENEMIES!!)
    if 'assets/DataSecure/Levels/Test/CT_allenemies1.map' in z.namelist():
        ct = dec('Levels/Test/CT_allenemies1.map')
        print('\n=== CT_allenemies1.map (ALL ENEMY HASHES!) ===')
        print('  enemyAssets:', ct['description'].get('enemyAssets'))
        seen_hashes = []
        for wi, w in enumerate(ct.get('waves', [])):
            wh = sorted(set(e[4] for e in w.get('enemies', []) if len(e) >= 5 and e[1] == 1))
            print(f'  Wave {wi+1}: {wh}')
            for h in wh:
                if h not in seen_hashes: seen_hashes.append(h)

    # 4. Inspect ALL enemy names in Enemies.objdef & check if Guardians / Troops can be placed as objects!
    enemies = dec('Enemies.objdef')['objects']
    print(f'\n=== Enemies.objdef ({len(enemies)} entries) ===')
    for e in enemies:
        # get health & sprite/asset if present
        hp = None
        for c in e.get('components', []):
            if c.get('name') == 'Health':
                hp = c.get('health')
        print(f"  {e.get('name'):32s} hp={hp}")
