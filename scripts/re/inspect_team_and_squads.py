import zipfile
import json
import re

def dec(b):
    n = len(b)
    return json.loads(bytes((b[i] - (n + 1 + i)) & 0xFF for i in range(n)).decode("utf-8").rstrip("\x00 \r\n"))

with zipfile.ZipFile("build/proper_merged.apk") as z:
    # Check PsykerTroop & PsykerTroopSquad & ReinforcementSquad in Guardians/Objects/Troops!
    for fn in ("assets/DataSecure/Guardians.objdef", "assets/DataSecure/Objects.objdef", "assets/DataSecure/Troops.objdef"):
        d = dec(z.read(fn))
        for o in d.get("objects", []):
            if any(k in o["name"] for k in ("PsykerTroop", "Reinforcement", "Squad", "mine_layer")):
                print(f"=== {fn} :: {o['name']} ===")
                print(json.dumps(o, indent=2)[:900])

    # Check if there are any other files mentioning "team" in DataSecure
    print("\n=== team values in objdef files ===")
    for fn in ("assets/DataSecure/Troops.objdef", "assets/DataSecure/Guardians.objdef", "assets/DataSecure/Towers.objdef", "assets/DataSecure/Objects.objdef"):
        d = dec(z.read(fn))
        teams = set()
        for m in re.finditer(r'"team"\s*:\s*[^,}\]]+', json.dumps(d)):
            teams.add(m.group(0))
        print(f"  {fn}: {sorted(teams)}")
