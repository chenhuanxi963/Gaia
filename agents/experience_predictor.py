"""
📊 ExperiencePredictor Agent — 玩家体验预测引擎

预测: 心流曲线, 情感弧线, 流失风险点, 峰值体验位置
"""
from typing import Dict, Any, List
import math
from core.agent_base import GaiaAgent, AgentResult, AgentStatus
from core.genome import DesignBlueprint, GameGenome


class ExperiencePredictorAgent(GaiaAgent):
    """玩家体验预测器 — 流水线第五层(并行)"""

    def __init__(self, config=None):
        super().__init__("ExperiencePredictor", config)

    def execute(self, context):
        bp = context.get("blueprint")
        if not bp:
            sr = context.get("result_synthesize", {})
            if isinstance(sr, dict): bp = sr.get("blueprint")
        if not bp:
            return AgentResult(agent_name=self.name, status=AgentStatus.FAILED, error="No blueprint")

        genome = bp.genome
        flow = self._predict_flow(genome)
        churn = self._predict_churn(flow, genome)
        emotion = self._predict_emotion(flow)
        peaks = self._find_peaks(flow)

        bp.predicted_engagement_curve = flow
        bp.predicted_churn_points = churn

        return AgentResult(agent_name=self.name, status=AgentStatus.COMPLETED,
            output={"flow_curve": flow, "churn_points": churn, "emotion_arc": emotion,
                    "peak_engagement": max(flow) if flow else 0,
                    "avg_engagement": sum(flow)/len(flow) if flow else 0,
                    "peak_positions": peaks, "retention_prediction": self._retention(flow, genome)},
            token_used=800000)

    def _predict_flow(self, genome) -> List[float]:
        dc = genome.difficulty_curve
        base = dc.curve if dc.curve else [50.0]*10
        if dc.death_penalty > 6.0:
            base = [v*1.2 for v in base]
        if dc.has_dynamic_difficulty:
            smoothed = []
            for i,v in enumerate(base):
                nb = base[max(0,i-1):min(len(base),i+2)]
                smoothed.append(sum(nb)/len(nb))
            return smoothed
        return base

    def _predict_churn(self, flow, genome):
        churns = []
        for i in range(1, len(flow)):
            spike = flow[i]-flow[i-1]
            if spike > 30: churns.append(f"Segment {i}: Difficulty spike +{spike:.0f}")
            if flow[i] < 20: churns.append(f"Segment {i}: Engagement dip ({flow[i]:.0f})")
        if genome.difficulty_curve.death_penalty > 8:
            churns.append("High death penalty may cause early churn (frustration)")
        if genome.difficulty_curve.tutorial_length_minutes > 30:
            churns.append("Long tutorial may lose impatient players")
        return churns

    def _predict_emotion(self, flow):
        if not flow: return "neutral"
        mid = len(flow)//2
        fh, sh = sum(flow[:mid])/mid, sum(flow[mid:])/max(len(flow)-mid,1)
        if sh > fh*1.2: return "rising"
        if fh > sh*1.2: return "falling"
        return "balanced"

    def _find_peaks(self, flow):
        peaks = []
        for i in range(1, len(flow)-1):
            if flow[i] > flow[i-1] and flow[i] > flow[i+1] and flow[i] > 70:
                peaks.append(i)
        return peaks

    def _retention(self, flow, genome):
        avg = sum(flow)/max(len(flow),1)
        fr = genome.difficulty_curve.compute_frustration_index() if hasattr(genome.difficulty_curve, 'compute_frustration_index') else 0.5
        base = 50 + (avg-50)*0.5
        return min(95, max(5, base - fr*30))
