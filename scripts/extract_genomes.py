"""
Gaia — Phase 2: Deep Game Design DNA Extraction
Batch 1: Action, Souls-like, Hack & Slash
"""
import sys, os, json
sys.path.insert(0, "/data/gaia")
from core.genome import *

GENOMES = {}

# ============ 魂Like / 高难度动作 ============
GENOMES["Sifu"] = GameGenome(
    game_name="Sifu", engine="UE4", genre=["Action", "Roguelite", "Beat 'em up", "Martial Arts"],
    release_year=2022, developer="Sloclap",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.FIGHTING, progression=ProgressionStyle.ROGUELIKE_RUN,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.CINEMATIC,
        difficulty=DifficultyStyle.PUNISHING,
        unique_mechanics=["aging_system", "death_counter", "skill_permanence", "environmental_combat",
                         "parry_structure_system", "takedown_animations", "martial_arts_stance_system"]),
    difficulty_curve=DifficultyCurve(
        curve=[20,30,45,55,65,70,75,80,85,90], peak_position=0.9, death_penalty=8.5),
    design_tags=["soulslike_difficulty", "roguelite_aging", "martial_arts", "replayability",
                 "mastery_focus", "boss_rush_style", "tight_hitboxes", "cinematic_camera", "combo_system"],
    innovation_score=92.0, coherence_score=88.0,
)

GENOMES["BlackMythWukong"] = GameGenome(
    game_name="Black Myth: Wukong", engine="UE5", genre=["Action RPG", "Soulslike", "Chinese Mythology"],
    release_year=2024, developer="Game Science",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.REALTIME_ACTION, progression=ProgressionStyle.SKILL_TREE,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.CINEMATIC,
        difficulty=DifficultyStyle.PUNISHING,
        unique_mechanics=["transformation_system", "stance_combat", "spirit_skills", "staff_stances",
                         "mythological_bosses", "qi_system", "immobilize_spell"]),
    difficulty_curve=DifficultyCurve(
        curve=[15,25,38,48,58,65,72,78,85,95], peak_position=0.95, death_penalty=7.5),
    design_tags=["soulslike", "chinese_mythology", "boss_driven", "transformation_mechanic",
                 "cinematic_spectacle", "cultural_design", "technical_showcase", "ue5_nanite_lumen"],
    innovation_score=88.0, coherence_score=90.0,
)

GENOMES["DevilMayCry5"] = GameGenome(
    game_name="Devil May Cry 5", engine="RE Engine", genre=["Action", "Hack & Slash", "Stylish Action"],
    release_year=2019, developer="Capcom",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.REALTIME_ACTION, progression=ProgressionStyle.ABILITY_UNLOCK,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.CINEMATIC,
        difficulty=DifficultyStyle.SELECTABLE,
        unique_mechanics=["style_ranking_SSS", "triple_character_system", "devil_trigger",
                         "exceed_system", "air_combo", "royal_guard", "quadruple_style_switch"]),
    difficulty_curve=DifficultyCurve(
        curve=[10,20,30,40,50,60,65,70,75,80], peak_position=0.8, death_penalty=2.0, has_dynamic_difficulty=True),
    design_tags=["stylish_action", "combo_depth", "skill_ceiling", "replayability",
                 "character_switching", "re_engine_showcase", "japanese_action", "technical_mastery"],
    innovation_score=85.0, coherence_score=95.0,
)

