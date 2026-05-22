"""
Gaia — 游戏设计进化树与系统发育分析

完整进化树算法:
- 邻接法 (Neighbor-Joining) 构建
- UPGMA 层次聚类
- 基因距离矩阵
- 系统发育可视化 (ASCII, DOT, JSON)
- 祖先状态重建
- 基因流动追踪
- 收敛进化检测
"""

from typing import Dict, List, Optional, Tuple, Set, Any
from dataclasses import dataclass, field
from collections import defaultdict
import math, json
from .genome import GameGenome, PhyloNode, gene_crossover, gene_mutate


# ============================================================
# 进化树
# ============================================================

@dataclass
class PhylogenyTree:
    """游戏设计进化树"""
    name: str = ""
    root: Optional[PhyloNode] = None
    all_nodes: List[PhyloNode] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_node(self, node: PhyloNode, parent: Optional[PhyloNode] = None) -> None:
        if parent:
            parent.children.append(node)
            node.parent = parent
        elif self.root is None:
            self.root = node
        node.ancestor_genes = list(set(
            (parent.ancestor_genes if parent else []) + 
            (parent.genome.design_tags if parent else [])
        ))
        self.all_nodes.append(node)
    
    def get_depth(self) -> int:
        def _d(n): return 1 + max((_d(c) for c in n.children), default=0) if n else 0
        return _d(self.root)
    
    def get_leaf_nodes(self) -> List[PhyloNode]:
        return [n for n in self.all_nodes if not n.children]
    
    def find_common_ancestor(self, a: PhyloNode, b: PhyloNode) -> Optional[PhyloNode]:
        ancestors_a = set(self._get_ancestors(a))
        for ancestor in reversed(self._get_ancestors(b)):
            if ancestor in ancestors_a:
                return ancestor
        return None
    
    def _get_ancestors(self, node: PhyloNode) -> List[PhyloNode]:
        ancestors = []
        cur = node.parent
        while cur:
            ancestors.append(cur)
            cur = cur.parent
        return ancestors
    
    def trace_gene(self, gene_name: str) -> List[Tuple[PhyloNode, str]]:
        """追踪基因演化路径"""
        trace = []
        for node in self.all_nodes:
            if gene_name in node.mutation_genes:
                trace.append((node, 'mutation'))
            elif gene_name in node.ancestor_genes:
                trace.append((node, 'inheritance'))
        return sorted(trace, key=lambda x: x[0].genome.release_year)
    
    def detect_convergent_evolution(self) -> List[Tuple[str, List[str]]]:
        """检测收敛进化 — 不同分支独立演化出相同基因"""
        gene_origins = defaultdict(list)
        for node in self.all_nodes:
            for gene in node.mutation_genes:
                gene_origins[gene].append(node.genome.game_name)
        return [(gene, games) for gene, games in gene_origins.items() if len(games) >= 2]
    
    # ---------- 可视化 ----------
    def visualize_ascii(self) -> str:
        if not self.root:
            return "(empty)"
        lines = [f"🌳 {self.name}", "=" * 50]
        self._render_ascii(self.root, "", True, lines)
        return "\n".join(lines)
    
    def _render_ascii(self, node: PhyloNode, prefix: str, is_last: bool, lines: List[str]):
        conn = "└── " if is_last else "├── "
        genes = ",".join(node.mutation_genes[:3]) if node.mutation_genes else ""
        lines.append(f"{prefix}{conn}🎮 {node.genome.game_name} [{node.genome.release_year}]"
                    f"{' 🧬:'+genes if genes else ''}")
        child_prefix = prefix + ("    " if is_last else "│   ")
        for i, child in enumerate(node.children):
            self._render_ascii(child, child_prefix, i == len(child.children)-1, lines)
    
    def to_json(self) -> str:
        return json.dumps(self._to_dict_node(self.root), indent=2, ensure_ascii=False)
    
    def _to_dict_node(self, node: Optional[PhyloNode]) -> Optional[Dict]:
        if not node: return None
        return {
            "game": node.genome.game_name, "year": node.genome.release_year,
            "mutations": node.mutation_genes,
            "children": [self._to_dict_node(c) for c in node.children],
        }


# ============================================================
# 基因组相似度计算
# ============================================================

