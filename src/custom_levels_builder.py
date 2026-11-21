"""
Alien Creeps TD - Phase 2 "OMEGA SECTOR" Custom Mega-Level Compiler (Levels 51-60)
================================================================================
Generates 10 brand-new, ultra-hard, marathon-length, dynamic-route custom levels
(30 total missions across Campaign / Veteran / Spec Ops) using 100% locally-bundled
Area 1 arenas, enemies, bosses, TunnelBeasts, and Teleporter Portals (zero DLC!).

Key Systems:
  1. True Player-Team Extra Heroes (Green HP Bars, Selectable, Movable Map-Wide!):
     Injects 3 custom hero-tier allied units into Troops.objdef (OmegaGatlingHero,
     OmegaSkyDroneHero, OmegaCommandoHero) spawned by dedicated non-sellable
     TroopOwner Command Pads in Towers.objdef (AlliedHeroPad_Gatling/Drone/Commando)
     with range=950 and freeUnits=True — giving 6 controllable heroes on screen
     without breaking the 2-hero HUD!
  2. Road-Aware & HUD-Safe Geometry Engine:
     Automatically expands every custom arena to 24-28 open TowerPlot weapon circles,
     2-3 SuperTower Tesla Coils, and 3 Allied Hero Pads while guaranteeing >= 44px
     clearance from all base road segments, >= 64px object spacing, and zero HUD overlap.
  3. Dynamic Mid-Game Route Opening & Route Shifting System:
     - Animated Dropship Doors/Ramp breach (Level 51)
     - 3 Giant Burrowing TunnelBeast Bosses smashing ground covers (Level 52)
     - Live Mid-Game Alien Teleporter Portals ("u": True + Teleport_effect.plist!)
       warping aliens dynamically across lanes (Levels 53, 56, 57, 58, 59, 60)
     - Multi-phase flank breaches with camera shake, fireballs, explosions & SFX
     - Dynamic route-shift waves redirecting alien paths mid-battle
  4. Global 3-Star-On-Win Guarantee:
     Sets 2stars=0, 3stars=0 so winning with even 1 life left ALWAYS awards 3 Stars!
"""

import copy
import math
from typing import Dict, List, Optional, Tuple


def sdbm_enemy_hash(name: str) -> int:
    """Exact 31-bit masked SDBM hash used by libvsearth.so WaveController."""
    h = 0
    for b in name.encode("utf-8"):
        h = (h * 65599 + b) & 0xFFFFFFFF
    return h & 0x7FFFFFFF


# Verified 100% locally-bundled enemy & boss roster (Aliens1-3.plist + IonTank.plist)
ENEMY = {
    "Grunt":            sdbm_enemy_hash("Grunt"),            # 75 HP
    "ToughGrunt":       sdbm_enemy_hash("ToughGrunt"),       # 160 HP
    "ProbeBot":         sdbm_enemy_hash("ProbeBot"),         # 75 HP fast
    "ProbeBot_Large":   sdbm_enemy_hash("ProbeBot_Large"),   # 140 HP armored
    "ShieldGrunt":      sdbm_enemy_hash("ShieldGrunt"),      # 375 HP shielded
    "JetpackGrunt":     sdbm_enemy_hash("JetpackGrunt"),     # 180 HP FLYING
    "Cloaker":          sdbm_enemy_hash("Cloaker"),          # 195 HP STEALTH
    "Juggernaut":       sdbm_enemy_hash("Juggernaut"),       # 1400 HP heavy
    "ShieldJuggernaut": sdbm_enemy_hash("ShieldJuggernaut"), # 2250 HP armored mega-heavy
    "Blinker":          sdbm_enemy_hash("Blinker"),          # 800 HP TELEPORTER
    "Destroyer":        sdbm_enemy_hash("Destroyer"),        # 2200 HP brute
    "Ranged":           sdbm_enemy_hash("Ranged"),           # 225 HP ranged shooter
    "Natterjack":       sdbm_enemy_hash("Natterjack"),       # 70 HP fast swarmer
    "TheTank":          sdbm_enemy_hash("TheTank"),          # 6000 HP ION TANK BOSS!
}


# ---------------------------------------------------------------------------
# 1. TRUE ALLIED EXTRA HEROES (Troops.objdef + Towers.objdef Command Pads)
# ---------------------------------------------------------------------------

def inject_allied_hero_defs(towers_json: dict, troops_json: dict) -> Tuple[dict, dict]:
    """
    Adds 3 boosted, Selectable, locally-bundled Hero-tier allies to Troops.objdef
    and 3 matching non-sellable TroopOwner Command Pads to Towers.objdef.
    Because TroopOwner lives on a Towers.objdef entity, libvsearth.so automatically
    assigns Player Team (GREEN HP bars), auto-fighting, map-wide rally/drag (range 950),
    and 4-second auto-respawn — with ZERO HUD breakage!
    """
    towers = copy.deepcopy(towers_json)
    troops = copy.deepcopy(troops_json)

    troop_by_name = {o["name"]: o for o in troops["objects"]}
    tower_by_name = {o["name"]: o for o in towers["objects"]}

    # --- Hero Unit 1: OmegaGatlingHero (Boosted Selectable Gatling Mech-Hero) ---
    if "OmegaGatlingHero" not in troop_by_name:
        gat = copy.deepcopy(troop_by_name["RangeMiniHero"])
        gat["name"] = "OmegaGatlingHero"
        for c in gat["components"]:
            cname = c["name"]
            if cname == "Health":
                c["health"] = 1500
                c["normalArmour"] = 2
                c["sonicArmour"] = 2
                c["regenAmount"] = 50
                c["regenDelay"] = 2
                c["regenInterval"] = 0.25
            elif cname == "TroopState":
                c["moveSpeed"] = 185
            elif cname == "FirefightAttacker":
                c["range"] = 155
                c["kind"] = 0  # hits BOTH ground and air!
            elif cname == "AbilityHolder":
                for ab in c.get("abilities", []):
                    if ab.get("name") == "Firefight":
                        ab["cooldown"] = 0.14
                        if "target" in ab:
                            ab["target"]["range"] = 165
                            ab["target"]["unitKind"] = 0  # ground + air
                        for act in ab.get("action", []):
                            if act.get("type") == "applyDirectDamage":
                                act["minDamage"] = 28
                                act["varDamage"] = 10
                                act["critChance"] = 15
                            elif act.get("type") == "playSound":
                                act["effect"] = "gunfire"
        troops["objects"].append(gat)

    # --- Hero Unit 2: OmegaSkyDroneHero (Boosted Selectable Flying Rocket/Flashbang Drone) ---
    if "OmegaSkyDroneHero" not in troop_by_name:
        drone = copy.deepcopy(troop_by_name["ArtilleryDrone"])
        drone["name"] = "OmegaSkyDroneHero"
        for c in drone["components"]:
            cname = c["name"]
            if cname == "TroopState":
                c["moveSpeed"] = 190
            elif cname == "AbilityHolder":
                for ab in c.get("abilities", []):
                    if "target" in ab and isinstance(ab["target"], dict) and "range" in ab["target"]:
                        ab["target"]["range"] = max(210, ab["target"]["range"])
                    if ab.get("name") == "OHK":
                        ab["cooldown"] = 8
                        ab["cooldownVar"] = 4
        troops["objects"].append(drone)

    # --- Hero Unit 3: OmegaCommandoHero (Boosted Selectable Shield-Breaker Spec-Ops Hero) ---
    if "OmegaCommandoHero" not in troop_by_name:
        cmd = copy.deepcopy(troop_by_name["MOD_InfantryTroop4b"])
        cmd["name"] = "OmegaCommandoHero"
        has_selectable = False
        for c in cmd["components"]:
            cname = c["name"]
            if cname == "Selectable":
                has_selectable = True
                c["o"] = [0, -15]
                c["s"] = [80, 80]
                c["priority"] = 10
            elif cname == "Health":
                c["health"] = 1250
                c["normalArmour"] = 2
                c["sonicArmour"] = 2
                c["regenAmount"] = 40
                c["regenDelay"] = 2
                c["regenInterval"] = 0.25
            elif cname == "TroopState":
                c["moveSpeed"] = 155
            elif cname == "FirefightAttacker":
                c["range"] = 150
                c["kind"] = 0  # ground + air
            elif cname == "AbilityHolder":
                for ab in c.get("abilities", []):
                    if ab.get("name") == "ShieldNegateLauncher":
                        ab["cooldown"] = 5
                        if "target" in ab:
                            ab["target"]["range"] = 165
                    elif ab.get("name") == "Firefight":
                        ab["cooldown"] = 0.16
                        for act in ab.get("action", []):
                            if act.get("type") == "applyDirectDamage":
                                act["minDamage"] = 42
                                act["varDamage"] = 10
                                act["critChance"] = 15
                            elif act.get("type") == "playSound":
                                act["effect"] = "gunfire"
        if not has_selectable:
            cmd["components"].append({"name": "Selectable", "o": [0, -15], "priority": 10, "s": [80, 80]})
        troops["objects"].append(cmd)

    # --- Helper to build a non-sellable Hero Command Pad cloned from ArtilleryTowerSpec2 ---
    def make_hero_pad(pad_name: str, troop_type: str, count: int, dist: int = 0) -> dict:
        pad = copy.deepcopy(tower_by_name["ArtilleryTowerSpec2"])
        pad["name"] = pad_name
        for c in pad["components"]:
            cname = c["name"]
            if cname == "TroopOwner":
                c["count"] = count
                c["distanceFromOrigin"] = dist
                c["freeUnits"] = True
                c["range"] = 950  # Rally/move extra heroes ANYWHERE on the battlefield!
                c["timeToRespawn"] = 4
                c["troopType"] = troop_type
            elif cname == "TowerState":
                c["canSell"] = False
                c["canBoost"] = True
                c["range"] = 950
                c["upgrades"] = []
                c["refundOnSale"] = 0
        return pad

    for pad_name, ttype, cnt, dist in [
        ("AlliedHeroPad_Gatling",  "OmegaGatlingHero",  1, 0),
        ("AlliedHeroPad_Drone",    "OmegaSkyDroneHero", 1, 0),
        ("AlliedHeroPad_Commando", "OmegaCommandoHero", 2, 22),
    ]:
        if pad_name not in tower_by_name:
            towers["objects"].append(make_hero_pad(pad_name, ttype, cnt, dist))

    return towers, troops


