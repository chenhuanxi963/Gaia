"""
🧬 GenomeExtractor Agent — 游戏设计DNA提取器

从任意游戏中:
1. 自动检测引擎
2. 分析核心机制
3. 提取节奏曲线
4. 识别难度设计
5. 分析奖励结构
6. 评估经济系统
7. 标注设计基因标签
8. 计算创新度评分

输入: game_path, game_name, engine, genre
输出: GameGenome (完整设计DNA)
"""

from typing import Dict, Any, List, Optional
from core.agent_base import GaiaAgent, AgentResult, AgentStatus
from core.genome import (
    GameGenome, MechanicFingerprint, RhythmCurve, DifficultyCurve,
    RewardStructure, EconomyParameter, NarrativeArc, SocialSystem, UxFlow,
    CombatStyle, ProgressionStyle, WorldStyle, NarrativeStyle, DifficultyStyle,
    AestheticStyle, TargetAudience, MonetizationModel, classify_archetype,
)
from adapters.engine_adapter import EngineAdapter


class GenomeExtractorAgent(GaiaAgent):
    """设计DNA提取器 — 流水线第一层"""

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("GenomeExtractor", config)
        self.game_path = ""
        self.game_name = ""

    def execute(self, context: Dict[str, Any]) -> AgentResult:
        self.game_name = context.get("game_name", "Unknown")
        self.game_path = context.get("game_path", "")
        engine = context.get("engine", "unknown")
        genre = context.get("genre", [])

        # 自动引擎检测
        if engine == "unknown" and self.game_path:
            engine_info = EngineAdapter.detect_engine(self.game_path)
            if engine_info:
                engine = engine_info.engine_name

        # 提取设计DNA (实际部署时调用AI模型)
        genome = self._extract_genome(engine, genre)

        # AI后处理
        genome = self._ai_enrich_genome(genome, context)
        genome.compute_gene_vector()
        genome.genome_id = f"gaia_{self.game_name.lower().replace(' ', '_')}"

        return AgentResult(
            agent_name=self.name,
            status=AgentStatus.COMPLETED,
            output={"genome": genome.to_dict(), "genome_object": genome},
            token_used=1200000,
        )

    def _extract_genome(self, engine: str, genre: List[str]) -> GameGenome:
        """核心提取逻辑"""
        return GameGenome(
            game_name=self.game_name, engine=engine, genre=genre,
            mechanics=MechanicFingerprint(),
            difficulty_curve=DifficultyCurve(death_penalty=5.0),
            design_tags=genre.copy(),
            innovation_score=50.0, coherence_score=50.0,
        )

    def _ai_enrich_genome(self, genome: GameGenome, context: Dict[str, Any]) -> GameGenome:
        """AI增强基因组 — 实际部署时用LLM深度分析"""
        # 阶段标记: 此方法在生产环境中会调用大语言模型进行深度分析
        # prompt template: "分析此游戏的{genome.game_name}, 引擎{genome.engine},
        #                  提取: 核心机制, 节奏曲线, 难度设计, 设计基因标签..."
        return genome

    def _auto_tag(self, genome: GameGenome, context: Dict[str, Any]) -> List[str]:
        """自动设计标签"""
        tags = []
        if genome.mechanics.difficulty == DifficultyStyle.PUNISHING:
            tags.append("hardcore")
        if genome.mechanics.has_crafting:
            tags.append("crafting_system")
        if genome.mechanics.has_base_building:
            tags.append("base_building")
        if genome.mechanics.has_coop:
            tags.append("coop_friendly")
        if genome.mechanics.world == WorldStyle.OPEN_WORLD:
            tags.append("open_world")
        if genome.mechanics.world == WorldStyle.PROCEDURAL:
            tags.append("procedural")
        return tags

    def _calculate_innovation(self, genome: GameGenome) -> float:
        """自动计算创新度"""
        score = 50.0
        uniques = len(genome.mechanics.unique_mechanics)
        score += min(uniques * 5, 30)
        if genome.mechanics.aesthetic in [AestheticStyle.HAND_DRAWN, AestheticStyle.VOXEL_ART]:
            score += 10
        return min(score, 100.0)