# ============ 生存建造系 ============
GENOMES["Valheim"] = GameGenome(
    game_name="Valheim", engine="Unity", genre=["Survival", "Sandbox", "Action RPG", "Viking"],
    release_year=2021, developer="Iron Gate Studio",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.REALTIME_ACTION, progression=ProgressionStyle.GEAR_DRIVEN,
        world=WorldStyle.PROCEDURAL, narrative=NarrativeStyle.EMERGENT,
        difficulty=DifficultyStyle.PLAYER_DRIVEN, has_crafting=True, has_base_building=True,
        unique_mechanics=["boss_gated_progression", "viksing_theme", "food_stamina_health_system",
                         "structural_integrity", "smoke_ventilation", "boat_building", "portal_network",
                         "weather_affects_gameplay", "comfort_system"]),
    difficulty_curve=DifficultyCurve(
        curve=[5,15,30,50,65,75,80,85,88,90], peak_position=0.7, death_penalty=5.0),
    design_tags=["viksing_survival", "atmospheric", "coop_focus", "procedural_world",
                 "boss_progression_gate", "building_sandbox", "low_poly_charm", "brutal_exploration"],
    innovation_score=82.0, coherence_score=92.0,
)

GENOMES["Raft"] = GameGenome(
    game_name="Raft", engine="Unity", genre=["Survival", "Adventure", "Crafting"],
    release_year=2018, developer="Redbeet Interactive",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.REALTIME_ACTION, progression=ProgressionStyle.GEAR_DRIVEN,
        world=WorldStyle.PROCEDURAL, narrative=NarrativeStyle.ENVIRONMENTAL,
        difficulty=DifficultyStyle.STATIC, has_crafting=True, has_base_building=True,
        unique_mechanics=["floating_base", "hook_mechanic", "ocean_survival", "raft_expansion",
                        "story_islands", "shark_antagonist", "desalination", "research_table"]),
    design_tags=["ocean_survival", "floating_base", "incremental_expansion",
                 "story_driven_progression", "coop_friendly", "resource_loop"],
    innovation_score=78.0, coherence_score=85.0,
)

GENOMES["TheForest"] = GameGenome(
    game_name="The Forest", engine="Unity", genre=["Survival", "Horror", "Crafting"],
    release_year=2014, developer="Endnight Games",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.REALTIME_ACTION, progression=ProgressionStyle.GEAR_DRIVEN,
        world=WorldStyle.OPEN_WORLD, narrative=NarrativeStyle.ENVIRONMENTAL,
        difficulty=DifficultyStyle.STATIC, has_crafting=True, has_base_building=True, has_stealth=True,
        unique_mechanics=["cannibal_ai", "effigy_system", "sanity_system", "cave_exploration",
                         "mutant_enemies", "trapping", "cannibal_fear_respect"]),
    design_tags=["survival_horror", "cannibal_enemy_ai", "base_defense", "environmental_storytelling",
                 "cave_system", "crafting_tree", "coop_survival"],
    innovation_score=84.0, coherence_score=80.0,
)

GENOMES["SonsOfTheForest"] = GameGenome(
    game_name="Sons Of The Forest", engine="Unity", genre=["Survival", "Horror", "Crafting"],
    release_year=2023, developer="Endnight Games",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.REALTIME_ACTION, progression=ProgressionStyle.GEAR_DRIVEN,
        world=WorldStyle.OPEN_WORLD, narrative=NarrativeStyle.ENVIRONMENTAL,
        difficulty=DifficultyStyle.STATIC, has_crafting=True, has_base_building=True,
        unique_mechanics=["companion_ai_kelvin_virginia", "3d_printer", "seasons_system",
                         "advanced_building", "gps_tracker", "mutant_evolution"]),
    design_tags=["survival_horror", "companion_ai", "seasons_cycle", "advanced_crafting",
                 "environmental_storytelling", "coop", "open_world_survival"],
    innovation_score=82.0, coherence_score=83.0,
)

GENOMES["GreenHell"] = GameGenome(
    game_name="Green Hell", engine="Unity", genre=["Survival", "Simulation", "Psychological"],
    release_year=2019, developer="Creepy Jar",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.REALTIME_ACTION, progression=ProgressionStyle.GEAR_DRIVEN,
        world=WorldStyle.OPEN_WORLD, narrative=NarrativeStyle.ENVIRONMENTAL,
        difficulty=DifficultyStyle.PUNISHING, has_crafting=True, has_base_building=True,
        unique_mechanics=["realistic_body_simulation", "macro_nutrient_system", "sanity_mechanics",
                         "wound_system", "leech_parasites", "mental_health", "ayahuasca_visions"]),
    design_tags=["hardcore_survival", "body_simulation", "psychological_horror", "realism",
                 "jungle_setting", "nutrient_management", "mental_health_mechanic"],
    innovation_score=86.0, coherence_score=87.0,
)