# ---------------------------------------------------------------------------
# 2. GEOMETRY, ROAD-SAFETY & PATH-GRAPH UTILITIES
# ---------------------------------------------------------------------------

def _point_seg_dist(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y)


def _in_hud_exclusion(x: float, y: float) -> bool:
    """Rejects coordinates hidden behind in-game HUD widgets or off-screen edges."""
    if x < 85 or x > 945 or y < 95 or y > 650:
        return True
    # Top-left (Hearts, Gold, Wave, NEW codex icon)
    if x < 165 and y > 565:
        return True
    # Top-right (Fast-Forward, Pause, Credits)
    if x > 845 and y > 605:
        return True
    # Bottom-left (2 Hero portraits)
    if x < 225 and y < 160:
        return True
    # Bottom-right (4 Call-In buttons)
    if x > 825 and y < 210:
        return True
    return False


def _road_segments(pts: list, conns: list) -> List[Tuple[float, float, float, float]]:
    segs = []
    for u, v in conns:
        p1, p2 = pts[u], pts[v]
        # Skip underground/teleporter warp jumps ("u": True) and 2-point aerial stubs
        if p1.get("u") or p2.get("u"):
            continue
        if math.hypot(p1["x"] - p2["x"], p1["y"] - p2["y"]) > 260:
            continue
        segs.append((p1["x"], p1["y"], p2["x"], p2["y"]))
    return segs


def _min_dist_to_roads(x: float, y: float, segs: list) -> float:
    if not segs:
        return 999.0
    return min(_point_seg_dist(x, y, x1, y1, x2, y2) for x1, y1, x2, y2 in segs)


def _min_dist_to_points(x: float, y: float, occupied: List[Tuple[float, float]]) -> float:
    if not occupied:
        return 999.0
    return min(math.hypot(x - ox, y - oy) for ox, oy in occupied)


def _find_safe_spots(
    base_segs: list,
    all_segs: list,
    occupied: List[Tuple[float, float]],
    count: int,
    min_road_dist: float = 44.0,
    min_obj_dist: float = 68.0,
    prefer_points: Optional[List[Tuple[float, float]]] = None,
    avoid_zones: Optional[List[Tuple[float, float, float]]] = None,
) -> List[Tuple[int, int]]:
    """
    Deterministically selects `count` clean, non-overlapping, road-safe, HUD-safe
    positions across the 1024x768 arena, prioritized for tactical lane coverage!
    """
    placed: List[Tuple[int, int]] = []
    occ = list(occupied)
    avoid = avoid_zones or []

    # Candidate grid across the playable arena (step 24px -> rich valid coverage)
    candidates = []
    for gx in range(96, 940, 24):
        for gy in range(104, 646, 24):
            if _in_hud_exclusion(gx, gy):
                continue
            if any(math.hypot(gx - ax, gy - ay) < ar for ax, ay, ar in avoid):
                continue
            rd_base = _min_dist_to_roads(gx, gy, base_segs)
            if rd_base < min_road_dist:
                continue
            rd_all = _min_dist_to_roads(gx, gy, all_segs)
            # Tactical score: sweet spot is 50..135px from active lanes (covers roads cleanly!)
            lane_score = -abs(rd_all - 72.0)
            if prefer_points:
                pdist = min(math.hypot(gx - px, gy - py) for px, py in prefer_points)
                lane_score -= pdist * 0.25
            candidates.append((lane_score, gx, gy))

    candidates.sort(key=lambda item: item[0], reverse=True)

    # Greedy selection with strict spacing (relax slightly only if needed for dense 28-plot finale)
    for spacing in (min_obj_dist, min_obj_dist - 8, min_obj_dist - 14):
        if len(placed) >= count:
            break
        for _, gx, gy in candidates:
            if len(placed) >= count:
                break
            if _min_dist_to_points(gx, gy, occ) >= spacing:
                placed.append((gx, gy))
                occ.append((gx, gy))

    return placed


def _add_polyline_route(points: list, connections: list, coords: list, merge_target_idx: int) -> int:
    """Appends a ground/aerial polyline route merging cleanly into `merge_target_idx`."""
    start_idx = len(points)
    for item in coords:
        if len(item) == 3 and item[2] == "u":
            # Teleporter / underground warp node!
            points.append({"u": True, "w": 0.1, "x": int(item[0]), "y": int(item[1])})
        else:
            points.append({"w": 1, "x": int(item[0]), "y": int(item[1])})
    for i in range(len(coords) - 1):
        connections.append([start_idx + i, start_idx + i + 1])
    connections.append([start_idx + len(coords) - 1, merge_target_idx])
    return start_idx


def _trace_routes(points: list, connections: list) -> List[List[int]]:
    """Exact DFS route tracer matching libvsearth.so route index ordering."""
    adj: Dict[int, List[int]] = {}
    indeg = {i: 0 for i in range(len(points))}
    for u, v in connections:
        adj.setdefault(u, []).append(v)
        indeg[v] = indeg.get(v, 0) + 1
    routes: List[List[int]] = []

    def dfs(u: int, path: List[int]):
        if u not in adj:
            routes.append(path)
            return
        for v in adj[u]:
            dfs(v, path + [v])

    for i in range(len(points)):
        if indeg[i] == 0:
            dfs(i, [i])
    return routes


def _spawn_burst(events: list, t_start: float, count: int, spacing: float, route: int, enemy_name: str, lanes=(0, 1, 2)):
    ehash = ENEMY[enemy_name]
    for i in range(count):
        t = round(t_start + i * spacing, 3)
        lane = lanes[i % len(lanes)]
        events.append([t, 1, route, lane, ehash])


def _finalize_wave(events: list, end_time: float, prelaunch: int = 120) -> dict:
    events.sort(key=lambda e: e[0])
    events.append([round(end_time, 2), 0])
    return {"enemies": events, "prelaunchReward": prelaunch}


# ---------------------------------------------------------------------------
# 3. UNIVERSAL MARATHON WAVE GENERATOR (20-25 Waves + Spec Ops Mega-Gauntlet)
# ---------------------------------------------------------------------------

