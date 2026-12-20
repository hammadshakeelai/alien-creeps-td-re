import zipfile, json, struct

with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    objs = dec('Objects.objdef')['objects']
    for o in objs:
        if o.get('name') == 'CommandAbilityHolder':
            print('=== CommandAbilityHolder Abilities ===')
            for c in o.get('components', []):
                if c.get('name') == 'AbilityHolder':
                    for ab in c.get('abilities', []):
                        print(f"  name={ab.get('name')}, cooldown={ab.get('cooldown')}, startCooldown={ab.get('startCooldown')}, maxUses={ab.get('maxUses')}, cost={ab.get('cost')}, enabled={ab.get('enabled')}")

    # Check ALL .upgradedef files for cooldown / time / cost operations
    print('\n=== Cooldowns in *.upgradedef ===')
    for fn in sorted(z.namelist()):
        if fn.endswith('.upgradedef'):
            short = fn.split('/')[-1]
            u = dec(short)
            for upg in u.get('upgrades', []):
                for op in upg.get('operations', []):
                    kp = str(op.get('keypath', ''))
                    if 'cooldown' in kp.lower() or 'maxuses' in kp.lower() or 'respawn' in kp.lower():
                        print(f"  {short} | {upg.get('name')}: {op.get('action')} {kp} = {op.get('value')}")

    # Check HeroSarge GuardianState full dict (to see respawn / resurrect time!)
    guards = dec('Guardians.objdef')['objects']
    for o in guards:
        if o.get('name') == 'HeroSarge':
            for c in o.get('components', []):
                if c.get('name') in ('GuardianState', 'Health', 'HeroState', 'Respawn'):
                    print(f'\n=== HeroSarge {c.get("name")} ===')
                    print(json.dumps(c, indent=2))

# Check HeroDataStore::isUnlocked / roster check (0x7AA5B4 - 0x7AAC00) and energy cap/recharge strings
with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

print('\n=== Energy/Cooldown/Wait/Unlock strings in libvsearth.so ===')
import re
for pat in [rb'[a-zA-Z0-9_]*[Ee]nergy[a-zA-Z0-9_]*', rb'[a-zA-Z0-9_]*[Uu]nlock[a-zA-Z0-9_]*']:
    hits = sorted(set(m.decode() for m in re.findall(pat, so) if 4 <= len(m) <= 35))
    print(f'Pattern {pat.decode()} ({len(hits)}):', [h for h in hits if not h.isupper()][:35])
