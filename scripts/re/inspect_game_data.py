import zipfile, json, re

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    print('=== Hero max levels ===')
    for fn in sorted(z.namelist()):
        if fn.endswith('.herodef'):
            short = fn.split('/')[-1]
            h = dec(short)
            updates = h['data']['updates']
            ml = updates[-1]['level']
            mxp = updates[-1]['upgradeXP']
            print(f'  {short:22s}: levels={len(updates)}, max_level={ml}, max_xp={mxp}')

    ds = dec('DefaultSettings.json')
    print('\n=== dailyRewards sets ===')
    dr = ds.get('dailyRewards', {})
    print(json.dumps(dr.get('sets', {})[:2] if isinstance(dr.get('sets'), list) else dr, indent=2)[:1200])

    print('\n=== iap.packs sample ===')
    print(json.dumps(ds.get('iap', {}).get('packs', [])[:3] if isinstance(ds.get('iap', {}).get('packs'), list) else ds.get('iap', {}).get('packs', {}), indent=2)[:1000])

    print('\n=== All Research IDs across all .researchdef files ===')
    all_research = []
    for fn in sorted(z.namelist()):
        if fn.endswith('.researchdef'):
            short = fn.split('/')[-1]
            rd = dec(short)
            ids = []
            for grp in rd.get('tree', {}).get('groups', []):
                for item in grp:
                    ids.append(item['id'])
            all_research.extend(ids)
            print(f'  {short:30s}: {len(ids)} nodes (first 3: {ids[:3]})')
    print(f'Total research nodes: {len(all_research)}')

    print('\n=== All TowerMods ===')
    tm = dec('TowerMods.moddef')
    print(f'Total TowerMods: {len(tm)}, sample types:', [x.get('type') for x in tm[:8]])