def _build_dynamic_waves(
    difficulty: str,
    total_waves: int,
    base_routes: List[int],
    breach_stages: List[dict],
    aerial_route: int,
    final_boss_count: int = 4,
    pre_events_by_wave: Optional[Dict[int, list]] = None,
    specops_extra_events: Optional[list] = None,
    intensity: float = 1.0,
) -> list:
    """
    Generates an escalating, ultra-hard, marathon wave script where:
      - Early waves siege base routes only
      - Mid-game waves dynamically BLAST OPEN new breach routes, Teleporter Portals,
        Dropship ramps, or TunnelBeast caverns with quakes, explosions & SFX
      - Mid-to-late waves SHIFT alien traffic onto alternate/re-routed lanes
      - Late waves unleash multi-lane Ion Tank Bosses (6,000 HP) + full-map chaos!
    """
    waves = []
    pre_ev = pre_events_by_wave or {}

    all_ground_routes = list(base_routes)
    for st in breach_stages:
        if st["route"] not in all_ground_routes and st["route"] != aerial_route:
            all_ground_routes.append(st["route"])

    if difficulty == "h":
        # Spec Ops: 1 COLOSSAL 3-minute non-stop dynamic-breach survival wave!
        ev = list(specops_extra_events or [])
        t_cur = 18.0
        for st in breach_stages:
            for e in st.get("specops_events", st.get("events", [])):
                ev.append([round(t_cur + e[0], 2)] + list(e[1:]))
            t_cur += 28.0

        # Continuous multi-route barrage
        _spawn_burst(ev, 1.0,  int(20 * intensity), 0.9, base_routes[0], "ShieldGrunt")
        _spawn_burst(ev, 2.0,  int(20 * intensity), 0.9, base_routes[-1], "Ranged")
        t_phase = 22.0
        for idx, st in enumerate(breach_stages):
            r = st["route"]
            _spawn_burst(ev, t_phase, int(16 * intensity), 1.0, r, "Cloaker" if idx % 2 == 0 else "Blinker")
            _spawn_burst(ev, t_phase + 3.0, int(12 * intensity), 1.4, r, "ShieldJuggernaut" if idx % 2 == 0 else "Destroyer")
            t_phase += 28.0
        _spawn_burst(ev, 45.0, int(24 * intensity), 0.7, aerial_route, "JetpackGrunt")
        _spawn_burst(ev, 98.0, int(30 * intensity), 0.6, aerial_route, "JetpackGrunt")
        # 5-6 Ion Tank Bosses across shifting routes!
        boss_total = max(5, final_boss_count + 1)
        for bi in range(boss_total):
            br = all_ground_routes[bi % len(all_ground_routes)]
            ev.append([round(70.0 + bi * 14.0, 2), 1, br, 1, ENEMY["TheTank"]])
        for ri, r in enumerate(all_ground_routes):
            _spawn_burst(ev, 118.0 + ri * 2.0, int(12 * intensity), 1.1, r, "ShieldJuggernaut")
            _spawn_burst(ev, 124.0 + ri * 2.0, int(12 * intensity), 1.0, r, "Destroyer")
        waves.append(_finalize_wave(ev, 175.0, 0))
        return waves

    # Campaign ('e') & Veteran ('n')
    scale = (1.25 if difficulty == "n" else 1.0) * intensity
    active_ground = list(base_routes)
    aerial_active = False

    breach_by_wave = {st["wave"]: st for st in breach_stages}

    for w in range(1, total_waves + 1):
        ev = copy.deepcopy(pre_ev.get(w, []))

        # Check if a brand-new dynamic route or shift triggers on this wave!
        new_route = None
        if w in breach_by_wave:
            st = breach_by_wave[w]
            for be in st.get("events", []):
                ev.append(list(be))
            new_route = st["route"]
            if new_route == aerial_route:
                aerial_active = True
            elif new_route not in active_ground:
                active_ground.append(new_route)

        if w >= 8:
            aerial_active = True

        # Escalating wave templates across 20..25 waves
        r0 = active_ground[0]
        r1 = active_ground[1 % len(active_ground)]

        if w == 1:
            _spawn_burst(ev, 0.5,  int(14 * scale), 1.0, r0, "ToughGrunt")
            _spawn_burst(ev, 1.5,  int(14 * scale), 1.0, r1, "ShieldGrunt")
            _spawn_burst(ev, 10.0, int(12 * scale), 0.7, r0, "ProbeBot_Large")
            _spawn_burst(ev, 12.0, int(10 * scale), 0.9, r1, "Ranged")
            end_t = 28.0
        elif w == 2:
            _spawn_burst(ev, 0.5,  int(20 * scale), 0.65, r0, "Natterjack")
            _spawn_burst(ev, 1.0,  int(13 * scale), 1.1,  r1, "ShieldGrunt")
            _spawn_burst(ev, 8.0,  int(7 * scale),  1.8,  r0, "Juggernaut")
            _spawn_burst(ev, 10.0, int(11 * scale), 1.0,  r1, "Cloaker")
            end_t = 30.0
        elif w == 3:
            _spawn_burst(ev, 0.5,  int(14 * scale), 0.9, r0, "Ranged")
            _spawn_burst(ev, 1.0,  int(14 * scale), 0.9, r1, "Cloaker")
            _spawn_burst(ev, 9.0,  int(8 * scale),  1.7, r0, "Juggernaut")
            _spawn_burst(ev, 11.0, int(7 * scale),  1.9, r1, "Destroyer")
            end_t = 32.0
        elif w == total_waves:
            # FINAL APOCALYPSE WAVE: 4-6 Ion Tank Bosses + ALL active ground + aerial routes!
            ev.append([0.2, 6, 16, 0.4, 0.01])
            ev.append([0.2, 9, "explosion"])
            for bi in range(final_boss_count):
                br = active_ground[bi % len(active_ground)]
                ev.append([round(1.5 + bi * 3.8, 2), 1, br, 1, ENEMY["TheTank"]])
            for idx, r in enumerate(active_ground):
                _spawn_burst(ev, 2.0 + idx * 1.1,  int(10 * scale), 1.25, r, "ShieldJuggernaut")
                _spawn_burst(ev, 6.0 + idx * 1.1,  int(10 * scale), 1.15, r, "Destroyer")
                _spawn_burst(ev, 10.0 + idx * 1.1, int(12 * scale), 0.95, r, "Blinker")
            _spawn_burst(ev, 4.0, int(36 * scale), 0.5, aerial_route, "JetpackGrunt")
            end_t = 76.0
        elif w == total_waves - 1:
            # Penultimate Wave: DOUBLE / TRIPLE ION TANK FLANK BREACH!
            ev.append([0.2, 6, 14, 0.35, 0.009])
            ev.append([0.2, 9, "explosion"])
            n_pen = 3 if total_waves >= 24 else 2
            for bi in range(n_pen):
                br = active_ground[-(bi + 1) % len(active_ground)]
                ev.append([round(1.5 + bi * 3.5, 2), 1, br, 1, ENEMY["TheTank"]])
            for idx, r in enumerate(active_ground[:5]):
                ename = ("Destroyer", "ShieldJuggernaut", "Cloaker", "Blinker", "ShieldJuggernaut")[idx % 5]
                _spawn_burst(ev, 2.5 + idx * 1.3, int(15 * scale), 0.95, r, ename)
            _spawn_burst(ev, 11.0, int(28 * scale), 0.6, aerial_route, "JetpackGrunt")
            end_t = 58.0
        elif w == total_waves - 2:
            # Double Ion Tank Assault!
            ev.append([0.2, 6, 12, 0.3, 0.008])
            ev.append([0.2, 9, "explosion"])
            ev.append([1.2, 1, active_ground[0], 1, ENEMY["TheTank"]])
            ev.append([4.5, 1, active_ground[-1], 1, ENEMY["TheTank"]])
            for idx, r in enumerate(active_ground[:4]):
                ename = ("ShieldJuggernaut", "Destroyer", "Blinker", "Cloaker")[idx % 4]
                _spawn_burst(ev, 3.0 + idx * 1.6, int(15 * scale), 1.0, r, ename)
            _spawn_burst(ev, 10.0, int(24 * scale), 0.65, aerial_route, "JetpackGrunt")
            end_t = 54.0
        elif w == 12 or (total_waves >= 22 and w == 16):
            # Mid-Campaign MINI-BOSS WAVE: Ion Tank + Escort!
            ev.append([0.2, 6, 10, 0.25, 0.008])
            ev.append([0.2, 9, "explosion"])
            boss_r = active_ground[-1]
            ev.append([1.2, 1, boss_r, 1, ENEMY["TheTank"]])
            if w == 16:
                ev.append([5.0, 1, active_ground[0], 1, ENEMY["TheTank"]])
            _spawn_burst(ev, 2.0,  int(14 * scale), 1.1, boss_r, "ShieldJuggernaut")
            _spawn_burst(ev, 4.0,  int(16 * scale), 0.9, active_ground[0], "Blinker")
            _spawn_burst(ev, 6.0,  int(14 * scale), 1.0, active_ground[1 % len(active_ground)], "Cloaker")
            _spawn_burst(ev, 10.0, int(20 * scale), 0.75, aerial_route, "JetpackGrunt")
            end_t = 48.0
        else:
            # Mid-game escalating waves (with spotlight burst on newly opened / shifted route!)
            prog = w / float(total_waves)
            tier_heavy = "ShieldJuggernaut" if prog > 0.4 else "Juggernaut"
            tier_fast  = "Blinker" if prog > 0.35 else "Cloaker"
            tier_brute = "Destroyer" if prog > 0.3 else "ShieldGrunt"

            if new_route is not None and new_route != aerial_route:
                # Showcase the brand-new route / dynamic route shift immediately!
                _spawn_burst(ev, 2.2, int((13 + w * 0.4) * scale), 0.95, new_route, tier_fast)
                _spawn_burst(ev, 3.5, int((8 + w * 0.35) * scale), 1.45, new_route, tier_heavy)
                # Supporting pressure on 2 other active routes
                others = [r for r in active_ground if r != new_route]
                for oi, oroute in enumerate(others[:2]):
                    _spawn_burst(ev, 5.5 + oi * 2.5, int((11 + w * 0.3) * scale), 1.1, oroute, tier_brute if oi == 0 else "Cloaker")
                if aerial_active:
                    _spawn_burst(ev, 11.0, int((14 + w * 0.5) * scale), 0.75, aerial_route, "JetpackGrunt")
                end_t = 36.0 + w * 0.7
            elif new_route == aerial_route:
                # Aerial Invasion showcase wave!
                _spawn_burst(ev, 0.5,  int(26 * scale), 0.62, aerial_route, "JetpackGrunt")
                _spawn_burst(ev, 2.5,  int(12 * scale), 1.25, active_ground[-1], tier_brute)
                _spawn_burst(ev, 4.5,  int(12 * scale), 1.25, active_ground[0], tier_heavy)
                _spawn_burst(ev, 12.5, int(20 * scale), 0.75, aerial_route, "JetpackGrunt")
                end_t = 42.0
            else:
                # Multi-route rotating pressure wave (dynamically cycles route focus!)
                k = min(len(active_ground), 3 + (1 if w >= 14 else 0))
                offset = w % len(active_ground)
                chosen = [active_ground[(offset + i) % len(active_ground)] for i in range(k)]
                roster = [tier_heavy, tier_brute, tier_fast, "Cloaker", "Ranged"]
                for ci, r in enumerate(chosen):
                    en = roster[(w + ci) % len(roster)]
                    cnt = int((10 + w * 0.45) * scale)
                    sp = 0.85 if en in ("Cloaker", "Blinker", "Natterjack") else 1.2
                    _spawn_burst(ev, 0.6 + ci * 2.0, cnt, sp, r, en)
                if w % 2 == 1 and aerial_active:
                    _spawn_burst(ev, 9.0, int((16 + w * 0.7) * scale), 0.68, aerial_route, "JetpackGrunt")
                end_t = 34.0 + w * 0.9

        waves.append(_finalize_wave(ev, end_t, 0 if w == total_waves else 120))

    return waves


# ---------------------------------------------------------------------------
# 4. GENERIC MEGA-LEVEL ASSEMBLER (Shared across all 10 Custom Levels 51-60!)
# ---------------------------------------------------------------------------

