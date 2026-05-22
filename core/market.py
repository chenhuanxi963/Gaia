"""
Gaia Market Predictor — 修复版 (兼容dict/object mechanics)
"""
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass, field
import math
from core.genome import GameGenome, DesignBlueprint


@dataclass
class MarketPrediction:
    game_name: str = ""
    overall_score: float = 50.0
    tier: str = "B"
    estimated_audience_millions: float = 1.0
    virality_score: float = 50.0
    retention_30day: float = 30.0
    competitive_advantage: float = 50.0
    revenue_potential: str = "moderate"
    risk_factors: List[str] = field(default_factory=list)
    strength_factors: List[str] = field(default_factory=list)
    similar_successful_games: List[str] = field(default_factory=list)


def _m(g, attr, default=False):
    """Safe mechanic accessor"""
    m = g.mechanics
    if isinstance(m, dict): return m.get(attr, default)
    return getattr(m, attr, default)

def _tags(g): return g.design_tags if isinstance(g.design_tags, list) else []

GENRE_BASELINES = {
    "Survival": {"avg_audience": 5.0, "retention": 35, "virality": 55},
    "Action RPG": {"avg_audience": 8.0, "retention": 30, "virality": 40},
    "Action": {"avg_audience": 10.0, "retention": 25, "virality": 45},
    "Co-op": {"avg_audience": 3.0, "retention": 40, "virality": 70},
    "Platformer": {"avg_audience": 2.0, "retention": 20, "virality": 35},
    "Puzzle": {"avg_audience": 1.5, "retention": 15, "virality": 25},
    "Roguelite": {"avg_audience": 3.0, "retention": 35, "virality": 50},
    "Party": {"avg_audience": 2.0, "retention": 45, "virality": 80},
    "Sandbox": {"avg_audience": 6.0, "retention": 40, "virality": 60},
    "Horror": {"avg_audience": 3.0, "retention": 20, "virality": 65},
    "Crafting": {"avg_audience": 4.0, "retention": 35, "virality": 50},
}

GENE_IMPACT = {
    "open_world": {"audience": 2.0, "retention": 10, "virality": 5},
    "coop_friendly": {"audience": 1.5, "retention": 15, "virality": 20},
    "coop": {"audience": 1.5, "retention": 15, "virality": 20},
    "procedural_generation": {"audience": 1.0, "retention": 10, "virality": 5},
    "crafting_system": {"audience": 1.0, "retention": 10, "virality": 5},
    "base_building": {"audience": 1.5, "retention": 15, "virality": 10},
    "moddable": {"audience": 1.0, "retention": 15, "virality": 10},
    "competitive": {"audience": 2.0, "retention": 20, "virality": 15},
    "streamer_bait": {"audience": 2.0, "retention": 0, "virality": 30},
    "viral_potential": {"audience": 3.0, "retention": 5, "virality": 35},
    "atmospheric": {"audience": 0.5, "retention": 5, "virality": 10},
    "polished_aa": {"audience": 1.0, "retention": 5, "virality": 5},
    "game_of_the_year": {"audience": 5.0, "retention": 20, "virality": 25},
}


class MarketPredictor:
    def __init__(self, genomes=None):
        self.reference_genomes = genomes or []

    def predict(self, genome):
        p = MarketPrediction(game_name=genome.game_name)
        base = self._baseline(genome.genre)
        adj = self._gene_adj(genome)
        
        audience = base["avg_audience"] + adj["audience"]
        p.estimated_audience_millions = max(0.1, audience)
        p.retention_30day = max(5, min(95, base["retention"] + adj["retention"]))
        p.virality_score = max(10, min(95, base["virality"] + adj["virality"]))
        
        p.overall_score = min(100, audience*8)*0.3 + p.retention_30day*0.25 + p.virality_score*0.25 + genome.innovation_score*0.2
        
        uniques = genome.mechanics.get("unique_mechanics", []) if isinstance(genome.mechanics, dict) else genome.mechanics.unique_mechanics
        p.competitive_advantage = genome.innovation_score*0.6 + len(uniques)*3
        
        if p.overall_score > 85: p.tier = "S"
        elif p.overall_score > 70: p.tier = "A"
        elif p.overall_score > 50: p.tier = "B"
        else: p.tier = "C"
        
        p.strength_factors = self._strengths(genome)
        p.risk_factors = self._risks(genome)
        p.similar_successful_games = self._find_similar(genome)
        
        if p.tier == "S": p.revenue_potential = "blockbuster"
        elif p.tier == "A": p.revenue_potential = "strong"
        elif p.tier == "B": p.revenue_potential = "moderate"
        else: p.revenue_potential = "niche"
        
        return p

    def batch_predict(self, genomes):
        return sorted([self.predict(g) for g in genomes], key=lambda x: -x.overall_score)

    def _baseline(self, genres):
        b = {"avg_audience": 2.0, "retention": 25, "virality": 40}; m = 0
        for g in genres:
            if g in GENRE_BASELINES:
                for k in b: b[k] += GENRE_BASELINES[g][k]
                m += 1
        if m > 0:
            for k in b: b[k] /= (m+1)
        return b

    def _gene_adj(self, genome):
        adj = {"audience": 0.0, "retention": 0.0, "virality": 0.0}; seen = set()
        for tag in _tags(genome):
            if tag in GENE_IMPACT and tag not in seen:
                imp = GENE_IMPACT[tag]
                adj["audience"] += imp["audience"]
                adj["retention"] += imp["retention"]
                adj["virality"] += imp["virality"]
                seen.add(tag)
        return adj

    def _strengths(self, g):
        s = []
        if g.innovation_score > 80: s.append(f"Highly innovative ({g.innovation_score:.0f})")
        if _m(g, 'has_coop'): s.append("Co-op increases virality and retention")
        uniques = g.mechanics.get("unique_mechanics", []) if isinstance(g.mechanics, dict) else g.mechanics.unique_mechanics
        if len(uniques) > 5: s.append(f"{len(uniques)} unique mechanics — strong differentiation")
        if g.coherence_score > 80: s.append("Excellent design coherence")
        if _m(g, 'has_base_building'): s.append("Base building extends playtime")
        return s

    def _risks(self, g):
        r = []
        if g.innovation_score > 90: r.append("Extremely innovative — may be too niche")
        if g.coherence_score < 50: r.append("Low coherence — may feel disjointed")
        dc = g.difficulty_curve
        dp = dc.death_penalty if hasattr(dc, 'death_penalty') else dc.get('death_penalty', 5)
        if dp > 8: r.append("High death penalty limits casual audience")
        return r

    def _find_similar(self, g):
        sim = []
        for ref in self.reference_genomes:
            overlap = len(set(_tags(g)) & set(_tags(ref)))
            if overlap >= 3 and ref.innovation_score > 70:
                sim.append(ref.game_name)
        return sim[:5]