GENOMES["7DaysToDie"] = GameGenome(
    game_name="7 Days To Die", engine="Unity", genre=["Survival", "Zombie", "Tower Defense", "Sandbox"],
    release_year=2013, developer="The Fun Pimps",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.SHOOTER, progression=ProgressionStyle.SKILL_TREE,
        world=WorldStyle.PROCEDURAL, narrative=NarrativeStyle.EMERGENT,
        difficulty=DifficultyStyle.SELECTABLE, has_crafting=True, has_base_building=True,
        unique_mechanics=["7_day_horde", "voxel_world", "structural_integrity", "blood_moon",
                         "tiered_loot", "traders", "crafting_quality_system"]),
    design_tags=["zombie_survival", "horde_defense", "voxel_sandbox", "cycle_rhythm",
                 "rpg_progression", "coop_focus", "moddable"],
    innovation_score=80.0, coherence_score=75.0,
)

GENOMES["Enshrouded"] = GameGenome(
    game_name="Enshrouded", engine="Custom (Holistic)", genre=["Survival", "Action RPG", "Voxel Building"],
    release_year=2024, developer="Keen Games",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.REALTIME_ACTION, progression=ProgressionStyle.SKILL_TREE,
        world=WorldStyle.OPEN_WORLD, narrative=NarrativeStyle.ENVIRONMENTAL,
        difficulty=DifficultyStyle.STATIC, has_crafting=True, has_base_building=True, has_parkour=True,
        unique_mechanics=["voxel_building_freedom", "shroud_mechanic", "glider", "grappling_hook",
                         "classless_skill_tree", "npc_rescue", "flame_altar"]),
    design_tags=["survival_rpg_hybrid", "voxel_building", "shroud_hazard", "glider_movement",
                 "skill_tree_freedom", "atmospheric", "coop_multiplayer"],
    innovation_score=87.0, coherence_score=86.0,
)

GENOMES["Palworld"] = GameGenome(
    game_name="Palworld", engine="UE5", genre=["Survival", "Monster Collecting", "Automation", "Shooter"],
    release_year=2024, developer="Pocketpair",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.SHOOTER, progression=ProgressionStyle.LEVEL_BASED,
        world=WorldStyle.OPEN_WORLD, narrative=NarrativeStyle.EMERGENT,
        difficulty=DifficultyStyle.STATIC, has_crafting=True, has_base_building=True,
        unique_mechanics=["pal_capture", "pal_labor_automation", "pal_mounts", "pal_breeding",
                         "factory_sim", "gun_combat", "pal_fusion", "raid_battles"]),
    design_tags=["monster_collecting", "automation_factory", "survival", "genre_mashup",
                 "dark_humor", "pokemon_with_guns", "open_world", "breeding_mechanics"],
    innovation_score=93.0, coherence_score=72.0,
)

GENOMES["Soulmask"] = GameGenome(
    game_name="Soulmask", engine="UE5", genre=["Survival", "Action RPG", "Tribe Management"],
    release_year=2024, developer="CampFire Studio",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.REALTIME_ACTION, progression=ProgressionStyle.GEAR_DRIVEN,
        world=WorldStyle.OPEN_WORLD, narrative=NarrativeStyle.ENVIRONMENTAL,
        difficulty=DifficultyStyle.PUNISHING, has_crafting=True, has_base_building=True,
        unique_mechanics=["mask_system", "body_possession", "tribe_management", "consciousness_transfer",
                         "tribal_automation", "brutal_survival"]),
    design_tags=["tribal_survival", "possession_mechanic", "mask_system", "tribe_automation",
                 "open_world", "action_combat", "survival_crafting"],
    innovation_score=80.0, coherence_score=78.0,
)

