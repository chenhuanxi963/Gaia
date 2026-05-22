     1|
     2|"""
     3|Gaia Version Info & Metadata — 项目版本、模块清单、API参考
     4|"""
     5|import os, json, time
     6|from typing import Dict, List
     7|
     8|VERSION = "0.2.0"
     9|BUILD_DATE = "2026-05-22"
    10|CODENAME = "Genesis"
    11|
    12|MODULE_MANIFEST = {
    13|    "core": {
    14|        "genome": {"file": "core/genome.py", "lines": 722, "description": "Design DNA data models, genetic operators"},
    15|        "pipeline": {"file": "core/pipeline.py", "lines": 433, "description": "7-layer DAG orchestration engine"},
    16|        "phylogeny": {"file": "core/phylogeny.py", "lines": 341, "description": "Evolutionary tree construction"},
    17|        "analytics": {"file": "core/analytics.py", "lines": 293, "description": "Statistical analysis engine"},
    18|        "utils": {"file": "core/utils.py", "lines": 275, "description": "Utility functions and helpers"},
    19|        "loader": {"file": "core/loader.py", "lines": 255, "description": "Batch data import and preprocessing"},
    20|        "evolution": {"file": "core/evolution.py", "lines": 234, "description": "Gene pool and evolution simulation"},
    21|        "market": {"file": "core/market.py", "lines": 148, "description": "Market potential prediction"},
    22|        "simulator": {"file": "core/simulator.py", "lines": 211, "description": "Player behavior simulation"},
    23|        "classifier": {"file": "core/classifier.py", "lines": 211, "description": "Game classification engine"},
    24|        "visualization": {"file": "core/visualization.py", "lines": 197, "description": "ASCII visualization tools"},
    25|        "reporting": {"file": "core/reporting.py", "lines": 194, "description": "Multi-format report generation"},
    26|        "recommender": {"file": "core/recommender.py", "lines": 163, "description": "Design recommendation engine"},
    27|        "patterns_catalog": {"file": "core/patterns_catalog.py", "lines": 159, "description": "Design patterns encyclopedia"},
    28|        "validator": {"file": "core/validator.py", "lines": 240, "description": "Design quality validation"},
    29|        "agent_base": {"file": "core/agent_base.py", "lines": 97, "description": "Agent base class"},
    30|        "context": {"file": "core/context.py", "lines": 97, "description": "Cross-agent context bus"},
    31|    },
    32|    "agents": {
    33|        "genome_extractor": {"file": "agents/genome_extractor.py", "description": "Design DNA extraction"},
    34|        "phylogeny_mapper": {"file": "agents/phylogeny_mapper.py", "description": "Evolutionary tree construction"},
    35|        "pattern_recognizer": {"file": "agents/pattern_recognizer.py", "description": "Cross-game pattern discovery"},
    36|        "balance_analyzer": {"file": "agents/balance_analyzer.py", "description": "Numerical balance analysis"},
    37|        "design_synthesizer": {"file": "agents/design_synthesizer.py", "description": "Novel design synthesis"},
    38|        "compatibility_check": {"file": "agents/compatibility_check.py", "description": "Gene compatibility prediction"},
    39|        "experience_predictor": {"file": "agents/experience_predictor.py", "description": "Player experience prediction"},
    40|        "prototype_generator": {"file": "agents/prototype_generator.py", "description": "Playable prototype generation"},
    41|        "gaia_curator": {"file": "agents/gaia_curator.py", "description": "Quality audit and persistence"},
    42|        "conductor": {"file": "agents/conductor.py", "description": "DAG orchestration conductor"},
    43|    },
    44|    "infrastructure": {
    45|        "api": {"file": "api/server.py", "description": "FastAPI REST server with 18 endpoints"},
    46|        "cli": {"file": "cli/main.py", "description": "Command-line interface with 16 commands"},
    47|        "dashboard": {"file": "dashboard/router.py", "description": "Web visualization dashboard"},
    48|        "config": {"file": "config/settings.py", "description": "Configuration center"},
    49|        "adapters": {"file": "adapters/", "description": "Engine detection and game metadata"},
    50|    },
    51|}
    52|
    53|API_ENDPOINTS = [
    54|    ("GET", "/health", "Health check"),
    55|    ("GET", "/docs", "Swagger API documentation"),
    56|    ("POST", "/api/v1/extract-genome", "Extract game design DNA"),
    57|    ("POST", "/api/v1/build-phylogeny", "Build evolutionary tree"),
    58|    ("POST", "/api/v1/synthesize", "Synthesize new game design"),
    59|    ("POST", "/api/v1/predict-compatibility", "Predict gene compatibility"),
    60|    ("GET", "/api/v1/gene-library", "Browse gene library"),
    61|    ("GET", "/api/v1/analytics/report", "Full analytics report"),
    62|    ("GET", "/api/v1/analytics/correlations", "Gene correlations"),
    63|    ("GET", "/api/v1/analytics/clusters", "Genome clusters"),
    64|    ("GET", "/api/v1/analytics/outliers", "Design outliers"),
    65|    ("GET", "/api/v1/analytics/trends", "Design trends"),
    66|    ("GET", "/api/v1/market/predict/{game}", "Market prediction"),
    67|    ("GET", "/api/v1/market/rankings", "Market rankings"),
    68|    ("GET", "/api/v1/classify/{game}", "Game classification"),
    69|    ("GET", "/api/v1/classify/all", "Classify all games"),
    70|    ("GET", "/api/v1/stats", "Overall statistics"),
    71|    ("GET", "/dashboard/", "Web dashboard home"),
    72|    ("GET", "/dashboard/market", "Market rankings page"),
    73|    ("GET", "/dashboard/visualize", "Visualization page"),
    74|    ("GET", "/dashboard/analytics", "Analytics page"),
    75|    ("GET", "/dashboard/patterns", "Design patterns page"),
    76|]
    77|
    78|CLI_COMMANDS = [
    79|    "scan <dir>          Scan game directory for engines",
    80|    "stats               Show gene library statistics",
    81|    "tree [family]       View evolutionary tree",
    82|    "synthesize A B      Synthesize new design from parents",
    83|    "analyze --mode X    Deep analysis (correlations/outliers/market/trends)",
    84|    "visualize --type X  Visualize (radar/cloud/histogram/timeline/scatter/dashboard)",
    85|    "report --full       Generate complete analysis report",
    86|    "search --query X    Search gene library",
    87|    "patterns --list     List design patterns",
    88|    "evolution --pool N  Run evolution simulation",
    89|    "classify --game X   Classify game design",
    90|    "drift --pool N      Simulate gene drift",
    91|    "simulate --game X   Simulate player behavior",
    92|    "recommend --game X  Get design recommendations",
    93|    "serve               Start API server",
    94|    "test                Run test suite",
    95|]
    96|
    97|
    98|def get_version_info() -> Dict:
    99|    return {
   100|        "version": VERSION,
   101|        "codename": CODENAME,
   102|        "build_date": BUILD_DATE,
   103|        "python_version": "3.10+",
   104|        "modules": len(MODULE_MANIFEST["core"]) + len(MODULE_MANIFEST["agents"]) + len(MODULE_MANIFEST["infrastructure"]),
   105|        "api_endpoints": len(API_ENDPOINTS),
   106|        "cli_commands": len(CLI_COMMANDS),
   107|    }
   108|
   109|def print_banner():
   110|    return f"""
   111|╔════════════════════════════════════════════════╗
   112|║  🧬  G A I A   v{VERSION}                            ║
   113|║  AI Game Design Evolution & Synthesis Engine  ║
   114|║  Codename: {CODENAME}                          ║
   115|║  Build: {BUILD_DATE}                              ║
   116|╚════════════════════════════════════════════════╝
   117|"""
   118|
   119|def list_api_endpoints() -> str:
   120|    lines = ["API Endpoints:", "-" * 40]
   121|    for method, path, desc in API_ENDPOINTS:
   122|        lines.append(f"  {method:<6s} {path:<40s} {desc}")
   123|    return "\n".join(lines)
   124|
   125|def list_cli_commands() -> str:
   126|    lines = ["CLI Commands:", "-" * 40]
   127|    for cmd in CLI_COMMANDS:
   128|        lines.append(f"  gaia {cmd}")
   129|    return "\n".join(lines)
   130|

