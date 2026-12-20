import struct, zipfile, json, re

with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

# 1. Dump ALL search paths added around 0x620E00 - 0x621500
print('=== Search paths / startup strings (0x620E00 - 0x621500) ===')
adrp = {}
for a in range(0x620E00, 0x621500, 4):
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
                s = so[t:t+80].split(b'\x00')[0]
                if len(s) >= 2 and all(32 <= b < 127 for b in s):
                    print(f'  0x{a:X}: {s.decode()}')

# 2. Check how MapList loads .map files (search for '.map' and 'Levels/' near MapList)
print('\n=== Searching WorldMap / MapList / Place Holder references ===')
for kw in [b'All.maplist', b'Nodes', b'Place Holder', b'C5_10', b'MapNode', b'WorldMap.layout', b'Levels/Area5', b'Area5']:
    hits = [m.start() for m in re.finditer(re.escape(kw), so)]
    print(f'  {kw.decode():20s}: {len(hits)} hits -> {[hex(h) for h in hits[:5]]}')

# 3. Decode the EXACT enemy hash function!
# Let us check ALL 60 enemy names with Murmur/FNV/CRC/ELF/Boost/BKDR/AP/DEK/JS/RS/DJB/SDBM/Jenkins/std::hash/signed-CRC!
with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    enemies = dec('Enemies.objdef')['objects']
    names = [e['name'] for e in enemies]

    # Collect all hashes from C1_1e.map (we know Wave 1 of C1_1e only spawns basic Grunt!)
    c1 = dec('Levels/Area1/C1_1e.map')
    c1_hashes = sorted(set(e[4] for w in c1['waves'] for e in w['enemies'] if len(e) >= 5 and e[1] == 1))
    print('\nC1_1e enemy hashes (should include Grunt!):', c1_hashes)

    # Test common C++ hash algorithms on 'Grunt' and all enemy names!
    def test_hashes(s):
        bs = s.encode('utf-8')
        out = {}
        # djb2 (xor & add), sdbm, lose-lose, bkdr (31, 131, 1313), fnv1a, fnv1, jenkins, murmur2, elf, js, rs, ap, dek, crc32
        h = 5381
        for b in bs: h = ((h * 33) ^ b) & 0xFFFFFFFF
        out['djb2_xor'] = h
        for seed in [0, 1, 5381]:
            for mult in [31, 33, 37, 65599, 131, 1313, 16777619]:
                h = seed
                for b in bs: h = (h * mult + b) & 0xFFFFFFFF
                out[f'poly_{seed}_{mult}'] = h
        # RSHash
        b_c, a_c, h = 378551, 63689, 0
        for ch in bs:
            h = (h * a_c + ch) & 0xFFFFFFFF
            a_c = (a_c * b_c) & 0xFFFFFFFF
        out['rshash'] = h
        # JSHash
        h = 1315423911
        for ch in bs:
            h ^= ((h << 5) + ch + (h >> 2)) & 0xFFFFFFFF
        out['jshash'] = h & 0xFFFFFFFF
        # APHash
        h = 0xAAAAAAAA
        for idx, ch in enumerate(bs):
            if (idx & 1) == 0:
                h ^= ((h << 7) ^ ch * (h >> 3)) & 0xFFFFFFFF
            else:
                h ^= (~(((h << 11) + (ch ^ (h >> 5))) & 0xFFFFFFFF)) & 0xFFFFFFFF
        out['aphash'] = h & 0xFFFFFFFF
        # MurmurHash2 (seed 0)
        m_c, r_c = 0x5bd1e995, 24
        h = (0 ^ len(bs)) & 0xFFFFFFFF
        idx = 0
        while idx + 4 <= len(bs):
            k = struct.unpack_from('<I', bs, idx)[0]
            k = (k * m_c) & 0xFFFFFFFF
            k ^= (k >> r_c)
            k = (k * m_c) & 0xFFFFFFFF
            h = (h * m_c) & 0xFFFFFFFF
            h ^= k
            idx += 4
        rem = len(bs) - idx
        if rem == 3: h ^= bs[idx+2] << 16
        if rem >= 2: h ^= bs[idx+1] << 8
        if rem >= 1:
            h ^= bs[idx]
            h = (h * m_c) & 0xFFFFFFFF
        h ^= h >> 13
        h = (h * m_c) & 0xFFFFFFFF
        h ^= h >> 15
        out['murmur2_0'] = h & 0xFFFFFFFF
        # MurmurHash3_x86_32 (seed 0)
        h = 0
        idx = 0
        while idx + 4 <= len(bs):
            k = struct.unpack_from('<I', bs, idx)[0]
            k = (k * 0xcc9e2d51) & 0xFFFFFFFF
            k = ((k << 15) | (k >> 17)) & 0xFFFFFFFF
            k = (k * 0x1b873593) & 0xFFFFFFFF
            h ^= k
            h = ((h << 13) | (h >> 19)) & 0xFFFFFFFF
            h = (h * 5 + 0xe6546b64) & 0xFFFFFFFF
            idx += 4
        rem = len(bs) - idx
        k1 = 0
        if rem == 3: k1 ^= bs[idx+2] << 16
        if rem >= 2: k1 ^= bs[idx+1] << 8
        if rem >= 1:
            k1 ^= bs[idx]
            k1 = (k1 * 0xcc9e2d51) & 0xFFFFFFFF
            k1 = ((k1 << 15) | (k1 >> 17)) & 0xFFFFFFFF
            k1 = (k1 * 0x1b873593) & 0xFFFFFFFF
            h ^= k1
        h ^= len(bs)
        h ^= h >> 16
        h = (h * 0x85ebca6b) & 0xFFFFFFFF
        h ^= h >> 13
        h = (h * 0xc2b2ae35) & 0xFFFFFFFF
        h ^= h >> 16
        out['murmur3_0'] = h & 0xFFFFFFFF
        return out

    found_algo = None
    for nm in names:
        res = test_hashes(nm)
        for algo, val in res.items():
            if val in c1_hashes or (val & 0x7FFFFFFF) in c1_hashes:
                print(f'  EXACT HASH MATCH!! {algo}("{nm}") = {val} (masked={val & 0x7FFFFFFF})')
                found_algo = algo

    # 4. Also check ALL maps' unique object types (barriers, covers, droppods, explosions, supertowers)
    print('\n=== Objects in C1_2e.map (drop pods & covers) and C1_11e.map ===')
    for mp in ['Levels/Area1/C1_2e.map', 'Levels/Area3/C3_5e.map', 'Levels/Area5/C5_5e.map']:
        m = dec(mp)
        print(f'  {mp}: objects={sorted(set((o.get("t"), o.get("n","")) for o in m.get("objects", [])))[:15]}')
        print(f'    overlay={m.get("overlay", [])[:4]}')
        print(f'    effects={m.get("effects", [])[:4]}')
