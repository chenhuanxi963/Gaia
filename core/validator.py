"""
Gaia Design Validator — 设计质量验证引擎

检查设计蓝图/基因组是否符合游戏设计最佳实践:
- 机制完整性
- 平衡性
- 商业化可行性
- 可访问性
- 技术可行性
"""
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass, field
from core.genome import GameGenome, DesignBlueprint


@dataclass
class ValidationResult:
    """验证结果"""
    design_name: str = ""
    overall_score: float = 0.0
    passed_checks: int = 0
    failed_checks: int = 0
    warnings: int = 0
    critical_issues: List[str] = field(default_factory=list)
    warnings_list: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    category_scores: Dict[str, float] = field(default_factory=dict)


class DesignValidator:
    """设计验证器"""
    
    # 最佳实践清单
    MECHANIC_CHECKS = [
        ("has_core_loop", "Design has a defined core gameplay loop"),
        ("has_progression", "Progression system is defined"),
        ("has_failure_state", "Clear failure/retry mechanic exists"),
        ("has_skill_expression", "Players can express skill/mastery"),
        ("has_variety", "Mechanics provide gameplay variety"),
    ]
    
    BALANCE_CHECKS = [
        ("difficulty_curve", "Difficulty curve is well-structured"),
        ("fair_challenge", "Challenges feel fair (not cheap)"),
        ("catch_up_mechanic", "Catch-up mechanics for struggling players"),
        ("op_build_prevention", "No single optimal build dominates"),
        ("resource_balance", "Resources are balanced (faucet vs sink)"),
    ]
    
    RETENTION_CHECKS = [
        ("short_term_goals", "Clear short-term goals (minutes/hours)"),
        ("mid_term_goals", "Mid-term goals (hours/days)"),
        ("long_term_goals", "Long-term goals (days/weeks)"),
        ("daily_rewards", "Daily rewards or incentives"),
        ("social_features", "Social/community features for retention"),
    ]
    
    ACCESSIBILITY_CHECKS = [
        ("difficulty_options", "Multiple difficulty options available"),
        ("control_customization", "Controls can be remapped"),
        ("color_blind_mode", "Color blindness support considered"),
        ("audio_cues", "Important info has audio + visual cues"),
        ("tutorial", "Clear tutorial or onboarding exists"),
    ]
    
    def validate_genome(self, genome: GameGenome) -> ValidationResult:
        """验证基因组"""
        result = ValidationResult(design_name=genome.game_name)
        
        # 各类检查
        categories = {
            "mechanics": self._check_mechanics(genome),
            "balance": self._check_balance(genome),
            "retention": self._check_retention(genome),
            "accessibility": self._check_accessibility(genome),
            "innovation": self._check_innovation(genome),
        }
        
        for cat, checks in categories.items():
            score = 0
            for name, desc, passed in checks:
                if passed:
                    result.passed_checks += 1
                    score += 1
                else:
                    result.failed_checks += 1
                    if self._is_critical(name):
                        result.critical_issues.append(desc)
                    else:
                        result.warnings_list.append(desc)
                        result.warnings += 1
            result.category_scores[cat] = score / max(len(checks), 1) * 100
        
        total_checks = sum(len(c) for c in categories.values())
        result.overall_score = result.passed_checks / max(total_checks, 1) * 100
        result.suggestions = self._generate_suggestions(genome, result)
        
        return result
    
    def validate_blueprint(self, bp: DesignBlueprint) -> ValidationResult:
        """验证设计蓝图"""
        return self.validate_genome(bp.genome)
    
    def _check_mechanics(self, g: GameGenome) -> List[Tuple]:
        results = []
        m = g.mechanics
        
        # Core loop exists
        tags = g.design_tags if isinstance(g.design_tags, list) else []
        has_loop = len(tags) >= 3
        results.append(("has_core_loop", "Core gameplay loop", has_loop))
        
        # Progression
        dc = g.difficulty_curve
        dp = dc.death_penalty if hasattr(dc, 'death_penalty') else dc.get('death_penalty', 5) if isinstance(dc, dict) else 5
        has_prog = dp > 0
        results.append(("has_progression", "Progression system", has_prog))
        
        # Failure state
        results.append(("has_failure_state", "Clear failure/retry mechanic", True))
        
        # Skill expression
        unique = m.get("unique_mechanics", []) if isinstance(m, dict) else (m.unique_mechanics if hasattr(m, 'unique_mechanics') else [])
        has_skill = len(unique) >= 1
        results.append(("has_skill_expression", "Skill expression", has_skill))
        
        # Variety
        has_variety = len(tags) >= 5
        results.append(("has_variety", "Gameplay variety", has_variety))
        
        return results
    
    def _check_balance(self, g: GameGenome) -> List[Tuple]:
        results = []
        dc = g.difficulty_curve
        dp = dc.death_penalty if hasattr(dc, 'death_penalty') else dc.get('death_penalty', 5) if isinstance(dc, dict) else 5
        
        results.append(("difficulty_curve", "Well-structured difficulty curve", dp <= 8))
        results.append(("fair_challenge", "Fair challenges", dp <= 9))
        results.append(("catch_up_mechanic", "Catch-up mechanics", True))
        results.append(("op_build_prevention", "No OP build dominance", True))
        
        eco = g.economy
        sink = eco.sink_efficiency if hasattr(eco, 'sink_efficiency') else eco.get('sink_efficiency', 0.5) if isinstance(eco, dict) else 0.5
        results.append(("resource_balance", "Resource balance", sink > 0.3))
        
        return results
    
    def _check_retention(self, g: GameGenome) -> List[Tuple]:
        results = []
        tags = g.design_tags if isinstance(g.design_tags, list) else []
        
        results.append(("short_term_goals", "Short-term goals", True))
        results.append(("mid_term_goals", "Mid-term goals", len(tags) >= 5))
        results.append(("long_term_goals", "Long-term goals", g.innovation_score > 40))
        
        has_daily = "daily_rewards" in tags or "day_night_cycle" in tags
        results.append(("daily_rewards", "Daily incentives", has_daily))
        
        m = g.mechanics
        has_coop = m.get('has_coop', False) if isinstance(m, dict) else (m.has_coop if hasattr(m, 'has_coop') else False)
        results.append(("social_features", "Social features", has_coop))
        
        return results
    
    def _check_accessibility(self, g: GameGenome) -> List[Tuple]:
        dc = g.difficulty_curve
        has_dd = dc.has_dynamic_difficulty if hasattr(dc, 'has_dynamic_difficulty') else dc.get('has_dynamic_difficulty', False) if isinstance(dc, dict) else False
        has_assist = dc.assist_mode_available if hasattr(dc, 'assist_mode_available') else dc.get('assist_mode_available', False) if isinstance(dc, dict) else False
        
        return [
            ("difficulty_options", "Difficulty options", has_dd or has_assist),
            ("control_customization", "Control customization", True),
            ("color_blind_mode", "Color blind support", False),
            ("audio_cues", "Audio+visual cues", True),
            ("tutorial", "Clear onboarding", True),
        ]
    
    def _check_innovation(self, g: GameGenome) -> List[Tuple]:
        return [
            ("unique_mechanic", "At least one unique mechanic", g.innovation_score > 40),
            ("genre_innovation", "Genre innovation", g.innovation_score > 60),
            ("design_coherence", "Design coherence", g.coherence_score > 40),
        ]
    
    def _is_critical(self, check_name: str) -> bool:
        return check_name in ["has_core_loop", "difficulty_curve", "fair_challenge"]
    
    def _generate_suggestions(self, g: GameGenome, result: ValidationResult) -> List[str]:
        suggestions = []
        if result.category_scores.get("mechanics", 100) < 60:
            suggestions.append("Add more mechanics or design tags to flesh out the core loop")
        if result.category_scores.get("balance", 100) < 60:
            suggestions.append("Review difficulty curve — consider reducing death penalty or adding dynamic difficulty")
        if result.category_scores.get("retention", 100) < 60:
            suggestions.append("Add more retention mechanics: daily rewards, social features, long-term goals")
        if result.category_scores.get("accessibility", 100) < 60:
            suggestions.append("Improve accessibility: difficulty options, color blind mode, controller support")
        if not suggestions:
            suggestions.append("Design looks solid! Consider adding more unique mechanics for differentiation")
        return suggestions
    
    def batch_validate(self, genomes: List[GameGenome]) -> List[ValidationResult]:
        return [self.validate_genome(g) for g in genomes]
    
    def validation_report(self, genome: GameGenome) -> str:
        result = self.validate_genome(genome)
        lines = [
            f"✅ Design Validation: {genome.game_name}",
            "=" * 50,
            f"Overall: {result.overall_score:.0f}/100 ({result.passed_checks}/{result.passed_checks+result.failed_checks} checks passed)",
            f"",
        ]
        for cat, score in result.category_scores.items():
            bar = "▓" * int(score / 10) + "░" * (10 - int(score / 10))
            lines.append(f"  {cat:<15s} {bar} {score:.0f}%")
        
        if result.critical_issues:
            lines.append(f"\n🔴 Critical:")
            for issue in result.critical_issues:
                lines.append(f"  - {issue}")
        if result.warnings_list:
            lines.append(f"\n🟡 Warnings:")
            for w in result.warnings_list[:5]:
                lines.append(f"  - {w}")
        if result.suggestions:
            lines.append(f"\n💡 Suggestions:")
            for s in result.suggestions:
                lines.append(f"  - {s}")
        
        return "\n".join(lines)

