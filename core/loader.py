"""
Gaia Data Loader — 批量游戏数据导入与预处理

支持:
- 从文件系统批量扫描
- 从JSON/CSV导入基因库
- 基因组归一化和验证
- 缺失数据补全
- 数据质量报告
"""
import os, json, csv
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from core.genome import GameGenome, MechanicFingerprint, DifficultyCurve


@dataclass
class DataQualityReport:
    total_games: int = 0
    valid_genomes: int = 0
    missing_genres: int = 0
    missing_tags: int = 0
    missing_engine: int = 0
    duplicate_genomes: int = 0
    low_confidence: int = 0
    issues: List[str] = None
    
    def __post_init__(self):
        if self.issues is None: self.issues = []


class DataLoader:
    """批量数据加载器"""
    
    def __init__(self):
        self.loaded_genomes: List[GameGenome] = []
        self.quality_report: Optional[DataQualityReport] = None
    
    def load_from_directory(self, directory: str, recursive: bool = True) -> List[GameGenome]:
        """从目录批量加载基因组JSON文件"""
        genomes = []
        pattern = "**/genome*.json" if recursive else "genome*.json"
        
        import glob
        for path in glob.glob(os.path.join(directory, pattern), recursive=recursive):
            try:
                with open(path) as f:
                    data = json.load(f)
                if isinstance(data, list):
                    for item in data:
                        g = self._dict_to_genome(item)
                        if g: genomes.append(g)
                else:
                    g = self._dict_to_genome(data)
                    if g: genomes.append(g)
            except (json.JSONDecodeError, KeyError) as e:
                pass
        
        self.loaded_genomes = genomes
        self._validate()
        return genomes
    
    def load_from_json(self, path: str) -> List[GameGenome]:
        """从单个JSON文件加载基因库"""
        with open(path) as f:
            data = json.load(f)
        
        genomes = []
        if isinstance(data, dict):
            for key, item in data.items():
                g = self._dict_to_genome(item)
                if g: genomes.append(g)
        
        self.loaded_genomes = genomes
        self._validate()
        return genomes
    
    def load_from_csv(self, path: str) -> List[GameGenome]:
        """从CSV文件加载基因组"""
        genomes = []
        with open(path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                g = GameGenome(
                    game_name=row.get("name", ""),
                    engine=row.get("engine", "unknown"),
                    genre=row.get("genre", "").split("|") if row.get("genre") else [],
                    release_year=int(row.get("year", 2020)),
                    design_tags=row.get("tags", "").split("|") if row.get("tags") else [],
                    innovation_score=float(row.get("innovation", 50)),
                    coherence_score=float(row.get("coherence", 50)),
                )
                genomes.append(g)
        
        self.loaded_genomes = genomes
        self._validate()
        return genomes
    
    def _dict_to_genome(self, data: Dict) -> Optional[GameGenome]:
        """字典转Genome对象"""
        try:
            return GameGenome(
                game_name=data.get("game_name", ""),
                engine=data.get("engine", "unknown"),
                genre=data.get("genre", []),
                release_year=data.get("release_year", 2020),
                developer=data.get("developer", ""),
                design_tags=data.get("design_tags", []),
                innovation_score=data.get("innovation_score", 50),
                coherence_score=data.get("coherence_score", 50),
                mechanics=MechanicFingerprint(
                    unique_mechanics=data.get("mechanics", {}).get("unique_mechanics", []),
                ),
                difficulty_curve=DifficultyCurve(
                    death_penalty=data.get("difficulty", {}).get("death_penalty", 5),
                ),
            )
        except:
            return None
    
    def _validate(self) -> DataQualityReport:
        """验证数据质量"""
        report = DataQualityReport(total_games=len(self.loaded_genomes))
        
        seen_names = set()
        for g in self.loaded_genomes:
            if not g.game_name:
                continue
            
            report.valid_genomes += 1
            
            if not g.genre:
                report.missing_genres += 1
                report.issues.append(f"Missing genre: {g.game_name}")
            
            if not g.design_tags:
                report.missing_tags += 1
                report.issues.append(f"Missing tags: {g.game_name}")
            
            if g.engine == "unknown" or not g.engine:
                report.missing_engine += 1
            
            if g.game_name in seen_names:
                report.duplicate_genomes += 1
            seen_names.add(g.game_name)
        
        self.quality_report = report
        return report
    
    def normalize_genomes(self) -> List[GameGenome]:
        """基因组归一化 — 补全缺失数据"""
        for g in self.loaded_genomes:
            # 如果无标签，从机制推断
            if not g.design_tags:
                m = g.mechanics
                tags = []
                if hasattr(m, 'has_crafting') and m.has_crafting: tags.append("crafting_system")
                if hasattr(m, 'has_coop') and m.has_coop: tags.append("coop")
                if hasattr(m, 'has_base_building') and m.has_base_building: tags.append("base_building")
                g.design_tags = tags
            
            # 计算基因向量
            if not g.gene_vector:
                g.compute_gene_vector(32)
        
        return self.loaded_genomes
    
    def merge_libraries(self, *library_paths: str) -> List[GameGenome]:
        """合并多个基因库"""
        merged = {}
        for path in library_paths:
            if not os.path.exists(path):
                continue
            with open(path) as f:
                data = json.load(f)
            if isinstance(data, dict):
                merged.update(data)
        
        genomes = []
        for key, item in merged.items():
            g = self._dict_to_genome(item)
            if g: genomes.append(g)
        
        self.loaded_genomes = genomes
        self._validate()
        return genomes
    
    def export_quality_report(self) -> str:
        """导出数据质量报告"""
        if not self.quality_report:
            self._validate()
        
        r = self.quality_report
        lines = [
            "=" * 50, "📊 Data Quality Report", "=" * 50,
            f"  Total games: {r.total_games}",
            f"  Valid genomes: {r.valid_genomes}",
            f"  Missing genres: {r.missing_genres}",
            f"  Missing tags: {r.missing_tags}",
            f"  Missing engine: {r.missing_engine}",
            f"  Duplicates: {r.duplicate_genomes}",
            f"  Quality score: {(r.valid_genomes - len(r.issues)) / max(r.total_games, 1) * 100:.0f}%",
        ]
        
        if r.issues:
            lines.append(f"\n  Issues ({len(r.issues)}):")
            for issue in r.issues[:10]:
                lines.append(f"    - {issue}")
        
        return "\n".join(lines)
    
    def auto_discover_games(self, root_dir: str) -> List[Dict]:
        """自动发现游戏目录并返回基本信息"""
        from adapters.engine_adapter import EngineAdapter
        games = []
        
        if not os.path.exists(root_dir):
            return games
        
        for entry in sorted(os.listdir(root_dir)):
            game_path = os.path.join(root_dir, entry)
            if not os.path.isdir(game_path): continue
            if entry.startswith("."): continue
            
            engine_info = EngineAdapter.detect_engine(game_path)
            size_mb = self._dir_size(game_path) / (1024*1024)
            
            games.append({
                "name": entry,
                "path": game_path,
                "engine": engine_info.engine_name if engine_info else "unknown",
                "engine_confidence": engine_info.confidence if engine_info else 0,
                "size_mb": round(size_mb, 1),
                "file_count": self._file_count(game_path),
            })
        
        return sorted(games, key=lambda g: g["name"])
    
    def _dir_size(self, path: str) -> int:
        total = 0
        try:
            for root, dirs, files in os.walk(path):
                for f in files:
                    try: total += os.path.getsize(os.path.join(root, f))
                    except: pass
        except: pass
        return total
    
    def _file_count(self, path: str) -> int:
        count = 0
        try:
            for root, dirs, files in os.walk(path):
                count += len(files)
        except: pass
        return count

