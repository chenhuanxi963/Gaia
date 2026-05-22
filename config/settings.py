"""
Gaia Config — 完整配置中心

支持: 环境变量, YAML/JSON配置, 多环境, Agent参数微调
"""
import os, json
from typing import Dict, Any, List

# ===== 路径配置 =====
GAIA_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get("GAIA_DATA_DIR", os.path.join(GAIA_ROOT, "data"))
KNOWLEDGE_DIR = os.environ.get("GAIA_KNOWLEDGE_DIR", os.path.join(GAIA_ROOT, "knowledge"))
PROTOTYPES_DIR = os.environ.get("GAIA_PROTOTYPES_DIR", os.path.join(GAIA_ROOT, "prototypes"))
CHECKPOINT_DIR = os.environ.get("GAIA_CHECKPOINT_DIR", os.path.join(GAIA_ROOT, "checkpoints"))
LOGS_DIR = os.environ.get("GAIA_LOGS_DIR", os.path.join(GAIA_ROOT, "logs"))

# ===== DAG Pipeline =====
PIPELINE_CONFIG: Dict[str, Any] = {
    "max_workers": int(os.environ.get("GAIA_MAX_WORKERS", "5")),
    "enable_parallel": os.environ.get("GAIA_PARALLEL", "true").lower() == "true",
    "default_timeout_seconds": int(os.environ.get("GAIA_TIMEOUT", "300")),
    "default_retries": int(os.environ.get("GAIA_RETRIES", "3")),
    "circuit_breaker_threshold": int(os.environ.get("GAIA_CB_THRESHOLD", "3")),
    "policy": os.environ.get("GAIA_POLICY", "parallel_layer"),
    "save_checkpoints": os.environ.get("GAIA_CHECKPOINTS", "true").lower() == "true",
}

# ===== Agent 配置 =====
AGENT_CONFIGS: Dict[str, Dict] = {
    "GenomeExtractor": {
        "max_retries": 3, "timeout_seconds": 600,
        "model": "auto", "description": "Extracts design DNA from game files",
    },
    "PhylogenyMapper": {
        "max_retries": 2, "timeout_seconds": 300,
        "method": "upgma", "description": "Builds phylogenetic trees from genomes",
    },
    "PatternRecognizer": {
        "max_retries": 2, "timeout_seconds": 300,
        "min_pattern_size": 2, "description": "Discovers cross-game design patterns",
    },
    "BalanceAnalyzer": {
        "max_retries": 2, "timeout_seconds": 300,
        "description": "Analyzes numerical balance and difficulty curves",
    },
    "DesignSynthesizer": {
        "max_retries": 3, "timeout_seconds": 600,
        "mutation_rate": 0.3, "description": "Synthesizes novel game designs from parent DNA",
    },
    "CompatibilityCheck": {
        "max_retries": 2, "timeout_seconds": 180,
        "description": "Predicts gene combination compatibility",
    },
    "ExperiencePredictor": {
        "max_retries": 2, "timeout_seconds": 300,
        "description": "Predicts player experience and retention curves",
    },
    "PrototypeGenerator": {
        "max_retries": 2, "timeout_seconds": 600,
        "output_dir": PROTOTYPES_DIR, "default_engine": "godot4",
        "description": "Generates playable game prototypes from blueprints",
    },
    "GaiaCurator": {
        "max_retries": 2, "timeout_seconds": 300,
        "knowledge_dir": KNOWLEDGE_DIR, "description": "Quality audit and gene library persistence",
    },
    "Conductor": {
        "max_retries": 1, "timeout_seconds": 120,
        "description": "Orchestrates the DAG pipeline execution",
    },
}

# ===== API 配置 =====
API_CONFIG: Dict[str, Any] = {
    "host": os.environ.get("GAIA_API_HOST", "0.0.0.0"),
    "port": int(os.environ.get("GAIA_API_PORT", "8002")),
    "reload": os.environ.get("GAIA_API_RELOAD", "false").lower() == "true",
    "workers": int(os.environ.get("GAIA_API_WORKERS", "1")),
    "cors_origins": os.environ.get("GAIA_CORS_ORIGINS", "*").split(","),
}

# ===== 模型配置 =====
MODEL_CONFIGS: Dict[str, Dict] = {
    "Primary Reasoning": {"max_tokens": 128000, "description": "Long-chain reverse design analysis"},
    "Code Generation": {"max_tokens": 200000, "description": "Prototype and injection code generation"},
    "Knowledge Retrieval": {"max_tokens": 1000000, "description": "Cross-game pattern lookup"},
    "Multimodal Analysis": {"max_tokens": 32000, "description": "Visual/audio design element analysis"},
}

# ===== 游戏目录 =====
GAME_DIRECTORIES: List[str] = [
    "/mnt/hgfs/common",
    "/mnt/hgfs/AI协同",
]

# ===== 报告配置 =====
REPORT_CONFIG: Dict[str, Any] = {
    "output_dir": KNOWLEDGE_DIR,
    "formats": ["md", "html", "json"],
    "include_market_analysis": True,
    "include_evolution_trees": True,
    "include_visualizations": True,
}

# ===== 分析引擎配置 =====
ANALYTICS_CONFIG: Dict[str, Any] = {
    "correlation_threshold": 0.3,
    "outlier_z_threshold": 2.0,
    "cluster_count": 5,
    "trend_min_samples": 3,
}

# ===== 市场预测配置 =====
MARKET_CONFIG: Dict[str, Any] = {
    "default_player_base": 10000,
    "simulation_days": 30,
    "viral_factor": 1.0,
    "revenue_model": "premium",
}

# ===== 模拟器配置 =====
SIMULATOR_CONFIG: Dict[str, Any] = {
    "seed": 42,
    "default_players": 10000,
    "simulation_days": 30,
    "monte_carlo_runs": 100,
}

# ===== 推荐引擎配置 =====
RECOMMENDER_CONFIG: Dict[str, Any] = {
    "similar_top_k": 5,
    "complementary_top_k": 5,
    "min_similarity_threshold": 0.3,
}


def get_config(section: str) -> Dict:
    """获取配置段"""
    configs = {
        "pipeline": PIPELINE_CONFIG, "api": API_CONFIG,
        "report": REPORT_CONFIG, "analytics": ANALYTICS_CONFIG,
        "market": MARKET_CONFIG, "simulator": SIMULATOR_CONFIG,
        "recommender": RECOMMENDER_CONFIG,
    }
    return configs.get(section, {})

def get_agent_config(agent_name: str) -> Dict:
    return AGENT_CONFIGS.get(agent_name, {})

def list_agents() -> List[str]:
    return sorted(AGENT_CONFIGS.keys())

def get_model_config(model_name: str) -> Dict:
    return MODEL_CONFIGS.get(model_name, {})

def validate_config() -> Dict[str, Any]:
    """验证配置完整性"""
    issues = []
    for d in [KNOWLEDGE_DIR, PROTOTYPES_DIR, CHECKPOINT_DIR, LOGS_DIR]:
        if not os.path.exists(d):
            try:
                os.makedirs(d, exist_ok=True)
            except:
                issues.append(f"Cannot create directory: {d}")
    
    missing_agents = [a for a in AGENT_CONFIGS if "max_retries" not in AGENT_CONFIGS[a]]
    if missing_agents:
        issues.append(f"Missing retry config for: {missing_agents}")
    
    return {"valid": len(issues) == 0, "issues": issues}
