"""
🛡️ GaiaCurator Agent — 设计质量审校+基因库持久化

基因库管理: 版本控制, 质量审校, 去重, 索引, 查询
"""
import os, json
from typing import Dict, Any, List
from core.agent_base import GaiaAgent, AgentResult, AgentStatus
from core.genome import GameGenome, DesignBlueprint


class GaiaCuratorAgent(GaiaAgent):
    """知识馆长 — 流水线第七层(终)"""

    def __init__(self, config=None):
        super().__init__("GaiaCurator", config)
        self.knowledge_dir = config.get("knowledge_dir", "/data/gaia/knowledge") if config else "/data/gaia/knowledge"
        os.makedirs(self.knowledge_dir, exist_ok=True)

    def execute(self, context):
        genomes = context.get("genomes", [])
        blueprints = context.get("blueprints", [])

        report = self._audit(genomes, blueprints)
        count = self._persist(genomes)
        self._build_index(genomes)

        return AgentResult(agent_name=self.name, status=AgentStatus.COMPLETED,
            output={"quality_report": report, "gene_library_size": count,
                    "knowledge_dir": self.knowledge_dir},
            token_used=600000)

    def _audit(self, genomes, blueprints):
        report = {"genomes": len(genomes), "blueprints": len(blueprints),
                  "issues": [], "warnings": [], "score": 0}
        for g in genomes:
            if not g.design_tags: report["warnings"].append(f"{g.game_name}: No tags")
            if g.coherence_score < 40: report["warnings"].append(f"{g.game_name}: Low coherence ({g.coherence_score})")
            if g.innovation_score > 85: report["issues"].append(f"{g.game_name}: Verify innovation claim ({g.innovation_score})")
            if not g.genre: report["issues"].append(f"{g.game_name}: No genre assigned")
        for bp in blueprints:
            if bp.compatibility_score < 0.4: report["warnings"].append(f"{bp.name}: Low compat ({bp.compatibility_score:.2f})")
            if not bp.novel_genes: report["warnings"].append(f"{bp.name}: No novel genes")
        n = max(len(genomes)+len(blueprints), 1)
        report["score"] = max(0, 100 - (len(report["issues"])+len(report["warnings"]))/n*30)
        return report

    def _persist(self, genomes):
        path = os.path.join(self.knowledge_dir, "gene_library.json")
        lib = {}
        if os.path.exists(path):
            with open(path) as f: lib = json.load(f)
        for g in genomes:
            key = f"{g.game_name}_{g.release_year}".lower().replace(" ", "_")
            lib[key] = g.to_dict()
        with open(path, "w") as f:
            json.dump(lib, f, indent=2, ensure_ascii=False)
        return len(lib)

    def _build_index(self, genomes):
        idx = {"by_engine": {}, "by_genre": {}, "by_tag": {}, "by_year": {}}
        for g in genomes:
            e = g.engine
            idx["by_engine"].setdefault(e, []).append(g.game_name)
            for genre in g.genre:
                idx["by_genre"].setdefault(genre, []).append(g.game_name)
            for tag in g.design_tags:
                idx["by_tag"].setdefault(tag, []).append(g.game_name)
            y = str(g.release_year)
            idx["by_year"].setdefault(y, []).append(g.game_name)
        with open(os.path.join(self.knowledge_dir, "index.json"), "w") as f:
            json.dump(idx, f, indent=2, ensure_ascii=False)
