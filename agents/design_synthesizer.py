"""
🔮 DesignSynthesizer — AI设计合成引擎 (Gaia 核心创新)

基因交叉+突变+自然选择 → 全新游戏设计蓝图
"""
from typing import Dict, Any, List
import random
from core.agent_base import GaiaAgent, AgentResult, AgentStatus
from core.genome import (
    GameGenome, DesignBlueprint, gene_crossover, gene_mutate,
    classify_archetype, MechanicFingerprint,
)

MUTATION_POOL = [
    "permadeath", "crafting_system", "base_building", "moral_choices",
    "dynamic_weather", "day_night_cycle", "companion_system", "stealth_mechanics",
    "parkour_system", "destructible_environment", "procedural_generation",
    "nemesis_system", "bullet_time", "grappling_hook", "dual_wielding",
    "elemental_system", "pet_system", "faction_system", "reputation_system",
    "romance_system", "housing_system", "farming_system", "vehicle_system",
    "time_manipulation", "gravity_manipulation", "cloning_system", "possession",
    "memory_system", "dream_world", "music_combat", "ink_mechanics",
    "shadow_clone", "blood_magic", "void_walking", "chronomancy",
]


class DesignSynthesizerAgent(GaiaAgent):
    """设计合成引擎 — 流水线第四层"""

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("DesignSynthesizer", config)
        self.mutation_rate = config.get("mutation_rate", 0.3) if config else 0.3

    def execute(self, context: Dict[str, Any]) -> AgentResult:
        # 多路径查找父基因组
        parent_genomes = self._find_parents(context)
        mutation_rate = context.get("mutation_rate", self.mutation_rate)
        target_name = context.get("target_name", "Synthesis")

        if len(parent_genomes) < 2:
            return AgentResult(agent_name=self.name, status=AgentStatus.FAILED,
                             error=f"Need >=2 parent genomes, got {len(parent_genomes)}")

        # 选择最佳父对
        parents = self._select_best(parent_genomes, 3)

        # 多轮交叉+突变
        child = gene_crossover(parents[0], parents[1], 0.5)
        if len(parents) > 2:
            child = gene_crossover(child, parents[2], 0.3)
        child = gene_mutate(child, mutation_rate, MUTATION_POOL)

        # 构建设计蓝图
        all_parent_tags = set()
        for p in parents:
            all_parent_tags.update(p.design_tags)
        novel = [g for g in child.design_tags if g not in all_parent_tags]

        bp = DesignBlueprint(
            name=target_name,
            genre=list(set().union(*[set(p.genre) for p in parents])),
            elevator_pitch=self._gen_pitch(parents, novel),
            genome=child,
            parent_games=[p.game_name for p in parents],
            inherited_genes={p.game_name: p.design_tags[:8] for p in parents},
            novel_genes=novel,
            compatibility_score=0.70,
            novelty_score=min(0.95, 0.5 + mutation_rate),
            feasibility_score=0.65,
            target_audience_str=self._audience(child),
        )

        return AgentResult(agent_name=self.name, status=AgentStatus.COMPLETED,
            output={"blueprint": bp, "parent_count": len(parents),
                    "inherited_count": sum(len(v) for v in bp.inherited_genes.values()),
                    "novel_count": len(novel), "archetypes": classify_archetype(child)},
            token_used=1500000)

    def _find_parents(self, context):
        p = context.get("parent_genomes", [])
        if not p: p = context.get("genomes", [])
        if not p:
            for k, v in context.items():
                if k.startswith("result_") and isinstance(v, dict):
                    g = v.get("genome") or v.get("genomes")
                    if g:
                        if isinstance(g, list): p.extend(g)
                        else: p.append(g)
                elif k == "genomes" and isinstance(v, list):
                    p = v; break
        return p

    def _select_best(self, genomes, n=3):
        scored = [(g, g.innovation_score * g.coherence_score / 100) for g in genomes]
        scored.sort(key=lambda x: -x[1])
        return [s[0] for s in scored[:n]]

    def _gen_pitch(self, parents, novel):
        names = [p.game_name for p in parents[:3]]
        ngenes = ', '.join(novel[:3]) if novel else 'hybrid mechanics'
        return f"A genre-defying experience merging {', '.join(names)} — introducing: {ngenes}."

    def _audience(self, genome):
        t = ' '.join(genome.design_tags).lower()
        if 'hardcore' in t or 'punishing' in t: return "Hardcore"
        if 'casual' in t or 'family' in t: return "Casual/Family"
        if 'coop' in t: return "Co-op enthusiasts"
        return "Mid-core gamers"
