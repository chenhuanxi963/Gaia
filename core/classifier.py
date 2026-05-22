"""
Gaia Game Classifier — 自动游戏分类引擎

基于设计DNA自动:
- 分类到设计原型
- 推断游戏类型
- 建议设计标签
- 识别设计血统
"""
from typing import Dict, List, Any, Tuple, Optional
from collections import defaultdict
from core.genome import GameGenome, DESIGN_ARCHETYPES, classify_archetype
from core.genome import (
    CombatStyle, ProgressionStyle, WorldStyle, NarrativeStyle,
    DifficultyStyle, AestheticStyle,
)


class GameClassifier:
    """游戏分类器"""
    
    # 机制→类型映射
    MECHANIC_TO_GENRE = {
        CombatStyle.REALTIME_ACTION: ["Action", "Action RPG"],
        CombatStyle.TURN_BASED: ["RPG", "Strategy"],
        CombatStyle.TACTICAL: ["Tactical RPG", "Strategy"],
        CombatStyle.SHOOTER: ["Shooter", "Action"],
        CombatStyle.FIGHTING: ["Fighting", "Beat 'em up"],
        CombatStyle.STEALTH: ["Stealth", "Action"],
        WorldStyle.OPEN_WORLD: ["Open World", "Sandbox"],
        WorldStyle.PROCEDURAL: ["Roguelike", "Roguelite"],
        WorldStyle.METROIDVANIA: ["Metroidvania", "Action Adventure"],
        WorldStyle.VOXEL: ["Sandbox", "Survival"],
        DifficultyStyle.PUNISHING: ["Soulslike", "Hardcore"],
        ProgressionStyle.ROGUELIKE_RUN: ["Roguelite", "Roguelike"],
        NarrativeStyle.FRAGMENTED: ["Soulslike", "Mystery"],
        NarrativeStyle.CINEMATIC: ["Action Adventure", "RPG"],
    }
    
    # 标签→子类型
    TAG_TO_SUBGENRE = {
        "survival": "Survival",
        "crafting": "Crafting",
        "horror": "Horror",
        "coop": "Co-op",
        "competitive": "PvP",
        "automation": "Automation",
        "building": "Base Building",
        "farming": "Farming Sim",
        "exploration": "Exploration",
        "puzzle": "Puzzle",
        "story": "Story Rich",
        "physics": "Physics",
        "comedy": "Comedy",
        "atmospheric": "Atmospheric",
        "indie": "Indie",
        "roguelite": "Roguelite",
        "metroidvania": "Metroidvania",
        "soulslike": "Soulslike",
        "bullet_hell": "Bullet Hell",
        "deck_builder": "Deck Builder",
    }
    
    def __init__(self):
        self.classification_history: List[Dict] = []
    
    def classify(self, genome: GameGenome) -> Dict[str, Any]:
        """分类单个基因组"""
        # 1. 推断类型
        inferred_genres = self._infer_genres(genome)
        
        # 2. 推断子类型
        inferred_subgenres = self._infer_subgenres(genome)
        
        # 3. 匹配设计原型
        archetypes = classify_archetype(genome)
        
        # 4. 建议标签
        suggested_tags = self._suggest_tags(genome)
        
        # 5. 血统分析
        lineage = self._analyze_lineage(genome)
        
        result = {
            "game": genome.game_name,
            "existing_genres": genome.genre,
            "inferred_genres": inferred_genres,
            "inferred_subgenres": inferred_subgenres,
            "archetypes": archetypes,
            "suggested_tags": suggested_tags,
            "lineage": lineage,
            "confidence": self._classification_confidence(genome, inferred_genres),
        }
        
        self.classification_history.append(result)
        return result
    
    def _infer_genres(self, genome: GameGenome) -> List[str]:
        """从机制推断类型"""
        genres = defaultdict(float)
        m = genome.mechanics
        
        for style_enum, genre_list in self.MECHANIC_TO_GENRE.items():
            for attr_name in ['combat', 'progression', 'world', 'narrative', 'difficulty']:
                if hasattr(m, attr_name) and getattr(m, attr_name) == style_enum:
                    for g in genre_list:
                        genres[g] += 1.0
        
        # 布尔特征
        if m.has_crafting:
            genres["Crafting"] += 1.5
            genres["Survival"] += 1.0
        if m.has_base_building:
            genres["Base Building"] += 1.5
            genres["Survival"] += 1.0
        if m.has_coop:
            genres["Co-op"] += 2.0
        if m.has_pvp:
            genres["PvP"] += 1.5
        if m.has_stealth:
            genres["Stealth"] += 1.5
        if m.has_parkour:
            genres["Platformer"] += 1.0
        if m.has_permadeath:
            genres["Roguelike"] += 2.0
        
        return [g for g, s in sorted(genres.items(), key=lambda x: -x[1])[:5]]
    
    def _infer_subgenres(self, genome: GameGenome) -> List[str]:
        """从标签推断子类型"""
        subgenres = []
        for tag in genome.design_tags:
            tag_lower = tag.lower()
            for key, value in self.TAG_TO_SUBGENRE.items():
                if key in tag_lower and value not in subgenres:
                    subgenres.append(value)
        return subgenres[:5]
    
    def _suggest_tags(self, genome: GameGenome) -> List[str]:
        """建议缺失的设计标签"""
        suggestions = []
        
        # 基于机制推断
        m = genome.mechanics
        if m.has_crafting and "crafting_system" not in genome.design_tags:
            suggestions.append("crafting_system")
        if m.has_base_building and "base_building" not in genome.design_tags:
            suggestions.append("base_building")
        if m.has_coop and "coop" not in genome.design_tags:
            suggestions.append("coop_friendly")
        if m.has_permadeath and "permadeath" not in genome.design_tags:
            suggestions.append("permadeath")
        if m.has_stealth and "stealth_mechanics" not in genome.design_tags:
            suggestions.append("stealth_mechanics")
        if m.difficulty == DifficultyStyle.PUNISHING and "hardcore" not in genome.design_tags:
            suggestions.append("hardcore")
        if m.world == WorldStyle.OPEN_WORLD and "open_world" not in genome.design_tags:
            suggestions.append("open_world")
        
        return suggestions
    
    def _analyze_lineage(self, genome: GameGenome) -> Dict[str, Any]:
        """分析设计血统"""
        lineage = {"primary_influences": [], "secondary_influences": [], "era": ""}
        
        year = genome.release_year
        if year < 2010: lineage["era"] = "classic"
        elif year < 2015: lineage["era"] = "early_modern"
        elif year < 2020: lineage["era"] = "modern"
        else: lineage["era"] = "contemporary"
        
        if "soulslike" in [t.lower() for t in genome.design_tags]:
            lineage["primary_influences"].append("Demon's Souls / Dark Souls (FromSoftware)")
        if "roguelite" in [t.lower() for t in genome.design_tags]:
            lineage["primary_influences"].append("Rogue / NetHack / Spelunky / Hades")
        if "survival" in [t.lower() for t in genome.design_tags]:
            lineage["primary_influences"].append("Minecraft / DayZ / Rust")
        if "crafting" in [t.lower() for t in genome.design_tags]:
            lineage["secondary_influences"].append("Minecraft crafting paradigm")
        
        return lineage
    
    def _classification_confidence(self, genome: GameGenome, inferred: List[str]) -> float:
        """分类置信度"""
        if not genome.genre:
            return 0.5
        overlap = len(set(genome.genre) & set(inferred))
        if len(genome.genre) > 0:
            match_rate = overlap / len(genome.genre)
        else:
            match_rate = 0.5
        return min(0.95, 0.5 + match_rate * 0.5)
    
    def batch_classify(self, genomes: List[GameGenome]) -> List[Dict]:
        return [self.classify(g) for g in genomes]
    
    def classification_report(self, genomes: List[GameGenome]) -> str:
        """生成分类报告"""
        results = self.batch_classify(genomes)
        lines = ["🎯 Game Classification Report", "=" * 60]
        
        for r in results:
            lines.append(f"\n  📌 {r['game']}")
            lines.append(f"     Genres: {', '.join(r['inferred_genres'][:3])}")
            lines.append(f"     Subgenres: {', '.join(r['inferred_subgenres'][:3])}")
            lines.append(f"     Archetypes: {', '.join(r['archetypes']) if r['archetypes'] else 'mixed'}")
            lines.append(f"     Confidence: {r['confidence']:.1%}")
            if r['suggested_tags']:
                lines.append(f"     💡 Suggest tags: {', '.join(r['suggested_tags'][:5])}")
        
        return "\n".join(lines)

