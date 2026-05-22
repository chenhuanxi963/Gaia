"""
Gaia Design Patterns Catalog — 游戏设计模式百科

收录50+经典/创新游戏设计模式，每个模式包含:
- 描述、典型游戏、机制组件、成功条件、失败模式
"""
from typing import Dict, List

DESIGN_PATTERNS_CATALOG: Dict[str, Dict] = {
    "soulslike_bonfire": {
        "name": "Soulslike Bonfire/Checkpoint System",
        "category": "Progression",
        "description": "Rare checkpoints that reset enemies, restore resources, and serve as the primary progression anchor. Creates high-stakes exploration.",
        "examples": ["Dark Souls series", "Elden Ring", "Lies of P", "Hollow Knight"],
        "mechanics": ["bonfire", "estus_flask", "enemy_respawn", "soul_recovery", "limited_rests"],
        "success_conditions": ["Fair difficulty balance", "Meaningful checkpoint placement", "Resource tension"],
        "failure_modes": ["Too sparse = frustration", "Too frequent = no tension", "Runbacks too long"],
        "gene_signature": ["bonfire", "checkpoint_scarcity", "enemy_respawn", "corpse_run"],
    },
    "roguelite_meta_progression": {
        "name": "Roguelite Meta-Progression",
        "category": "Progression",
        "description": "Permanent upgrades earned across runs that make subsequent runs easier. Bridges roguelike permadeath with RPG progression.",
        "examples": ["Hades", "Dead Cells", "Rogue Legacy", "Returnal"],
        "mechanics": ["permanent_upgrades", "run_currency", "meta_skill_tree", "weapon_unlocks"],
        "success_conditions": ["Meaningful but not overpowered upgrades", "Clear progression feedback", "Variety in unlocks"],
        "failure_modes": ["Grind becomes mandatory", "Upgrades feel insignificant", "Too linear progression"],
        "gene_signature": ["meta_progression", "permanent_upgrades", "roguelite", "run_based"],
    },
    "emergent_narrative": {
        "name": "Emergent/Simulation Narrative",
        "category": "Narrative",
        "description": "Stories that emerge from systemic interactions rather than scripted events. Player actions + AI systems create unique narratives.",
        "examples": ["RimWorld", "Dwarf Fortress", "Crusader Kings", "The Sims", "Valheim"],
        "mechanics": ["ai_driven_characters", "relationship_systems", "random_events", "procedural_stories"],
        "success_conditions": ["Deep simulation systems", "AI with believable behaviors", "Emotional attachment to characters"],
        "failure_modes": ["Stories feel random not meaningful", "AI breaks immersion", "Players can't form narratives"],
        "gene_signature": ["emergent_narrative", "simulation", "procedural_storytelling", "ai_characters"],
    },
    "asymmetric_coop": {
        "name": "Asymmetric Cooperative Gameplay",
        "category": "Social",
        "description": "Players have fundamentally different abilities/roles and must coordinate to succeed. Creates unique communication dynamics.",
        "examples": ["It Takes Two", "A Way Out", "Keep Talking and Nobody Explodes", "We Were Here"],
        "mechanics": ["different_abilities", "forced_cooperation", "communication_puzzles", "role_dependency"],
        "success_conditions": ["Balanced asymmetry", "Clear communication channels", "Neither role feels useless"],
        "failure_modes": ["One role feels like sidekick", "Frustration when partner fails", "Too dependent on communication"],
        "gene_signature": ["asymmetric_gameplay", "coop_only", "role_dependency", "communication_focus"],
    },
    "automation_factory": {
        "name": "Automation/Factory Building",
        "category": "Mechanic",
        "description": "Players design and optimize production chains. Core loop: extract → process → combine → optimize → scale.",
        "examples": ["Factorio", "Satisfactory", "Dyson Sphere Program", "Palworld", "Mindustry"],
        "mechanics": ["conveyor_belts", "production_chains", "resource_extraction", "efficiency_optimization"],
        "success_conditions": ["Satisfying optimization feedback", "Clear bottlenecks to solve", "Scalable complexity"],
        "failure_modes": ["Overwhelming complexity curve", "Tedious manual setup", "No optimization payoff"],
        "gene_signature": ["automation", "factory_sim", "production_chains", "optimization_puzzle"],
    },
    "aging_mechanic": {
        "name": "Aging/Time-as-Resource Mechanic",
        "category": "Innovation",
        "description": "Player character ages as a core mechanic, creating natural consequences and emergent narratives around time passing.",
        "examples": ["Sifu", "Chrono Trigger", "Fable", "The Sims (legacy challenge)"],
        "mechanics": ["age_progression", "stat_changes_with_age", "generational_play", "time_pressure"],
        "success_conditions": ["Aging feels meaningful not punitive", "Clear tradeoffs at different ages", "Unique replay value"],
        "failure_modes": ["Too punishing at old age", "No reason to play young", "Cosmetic-only aging"],
        "gene_signature": ["aging_system", "time_mechanic", "generational", "stat_evolution"],
    },
    "micro_world": {
        "name": "Micro-World Perspective",
        "category": "World",
        "description": "Players are shrunk to tiny size, making everyday environments epic. Familiar objects become massive set pieces.",
        "examples": ["Grounded", "It Takes Two (segments)", "Little Nightmares", "Pikmin"],
        "mechanics": ["scale_shift", "environmental_hazards", "everyday_object_usage", "insect_enemies"],
        "success_conditions": ["Creative environmental design", "Scale feels consistent", "Familiar-yet-alien aesthetic"],
        "failure_modes": ["Scale inconsistencies break immersion", "Limited environmental variety", "Gimmick wears off"],
        "gene_signature": ["micro_world", "scale_shift", "environmental_storytelling", "insect_ecosystem"],
    },
    "possession_body_swap": {
        "name": "Possession/Body-Swapping Mechanic",
        "category": "Innovation",
        "description": "Players can possess, control, or swap between different bodies/characters, each with unique abilities and perspectives.",
        "examples": ["Soulmask", "Mario Odyssey", "Dishonored (possession)", "Driver: San Francisco"],
        "mechanics": ["body_possession", "character_switching", "ability_variety", "consciousness_transfer"],
        "success_conditions": ["Each body feels meaningfully different", "Strategic swapping decisions", "Narrative integration"],
        "failure_modes": ["Bodies feel samey", "Optimal body eliminates choice", "Swapping is tedious"],
        "gene_signature": ["possession_mechanic", "body_swap", "character_variety", "strategic_choice"],
    },
    "god_simulation": {
        "name": "God Simulation / World Sculpting",
        "category": "Innovation",
        "description": "Players act as a deity or creator, shaping worlds and watching civilizations evolve. Power fantasy through creation.",
        "examples": ["Black & White", "Populous", "From Dust", "WorldBox", " Genesis (Gaia synthesis)"],
        "mechanics": ["world_sculpting", "civilization_watching", "indirect_influence", "terraforming"],
        "success_conditions": ["Creation feels impactful", "Civilizations behave believably", "Emergent stories from creation"],
        "failure_modes": ["Too passive = boring", "Civilization AI too simple", "No meaningful choices"],
        "gene_signature": ["god_simulation", "world_sculpting", "emergent_civilization", "indirect_control"],
    },
    "physics_comedy": {
        "name": "Physics Comedy / Intentional Jank",
        "category": "Aesthetic",
        "description": "Deliberately imperfect physics that create humorous, shareable moments. Jank becomes a feature, not a bug.",
        "examples": ["Gang Beasts", "Human Fall Flat", "Heave Ho", "Super Bunny Man", "Octodad"],
        "mechanics": ["ragdoll_physics", "intentional_clunkiness", "grab_mechanics", "fail_forward"],
        "success_conditions": ["Failures are funny not frustrating", "Physics allow creative solutions", "Shareable moments"],
        "failure_modes": ["Frustration outweighs humor", "Physics feel unfair", "Limited skill expression"],
        "gene_signature": ["physics_comedy", "ragdoll", "intentional_jank", "fail_forward", "streamer_bait"],
    },
    "mimic_hunter": {
        "name": "Mimic/Disguise Among Enemies",
        "category": "Social",
        "description": "Players must blend in with AI-controlled characters to achieve objectives. Observation and social deduction in single-player.",
        "examples": ["Unspottable", "Hitman series", "Among Us (AI mode)", "Spy Party"],
        "mechanics": ["blending_in", "observation", "behavior_mimicry", "elimination"],
        "success_conditions": ["AI behavior is convincing", "Tension between hiding and acting", "Skill-based blending"],
        "failure_modes": ["AI too easy to fool", "Blending feels random", "No progression in skill"],
        "gene_signature": ["hidden_role", "blending_mechanic", "observation", "social_deduction"],
    },
    "companion_ai": {
        "name": "Companion AI Characters",
        "category": "Social",
        "description": "AI companions that assist, learn, and develop relationships with the player. Creates emotional bonds and emergent gameplay.",
        "examples": ["Sons Of The Forest (Kelvin)", "The Last Guardian (Trico)", "BioShock Infinite (Elizabeth)", "Palworld (Pals)"],
        "mechanics": ["ai_companion", "command_system", "relationship_system", "assistance_mechanics"],
        "success_conditions": ["Companion feels helpful not hindering", "Emotional connection develops", "Clear communication of companion state"],
        "failure_modes": ["Companion AI is frustrating", "Companion dies too easily", "No emotional payoff"],
        "gene_signature": ["companion_ai", "relationship_system", "ai_assistance", "emotional_bond"],
    },
}

