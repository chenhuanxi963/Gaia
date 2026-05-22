"""
🎼 Conductor Agent — DAG指挥家
顶层调度·路由决策·熔断恢复·流水线模板
"""
from typing import Dict, Any
from core.agent_base import GaiaAgent, AgentResult, AgentStatus
from core.pipeline import DAGPipeline


class ConductorAgent(GaiaAgent):
    """流水线指挥家"""

    def __init__(self, config=None):
        super().__init__("Conductor", config)

    def execute(self, context):
        pipeline = context.get("pipeline")
        if not pipeline:
            return AgentResult(agent_name=self.name, status=AgentStatus.COMPLETED,
                output={"message": "Standalone mode — pipeline not bound", "mode": "standalone"},
                token_used=50000)

        try:
            viz = pipeline.visualize("ascii")
            mermaid = pipeline.visualize("mermaid")
            stats = pipeline.get_stats()
        except Exception as e:
            return AgentResult(agent_name=self.name, status=AgentStatus.FAILED, error=str(e))

        return AgentResult(agent_name=self.name, status=AgentStatus.COMPLETED,
            output={"visualization": viz, "mermaid": mermaid, "stats": stats,
                    "node_count": len(pipeline.nodes)},
            token_used=400000)