GENOMES["Icarus"] = GameGenome(
    game_name="Icarus", engine="UE4", genre=["Survival", "Session-based", "Sci-Fi"],
    release_year=2021, developer="RocketWerkz",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.SHOOTER, progression=ProgressionStyle.LEVEL_BASED,
        world=WorldStyle.OPEN_WORLD, narrative=NarrativeStyle.EMERGENT,
        difficulty=DifficultyStyle.PUNISHING, has_crafting=True, has_base_building=True,
        unique_mechanics=["session_drops", "permadeath_timer", "orbital_workshop", "tech_tree",
                         "exotic_extraction", "weather_hazards", "prospect_system"]),
    design_tags=["session_survival", "sci_fi", "drop_mechanic", "permadeath_session",
                 "tech_progression", "hazard_environment", "extraction_objective"],
    innovation_score=82.0, coherence_score=80.0,
)

GENOMES["Grounded"] = GameGenome(
    game_name="Grounded", engine="UE4", genre=["Survival", "Adventure", "Micro-world"],
    release_year=2020, developer="Obsidian Entertainment",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.REALTIME_ACTION, progression=ProgressionStyle.GEAR_DRIVEN,
        world=WorldStyle.OPEN_WORLD, narrative=NarrativeStyle.ENVIRONMENTAL,
        difficulty=DifficultyStyle.SELECTABLE, has_crafting=True, has_base_building=True,
        unique_mechanics=["micro_world_perspective", "insect_ecosystem", "backyard_biomes",
                         "lab_story", "insect_faction_warfare", "zip_lines", "pet_insects"]),
    design_tags=["micro_world", "honey_i_shrunk", "insect_combat", "backyard_exploration",
                 "survival_lite", "coop_adventure", "polished_aa", "story_driven"],
    innovation_score=85.0, coherence_score=90.0,
)

# ============ 合作 / Party / 独特机制 ============
GENOMES["ItTakesTwo"] = GameGenome(
    game_name="It Takes Two", engine="UE4", genre=["Co-op Adventure", "Platformer", "Puzzle"],
    release_year=2021, developer="Hazelight Studios",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.REALTIME_ACTION, progression=ProgressionStyle.ABILITY_UNLOCK,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.CINEMATIC,
        difficulty=DifficultyStyle.STATIC,
        unique_mechanics=["mandatory_split_screen_coop", "asymmetric_abilities",
                         "per_level_mechanic_shift", "genre_hopping", "emotional_narrative",
                         "mini_game_universe", "friends_pass"]),
    difficulty_curve=DifficultyCurve(
        curve=[5,10,15,20,25,30,35,40,45,50], peak_position=0.5, death_penalty=1.0),
    design_tags=["coop_only", "split_screen", "genre_bending", "emotional_storytelling",
                 "asymmetric_gameplay", "family_friendly", "accessible", "game_of_the_year"],
    innovation_score=95.0, coherence_score=93.0,
)

GENOMES["ChainedTogether"] = GameGenome(
    game_name="Chained Together", engine="UE4", genre=["Co-op", "Physics", "Platformer"],
    release_year=2024, developer="Anegar Games",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.HYBRID, progression=ProgressionStyle.LEVEL_BASED,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.EMERGENT,
        difficulty=DifficultyStyle.PUNISHING,
        unique_mechanics=["chain_mechanic", "physics_coordination", "hell_ascension",
                         "cooperative_movement", "fall_penalty"]),
    design_tags=["coop_physics", "chain_constraint", "frustration_comedy", "streamer_bait",
                 "climbing", "hell_theme", "viral_potential"],
    innovation_score=78.0, coherence_score=82.0,
)

