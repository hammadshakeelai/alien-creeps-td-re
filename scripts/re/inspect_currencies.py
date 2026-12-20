import zipfile, json, re, struct

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    # 1. Check all reward types in dailyRewards & achievements & shop
    ds = dec('DefaultSettings.json')
    reward_types = set()
    def walk_types(obj):
        if isinstance(obj, dict):
            if 'type' in obj and isinstance(obj['type'], str):
                reward_types.add(obj['type'])
            for v in obj.values():
                walk_types(v)
        elif isinstance(obj, list):
            for x in obj:
                walk_types(x)
    walk_types(ds.get('dailyRewards'))
    print('DailyReward types:', sorted(reward_types))

    # 2. Check HeroFreeze.researchdef and Objects.objdef for callin cooldowns
    print('\n=== HeroFreeze.researchdef ===')
    print(json.dumps(dec('HeroFreeze.researchdef'), indent=2)[:500])

    print('\n=== Bomb.upgradedef ===')
    print(json.dumps(dec('Bomb.upgradedef'), indent=2)[:600])

    print('\n=== Objects.objdef keys / Bomb / Reinforce / Cryo / Energy ===')
    objs = dec('Objects.objdef')
    print('Objects top keys:', list(objs.keys()) if isinstance(objs, dict) else f'list[{len(objs)}]')
    if isinstance(objs, dict) and 'objects' in objs:
        for o in objs['objects']:
            oid = o.get('id', '')
            if any(k in oid.lower() for k in ['command', 'bomb', 'reinforce', 'cryo', 'energy', 'airstrike', 'hero']):
                print('  obj:', oid, 'keys:', list(o.keys()))
                if 'abilities' in o:
                    for ab in o['abilities']:
                        print('    ability:', ab.get('id'), 'cooldown:', ab.get('cooldown'), 'maxUses:', ab.get('maxUses'))

# 3. Check Bank currency string literals in libvsearth.so
with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

callin_strs = sorted(set(m.decode() for m in re.findall(rb'callin_[a-zA-Z0-9_]+', so)))
print('\ncallin_* strings in libvsearth.so:', callin_strs)
ticket_strs = sorted(set(m.decode() for m in re.findall(rb'[a-zA-Z0-9_]*ticket[a-zA-Z0-9_]*', so, re.I) if len(m) < 25))
print('ticket* strings in libvsearth.so (sample):', [s for s in ticket_strs if s.islower() or '_' in s][:20])
