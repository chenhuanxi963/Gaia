"""
Gaia Utilities — 通用工具函数和辅助类

包含:
- 基因库序列化/反序列化
- 基因组批量处理
- 可视化辅助
- 文件操作
- 统计函数
"""
import os, json, math, hashlib, time, csv
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass, field
from collections import Counter, defaultdict

from core.genome import GameGenome, DesignBlueprint, DesignPattern


# ============================================================
# 基因库管理
# ============================================================

def load_gene_library(path: str = "/data/gaia/knowledge/gene_library.json") -> Dict[str, Any]:
    """加载基因库"""
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def save_gene_library(library: Dict[str, Any], path: str = "/data/gaia/knowledge/gene_library.json"):
    """保存基因库"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(library, f, indent=2, ensure_ascii=False)


def genomes_from_library(library: Dict) -> List[GameGenome]:
    """从基因库字典创建Genome对象列表"""
    genomes = []
    for key, data in library.items():
        try:
            g = GameGenome(**data)
            genomes.append(g)
        except Exception:
            pass
    return genomes


def merge_gene_libraries(*paths: str, output: str = "/data/gaia/knowledge/merged_library.json") -> int:
    """合并多个基因库"""
    merged = {}
    for path in paths:
        if os.path.exists(path):
            with open(path) as f:
                merged.update(json.load(f))
    save_gene_library(merged, output)
    return len(merged)


# ============================================================
# 统计分析
# ============================================================

def compute_descriptive_stats(values: List[float]) -> Dict[str, float]:
    """计算描述性统计"""
    if not values:
        return {"count": 0}
    n = len(values)
    mean = sum(values) / n
    sorted_vals = sorted(values)
    variance = sum((v - mean) ** 2 for v in values) / n
    return {
        "count": n, "mean": mean, "median": sorted_vals[n//2],
        "std": math.sqrt(variance), "min": min(values), "max": max(values),
        "q25": sorted_vals[n//4], "q75": sorted_vals[3*n//4],
        "range": max(values) - min(values),
    }


def compute_entropy(counts: Dict[Any, int]) -> float:
    """计算香农熵 (多样性指标)"""
    total = sum(counts.values())
    if total == 0:
        return 0.0
    entropy = 0.0
    for count in counts.values():
        if count > 0:
            p = count / total
            entropy -= p * math.log2(p)
    return entropy


def jaccard_similarity(set_a: set, set_b: set) -> float:
    """Jaccard相似度"""
    if not set_a and not set_b:
        return 1.0
    intersection = len(set_a & set_b)
    union = len(set_a | set_b)
    return intersection / union if union > 0 else 0.0


# ============================================================
# 可视化辅助
# ============================================================

def sparkline(values: List[float], width: int = 20) -> str:
    """生成sparkline文本"""
    if not values:
        return ""
    mn, mx = min(values), max(values)
    if mx == mn:
        return "─" * min(len(values), width)
    chars = "▁▂▃▄▅▆▇█"
    result = []
    step = max(1, len(values) // width)
    for i in range(0, len(values), step):
        normalized = (values[i] - mn) / (mx - mn)
        idx = min(int(normalized * (len(chars) - 1)), len(chars) - 1)
        result.append(chars[idx])
    return "".join(result)


def bar_chart(data: Dict[str, float], width: int = 30, title: str = "") -> str:
    """生成水平柱状图"""
    if not data:
        return ""
    lines = [title] if title else []
    max_val = max(data.values()) if data.values() else 1
    max_label_len = max(len(k) for k in data.keys()) if data else 10
    for label, value in sorted(data.items(), key=lambda x: -x[1]):
        bar_len = int(value / max_val * width)
        bar = "█" * bar_len
        lines.append(f"  {label:<{max_label_len}} {value:>6.1f} {bar}")
    return "\n".join(lines)


def heatmap(matrix: List[List[float]], labels: List[str], title: str = "") -> str:
    """生成热力图文本"""
    if not matrix:
        return ""
    lines = [title] if title else []
    max_label = max(len(l) for l in labels) if labels else 5
    header = " " * max_label + "".join(f"{l[:4]:>5}" for l in labels)
    lines.append(header)
    chars = " .:-=+*#%@"
    for i, row in enumerate(matrix):
        line = f"{labels[i]:<{max_label}}"
        for val in row:
            idx = min(int(val * (len(chars) - 1)), len(chars) - 1)
            line += f"  {chars[idx]}  "
        lines.append(line)
    return "\n".join(lines)


# ============================================================
# 批量处理
# ============================================================

def batch_process(genomes: List[GameGenome],
                  processor: Callable[[GameGenome], Any],
                  batch_size: int = 10,
                  progress: bool = False) -> List[Any]:
    """批量处理基因组"""
    results = []
    total = len(genomes)
    for i in range(0, total, batch_size):
        batch = genomes[i:i+batch_size]
        for g in batch:
            results.append(processor(g))
        if progress:
            print(f"  Progress: {min(i+batch_size, total)}/{total}")
    return results


def parallel_map(genomes: List[GameGenome],
                 func: Callable[[GameGenome], Any],
                 workers: int = 4) -> List[Any]:
    """并行映射处理"""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    results = [None] * len(genomes)
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {executor.submit(func, g): i for i, g in enumerate(genomes)}
        for future in as_completed(futures):
            results[futures[future]] = future.result()
    return results


# ============================================================
# 导出
# ============================================================

def export_to_csv(genomes: List[GameGenome], path: str):
    """导出基因组到CSV"""
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "engine", "genre", "year", "innovation", "coherence", "tags"])
        for g in genomes:
            writer.writerow([
                g.game_name, g.engine, "|".join(g.genre), g.release_year,
                g.innovation_score, g.coherence_score, "|".join(g.design_tags),
            ])


def export_to_markdown(genomes: List[GameGenome], path: str):
    """导出基因组到Markdown表格"""
    with open(path, "w") as f:
        f.write("| 游戏 | 引擎 | 类型 | 创新 | 一致性 |\n")
        f.write("|------|------|------|------|--------|\n")
        for g in sorted(genomes, key=lambda x: -x.innovation_score):
            f.write(f"| {g.game_name} | {g.engine} | {', '.join(g.genre[:2])} | {g.innovation_score:.0f} | {g.coherence_score:.0f} |\n")


# ============================================================
# 哈希和指纹
# ============================================================

def genome_fingerprint(genome: GameGenome) -> str:
    """生成基因组指纹 (用于去重/对比)"""
    data = f"{genome.game_name}:{genome.engine}:{genome.release_year}:{sorted(genome.design_tags)}"
    return hashlib.sha256(data.encode()).hexdigest()[:16]


def deduplicate_genomes(genomes: List[GameGenome]) -> List[GameGenome]:
    """基因组去重"""
    seen = set()
    unique = []
    for g in genomes:
        fp = genome_fingerprint(g)
        if fp not in seen:
            seen.add(fp)
            unique.append(g)
    return unique


# ============================================================
# 搜索和过滤
# ============================================================

def search_genomes(genomes: List[GameGenome],
                   query: str = "",
                   engine: str = "",
                   genre: str = "",
                   tag: str = "",
                   min_innovation: float = 0,
                   max_year: int = 9999) -> List[GameGenome]:
    """多条件搜索基因组"""
    results = genomes
    if query:
        results = [g for g in results if query.lower() in g.game_name.lower()]
    if engine:
        results = [g for g in results if engine.lower() in g.engine.lower()]
    if genre:
        results = [g for g in results if any(genre.lower() in ge.lower() for ge in g.genre)]
    if tag:
        results = [g for g in results if any(tag.lower() in t.lower() for t in g.design_tags)]
    if min_innovation:
        results = [g for g in results if g.innovation_score >= min_innovation]
    if max_year < 9999:
        results = [g for g in results if g.release_year <= max_year]
    return results


def find_similar(genome: GameGenome, pool: List[GameGenome],
                 top_k: int = 5, threshold: float = 0.3) -> List[Tuple[GameGenome, float]]:
    """查找相似基因组"""
    from core.phylogeny import compute_genome_similarity
    scored = []
    for g in pool:
        if g.genome_id == genome.genome_id:
            continue
        sim = compute_genome_similarity(genome, g)
        if sim > threshold:
            scored.append((g, sim))
    return sorted(scored, key=lambda x: -x[1])[:top_k]