GENOMES["HeaveHo"] = GameGenome(
    game_name="Heave Ho", engine="Unity", genre=["Physics", "Party", "Co-op"],
    release_year=2019, developer="Le Cartel Studio",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.HYBRID, progression=ProgressionStyle.LEVEL_BASED,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.EMERGENT,
        difficulty=DifficultyStyle.PUNISHING,
        unique_mechanics=["grab_and_swing_physics", "body_stacking", "local_multiplayer", "hand_drawn_art"]),
    design_tags=["physics_party", "grab_mechanics", "coop_chaos", "hand_drawn", "indie_gem", "accessibility"],
    innovation_score=75.0, coherence_score=80.0,
)

GENOMES["SuperBunnyMan"] = GameGenome(
    game_name="Super Bunny Man", engine="Unity", genre=["Physics", "Party", "Co-op"],
    release_year=2017, developer="Catobyte",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.HYBRID, progression=ProgressionStyle.LEVEL_BASED,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.EMERGENT,
        difficulty=DifficultyStyle.PUNISHING,
        unique_mechanics=["physics_based", "ragdoll_movement", "coop_carry", "rolling_physics", "intentional_clunkiness"]),
    design_tags=["physics_comedy", "ragdoll", "coop_frustration", "party_platformer", "intentional_jank", "speedrun_potential"],
    innovation_score=65.0, coherence_score=70.0,
)

GENOMES["PummelParty"] = GameGenome(
    game_name="Pummel Party", engine="Unity", genre=["Party", "Board Game", "Mini-games"],
    release_year=2018, developer="Rebuilt Games",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.HYBRID, progression=ProgressionStyle.ROGUELIKE_RUN,
        world=WorldStyle.INSTANCED, narrative=NarrativeStyle.EMERGENT,
        difficulty=DifficultyStyle.STATIC,
        unique_mechanics=["mario_party_inspired", "board_game_items", "mini_game_collection", "friendly_betrayal"]),
    design_tags=["party_game", "mario_party_like", "couch_coop", "mini_games", "competitive", "board_game_hybrid"],
    innovation_score=55.0, coherence_score=75.0,
)

GENOMES["Unspottable"] = GameGenome(
    game_name="Unspottable", engine="Unity", genre=["Party", "Hidden Role", "Local Multiplayer"],
    release_year=2020, developer="GrosChevaux",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.HYBRID, progression=ProgressionStyle.ROGUELIKE_RUN,
        world=WorldStyle.INSTANCED, narrative=NarrativeStyle.EMERGENT,
        difficulty=DifficultyStyle.PLAYER_DRIVEN,
        unique_mechanics=["hidden_among_ai", "blending_mechanic", "observation_deduction", "local_multiplayer_only"]),
    design_tags=["hidden_role", "observation", "local_multiplayer", "party", "social_deduction_lite", "ai_blending"],
    innovation_score=72.0, coherence_score=78.0,
)

# ============ Indie / Godot / 小品类 ============
GENOMES["Pratfall"] = GameGenome(
    game_name="Pratfall", engine="Godot .NET", genre=["Platformer", "Arcade", "Indie"],
    release_year=2023, developer="Indie",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.HYBRID, progression=ProgressionStyle.LEVEL_BASED,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.EMERGENT,
        difficulty=DifficultyStyle.PUNISHING,
        unique_mechanics=["precision_platforming", "godot_dotnet", "retry_focus", "speed_run"]),
    design_tags=["platformer", "godot_engine", "indie", "precision", "moddable"],
    innovation_score=55.0, coherence_score=72.0,
)

GENOMES["ClimberAnimalsTogether"] = GameGenome(
    game_name="Climber Animals Together", engine="Unity", genre=["Co-op", "Physics", "Climbing"],
    release_year=2024, developer="Unknown",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.HYBRID, progression=ProgressionStyle.LEVEL_BASED,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.EMERGENT,
        difficulty=DifficultyStyle.PUNISHING,
        unique_mechanics=["animal_physics", "climbing_mechanic", "coop_movement", "animal_characters"]),
    design_tags=["physics_platformer", "coop", "climbing", "animal_characters", "indie"],
    innovation_score=68.0, coherence_score=74.0,
)

