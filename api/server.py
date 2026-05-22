"""
Gaia — Expanded API Server

13核心端点 + 新增: 分析/市场预测/分类/Dashboard/基因搜索
"""
import json, os, time, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from core.genome import GameGenome, DesignBlueprint
from core.pipeline import DAGPipeline
from core.analytics import AnalyticsEngine
from core.market import MarketPredictor
from core.classifier import GameClassifier
from dashboard.router import router as dashboard_router

app = FastAPI(title="Gaia — AI Game Design Evolution Engine", version="0.2.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(dashboard_router)

GENE_LIBRARY: Dict[str, Dict] = {}
KNOWLEDGE_DIR = "/data/gaia/knowledge"

# ===== Pydantic Models =====
class ExtractRequest(BaseModel):
    game_path: str; game_name: str; engine: str = "unknown"; genre: List[str] = []

class PhylogenyRequest(BaseModel):
    game_names: List[str]; tree_name: str = "default"; method: str = "upgma"

class SynthesizeRequest(BaseModel):
    parent_games: List[str]; mutation_rate: float = 0.3; target_name: str = "Synthesis"

class PredictRequest(BaseModel):
    genes: List[str]

# ===== Core Endpoints =====
@app.get("/health")
async def health():
    lib = _load_library()
    return {"status": "ok", "version": "0.2.0", "gene_library_size": len(lib) or len(GENE_LIBRARY), "modules": ["analytics", "market", "classifier", "dashboard"]}

@app.post("/api/v1/extract-genome")
async def extract_genome(req: ExtractRequest):
    from agents.genome_extractor import GenomeExtractorAgent
    agent = GenomeExtractorAgent()
    result = agent.run({"game_path": req.game_path, "game_name": req.game_name, "engine": req.engine, "genre": req.genre})
    if result.status.value == "failed": raise HTTPException(500, result.error)
    g = result.output.get("genome", result.output.get("genome_object"))
    d = g.to_dict() if hasattr(g, 'to_dict') else g
    GENE_LIBRARY[req.game_name.lower().replace(" ", "_")] = d
    return {"status": "completed", "genome": d, "token_used": result.token_used}

@app.post("/api/v1/build-phylogeny")
async def build_phylogeny(req: PhylogenyRequest):
    from agents.phylogeny_mapper import PhylogenyMapperAgent
    lib = _load_library()
    genomes = [GameGenome(**lib[k]) for k in lib if any(n.lower() in k for n in req.game_names)]
    if len(genomes) < 2: raise HTTPException(400, "Need >=2 genomes in library")
    agent = PhylogenyMapperAgent({"method": req.method})
    result = agent.run({"genomes": genomes, "tree_name": req.tree_name})
    return {"status": "completed", "visualization": result.output.get("visualization_ascii"), "depth": result.output.get("depth")}

@app.post("/api/v1/synthesize")
async def synthesize(req: SynthesizeRequest):
    from agents.design_synthesizer import DesignSynthesizerAgent
    lib = _load_library()
    parents = [GameGenome(**lib[k]) for k in lib if any(n.lower() in k for n in req.parent_games)]
    if len(parents) < 2: raise HTTPException(400, "Need >=2 parent games")
    agent = DesignSynthesizerAgent({"mutation_rate": req.mutation_rate})
    result = agent.run({"parent_genomes": parents, "mutation_rate": req.mutation_rate, "target_name": req.target_name})
    bp = result.output.get("blueprint")
    return {"status": "completed", "blueprint": bp.to_dict() if hasattr(bp, 'to_dict') else str(bp) if bp else None}

@app.post("/api/v1/predict-compatibility")
async def predict_compat(req: PredictRequest):
    from agents.compatibility_check import CompatibilityCheckAgent
    from core.genome import DesignBlueprint
    bp = DesignBlueprint(name="temp"); bp.novel_genes = req.genes
    agent = CompatibilityCheckAgent()
    result = agent.run({"blueprint": bp})
    return {"status": "completed", **{k: v for k, v in result.output.items()}}

# ===== Analytics Endpoints =====
@app.get("/api/v1/analytics/report")
async def analytics_report():
    lib = _load_library(); genomes = [GameGenome(**d) for d in lib.values()]
    engine = AnalyticsEngine(genomes)
    return {"report": engine.report(), "stats": engine.stats.__dict__ if hasattr(engine.stats, '__dict__') else {}}

@app.get("/api/v1/analytics/correlations")
async def correlations(threshold: float = 0.3):
    lib = _load_library(); genomes = [GameGenome(**d) for d in lib.values()]
    return AnalyticsEngine(genomes).find_correlations(threshold)

@app.get("/api/v1/analytics/clusters")
async def clusters(n: int = 5):
    lib = _load_library(); genomes = [GameGenome(**d) for d in lib.values()]
    return AnalyticsEngine(genomes).cluster_genomes(n)

@app.get("/api/v1/analytics/outliers")
async def outliers(z: float = 2.0):
    lib = _load_library(); genomes = [GameGenome(**d) for d in lib.values()]
    return AnalyticsEngine(genomes).detect_outliers(z)

@app.get("/api/v1/analytics/trends")
async def trends():
    lib = _load_library(); genomes = [GameGenome(**d) for d in lib.values()]
    return AnalyticsEngine(genomes).generate_trend_report()

# ===== Market Endpoints =====
@app.get("/api/v1/market/predict/{game_name}")
async def market_predict(game_name: str):
    lib = _load_library()
    match = None
    for k, d in lib.items():
        if game_name.lower() in d.get("game_name", "").lower():
            match = GameGenome(**d); break
    if not match: raise HTTPException(404, f"Game '{game_name}' not found")
    all_g = [GameGenome(**d) for d in lib.values()]
    predictor = MarketPredictor(all_g)
    pred = predictor.predict(match)
    return {"prediction": pred.__dict__ if hasattr(pred, '__dict__') else str(pred)}

@app.get("/api/v1/market/rankings")
async def market_rankings(limit: int = 20):
    lib = _load_library(); all_g = [GameGenome(**d) for d in lib.values()]
    predictor = MarketPredictor(all_g)
    predictions = predictor.batch_predict(all_g)
    return {"rankings": [{"name": p.game_name, "tier": p.tier, "score": p.overall_score} for p in predictions[:limit]]}

# ===== Classification Endpoints =====
@app.get("/api/v1/classify/{game_name}")
async def classify_game(game_name: str):
    lib = _load_library()
    match = None
    for k, d in lib.items():
        if game_name.lower() in d.get("game_name", "").lower():
            match = GameGenome(**d); break
    if not match: raise HTTPException(404)
    return GameClassifier().classify(match)

@app.get("/api/v1/classify/all")
async def classify_all():
    lib = _load_library(); genomes = [GameGenome(**d) for d in lib.values()]
    return GameClassifier().batch_classify(genomes)

# ===== Gene Library =====
@app.get("/api/v1/gene-library")
async def gene_library(search: str = "", engine: str = "", tag: str = "", limit: int = 50):
    lib = _load_library()
    results = list(lib.values())
    if search: results = [g for g in results if search.lower() in g.get("game_name", "").lower()]
    if engine: results = [g for g in results if g.get("engine", "").lower() == engine.lower()]
    if tag: results = [g for g in results if tag.lower() in [t.lower() for t in g.get("design_tags", [])]]
    return {"total": len(results), "genomes": results[:limit]}

@app.get("/api/v1/stats")
async def stats():
    lib = _load_library()
    engines = {}; tags = {}
    for g in lib.values():
        e = g.get("engine", "unknown"); engines[e] = engines.get(e, 0) + 1
        for t in g.get("design_tags", []): tags[t] = tags.get(t, 0) + 1
    return {"genomes": len(lib), "engines": engines, "top_tags": dict(sorted(tags.items(), key=lambda x: -x[1])[:20])}


def _load_library() -> Dict:
    path = os.path.join(KNOWLEDGE_DIR, "gene_library.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return GENE_LIBRARY