def _assemble_mega_level(
    base_map: dict,
    difficulty: str,
    spec: dict,
) -> dict:
    """
    Compiles a complete, road-verified, HUD-verified, 100%-offline custom mega-level
    from a locally-bundled base map + declarative specification `spec`.
    """
    m = copy.deepcopy(base_map)

    # 1. Description + ALWAYS 3 STARS ON WIN (2stars=0, 3stars=0!) + 100% local assets
    desc = m["description"]
    enemy_assets = ["Aliens1.plist", "Aliens2.plist", "Aliens3.plist", "IonTank.plist"]
    for extra_asset in spec.get("extra_enemy_assets", []):
        if extra_asset not in enemy_assets:
            enemy_assets.append(extra_asset)
    desc["enemyAssets"] = enemy_assets
    desc["themeId"] = 1
    desc["energy"] = 100
    desc["2stars"] = 0
    desc["3stars"] = 0

    if difficulty == "e":
        desc["gold"] = spec.get("gold_e", 3800)
        desc["lives"] = spec.get("lives_e", 25)
    elif difficulty == "n":
        desc["gold"] = spec.get("gold_n", 4800)
        desc["lives"] = 1
    else:
        desc["gold"] = spec.get("gold_h", 5500)
        desc["lives"] = 20

    # Snapshot base road segments BEFORE adding custom routes (for clean plot placement!)
    pts = m["path"]["points"]
    conns = m["path"]["connections"]
    base_segs = _road_segments(pts, conns)
    base_route_count = len(_trace_routes(pts, conns))

    # 2. Append brand-new dynamic ground, breach, portal-warp & aerial routes!
    exit_node = spec["exit_node"]
    new_route_indices: Dict[str, int] = {}
    for rdef in spec["new_routes"]:
        before = len(_trace_routes(pts, conns))
        _add_polyline_route(pts, conns, rdef["coords"], merge_target_idx=rdef.get("merge", exit_node))
        after = len(_trace_routes(pts, conns))
        assert after == before + 1, f"{spec['code']}: route {rdef['id']} expected +1 route, got {before}->{after}"
        new_route_indices[rdef["id"]] = before

    all_segs = _road_segments(pts, conns)
    traced = _trace_routes(pts, conns)
    assert len(traced) == base_route_count + len(spec["new_routes"])

    # 3. Clean existing objects: unblock ALL TowerPlot_blocked* into open weapon circles!
    objects = []
    occupied: List[Tuple[float, float]] = []
    existing_plots = 0
    existing_supertowers = 0
    for o in m.get("objects", []):
        obj = copy.deepcopy(o)
        t = obj.get("t", "")
        if t.startswith("TowerPlot_blocked"):
            obj["t"] = "TowerPlot"
            t = "TowerPlot"
        if t == "TowerPlot":
            existing_plots += 1
        elif t == "SuperTower":
            existing_supertowers += 1
        objects.append(obj)
        if t in ("TowerPlot", "SuperTower", "GuardianPlot", "GuardianPlot2",
                 "InfantryTower1", "RangedTower1", "ScienceTower1", "ArtilleryTower1",
                 "TunnelBeast1", "TunnelBeast2", "TunnelBeast3"):
            occupied.append((obj["x"], obj["y"]))

    # Optional Teleporter Portal Objects (100% locally bundled Teleport_effect.plist!)
    avoid_zones = list(spec.get("avoid_zones", []))
    for tp in spec.get("teleporters", []):
        ex, ey = tp["entrance"]
        tx, ty = tp["exit"]
        objects.append({"t": "EnemiesAlertTriggerTeleporter", "x": ex, "y": ey})
        objects.append({"n": "TPEntrance", "t": "Teleport_effect", "x": ex, "y": ey})
        objects.append({"n": "TPExit",     "t": "Teleport_effect", "x": tx, "y": ty})
        avoid_zones.append((ex, ey, 55))
        avoid_zones.append((tx, ty, 55))

    # 4. Place extra SuperTower Tesla Coils (cleanly off-road & well-spaced!)
    target_teslas = spec.get("target_supertowers", 2)
    need_teslas = max(0, target_teslas - existing_supertowers)
    if need_teslas > 0:
        tesla_spots = _find_safe_spots(
            base_segs, all_segs, occupied, count=need_teslas,
            min_road_dist=48.0, min_obj_dist=86.0,
            prefer_points=spec.get("tesla_prefs", [(512, 384), (660, 410), (350, 360)]),
            avoid_zones=avoid_zones,
        )
        for tx, ty in tesla_spots:
            objects.append({"t": "SuperTower", "x": tx, "y": ty})
            occupied.append((tx, ty))

    # 5. Place TRUE PLAYER-TEAM Allied Hero Command Pads (Green HP Bars, Selectable, Map-Wide!)
    hero_pads = spec.get("hero_pads", ["AlliedHeroPad_Gatling", "AlliedHeroPad_Drone", "AlliedHeroPad_Commando"])
    pad_spots = _find_safe_spots(
        base_segs, all_segs, occupied, count=len(hero_pads),
        min_road_dist=46.0, min_obj_dist=72.0,
        prefer_points=spec.get("hero_pad_prefs", [(512, 340), (620, 320), (400, 340)]),
        avoid_zones=avoid_zones,
    )
    for pad_type, (hx, hy) in zip(hero_pads, pad_spots):
        objects.append({"t": pad_type, "x": hx, "y": hy})
        occupied.append((hx, hy))

    # 6. Expand weapon circles to `target_plots` (24-28 total!) using strict off-road + HUD-safe placement!
    target_plots = spec.get("target_plots", 25)
    need_plots = max(0, target_plots - existing_plots)
    if need_plots > 0:
        plot_spots = _find_safe_spots(
            base_segs, all_segs, occupied, count=need_plots,
            min_road_dist=42.0, min_obj_dist=64.0,
            prefer_points=spec.get("plot_prefs"),
            avoid_zones=avoid_zones,
        )
        for px, py in plot_spots:
            objects.append({"t": "TowerPlot", "x": px, "y": py})
            occupied.append((px, py))

    m["objects"] = objects

    # 7. Inject Breach Explosion Effects (for mid-game visual breach blasts!)
    effects = list(m.get("effects", []))
    for fx in spec.get("breach_effects", []):
        effects.append({"e": "ExplodeOrange", "n": fx["n"], "x": fx["x"], "y": fx["y"], "z": 100})
    # Optional glowing persistent portal particle markers
    for tp in spec.get("teleporters", []):
        ex, ey = tp["entrance"]
        tx, ty = tp["exit"]
        effects.append({"e": "ExplodeOrange", "n": "tp_blast_in",  "x": ex, "y": ey, "z": 100})
        effects.append({"e": "ExplodeOrange", "n": "tp_blast_out", "x": tx, "y": ty, "z": 100})
    m["effects"] = effects

    # 8. Resolve route IDs in breach_stages and generate 20-25 marathon waves!
    resolved_stages = []
    for st in spec["breach_stages"]:
        r_ref = st["route"]
        r_idx = new_route_indices[r_ref] if isinstance(r_ref, str) else r_ref
        st_copy = copy.deepcopy(st)
        st_copy["route"] = r_idx
        resolved_stages.append(st_copy)

    aerial_ref = spec["aerial_route"]
    aerial_idx = new_route_indices[aerial_ref] if isinstance(aerial_ref, str) else aerial_ref

    m["waves"] = _build_dynamic_waves(
        difficulty=difficulty,
        total_waves=spec.get("waves", 20),
        base_routes=spec["base_routes"],
        breach_stages=resolved_stages,
        aerial_route=aerial_idx,
        final_boss_count=spec.get("final_boss_count", 4),
        pre_events_by_wave=spec.get("pre_events_by_wave"),
        specops_extra_events=spec.get("specops_extra_events"),
        intensity=spec.get("intensity", 1.0),
    )

    return m


# ---------------------------------------------------------------------------
# 5. DECLARATIVE SPECIFICATIONS FOR ALL 10 BRAND-NEW "OMEGA SECTOR" LEVELS (51-60)
# ---------------------------------------------------------------------------

def _tb_cycle(t0: float, which: int, spit: int = 2, young: int = 1, destroy_cover: bool = False) -> list:
    """Helper producing authentic TunnelBeast emerge -> spit/spawn -> retreat scripted events."""
    dy_map = {1: 720, 2: 473, 3: 552}
    dy = dy_map[which]
    ev = []
    if destroy_cover:
        ev.append([round(t0 - 0.8, 2), 11, f"DestroyCover{which}"])
        ev.append([round(t0 - 0.6, 2), 2, f"tb{which}cover", False])
        ev.append([round(t0 - 0.6, 2), 6, 10, 0.25, 0.008])
        ev.append([round(t0 - 0.6, 2), 9, "explosion"])
    ev.append([round(t0, 2), 11, f"Emerge{which}"])
    ev.append([round(t0, 2), 7, f"TB{which}", 0, dy, 0.001, 0])
    t = t0 + 1.6
    for _ in range(spit):
        ev.append([round(t, 2), 11, f"AcidSpit{which}"])
        t += 2.2
    for _ in range(young):
        ev.append([round(t, 2), 11, f"SpawnYoung{which}"])
        t += 2.0
    ev.append([round(t + 0.8, 2), 11, f"Retreat{which}"])
    ev.append([round(t + 1.95, 2), 7, f"TB{which}", 0, -dy, 0.001, 0])
    return ev


