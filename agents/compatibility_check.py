"""
🧪 CompatibilityCheck Agent — 设计基因兼容性预测引擎

预测基因组合的兼容性: 基于已知规则+启发式+冲突检测
"""
from typing import Dict, Any, List
from core.agent_base import GaiaAgent, AgentResult, AgentStatus
from core.genome import DesignBlueprint


class CompatibilityCheckAgent(GaiaAgent):
    """兼容性检查器 — 流水线第五层(并行)"""

    RULES = {
        ("permadeath", "roguelike_progression"): 0.9,
        ("permadeath", "cinematic_narrative"): 0.2,
        ("crafting_system", "survival"): 0.95,
        ("crafting_system", "action_combat"): 0.6,
        ("open_world", "linear_story"): 0.3,
        ("open_world", "environmental_storytelling"): 0.85,
        ("soulslike_difficulty", "casual_difficulty"): 0.1,
        ("soulslike_difficulty", "punishing_difficulty"): 0.95,
        ("base_building", "survival"): 0.9,
        ("stealth_mechanics", "action_combat"): 0.5,
        ("stealth_mechanics", "tactical_combat"): 0.8,
        ("coop", "competitive"): 0.3, ("coop", "pve"): 0.9,
        ("procedural_generation", "handcrafted"): 0.2,
        ("procedural_generation", "roguelike"): 0.95,
        ("day_night_cycle", "survival"): 0.85,
        ("dynamic_weather", "open_world"): 0.9,
        ("companion_system", "solo"): 0.3,
        ("farming_system", "survival"): 0.9,
        ("vehicle_system", "open_world"): 0.95,
        ("parkour_system", "urban_setting"): 0.9,
        ("elemental_system", "magic_combat"): 0.95,
    }

    def __init__(self, config=None):
        super().__init__("CompatibilityCheck", config)

    def execute(self, context):
        bp = context.get("blueprint")
        if not bp:
            sr = context.get("result_synthesize", {})
            if isinstance(sr, dict): bp = sr.get("blueprint")
        if not bp:
            return AgentResult(agent_name=self.name, status=AgentStatus.FAILED, error="No blueprint")

        all_genes = []
        for genes in bp.inherited_genes.values():
            all_genes.extend(genes)
        all_genes.extend(bp.novel_genes)
        all_genes = list(set(all_genes))

        compat_pairs, conflicts, total = [], [], 0.0
        pairs_checked = 0
        for i, g1 in enumerate(all_genes):
            for g2 in all_genes[i+1:]:
                pairs_checked += 1
                score = self.RULES.get((g1, g2), self.RULES.get((g2, g1), 0.5))
                total += score
                if score >= 0.8: compat_pairs.append({"pair": [g1, g2], "score": score})
                if score <= 0.3: conflicts.append({"pair": [g1, g2], "score": score, "fix": self._suggest_fix(g1, g2)})

        avg = total / max(pairs_checked, 1)
        bp.compatibility_score = avg
        recommendation = "GO" if avg > 0.7 else "CAUTION" if avg > 0.4 else "REDESIGN"
        if conflicts: recommendation = "REDESIGN"

        return AgentResult(agent_name=self.name, status=AgentStatus.COMPLETED,
            output={"compatibility_score": avg, "compatible_pairs": len(compat_pairs),
                    "conflicts": conflicts, "recommendation": recommendation,
                    "pairs_checked": pairs_checked},
            token_used=700000)

    def _suggest_fix(self, g1, g2):
        suggestions = {
            ("permadeath", "cinematic_narrative"): "Use checkpoint system instead of permadeath, or fragment the narrative",
            ("open_world", "linear_story"): "Use gated zones that unlock with story progress",
            ("coop", "competitive"): "Separate into PvE co-op and PvP arena modes",
        }
        return suggestions.get((g1, g2)) or suggestions.get((g2, g1)) or "Consider removing one conflicting gene"
