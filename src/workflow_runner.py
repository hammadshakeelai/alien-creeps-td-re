"""
Alien Creeps TD - End-to-End Modding & Verification Pipeline
Automates: Decompilation -> Level Configuration -> Repackaging -> Emulator Deployment
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

from packager import ModPackager, APKTOOL_CMD, APKSIGNER_CMD, ZIPALIGN_CMD, ADB_CMD
from apk_analyzer import APKAnalyzer
from level_modifier import LevelGenerator


def run_pipeline(base_apk_path: str = "AlienCreeps.apk", target_stage_id: int = 1):
    apk_file = Path(base_apk_path)
    if not apk_file.exists():
        print("=" * 70)
        print(" [!] BASE APK NOT FOUND")
        print("=" * 70)
        print(f"Please place your base Alien Creeps TD APK at:\n  --> {apk_file.resolve()}\n")
        print("You can obtain it by:")
        print(" 1. Installing Alien Creeps TD for free on your phone or emulator from Google Play,")
        print("    then running: adb pull /data/app/.../base.apk AlienCreeps.apk")
        print(" 2. OR copying your downloaded APK/XAPK into this folder.")
        print("=" * 70)
        return False

    print("=" * 70)
    print(" [STAGE 1] Analyzing Base Game Package...")
    print("=" * 70)
    analyzer = APKAnalyzer(str(apk_file))
    analyzer.print_report()

    decompiled_dir = Path("build/aliencreeps_decompiled")
    if decompiled_dir.exists():
        print(f"[*] Cleaning previous decompiled workspace: {decompiled_dir}")
        shutil.rmtree(decompiled_dir)

    print("\n" + "=" * 70)
    print(" [STAGE 2] Decompiling APK via APKTool...")
    print("=" * 70)
    decomp_cmd = [APKTOOL_CMD, "d", str(apk_file), "-o", str(decompiled_dir), "-f"]
    subprocess.run(decomp_cmd, check=True)
    print("[+] Decompilation complete.")

    print("\n" + "=" * 70)
    print(f" [STAGE 3] Configuring Custom Level (Target: Stage {target_stage_id})...")
    print("=" * 70)
    # Generate custom wave data
    custom_stage = LevelGenerator.generate_endless_waves(base_stage_id=target_stage_id, total_waves=15)
    custom_stage_path = Path(f"custom_levels/stage_{target_stage_id}_custom.json")
    custom_stage_path.parent.mkdir(exist_ok=True)
    custom_stage.export_json(str(custom_stage_path))
    print(f"[+] Custom level wave profile generated: {custom_stage_path}")

    # Inspect assets directory in decompiled APK
    assets_dir = decompiled_dir / "assets"
    print(f"[*] Scanning {assets_dir} for level configurations...")
    if assets_dir.exists():
        files = list(assets_dir.glob("**/*"))
        print(f"[+] Found {len(files)} asset files in decompiled package.")

    print("\n" + "=" * 70)
    print(" [STAGE 4] Re-namespacing and Packaging Single Conflict-Free APK...")
    print("=" * 70)
    packager = ModPackager(str(decompiled_dir), output_apk_name="AlienCreeps_CustomLevel1.apk")
    packager.rename_package("com.outplayentertainment.aliencreeps.mod")

    success = packager.build_and_sign(keystore_path="mod.keystore", keystore_pass="password123")
    if not success:
        print("[!] Repackaging failed. See logs above.")
        return False

    print("\n" + "=" * 70)
    print(" [STAGE 5] Emulator Verification Check...")
    print("=" * 70)
    adb_devices = subprocess.run([ADB_CMD, "devices"], capture_output=True, text=True)
    print(adb_devices.stdout)

    if "device\n" in adb_devices.stdout or "\tdevice" in adb_devices.stdout:
        print("[*] Active Android device/emulator detected! Installing custom build...")
        install_res = subprocess.run([ADB_CMD, "install", "-r", "AlienCreeps_CustomLevel1.apk"])
        if install_res.returncode == 0:
            print("[+] SUCCESS! Modded APK installed onto the emulator.")
            print("[*] Launching game...")
            subprocess.run([
                ADB_CMD, "shell", "monkey",
                "-p", "com.outplayentertainment.aliencreeps.mod",
                "-c", "android.intent.category.LAUNCHER", "1"
            ])
    else:
        print("[i] No running emulator detected right now.")
        print("    To launch an emulator, run:")
        print(r'    & "C:\Users\HP\AppData\Local\Android\Sdk\emulator\emulator.exe" -avd Pixel_4_XL')
        print("    Then re-run this script to automatically install and launch!")

    return True


if __name__ == "__main__":
    apk_input = sys.argv[1] if len(sys.argv) > 1 else "AlienCreeps.apk"
    run_pipeline(apk_input)