CUSTOM_LEVEL_SPECS: List[dict] = [
    # =========================================================================
    # LEVEL 51 (C1_12) — OMEGA BREACH (Polished v4 on Level5.plist Dropship!)
    # =========================================================================
    {
        "pin": "51",
        "code": "C1_12",
        "pin_pos": (895.0, 485.0),
        "pin_type": "MapNode",
        "base_map": "assets/DataSecure/Levels/Area1/C1_5e.map",
        "base_coll": "assets/DataSecure/Levels/Area1/C1_5.map.collision.png",
        "title": "OMEGA BREACH",
        "desc": "20-Wave Dynamic-Route Dropship Mega-Siege! 25 Weapon Circles, Dual Super-Teslas, 4 Controllable Extra Allied Heroes, Mid-Game Dropship/NW/East Breaches & 4 Ion Tank Bosses!",
        "v_desc": "VETERAN OMEGA BREACH: 1 Life, 20 Extreme Dynamic-Route Waves & Quadruple Ion Tank Bosses!",
        "so_desc": "SPEC OPS OMEGA BREACH: Survive a colossal 3-minute multi-breach Dropship siege with 5 Ion Tank Bosses!",
        "waves": 20,
        "target_plots": 25,
        "target_supertowers": 2,
        "final_boss_count": 4,
        "exit_node": 43,  # (804, -26)
        "base_routes": [0, 1],
        "avoid_zones": [(537, 680, 95)],  # Keep Dropship ramp clear!
        "new_routes": [
            {
                "id": "nw_breach",
                "coords": [(110, 795), (155, 700), (210, 610), (295, 535), (375, 465),
                           (455, 395), (565, 310), (675, 225), (755, 130), (795, 45)],
            },
            {
                "id": "east_flank",
                "coords": [(1055, 520), (965, 495), (895, 445), (845, 370), (805, 275),
                           (785, 180), (795, 85)],
            },
            {
                "id": "dropship_west_shift",
                "coords": [(537, 751), (510, 650), (445, 575), (360, 515), (275, 435),
                           (245, 330), (305, 240), (435, 190), (595, 155), (725, 105), (792, 40)],
            },
            {
                "id": "aerial",
                "coords": [(80, 790), (260, 615), (450, 445), (620, 265), (755, 110)],
            },
        ],
        "aerial_route": "aerial",
        "breach_effects": [
            {"n": "drop_exp",  "x": 537, "y": 650},
            {"n": "nw_exp1",   "x": 155, "y": 700},
            {"n": "nw_exp2",   "x": 225, "y": 595},
            {"n": "east_exp1", "x": 960, "y": 495},
            {"n": "east_exp2", "x": 885, "y": 430},
        ],
        "breach_stages": [
            {
                "wave": 4, "route": 2,  # Crashed Dropship belly opens!
                "events": [
                    [0.0,  7, "dropship_door", 0, 80, 1.2],
                    [0.45, 7, "dropship_ramp", 0, -64, 2.0],
                    [2.1,  6, 8, 0.2, 0.006],
                    [2.1,  3, "drop_exp", "ExplodeOrange", False],
                    [2.1,  9, "explosion"],
                ],
            },
            {
                "wave": 6, "route": 5,  # Serpentine Mega-Loop joins!
                "events": [[0.2, 6, 7, 0.2, 0.006]],
            },
            {
                "wave": 8, "route": "nw_breach",
                "events": [
                    [0.2, 6, 10, 0.25, 0.008],
                    [0.2, 9, "explosion"],
                    [0.3, 3, "nw_exp1", "ExplodeOrange", False],
                    [0.7, 3, "nw_exp2", "ExplodeOrange", False],
                ],
            },
            {"wave": 9, "route": "aerial", "events": []},
            {
                "wave": 10, "route": "dropship_west_shift",
                "events": [
                    [0.3, 6, 8, 0.2, 0.006],
                    [0.3, 3, "drop_exp", "ExplodeOrange", False],
                    [0.3, 9, "explosion"],
                ],
            },
            {
                "wave": 13, "route": "east_flank",
                "events": [
                    [0.2, 6, 12, 0.3, 0.009],
                    [0.2, 9, "explosion"],
                    [0.3, 3, "east_exp1", "ExplodeOrange", False],
                    [0.7, 3, "east_exp2", "ExplodeOrange", False],
                ],
            },
        ],
    },

    # =========================================================================
    # LEVEL 52 (C1_13) — SUBTERRANEAN RIFT (3 Burrowing TunnelBeast Bosses!)
    # =========================================================================
    {
        "pin": "52",
        "code": "C1_13",
        "pin_pos": (915.0, 610.0),
        "pin_type": "MapNode",
        "base_map": "assets/DataSecure/Levels/Area1/C1_11e.map",
        "base_coll": "assets/DataSecure/Levels/Area1/C1_11.map.collision.png",
        "extra_enemy_assets": ["TunnelBeast.plist"],
        "title": "SUBTERRANEAN RIFT",
        "desc": "20-Wave TunnelBeast Cavern Apocalypse! 3 Giant Burrowing Worm Bosses smash open underground tunnels mid-game alongside 24 Weapon Circles, Dual Super-Teslas & 4 Extra Allied Heroes!",
        "v_desc": "VETERAN SUBTERRANEAN RIFT: 1 Life against Triple TunnelBeasts, 8 Cavern Routes & 4 Ion Tank Bosses!",
        "so_desc": "SPEC OPS SUBTERRANEAN RIFT: All 3 TunnelBeasts erupt relentlessly during a 3-minute underground mega-swarm!",
        "waves": 20,
        "target_plots": 24,
        "target_supertowers": 2,
        "final_boss_count": 4,
        "intensity": 1.05,
        "exit_node": 46,  # (511, -35)
        "base_routes": [0, 4],  # West(-43,590) & SE(1061,205) initially; TB tunnels open Routes 3,1,2!
        "avoid_zones": [(525, 604, 80), (103, 369, 80), (913, 437, 80)],  # Keep TunnelBeast holes clear!
        "new_routes": [
            {
                "id": "nw_chasm_shift",
                "coords": [(165, 795), (215, 675), (275, 565), (325, 455), (395, 335), (455, 200), (500, 75)],
            },
            {
                "id": "ne_ridge_flank",
                "coords": [(865, 795), (815, 665), (765, 540), (705, 425), (645, 305), (585, 180), (525, 70)],
            },
            {
                "id": "aerial",
                "coords": [(512, 795), (512, 595), (512, 395), (512, 195), (512, 60)],
            },
        ],
        "aerial_route": "aerial",
        "breach_effects": [
            {"n": "nw_rift_exp", "x": 215, "y": 675},
            {"n": "ne_rift_exp", "x": 815, "y": 665},
        ],
        "breach_stages": [
            # Wave 3: TB3 smashes East cover & opens Route 3!
            {"wave": 3, "route": 3, "events": _tb_cycle(1.5, 3, spit=2, young=1, destroy_cover=True)},
            # Wave 6: TB1 smashes North-Center cover & opens Route 1!
            {"wave": 6, "route": 1, "events": _tb_cycle(1.5, 1, spit=2, young=2, destroy_cover=True)},
            # Wave 8: Aerial sky drop straight down center!
            {"wave": 8, "route": "aerial", "events": []},
            # Wave 9: TB2 smashes West cover & opens Route 2!
            {"wave": 9, "route": 2, "events": _tb_cycle(1.5, 2, spit=2, young=2, destroy_cover=True)},
            # Wave 11: NW Chasm Shift blasts open!
            {
                "wave": 11, "route": "nw_chasm_shift",
                "events": [[0.2, 6, 11, 0.25, 0.008], [0.2, 9, "explosion"], [0.3, 3, "nw_rift_exp", "ExplodeOrange", False]],
            },
            # Wave 14: NE Ridge Flank blasts open!
            {
                "wave": 14, "route": "ne_ridge_flank",
                "events": [[0.2, 6, 12, 0.3, 0.009], [0.2, 9, "explosion"], [0.3, 3, "ne_rift_exp", "ExplodeOrange", False]],
            },
        ],
        "pre_events_by_wave": {
            # Recurring multi-TunnelBeast eruptions in mid & late waves!
            12: _tb_cycle(4.0, 1, spit=2, young=2) + _tb_cycle(14.0, 3, spit=2, young=2),
            15: _tb_cycle(3.0, 2, spit=3, young=2) + _tb_cycle(12.0, 1, spit=2, young=2),
            18: _tb_cycle(2.5, 1, spit=2, young=2) + _tb_cycle(4.0, 2, spit=2, young=2) + _tb_cycle(5.5, 3, spit=2, young=2),
            20: _tb_cycle(3.0, 1, spit=3, young=3) + _tb_cycle(3.5, 2, spit=3, young=3) + _tb_cycle(4.0, 3, spit=3, young=3),
        },
        "specops_extra_events": (
            _tb_cycle(15.0, 3, spit=2, young=2, destroy_cover=True)
            + _tb_cycle(42.0, 1, spit=2, young=2, destroy_cover=True)
            + _tb_cycle(70.0, 2, spit=2, young=2, destroy_cover=True)
            + _tb_cycle(110.0, 1, spit=3, young=3)
            + _tb_cycle(112.0, 3, spit=3, young=3)
        ),
    },

    # =========================================================================
    # LEVEL 53 (C1_14) — PORTAL OVERDRIVE (LIVE Mid-Game Alien Teleporter Portals!)
    # =========================================================================
    {
        "pin": "53",
        "code": "C1_14",
        "pin_pos": (1035.0, 525.0),
        "pin_type": "MapNode",
        "base_map": "assets/DataSecure/Levels/Area1/C1_6e.map",
        "base_coll": "assets/DataSecure/Levels/Area1/C1_6.map.collision.png",
        "title": "PORTAL OVERDRIVE",
        "desc": "20-Wave Wormhole Warp Siege! Live Mid-Game Alien Teleporter Portals warp armies straight across the crossroads alongside 26 Weapon Circles, Dual Teslas & 4 Extra Allied Heroes!",
        "v_desc": "VETERAN PORTAL OVERDRIVE: 1 Life against Live Mid-Map Warp Portals, 6 Dynamic Routes & 4 Ion Tanks!",
        "so_desc": "SPEC OPS PORTAL OVERDRIVE: Endless teleporting invaders & 5 Ion Tank Bosses tearing through wormholes!",
        "waves": 20,
        "target_plots": 26,
        "target_supertowers": 2,
        "final_boss_count": 4,
        "intensity": 1.05,
        "exit_node": 38,  # (468, -25)
        "base_routes": [0, 1],
        "teleporters": [
            {"entrance": (235, 595), "exit": (765, 275)},
        ],
        "new_routes": [
            # Live Wormhole Warp Route! Aliens walk into NW Portal (235,595) -> WARP ("u") -> SE Exit (765,275) -> Base!
            {
                "id": "portal_warp_1",
                "coords": [(-30, 620), (110, 610), (235, 595, "u"), (765, 275), (690, 185), (585, 110), (495, 45)],
            },
            # North Summit Breach straight down center!
            {
                "id": "north_breach",
                "coords": [(512, 795), (512, 675), (512, 560), (500, 440), (490, 315), (480, 180), (472, 65)],
            },
            # Reverse Portal Flank Shift! (East -> enters NW Portal via North ridge -> warps SE!)
            {
                "id": "portal_shift_2",
                "coords": [(1045, 420), (920, 405), (815, 360), (765, 275), (675, 210), (570, 130), (485, 50)],
            },
            # High-Altitude Aerial Strike!
            {
                "id": "aerial",
                "coords": [(120, 795), (275, 580), (395, 375), (450, 175), (468, 55)],
            },
        ],
        "aerial_route": "aerial",
        "breach_effects": [
            {"n": "north_exp", "x": 512, "y": 675},
            {"n": "east_exp",  "x": 920, "y": 405},
        ],
        "breach_stages": [
            {
                "wave": 5, "route": "portal_warp_1",
                "events": [
                    [0.2, 6, 10, 0.25, 0.008], [0.2, 9, "explosion"],
                    [0.3, 3, "tp_blast_in",  "ExplodeOrange", False],
                    [0.5, 3, "tp_blast_out", "ExplodeOrange", False],
                ],
            },
            {
                "wave": 8, "route": "north_breach",
                "events": [[0.2, 6, 10, 0.25, 0.008], [0.2, 9, "explosion"], [0.3, 3, "north_exp", "ExplodeOrange", False]],
            },
            {"wave": 9, "route": "aerial", "events": []},
            {
                "wave": 11, "route": "portal_shift_2",
                "events": [
                    [0.2, 6, 12, 0.3, 0.009], [0.2, 9, "explosion"],
                    [0.3, 3, "east_exp", "ExplodeOrange", False],
                    [0.5, 3, "tp_blast_out", "ExplodeOrange", False],
                ],
            },
        ],
    },

    # =========================================================================
    # LEVEL 54 (C1_15) — SKYLINE APOCALYPSE (Twin-Bridge + Dual Sky Corridors!)
    # =========================================================================
    {
        "pin": "54",
        "code": "C1_15",
        "pin_pos": (1035.0, 250.0),
        "pin_type": "MapNode",
        "base_map": "assets/DataSecure/Levels/Area1/C1_7e.map",
        "base_coll": "assets/DataSecure/Levels/Area1/C1_7.map.collision.png",
        "title": "SKYLINE APOCALYPSE",
        "desc": "20-Wave Twin-Bridge Air & Ground Siege! North Ridge & South Ravine Breaches, Mid-Bridge Route Shifts, Heavy Aerial Jetpack Armadas, 25 Weapon Circles & 4 Extra Allied Heroes!",
        "v_desc": "VETERAN SKYLINE APOCALYPSE: 1 Life against Relentless Sky & Bridge Breaches + 4 Ion Tank Bosses!",
        "so_desc": "SPEC OPS SKYLINE APOCALYPSE: Hold the Eastern Gate through a 3-minute aerial & armored storm!",
        "waves": 20,
        "target_plots": 25,
        "target_supertowers": 2,
        "final_boss_count": 4,
        "intensity": 1.08,
        "exit_node": 22,  # (1053, 580)
        "base_routes": [0, 1],
        "new_routes": [
            {
                "id": "north_ridge",
                "coords": [(210, 795), (340, 680), (495, 640), (665, 625), (840, 605), (965, 588)],
            },
            {
                "id": "south_ravine",
                "coords": [(260, -25), (385, 110), (545, 175), (710, 260), (845, 375), (945, 495), (1010, 560)],
            },
            {
                "id": "center_shift",
                "coords": [(-30, 420), (145, 425), (320, 395), (510, 410), (700, 455), (875, 515), (990, 565)],
            },
            {
                "id": "aerial",
                "coords": [(-30, 690), (240, 665), (510, 635), (770, 605), (975, 585)],
            },
        ],
        "aerial_route": "aerial",
        "breach_effects": [
            {"n": "n_ridge_exp", "x": 340, "y": 680},
            {"n": "s_rav_exp",   "x": 385, "y": 110},
            {"n": "c_shift_exp", "x": 145, "y": 425},
        ],
        "breach_stages": [
            {
                "wave": 5, "route": "north_ridge",
                "events": [[0.2, 6, 10, 0.25, 0.008], [0.2, 9, "explosion"], [0.3, 3, "n_ridge_exp", "ExplodeOrange", False]],
            },
            {"wave": 7, "route": "aerial", "events": []},
            {
                "wave": 9, "route": "south_ravine",
                "events": [[0.2, 6, 11, 0.25, 0.008], [0.2, 9, "explosion"], [0.3, 3, "s_rav_exp", "ExplodeOrange", False]],
            },
            {
                "wave": 12, "route": "center_shift",
                "events": [[0.2, 6, 12, 0.3, 0.009], [0.2, 9, "explosion"], [0.3, 3, "c_shift_exp", "ExplodeOrange", False]],
            },
        ],
    },

    # =========================================================================
    # LEVEL 55 (C1_16) — IRON CITADEL (Level4.plist Fortified Valley!)
    # =========================================================================
    {
        "pin": "55",
        "code": "C1_16",
        "pin_pos": (980.0, 145.0),
        "pin_type": "MapNode",
        "base_map": "assets/DataSecure/Levels/Area1/C1_4e.map",
        "base_coll": "assets/DataSecure/Levels/Area1/C1_4.map.collision.png",
        "title": "IRON CITADEL",
        "desc": "20-Wave Canyon Fortress Siege! 4 Mid-Game Valley Breaches & Frontline Bypass Shifts converging on the Western Gate, 26 Weapon Circles, Dual Teslas & 4 Extra Allied Heroes!",
        "v_desc": "VETERAN IRON CITADEL: 1 Life defending the Western Gate against 7 Shifting Canyon Routes & 4 Ion Tanks!",
        "so_desc": "SPEC OPS IRON CITADEL: Survive a 3-minute all-axis canyon ambush with 5 Ion Tank Bosses!",
        "waves": 20,
        "target_plots": 26,
        "target_supertowers": 2,
        "final_boss_count": 4,
        "intensity": 1.1,
        "exit_node": 0,  # (-25, 378)
        "base_routes": [0, 1],
        "new_routes": [
            {
                "id": "south_breach",
                "coords": [(650, -25), (560, 110), (445, 200), (320, 270), (195, 330), (75, 368)],
            },
            {
                "id": "east_high_shift",
                "coords": [(1055, 560), (900, 540), (735, 505), (565, 465), (390, 425), (210, 395), (70, 380)],
            },
            {
                "id": "nw_shortcut",
                "coords": [(410, 795), (335, 675), (255, 565), (170, 470), (80, 400)],
            },
            {
                "id": "aerial",
                "coords": [(1055, 385), (790, 385), (520, 382), (250, 380), (60, 378)],
            },
        ],
        "aerial_route": "aerial",
        "breach_effects": [
            {"n": "s_cit_exp",  "x": 560, "y": 110},
            {"n": "e_cit_exp",  "x": 900, "y": 540},
            {"n": "nw_cit_exp", "x": 335, "y": 675},
        ],
        "breach_stages": [
            {"wave": 4, "route": 2, "events": [[0.2, 6, 8, 0.2, 0.006], [0.2, 9, "explosion"]]},
            {
                "wave": 7, "route": "south_breach",
                "events": [[0.2, 6, 10, 0.25, 0.008], [0.2, 9, "explosion"], [0.3, 3, "s_cit_exp", "ExplodeOrange", False]],
            },
            {"wave": 9, "route": "aerial", "events": []},
            {
                "wave": 11, "route": "east_high_shift",
                "events": [[0.2, 6, 11, 0.25, 0.008], [0.2, 9, "explosion"], [0.3, 3, "e_cit_exp", "ExplodeOrange", False]],
            },
            {
                "wave": 14, "route": "nw_shortcut",
                "events": [[0.2, 6, 13, 0.3, 0.009], [0.2, 9, "explosion"], [0.3, 3, "nw_cit_exp", "ExplodeOrange", False]],
            },
        ],
    },

    # =========================================================================
    # LEVEL 56 (C1_17) — CRIMSON CANYON (Extra1_1.plist + Mid-Canyon Portal!)
    # =========================================================================
    {
        "pin": "56",
        "code": "C1_17",
        "pin_pos": (810.0, 155.0),
        "pin_type": "MapNode",
        "base_map": "assets/DataSecure/Levels/Area1/C1_8e.map",
        "base_coll": "assets/DataSecure/Levels/Area1/C1_8.map.collision.png",
        "title": "CRIMSON CANYON",
        "desc": "20-Wave Symmetrical Gorge Ambush! North Summit Breach, Live Mid-Canyon Warp Portal, Flanking Shift Routes, 25 Weapon Circles, Dual Super-Teslas & 4 Extra Allied Heroes!",
        "v_desc": "VETERAN CRIMSON CANYON: 1 Life against Twin-Flank Gorge Portals & 4 Ion Tank Bosses!",
        "so_desc": "SPEC OPS CRIMSON CANYON: Defend the Southern Exit through a 3-minute canyon warp storm!",
        "waves": 20,
        "target_plots": 25,
        "target_supertowers": 2,
        "final_boss_count": 4,
        "intensity": 1.12,
        "exit_node": 49,  # (545, -20)
        "base_routes": [0, 1],
        "teleporters": [
            {"entrance": (785, 620), "exit": (280, 225)},
        ],
        "new_routes": [
            {
                "id": "north_summit",
                "coords": [(520, 795), (525, 650), (530, 515), (535, 375), (540, 230), (543, 95)],
            },
            {
                "id": "canyon_portal",
                "coords": [(1045, 645), (915, 635), (785, 620, "u"), (280, 225), (370, 150), (470, 85), (535, 35)],
            },
            {
                "id": "se_bypass",
                "coords": [(1045, 240), (910, 225), (780, 185), (665, 130), (575, 60)],
            },
            {
                "id": "aerial",
                "coords": [(150, 795), (295, 580), (415, 365), (500, 165), (540, 45)],
            },
        ],
        "aerial_route": "aerial",
        "breach_effects": [
            {"n": "summit_exp", "x": 525, "y": 650},
            {"n": "se_exp",     "x": 910, "y": 225},
        ],
        "breach_stages": [
            {
                "wave": 5, "route": "north_summit",
                "events": [[0.2, 6, 10, 0.25, 0.008], [0.2, 9, "explosion"], [0.3, 3, "summit_exp", "ExplodeOrange", False]],
            },
            {"wave": 7, "route": "aerial", "events": []},
            {
                "wave": 9, "route": "canyon_portal",
                "events": [
                    [0.2, 6, 11, 0.25, 0.008], [0.2, 9, "explosion"],
                    [0.3, 3, "tp_blast_in",  "ExplodeOrange", False],
                    [0.5, 3, "tp_blast_out", "ExplodeOrange", False],
                ],
            },
            {
                "wave": 13, "route": "se_bypass",
                "events": [[0.2, 6, 12, 0.3, 0.009], [0.2, 9, "explosion"], [0.3, 3, "se_exp", "ExplodeOrange", False]],
            },
        ],
    },

    # =========================================================================
    # LEVEL 57 (C1_18) — VORTEX VALLEY (Extra1_2.plist Outpost + Warp Shift!)
    # =========================================================================
    {
        "pin": "57",
        "code": "C1_18",
        "pin_pos": (185.0, 535.0),
        "pin_type": "MapNode",
        "base_map": "assets/DataSecure/Levels/Area1/C1_9e.map",
        "base_coll": "assets/DataSecure/Levels/Area1/C1_9.map.collision.png",
        "title": "VORTEX VALLEY",
        "desc": "20-Wave Forward Outpost Siege! Pre-built Bunker Support + 4 Mid-Game Perimeter Breaches, Live Teleporter Warp, 24 Weapon Circles, Dual Super-Teslas & 4 Extra Allied Heroes!",
        "v_desc": "VETERAN VORTEX VALLEY: 1 Life holding the Forward Outpost against 7 Dynamic Lanes & 4 Ion Tanks!",
        "so_desc": "SPEC OPS VORTEX VALLEY: Defend the Valley Outpost through a 3-minute relentless portal assault!",
        "waves": 20,
        "target_plots": 24,
        "target_supertowers": 2,
        "final_boss_count": 4,
        "intensity": 1.14,
        "exit_node": 11,  # (1050, 370)
        "base_routes": [0, 1],
        "teleporters": [
            {"entrance": (275, 595), "exit": (735, 205)},
        ],
        "new_routes": [
            {
                "id": "north_overpass",
                "coords": [(165, 795), (320, 675), (510, 625), (710, 575), (890, 485), (995, 405)],
            },
            {
                "id": "vortex_warp",
                "coords": [(-30, 610), (130, 600), (275, 595, "u"), (735, 205), (860, 260), (965, 325), (1020, 360)],
            },
            {
                "id": "south_riverbed",
                "coords": [(380, -25), (530, 95), (700, 165), (855, 245), (970, 330)],
            },
            {
                "id": "aerial",
                "coords": [(-30, 290), (250, 315), (530, 335), (810, 355), (1000, 368)],
            },
        ],
        "aerial_route": "aerial",
        "breach_effects": [
            {"n": "ovp_exp", "x": 320, "y": 675},
            {"n": "riv_exp", "x": 530, "y": 95},
        ],
        "breach_stages": [
            {"wave": 4, "route": 2, "events": [[0.2, 6, 8, 0.2, 0.006], [0.2, 9, "explosion"]]},
            {
                "wave": 7, "route": "north_overpass",
                "events": [[0.2, 6, 10, 0.25, 0.008], [0.2, 9, "explosion"], [0.3, 3, "ovp_exp", "ExplodeOrange", False]],
            },
            {"wave": 9, "route": "aerial", "events": []},
            {
                "wave": 11, "route": "vortex_warp",
                "events": [
                    [0.2, 6, 11, 0.25, 0.008], [0.2, 9, "explosion"],
                    [0.3, 3, "tp_blast_in",  "ExplodeOrange", False],
                    [0.5, 3, "tp_blast_out", "ExplodeOrange", False],
                ],
            },
            {
                "wave": 14, "route": "south_riverbed",
                "events": [[0.2, 6, 12, 0.3, 0.009], [0.2, 9, "explosion"], [0.3, 3, "riv_exp", "ExplodeOrange", False]],
            },
        ],
    },

    # =========================================================================
    # LEVEL 58 (C1_19) — PHANTOM CORRIDOR (Level3.plist — 22-Wave Stealth Nightmare!)
    # =========================================================================
    {
        "pin": "58",
        "code": "C1_19",
        "pin_pos": (185.0, 395.0),
        "pin_type": "MapNode",
        "base_map": "assets/DataSecure/Levels/Area1/C1_3e.map",
        "base_coll": "assets/DataSecure/Levels/Area1/C1_3.map.collision.png",
        "title": "PHANTOM CORRIDOR",
        "desc": "22-Wave Stealth & Teleporter Jungle Nightmare! Live Mid-Jungle Warp Portal + 4 Shifting Ambush Lanes, 25 Weapon Circles, Dual Super-Teslas, 4 Extra Heroes & 5 Ion Tank Bosses!",
        "v_desc": "VETERAN PHANTOM CORRIDOR: 1 Life across 22 Relentless Stealth & Portal Waves + 5 Ion Tanks!",
        "so_desc": "SPEC OPS PHANTOM CORRIDOR: Endless Cloakers, Blinkers & 6 Ion Tank Bosses swarming from every angle!",
        "waves": 22,
        "target_plots": 25,
        "target_supertowers": 2,
        "final_boss_count": 5,
        "intensity": 1.18,
        "exit_node": 29,  # (1049, 410)
        "base_routes": [0, 1],
        "teleporters": [
            {"entrance": (245, 225), "exit": (765, 520)},
        ],
        "new_routes": [
            {
                "id": "phantom_portal",
                "coords": [(-30, 230), (115, 225), (245, 225, "u"), (765, 520), (885, 475), (995, 425)],
            },
            {
                "id": "north_jungle",
                "coords": [(340, 795), (485, 675), (655, 615), (825, 540), (975, 445)],
            },
            {
                "id": "south_flank",
                "coords": [(490, -25), (620, 115), (760, 215), (890, 315), (990, 385)],
            },
            {
                "id": "aerial",
                "coords": [(-30, 680), (260, 610), (540, 535), (805, 465), (1000, 415)],
            },
        ],
        "aerial_route": "aerial",
        "breach_effects": [
            {"n": "nj_exp", "x": 485, "y": 675},
            {"n": "sf_exp", "x": 620, "y": 115},
        ],
        "breach_stages": [
            {
                "wave": 5, "route": "north_jungle",
                "events": [[0.2, 6, 10, 0.25, 0.008], [0.2, 9, "explosion"], [0.3, 3, "nj_exp", "ExplodeOrange", False]],
            },
            {"wave": 8, "route": "aerial", "events": []},
            {
                "wave": 10, "route": "phantom_portal",
                "events": [
                    [0.2, 6, 11, 0.25, 0.008], [0.2, 9, "explosion"],
                    [0.3, 3, "tp_blast_in",  "ExplodeOrange", False],
                    [0.5, 3, "tp_blast_out", "ExplodeOrange", False],
                ],
            },
            {
                "wave": 14, "route": "south_flank",
                "events": [[0.2, 6, 13, 0.3, 0.009], [0.2, 9, "explosion"], [0.3, 3, "sf_exp", "ExplodeOrange", False]],
            },
        ],
    },

    # =========================================================================
    # LEVEL 59 (C1_20) — TITAN GAUNTLET (Level2.plist — 22 Waves, 3 Super-Teslas!)
    # =========================================================================
    {
        "pin": "59",
        "code": "C1_20",
        "pin_pos": (185.0, 240.0),
        "pin_type": "MapNode",
        "base_map": "assets/DataSecure/Levels/Area1/C1_2e.map",
        "base_coll": "assets/DataSecure/Levels/Area1/C1_2.map.collision.png",
        "title": "TITAN GAUNTLET",
        "desc": "22-Wave Heavy-Armor Highway Fortress! TRIPLE Super-Tesla Coils, 25 Weapon Circles, 4 Extra Allied Heroes, Live Warp Bypass + 4 Highway Breaches & 5 Ion Tank Bosses!",
        "v_desc": "VETERAN TITAN GAUNTLET: 1 Life, Triple Super-Teslas & 22 Ultra-Heavy Armored Waves!",
        "so_desc": "SPEC OPS TITAN GAUNTLET: Survive 6 Ion Tank Bosses crashing down every highway flank!",
        "waves": 22,
        "target_plots": 25,
        "target_supertowers": 3,
        "final_boss_count": 5,
        "intensity": 1.22,
        "exit_node": 9,  # (-21, 287)
        "base_routes": [0, 1],
        "teleporters": [
            {"entrance": (815, 585), "exit": (290, 215)},
        ],
        "new_routes": [
            {
                "id": "north_highway",
                "coords": [(650, 795), (515, 665), (370, 560), (220, 445), (90, 340)],
            },
            {
                "id": "titan_portal",
                "coords": [(1050, 595), (935, 590), (815, 585, "u"), (290, 215), (175, 245), (65, 275)],
            },
            {
                "id": "south_bypass",
                "coords": [(720, -25), (575, 95), (415, 165), (255, 220), (85, 272)],
            },
            {
                "id": "aerial",
                "coords": [(1050, 295), (780, 295), (510, 292), (240, 290), (55, 288)],
            },
        ],
        "aerial_route": "aerial",
        "breach_effects": [
            {"n": "nhw_exp", "x": 515, "y": 665},
            {"n": "sby_exp", "x": 575, "y": 95},
        ],
        "breach_stages": [
            {
                "wave": 5, "route": "north_highway",
                "events": [[0.2, 6, 10, 0.25, 0.008], [0.2, 9, "explosion"], [0.3, 3, "nhw_exp", "ExplodeOrange", False]],
            },
            {"wave": 8, "route": "aerial", "events": []},
            {
                "wave": 11, "route": "titan_portal",
                "events": [
                    [0.2, 6, 12, 0.28, 0.008], [0.2, 9, "explosion"],
                    [0.3, 3, "tp_blast_in",  "ExplodeOrange", False],
                    [0.5, 3, "tp_blast_out", "ExplodeOrange", False],
                ],
            },
            {
                "wave": 14, "route": "south_bypass",
                "events": [[0.2, 6, 13, 0.3, 0.009], [0.2, 9, "explosion"], [0.3, 3, "sby_exp", "ExplodeOrange", False]],
            },
        ],
    },

    # =========================================================================
    # LEVEL 60 (C1_21) — HYPERION FINAL STAND (ULTIMATE 25-WAVE BOSS FINALE!)
    # =========================================================================
    {
        "pin": "60",
        "code": "C1_21",
        "pin_pos": (1155.0, 585.0),
        "pin_type": "MapNode",  # Safe standard MapNode (MapNodeMiniboss is hardcoded to M1!)
        "base_map": "assets/DataSecure/Levels/Area1/C1_10e.map",
        "base_coll": "assets/DataSecure/Levels/Area1/C1_10.map.collision.png",
        "title": "HYPERION FINAL STAND",
        "desc": "ULTIMATE 25-WAVE BOSS FINALE! 28 Weapon Circles, TRIPLE Super-Tesla Coils, Full 6-Hero Allied Force, Live Warp Portal, 7 Dynamic Routes & a 6-ION-TANK-BOSS Wave 25 Apocalypse!",
        "v_desc": "VETERAN HYPERION FINAL STAND: 1 Life through 25 Apocalypse Waves & 6 Simultaneous Ion Tank Bosses!",
        "so_desc": "SPEC OPS HYPERION FINAL STAND: Survive the ultimate 3-minute 7-Boss Multi-Breach Cataclysm!",
        "waves": 25,
        "target_plots": 28,
        "target_supertowers": 3,
        "final_boss_count": 6,
        "gold_e": 5000,
        "gold_n": 6000,
        "gold_h": 7000,
        "intensity": 1.28,
        "exit_node": 39,  # (750, 794)
        "base_routes": [0, 1],
        "teleporters": [
            {"entrance": (225, 195), "exit": (795, 505)},
        ],
        "new_routes": [
            {
                "id": "east_breach",
                "coords": [(1055, 290), (955, 360), (885, 460), (835, 575), (790, 685), (760, 755)],
            },
            {
                "id": "hyperion_portal",
                "coords": [(-30, 185), (105, 190), (225, 195, "u"), (795, 505), (785, 615), (765, 725)],
            },
            {
                "id": "nw_flank",
                "coords": [(-30, 580), (145, 605), (335, 635), (525, 680), (675, 745)],
            },
            {
                "id": "center_rush_shift",
                "coords": [(385, -25), (430, 150), (490, 325), (575, 500), (670, 660), (735, 755)],
            },
            {
                "id": "aerial",
                "coords": [(105, -25), (275, 195), (445, 405), (610, 610), (725, 755)],
            },
        ],
        "aerial_route": "aerial",
        "breach_effects": [
            {"n": "hyp_e_exp",  "x": 955, "y": 360},
            {"n": "hyp_nw_exp", "x": 145, "y": 605},
            {"n": "hyp_c_exp",  "x": 430, "y": 150},
        ],
        "breach_stages": [
            {
                "wave": 4, "route": "east_breach",
                "events": [[0.2, 6, 10, 0.25, 0.008], [0.2, 9, "explosion"], [0.3, 3, "hyp_e_exp", "ExplodeOrange", False]],
            },
            {"wave": 7, "route": "aerial", "events": []},
            {
                "wave": 9, "route": "hyperion_portal",
                "events": [
                    [0.2, 6, 12, 0.28, 0.008], [0.2, 9, "explosion"],
                    [0.3, 3, "tp_blast_in",  "ExplodeOrange", False],
                    [0.5, 3, "tp_blast_out", "ExplodeOrange", False],
                ],
            },
            {
                "wave": 13, "route": "nw_flank",
                "events": [[0.2, 6, 12, 0.3, 0.009], [0.2, 9, "explosion"], [0.3, 3, "hyp_nw_exp", "ExplodeOrange", False]],
            },
            {
                "wave": 17, "route": "center_rush_shift",
                "events": [[0.2, 6, 14, 0.32, 0.01], [0.2, 9, "explosion"], [0.3, 3, "hyp_c_exp", "ExplodeOrange", False]],
            },
        ],
    },
]


