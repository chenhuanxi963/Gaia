"""
Gaia Recommendation Engine — 设计推荐系统

基于基因组相似度推荐:
- 相似游戏
- 互补机制
- 设计改进建议
- 基因组合推荐
"""
from typing import Dict, List, Any, Tuple
from collections import defaultdict
from core.genome import GameGenome, DesignBlueprint
from core.phylogeny import compute_genome_similarity


class RecommendationEngine:
    """设计推荐引擎"""
    
    def __init__(self, genomes: List[GameGenome] = None):
        self.genomes = genomes or []
    
    def similar_games(self, target: GameGenome, top_k: int = 5) -> List[Dict]:
        """推荐相似游戏"""
        scored = []
        for g in self.genomes:
            if g.genome_id == target.genome_id:
                continue
            sim = compute_genome_similarity(target, g)
            shared_tags = len(set(target.design_tags) & set(g.design_tags))
            scored.append({"game": g.game_name, "similarity": sim,
                          "shared_tags": shared_tags,
                          "shared_tag_list": list(set(target.design_tags) & set(g.design_tags))[:5]})
        return sorted(scored, key=lambda x: -x["similarity"])[:top_k]
    
    def complementary_mechanics(self, target: GameGenome, top_k: int = 5) -> List[Dict]:
        """推荐互补的游戏机制"""
        target_tags = set(target.design_tags)
        mechanic_pool = defaultdict(float)
        
        for g in self.genomes:
            if g.genome_id == target.genome_id:
                continue
            sim = compute_genome_similarity(target, g)
            for tag in g.design_tags:
                if tag not in target_tags:
                    mechanic_pool[tag] += sim
        
        recommendations = []
        for tag, score in sorted(mechanic_pool.items(), key=lambda x: -x[1])[:top_k]:
            # 找使用此标签的代表游戏
            examples = [g.game_name for g in self.genomes if tag in g.design_tags and g.genome_id != target.genome_id][:3]
            recommendations.append({
                "mechanic": tag, "relevance": score / max(len(self.genomes), 1),
                "examples": examples, "category": self._categorize_tag(tag),
            })
        
        return recommendations
    
    def improvement_suggestions(self, target: GameGenome, top_k: int = 5) -> List[Dict]:
        """建议设计改进"""
        suggestions = []
        
        # 1. 难度调整
        dc = target.difficulty_curve
        if dc.death_penalty > 8:
            suggestions.append({
                "area": "difficulty", "issue": "Extremely high death penalty",
                "suggestion": "Reduce death penalty or add more checkpoints",
                "impact": "high", "effort": "low",
            })
        if not dc.has_dynamic_difficulty and dc.death_penalty > 6:
            suggestions.append({
                "area": "difficulty", "issue": "No dynamic difficulty adjustment",
                "suggestion": "Add adaptive difficulty based on player performance",
                "impact": "medium", "effort": "medium",
            })
        
        # 2. 内容差距
        if not target.mechanics.has_crafting and any("survival" in g.lower() for g in target.genre):
            suggestions.append({
                "area": "mechanics", "issue": "Survival genre without crafting",
                "suggestion": "Add a crafting system — high player expectation for this genre",
                "impact": "high", "effort": "high",
            })
        
        # 3. 留存优化
        if not target.mechanics.has_coop:
            suggestions.append({
                "area": "retention", "issue": "No cooperative multiplayer",
                "suggestion": "Consider adding optional co-op mode to boost retention and virality",
                "impact": "high", "effort": "high",
            })
        
        # 4. 标签完善
        missing = self._find_missing_best_practices(target)
        for tag in missing[:3]:
            suggestions.append({
                "area": "design_tags", "issue": f"Missing common tag: {tag}",
                "suggestion": f"Consider incorporating {tag} mechanics",
                "impact": "medium", "effort": "varies",
            })
        
        return suggestions[:top_k]
    
    def gene_combination_recommendations(self, target: GameGenome, top_k: int = 3) -> List[Dict]:
        """推荐基因组合"""
        from core.patterns_catalog import recommend_patterns
        patterns = recommend_patterns(target.design_tags, top_k)
        
        combinations = []
        for p in patterns:
            combinations.append({
                "pattern": p["name"],
                "description": p.get("description", ""),
                "compatibility": p["overlap"] / max(len(p.get("gene_signature", [])), 1),
                "examples": p.get("examples", []),
            })
        
        return combinations
    
    def _categorize_tag(self, tag: str) -> str:
        mech = ["combat", "craft", "build", "stealth", "parkour", "shoot", "fight", "farm", "automation"]
        prog = ["level", "skill", "gear", "ability", "rogue", "permadeath"]
        world = ["open", "linear", "procedural", "hub", "metro", "voxel"]
        social = ["coop", "multiplayer", "competitive", "pvp", "guild", "party"]
        if any(m in tag for m in mech): return "mechanic"
        if any(p in tag for p in prog): return "progression"
        if any(w in tag for w in world): return "world"
        if any(s in tag for s in social): return "social"
        return "general"
    
    def _find_missing_best_practices(self, target: GameGenome) -> List[str]:
        """查找缺失的最佳实践标签"""
        bp_tags = ["tutorial", "accessibility", "performance", "ui_ux"]
        if target.mechanics.has_coop:
            bp_tags.extend(["ping_system", "drop_in_drop_out", "voice_chat"])
        if target.mechanics.world.value == "open_world":
            bp_tags.extend(["fast_travel", "map_system", "landmarks"])
        if "survival" in [g.lower() for g in target.genre]:
            bp_tags.extend(["crafting_system", "base_building", "resource_management"])
        return [t for t in bp_tags if t not in target.design_tags]
    
    def personal_recommendation_report(self, target: GameGenome) -> str:
        """生成个性化推荐报告"""
        similar = self.similar_games(target, 5)
        complementary = self.complementary_mechanics(target, 5)
        improvements = self.improvement_suggestions(target, 5)
        
        lines = [f"🎯 Design Recommendations for: {target.game_name}", "=" * 60]
        
        lines.append(f"\n📊 Similar Games:")
        for s in similar:
            lines.append(f"  • {s['game']} ({s['similarity']:.1%} match)")
        
        lines.append(f"\n🔧 Complementary Mechanics:")
        for c in complementary:
            lines.append(f"  • {c['mechanic']} [{c['category']}] — e.g. {', '.join(c['examples'][:2])}")
        
        lines.append(f"\n💡 Improvement Suggestions:")
        for i in improvements:
            lines.append(f"  [{i['impact'].upper()}] {i['area']}: {i['suggestion']}")
        
        return "\n".join(lines)
