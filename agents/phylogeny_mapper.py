"""
🌳 PhylogenyMapper Agent — 设计进化树构建器

从基因组集合中:
1. 构建距离矩阵
2. UPGMA层次聚类构建进化树
3. 识别基因突变点
4. 检测收敛进化
5. 生成多格式可视化

输入: genomes (List[GameGenome]), tree_name
输出: PhylogenyTree, ASCII/DOT/JSON可视化
"""

from typing import Dict, Any, List
from core.agent_base import GaiaAgent, AgentResult, AgentStatus
from core.genome import GameGenome, PhyloNode
from core.phylogeny import (
    PhylogenyTree, compute_genome_similarity,
    build_distance_matrix, upgma_cluster,
)


class PhylogenyMapperAgent(GaiaAgent):
    """进化树构建器 — 流水线第二层"""

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("PhylogenyMapper", config)
        self.method = config.get("method", "upgma") if config else "upgma"

    def execute(self, context: Dict[str, Any]) -> AgentResult:
        genomes: List[GameGenome] = context.get("genomes", [])
        tree_name = context.get("tree_name", f"phylo_{len(genomes)}")

        if not genomes or len(genomes) < 2:
            return AgentResult(agent_name=self.name, status=AgentStatus.FAILED,
                             error="Need at least 2 genomes")

        # 构建进化树
        if self.method == "upgma" and len(genomes) <= 50:
            tree = upgma_cluster(genomes)
            tree.name = tree_name
        else:
            tree = self._build_manual(genomes, tree_name)

        # 收敛进化检测
        convergent = tree.detect_convergent_evolution()

        # 多格式输出
        outputs = {
            "tree": tree,
            "visualization_ascii": tree.visualize_ascii(),
            "visualization_json": tree.to_json(),
            "node_count": len(tree.all_nodes),
            "depth": tree.get_depth(),
            "leaf_count": len(tree.get_leaf_nodes()),
            "convergent_evolution": convergent,
            "method": self.method,
        }

        return AgentResult(
            agent_name=self.name, status=AgentStatus.COMPLETED,
            output=outputs, token_used=800000,
        )

    def _build_manual(self, genomes: List[GameGenome], tree_name: str) -> PhylogenyTree:
        """手动构建进化树 (适用于基因组间相似度差异大时)"""
        tree = PhylogenyTree(name=tree_name)
        sorted_g = sorted(genomes, key=lambda g: g.release_year)

        for i, genome in enumerate(sorted_g):
            node = PhyloNode(genome=genome)
            if i == 0:
                tree.add_node(node)
            else:
                best_parent, best_sim = None, 0.0
                for existing in tree.all_nodes:
                    sim = compute_genome_similarity(genome, existing.genome)
                    if sim > best_sim:
                        best_sim, best_parent = sim, existing
                if best_parent and best_sim > 0.2:
                    node.branch_distance = 1.0 - best_sim
                    node.mutation_genes = list(
                        set(genome.design_tags) - set(best_parent.genome.design_tags)
                    )[:5]
                    tree.add_node(node, parent=best_parent)
                else:
                    tree.add_node(node, parent=tree.root)
        return tree

    def _get_evolution_stats(self, tree: PhylogenyTree) -> Dict[str, Any]:
        """进化统计"""
        mutations_per_node = []
        for node in tree.all_nodes:
            mutations_per_node.append(len(node.mutation_genes))
        return {
            "total_mutations": sum(mutations_per_node),
            "avg_mutations_per_node": sum(mutations_per_node)/max(len(mutations_per_node), 1),
            "max_mutations": max(mutations_per_node) if mutations_per_node else 0,
        }
