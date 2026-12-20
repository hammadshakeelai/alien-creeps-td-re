import zipfile
import json
import io
from PIL import Image

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    for mp in ("assets/DataSecure/Levels/Area1/C1_2e.map", "assets/DataSecure/Levels/Area1/C1_3e.map"):
        m = dec(z.read(mp))
        pts = m["path"]["points"]
        conns = m["path"]["connections"]
        adj, indeg, outdeg = {}, {i: 0 for i in range(len(pts))}, {i: 0 for i in range(len(pts))}
        for u, v in conns:
            adj.setdefault(u, []).append(v)
            indeg[v] = indeg.get(v, 0) + 1
            outdeg[u] = outdeg.get(u, 0) + 1
        starts = [i for i in range(len(pts)) if indeg[i] == 0]
        exits = [i for i in range(len(pts)) if outdeg[i] == 0]
        routes = []
        def dfs(u, path):
            if u not in adj:
                routes.append(path)
                return
            for v in adj[u]:
                dfs(v, path + [v])
        for s in starts:
            dfs(s, [s])
        print(f"=== {mp} (sheet={m['description']['spriteSheetName']}) ===")
        print(f"  pts={len(pts)}, routes={len(routes)}, starts={[(i, pts[i]['x'], pts[i]['y']) for i in starts]}, exits={[(i, pts[i]['x'], pts[i]['y']) for i in exits]}")
        plots = [(o['t'], o['x'], o['y']) for o in m['objects'] if 'TowerPlot' in o['t'] or 'SuperTower' in o['t'] or 'Guardian' in o['t']]
        print(f"  objects ({len(plots)}): {plots}")

    # Check C1_5.map.collision.png pixel values at known TowerPlots vs road points!
    c5 = dec(z.read("assets/DataSecure/Levels/Area1/C1_5e.map"))
    img = Image.open(io.BytesIO(z.read("assets/DataSecure/Levels/Area1/C1_5.map.collision.png"))).convert("RGB")
    print("\nC1_5 collision RGB at known TowerPlots (testing y-up vs y-down):")
    for o in c5["objects"][:6]:
        if "TowerPlot" in o["t"]:
            px = max(0, min(63, int(o["x"] / 16)))
            py_down = max(0, min(47, int(o["y"] / 16)))
            py_up = max(0, min(47, 47 - int(o["y"] / 16)))
            print(f"  Plot ({o['x']:3d},{o['y']:3d}) -> y_down={img.getpixel((px, py_down))}, y_up={img.getpixel((px, py_up))}")
    print("C1_5 collision RGB at road waypoints:")
    for p in c5["path"]["points"][5:11]:
        px = max(0, min(63, int(p["x"] / 16)))
        py_down = max(0, min(47, int(p["y"] / 16)))
        py_up = max(0, min(47, 47 - int(p["y"] / 16)))
        print(f"  Road ({p['x']:3d},{p['y']:3d}) -> y_down={img.getpixel((px, py_down))}, y_up={img.getpixel((px, py_up))}")
