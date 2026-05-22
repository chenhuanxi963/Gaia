"""
Gaia — Engine Adapters

统一引擎适配层，将不同游戏引擎的资产结构转换为 Gaia 可理解的输入。
支持: UE4/5, RE Engine, Godot, Unity, Source 2, Custom
"""

import os
from typing import Dict, Any, Optional, List
from dataclasses import dataclass


@dataclass
class EngineInfo:
    """引擎识别结果"""
    engine_name: str
    confidence: float  # 0-1
    signatures: List[str]
    game_path: str


class EngineAdapter:
    """引擎适配器基类"""
    
    ENGINE_SIGNATURES: Dict[str, List[str]] = {
        "UE4": [".uasset", ".uexp", ".pak"],
        "UE5": [".uasset", ".uexp", ".pak", ".ucas", ".utoc"],
        "RE Engine": [".pak", ".list"],
        "Godot": [".pck", ".godot", "project.godot"],
        "Godot .NET": [".pck", ".godot", ".dll", "project.godot"],
        "Unity": ["UnityPlayer.dll", "GameAssembly.dll", "globalgamemanagers"],
        "Unity IL2CPP": ["GameAssembly.dll", "il2cpp_data"],
        "Source 2": [".vpk", "gameinfo.gi"],
    }
    
    @classmethod
    def detect_engine(cls, game_path: str) -> Optional[EngineInfo]:
        """检测游戏引擎"""
        if not os.path.exists(game_path):
            return None
        
        best_match = None
        best_score = 0
        
        for engine, signatures in cls.ENGINE_SIGNATURES.items():
            score = 0
            found_sigs = []
            
            for sig in signatures:
                # 检查文件名匹配
                for root, _, files in os.walk(game_path):
                    for f in files:
                        if sig in f:
                            score += 1
                            found_sigs.append(sig)
                            break
                    if score > 0:
                        break
            
            if score > best_score:
                best_score = score
                confidence = min(score / len(signatures), 1.0)
                best_match = EngineInfo(
                    engine_name=engine,
                    confidence=confidence,
                    signatures=found_sigs,
                    game_path=game_path,
                )
        
        return best_match
    
    @classmethod
    def list_games(cls, root_dir: str) -> List[Dict[str, Any]]:
        """列出目录下所有游戏及引擎识别"""
        games = []
        
        if not os.path.exists(root_dir):
            return games
        
        for entry in os.listdir(root_dir):
            game_path = os.path.join(root_dir, entry)
            if not os.path.isdir(game_path):
                continue
            
            engine_info = cls.detect_engine(game_path)
            games.append({
                "name": entry,
                "path": game_path,
                "engine": engine_info.engine_name if engine_info else "unknown",
                "confidence": engine_info.confidence if engine_info else 0,
            })
        
        return sorted(games, key=lambda g: g["name"])


def scan_game_library(directories: List[str]) -> List[Dict[str, Any]]:
    """扫描所有游戏目录"""
    all_games = []
    for d in directories:
        all_games.extend(EngineAdapter.list_games(d))
    return all_games
