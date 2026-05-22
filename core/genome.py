"""
Gaia — 游戏设计基因组学数据模型
完整的设计DNA结构化表示

包含:
- 9个核心基因组数据类
- 基因向量化与距离计算
- 基因交叉/变异操作
- 设计原型分类学
- 序列化/反序列化 (JSON, 二进制)
- 兼容性矩阵
- 创新度自动评分算法
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import List, Dict, Optional, Any, Tuple, Set
import json, math, hashlib, random


# ============================================================
# 设计基因分类学 (Design Gene Ontology)
# ============================================================

class GeneCategory(Enum):
    """基因大类"""
    MECHANIC = "mechanic"           # 核心机制
    PROGRESSION = "progression"     # 成长系统
    RHYTHM = "rhythm"               # 节奏曲线
    ECONOMY = "economy"             # 经济系统
    NARRATIVE = "narrative"         # 叙事系统
    WORLD = "world"                 # 世界架构
    SOCIAL = "social"               # 社交系统
    AESTHETIC = "aesthetic"         # 美学风格
    UX = "ux"                       # 用户体验
    INNOVATION = "innovation"       # 创新要素


class CombatStyle(Enum):
    REALTIME_ACTION = "realtime_action"
    TURN_BASED = "turn_based"
    TACTICAL = "tactical"
    SHOOTER = "shooter"
    FIGHTING = "fighting"
    STEALTH = "stealth"
    HYBRID = "hybrid"
    RHYTHM_BASED = "rhythm_based"
    AUTO_BATTLE = "auto_battle"


class ProgressionStyle(Enum):
    LEVEL_BASED = "level_based"
    SKILL_TREE = "skill_tree"
    GEAR_DRIVEN = "gear_driven"
    ABILITY_UNLOCK = "ability_unlock"
    ROGUELIKE_RUN = "roguelike_run"
    STAT_ALLOCATION = "stat_allocation"
    CLASS_BASED = "class_based"
    CLASS_LESS = "classless"
    REPUTATION = "reputation"


class WorldStyle(Enum):
    LINEAR = "linear"
    OPEN_WORLD = "open_world"
    HUB_BASED = "hub_based"
    METROIDVANIA = "metroidvania"
    PROCEDURAL = "procedural"
    INSTANCED = "instanced"
    PERSISTENT_MMO = "persistent_mmo"
    VOXEL = "voxel"
    MULTI_BIOME = "multi_biome"


class NarrativeStyle(Enum):
    CINEMATIC = "cinematic"
    FRAGMENTED = "fragmented"
    BRANCHING = "branching"
    ENVIRONMENTAL = "environmental"
    EMERGENT = "emergent"
    TEXT_HEAVY = "text_heavy"
    CHOICE_DRIVEN = "choice_driven"
    PLAYER_AUTHORED = "player_authored"


class DifficultyStyle(Enum):
    STATIC = "static"
    SELECTABLE = "selectable"
    DYNAMIC = "dynamic"
    PLAYER_DRIVEN = "player_driven"
    PUNISHING = "punishing"
    ADAPTIVE_AI = "adaptive_ai"


class AestheticStyle(Enum):
    REALISTIC = "realistic"
    STYLIZED = "stylized"
    PIXEL_ART = "pixel_art"
    LOW_POLY = "low_poly"
    CEL_SHADED = "cel_shaded"
    PHOTOREAL = "photoreal"
    HAND_DRAWN = "hand_drawn"
    VOXEL_ART = "voxel_art"
    RETRO = "retro"
    ABSTRACT = "abstract"


class TargetAudience(Enum):
    CASUAL = "casual"
    MID_CORE = "mid_core"
    HARDCORE = "hardcore"
    FAMILY = "family"
    COMPETITIVE = "competitive"
    CREATIVE = "creative"
    SOCIAL = "social"


class MonetizationModel(Enum):
    PREMIUM = "premium"
    FREE_TO_PLAY = "free_to_play"
    SUBSCRIPTION = "subscription"
    COSMETIC_SHOP = "cosmetic_shop"
    BATTLE_PASS = "battle_pass"
    DLC_EXPANSION = "dlc_expansion"
    ADS_SUPPORTED = "ads_supported"


# ============================================================
# 核心基因组数据类
# ============================================================

@dataclass
class MechanicFingerprint:
    """核心机制指纹"""
    combat: CombatStyle = CombatStyle.REALTIME_ACTION
    progression: ProgressionStyle = ProgressionStyle.LEVEL_BASED
    world: WorldStyle = WorldStyle.LINEAR
    narrative: NarrativeStyle = NarrativeStyle.CINEMATIC
    difficulty: DifficultyStyle = DifficultyStyle.STATIC
    aesthetic: AestheticStyle = AestheticStyle.REALISTIC
    has_multiplayer: bool = False
    has_coop: bool = False
    has_pvp: bool = False
    has_crafting: bool = False
    has_stealth: bool = False
    has_parkour: bool = False
    has_base_building: bool = False
    has_permadeath: bool = False
    has_day_night_cycle: bool = False
    has_weather_system: bool = False
    has_destructible_env: bool = False
    has_companion_system: bool = False
    has_moral_system: bool = False
    has_dialogue_system: bool = False
    primary_mechanic: str = ""
    secondary_mechanic: str = ""
    unique_mechanics: List[str] = field(default_factory=list)


@dataclass
class RhythmCurve:
    """游戏节奏曲线"""
    combat_density: List[float] = field(default_factory=lambda: [0.0]*10)
    exploration_density: List[float] = field(default_factory=lambda: [0.0]*10)
    puzzle_density: List[float] = field(default_factory=lambda: [0.0]*10)
    narrative_density: List[float] = field(default_factory=lambda: [0.0]*10)
    social_density: List[float] = field(default_factory=lambda: [0.0]*10)
    cycle_period_seconds: float = 300.0
    intensity_peaks: int = 3
    calm_periods: int = 2
    pacing_style: str = "balanced"  # balanced, intense, relaxed, rollercoaster

    def compute_flow_score(self) -> float:
        """计算心流曲线得分 (0-100)"""
        if not any(self.combat_density):
            return 50.0
        variations = []
        for arr in [self.combat_density, self.exploration_density, self.puzzle_density]:
            if any(arr):
                variations.append(max(arr) - min(arr))
        avg_variation = sum(variations) / max(len(variations), 1)
        return min(100, 50 + avg_variation * 50)


@dataclass
class DifficultyCurve:
    """难度曲线"""
    curve: List[float] = field(default_factory=lambda: [0.0]*10)
    peak_position: float = 0.7
    has_dynamic_difficulty: bool = False
    death_penalty: float = 5.0
    check_point_frequency: float = 0.5  # 0-1, 存盘点密度
    tutorial_length_minutes: float = 15.0
    difficulty_spike_count: int = 3
    boss_gate_ratio: float = 0.3  # Boss卡关比例
    assist_mode_available: bool = False

    def compute_frustration_index(self) -> float:
        """计算挫败感指数 (0-1)"""
        frustration = self.death_penalty / 10.0
        frustration += (1.0 - self.check_point_frequency) * 0.3
        frustration += self.difficulty_spike_count / 10.0 * 0.2
        return min(1.0, frustration)


@dataclass
class RewardStructure:
    """奖励结构分析"""
    immediate_reward_rate: float = 2.0
    mid_term_reward_interval: float = 15.0
    long_term_reward_interval: float = 2.0
    reward_types: Dict[str, float] = field(default_factory=lambda: {
        "loot": 0.4, "exp": 0.2, "story": 0.15,
        "exploration": 0.15, "cosmetic": 0.1
    })
    randomness_ratio: float = 0.5
    dopamine_hit_frequency: float = 0.0  # 多巴胺击中频率/分钟
    fomo_mechanics: bool = False
    daily_rewards: bool = False
    achievement_system: bool = True
    leaderboard: bool = False


@dataclass
class EconomyParameter:
    """游戏经济系统参数"""
    currency_types: List[str] = field(default_factory=list)
    inflation_pressure: float = 0.0
    sink_efficiency: float = 0.0
    faucet_rate: float = 0.0
    trade_enabled: bool = False
    auction_house: bool = False
    market_regulation: str = "none"  # none, light, moderate, heavy
    player_driven_economy: bool = False
    resource_scarcity: float = 0.5  # 0=丰富, 1=极度稀缺
    crafting_complexity: int = 1  # 1-5
    durability_system: bool = False


@dataclass
class NarrativeArc:
    """叙事弧线"""
    act_structure: str = "three_act"  # three_act, five_act, episodic, fluid
    protagonist_type: str = "custom"  # custom, predefined, silent, dual
    moral_choices: bool = False
    multiple_endings: bool = False
    side_quest_density: float = 0.5
    lore_depth: int = 1  # 1-5
    dialogue_complexity: int = 1  # 1-5
    voice_acted: bool = False
    emotional_range: List[str] = field(default_factory=lambda: ["tension", "triumph"])
    plot_twist_count: int = 0


@dataclass
class SocialSystem:
    """社交系统设计"""
    multiplayer_type: str = "none"  # none, coop, competitive, mmo, asymmetric
    party_size: int = 1
    matchmaking: bool = False
    guild_system: bool = False
    friend_system: bool = True
    voice_chat: bool = False
    text_chat: bool = False
    emote_system: bool = False
    trading_system: bool = False
    spectator_mode: bool = False
    social_hub: bool = False


@dataclass
class UxFlow:
    """用户体验流"""
    onboarding_quality: int = 5  # 1-10
    menu_complexity: int = 3  # 1-10
    control_scheme: str = "standard"  # standard, complex, simplified, customizable
    accessibility_features: List[str] = field(default_factory=list)
    loading_time_seconds: float = 10.0
    tutorial_integration: str = "explicit"  # explicit, diegetic, gradual, skipable
    ui_style: str = "minimal"  # minimal, immersive, data_heavy, skeuomorphic
    settings_depth: int = 3  # 1-5


# ============================================================
# 完整游戏基因组 (Master Genome)
# ============================================================

@dataclass
class GameGenome:
    """完整游戏设计基因组"""
    # 元数据
    game_name: str = ""
    engine: str = ""
    genre: List[str] = field(default_factory=list)
    sub_genre: List[str] = field(default_factory=list)
    release_year: int = 2020
    developer: str = ""
    publisher: str = ""
    platform: List[str] = field(default_factory=lambda: ["PC"])
    
    # 核心设计维度
    mechanics: MechanicFingerprint = field(default_factory=MechanicFingerprint)
    rhythm: RhythmCurve = field(default_factory=RhythmCurve)
    difficulty_curve: DifficultyCurve = field(default_factory=DifficultyCurve)
    rewards: RewardStructure = field(default_factory=RewardStructure)
    economy: EconomyParameter = field(default_factory=EconomyParameter)
    narrative_arc: NarrativeArc = field(default_factory=NarrativeArc)
    social_system: SocialSystem = field(default_factory=SocialSystem)
    ux_flow: UxFlow = field(default_factory=UxFlow)
    
    # AI分析字段
    design_tags: List[str] = field(default_factory=list)
    gene_vector: List[float] = field(default_factory=list)
    gene_distances: Dict[str, float] = field(default_factory=dict)
    innovation_score: float = 50.0
    coherence_score: float = 50.0
    commercial_potential: float = 50.0
    target_audience: TargetAudience = TargetAudience.MID_CORE
    monetization: MonetizationModel = MonetizationModel.PREMIUM
    
    # 基因元数据
    genome_id: str = ""
    extraction_timestamp: str = ""
    confidence_score: float = 0.8
    raw_analysis: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.genome_id:
            self.genome_id = hashlib.md5(
                f"{self.game_name}:{self.release_year}:{self.developer}".encode()
            ).hexdigest()[:12]
    
    # ---------- 序列化 ----------
    def to_dict(self) -> Dict[str, Any]:
        return {
            "game_name": self.game_name, "engine": self.engine,
            "genre": self.genre, "sub_genre": self.sub_genre,
            "release_year": self.release_year, "developer": self.developer,
            "publisher": self.publisher, "platform": self.platform,
            "genome_id": self.genome_id,
            "mechanics": {
                "combat": self.mechanics.combat.value,
                "progression": self.mechanics.progression.value,
                "world": self.mechanics.world.value,
                "narrative": self.mechanics.narrative.value,
                "difficulty": self.mechanics.difficulty.value,
                "aesthetic": self.mechanics.aesthetic.value,
                "has_coop": self.mechanics.has_coop,
                "has_crafting": self.mechanics.has_crafting,
                "has_base_building": self.mechanics.has_base_building,
                "unique_mechanics": self.mechanics.unique_mechanics,
            },
            "rhythm": {
                "combat_density": self.rhythm.combat_density,
                "exploration_density": self.rhythm.exploration_density,
                "puzzle_density": self.rhythm.puzzle_density,
                "narrative_density": self.rhythm.narrative_density,
                "pacing_style": self.rhythm.pacing_style,
                "flow_score": self.rhythm.compute_flow_score(),
            },
            "difficulty": {
                "curve": self.difficulty_curve.curve,
                "peak_position": self.difficulty_curve.peak_position,
                "death_penalty": self.difficulty_curve.death_penalty,
                "frustration_index": self.difficulty_curve.compute_frustration_index(),
                "has_dynamic_difficulty": self.difficulty_curve.has_dynamic_difficulty,
            },
            "rewards": {
                "immediate_reward_rate": self.rewards.immediate_reward_rate,
                "mid_term_reward_interval": self.rewards.mid_term_reward_interval,
                "randomness_ratio": self.rewards.randomness_ratio,
            },
            "economy": {
                "currency_types": self.economy.currency_types,
                "inflation_pressure": self.economy.inflation_pressure,
                "trade_enabled": self.economy.trade_enabled,
                "resource_scarcity": self.economy.resource_scarcity,
            },
            "narrative": {
                "act_structure": self.narrative_arc.act_structure,
                "multiple_endings": self.narrative_arc.multiple_endings,
                "lore_depth": self.narrative_arc.lore_depth,
            },
            "social": {
                "multiplayer_type": self.social_system.multiplayer_type,
                "party_size": self.social_system.party_size,
            },
            "ux": {
                "onboarding_quality": self.ux_flow.onboarding_quality,
                "accessibility_features": self.ux_flow.accessibility_features,
            },
            "design_tags": self.design_tags,
            "innovation_score": self.innovation_score,
            "coherence_score": self.coherence_score,
            "commercial_potential": self.commercial_potential,
            "target_audience": self.target_audience.value,
            "monetization": self.monetization.value,
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
    
    # ---------- 基因向量化 ----------
    def compute_gene_vector(self, vector_size: int = 64) -> List[float]:
        """将基因组编码为固定长度向量"""
        vec = [0.0] * vector_size
        
        # 机制编码 (16维)
        mech = [
            list(CombatStyle).index(self.mechanics.combat),
            list(ProgressionStyle).index(self.mechanics.progression),
            list(WorldStyle).index(self.mechanics.world),
            list(NarrativeStyle).index(self.mechanics.narrative),
            list(DifficultyStyle).index(self.mechanics.difficulty),
            int(self.mechanics.has_multiplayer), int(self.mechanics.has_coop),
            int(self.mechanics.has_crafting), int(self.mechanics.has_stealth),
            int(self.mechanics.has_base_building), int(self.mechanics.has_permadeath),
            int(self.mechanics.has_day_night_cycle), int(self.mechanics.has_companion_system),
            len(self.mechanics.unique_mechanics),
        ]
        for i, v in enumerate(mech[:min(len(mech), 16)]):
            vec[i] = v / max(max(mech), 1)
        
        # 难度编码 (8维)
        diff = [
            self.difficulty_curve.death_penalty / 10,
            self.difficulty_curve.peak_position,
            self.difficulty_curve.check_point_frequency,
            self.difficulty_curve.tutorial_length_minutes / 60,
            int(self.difficulty_curve.has_dynamic_difficulty),
            self.difficulty_curve.difficulty_spike_count / 5,
            int(self.difficulty_curve.assist_mode_available),
        ]
        for i, v in enumerate(diff[:8]):
            vec[16 + i] = min(v, 1.0)
        
        # 节奏编码 (8维)
        rhythm = [
            self.rhythm.compute_flow_score() / 100,
            sum(self.rhythm.combat_density) / max(len(self.rhythm.combat_density), 1),
            sum(self.rhythm.exploration_density) / max(len(self.rhythm.exploration_density), 1),
            self.rhythm.intensity_peaks / 5,
            self.rhythm.calm_periods / 5,
        ]
        for i, v in enumerate(rhythm[:8]):
            vec[24 + i] = min(v, 1.0)
        
        # 经济/叙事/社交编码 (16维)
        meta = [
            self.economy.resource_scarcity,
            self.economy.crafting_complexity / 5,
            int(self.economy.trade_enabled),
            self.narrative_arc.lore_depth / 5,
            int(self.narrative_arc.multiple_endings),
            int(self.narrative_arc.voice_acted),
            self.social_system.party_size / 4,
            int(self.social_system.guild_system),
        ]
        for i, v in enumerate(meta[:16]):
            vec[32 + i] = min(v, 1.0)
        
        # 评分编码 (8维)
        scores = [
            self.innovation_score / 100, self.coherence_score / 100,
            self.commercial_potential / 100,
            self.rewards.randomness_ratio, self.economy.sink_efficiency,
            self.narrative_arc.side_quest_density,
            self.ux_flow.onboarding_quality / 10,
        ]
        for i, v in enumerate(scores[:8]):
            vec[40 + i] = min(v, 1.0)
        
        # 标签哈希 (16维)
        if self.design_tags:
            for i, tag in enumerate(self.design_tags[:16]):
                h = hash(tag) % vector_size
                vec[h] = (vec[h] + 0.1) % 1.0
        
        self.gene_vector = vec
        return vec
    
    # ---------- 距离计算 ----------
    def compute_gene_distance(self, other: "GameGenome", method: str = "cosine") -> float:
        """计算基因组距离"""
        if not self.gene_vector:
            self.compute_gene_vector()
        if not other.gene_vector:
            other.compute_gene_vector()
        
        a, b = self.gene_vector, other.gene_vector
        
        if method == "cosine":
            dot = sum(x*y for x, y in zip(a, b))
            mag_a = math.sqrt(sum(x*x for x in a))
            mag_b = math.sqrt(sum(y*y for y in b))
            if mag_a == 0 or mag_b == 0:
                return 1.0
            return 1.0 - (dot / (mag_a * mag_b))
        
        elif method == "euclidean":
            return math.sqrt(sum((x-y)**2 for x, y in zip(a, b)))
        
        elif method == "manhattan":
            return sum(abs(x-y) for x, y in zip(a, b))
        
        return 1.0
    
    def find_nearest_neighbors(self, pool: List["GameGenome"], k: int = 5) -> List[Tuple[str, float]]:
        """在基因库中找最近邻居"""
        distances = []
        for g in pool:
            if g.genome_id == self.genome_id:
                continue
            d = self.compute_gene_distance(g)
            distances.append((g.game_name, d))
        return sorted(distances, key=lambda x: x[1])[:k]
    
    # ---------- 创新度自动评分 ----------
    def compute_innovation_score(self, reference_genomes: List["GameGenome"] = None) -> float:
        """基于基因库计算创新度 (与其他游戏的距离)"""
        if not reference_genomes:
            return self.innovation_score
        
        avg_distance = 0.0
        count = 0
        for ref in reference_genomes:
            if ref.genome_id != self.genome_id:
                avg_distance += self.compute_gene_distance(ref)
                count += 1
        
        if count == 0:
            return 50.0
        
        avg_distance /= count
        # 距离越大 = 越创新
        raw_score = avg_distance * 100
        # 独特机制加分
        unique_bonus = min(len(self.mechanics.unique_mechanics) * 3, 30)
        return min(100, raw_score + unique_bonus)


# ============================================================
# 基因操作算子 (Genetic Operators)
# ============================================================

def gene_crossover(parent_a: GameGenome, parent_b: GameGenome,
                   crossover_rate: float = 0.5) -> GameGenome:
    """基因交叉 — 从两个父基因组创建子基因组"""
    child = GameGenome(
        game_name=f"{parent_a.game_name[:8]}×{parent_b.game_name[:8]}",
        genre=list(set(parent_a.genre + parent_b.genre)),
        release_year=max(parent_a.release_year, parent_b.release_year),
        mechanics=MechanicFingerprint(
            combat=parent_a.mechanics.combat if random.random() < crossover_rate else parent_b.mechanics.combat,
            progression=parent_b.mechanics.progression if random.random() < crossover_rate else parent_a.mechanics.progression,
            world=parent_a.mechanics.world if random.random() < crossover_rate else parent_b.mechanics.world,
            difficulty=parent_b.mechanics.difficulty if random.random() < crossover_rate else parent_a.mechanics.difficulty,
            has_crafting=parent_a.mechanics.has_crafting or parent_b.mechanics.has_crafting,
            has_base_building=parent_a.mechanics.has_base_building or parent_b.mechanics.has_base_building,
            unique_mechanics=list(set(parent_a.mechanics.unique_mechanics[:3] + parent_b.mechanics.unique_mechanics[:3])),
        ),
        design_tags=list(set(parent_a.design_tags[:5] + parent_b.design_tags[:5])),
    )
    child.compute_gene_vector()
    return child


def gene_mutate(genome: GameGenome, mutation_rate: float = 0.3,
                mutation_pool: List[str] = None) -> GameGenome:
    """基因突变 — 随机修改基因组中的元素"""
    if not mutation_pool:
        mutation_pool = [
            "permadeath", "crafting_system", "base_building", "moral_choices",
            "dynamic_weather", "day_night_cycle", "companion_system", "stealth_mechanics",
            "parkour_system", "destructible_environment", "procedural_generation",
            "nemesis_system", "bullet_time", "grappling_hook", "dual_wielding",
            "elemental_system", "pet_system", "faction_system", "reputation_system",
            "romance_system", "housing_system", "farming_system", "vehicle_system",
        ]
    
    mutated = GameGenome(
        game_name=genome.game_name,
        genre=genome.genre.copy(),
        release_year=genome.release_year,
        mechanics=MechanicFingerprint(
            combat=genome.mechanics.combat,
            progression=genome.mechanics.progression,
            world=genome.mechanics.world,
            narrative=genome.mechanics.narrative,
            difficulty=genome.mechanics.difficulty,
            has_crafting=genome.mechanics.has_crafting,
            has_base_building=genome.mechanics.has_base_building,
            has_permadeath=genome.mechanics.has_permadeath,
            has_companion_system=genome.mechanics.has_companion_system,
            unique_mechanics=genome.mechanics.unique_mechanics.copy(),
        ),
        design_tags=genome.design_tags.copy(),
    )
    
    # 随机引入突变基因
    for gene in mutation_pool:
        if gene not in mutated.design_tags and random.random() < mutation_rate:
            mutated.design_tags.append(gene)
            mutated.mechanics.unique_mechanics.append(gene)
    
    # 可能切换一个核心机制
    if random.random() < mutation_rate * 0.5:
        options = list(CombatStyle)
        mutated.mechanics.combat = random.choice(options)
    
    if random.random() < mutation_rate * 0.3:
        options = list(WorldStyle)
        mutated.mechanics.world = random.choice(options)
    
    return mutated


# ============================================================
# 设计原型分类学 (Design Archetypes)
# ============================================================

DESIGN_ARCHETYPES = {
    "soulslike": {
        "required_genes": ["soulslike_difficulty", "punishing", "environmental_storytelling"],
        "typical_genres": ["Action RPG"],
        "benchmarks": ["Dark Souls", "Elden Ring", "Bloodborne"],
        "gene_signature": [CombatStyle.REALTIME_ACTION, DifficultyStyle.PUNISHING, NarrativeStyle.FRAGMENTED],
    },
    "survival_crafter": {
        "required_genes": ["crafting", "survival", "base_building"],
        "typical_genres": ["Survival", "Crafting"],
        "benchmarks": ["Valheim", "The Forest", "Minecraft"],
        "gene_signature": [WorldStyle.OPEN_WORLD, ProgressionStyle.GEAR_DRIVEN],
    },
    "roguelite": {
        "required_genes": ["permadeath", "procedural_generation", "replayability"],
        "typical_genres": ["Roguelite", "Action"],
        "benchmarks": ["Hades", "Dead Cells", "Slay the Spire"],
        "gene_signature": [ProgressionStyle.ROGUELIKE_RUN],
    },
    "coop_adventure": {
        "required_genes": ["coop", "accessible", "emotional_storytelling"],
        "typical_genres": ["Co-op", "Adventure"],
        "benchmarks": ["It Takes Two", "A Way Out"],
        "gene_signature": [WorldStyle.LINEAR, DifficultyStyle.STATIC],
    },
    "sim_management": {
        "required_genes": ["automation", "economy", "base_building"],
        "typical_genres": ["Simulation", "Management"],
        "benchmarks": ["Factorio", "Satisfactory", "RimWorld"],
        "gene_signature": [WorldStyle.PROCEDURAL],
    },
}


def classify_archetype(genome: GameGenome) -> List[str]:
    """将基因组分类到设计原型"""
    matches = []
    for name, archetype in DESIGN_ARCHETYPES.items():
        score = 0
        for gene in archetype["required_genes"]:
            if any(gene in tag.lower() for tag in genome.design_tags):
                score += 1
        if score >= len(archetype["required_genes"]) * 0.6:
            matches.append(name)
    return matches


# ============================================================
# 进化树和设计蓝图 (保留原有结构)
# ============================================================

@dataclass
class PhyloNode:
    genome: GameGenome
    children: List["PhyloNode"] = field(default_factory=list)
    parent: Optional["PhyloNode"] = None
    branch_distance: float = 0.0
    ancestor_genes: List[str] = field(default_factory=list)
    mutation_genes: List[str] = field(default_factory=list)


@dataclass
class DesignBlueprint:
    """设计蓝图 — Gaia 的核心输出"""
    name: str = ""
    genre: List[str] = field(default_factory=list)
    elevator_pitch: str = ""
    genome: GameGenome = field(default_factory=GameGenome)
    parent_games: List[str] = field(default_factory=list)
    inherited_genes: Dict[str, List[str]] = field(default_factory=dict)
    novel_genes: List[str] = field(default_factory=list)
    core_loop: str = ""
    unique_selling_point: str = ""
    target_audience_str: str = ""
    estimated_playtime: str = ""
    compatibility_score: float = 0.0
    novelty_score: float = 0.0
    feasibility_score: float = 0.0
    predicted_engagement_curve: List[float] = field(default_factory=list)
    predicted_churn_points: List[str] = field(default_factory=list)
    prototype_path: str = ""
    prototype_engine: str = ""
    
    def overall_score(self) -> float:
        """综合评分"""
        return (self.novelty_score * 0.4 + self.compatibility_score * 0.35 + self.feasibility_score * 0.25)


@dataclass
class DesignPattern:
    """跨游戏设计模式"""
    pattern_name: str = ""
    description: str = ""
    games_exhibiting: List[str] = field(default_factory=list)
    mechanic_components: List[str] = field(default_factory=list)
    success_conditions: List[str] = field(default_factory=list)
    failure_modes: List[str] = field(default_factory=list)
    genre_affinity: Dict[str, float] = field(default_factory=dict)
    evolution_stage: int = 0
    confidence: float = 0.8
    first_appearance_year: int = 0
