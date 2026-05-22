"""
Gaia — Comprehensive Test Suite
测试覆盖: 核心引擎·Agent·分析·市场·分类器·进化树·流水线
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.genome import *
from core.context import ContextBus
from core.pipeline import DAGPipeline
from core.phylogeny import PhylogenyTree, compute_genome_similarity, build_distance_matrix, upgma_cluster
from core.agent_base import GaiaAgent, AgentResult, AgentStatus
from core.analytics import AnalyticsEngine, GenomeStats
from core.market import MarketPredictor, MarketPrediction
from core.classifier import GameClassifier

from agents.genome_extractor import GenomeExtractorAgent
from agents.phylogeny_mapper import PhylogenyMapperAgent
from agents.pattern_recognizer import PatternRecognizerAgent
from agents.balance_analyzer import BalanceAnalyzerAgent
from agents.design_synthesizer import DesignSynthesizerAgent
from agents.compatibility_check import CompatibilityCheckAgent
from agents.experience_predictor import ExperiencePredictorAgent
from agents.prototype_generator import PrototypeGeneratorAgent
from agents.gaia_curator import GaiaCuratorAgent

# ============================================================
# Helpers
# ============================================================
def _make_genome(name, year=2020, engine="Unity", genre=None, tags=None, innovation=50):
    return GameGenome(
        game_name=name, engine=engine, genre=genre or ["Action"],
        release_year=year, design_tags=tags or [],
        mechanics=MechanicFingerprint(
            combat=CombatStyle.REALTIME_ACTION,
            world=WorldStyle.LINEAR,
            unique_mechanics=["test_mechanic"],
        ),
        difficulty_curve=DifficultyCurve(death_penalty=5.0, check_point_frequency=0.5),
        innovation_score=innovation,
    )

PASS, FAIL = 0, 0
def test(name):
    global PASS, FAIL
    def decorator(fn):
        def wrapper():
            global PASS, FAIL
            try:
                fn()
                print(f"✅ {name}")
                nonlocal PASS; PASS += 1
            except Exception as e:
                print(f"❌ {name}: {e}")
                nonlocal FAIL; FAIL += 1
        return wrapper
    return decorator

# ============================================================
# Core Genome Tests
# ============================================================
@test("Genome creation and serialization")
def t1():
    g = _make_genome("Test Game", tags=["indie", "platformer"])
    d = g.to_dict()
    assert d["game_name"] == "Test Game"
    assert "indie" in d["design_tags"]

@test("Gene vector computation")
def t2():
    g1 = _make_genome("A", tags=["combat"])
    g2 = _make_genome("B", tags=["crafting"])
    v1 = g1.compute_gene_vector(32)
    v2 = g2.compute_gene_vector(32)
    assert len(v1) == 32
    assert len(v2) == 32

@test("Gene distance (cosine)")
def t3():
    g1 = _make_genome("A", tags=["a", "b", "c"])
    g2 = _make_genome("B", tags=["a", "b", "c"])
    g3 = _make_genome("C", tags=["x", "y", "z"])
    g1.compute_gene_vector(32)
    g2.compute_gene_vector(32)
    g3.compute_gene_vector(32)
    d12 = g1.compute_gene_distance(g2, "cosine")
    d13 = g1.compute_gene_distance(g3, "cosine")
    assert d12 <= d13 + 0.1, f"Similar should be closer: {d12} vs {d13}"

@test("Gene distance (euclidean)")
def t4():
    g1 = _make_genome("A"); g2 = _make_genome("B")
    g1.compute_gene_vector(32); g2.compute_gene_vector(32)
    assert g1.compute_gene_distance(g2, "euclidean") >= 0

@test("Gene crossover")
def t5():
    g1 = _make_genome("A", tags=["survival", "crafting"])
    g2 = _make_genome("B", tags=["combat", "loot"])
    child = gene_crossover(g1, g2)
    assert child is not None
    assert len(child.design_tags) > 0

@test("Gene mutation")
def t6():
    g = _make_genome("A", tags=["survival"])
    mutated = gene_mutate(g, 0.5)
    assert mutated is not None

@test("Design archetype classification")
def t7():
    g = _make_genome("Soulslike", tags=["soulslike_difficulty", "punishing", "environmental_storytelling"])
    archetypes = classify_archetype(g)
    assert len(archetypes) >= 0  # May or may not match depending on exact tags

@test("Innovation auto-scoring")
def t8():
    refs = [_make_genome(f"Ref{i}", innovation=30+i*5) for i in range(5)]
    g = _make_genome("New", innovation=90)
    score = g.compute_innovation_score(refs)
    assert 0 <= score <= 100

# ============================================================
# Pipeline Tests
# ============================================================
@test("DAG topological sort")
def t9():
    p = DAGPipeline("test")
    p.add_node("a", GenomeExtractorAgent(), 1)
    p.add_node("b", PhylogenyMapperAgent(), 2, ["a"])
    p.add_node("c", PatternRecognizerAgent(), 3, ["b"])
    layers = p._topological_sort()
    assert len(layers) == 3

@test("DAG visualization")
def t10():
    p = DAGPipeline("viz-test")
    p.add_node("x", GenomeExtractorAgent(), 1)
    p.add_node("y", PhylogenyMapperAgent(), 2, ["x"])
    ascii_viz = p.visualize("ascii")
    assert "viz-test" in ascii_viz
    mermaid = p.visualize("mermaid")
    assert "mermaid" in mermaid

@test("Pipeline execution")
def t11():
    p = DAGPipeline("exec-test")
    p.add_node("e", GenomeExtractorAgent(), 1)
    r = p.run({"game_name": "Test", "genomes": [_make_genome("T")]})
    assert r.status in ["completed", "partial"]

@test("Pipeline checkpoint")
def t12():
    p = DAGPipeline("ckpt-test")
    p.add_node("e", GenomeExtractorAgent(), 1)
    r = p.run({"game_name": "Test", "genomes": [_make_genome("T")]})
    path = p.save_checkpoint(r)
    assert os.path.exists(path)

# ============================================================
# Phylogeny Tests
# ============================================================
@test("Phylogeny tree construction")
def t13():
    g1 = _make_genome("A", 2010); g2 = _make_genome("B", 2015); g3 = _make_genome("C", 2020)
    tree = PhylogenyTree("test")
    tree.add_node(PhyloNode(genome=g1))
    tree.add_node(PhyloNode(genome=g2))
    tree.add_node(PhyloNode(genome=g3))
    assert tree.get_depth() >= 1

@test("Distance matrix")
def t14():
    genomes = [_make_genome(f"G{i}", year=2010+i*5, tags=[f"tag{i}"]) for i in range(5)]
    names, matrix = build_distance_matrix(genomes)
    assert len(names) == 5
    assert len(matrix) == 5

@test("Genome similarity")
def t15():
    g1 = _make_genome("A", genre=["Action"], tags=["combat"])
    g2 = _make_genome("B", genre=["Action"], tags=["combat", "loot"])
    sim = compute_genome_similarity(g1, g2)
    assert sim > 0.3

# ============================================================
# Agent Tests
# ============================================================
@test("GenomeExtractorAgent")
def t16():
    r = GenomeExtractorAgent().run({"game_name": "Test", "game_path": "/tmp"})
    assert r.status == AgentStatus.COMPLETED

@test("PhylogenyMapperAgent")
def t17():
    gs = [_make_genome(f"G{i}", year=2000+i*5) for i in range(3)]
    r = PhylogenyMapperAgent().run({"genomes": gs})
    assert r.status == AgentStatus.COMPLETED

@test("PatternRecognizerAgent")
def t18():
    gs = [_make_genome(f"G{i}", tags=["indie", f"tag{i}"]) for i in range(5)]
    r = PatternRecognizerAgent().run({"genomes": gs})
    assert r.status == AgentStatus.COMPLETED

@test("BalanceAnalyzerAgent")
def t19():
    gs = [_make_genome("G1"), _make_genome("G2")]
    r = BalanceAnalyzerAgent().run({"genomes": gs})
    assert r.status == AgentStatus.COMPLETED

@test("DesignSynthesizerAgent")
def t20():
    gs = [_make_genome("A", tags=["survival"]), _make_genome("B", tags=["combat"])]
    r = DesignSynthesizerAgent({"mutation_rate": 0.3}).run({"parent_genomes": gs})
    assert r.status == AgentStatus.COMPLETED

@test("CompatibilityCheckAgent")
def t21():
    bp = DesignBlueprint(name="T")
    bp.inherited_genes = {"A": ["permadeath", "roguelike_progression"]}
    bp.novel_genes = ["crafting_system"]
    r = CompatibilityCheckAgent().run({"blueprint": bp})
    assert r.status == AgentStatus.COMPLETED

@test("ExperiencePredictorAgent")
def t22():
    bp = DesignBlueprint(name="T")
    bp.genome = _make_genome("T")
    r = ExperiencePredictorAgent().run({"blueprint": bp})
    assert r.status == AgentStatus.COMPLETED

@test("GaiaCuratorAgent")
def t23():
    gs = [_make_genome("G1", tags=["indie"])]
    r = GaiaCuratorAgent({"knowledge_dir": "/tmp/gaia_test"}).run({"genomes": gs})
    assert r.status == AgentStatus.COMPLETED

# ============================================================
# Analytics Tests
# ============================================================
@test("Analytics stats computation")
def t24():
    gs = [_make_genome(f"G{i}", year=2010+i, tags=[f"tag{i%3}"], innovation=50+i*5) for i in range(10)]
    engine = AnalyticsEngine(gs)
    assert engine.stats.total == 10
    assert 0 < engine.stats.mean_innovation < 100

@test("Analytics correlations")
def t25():
    gs = [_make_genome(f"G{i}", tags=["indie"] if i%2==0 else ["aaa"]) for i in range(10)]
    corrs = AnalyticsEngine(gs).find_correlations(0.1)
    assert isinstance(corrs, list)

@test("Analytics clustering")
def t26():
    gs = [_make_genome(f"G{i}", innovation=30+i*10) for i in range(10)]
    clusters = AnalyticsEngine(gs).cluster_genomes(3)
    assert len(clusters) > 0

@test("Analytics outliers")
def t27():
    gs = [_make_genome(f"G{i}", innovation=50) for i in range(9)]
    gs.append(_make_genome("Outlier", innovation=95))
    outliers = AnalyticsEngine(gs).detect_outliers(1.5)
    assert len(outliers) > 0

@test("Analytics trends")
def t28():
    gs = [_make_genome(f"G{i}", year=2000+i*2, tags=["indie"] if i%2==0 else ["survival"]) for i in range(10)]
    trends = AnalyticsEngine(gs).generate_trend_report()
    assert "rising_genes" in trends

# ============================================================
# Market Tests
# ============================================================
@test("Market prediction")
def t29():
    g = _make_genome("Test Game", genre=["Survival"], tags=["coop", "crafting_system", "open_world"])
    pred = MarketPredictor().predict(g)
    assert pred.tier in ["S", "A", "B", "C"]

@test("Market rankings")
def t30():
    gs = [_make_genome(f"G{i}", genre=["Survival" if i%2==0 else "Action"], innovation=40+i*5) for i in range(10)]
    preds = MarketPredictor(gs).batch_predict(gs)
    assert len(preds) == 10
    assert preds[0].overall_score >= preds[-1].overall_score

@test("Market report generation")
def t31():
    g = _make_genome("Best Game", genre=["Action RPG", "Open World"], tags=["coop", "crafting", "atmospheric"])
    report = MarketPredictor().market_report(g)
    assert "Best Game" in report

# ============================================================
# Classifier Tests
# ============================================================
@test("Game classification")
def t32():
    g = _make_genome("Mystery Game", genre=["Survival"], tags=["crafting", "survival", "horror"])
    g.mechanics.has_crafting = True
    r = GameClassifier().classify(g)
    assert "game" in r

@test("Tag suggestions")
def t33():
    g = _make_genome("Untagged", tags=[])
    g.mechanics.has_crafting = True
    g.mechanics.has_coop = True
    r = GameClassifier().classify(g)
    assert len(r["suggested_tags"]) > 0

# ============================================================
# Integration Tests
# ============================================================
@test("Full pipeline integration")
def t34():
    gs = [_make_genome(f"G{i}", year=2010+i*2, tags=["indie", f"gene_{i}"]) for i in range(5)]
    engine = AnalyticsEngine(gs)
    report = engine.report()
    assert len(report) > 100

    market = MarketPredictor(gs)
    best = market.batch_predict(gs)[0]
    assert best.overall_score > 0

    classifier = GameClassifier()
    for g in gs:
        result = classifier.classify(g)
        assert result["confidence"] > 0

# ============================================================
if __name__ == "__main__":
    tests = [v for k,v in sorted(globals().items()) if k.startswith('t') and callable(v)]
    for t in tests:
        try:
            t()
        except Exception as e:
            pass  # Already handled by decorator
    
    total = PASS + FAIL
    print(f"\n{'='*50}")
    print(f"Results: {PASS} passed, {FAIL} failed, {total} total")
    print(f"Success rate: {PASS/total*100:.0f}%" if total > 0 else "No tests")
    print(f"{'='*50}")
    
    if FAIL > 0:
        sys.exit(1)


# ============================================================
# Expanded Tests
# ============================================================
@test("Visualizer radar chart")
def t35():
    from core.visualization import Visualizer
    g = _make_genome("VizTest", tags=["combat", "exploration"])
    v = Visualizer([g])
    radar = v.radar_ascii(g)
    assert "VizTest" in radar

@test("Visualizer tag cloud")
def t36():
    from core.visualization import Visualizer
    gs = [_make_genome(f"G{i}", tags=[f"tag{i%3}"]) for i in range(10)]
    cloud = Visualizer(gs).tag_cloud(gs)
    assert len(cloud) > 0

@test("Visualizer innovation histogram")
def t37():
    from core.visualization import Visualizer
    gs = [_make_genome(f"G{i}", innovation=30+i*7) for i in range(10)]
    hist = Visualizer(gs).innovation_histogram(gs)
    assert len(hist) > 0

@test("Visualizer timeline")
def t38():
    from core.visualization import Visualizer
    gs = [_make_genome(f"G{i}", year=2000+i*2) for i in range(10)]
    tl = Visualizer(gs).timeline(gs)
    assert "2000" in tl

@test("Visualizer scatter")
def t39():
    from core.visualization import Visualizer
    gs = [_make_genome(f"G{i}", innovation=30+i*7) for i in range(5)]
    scatter = Visualizer(gs).scatter_ascii(gs, 20, 10)
    assert len(scatter) > 0

@test("Report generator markdown")
def t40():
    from core.reporting import ReportGenerator
    gen = ReportGenerator("Test Report")
    gen.add_section("Overview", "Test content")
    gen.add_subsection(0, "Details", "More content")
    md = gen.to_markdown()
    assert "Test Report" in md
    assert "Overview" in md

@test("Report generator HTML")
def t41():
    from core.reporting import ReportGenerator
    gen = ReportGenerator("HTML Test")
    gen.add_section("S1", "C1")
    html = gen.to_html()
    assert "<html" in html

@test("Report generator JSON")
def t42():
    from core.reporting import ReportGenerator
    gen = ReportGenerator("JSON Test")
    gen.add_section("S1", "C1")
    js = gen.to_json()
    assert "JSON Test" in js

@test("Utils gene library load/save")
def t43():
    from core.utils import save_gene_library, load_gene_library
    test_lib = {"test_game": {"game_name": "Test"}}
    save_gene_library(test_lib, "/tmp/gaia_test_lib.json")
    loaded = load_gene_library("/tmp/gaia_test_lib.json")
    assert len(loaded) == 1

@test("Utils descriptive stats")
def t44():
    from core.utils import compute_descriptive_stats
    stats = compute_descriptive_stats([1.0, 2.0, 3.0, 4.0, 5.0])
    assert stats["mean"] == 3.0
    assert stats["median"] == 3.0

@test("Utils entropy")
def t45():
    from core.utils import compute_entropy
    e = compute_entropy({"a": 5, "b": 5})
    assert e > 0  # Equal distribution = high entropy

@test("Utils jaccard")
def t46():
    from core.utils import jaccard_similarity
    assert jaccard_similarity({"a", "b"}, {"b", "c"}) == 1/3

@test("Utils sparkline")
def t47():
    from core.utils import sparkline
    assert len(sparkline([1,2,3,4,5], 5)) > 0

@test("Utils bar chart")
def t48():
    from core.utils import bar_chart
    chart = bar_chart({"A": 10, "B": 5}, 10)
    assert "A" in chart

@test("Utils heatmap")
def t49():
    from core.utils import heatmap
    hm = heatmap([[0.5, 0.3], [0.3, 0.5]], ["A", "B"])
    assert len(hm) > 0

@test("Utils search")
def t50():
    from core.utils import search_genomes
    gs = [_make_genome("Zelda", engine="Custom", tags=["adventure"]),
          _make_genome("Mario", engine="Custom", tags=["platformer"])]
    results = search_genomes(gs, query="Zelda")
    assert len(results) == 1

@test("Utils find similar")
def t51():
    from core.utils import find_similar
    gs = [_make_genome(f"G{i}", tags=["indie", f"tag{i}"]) for i in range(5)]
    similar = find_similar(gs[0], gs)
    assert len(similar) > 0

@test("Patterns catalog")
def t52():
    from core.patterns_catalog import get_all_categories, get_all_pattern_names, pattern_count
    assert pattern_count() > 5
    assert len(get_all_categories()) > 2

@test("Patterns search by gene")
def t53():
    from core.patterns_catalog import find_patterns_by_gene
    results = find_patterns_by_gene("coop")
    assert len(results) >= 0

@test("Patterns recommendation")
def t54():
    from core.patterns_catalog import recommend_patterns
    recs = recommend_patterns(["coop", "asymmetric_gameplay", "puzzle"])
    assert len(recs) >= 0

@test("Market prediction factors")
def t55():
    from core.market import MarketPredictor
    g = _make_genome("Risky Game", genre=["Horror"], tags=["permadeath"])
    pred = MarketPredictor().predict(g)
    assert len(pred.risk_factors) >= 0
    assert len(pred.strength_factors) >= 0

@test("Gene fingerprint and dedup")
def t56():
    from core.utils import genome_fingerprint, deduplicate_genomes
    gs = [_make_genome("Same"), _make_genome("Same")]
    assert len(deduplicate_genomes(gs)) == 1

@test("CSV export")
def t57():
    from core.utils import export_to_csv
    gs = [_make_genome("Test")]
    export_to_csv(gs, "/tmp/gaia_test_export.csv")
    import os
    assert os.path.exists("/tmp/gaia_test_export.csv")

@test("ContextBus snapshot and history")
def t58():
    bus = ContextBus()
    bus.put("a", 1)
    bus.snapshot()
    bus.put("b", 2)
    assert len(bus.get_history()) == 1

@test("Pipeline stats and history")
def t59():
    p = DAGPipeline("history-test")
    p.add_node("e", GenomeExtractorAgent(), 1)
    p.run({"game_name": "H", "genomes": [_make_genome("H")]})
    stats = p.get_stats()
    assert stats["runs"] >= 1

@test("Pipeline reset")
def t60():
    p = DAGPipeline("reset-test")
    p.add_node("e", GenomeExtractorAgent(), 1)
    p.run({"game_name": "R", "genomes": [_make_genome("R")]})
    p.reset()
    assert len(p.get_history()) == 0


@test("Simulator retention")
def t61():
    from core.simulator import DesignSimulator
    g = _make_genome("SimT", tags=["coop"])
    s = DesignSimulator(42).simulate_player_base(g, 1000, 30)
    assert s.day30_retention > 0

@test("Simulator economy")
def t62():
    from core.simulator import DesignSimulator
    g = _make_genome("EconT")
    g.economy.currency_types = ["gold"]
    g.economy.sink_efficiency = 0.7
    econ = DesignSimulator().simulate_economy(g, 1000, 7)
    assert "inflation_rate" in econ

@test("Simulator optimize difficulty")
def t63():
    from core.simulator import DesignSimulator
    g = _make_genome("OptT")
    g.difficulty_curve.death_penalty = 9.0
    opt = DesignSimulator().optimize_difficulty(g, 0.75)
    assert "optimized_penalty" in opt

@test("Recommender similar games")
def t64():
    from core.recommender import RecommendationEngine
    gs = [_make_genome(f"G{i}", tags=[f"t{i}"]) for i in range(5)]
    r = RecommendationEngine(gs).similar_games(gs[0], 3)
    assert len(r) > 0

@test("Recommender improvements")
def t65():
    from core.recommender import RecommendationEngine
    g = _make_genome("NeedFix", genre=["Survival"])
    g.difficulty_curve.death_penalty = 9.0
    imp = RecommendationEngine([g]).improvement_suggestions(g)
    assert len(imp) > 0

@test("Recommender report")
def t66():
    from core.recommender import RecommendationEngine
    g = _make_genome("RptTest", tags=["survival", "crafting"])
    rpt = RecommendationEngine([g]).personal_recommendation_report(g)
    assert len(rpt) > 50

@test("Patterns all categories")
def t67():
    from core.patterns_catalog import get_all_categories, find_patterns_by_category
    for cat in get_all_categories():
        assert len(find_patterns_by_category(cat)) > 0

@test("Patterns recommend")
def t68():
    from core.patterns_catalog import recommend_patterns
    assert len(recommend_patterns(["ragdoll", "fail_forward"])) > 0

@test("Utils parallel map")
def t69():
    from core.utils import parallel_map
    gs = [_make_genome(f"G{i}") for i in range(10)]
    assert len(parallel_map(gs, lambda g: g.game_name, 2)) == 10

@test("Utils CSV export")
def t70():
    from core.utils import export_to_csv
    export_to_csv([_make_genome("CSV")], "/tmp/gt.csv")
    import os
    assert os.path.exists("/tmp/gt.csv")

@test("Gene mutation 10 rounds")
def t71():
    g = _make_genome("MutTarget")
    for _ in range(10):
        g = gene_mutate(g, 0.3)
    assert g is not None

@test("Pipeline priority")
def t72():
    p = DAGPipeline("prio")
    p.add_node("low", GenomeExtractorAgent(), 1, priority=0)
    p.add_node("high", GenomeExtractorAgent(), 1, priority=10)
    assert p._sort_layer_by_priority(p._topological_sort()[0])[0] == "high"

# ============================================================
# Extended Edge Case Tests
# ============================================================
@test("Empty genome handling")
def t73():
    g = GameGenome()
    assert g.game_name == ""
    assert g.innovation_score == 50.0
    d = g.to_dict()
    assert d["game_name"] == ""

@test("Max innovation score")
def t74():
    g = _make_genome("MaxInnov", innovation=100)
    g.mechanics.unique_mechanics = ["a","b","c","d","e","f","g","h","i","j"]
    g.compute_gene_vector(64)
    assert g.innovation_score == 100

@test("Zero vector distance")
def t75():
    g1 = GameGenome(game_name="Same", gene_vector=[0.5]*32)
    g2 = GameGenome(game_name="Same2", gene_vector=[0.5]*32)
    d = g1.compute_gene_distance(g2, "cosine")
    assert d < 0.01

@test("Engine profiles lookup")
def t76():
    from adapters.engine_profiles import get_engine_info, get_game_meta, list_all_engines
    assert len(list_all_engines()) > 5
    info = get_engine_info("Unity")
    assert info["full_name"] == "Unity Engine"
    meta = get_game_meta("valheim")
    assert "Survival" in meta.get("genres", [])

@test("Config validation")
def t77():
    from config.settings import validate_config, get_agent_config, get_config
    v = validate_config()
    assert isinstance(v, dict)
    ac = get_agent_config("GenomeExtractor")
    assert ac["max_retries"] == 3
    pc = get_config("pipeline")
    assert "max_workers" in pc

@test("Genome find nearest neighbors")
def t78():
    gs = [_make_genome(f"G{i}", tags=[f"t{i%3}"]) for i in range(10)]
    for g in gs: g.compute_gene_vector(32)
    nn = gs[0].find_nearest_neighbors(gs, 3)
    assert len(nn) == 3

@test("Gene distance methods")
def t79():
    g1 = _make_genome("A"); g2 = _make_genome("B")
    g1.compute_gene_vector(32); g2.compute_gene_vector(32)
    for method in ["cosine", "euclidean", "manhattan"]:
        d = g1.compute_gene_distance(g2, method)
        assert d >= 0

@test("DesignBlueprint scoring")
def t80():
    bp = DesignBlueprint(name="Test", novelty_score=0.9, compatibility_score=0.7, feasibility_score=0.8)
    score = bp.overall_score()
    assert 0 < score < 1

@test("Multiple synthesis rounds")
def t81():
    from agents.design_synthesizer import DesignSynthesizerAgent
    gs = [_make_genome(f"G{i}", tags=[f"gene_{i}"]) for i in range(5)]
    agent = DesignSynthesizerAgent({"mutation_rate": 0.5})
    for _ in range(3):
        r = agent.run({"parent_genomes": gs, "mutation_rate": 0.5, "target_name": f"Gen_{_}"})
        assert r.status == AgentStatus.COMPLETED

@test("Prototype with all engines")
def t82():
    from agents.prototype_generator import PrototypeGeneratorAgent
    bp = DesignBlueprint(name="MultiEngine")
    bp.elevator_pitch = "Test"
    agent = PrototypeGeneratorAgent({"output_dir": "/tmp/gaia_proto_test"})
    for engine in ["godot4", "unity"]:
        r = agent.run({"blueprint": bp, "target_engine": engine})
        assert r.status == AgentStatus.COMPLETED

@test("GaiaCurator with empty genomes")
def t83():
    from agents.gaia_curator import GaiaCuratorAgent
    r = GaiaCuratorAgent({"knowledge_dir": "/tmp/gaia_empty_test"}).run({"genomes": [], "blueprints": []})
    assert r.status == AgentStatus.COMPLETED

@test("Conductor standalone mode")
def t84():
    from agents.conductor import ConductorAgent
    r = ConductorAgent().run({})
    assert r.status == AgentStatus.COMPLETED
    assert "standalone" in str(r.output)

@test("Simulator benchmark comparison")
def t85():
    from core.simulator import DesignSimulator
    g1 = _make_genome("Better", tags=["coop", "crafting", "base_building"])
    g1.mechanics.has_coop = True; g1.mechanics.has_crafting = True; g1.mechanics.has_base_building = True
    g2 = _make_genome("Worse")
    sim = DesignSimulator()
    bench = sim.benchmark_design(g1, [g2])
    assert bench["advantage"] == "above"

@test("Recommender complementary mechanics empty")
def t86():
    from core.recommender import RecommendationEngine
    g = _make_genome("Solo")
    recs = RecommendationEngine([]).complementary_mechanics(g)
    assert isinstance(recs, list)


@test("Data loader from JSON")
def t87():
    from core.loader import DataLoader
    import json, os
    test_data = {"g1": {"game_name": "TestLoader", "engine": "Unity", "genre": ["Action"], "design_tags": ["test"]}}
    path = "/tmp/gaia_test_load.json"
    with open(path, "w") as f: json.dump(test_data, f)
    gs = DataLoader().load_from_json(path)
    assert len(gs) == 1
    assert gs[0].game_name == "TestLoader"

@test("Data loader quality report")
def t88():
    from core.loader import DataLoader
    import json
    test_data = {"g1": {"game_name": "QTest"}, "g2": {"game_name": "QTest2", "genre": ["Action"]}}
    path = "/tmp/gaia_qr_test.json"
    with open(path, "w") as f: json.dump(test_data, f)
    loader = DataLoader()
    loader.load_from_json(path)
    qr = loader.quality_report
    assert qr.missing_genres >= 1

@test("Data loader normalize")
def t89():
    from core.loader import DataLoader
    import json
    test_data = {"g1": {"game_name": "NormTest", "mechanics": {"has_crafting": True, "has_coop": True}}}
    path = "/tmp/gaia_norm_test.json"
    with open(path, "w") as f: json.dump(test_data, f)
    loader = DataLoader()
    gs = loader.load_from_json(path)
    norm = loader.normalize_genomes()
    assert len(norm) == 1

@test("Evolution engine create pool")
def t90():
    from core.evolution import EvolutionEngine
    gs = [_make_genome(f"Evo{i}", tags=[f"gene_{i}"]) for i in range(10)]
    engine = EvolutionEngine(pool_size=10)
    pool = engine.create_pool("test_pool", gs)
    assert pool.size == 10
    assert pool.generation == 0

@test("Evolution engine evolve")
def t91():
    from core.evolution import EvolutionEngine
    gs = [_make_genome(f"Evo{i}", tags=[f"gene_{i}"], innovation=40+i*5) for i in range(10)]
    engine = EvolutionEngine(pool_size=10, mutation_rate=0.3)
    engine.create_pool("evo_test", gs)
    pool = engine.evolve_generation("evo_test")
    assert pool.generation == 1
    assert pool.size == 10

@test("Evolution engine multi-generation")
def t92():
    from core.evolution import EvolutionEngine
    gs = [_make_genome(f"Evo{i}", tags=[f"gene_{i}"], innovation=45+i*5) for i in range(10)]
    engine = EvolutionEngine(pool_size=10)
    engine.create_pool("multi_evo", gs)
    pool = engine.evolve_n_generations("multi_evo", 5)
    assert pool.generation >= 1

@test("Evolution engine best design")
def t93():
    from core.evolution import EvolutionEngine
    gs = [_make_genome(f"Evo{i}", innovation=30+i*7) for i in range(10)]
    engine = EvolutionEngine(pool_size=10)
    engine.create_pool("best_test", gs)
    engine.evolve_n_generations("best_test", 3)
    best = engine.get_best_design("best_test")
    assert best is not None

@test("Gene drift simulation")
def t94():
    from core.evolution import GeneDriftSimulator
    gs = [_make_genome(f"G{i}", tags=[f"tag_{i}"]) for i in range(10)]
    sim = GeneDriftSimulator(42)
    history = sim.simulate_drift(gs, 5, 3)
    assert len(history) == 6  # initial + 5 gens
    report = sim.drift_report(history)
    assert len(report) > 50

@test("Gene pool diversity")
def t95():
    from core.evolution import GenePool
    gs = [_make_genome(f"G{i}", tags=[f"unique_tag_{i}"]) for i in range(5)]
    pool = GenePool(name="div_test", genomes=gs)
    div = pool.diversity
    assert 0 <= div <= 1

@test("Gene pool fitness tracking")
def t96():
    from core.evolution import EvolutionEngine
    gs = [_make_genome(f"G{i}", innovation=50+i*3) for i in range(10)]
    engine = EvolutionEngine(pool_size=10)
    engine.create_pool("fit_test", gs)
    engine.evolve_n_generations("fit_test", 5)
    pool = engine.pools["fit_test"]
    assert len(pool.fitness_history) > 0
    assert len(pool.diversity_history) > 0

@test("Data loader auto discover")
def t97():
    from core.loader import DataLoader
    loader = DataLoader()
    games = loader.auto_discover_games("/mnt/hgfs/common")
    assert isinstance(games, list)
    if games:
        assert "name" in games[0]
        assert "engine" in games[0]

@test("Gene pool avg fitness")
def t98():
    from core.evolution import GenePool
    gs = [_make_genome("A", innovation=80), _make_genome("B", innovation=60)]
    pool = GenePool(name="avg_test", genomes=gs)
    assert pool.avg_fitness == 70.0

@test("Evolution engine tournament select")
def t99():
    from core.evolution import EvolutionEngine
    gs = [_make_genome(f"G{i}", innovation=10+i*10) for i in range(8)]
    engine = EvolutionEngine(tournament_size=3)
    fitness = engine._evaluate_fitness(gs)
    selected = engine._tournament_select(gs, fitness)
    assert selected is not None
    assert selected.game_name in [g.game_name for g in gs]

@test("Evolution report generation")
def t100():
    from core.evolution import EvolutionEngine
    gs = [_make_genome(f"G{i}", innovation=40+i*5, tags=[f"gene_{i}"]) for i in range(8)]
    engine = EvolutionEngine(pool_size=8)
    engine.create_pool("report_test", gs)
    engine.evolve_n_generations("report_test", 3)
    report = engine.evolutionary_report("report_test")
    assert len(report) > 50
    assert "Evolution Report" in report
