import zipfile, json

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    m = dec('Levels/Area1/C1_5e.map')
    pts = m['path']['points']
    conns = m['path']['connections']
    print(f'=== C1_5e.map Path Graph ({len(pts)} pts, {len(conns)} conns) ===')
    adj = {}
    indeg = {i: 0 for i in range(len(pts))}
    for u, v in conns:
        adj.setdefault(u, []).append(v)
        indeg[v] = indeg.get(v, 0) + 1

    # Trace every route from indeg==0 to outdeg==0
    spawns = [i for i in range(len(pts)) if indeg[i] == 0]
    routes = []
    def dfs(u, path):
        if u not in adj:
            routes.append(path)
            return
        for v in adj[u]:
            dfs(v, path + [v])
    for sp in spawns:
        dfs(sp, [sp])

    print(f'Total routes traced: {len(routes)}')
    for idx, r in enumerate(routes):
        p0 = pts[r[0]]
        pm = pts[r[len(r)//2]]
        pe = pts[r[-1]]
        print(f'  Route {idx}: len={len(r):2d} | start[{r[0]}]=({p0["x"]:4d},{p0["y"]:4d}) -> mid[{r[len(r)//2]}]=({pm["x"]:4d},{pm["y"]:4d}) -> end[{r[-1]}]=({pe["x"]:4d},{pe["y"]:4d})')

    print('\n=== Existing TowerPlots & Blocked Plots in C1_5e.map ===')
    for o in m['objects']:
        if 'Tower' in o.get('t', '') or 'Guardian' in o.get('t', ''):
            print(f"  {o['t']:20s} @ ({o['x']:4d}, {o['y']:4d})")

    print('\n=== Wave spawn (e[2], e[3]) usage in C1_5e.map ===')
    for wi, w in enumerate(m['waves']):
        sp_used = sorted(set((e[2], e[3]) for e in w['enemies'] if len(e)>=5 and e[1]==1))
        print(f'  Wave {wi+1}: {sp_used}')

    # Check All.maplist full entries for Area 1 to see exact tuple format (including M1!)
    ml = dec('All.maplist')
    print('\n=== All.maplist Area 1 entries ===')
    for row in ml['maps'][:12]:
        print(' ', row)
