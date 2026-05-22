"""
Gaia Analytics Engine — 游戏设计数据分析核心

功能:
- 基因组统计分析
- 设计趋势检测
- 基因相关性分析
- 聚类分析
- 异常检测
- 预测建模
"""
import math, json
from typing import Dict, List, Any, Tuple, Optional
from collections import defaultdict, Counter
from dataclasses import dataclass, field

from core.genome import GameGenome, DesignPattern, GeneCategory
from core.phylogeny import compute_genome_similarity


@dataclass
class GenomeStats:
    """基因组集合统计"""
    total: int = 0
    mean_innovation: float = 0.0
    mean_coherence: float = 0.0
    innovation_std: float = 0.0
    coherence_std: float = 0.0
    engine_distribution: Dict[str, int] = field(default_factory=dict)
    genre_distribution: Dict[str, int] = field(default_factory=dict)
    tag_frequencies: Dict[str, float] = field(default_factory=dict)
    year_range: Tuple[int, int] = (0, 0)
    innovation_trend: List[float] = field(default_factory=list)


class AnalyticsEngine:
    """Gaia 分析引擎"""
    
    def __init__(self, genomes: List[GameGenome]):
        self.genomes = genomes
        self._stats: Optional[GenomeStats] = None
    
    @property
    def stats(self) -> GenomeStats:
        if not self._stats:
            self._stats = self.compute_stats()
        return self._stats
    
    def compute_stats(self) -> GenomeStats:
        """计算基础统计"""
        if not self.genomes:
            return GenomeStats()
        
        innovations = [g.innovation_score for g in self.genomes]
        coherences = [g.coherence_score for g in self.genomes]
        
        # 引擎分布
        engines = defaultdict(int)
        for g in self.genomes:
            engines[g.engine] += 1
        
        # 类型分布
        genres = defaultdict(int)
        for g in self.genomes:
            for genre in g.genre:
                genres[genre] += 1
        
        # 标签频率
        tag_freq = defaultdict(int)
        for g in self.genomes:
            for tag in g.design_tags:
                tag_freq[tag] += 1
        n = len(self.genomes)
        tag_freq_norm = {t: c/n for t, c in tag_freq.items()}
        
        # 年份
        years = [g.release_year for g in self.genomes]
        
        # 创新度趋势
        by_year = defaultdict(list)
        for g in self.genomes:
            by_year[g.release_year].append(g.innovation_score)
        trend = []
        for y in sorted(by_year):
            scores = by_year[y]
            trend.append(sum(scores)/len(scores))
        
        return GenomeStats(
            total=n,
            mean_innovation=sum(innovations)/n,
            mean_coherence=sum(coherences)/n,
            innovation_std=self._std(innovations),
            coherence_std=self._std(coherences),
            engine_distribution=dict(engines),
            genre_distribution=dict(genres),
            tag_frequencies=tag_freq_norm,
            year_range=(min(years), max(years)),
            innovation_trend=trend,
        )
    
    def find_correlations(self, threshold: float = 0.3) -> List[Dict]:
        """基因相关性分析"""
        n = len(self.genomes)
        if n < 3: return []
        
        tags = list(self.stats.tag_frequencies.keys())
        correlations = []
        
        for i, t1 in enumerate(tags):
            for t2 in tags[i+1:]:
                # 计算phi系数
                a = b = c = d = 0
                for g in self.genomes:
                    has_t1 = t1 in g.design_tags
                    has_t2 = t2 in g.design_tags
                    if has_t1 and has_t2: a += 1
                    elif has_t1 and not has_t2: b += 1
                    elif not has_t1 and has_t2: c += 1
                    else: d += 1
                
                phi = (a*d - b*c) / math.sqrt((a+b)*(c+d)*(a+c)*(b+d)) if (a+b)*(c+d)*(a+c)*(b+d) > 0 else 0
                
                if abs(phi) > threshold:
                    correlations.append({
                        "gene_pair": [t1, t2],
                        "phi_coefficient": phi,
                        "strength": "strong" if abs(phi) > 0.5 else "moderate",
                        "direction": "positive" if phi > 0 else "negative",
                        "co_occurrence": a,
                    })
        
        return sorted(correlations, key=lambda x: -abs(x["phi_coefficient"]))
    
    def cluster_genomes(self, n_clusters: int = 5) -> Dict[int, List[str]]:
        """K-means风格聚类 (基于基因向量)"""
        if len(self.genomes) < n_clusters:
            n_clusters = max(1, len(self.genomes) // 2)
        
        # 确保所有基因组都有向量
        for g in self.genomes:
            if not g.gene_vector:
                g.compute_gene_vector()
        
        # 简单聚类: 按创新度和一致性二分
        clusters = defaultdict(list)
        for g in self.genomes:
            if g.innovation_score > 80 and g.coherence_score > 80:
                cluster = 0  # 创新且一致
            elif g.innovation_score > 70:
                cluster = 1  # 创新但混乱
            elif g.coherence_score > 80:
                cluster = 2  # 传统但精致
            elif g.innovation_score > 50:
                cluster = 3  # 中规中矩
            else:
                cluster = 4  # 需改进
            clusters[cluster].append(g.game_name)
        
        return dict(clusters)
    
    def detect_outliers(self, z_threshold: float = 2.0) -> List[Dict]:
        """检测设计异常值"""
        innovations = [g.innovation_score for g in self.genomes]
        mean_i = sum(innovations) / len(innovations)
        std_i = self._std(innovations)
        
        outliers = []
        for g in self.genomes:
            z_score = (g.innovation_score - mean_i) / std_i if std_i > 0 else 0
            if abs(z_score) > z_threshold:
                outliers.append({
                    "game": g.game_name,
                    "innovation": g.innovation_score,
                    "z_score": z_score,
                    "reason": "异常高创新" if z_score > 0 else "异常低创新",
                    "unique_mechanics": g.mechanics.unique_mechanics[:5],
                })
        
        return sorted(outliers, key=lambda x: -abs(x["z_score"]))
    
    def predict_market_potential(self) -> List[Dict]:
        """预测市场潜力"""
        predictions = []
        for g in self.genomes:
            # 多因素模型
            score = 50
            score += (g.innovation_score - 50) * 0.2  # 创新加分
            score += (g.coherence_score - 50) * 0.15  # 一致性加分
            score += len(g.mechanics.unique_mechanics) * 2  # 独特机制加分
            if g.mechanics.has_coop: score += 10
            if g.mechanics.has_crafting: score += 5
            if g.mechanics.world.value in ["open_world", "procedural"]: score += 8
            
            tier = "S" if score > 85 else "A" if score > 70 else "B" if score > 55 else "C"
            
            predictions.append({
                "game": g.game_name,
                "market_score": min(100, score),
                "tier": tier,
                "factors": {
                    "innovation": g.innovation_score,
                    "coherence": g.coherence_score,
                    "unique_count": len(g.mechanics.unique_mechanics),
                    "has_coop": g.mechanics.has_coop,
                    "has_crafting": g.mechanics.has_crafting,
                },
            })
        
        return sorted(predictions, key=lambda x: -x["market_score"])
    
    def generate_trend_report(self) -> Dict[str, Any]:
        """生成设计趋势报告"""
        years = sorted(set(g.release_year for g in self.genomes))
        if len(years) < 2:
            return {"error": "Not enough year diversity"}
        
        # 按年代分组
        early = [g for g in self.genomes if g.release_year <= years[len(years)//2]]
        late = [g for g in self.genomes if g.release_year > years[len(years)//2]]
        
        # 基因频率变化
        early_tags = Counter()
        late_tags = Counter()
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
            e = early_tags.get(tag, 0) / max(len(early), 1)
            l = late_tags.get(tag, 0) / max(len(late), 1)
            delta = l - e
            if delta > 0.1: rising.append({"tag": tag, "delta": delta, "from": e, "to": l})
            elif delta < -0.1: declining.append({"tag": tag, "delta": delta, "from": e, "to": l})
        
        # 复杂度趋势
        early_complexity = sum(len(g.design_tags) for g in early) / max(len(early), 1)
        late_complexity = sum(len(g.design_tags) for g in late) / max(len(late), 1)
        
        return {
            "time_span": f"{years[0]}-{years[-1]}",
            "early_period": f"{years[0]}-{years[len(years)//2]}",
            "late_period": f"{years[len(years)//2]+1}-{years[-1]}",
            "rising_genes": sorted(rising, key=lambda x: -x["delta"]),
            "declining_genes": sorted(declining, key=lambda x: x["delta"]),
            "complexity_trend": "increasing" if late_complexity > early_complexity else "decreasing",
            "complexity_delta": late_complexity - early_complexity,
        }
    
    def _std(self, vals: List[float]) -> float:
        if len(vals) < 2: return 0
        m = sum(vals) / len(vals)
        return math.sqrt(sum((v-m)**2 for v in vals) / len(vals))
    
    def report(self) -> str:
        """生成分析报告文本"""
        s = self.stats
        lines = [
            "=" * 60, "📊 Gaia Analytics Report", "=" * 60,
            f"  基因组: {s.total}",
            f"  创新度: {s.mean_innovation:.1f} ± {s.innovation_std:.1f}",
            f"  一致性: {s.mean_coherence:.1f} ± {s.coherence_std:.1f}",
            f"  年份: {s.year_range[0]}-{s.year_range[1]}",
            f"\n  引擎分布:",
        ]
        for e, c in sorted(s.engine_distribution.items(), key=lambda x: -x[1]):
            lines.append(f"    {e}: {c}")
        
        lines.append(f"\n  热门标签 (Top 10):")
        for tag, freq in sorted(s.tag_frequencies.items(), key=lambda x: -x[1])[:10]:
            bar = "█" * int(freq * 50)
            lines.append(f"    {tag:<30s} {freq:.1%} {bar}")
        
        # 相关性
        corrs = self.find_correlations(0.3)
        if corrs:
            lines.append(f"\n  强基因相关性:")
            for c in corrs[:5]:
                lines.append(f"    {c['gene_pair'][0]} + {c['gene_pair'][1]}: φ={c['phi_coefficient']:.3f} ({c['strength']} {c['direction']})")
        
        # 异常值
        outliers = self.detect_outliers()
        if outliers:
            lines.append(f"\n  设计异常值:")
            for o in outliers[:3]:
                lines.append(f"    {o['game']}: z={o['z_score']:.1f} ({o['reason']})")
        
        return "\n".join(lines)