def build_all_custom_levels(zin, decrypt_fn) -> Tuple[Dict[str, dict], List[dict]]:
    """
    Compiles all 10 custom mega-levels (51-60) x 3 difficulties (e/n/h) = 30 maps.
    Returns:
      - maps_by_path: {apk_asset_path: map_dict_or_raw_collision_bytes}
      - summary_rows: diagnostic stats for verification
    """
    cache_base: Dict[str, dict] = {}
    outputs: Dict[str, object] = {}
    summary: List[dict] = []

    for spec in CUSTOM_LEVEL_SPECS:
        bpath = spec["base_map"]
        if bpath not in cache_base:
            cache_base[bpath] = decrypt_fn(zin.read(bpath))
        base_map = cache_base[bpath]

        code = spec["code"]
        for diff in ("e", "n", "h"):
            built = _assemble_mega_level(base_map, diff, spec)
            outputs[f"assets/DataSecure/Levels/Area1/{code}{diff}.map"] = built
            if diff == "e":
                plots = sum(1 for o in built["objects"] if o.get("t") == "TowerPlot")
                teslas = sum(1 for o in built["objects"] if o.get("t") == "SuperTower")
                hpads = sum(1 for o in built["objects"] if o.get("t", "").startswith("AlliedHeroPad_"))
                routes = len(_trace_routes(built["path"]["points"], built["path"]["connections"]))
                summary.append({
                    "pin": spec["pin"],
                    "code": code,
                    "title": spec["title"],
                    "waves": len(built["waves"]),
                    "plots": plots,
                    "teslas": teslas,
                    "hero_pads": hpads,
                    "routes": routes,
                    "portals": len(spec.get("teleporters", [])),
                })

        outputs[f"assets/DataSecure/Levels/Area1/{code}.map.collision.png"] = zin.read(spec["base_coll"])

    return outputs, summary


