"""
Alien Creeps TD - APK Analyzer & Inspection Tool
Analyzes APK/XAPK structure, detects Unity version, IL2CPP files, assets, and permissions.
"""

import os
import sys
import zipfile
import re
import hashlib
from pathlib import Path


class APKAnalyzer:
    def __init__(self, apk_path: str):
        self.apk_path = Path(apk_path)
        if not self.apk_path.exists():
            raise FileNotFoundError(f"APK file not found: {apk_path}")

    def compute_sha256(self) -> str:
        sha256 = hashlib.sha256()
        with open(self.apk_path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    def inspect(self) -> dict:
        results = {
            "file_name": self.apk_path.name,
            "file_size_mb": round(self.apk_path.stat().st_size / (1024 * 1024), 2),
            "sha256": self.compute_sha256(),
            "is_unity": False,
            "unity_version": "Unknown",
            "is_il2cpp": False,
            "architectures": [],
            "metadata_present": False,
            "has_assetbundles": False,
            "il2cpp_so_paths": [],
            "metadata_path": None,
            "asset_bundle_count": 0,
        }

        with zipfile.ZipFile(self.apk_path, "r") as z:
            file_list = z.namelist()

            # Check architectures and libil2cpp
            for name in file_list:
                if "libil2cpp.so" in name:
                    results["is_il2cpp"] = True
                    results["il2cpp_so_paths"].append(name)
                    arch = name.split("/")[1] if len(name.split("/")) > 2 else "unknown"
                    if arch not in results["architectures"]:
                        results["architectures"].append(arch)

                if "global-metadata.dat" in name:
                    results["metadata_present"] = True
                    results["metadata_path"] = name

                if name.startswith("assets/bin/Data/") or "libunity.so" in name:
                    results["is_unity"] = True

                if name.endswith(".bundle") or name.endswith(".ab") or "/assets/bin/Data/data.unity3d" in name:
                    results["has_assetbundles"] = True
                    results["asset_bundle_count"] += 1

            # Detect Unity version string
            for candidate in ["assets/bin/Data/unity default resources", "assets/bin/Data/sharedassets0.assets"]:
                if candidate in file_list:
                    try:
                        raw_data = z.read(candidate)[:2048]
                        match = re.search(rb"\b(20\d{2}\.\d+\.\d+[a-z0-9]+)\b", raw_data)
                        if match:
                            results["unity_version"] = match.group(1).decode("utf-8", errors="ignore")
                            results["is_unity"] = True
                            break
                    except Exception:
                        pass

        return results

    def print_report(self):
        info = self.inspect()
        print("=" * 60)
        print("        ALIEN CREEPS TD - APK ANALYSIS REPORT")
        print("=" * 60)
        print(f"File Name:        {info['file_name']}")
        print(f"File Size:        {info['file_size_mb']} MB")
        print(f"SHA-256:          {info['sha256']}")
        print(f"Engine Detected:  {'Unity Engine' if info['is_unity'] else 'Non-Unity / Custom'}")
        print(f"Unity Version:    {info['unity_version']}")
        print(f"Scripting Backend:{'IL2CPP (Native C++)' if info['is_il2cpp'] else 'Mono (.NET DLLs)'}")
        print(f"Architectures:    {', '.join(info['architectures']) if info['architectures'] else 'None'}")
        print(f"Metadata Status:  {'Found (global-metadata.dat)' if info['metadata_present'] else 'Not Found'}")
        print(f"AssetBundles:     {'Yes' if info['has_assetbundles'] else 'No'} ({info['asset_bundle_count']} bundle files found)")
        print("=" * 60)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python apk_analyzer.py <path_to_alien_creeps.apk>")
    else:
        analyzer = APKAnalyzer(sys.argv[1])
        analyzer.print_report()
