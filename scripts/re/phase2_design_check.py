import zipfile, json, struct

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    # 1. All Area 1 node positions in WorldMap.layout
    wm = json.loads(z.read('assets/Layouts/WorldMap.layout').decode('utf-8'))
    nodes = [ch for ch in wm['children'][0]['children'] if ch.get('name') == 'Nodes'][0]['children']
    print('=== Area 1 WorldMap Nodes (x < 1200) ===')
    for n in nodes:
        if n['position']['x'] < 1200:
            print(f"  Pin '{n['name']:3s}' @ ({n['position']['x']:6.1f}, {n['position']['y']:6.1f}) type={n.get('placeholder-type')}")

    # 2. Check all Area 1 maps' spriteSheetName, paths, TowerPlots, and boss/dynamic events
    print('\n=== Locally bundled Area 1 & Challenge maps ===')
    for mp in [
        'Levels/Area1/C1_3e.map',
        'Levels/Area1/C1_4e.map',
        'Levels/Area1/C1_5e.map',
        'Levels/Area1/C1_6e.map',
        'Levels/Area1/C1_7e.map',
        'Levels/Area1/C1_8e.map',
        'Levels/Area1/C1_10e.map',
        'Levels/Area1/C1_11e.map',
        'Levels/Area1/A1_6c.map',
        'Levels/Area1/A1_7e.map',
    ]:
        if 'assets/DataSecure/' + mp in z.namelist():
            m = dec(mp)
            desc = m['description']
            pts = m['path']['points']
            conns = m['path']['connections']
            indeg = {i:0 for i in range(len(pts))}
            outdeg = {i:0 for i in range(len(pts))}
            for u,v in conns:
                outdeg[u] = outdeg.get(u,0)+1
                indeg[v] = indeg.get(v,0)+1
            sp = [i for i in range(len(pts)) if indeg[i]==0]
            ex = [i for i in range(len(pts)) if outdeg[i]==0]
            fk = [i for i in range(len(pts)) if outdeg[i]>1]
            tplots = sum(1 for o in m.get('objects',[]) if 'TowerPlot' in str(o.get('t','')))
            print(f"  {mp:25s}: sheet={desc.get('spriteSheetName'):26s} plots={tplots:2d} pts={len(pts):2d} spawns={len(sp)} exits={len(ex)} forks={len(fk)} waves={len(m['waves'])}")

    # 3. Inspect C1_5e.map (Area 1 Boss Level — TheTank!) and A1_6c.map & C1_11e.map!
    c1_5 = dec('Levels/Area1/C1_5e.map')
    print('\n=== C1_5e.map details (TheTank level!) ===')
    print('  desc:', json.dumps(c1_5['description']))
    print('  objects:', [o for o in c1_5['objects'] if o.get('t') != 'TowerPlot'][:10])
    print('  overlay:', c1_5.get('overlay', [])[:6])
    print('  effects:', c1_5.get('effects', [])[:6])
    for wi, w in enumerate(c1_5['waves']):
        non_sp = [e for e in w['enemies'] if len(e)>=2 and e[1]!=1]
        if non_sp:
            print(f'  Wave {wi+1} events:', non_sp[:8])

    # 4. Check what particle/explosion effects exist in assets/Particles/ and Objects.objdef
    particles = sorted(n.split('/')[-1] for n in z.namelist() if n.startswith('assets/Particles/') or n.startswith('assets/particles2d/'))
    print(f'\n=== Bundled particle files (sample 20 of {len(particles)}) ===')
    print(' ', [p for p in particles if any(k in p.lower() for k in ['expl', 'fire', 'drop', 'smoke', 'dust', 'rock', 'shock', 'tele'])][:25])

    # 5. Check RangeMiniHero & HeroSarge/HeroMech in Troops.objdef / Guardians.objdef
    troops = dec('Troops.objdef')['objects']
    for t in troops:
        if t['name'] in ('RangeMiniHero', 'MOD_ReinforcementTroop', 'miniTank'):
            print(f"\n=== Troop: {t['name']} ===")
            print('  components:', [c.get('name') for c in t.get('components', [])])
            hp = next((c for c in t.get('components', []) if c.get('name') == 'Health'), None)
            print('  Health:', hp)

# 6. Check GuardianPlot / GuardianPlot2 spawning logic in libvsearth.so (0x8693E0 - 0x8696A0)
with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()
print('\n=== GuardianPlot / Hero spawning strings (0x869380 - 0x8696C0) ===')
adrp = {}
for a in range(0x869380, 0x8696C0, 4):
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
