"""
Alien Creeps TD - Single Package Builder & Signer
Automates repackaging, package renaming (conflict-free dual install), alignment, and v2/v3 signing.
"""

import os
import sys
import shutil
import subprocess
import re
from pathlib import Path


import os
import sys
import shutil
import subprocess
import re
from pathlib import Path

# Auto-detected local tool paths
APKTOOL_CMD = r"C:\tools\apktool\apktool.bat"
APKSIGNER_CMD = r"C:\Users\HP\AppData\Local\Android\Sdk\build-tools\35.0.0\apksigner.bat"
ZIPALIGN_CMD = r"C:\Users\HP\AppData\Local\Android\Sdk\build-tools\35.0.0\zipalign.exe"
ADB_CMD = r"C:\Users\HP\AppData\Local\Android\Sdk\platform-tools\adb.exe"


class ModPackager:
    def __init__(self, decompiled_dir: str, output_apk_name: str = "AlienCreeps_Modded.apk"):
        self.decompiled_dir = Path(decompiled_dir)
        self.output_apk = Path(output_apk_name)
        if not self.decompiled_dir.exists():
            raise FileNotFoundError(f"Decompiled directory not found: {decompiled_dir}")

    def rename_package(self, new_package_name: str = "com.outplayentertainment.aliencreeps.mod"):
        """
        Renames package in AndroidManifest.xml so it can be installed alongside
        the original play store version with zero signature or package collisions.
        """
        manifest_path = self.decompiled_dir / "AndroidManifest.xml"
        if not manifest_path.exists():
            print(f"[!] Warning: AndroidManifest.xml not found in {self.decompiled_dir}")
            return False

        with open(manifest_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Update package attribute
        updated_content = re.sub(
            r'package="com\.outplayentertainment\.aliencreeps(\.[a-zA-Z0-9_]+)?"',
            f'package="{new_package_name}"',
            content
        )

        with open(manifest_path, "w", encoding="utf-8") as f:
            f.write(updated_content)

        print(f"[+] Re-namespaced package to '{new_package_name}' for conflict-free installation.")
        return True

    def replace_libil2cpp(self, patched_so_path: str, arch: str = "arm64-v8a"):
        """
        Injects the patched libil2cpp.so into the decompiled tree
        """
        target_dir = self.decompiled_dir / "lib" / arch
        target_dir.mkdir(parents=True, exist_ok=True)
        target_file = target_dir / "libil2cpp.so"

        shutil.copy2(patched_so_path, target_file)
        print(f"[+] Replaced {target_file} with patched binary.")

    def build_and_sign(self, keystore_path: str = "mod.keystore", keystore_pass: str = "password123"):
        """
        Rebuilds APK via apktool, aligns via zipalign, and signs with apksigner
        """
        unsigned_apk = self.decompiled_dir.parent / "temp_unsigned.apk"
        aligned_apk = self.decompiled_dir.parent / "temp_aligned.apk"

        apktool_bin = APKTOOL_CMD if os.path.exists(APKTOOL_CMD) else "apktool"
        print(f"[*] Rebuilding APK with {apktool_bin}...")
        build_cmd = [apktool_bin, "b", str(self.decompiled_dir), "-o", str(unsigned_apk)]
        try:
            subprocess.run(build_cmd, check=True)
            print("[+] APK recompiled successfully.")
        except Exception as e:
            print(f"[!] Error building APK: {e}")
            return False

        # Generate keystore if missing
        if not os.path.exists(keystore_path):
            print("[*] Generating custom signing keystore...")
            gen_cmd = [
                "keytool", "-genkey", "-v",
                "-keystore", keystore_path,
                "-alias", "modkey",
                "-keyalg", "RSA",
                "-keysize", "2048",
                "-validity", "10000",
                "-storepass", keystore_pass,
                "-keypass", keystore_pass,
                "-dname", "CN=AlienCreepsMod, OU=Gaming, O=ModCommunity, C=US"
            ]
            try:
                subprocess.run(gen_cmd, check=True)
                print(f"[+] Generated keystore: {keystore_path}")
            except Exception as e:
                print(f"[!] Keystore generation failed: {e}")

        # Zipalign
        zipalign_bin = ZIPALIGN_CMD if os.path.exists(ZIPALIGN_CMD) else "zipalign"
        if os.path.exists(zipalign_bin):
            print(f"[*] Running zipalign...")
            if aligned_apk.exists():
                aligned_apk.unlink()
            align_cmd = [zipalign_bin, "-p", "-f", "4", str(unsigned_apk), str(aligned_apk)]
            try:
                subprocess.run(align_cmd, check=True)
                apk_to_sign = aligned_apk
            except Exception as e:
                print(f"[!] Zipalign warning: {e}, falling back to unaligned")
                apk_to_sign = unsigned_apk
        else:
            apk_to_sign = unsigned_apk

        # Apksigner (disable v4 signing so adb does not perform broken incremental installs)
        apksigner_bin = APKSIGNER_CMD if os.path.exists(APKSIGNER_CMD) else "apksigner"
        print(f"[*] Signing APK with {apksigner_bin}...")
        sign_cmd = [
            apksigner_bin, "sign",
            "--v4-signing-enabled", "false",
            "--ks", keystore_path,
            "--ks-pass", f"pass:{keystore_pass}",
            "--ks-key-alias", "modkey",
            "--key-pass", f"pass:{keystore_pass}",
            "--out", str(self.output_apk),
            str(apk_to_sign)
        ]
        try:
            subprocess.run(sign_cmd, check=True)
            print(f"[+] Standalone modded APK ready: {self.output_apk}")
            if unsigned_apk.exists():
                unsigned_apk.unlink()
            if aligned_apk.exists():
                aligned_apk.unlink()
            return True
        except Exception as e:
            print(f"[!] Signing failed: {e}")
            return False


def install_on_emulator(apk_path: str = "AlienCreeps_Modded.apk"):
    """
    Installs the modded APK directly onto any connected Android emulator or device
    """
    adb_bin = ADB_CMD if os.path.exists(ADB_CMD) else "adb"
    print(f"[*] Deploying {apk_path} to emulator/device via {adb_bin}...")
    cmd = [adb_bin, "install", "-r", apk_path]
    res = subprocess.run(cmd)
    return res.returncode == 0


if __name__ == "__main__":
    print("Alien Creeps TD Mod Packager ready.")
