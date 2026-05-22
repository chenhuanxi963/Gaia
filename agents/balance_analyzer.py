"""
⚖️ BalanceAnalyzer Agent — 数值平衡分析器

分析:
1. 难度曲线特征 (峰值/斜率/方差/挫败感指数)
2. 经济系统健康度 (通胀压力/回收效率/稀缺度)
3. 成长曲线平衡 (Boss门控/进度节奏)
4. 数值设计反模式
"""

from typing import Dict, Any, List
import math
from core.agent_base import GaiaAgent, AgentResult, AgentStatus
from core.genome import GameGenome


class BalanceAnalyzerAgent(GaiaAgent):
    """数值平衡分析器 — 流水线第三层(并行)"""

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("BalanceAnalyzer", config)

    def execute(self, context: Dict[str, Any]) -> AgentResult:
        genomes: List[GameGenome] = context.get("genomes", [])
        if not genomes:
            return AgentResult(agent_name=self.name, status=AgentStatus.FAILED, error="No genomes")

        analyses = []
        for g in genomes:
            dc = g.difficulty_curve
            curve = dc.curve if dc.curve else [50] * 10
            analysis = {
                "game": g.game_name,
                "max_difficulty": max(curve),
                "min_difficulty": min(curve),
                "difficulty_range": max(curve) - min(curve),
                "difficulty_variance": self._variance(curve),
                "diff_slope": self._slope(curve),
                "death_penalty": dc.death_penalty,
                "is_punishing": dc.death_penalty > 6.0,
                "frustration_idx": self._frustration(g),
                "checkpoint_density": dc.check_point_frequency,
                "has_assist": dc.assist_mode_available,
                "inflation_risk": g.economy.inflation_pressure,
                "sink_health": g.economy.sink_efficiency,
                "crafting_complexity": g.economy.crafting_complexity,
                "resource_scarcity": g.economy.resource_scarcity,
                "balance_score": self._balance_score(g),
            }
            analyses.append(analysis)

        sorted_by_balance = sorted(analyses, key=lambda a: -a["balance_score"])

        return AgentResult(
            agent_name=self.name, status=AgentStatus.COMPLETED,
            output={
                "analyses": analyses,
                "analyzed_count": len(analyses),
                "most_punishing": max(analyses, key=lambda a: a["death_penalty"]) if analyses else None,
                "most_balanced": sorted_by_balance[0] if sorted_by_balance else None,
                "least_balanced": sorted_by_balance[-1] if sorted_by_balance else None,
                "avg_balance_score": sum(a["balance_score"] for a in analyses) / max(len(analyses), 1),
                "avg_inflation_risk": sum(a["inflation_risk"] for a in analyses) / max(len(analyses), 1),
            },
            token_used=900000,
        )

    def _variance(self, vals: List[float]) -> float:
        if not vals: return 0
        m = sum(vals) / len(vals)
        return sum((v - m) ** 2 for v in vals) / len(vals)

    def _slope(self, vals: List[float]) -> float:
        """计算难度曲线斜率"""
        if len(vals) < 2: return 0
        return (vals[-1] - vals[0]) / (len(vals) - 1)

    def _frustration(self, genome: GameGenome) -> float:
        """综合挫败感指数"""
        dc = genome.difficulty_curve
        return min(1.0, (dc.death_penalty / 10 * 0.5 +
                         (1 - dc.check_point_frequency) * 0.3 +
                         dc.difficulty_spike_count / 10 * 0.2))

    def _balance_score(self, genome: GameGenome) -> float:
        """综合平衡评分 (0-100)"""
        score = 50
        dc = genome.difficulty_curve
        if 0.1 < dc.peak_position < 0.9: score += 10
        if dc.check_point_frequency > 0.3: score += 10
        if dc.assist_mode_available: score += 10
        if dc.death_penalty < 8: score += 5
        if dc.has_dynamic_difficulty: score += 15
        score -= (1 - dc.check_point_frequency) * 15
        return max(0, min(100, score))
