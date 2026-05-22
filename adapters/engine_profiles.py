"""
Gaia Engine Profiles — 完整引擎配置与已知游戏元数据
"""
from typing import Dict, List, Any

ENGINE_PROFILES: Dict[str, Dict[str, Any]] = {
    "UE4": {
        "full_name": "Unreal Engine 4", "developer": "Epic Games",
        "typical_genres": ["Action", "RPG", "Shooter", "Survival", "Fighting"],
        "signature_files": [".uasset", ".uexp", ".pak", "Engine.ini"],
        "encryption": ["AES-256 PAK encryption"],
        "modding_difficulty": "medium", "modding_approach": ["FModel", "UModel", "UE Viewer"],
        "pros": ["Mature ecosystem", "Blueprint visual scripting", "Large community"],
        "cons": ["Large binary size", "PAK encryption can be tough"],
    },
    "UE5": {
        "full_name": "Unreal Engine 5", "developer": "Epic Games",
        "typical_genres": ["Action RPG", "Open World", "Shooter", "Horror"],
        "signature_files": [".uasset", ".uexp", ".ucas", ".utoc", ".pak"],
        "features": ["Nanite virtualized geometry", "Lumen global illumination", "World Partition"],
        "modding_difficulty": "medium",
        "pros": ["Cutting-edge graphics", "Nanite/Lumen", "World Partition for open worlds"],
        "cons": ["High hardware requirements", "Steeper learning curve"],
    },
    "RE Engine": {
        "full_name": "RE Engine", "developer": "Capcom",
        "typical_genres": ["Action", "Horror", "Survival Horror", "Hack and Slash"],
        "signature_files": ["re_chunk_000.pak", ".pak", ".list"],
        "games_using": ["Devil May Cry 5", "Resident Evil 2/3/4/7/8", "Monster Hunter Rise", "Street Fighter 6"],
        "modding_difficulty": "hard",
        "encryption": ["Custom Capcom DRM", "PAK with custom structure"],
        "pros": ["Excellent performance", "Photorealistic rendering", "Efficient streaming"],
        "cons": ["Proprietary tools", "Hard to mod", "Limited documentation"],
    },
    "Unity": {
        "full_name": "Unity Engine", "developer": "Unity Technologies",
        "typical_genres": ["Indie", "Survival", "Platformer", "Puzzle", "Mobile"],
        "signature_files": ["UnityPlayer.dll", "GameAssembly.dll", "globalgamemanagers", "level0"],
        "scripting_backends": ["Mono", "IL2CPP"],
        "modding_difficulty": "varies",
        "pros": ["Huge indie ecosystem", "Cross-platform", "Asset Store"],
        "cons": ["IL2CPP makes modding harder", "Performance varies", "Fragmented versions"],
    },
    "Godot": {
        "full_name": "Godot Engine", "developer": "Godot Foundation",
        "typical_genres": ["Indie", "Platformer", "2D", "Experimental"],
        "signature_files": [".pck", "project.godot", ".godot", ".import"],
        "scripting": ["GDScript", "C#", "C++ (GDExtension)"],
        "modding_difficulty": "easy",
        "pros": ["Open source", "Lightweight", "Great 2D support"],
        "cons": ["Smaller 3D ecosystem", "Less AAA adoption"],
    },
    "Godot .NET": {
        "full_name": "Godot Engine (.NET Mono)", "developer": "Godot Foundation",
        "signature_files": [".pck", "project.godot", ".dll", ".json"],
        "modding_approach": "Cecil IL injection",
        "modding_difficulty": "medium",
        "pros": ["C# support", "Open source", "Clean architecture"],
        "cons": ["Limited .NET tooling", "Small modding community"],
    },
    "Source 2": {
        "full_name": "Source 2 Engine", "developer": "Valve",
        "signature_files": [".vpk", "gameinfo.gi", "pak01_dir.vpk"],
        "typical_genres": ["FPS", "MOBA", "VR"],
        "modding_difficulty": "easy",
        "pros": ["Official modding tools", "Workshop integration", "Hammer editor"],
        "cons": ["Limited to Valve ecosystem", "Older tooling"],
    },
    "Custom (Holistic)": {
        "full_name": "Custom/Proprietary (Holistic Engine)", "developer": "Various",
        "typical_genres": ["Survival", "RPG", "Sandbox"],
        "modding_difficulty": "unknown",
    },
}

