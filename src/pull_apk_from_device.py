"""
Alien Creeps TD - Device APK Extractor
Extracts the installed Alien Creeps TD APK from a connected Android device or emulator via ADB.
"""

import os
import sys
import subprocess
from pathlib import Path

ADB_CMD = r"C:\Users\HP\AppData\Local\Android\Sdk\platform-tools\adb.exe"
PACKAGE_NAME = "com.outplayentertainment.aliencreeps"


def pull_apk(output_path: str = "AlienCreeps.apk"):
    adb_bin = ADB_CMD if os.path.exists(ADB_CMD) else "adb"

    print("=" * 65)
    print("      ALIEN CREEPS TD - ADB APK EXTRACTOR")
    print("=" * 65)

    # 1. Check connected devices
    print("[*] Checking connected devices / emulators...")
    res = subprocess.run([adb_bin, "devices"], capture_output=True, text=True)
    lines = [line.strip() for line in res.stdout.strip().split("\n")[1:] if line.strip()]

    if not lines or all("device" not in line for line in lines):
        print("[!] No active Android device or emulator found.")
        print("    Please connect a phone via USB (with USB debugging enabled)")
        print("    OR start an Android Virtual Device from Android Studio:")
        print(r'    & "C:\Users\HP\AppData\Local\Android\Sdk\emulator\emulator.exe" -avd Pixel_4_XL')
        return False

    print(f"[+] Found device(s): {lines}")

    # 2. Query package path on device
    print(f"[*] Querying package path for '{PACKAGE_NAME}'...")
    path_res = subprocess.run(
        [adb_bin, "shell", f"pm path {PACKAGE_NAME}"],
        capture_output=True,
        text=True
    )

    raw_output = path_res.stdout.strip()
    if not raw_output or "package:" not in raw_output:
        print(f"[!] Alien Creeps TD is not installed on the connected device.")
        print(f"    Please install it for free from Google Play on the device first,")
        print(f"    then re-run this script.")
        return False

    # Extract base apk path
    apk_remote_path = None
    for line in raw_output.splitlines():
        if line.startswith("package:") and "base.apk" in line:
            apk_remote_path = line.replace("package:", "").strip()
            break

    if not apk_remote_path:
        # Fallback to the first line
        apk_remote_path = raw_output.splitlines()[0].replace("package:", "").strip()

    print(f"[+] Found APK on device: {apk_remote_path}")

    # 3. Pull APK to host
    print(f"[*] Pulling APK to {output_path}...")
    pull_res = subprocess.run([adb_bin, "pull", apk_remote_path, output_path])

    if pull_res.returncode == 0 and os.path.exists(output_path):
        size_mb = round(os.path.getsize(output_path) / (1024 * 1024), 2)
        print(f"[+] SUCCESS! Extracted base APK: {output_path} ({size_mb} MB)")
        return True
    else:
        print("[!] Failed to pull APK from device.")
        return False


if __name__ == "__main__":
    out_file = sys.argv[1] if len(sys.argv) > 1 else "AlienCreeps.apk"
    pull_apk(out_file)