GENOMES["FishStickProtocol"] = GameGenome(
    game_name="Fish Stick Protocol", engine="Unity", genre=["Puzzle", "Indie", "Experimental"],
    release_year=2024, developer="Unknown",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.HYBRID, progression=ProgressionStyle.LEVEL_BASED,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.ENVIRONMENTAL,
        difficulty=DifficultyStyle.STATIC,
        unique_mechanics=["fish_stick_mechanic", "puzzle_box", "experimental"]),
    design_tags=["experimental", "puzzle", "indie", "physics"],
    innovation_score=70.0, coherence_score=65.0,
)

# ============ RE Engine / Horror ============
GENOMES["ResidentEvilRequiem"] = GameGenome(
    game_name="Resident Evil Requiem", engine="RE Engine", genre=["Survival Horror", "Action"],
    release_year=2023, developer="Capcom",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.SHOOTER, progression=ProgressionStyle.GEAR_DRIVEN,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.CINEMATIC,
        difficulty=DifficultyStyle.SELECTABLE,
        unique_mechanics=["survival_horror", "resource_scarcity", "atmosphere_tension", "re_engine_graphics"]),
    design_tags=["survival_horror", "re_engine", "resource_management", "atmospheric", "cinematic", "capcom"],
    innovation_score=70.0, coherence_score=88.0,
)

# ============ TMNT / Beat 'em up ============
GENOMES["TMNTSplinteredFate"] = GameGenome(
    game_name="TMNT Splintered Fate", engine="Unknown", genre=["Action", "Roguelite", "Beat 'em up"],
    release_year=2024, developer="Super Evil Megacorp",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.FIGHTING, progression=ProgressionStyle.ROGUELIKE_RUN,
        world=WorldStyle.INSTANCED, narrative=NarrativeStyle.CINEMATIC,
        difficulty=DifficultyStyle.DYNAMIC,
        unique_mechanics=["tmnt_ip", "hades_style_roguelite", "four_character_choice", "coop_multiplayer"]),
    design_tags=["roguelite", "tmnt", "hades_like", "beat_em_up", "licensed_ip", "coop", "narrative_choice"],
    innovation_score=68.0, coherence_score=82.0,
)

# ============ Others ============
GENOMES["ScapeGoat"] = GameGenome(
    game_name="ScapeGoat", engine="UE4", genre=["Puzzle", "Narrative"],
    release_year=2024, developer="Unknown",
    mechanics=MechanicFingerprint(
        combat=CombatStyle.HYBRID, progression=ProgressionStyle.LEVEL_BASED,
        world=WorldStyle.LINEAR, narrative=NarrativeStyle.CINEMATIC,
        difficulty=DifficultyStyle.STATIC,
        unique_mechanics=["psychological_narrative", "choice_matters"]),
    design_tags=["narrative_focus", "indie", "psychological", "choice_driven"],
    innovation_score=65.0, coherence_score=75.0,
)

# Save
genome_dicts = {k: v.to_dict() for k, v in GENOMES.items()}
with open("/tmp/gaia_genomes.json", "w") as f:
    json.dump(genome_dicts, f, indent=2, ensure_ascii=False)

print(f"✅ Saved {len(GENOMES)} genomes to /tmp/gaia_genomes.json")
print(f"\n{'='*70}")
print(f"{'Game':<30s} {'Innov.':>5s} {'Coher.':>5s} {'Engine':>12s}")
print(f"{'='*70}")
for name, g in sorted(GENOMES.items(), key=lambda x: -x[1].innovation_score):
    print(f"{g.game_name:<30s} {g.innovation_score:>3.0f}   {g.coherence_score:>3.0f}   {g.engine:>12s}")
print(f"{'='*70}")
