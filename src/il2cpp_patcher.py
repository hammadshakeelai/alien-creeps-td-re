"""
Alien Creeps TD - IL2CPP Native Binary Patcher
Safely patches libil2cpp.so functions (ARM64 / ARMv7) using exact bytecode instructions.
Used for: Unlock All Heroes, Unlock All Levels, Unlimited Currencies, God Mode.
"""

import os
import sys
import shutil
import json
import hashlib
from pathlib import Path

# Common ARM Bytecodes
BYTECODES = {
    "arm64": {
        # MOV W0, #1 ; RET
        "return_true": bytes.fromhex("200080D2C0035FD6"),
        # MOV W0, #0 ; RET
        "return_false": bytes.fromhex("000080D2C0035FD6"),
        # NOP (4 bytes)
        "nop": bytes.fromhex("1F2003D5"),
        # RET (4 bytes)
        "ret": bytes.fromhex("C0035FD6"),
        # MOVZ W0, #0xFFFF ; MOVK W0, #0x7FFF, LSL #16 ; RET (Returns 0x7FFFFFFF max 32-bit signed int)
        "return_max_int": bytes.fromhex("E0FFE152E0FFFA72C0035FD6"),
    },
    "armv7": {
        # MOVS R0, #1 ; BX LR (Thumb mode)
        "return_true_thumb": bytes.fromhex("01207047"),
        # MOVS R0, #0 ; BX LR (Thumb mode)
        "return_false_thumb": bytes.fromhex("00207047"),
        # NOP ; NOP (Thumb mode)
        "nop_thumb": bytes.fromhex("00BF00BF"),
    }
}


class IL2CPPPatcher:
    def __init__(self, so_path: str, arch: str = "arm64"):
        self.so_path = Path(so_path)
        self.arch = arch.lower()
        if not self.so_path.exists():
            raise FileNotFoundError(f"File not found: {so_path}")

        if self.arch not in ["arm64", "armv7"]:
            raise ValueError("Supported architectures: 'arm64' or 'armv7'")

        self.backup_path = self.so_path.with_suffix(".so.bak")
        self.patch_log = []

    def create_backup(self):
        if not self.backup_path.exists():
            shutil.copy2(self.so_path, self.backup_path)
            print(f"[+] Backup created: {self.backup_path.name}")
        else:
            print(f"[*] Backup already exists: {self.backup_path.name}")

    def apply_patch(self, offset_hex: str, patch_type: str, custom_bytes: bytes = None, description: str = ""):
        """
        Applies a patch at a specific virtual address / file offset.
        offset_hex: e.g. "0x1A2B3C" or "1A2B3C"
        patch_type: 'return_true', 'return_false', 'return_max_int', 'nop', 'ret', or 'custom'
        """
        offset = int(offset_hex, 16) if isinstance(offset_hex, str) else offset_hex

        if patch_type == "custom":
            if not custom_bytes:
                raise ValueError("custom_bytes must be provided when patch_type is 'custom'")
            patch_data = custom_bytes
        else:
            if patch_type not in BYTECODES[self.arch]:
                raise ValueError(f"Unknown patch type '{patch_type}' for {self.arch}")
            patch_data = BYTECODES[self.arch][patch_type]

        file_size = self.so_path.stat().st_size
        if offset + len(patch_data) > file_size:
            raise ValueError(f"Offset 0x{offset:X} exceeds file size ({file_size} bytes)")

        # Read original bytes before overwriting
        with open(self.so_path, "r+b") as f:
            f.seek(offset)
            original_bytes = f.read(len(patch_data))
            f.seek(offset)
            f.write(patch_data)

        entry = {
            "offset": f"0x{offset:08X}",
            "patch_type": patch_type,
            "description": description,
            "original_hex": original_bytes.hex().upper(),
            "patched_hex": patch_data.hex().upper(),
        }
        self.patch_log.append(entry)
        print(f"[+] Patched {description} @ 0x{offset:08X}: {entry['original_hex']} -> {entry['patched_hex']}")

    def save_log(self, output_json: str = "patch_log.json"):
        with open(output_json, "w") as f:
            json.dump(self.patch_log, f, indent=4)
        print(f"[+] Patch manifest saved to {output_json}")


def example_profile_patch(patcher: IL2CPPPatcher, dump_offsets: dict):
    """
    Applies standard Alien Creeps TD cheats using an offsets dictionary generated from dump.cs
    """
    patcher.create_backup()

    # 1. Unlock All Heroes
    if "IsHeroUnlocked" in dump_offsets:
        patcher.apply_patch(
            dump_offsets["IsHeroUnlocked"],
            "return_true",
            description="HeroManager.IsHeroUnlocked -> return true"
        )

    # 2. Unlock All Levels (Campaign, Spec Ops, Veteran)
    if "IsLevelUnlocked" in dump_offsets:
        patcher.apply_patch(
            dump_offsets["IsLevelUnlocked"],
            "return_true",
            description="LevelManager.IsLevelUnlocked -> return true"
        )

    # 3. Unlimited Gems Bypass
    if "HasSufficientGems" in dump_offsets:
        patcher.apply_patch(
            dump_offsets["HasSufficientGems"],
            "return_true",
            description="PlayerProfile.HasSufficientGems -> return true"
        )

    # 4. Unlimited Coins Bypass
    if "HasSufficientCoins" in dump_offsets:
        patcher.apply_patch(
            dump_offsets["HasSufficientCoins"],
            "return_true",
            description="PlayerProfile.HasSufficientCoins -> return true"
        )

    patcher.save_log()


if __name__ == "__main__":
    print("Alien Creeps TD - IL2CPP Native Binary Patcher initialized.")
    print("Pass libil2cpp.so and offsets from Il2CppDumper to apply targeted bytecode modifications.")
