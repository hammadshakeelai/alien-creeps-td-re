import zipfile
import re

with zipfile.ZipFile("build/proper_merged.apk") as z:
    so = z.read("lib/arm64-v8a/libvsearth.so")
    for pat in [b"TroopOwner", b"GuardianPlot", b"freeUnits", b"HeroView", b"CharacterView", b"GuardianState"]:
        hits = sorted(set(m.group(0).decode("ascii", "ignore") for m in re.finditer(rb"[A-Za-z0-9_:]*" + pat + rb"[A-Za-z0-9_:]*", so)))
        print(f"=== {pat.decode()} ({len(hits)} hits) ===")
        for h in hits[:25]:
            print(" ", h)