def compute_genome_similarity(a: GameGenome, b: GameGenome) -> float:
    """综合基因组相似度 (0-1)"""
    score = 0.0
    
    # 机制相似度 (30%)
    mech_score = 0
    mech_fields = ['combat', 'progression', 'world', 'narrative', 'difficulty', 'aesthetic']
    for field in mech_fields:
        a_val = a.mechanics[field] if isinstance(a.mechanics, dict) else getattr(a.mechanics, field, None)
        b_val = b.mechanics[field] if isinstance(b.mechanics, dict) else getattr(b.mechanics, field, None)
        if a_val == b_val:
            mech_score += 1
    score += 0.30 * (mech_score / len(mech_fields))
    
    # 布尔特征 (15%)
    bool_fields = ['has_coop', 'has_crafting', 'has_base_building', 'has_permadeath', 'has_stealth']
    bool_score = 0
    for field in bool_fields:
        a_v = a.mechanics[field] if isinstance(a.mechanics, dict) else getattr(a.mechanics, field, False)
        b_v = b.mechanics[field] if isinstance(b.mechanics, dict) else getattr(b.mechanics, field, False)
        if a_v == b_v:
            bool_score += 1
    score += 0.15 * (bool_score / len(bool_fields))
    
    # 基因向量余弦 (20%)
    if not a.gene_vector: a.compute_gene_vector()
    if not b.gene_vector: b.compute_gene_vector()
    if a.gene_vector and b.gene_vector:
        d = a.compute_gene_distance(b, "cosine")
        score += 0.20 * (1.0 - d)
    
    # 类型重叠 (15%)
    genre_overlap = len(set(a.genre) & set(b.genre))
    genre_union = max(len(set(a.genre) | set(b.genre)), 1)
    score += 0.15 * (genre_overlap / genre_union)
    
    # 标签重叠 (15%)
    tag_overlap = len(set(a.design_tags) & set(b.design_tags))
    tag_union = max(len(set(a.design_tags) | set(b.design_tags)), 1)
    score += 0.15 * (tag_overlap / tag_union)
    
    # 年代接近 (5%)
    year_diff = abs(a.release_year - b.release_year)
    year_sim = max(0, 1.0 - year_diff / 20.0)
    score += 0.05 * year_sim
    
    return min(score, 1.0)


# ============================================================
# 距离矩阵
# ============================================================

def build_distance_matrix(genomes: List[GameGenome]) -> Tuple[List[str], List[List[float]]]:
    """构建基因距离矩阵"""
    names = [g.game_name for g in genomes]
    n = len(genomes)
    matrix = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i+1, n):
            d = 1.0 - compute_genome_similarity(genomes[i], genomes[j])
            matrix[i][j] = d
            matrix[j][i] = d
    return names, matrix


# ============================================================
# UPGMA 层次聚类
# ============================================================

def upgma_cluster(genomes: List[GameGenome]) -> PhylogenyTree:
    """UPGMA (非加权组平均法) 构建进化树"""
    names, dist = build_distance_matrix(genomes)
    n = len(names)
    
    tree = PhylogenyTree(name=f"UPGMA_{len(genomes)}genomes")
    nodes = {i: PhyloNode(genome=genomes[i]) for i in range(n)}
    clusters = {i: [i] for i in range(n)}
    active = set(range(n))
    next_id = n
    
    while len(active) > 1:
        # 找最近的两个聚类
        min_d, pair = float('inf'), (-1, -1)
        for i in active:
            for j in active:
                if i >= j: continue
                d = dist[i][j]
                if d < min_d:
                    min_d, pair = d, (i, j)
        
        a, b = pair
        # 创建新节点
        new_genome = gene_crossover(genomes[a], genomes[b], 0.5)
        new_genome.game_name = f"ANC_{next_id}"
        new_node = PhyloNode(genome=new_genome, branch_distance=min_d)
        
        if nodes[a] in tree.all_nodes:
            tree.add_node(new_node, parent=None)
            # 在树中找到a和b的节点并设为new_node的子节点
        tree.add_node(nodes.get(a, PhyloNode(genome=genomes[a])), parent=new_node)
        tree.add_node(nodes.get(b, PhyloNode(genome=genomes[b])), parent=new_node)
        
        # 更新距离矩阵
        active.remove(a)
        active.remove(b)
        new_idx = next_id
        next_id += 1
        active.add(new_idx)
        
        # 扩展距离矩阵
        for row in dist:
            row.append(0.0)
        dist.append([0.0] * (new_idx + 1))
        
        for k in active:
            if k == new_idx: continue
            size_a = len(clusters.get(a, [a]))
            size_b = len(clusters.get(b, [b]))
            d_ak = dist[a][k] if k < len(dist[a]) else dist[k][a]
            d_bk = dist[b][k] if k < len(dist[b]) else dist[k][b]
            dist[new_idx][k] = (size_a * d_ak + size_b * d_bk) / (size_a + size_b)
            dist[k][new_idx] = dist[new_idx][k]
        
        clusters[new_idx] = clusters.get(a, [a]) + clusters.get(b, [b])
        nodes[new_idx] = new_node
        genomes.append(new_genome)
    
    return tree