# ============================================================
# Project Statistics Generator
# ============================================================

def count_project_stats() -> Dict:
    """统计项目各项指标"""
    import subprocess
    stats = {"python_files": 0, "python_lines": 0, "test_count": 0, "modules": 0}
    
    py_files = []
    for root, dirs, files in os.walk("/data/gaia"):
        dirs[:] = [d for d in dirs if d not in ["__pycache__", ".git"]]
        for f in files:
            if f.endswith(".py"):
                path = os.path.join(root, f)
                py_files.append(path)
                with open(path) as fh:
                    stats["python_lines"] += len(fh.readlines())
    
    stats["python_files"] = len(py_files)
    stats["modules"] = len(MODULE_MANIFEST["core"]) + len(MODULE_MANIFEST["agents"]) + len(MODULE_MANIFEST["infrastructure"])
    
    return stats

def generate_readable_size(lines: int) -> str:
    """可读的代码量"""
    if lines >= 10000: return f"{lines/1000:.1f}K lines (Large-scale project)"
    elif lines >= 5000: return f"{lines/1000:.1f}K lines (Substantial project)"
    elif lines >= 1000: return f"{lines/1000:.1f}K lines (Medium project)"
    return f"{lines} lines (Small project)"

def system_info() -> Dict:
    """系统信息"""
    info = {
        "gaia_version": VERSION,
        "gaia_codename": CODENAME,
        "build_date": BUILD_DATE,
        "python_version": "3.10+",
        "data_directory": "/data/gaia",
        "gene_library_path": "/data/gaia/knowledge/gene_library.json",
        "prototypes_path": "/data/gaia/prototypes",
    }
    return info

