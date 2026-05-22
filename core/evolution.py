"""
Gaia Gene Pool — 设计基因池管理与进化模拟

功能:
- 基因池种群管理
- 自然选择/精英选择
- 基因漂变模拟
- 种群多样性度量
- 进化世代迭代
"""
import random, math
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass, field
from core.genome import GameGenome, gene_crossover, gene_mutate, DesignBlueprint
from core.market import MarketPredictor


@dataclass
class GenePool:
    """设计基因池"""
    name: str = ""
    genomes: List[GameGenome] = field(default_factory=list)
    generation: int = 0
    fitness_history: List[float] = field(default_factory=list)
    diversity_history: List[float] = field(default_factory=list)
    
    @property
    def size(self) -> int: return len(self.genomes)
    
    @property
    def avg_fitness(self) -> float:
        if not self.genomes: return 0
        return sum(g.innovation_score for g in self.genomes) / len(self.genomes)
    
    @property
    def diversity(self) -> float:
        """基因池多样性 (基于成对距离)"""
        if len(self.genomes) < 2: return 0
        from core.phylogeny import compute_genome_similarity
        total = 0; pairs = 0
        for i, g1 in enumerate(self.genomes):
            for g2 in self.genomes[i+1:]:
                total += 1 - compute_genome_similarity(g1, g2)
                pairs += 1
        return total / max(pairs, 1)


class EvolutionEngine:
    """设计进化引擎"""
    
    def __init__(self, pool_size: int = 20, mutation_rate: float = 0.3,
                 elite_ratio: float = 0.2, tournament_size: int = 3):
        self.pool_size = pool_size
        self.mutation_rate = mutation_rate
        self.elite_ratio = elite_ratio
        self.tournament_size = tournament_size
        self.pools: Dict[str, GenePool] = {}
        self.market = MarketPredictor()
    
    def create_pool(self, name: str, seed_genomes: List[GameGenome]) -> GenePool:
        """创建基因池"""
        pool = GenePool(name=name, genomes=seed_genomes[:self.pool_size], generation=0)
        pool.fitness_history.append(pool.avg_fitness)
        pool.diversity_history.append(pool.diversity)
        self.pools[name] = pool
        return pool
    
    def evolve_generation(self, pool_name: str) -> GenePool:
        """进化一代"""
        pool = self.pools.get(pool_name)
        if not pool or pool.size < 2:
            return pool
        
        # 评估适应度
        fitness_scores = self._evaluate_fitness(pool.genomes)
        
        # 精英保留
        elite_count = max(1, int(pool.size * self.elite_ratio))
        sorted_indices = sorted(range(len(fitness_scores)), key=lambda i: -fitness_scores[i])
        elite = [pool.genomes[i] for i in sorted_indices[:elite_count]]
        
        # 生成新一代
        new_generation = elite.copy()
        while len(new_generation) < self.pool_size:
            parent1 = self._tournament_select(pool.genomes, fitness_scores)
            parent2 = self._tournament_select(pool.genomes, fitness_scores)
            child = gene_crossover(parent1, parent2, 0.5)
            child = gene_mutate(child, self.mutation_rate)
            new_generation.append(child)
        
        pool.genomes = new_generation[:self.pool_size]
        pool.generation += 1
        pool.fitness_history.append(pool.avg_fitness)
        pool.diversity_history.append(pool.diversity)
        
        return pool
    
    def evolve_n_generations(self, pool_name: str, n: int = 10,
                            convergence_threshold: float = 0.01) -> GenePool:
        """进化N代 (带收敛检测)"""
        pool = self.pools.get(pool_name)
        if not pool: return None
        
        for gen in range(n):
            prev_fitness = pool.avg_fitness
            self.evolve_generation(pool_name)
            
            # 收敛检测
            delta = abs(pool.avg_fitness - prev_fitness)
            if delta < convergence_threshold and pool.generation > 3:
                break
        
        return pool
    
    def _evaluate_fitness(self, genomes: List[GameGenome]) -> List[float]:
        """综合适应度评估"""
        scores = []
        for g in genomes:
            # 多目标适应度
            innovation = g.innovation_score / 100
            coherence = g.coherence_score / 100
            market = self.market.predict(g).overall_score / 100
            diversity_bonus = len(g.mechanics.unique_mechanics) * 0.02 if hasattr(g.mechanics, 'unique_mechanics') else 0
            fitness = innovation * 0.3 + coherence * 0.2 + market * 0.3 + diversity_bonus
            scores.append(min(1.0, fitness))
        return scores
    
    def _tournament_select(self, genomes: List[GameGenome],
                          fitness: List[float]) -> GameGenome:
        """锦标赛选择"""
        candidates = random.sample(range(len(genomes)), 
                                   min(self.tournament_size, len(genomes)))
        best_idx = max(candidates, key=lambda i: fitness[i])
        return genomes[best_idx]
    
    def get_best_design(self, pool_name: str) -> Optional[GameGenome]:
        """获取最佳设计"""
        pool = self.pools.get(pool_name)
        if not pool: return None
        fitness = self._evaluate_fitness(pool.genomes)
        best_idx = max(range(len(fitness)), key=lambda i: fitness[i])
        return pool.genomes[best_idx]
    
    def evolutionary_report(self, pool_name: str) -> str:
        """生成进化报告"""
        pool = self.pools.get(pool_name)
        if not pool: return "Pool not found"
        
        lines = [f"🧬 Evolution Report: {pool_name}", "=" * 50,
                 f"Generation: {pool.generation}", f"Pool size: {pool.size}",
                 f"Avg fitness: {pool.avg_fitness:.3f}",
                 f"Diversity: {pool.diversity:.3f}",
                 f"\nFitness history:",]
        
        for i, fit in enumerate(pool.fitness_history):
            bar = "█" * int(fit * 30)
            lines.append(f"  Gen {i:2d}: {fit:.3f} {bar}")
        
        best = self.get_best_design(pool_name)
        if best:
            lines.append(f"\nBest design: {best.game_name}")
            lines.append(f"  Innovation: {best.innovation_score:.0f}")
            lines.append(f"  Coherence: {best.coherence_score:.0f}")
            lines.append(f"  Tags: {', '.join(best.design_tags[:8])}")
        
        return "\n".join(lines)


