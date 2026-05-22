"""
Gaia Design Simulator — 游戏设计模拟引擎

模拟新游戏设计在各种条件下的表现:
- 玩家行为模拟
- 经济循环模拟
- 留存曲线预测
- 设计迭代优化
"""
from typing import Dict, List, Any, Tuple
import random, math
from dataclasses import dataclass, field
from core.genome import GameGenome, DesignBlueprint


@dataclass
class SimulationResult:
    """模拟结果"""
    game_name: str = ""
    total_players: int = 10000
    day1_retention: float = 0.0
    day7_retention: float = 0.0
    day30_retention: float = 0.0
    avg_session_minutes: float = 0.0
    avg_sessions_per_day: float = 0.0
    churn_reasons: Dict[str, int] = field(default_factory=dict)
    peak_concurrent: int = 0
    viral_coefficient: float = 1.0
    revenue_per_user: float = 0.0
    lifetime_value: float = 0.0


class DesignSimulator:
    """设计模拟器"""
    
    def __init__(self, seed: int = 42):
        random.seed(seed)
    
    def simulate_player_base(self, genome: GameGenome,
                            initial_players: int = 10000,
                            days: int = 30) -> SimulationResult:
        """模拟玩家基础行为和留存"""
        result = SimulationResult(game_name=genome.game_name, total_players=initial_players)
        
        # 基础留存率 (基于设计基因)
        base_retention = self._base_retention(genome)
        difficulty = genome.difficulty_curve.death_penalty
        frustration = min(1.0, difficulty / 10)
        
        # 模拟日留存
        active = initial_players
        day1_active = 0
        day7_active = 0
        
        for day in range(1, days + 1):
            churn_rate = (1 - base_retention) * (1 + frustration * 0.3)
            churn_rate += random.uniform(-0.02, 0.02)
            churn_rate = max(0.01, min(0.5, churn_rate))
            
            churned = int(active * churn_rate)
            active -= churned
            
            if day == 1: day1_active = active
            if day == 7: day7_active = active
            
            # 病毒传播
            if genome.mechanics.has_coop:
                viral_gain = int(active * 0.05 * random.uniform(0.5, 1.5))
                active += viral_gain
        
        result.day1_retention = day1_active / initial_players
        result.day7_retention = day7_active / initial_players
        result.day30_retention = active / initial_players
        
        # 会话指标
        result.avg_session_minutes = 15 + len(genome.design_tags) * 2
        if genome.mechanics.has_base_building:
            result.avg_session_minutes *= 1.5
        result.avg_sessions_per_day = 1.0 + (0.3 if genome.mechanics.has_coop else 0)
        
        # 流失原因
        result.churn_reasons = self._churn_analysis(genome)
        
        # 病毒系数
        result.viral_coefficient = 1.0
        if genome.mechanics.has_coop: result.viral_coefficient += 0.3
        if "viral_potential" in genome.design_tags: result.viral_coefficient += 0.2
        if "streamer_bait" in genome.design_tags: result.viral_coefficient += 0.15
        
        return result
    
    def _base_retention(self, genome: GameGenome) -> float:
        """基于设计基因的基础日留存率"""
        base = 0.70  # 行业平均
        
        # 正面因素
        if genome.mechanics.has_coop: base += 0.10
        if genome.mechanics.has_base_building: base += 0.08
        if genome.mechanics.has_crafting: base += 0.05
        if len(genome.mechanics.unique_mechanics) > 5: base += 0.05
        
        # 负面因素
        dc = genome.difficulty_curve
        if dc.death_penalty > 7: base -= 0.10
        if dc.death_penalty > 8: base -= 0.05
        if dc.tutorial_length_minutes > 30: base -= 0.03
        if not dc.check_point_frequency or dc.check_point_frequency < 0.2: base -= 0.05
        
        return max(0.3, min(0.95, base))
    
    def _churn_analysis(self, genome: GameGenome) -> Dict[str, int]:
        """分析可能的流失原因分布"""
        reasons = {"difficulty_too_high": 0, "boring": 0, "technical_issues": 0,
                   "completed_content": 0, "better_alternatives": 0, "no_time": 0}
        
        dc = genome.difficulty_curve
        if dc.death_penalty > 7:
            reasons["difficulty_too_high"] = int(dc.death_penalty * 50)
        
        if len(genome.design_tags) < 5:
            reasons["boring"] = 200
        
        reasons["no_time"] = 300  # 通用原因
        reasons["completed_content"] = 150
        reasons["better_alternatives"] = 100
        reasons["technical_issues"] = 50
        
        return reasons
    
    def simulate_economy(self, genome: GameGenome, player_count: int = 1000,
                         days: int = 7) -> Dict[str, Any]:
        """模拟游戏经济循环"""
        economy = genome.economy
        resource_count = max(1, len(economy.currency_types))
        
        total_generated = 0
        total_sunk = 0
        
        for day in range(days):
            daily_gen = player_count * (10 + resource_count * 5) * random.uniform(0.8, 1.2)
            daily_sink = daily_gen * economy.sink_efficiency * random.uniform(0.7, 1.3)
            total_generated += daily_gen
            total_sunk += daily_sink
        
        inflation_rate = (total_generated - total_sunk) / max(total_generated, 1)
        
        return {
            "total_generated": total_generated,
            "total_sunk": total_sunk,
            "inflation_rate": inflation_rate,
            "economy_health": "healthy" if inflation_rate < 0.1 else "inflating" if inflation_rate < 0.3 else "hyperinflating",
            "recommendation": self._economy_recommendation(inflation_rate, genome),
        }
    
    def _economy_recommendation(self, inflation: float, genome: GameGenome) -> str:
        if inflation < 0.05: return "Economy is well-balanced. Consider adding more sinks for long-term health."
        if inflation < 0.15: return "Mild inflation detected. Add gold sinks like cosmetics or convenience items."
        return "High inflation! Increase sink efficiency (repair costs, taxes, consumables) immediately."
    
    def optimize_difficulty(self, genome: GameGenome,
                           target_retention: float = 0.75) -> Dict[str, Any]:
        """优化难度参数以达到目标留存率"""
        dc = genome.difficulty_curve
        original = dc.death_penalty
        
        best_penalty = original
        best_retention = 0
        iterations = []
        
        for penalty in [p/2 for p in range(2, 20)]:  # 1.0 to 9.5
            test_genome = GameGenome(
                game_name=genome.game_name, engine=genome.engine,
                genre=genome.genre, design_tags=genome.design_tags,
                mechanics=genome.mechanics,
                difficulty_curve=DifficultyCurve(
                    death_penalty=penalty,
                    check_point_frequency=dc.check_point_frequency,
                ),
            )
            sim = self.simulate_player_base(test_genome, 1000, 30)
            retention = sim.day7_retention
            iterations.append({"penalty": penalty, "retention": retention})
            
            if abs(retention - target_retention) < abs(best_retention - target_retention):
                best_retention = retention
                best_penalty = penalty
        
        return {
            "original_penalty": original,
            "optimized_penalty": best_penalty,
            "expected_retention": best_retention,
            "target_retention": target_retention,
            "change": best_penalty - original,
            "iterations": iterations,
        }
    
    def benchmark_design(self, genome: GameGenome, competitors: List[GameGenome]) -> Dict[str, Any]:
        """与竞品对比基准测试"""
        self_sim = self.simulate_player_base(genome, 10000, 30)
        competitor_sims = [self.simulate_player_base(c, 10000, 30) for c in competitors]
        
        avg_comp_retention = sum(s.day30_retention for s in competitor_sims) / max(len(competitor_sims), 1)
        
        return {
            "game": genome.game_name,
            "self": {"d1": self_sim.day1_retention, "d7": self_sim.day7_retention,
                     "d30": self_sim.day30_retention, "viral": self_sim.viral_coefficient},
            "competitor_average": {"d1": 0, "d7": 0, "d30": avg_comp_retention},
            "advantage": "above" if self_sim.day30_retention > avg_comp_retention else "below",
            "delta": self_sim.day30_retention - avg_comp_retention,
        }

