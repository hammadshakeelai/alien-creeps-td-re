"""
Alien Creeps TD - Level & Wave Configuration Modding Engine
Generates, parses, and modifies level wave tables, creep spawns, and custom challenge maps.
"""

import json
from typing import List, Dict, Any
from pathlib import Path


# Known Alien Creeps TD enemy archetype identifiers
ENEMY_ARCHETYPES = {
    101: "Scout Creep (Light / Fast)",
    102: "Trooper Creep (Standard Infantry)",
    103: "Armored Brute (High HP / Slow)",
    104: "Shielded Specialist (Energy Shield)",
    105: "Swarmer (Fast low-HP cluster)",
    106: "Aerial Drone (Flying / Bypasses Ground Sockets)",
    107: "Heavy Gunner (Ranged creep)",
    108: "Colossus Boss (Massive HP / Stun Abilities)",
}

# Tower archetype identifiers
TOWER_ARCHETYPES = {
    "infantry": "Infantry Barracks (Soldiers / Blockers)",
    "laser": "Laser Cannon (Single-target sustained DPS)",
    "rocket": "Rocket Launcher (Splash / Anti-cluster)",
    "tesla": "Tesla Tower (Chain electricity / Stun)",
}


class LevelStageConfig:
    def __init__(self, stage_id: int, stage_name: str, map_id: str, starting_cash: int = 1500, starting_health: int = 20):
        self.stage_id = stage_id
        self.stage_name = stage_name
        self.map_id = map_id
        self.starting_cash = starting_cash
        self.starting_health = starting_health
        self.waves: List[Dict[str, Any]] = []

    def add_wave(self, wave_index: int, delay_seconds: float, creeps: List[Dict[str, Any]]):
        """
        creeps: list of dicts: {"creep_id": 101, "count": 10, "interval": 0.8, "path_index": 0}
        """
        self.waves.append({
            "wave_number": wave_index,
            "delay_before_start": delay_seconds,
            "creeps": creeps
        })

    def export_json(self, file_path: str):
        data = {
            "stage_id": self.stage_id,
            "stage_name": self.stage_name,
            "map_id": self.map_id,
            "starting_cash": self.starting_cash,
            "starting_health": self.starting_health,
            "total_waves": len(self.waves),
            "waves": self.waves
        }
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        print(f"[+] Exported stage configuration to {file_path}")

    @classmethod
    def from_json(cls, file_path: str):
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        stage = cls(
            stage_id=data["stage_id"],
            stage_name=data["stage_name"],
            map_id=data["map_id"],
            starting_cash=data.get("starting_cash", 1500),
            starting_health=data.get("starting_health", 20)
        )
        stage.waves = data.get("waves", [])
        return stage


class LevelGenerator:
    """
    Utility to procedurally author extended levels and nightmare waves
    """

    @staticmethod
    def generate_endless_waves(base_stage_id: int, total_waves: int = 30) -> LevelStageConfig:
        stage = LevelStageConfig(
            stage_id=base_stage_id,
            stage_name=f"Custom Level {base_stage_id} - Extreme Survival",
            map_id="map_arena_03",
            starting_cash=2500,
            starting_health=30
        )

        for w in range(1, total_waves + 1):
            multiplier = 1.0 + (w * 0.15)
            creeps = []

            # Early waves: scouts and troopers
            if w <= 5:
                creeps.append({"creep_id": 101, "count": int(8 * multiplier), "interval": 0.7, "path_index": 0})
                creeps.append({"creep_id": 102, "count": int(5 * multiplier), "interval": 1.0, "path_index": 0})
            # Mid waves: armored brutes and aerial drones
            elif w <= 15:
                creeps.append({"creep_id": 102, "count": int(10 * multiplier), "interval": 0.6, "path_index": 0})
                creeps.append({"creep_id": 103, "count": int(3 * multiplier), "interval": 1.8, "path_index": 1})
                creeps.append({"creep_id": 106, "count": int(6 * multiplier), "interval": 1.2, "path_index": 0})
            # High waves: colossus bosses and mixed swarms
            else:
                creeps.append({"creep_id": 105, "count": int(20 * multiplier), "interval": 0.3, "path_index": 0})
                creeps.append({"creep_id": 104, "count": int(6 * multiplier), "interval": 1.0, "path_index": 1})
                creeps.append({"creep_id": 108, "count": max(1, int((w - 15) / 3)), "interval": 5.0, "path_index": 0})

            stage.add_wave(
                wave_index=w,
                delay_seconds=max(3.0, 10.0 - (w * 0.2)),
                creeps=creeps
            )

        return stage


if __name__ == "__main__":
    out_dir = Path("custom_levels")
    out_dir.mkdir(exist_ok=True)

    # Generate custom Level 51 (The first custom post-game level)
    custom_51 = LevelGenerator.generate_endless_waves(base_stage_id=51, total_waves=25)
    custom_51.export_json(str(out_dir / "stage_51_custom_waves.json"))
