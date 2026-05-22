"""
Gaia Visualization Engine — 基因组数据可视化

支持:
- 基因组雷达图
- 进化树DOT/ASCII渲染
- 距离矩阵热力图
- 标签共现网络
- 基因频率趋势图
- 设计空间2D投影
"""
import math, json
from typing import Dict, List, Any, Tuple
from collections import defaultdict, Counter


class Visualizer:
    """Gaia 可视化引擎"""
    
    def __init__(self, genomes: List = None):
        self.genomes = genomes or []
    
    # ---------- 雷达图 ----------
    def radar_data(self, genome) -> Dict[str, float]:
        """提取雷达图数据 (8维)"""
        return {
            "Innovation": genome.innovation_score,
            "Coherence": genome.coherence_score,
            "Difficulty": genome.difficulty_curve.death_penalty * 10,
            "Complexity": min(100, len(genome.design_tags) * 10),
            "Accessibility": (1 - genome.difficulty_curve.death_penalty / 10) * 100,
            "Replayability": 50 + len(genome.mechanics.unique_mechanics) * 5,
            "Social": 80 if genome.mechanics.has_coop else 30,
            "Immersion": genome.difficulty_curve.has_dynamic_difficulty * 50 + 50,
        }
    
    def radar_ascii(self, genome, radius: int = 6) -> str:
        """ASCII雷达图"""
        data = self.radar_data(genome)
        axes = list(data.keys())
        values = [data[a] / 100 for a in axes]
        n = len(axes)
        
        lines = [f"🎯 Radar: {genome.game_name}"]
        lines.append("=" * 40)
        
        for i, (axis, val) in enumerate(zip(axes, values)):
            bar_len = int(val * 25)
            bar = "█" * bar_len + "░" * (25 - bar_len)
            lines.append(f"  {axis:<15s} {bar} {val*100:.0f}")
        
        return "\n".join(lines)
    
    # ---------- 距离矩阵热力图 ----------
    def distance_heatmap(self, genomes, labels: List[str] = None) -> str:
        """距离矩阵文本热力图"""
        from core.phylogeny import compute_genome_similarity
        labels = labels or [g.game_name[:12] for g in genomes]
        n = len(genomes)
        if n > 15:
            return f"Too many genomes for heatmap ({n} > 15)"
        
        matrix = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i != j:
                    matrix[i][j] = 1.0 - compute_genome_similarity(genomes[i], genomes[j])
        
        from core.utils import heatmap
        return heatmap(matrix, labels, "📊 Genome Distance Matrix")
    
    # ---------- 标签云 ----------
    def tag_cloud(self, genomes, top_n: int = 20) -> str:
        """生成设计标签云"""
        tag_counts = Counter()
        for g in genomes:
            for tag in g.design_tags:
                tag_counts[tag] += 1
        
        total = len(genomes)
        lines = ["🏷️  Design Gene Cloud", "=" * 50]
        
        for tag, count in tag_counts.most_common(top_n):
            freq = count / total
            size = "LARGE" if freq > 0.5 else "MEDIUM" if freq > 0.3 else "small"
            bar = "▓" * min(int(freq * 40), 40)
            lines.append(f"  [{size:>6s}] {tag:<30s} {bar} {freq:.1%}")
        
        return "\n".join(lines)
    
    # ---------- 创新度分布 ----------
    def innovation_histogram(self, genomes, bins: int = 10) -> str:
        """创新度分布直方图"""
        scores = [g.innovation_score for g in genomes]
        if not scores:
            return "No data"
        
        mn, mx = min(scores), max(scores)
        bin_width = max((mx - mn) / bins, 1)
        
        histogram = [0] * bins
        for s in scores:
            idx = min(int((s - mn) / bin_width), bins - 1)
            histogram[idx] += 1
        
        lines = [f"📊 Innovation Score Distribution (n={len(scores)})", "=" * 50]
        max_count = max(histogram) if histogram else 1
        
        for i, count in enumerate(histogram):
            lo = mn + i * bin_width
            hi = lo + bin_width
            bar = "█" * int(count / max_count * 40)
            lines.append(f"  {lo:5.0f}-{hi:5.0f} {count:3d} {bar}")
        
        return "\n".join(lines)
    
    # ---------- 共现网络 ----------
    def cooccurrence_network(self, genomes, top_n: int = 10) -> str:
        """基因共现网络 (文本版)"""
        from core.analytics import AnalyticsEngine
        engine = AnalyticsEngine(genomes)
        corrs = engine.find_correlations(0.2)
        
        lines = ["🔗 Gene Co-occurrence Network", "=" * 50]
        
        for c in corrs[:top_n]:
            g1, g2 = c["gene_pair"]
            strength = c["strength"]
            icon = "╋" if strength == "strong" else "┿" if strength == "moderate" else "─"
            lines.append(f"  {g1:<25s} {icon}──{icon} {g2:<25s} φ={c['phi_coefficient']:.3f}")
        
        return "\n".join(lines)
    
    # ---------- 时间线 ----------
    def timeline(self, genomes) -> str:
        """游戏设计时间线"""
        sorted_g = sorted(genomes, key=lambda g: g.release_year)
        lines = ["📅 Design Timeline", "=" * 50]
        
        for g in sorted_g:
            bar = "★" * int(g.innovation_score / 20) + "☆" * (5 - int(g.innovation_score / 20))
            lines.append(f"  {g.release_year} │ {bar} {g.game_name}")
        
        return "\n".join(lines)
    
    # ---------- 综合仪表盘 ----------
    def dashboard(self, genomes) -> str:
        """综合可视化仪表盘"""
        lines = [
            "╔" + "═" * 68 + "╗",
            "║" + "  🧬 GAIA VISUALIZATION DASHBOARD".ljust(68) + "║",
            "╚" + "═" * 68 + "╝",
            "",
            self.tag_cloud(genomes),
            "",
            self.innovation_histogram(genomes),
            "",
            self.cooccurrence_network(genomes),
            "",
            self.timeline(genomes),
        ]
        return "\n".join(lines)
    
    # ---------- 2D 投影 ----------
    def project_2d(self, genomes) -> Dict[str, List[float]]:
        """简单的2D设计空间投影 (创新度 vs 难度)"""
        return {
            "x": [g.innovation_score for g in genomes],
            "y": [g.difficulty_curve.death_penalty * 10 for g in genomes],
            "labels": [g.game_name for g in genomes],
            "colors": ["#00d4aa" if g.mechanics.has_coop else "#d44000" for g in genomes],
        }
    
    def scatter_ascii(self, genomes, width: int = 40, height: int = 15) -> str:
        """ASCII散点图 (创新度 vs 难度惩罚)"""
        data = self.project_2d(genomes)
        xs, ys, labels = data["x"], data["y"], data["labels"]
        
        if not xs:
            return "No data"
        
        grid = [[" " for _ in range(width)] for _ in range(height)]
        
        for i, (x, y, label) in enumerate(zip(xs, ys, labels)):
            px = int(x / 100 * (width - 1))
            py = height - 1 - int(y / 100 * (height - 1))
            px = max(0, min(px, width - 1))
            py = max(0, min(py, height - 1))
            grid[py][px] = "●"
        
        header = "🎯 Design Space: Innovation (x) vs Difficulty Penalty (y)"
        rows = [header, "  " + "─" * width]
        for row in grid:
            rows.append("  │" + "".join(row) + "│")
        rows.append("  " + "─" * width)
        
        return "\n".join(rows)
