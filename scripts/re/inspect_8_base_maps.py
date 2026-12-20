import zipfile
import json

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

base_maps = [
    "assets/DataSecure/Levels/Area1/C1_5e.map",
    "assets/DataSecure/Levels/Area1/C1_11e.map",
    "assets/DataSecure/Levels/Area1/C1_6e.map",
    "assets/DataSecure/Levels/Area1/C1_7e.map",
    "assets/DataSecure/Levels/Area1/C1_4e.map",
    "assets/DataSecure/Levels/Area1/C1_8e.map",
    "assets/DataSecure/Levels/Area1/C1_9e.map",
    "assets/DataSecure/Levels/Area1/C1_10e.map",
]

with zipfile.ZipFile("build/proper_merged.apk") as z:
    # 1. Check 2stars/3stars in Veteran ('n') maps
    c1n = dec(z.read("assets/DataSecure/Levels/Area1/C1_1n.map"))
    print("C1_1n description:", c1n["description"])

    # 2. Inspect path graphs, exits, starts, objects, and collision files of all 8 base maps!
    for mp in base_maps:
        m = dec(z.read(mp))
        pts = m["path"]["points"]
        conns = m["path"]["connections"]
        adj = {}
        indeg = {i: 0 for i in range(len(pts))}
        outdeg = {i: 0 for i in range(len(pts))}
        for u, v in conns:
            adj.setdefault(u, []).append(v)
            indeg[v] = indeg.get(v, 0) + 1
            outdeg[u] = outdeg.get(u, 0) + 1
        starts = [i for i in range(len(pts)) if indeg[i] == 0]
        exits = [i for i in range(len(pts)) if outdeg[i] == 0]
        # Trace all routes via DFS
        routes = []
        def dfs(u, path):
            if u not in adj:
                routes.append(path)
                return
            for v in adj[u]:
                dfs(v, path + [v])
        for s in starts:
            dfs(s, [s])

        coll = mp[:-5] + ".map.collision.png"
        has_coll = coll in z.namelist()
        print(f"\n=== {mp} (sheet={m['description'].get('spriteSheetName')}, coll={has_coll}) ===")
        print(f"  pts={len(pts)}, conns={len(conns)}, routes={len(routes)}")
        print(f"  starts={[(i, pts[i]['x'], pts[i]['y']) for i in starts]}")
        print(f"  exits={[(i, pts[i]['x'], pts[i]['y']) for i in exits]}")
        for ri, r in enumerate(routes):
            s_pt = (pts[r[0]]['x'], pts[r[0]]['y'])
            e_pt = (pts[r[-1]]['x'], pts[r[-1]]['y'])
            print(f"    Route {ri}: len={len(r):2d} | {r[0]}{s_pt} -> ... -> {r[-1]}{e_pt}")
        plots = [(o['t'], o['x'], o['y']) for o in m['objects'] if 'TowerPlot' in o['t'] or 'SuperTower' in o['t'] or 'Guardian' in o['t'] or 'Tunnel' in o['t']]
        print(f"  key objects ({len(plots)}): {plots}")
        print(f"  effects ({len(m.get('effects', []))}): {[e.get('n') or e.get('e') for e in m.get('effects', [])]}")
        print(f"  scenery ({len(m.get('scenery', []))}): {m.get('scenery', [])[:5]}")