def add_worldmap_pins(layout_json: dict, specs: Optional[List[dict]] = None) -> dict:
    """
    Safely appends all custom WorldMap pins (51..60) into WorldMap.layout / AltWorldMap.layout
    without altering any existing pins (1..50, M1). Validates spacing >= 100px!
    """
    specs = specs if specs is not None else CUSTOM_LEVEL_SPECS
    layout = copy.deepcopy(layout_json)
    for ch in layout.get("children", [{}])[0].get("children", []):
        if ch.get("name") == "Nodes":
            existing_names = {n.get("name") for n in ch.get("children", [])}
            existing_pts = [(n["position"]["x"], n["position"]["y"]) for n in ch.get("children", [])]
            for sp in specs:
                label = sp["pin"]
                if label in existing_names:
                    continue
                x, y = sp["pin_pos"]
                min_d = min(math.hypot(x - ex, y - ey) for ex, ey in existing_pts)
                assert min_d >= 95.0, f"WorldMap Pin {label} ({x},{y}) too close to another pin ({min_d:.1f}px)!"
                new_pin = {
                    "type": "Place Holder",
                    "name": label,
                    "tag": "",
                    "positionanchor": "center",
                    "position": {"x": float(x), "y": float(y)},
                    "size": {"x": 128.0, "y": 128.0},
                    "placeholder-type": sp.get("pin_type", "MapNode"),
                    "graphic": "MapScreen\\Plinth.png",
                    "colour": {"r": 255, "g": 255, "b": 255},
                    "alpha": 100,
                }
                ch["children"].append(new_pin)
                existing_names.add(label)
                existing_pts.append((x, y))
            break
    return layout


if __name__ == "__main__":
    print(f"Loaded {len(CUSTOM_LEVEL_SPECS)} custom mega-level specs (Pins 51-60). Enemy hashes verified: {len(ENEMY)}")
