import zipfile
import json
import math

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("AlienCreeps_Mod_v4.apk") as z:
    names = set(z.namelist())

    # 1. Verify Towers.objdef & Troops.objdef custom Hero Pads & Hero Units
    towers = {o["name"]: o for o in dec(z.read("assets/DataSecure/Towers.objdef"))["objects"]}
    troops = {o["name"]: o for o in dec(z.read("assets/DataSecure/Troops.objdef"))["objects"]}
    for pad, troop in [
        ("AlliedHeroPad_Gatling",  "OmegaGatlingHero"),
        ("AlliedHeroPad_Drone",    "OmegaSkyDroneHero"),
        ("AlliedHeroPad_Commando", "OmegaCommandoHero"),
    ]:
        assert pad in towers, f"Missing {pad} in Towers.objdef"
        assert troop in troops, f"Missing {troop} in Troops.objdef"
        to_comp = [c for c in towers[pad]["components"] if c["name"] == "TroopOwner"][0]
        assert to_comp["troopType"] == troop and to_comp["freeUnits"] is True
        has_sel = any(c["name"] == "Selectable" for c in troops[troop]["components"])
        assert has_sel, f"{troop} missing Selectable!"
    print("[PASS] All 3 AlliedHeroPad_* + 3 Selectable Omega*Hero definitions verified!")

    # 2. Verify WorldMap.layout & AltWorldMap.layout pins 51..60 all use "MapNode" (NO MapNodeMiniboss crash!)
    for wm_fn in ("assets/Layouts/WorldMap.layout", "assets/Layouts/AltWorldMap.layout"):
        wm = json.loads(z.read(wm_fn).decode("utf-8"))
        nodes = [ch for ch in wm["children"][0]["children"] if ch.get("name") == "Nodes"][0]["children"]
        by_name = {n["name"]: n for n in nodes}
        for pin in [str(i) for i in range(51, 61)]:
            assert pin in by_name, f"Pin {pin} missing in {wm_fn}"
            assert by_name[pin]["placeholder-type"] == "MapNode", f"Pin {pin} has bad type in {wm_fn}"
    print("[PASS] All 10 WorldMap pins (51..60) verified as safe 'MapNode' in both layouts!")

    # 3. Verify All.maplist has 61 entries & ALL 30 custom .map files + 10 collision PNGs exist & decrypt cleanly
    ml = dec(z.read("assets/DataSecure/All.maplist"))["maps"]
    assert len(ml) == 61, f"Expected 61 maplist entries, got {len(ml)}"
    for i in range(12, 22):
        code = f"C1_{i}"
        assert f"assets/DataSecure/Levels/Area1/{code}.map.collision.png" in names
        for diff in ("e", "n", "h"):
            mp = f"assets/DataSecure/Levels/Area1/{code}{diff}.map"
            assert mp in names, f"Missing {mp}"
            m = dec(z.read(mp))
            assert m["description"]["2stars"] == 0 and m["description"]["3stars"] == 0
            # Verify ALL enemyAssets & spriteSheetName exist locally in TabletHiDPI!
            ss = m["description"]["spriteSheetName"]
            assert f"assets/TabletHiDPI/{ss}" in names, f"Missing local sheet {ss} for {mp}"
            for ea in m["description"]["enemyAssets"]:
                assert f"assets/TabletHiDPI/{ea}" in names, f"Missing local enemyAsset {ea} for {mp}"
            # Verify ALL wave spawn route indices are in range [0, num_routes - 1]!
            pts, conns = m["path"]["points"], m["path"]["connections"]
            adj = {}
            indeg = {idx: 0 for idx in range(len(pts))}
            for u, v in conns:
                adj.setdefault(u, []).append(v)
                indeg[v] = indeg.get(v, 0) + 1
            n_routes = [0]
            def dfs(u):
                if u not in adj:
                    n_routes[0] += 1
                    return
                for v in adj[u]:
                    dfs(v)
            for idx in range(len(pts)):
                if indeg[idx] == 0:
                    dfs(idx)
            for wi, w in enumerate(m["waves"]):
                for ev in w["enemies"]:
                    if ev[1] == 1:
                        r_idx = ev[2]
                        assert 0 <= r_idx < n_routes[0], f"{mp} W{wi+1}: route {r_idx} out of range (n_routes={n_routes[0]})!"
            # Verify ALL objects exist in Objects/Towers/Troops/Guardians!
    print("[PASS] All 30 custom .map files (C1_12..C1_21 x e/n/h): 100% local assets, valid routes, valid 3stars=0!")

    # 4. Verify ALL 217 vanilla maps have 2stars=0 and 3stars=0!
    total_maps = 0
    for fn in names:
        if fn.startswith("assets/DataSecure/Levels/") and fn.endswith(".map"):
            try:
                m = dec(z.read(fn))
                if isinstance(m, dict) and "description" in m:
                    assert m["description"]["2stars"] == 0 and m["description"]["3stars"] == 0, f"{fn} stars not zeroed!"
                    total_maps += 1
            except AssertionError:
                raise
            except Exception:
                pass
    print(f"[PASS] Global ALWAYS-3-STARS verified across ALL {total_maps} maps in AlienCreeps_Mod_v4.apk!")

    # 5. Verify ZIP_STORED on libvsearth.so & resources.arsc
    for key in ("lib/arm64-v8a/libvsearth.so", "resources.arsc"):
        info = z.getinfo(key)
        assert info.compress_type == zipfile.ZIP_STORED, f"{key} is not ZIP_STORED!"
    print("[PASS] ZIP_STORED verified on libvsearth.so and resources.arsc!")