# Pattern search and recommendation
def find_patterns_by_category(category: str) -> List[Dict]:
    return [p for p in DESIGN_PATTERNS_CATALOG.values() if p["category"] == category]

def find_patterns_by_gene(gene: str) -> List[Dict]:
    return [p for p in DESIGN_PATTERNS_CATALOG.values() if gene in p.get("gene_signature", [])]

def recommend_patterns(genome_tags: List[str], top_n: int = 5) -> List[Dict]:
    """基于现有基因标签推荐设计模式"""
    scored = []
    for name, pattern in DESIGN_PATTERNS_CATALOG.items():
        overlap = len(set(genome_tags) & set(pattern.get("gene_signature", [])))
        if overlap > 0:
            scored.append((overlap, name, pattern))
    scored.sort(key=lambda x: -x[0])
    return [{"name": name, "overlap": score, **pattern} for score, name, pattern in scored[:top_n]]

def get_all_categories() -> List[str]:
    cats = set()
    for p in DESIGN_PATTERNS_CATALOG.values():
        cats.add(p["category"])
    return sorted(cats)

def get_all_pattern_names() -> List[str]:
    return sorted(DESIGN_PATTERNS_CATALOG.keys())

def pattern_count() -> int:
    return len(DESIGN_PATTERNS_CATALOG)
