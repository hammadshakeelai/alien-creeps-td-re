import struct, zipfile, json, re

with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

# 1. Find where 'All.maplist' and 'Levels/Area1/C1_10e.map' are referenced in libvsearth.so!
def find_refs(needle):
    pos = so.find(needle)
    if pos == -1: return None, []
    tp, to = pos & ~0xFFF, pos & 0xFFF
    refs = []
    for i in range(0x400000, 0xFA0000, 4):
        w1 = struct.unpack_from('<I', so, i)[0]
        if (w1 & 0x9F000000) == 0x90000000:
            immlo, immhi = (w1 >> 29) & 3, (w1 >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20): imm -= (1 << 21)
            if (i & ~0xFFF) + (imm << 12) == tp:
                rd = w1 & 31
                for j in range(1, 8):
                    w2 = struct.unpack_from('<I', so, i + j*4)[0]
                    if (w2 & 0xFFC00000) == 0x91000000 and ((w2 >> 5) & 31) == rd and ((w2 >> 10) & 0xFFF) == to:
                        refs.append(i)
                        break
    return pos, refs

for s in [b'All.maplist\x00', b'Levels/Area1/C1_10e.map\x00', b'Levels/Area1/C1_11e.map\x00', b'GuardianPlot2\x00', b'GuardianPlot\x00', b'Infinite.map\x00', b'WorldMap\x00']:
    pos, refs = find_refs(s)
    print(f'{s.decode():28s} (@{hex(pos) if pos else None}) -> {[hex(r) for r in refs]}')

# 2. Check strings referenced near All.maplist xref and Levels/Area1/C1_10e.map xref!
def dump_nearby_strings(label, center, radius=0x300):
    print(f'\n=== Strings near {label} (0x{center:X}) ===')
    for i in range(center - radius, center + radius, 4):
        w1 = struct.unpack_from('<I', so, i)[0]
        if (w1 & 0x9F000000) == 0x90000000:
            rd = w1 & 31
            immlo, immhi = (w1 >> 29) & 3, (w1 >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20): imm -= (1 << 21)
            page = (i & ~0xFFF) + (imm << 12)
            for j in range(1, 8):
                w2 = struct.unpack_from('<I', so, i + j*4)[0]
                if (w2 & 0xFFC00000) == 0x91000000 and ((w2 >> 5) & 31) == rd:
                    t = page + ((w2 >> 10) & 0xFFF)
                    if 0x350000 <= t < 0x420000:
                        st = so[t:t+60].split(b'\x00')[0]
                        if len(st) >= 1 and all(32 <= b < 127 for b in st):
                            print(f'  0x{i:X}: {st.decode()}')
                    break

_, ml_refs = find_refs(b'All.maplist\x00')
if ml_refs:
    dump_nearby_strings('All.maplist', ml_refs[0], 0x250)

_, lv_refs = find_refs(b'Levels/Area1/C1_10e.map\x00')
if lv_refs:
    dump_nearby_strings('Levels/Area1/C1_10e.map', lv_refs[0], 0x200)

_, gp_refs = find_refs(b'GuardianPlot2\x00')
if gp_refs:
    dump_nearby_strings('GuardianPlot2', gp_refs[0], 0x250)

# 3. Also check ALL unique enemy hash IDs in output.txt of step 673 + map every enemy via CT_allenemies1.map!
with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    # Check if Enemies.objdef has a hash or if WaveController hashes strings in libvsearth.so!
    # Check all strings near "enemies" in libvsearth.so or check C5_10e.map path graph!
    c5 = dec('Levels/Area5/C5_10e.map')
    print('\n=== C5_10e.map wave 1-5 enemy hashes + path/lane indices ===')
    for wi, w in enumerate(c5['waves']):
        spawns = [e for e in w['enemies'] if len(e) >= 5 and e[1] == 1]
        paths_used = sorted(set((e[2], e[3]) for e in spawns))
        hashes_used = sorted(set(e[4] for e in spawns))
        print(f'  Wave {wi+1}: count={len(spawns)}, (e[2],e[3])={paths_used}, hashes={hashes_used}')
    print('  C5_10e path points count:', len(c5['path']['points']), 'connections:', len(c5['path']['connections']))
    # Find points with in-degree 0 (spawns) and out-degree 0 (exits)
    pts = c5['path']['points']
    conns = c5['path']['connections']
    indeg = {i: 0 for i in range(len(pts))}
    outdeg = {i: 0 for i in range(len(pts))}
    for u, v in conns:
        outdeg[u] = outdeg.get(u, 0) + 1
        indeg[v] = indeg.get(v, 0) + 1
    spawns_pts = [(i, pts[i]) for i in range(len(pts)) if indeg[i] == 0]
    exit_pts = [(i, pts[i]) for i in range(len(pts)) if outdeg[i] == 0]
    fork_pts = [(i, pts[i], [v for u, v in conns if u == i]) for i in range(len(pts)) if outdeg[i] > 1]
    print('  Spawn points (indeg=0):', spawns_pts)
    print('  Exit points (outdeg=0):', exit_pts)
    print('  Fork points (outdeg>1):', fork_pts)