# ============================================================
# 基因流动分析
# ============================================================

def analyze_gene_flow(source_games: List[GameGenome], target_game: GameGenome,
                      threshold: float = 0.3) -> Dict[str, Any]:
    """分析设计基因从源游戏到目标游戏的流动"""
    flows = {}
    for src in source_games:
        if src.genome_id == target_game.genome_id:
            continue
        similarity = compute_genome_similarity(src, target_game)
        if similarity > threshold:
            shared_tags = set(src.design_tags) & set(target_game.design_tags)
            flows[src.game_name] = {
                "similarity": similarity,
                "shared_genes": list(shared_tags),
                "unique_from_source": list(set(src.design_tags) - set(target_game.design_tags)),
                "unique_to_target": list(set(target_game.design_tags) - set(src.design_tags)),
            }
    return {
        "target": target_game.game_name,
        "gene_flows": dict(sorted(flows.items(), key=lambda x: -x[1]["similarity"])),
        "total_influences": len(flows),
    }


# ============================================================
# 进化趋势分析
# ============================================================

def analyze_evolutionary_trends(genomes: List[GameGenome]) -> Dict[str, Any]:
    """分析游戏设计演化趋势"""
    if len(genomes) < 3:
        return {"error": "Need at least 3 genomes"}
    
    sorted_g = sorted(genomes, key=lambda g: g.release_year)
    early = sorted_g[:len(sorted_g)//2]
    late = sorted_g[len(sorted_g)//2:]
    
    trends = {
        "time_span": f"{early[0].release_year}-{late[-1].release_year}",
        "sample_size": len(genomes),
    }
    
    # 机制演化
    for style_name, style_enum in [("combat", CombatStyle), ("world", WorldStyle),
                                     ("difficulty", DifficultyStyle), ("narrative", NarrativeStyle)]:
        early_dist = defaultdict(int)
        late_dist = defaultdict(int)
        for g in early:
            val = getattr(g.mechanics, style_name, None)
            if hasattr(val, 'value'):
                early_dist[val.value] += 1
        for g in late:
            val = getattr(g.mechanics, style_name, None)
            if hasattr(val, 'value'):
                late_dist[val.value] += 1
        trends[f"{style_name}_shift"] = {
            "early_top": sorted(early_dist.items(), key=lambda x: -x[1])[:3],
            "late_top": sorted(late_dist.items(), key=lambda x: -x[1])[:3],
        }
    
    # 标签演化
    early_tags = defaultdict(int)
    late_tags = defaultdict(int)
    for g in early:
        for tag in g.design_tags:
            early_tags[tag] += 1
    for g in late:
        for tag in g.design_tags:
            late_tags[tag] += 1
    
    rising = []
    declining = []
    all_tags = set(list(early_tags.keys()) + list(late_tags.keys()))
    for tag in all_tags:
        diff = late_tags.get(tag, 0) - early_tags.get(tag, 0)
        if diff > 0:
            rising.append((tag, diff))
        elif diff < 0:
            declining.append((tag, -diff))
    
    trends["rising_genes"] = sorted(rising, key=lambda x: -x[1])[:5]
    trends["declining_genes"] = sorted(declining, key=lambda x: -x[1])[:5]
    
    # 复杂度趋势
    early_complexity = sum(len(g.design_tags) for g in early) / len(early)
    late_complexity = sum(len(g.design_tags) for g in late) / len(late)
    trends["complexity_trend"] = "increasing" if late_complexity > early_complexity else "decreasing"
    trends["complexity_delta"] = late_complexity - early_complexity
    
    return trends