class GeneDriftSimulator:
    """基因漂变模拟器"""
    
    def __init__(self, seed: int = 42):
        random.seed(seed)
    
    def simulate_drift(self, genomes: List[GameGenome],
                       generations: int = 20,
                       bottleneck_size: int = 5) -> List[GenePool]:
        """模拟基因漂变 (瓶颈效应)"""
        pool = GenePool(name="drift_sim", genomes=genomes.copy(), generation=0)
        history = [pool]
        
        for gen in range(generations):
            # 瓶颈: 随机选取少数存活者
            survivors = random.sample(pool.genomes, min(bottleneck_size, pool.size))
            
            # 从存活者中重新繁殖
            new_pop = survivors.copy()
            while len(new_pop) < pool.size:
                p1, p2 = random.sample(survivors, 2)
                child = gene_crossover(p1, p2, 0.5)
                child = gene_mutate(child, 0.2)
                new_pop.append(child)
            
            pool = GenePool(
                name=f"drift_gen_{gen+1}",
                genomes=new_pop[:pool.size],
                generation=gen + 1,
            )
            history.append(pool)
        
        return history
    
    def drift_report(self, history: List[GenePool]) -> str:
        """漂变分析报告"""
        if not history: return "No history"
        
        initial = history[0]
        final = history[-1]
        
        init_tags = set()
        for g in initial.genomes:
            init_tags.update(g.design_tags)
        
        final_tags = set()
        for g in final.genomes:
            final_tags.update(g.design_tags)
        
        lost_genes = init_tags - final_tags
        fixed_genes = final_tags - init_tags
        
        lines = [f"🧬 Gene Drift Simulation", "=" * 50,
                 f"Generations: {len(history)-1}",
                 f"Initial diversity: {len(init_tags)} genes",
                 f"Final diversity: {len(final_tags)} genes",
                 f"Genes lost to drift: {len(lost_genes)}",
                 f"Novel genes emerged: {len(fixed_genes)}",
                 f"Drift severity: {len(lost_genes)/max(len(init_tags),1):.1%}"]
        
        if lost_genes:
            lines.append(f"\nLost genes: {', '.join(list(lost_genes)[:10])}")
        if fixed_genes:
            lines.append(f"Fixed genes: {', '.join(list(fixed_genes)[:10])}")
        
        return "\n".join(lines)

