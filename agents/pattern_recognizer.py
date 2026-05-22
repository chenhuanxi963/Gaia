"""
🔍 PatternRecognizer Agent — 跨游戏设计模式识别器

从基因组集合中:
1. 自动聚类设计标签
2. 发现共享设计模式
3. 识别基因共现规律
4. 检测反模式 (Anti-patterns)
5. 生成模式报告

输入: genomes (List[GameGenome])
输出: patterns, tag_clusters, co_occurrences, anti_patterns
"""

from typing import Dict, Any, List, Set
from collections import defaultdict
from core.agent_base import GaiaAgent, AgentResult, AgentStatus
from core.genome import GameGenome, DesignPattern


class PatternRecognizerAgent(GaiaAgent):
    """设计模式识别器 — 流水线第三层(并行)"""

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("PatternRecognizer", config)
        self.min_pattern_size = config.get("min_pattern_size", 2) if config else 2

    def execute(self, context: Dict[str, Any]) -> AgentResult:
        genomes: List[GameGenome] = context.get("genomes", [])

        if not genomes:
            return AgentResult(agent_name=self.name, status=AgentStatus.FAILED,
                             error="No genomes provided")

        # 1. 标签聚类
        tag_clusters = self._cluster_by_tags(genomes)

        # 2. 设计模式发现
        patterns = self._discover_patterns(tag_clusters)

        # 3. 基因共现分析
        co_occurrences = self._analyze_co_occurrences(genomes)

        # 4. 反模式检测
        anti_patterns = self._detect_anti_patterns(genomes)

        return AgentResult(
            agent_name=self.name, status=AgentStatus.COMPLETED,
            output={
                "patterns": patterns,
                "pattern_count": len(patterns),
                "tag_clusters": {k: len(v) for k, v in tag_clusters.items()},
                "co_occurrences": co_occurrences[:10],
                "anti_patterns": anti_patterns,
                "total_tags": len(tag_clusters),
                "total_co_occurrences": len(co_occurrences),
            },
            token_used=1000000,
        )

    def _cluster_by_tags(self, genomes: List[GameGenome]) -> Dict[str, List[str]]:
        """按标签聚类游戏"""
        clusters = defaultdict(list)
        for g in genomes:
            for tag in g.design_tags:
                clusters[tag].append(g.game_name)
        return dict(clusters)

    def _discover_patterns(self, tag_clusters: Dict[str, List[str]]) -> List[Dict]:
        """发现设计模式"""
        patterns = []
        for tag, games in sorted(tag_clusters.items(), key=lambda x: -len(x[1])):
            if len(games) >= self.min_pattern_size:
                patterns.append({
                    "pattern_name": f"pattern_{tag}",
                    "tag": tag, "game_count": len(games),
                    "games": games,
                    "strength": min(len(games) / 5, 1.0),
                    "category": self._classify_tag(tag),
                })
        return patterns

    def _classify_tag(self, tag: str) -> str:
        """分类设计标签"""
        mechanics = ["combat", "craft", "build", "stealth", "parkour", "shoot", "fight"]
        progression = ["level", "skill", "gear", "ability", "rogue"]
        world = ["open", "linear", "procedural", "hub", "metro"]
        if any(m in tag for m in mechanics): return "mechanic"
        if any(p in tag for p in progression): return "progression"
        if any(w in tag for w in world): return "world"
        return "general"

    def _analyze_co_occurrences(self, genomes: List[GameGenome]) -> List[Dict]:
        """基因共现分析"""
        pair_counts = defaultdict(int)
        for g in genomes:
            tags = g.design_tags
            for i, t1 in enumerate(tags):
                for t2 in tags[i+1:]:
                    pair = tuple(sorted([t1, t2]))
                    pair_counts[pair] += 1

        results = []
        for (t1, t2), count in sorted(pair_counts.items(), key=lambda x: -x[1]):
            results.append({
                "gene_pair": [t1, t2], "count": count,
                "frequency": count / len(genomes),
                "significance": "high" if count >= 2 else "medium" if count >= 1 else "low",
            })
        return results

    def _detect_anti_patterns(self, genomes: List[GameGenome]) -> List[str]:
        """检测反模式"""
        anti_patterns = []
        tags = [g.design_tags for g in genomes]
        all_tags = set()
        for t in tags: all_tags.update(t)

        isolated = [tag for tag in all_tags if sum(1 for t in tags if tag in t) == 1]
        if isolated:
            anti_patterns.append(f"Isolated genes (single occurrence): {len(isolated)} tags")

        # 矛盾基因对
        contradictions = [
            ("casual_difficulty", "punishing_difficulty"),
            ("linear_story", "emergent_storytelling"),
            ("low_poly_charm", "photorealistic"),
        ]
        for a, b in contradictions:
            games_with_both = [g.game_name for g in genomes if a in g.design_tags and b in g.design_tags]
            if games_with_both:
                anti_patterns.append(f"Contradiction: {a} + {b} in {games_with_both}")

        return anti_patterns
