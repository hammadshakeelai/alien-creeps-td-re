import struct, zipfile, json

with open('build/aliencreeps_decompiled/lib/arm64-v8a/libvsearth.so', 'rb') as f:
    so = f.read()

print('=== SettingsService::fetch epilogue (0x953BD0 - 0x953C30) ===')
for a in range(0x953BD0, 0x953C30, 4):
    w = struct.unpack_from('<I', so, a)[0]
    print(f'0x{a:08X}: {w:08X}')

# Check CommandAbilityHolder in Objects.objdef
with zipfile.ZipFile('build/proper_merged.apk', 'r') as z:
    def dec(name):
        b = z.read('assets/DataSecure/' + name)
        n = len(b)
        return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode('utf-8').rstrip('\x00 \r\n'))

    objs = dec('Objects.objdef')['objects']
    for o in objs:
        if o.get('name') == 'CommandAbilityHolder':
            print('\n=== CommandAbilityHolder ===')
            for c in o.get('components', []):
                if c.get('type') == 'AbilityHolder':
                    for ab in c.get('abilities', []):
                        print(f"  ability={ab.get('name')}, cooldown={ab.get('cooldown')}, startCooldown={ab.get('startCooldown')}, maxUses={ab.get('maxUses')}, cost={ab.get('cost')}")

    # Check Hero respawn/ability cooldowns in Guardians.objdef (sample HeroSarge)
    guards = dec('Guardians.objdef')['objects']
    for o in guards:
        if o.get('name') == 'HeroSarge':
            print('\n=== HeroSarge components in Guardians.objdef ===')
            for c in o.get('components', []):
                ctype = c.get('type')
                print('  comp:', ctype)
                if ctype == 'AbilityHolder':
                    for ab in c.get('abilities', []):
                        print(f"    ability={ab.get('name')}, cooldown={ab.get('cooldown')}, startCooldown={ab.get('startCooldown')}")
                elif 'revive' in str(c).lower() or 'respawn' in str(c).lower() or 'dead' in str(c).lower() or 'delay' in str(c).lower() or 'time' in str(c).lower():
                    print('    details:', str(c)[:220])