def quick_start_guide() -> str:
    """快速入门指南"""
    return """
╔══════════════════════════════════════════════════════╗
║           🧬 GAIA QUICK START GUIDE 🧬              ║
╠══════════════════════════════════════════════════════╣
║                                                      ║
║  1. Start API Server:                                ║
║     python3 -m uvicorn api.server:app --port 8002    ║
║                                                      ║
║  2. Open Dashboard:                                  ║
║     http://localhost:8002/dashboard/                 ║
║                                                      ║
║  3. View API Docs:                                   ║
║     http://localhost:8002/docs                       ║
║                                                      ║
║  4. CLI Quick Stats:                                 ║
║     python3 cli/main.py stats                        ║
║                                                      ║
║  5. Synthesize New Design:                           ║
║     python3 cli/main.py synthesize Valheim Sifu      ║
║                                                      ║
║  6. Run All Tests:                                   ║
║     python3 cli/main.py test                         ║
║                                                      ║
║  7. Full Analysis Report:                            ║
║     python3 cli/main.py report --full                ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
"""

def architecture_overview() -> str:
    """架构概览"""
    return """
Gaia Architecture Overview
==========================

Layer 1: Data Ingestion
  - DataLoader: Batch import from JSON/CSV/filesystem
  - EngineAdapter: Automatic engine detection (8 engines)
  - EngineProfiles: 8 engine configurations + 26 known games

Layer 2: Genome Extraction (Agent Layer 1)
  - GenomeExtractor: Extract design DNA from any game
  - 9 design dimensions: mechanics, rhythm, difficulty, rewards,
    economy, narrative, social, UX, aesthetics

Layer 3: Analysis (Agent Layers 2-3)
  - PhylogenyMapper: Build evolutionary trees (UPGMA)
  - PatternRecognizer: Discover cross-game design patterns
  - BalanceAnalyzer: Numerical balance and difficulty analysis
  - AnalyticsEngine: Statistical analysis, correlations, trends

Layer 4: Synthesis (Agent Layers 4-5)
  - DesignSynthesizer: Gene crossover + mutation = new designs
  - CompatibilityCheck: Predict gene combination viability
  - ExperiencePredictor: Flow curves and churn prediction

Layer 5: Generation (Agent Layers 6-7)
  - PrototypeGenerator: Godot4/Unity project skeleton
  - GaiaCurator: Quality audit + gene library persistence
  - Conductor: DAG orchestration and monitoring

Supporting Infrastructure:
  - MarketPredictor: S/A/B/C tier market potential
  - DesignSimulator: Player behavior and economy simulation
  - EvolutionEngine: Gene pool evolution (natural selection)
  - GeneDriftSimulator: Genetic drift and bottleneck effects
  - DesignValidator: Best practice compliance checking
  - RecommendationEngine: Similar games and improvement tips
  - GameClassifier: Automatic genre/prototype classification
  - Visualizer: Radar charts, heatmaps, tag clouds, timelines
  - ReportGenerator: MD/HTML/JSON multi-format reports
  - 12 Design Patterns: Encyclopedia of proven game mechanics
  - FastAPI Server: 22 REST endpoints
  - Web Dashboard: 5 interactive pages
  - CLI: 16 commands for all operations
"""

def get_all_module_descriptions() -> str:
    """所有模块描述"""
    lines = ["Gaia Module Catalog", "=" * 60]
    for cat, modules in MODULE_MANIFEST.items():
        lines.append(f"\n[{cat.upper()}]")
        for name, info in modules.items():
            lines.append(f"  {name:<25s} {info['description']}")
    return "\n".join(lines)