KNOWN_GAMES: Dict[str, Dict] = {
    "sifu": {"genres": ["Action", "Roguelite", "Beat 'em up"], "tags": ["hardcore", "aging", "kung_fu", "mastery"], "year": 2022},
    "valheim": {"genres": ["Survival", "Sandbox", "Action RPG"], "tags": ["procedural", "coop", "atmospheric", "viking"], "year": 2021},
    "it takes two": {"genres": ["Co-op", "Adventure", "Platformer"], "tags": ["split_screen", "emotional", "genre_bending", "game_of_the_year"], "year": 2021},
    "palworld": {"genres": ["Survival", "Monster Collecting", "Automation"], "tags": ["open_world", "factory", "pokemon_like", "gun_combat"], "year": 2024},
    "black myth wukong": {"genres": ["Action RPG", "Soulslike", "Chinese Mythology"], "tags": ["boss_fight", "transformation", "cultural"], "year": 2024},
    "devil may cry 5": {"genres": ["Action", "Hack and Slash", "Stylish Action"], "tags": ["combo", "replayable", "technical"], "year": 2019},
    "grounded": {"genres": ["Survival", "Adventure", "Micro"], "tags": ["insect", "coop", "backyard", "polished"], "year": 2020},
    "enshrouded": {"genres": ["Survival", "Action RPG", "Voxel Building"], "tags": ["voxel", "rpg", "glider", "skill_tree"], "year": 2024},
    "the forest": {"genres": ["Survival", "Horror", "Crafting"], "tags": ["cannibal", "cave", "coop", "base_defense"], "year": 2014},
    "green hell": {"genres": ["Survival", "Simulation", "Psychological"], "tags": ["realistic", "jungle", "body_simulation", "sanity"], "year": 2019},
    "raft": {"genres": ["Survival", "Adventure", "Ocean"], "tags": ["floating", "story", "shark", "crafting"], "year": 2018},
    "7 days to die": {"genres": ["Survival", "Zombie", "Tower Defense"], "tags": ["horde", "voxel", "blood_moon", "crafting"], "year": 2013},
    "icarus": {"genres": ["Survival", "Sci-Fi", "Session"], "tags": ["drop", "harsh", "permanent", "tech"], "year": 2021},
    "chained together": {"genres": ["Co-op", "Physics", "Platformer"], "tags": ["chain", "climbing", "hell", "streamer"], "year": 2024},
    "heave ho": {"genres": ["Physics", "Party", "Co-op"], "tags": ["grab", "hand_drawn", "indie"], "year": 2019},
    "super bunny man": {"genres": ["Physics", "Party", "Platformer"], "tags": ["ragdoll", "jank", "coop_carry"], "year": 2017},
    "pummel party": {"genres": ["Party", "Board Game", "Mini-games"], "tags": ["mario_party_like", "competitive", "couch"], "year": 2018},
    "unspottable": {"genres": ["Party", "Hidden Role", "Local Multiplayer"], "tags": ["blend", "observation", "deduction"], "year": 2020},
    "planet_of_lana": {"genres": ["Platformer", "Puzzle", "Adventure"], "tags": ["hand_drawn", "companion", "atmospheric", "indie"], "year": 2023},
    "climber animals together": {"genres": ["Co-op", "Physics", "Climbing"], "tags": ["animals", "indie"], "year": 2024},
    "soulmask": {"genres": ["Survival", "Action RPG", "Tribe"], "tags": ["mask", "possession", "tribe", "open_world"], "year": 2024},
    "sons of the forest": {"genres": ["Survival", "Horror", "Crafting"], "tags": ["companion", "seasons", "advanced_building"], "year": 2023},
    "scapegoat": {"genres": ["Puzzle", "Narrative", "Psychological"], "tags": ["choice", "dark"], "year": 2024},
    "tmnt splintered fate": {"genres": ["Action", "Roguelite", "Beat 'em up"], "tags": ["hades_like", "coop", "licensed"], "year": 2024},
    "resident evil requiem": {"genres": ["Survival Horror", "Action"], "tags": ["atmospheric", "resource_management", "cinematic"], "year": 2023},
    "fish stick protocol": {"genres": ["Puzzle", "Indie", "Experimental"], "tags": ["physics", "experimental"], "year": 2024},
}


def get_game_meta(game_name: str) -> Dict:
    for key, meta in KNOWN_GAMES.items():
        if key in game_name.lower() or game_name.lower() in key:
            return meta
    return {}

def get_engine_info(engine: str) -> Dict:
    return ENGINE_PROFILES.get(engine, {"full_name": engine, "developer": "Unknown"})

def detect_by_extensions(files: List[str]) -> str:
    scores = {e: 0 for e in ENGINE_PROFILES}
    for f in files:
        fl = f.lower()
        for eng, prof in ENGINE_PROFILES.items():
            for sig in prof.get("signature_files", []):
                if sig.lower() in fl:
                    scores[eng] += 1
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "unknown"

def get_recommended_tools(engine: str) -> List[str]:
    info = ENGINE_PROFILES.get(engine, {})
    return info.get("modding_approach", info.get("signature_files", []))

def list_all_engines() -> List[str]:
    return sorted(ENGINE_PROFILES.keys())

def list_all_known_games() -> List[str]:
    return sorted(KNOWN_GAMES.keys())
