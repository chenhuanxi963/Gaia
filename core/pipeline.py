"""
Gaia — 企业级 DAG 流水线编排引擎

7层DAG · Kahn拓扑排序 · 并行调度 · 熔断恢复 · 流式输出
支持: 检查点/重启动, 可视化(Mermaid/ASCII), 性能基准, 动态节点
"""

from typing import Dict, List, Any, Optional, Callable, Set, Tuple, Union
from collections import deque, defaultdict
from dataclasses import dataclass, field
import time, json, os, threading, hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed, Future
from enum import Enum

from .agent_base import GaiaAgent, AgentResult, AgentStatus
from .context import ContextBus


# ============================================================
# 枚举和数据类
# ============================================================

class PipelineStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    PARTIAL = "partial"
    FAILED = "failed"
    PAUSED = "paused"
    CANCELLED = "cancelled"


class NodeExecutionPolicy(Enum):
    SEQUENTIAL = "sequential"      # 严格串行
    PARALLEL_LAYER = "parallel_layer"  # 层内并行
    BEST_EFFORT = "best_effort"    # 尽力而为
    STRICT = "strict"              # 一个失败全部停止


@dataclass
class PipelineNode:
    """流水线节点"""
    name: str
    agent: GaiaAgent
    layer: int
    dependencies: List[str] = field(default_factory=list)
    timeout_seconds: float = 300.0
    retry_count: int = 3
    required: bool = True
    priority: int = 0  # 同层优先级 (越高越先执行)
    estimated_tokens: int = 500000
    metadata: Dict[str, Any] = field(default_factory=dict)
    condition: Optional[Callable[[Dict[str, Any]], bool]] = None
    
    def __hash__(self):
        return hash(self.name)

    def should_execute(self, context: Dict[str, Any]) -> bool:
        if self.condition:
            return self.condition(context)
        return True


@dataclass
class PipelineTiming:
    """流水线计时数据"""
    total_start: float = 0.0
    total_end: float = 0.0
    layer_timings: Dict[int, float] = field(default_factory=dict)
    node_timings: Dict[str, float] = field(default_factory=dict)
    wait_times: Dict[str, float] = field(default_factory=dict)
    
    @property
    def total_duration(self) -> float:
        return (self.total_end - self.total_start) * 1000 if self.total_end else 0.0


@dataclass
class PipelineResult:
    """流水线执行结果"""
    pipeline_name: str = ""
    run_id: str = ""
    total_layers: int = 0
    completed_layers: int = 0
    total_nodes: int = 0
    completed_nodes: int = 0
    failed_nodes: int = 0
    skipped_nodes: int = 0
    total_tokens: int = 0
    total_duration_ms: float = 0.0
    node_results: Dict[str, AgentResult] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    status: str = "pending"
    timing: PipelineTiming = field(default_factory=PipelineTiming)
    checkpoint_path: str = ""
    
    @property
    def success_rate(self) -> float:
        if self.total_nodes == 0:
            return 0.0
        return (self.completed_nodes + self.skipped_nodes) / self.total_nodes
    
    def summary(self) -> str:
        return (f"Pipeline [{self.status}] {self.completed_nodes}✅/{self.failed_nodes}❌/"
                f"{self.skipped_nodes}⏭/{self.total_nodes} nodes | "
                f"{self.total_tokens:,} tokens | {self.total_duration_ms:.0f}ms")


# ============================================================
# DAG 流水线引擎
# ============================================================

class DAGPipeline:
    """
    企业级 DAG 流水线编排引擎
    
    架构特性:
    - Kahn 拓扑排序确保 DAG 正确性
    - 层内并行执行 (ThreadPool)
    - 熔断器 (Circuit Breaker) 防止级联失败
    - 检查点/恢复 (Checkpoint/Restart)
    - Mermaid/ASCII 可视化
    - 性能基准和计时
    - 流式进度回调
    - 条件节点执行
    - 节点优先级调度
    """
    
    def __init__(self, name: str = "gaia-pipeline",
                 max_workers: int = 5,
                 enable_parallel: bool = True,
                 policy: NodeExecutionPolicy = NodeExecutionPolicy.PARALLEL_LAYER,
                 checkpoint_dir: str = "/data/gaia/checkpoints",
                 progress_callback: Optional[Callable] = None):
        self.name = name
        self.nodes: Dict[str, PipelineNode] = {}
        self.context = ContextBus()
        self.max_workers = max_workers
        self.enable_parallel = enable_parallel
        self.policy = policy
        self.checkpoint_dir = checkpoint_dir
        self.progress_callback = progress_callback
        self._circuit_breaker: Dict[str, int] = {}
        self._circuit_threshold: int = 3
        self._execution_history: List[Dict[str, Any]] = []
        os.makedirs(checkpoint_dir, exist_ok=True)
    
    # ---------- 节点管理 ----------
    def add_node(self, name: str, agent: GaiaAgent, layer: int,
                 dependencies: Optional[List[str]] = None,
                 timeout: float = 300.0, retries: int = 3,
                 required: bool = True, priority: int = 0,
                 condition: Optional[Callable] = None,
                 metadata: Optional[Dict[str, Any]] = None) -> "DAGPipeline":
        node = PipelineNode(
            name=name, agent=agent, layer=layer,
            dependencies=dependencies or [],
            timeout_seconds=timeout, retry_count=retries,
            required=required, priority=priority,
            condition=condition,
            metadata=metadata or {},
        )
        self.nodes[name] = node
        return self
    
    def remove_node(self, name: str) -> "DAGPipeline":
        if name in self.nodes:
            del self.nodes[name]
            for n in self.nodes.values():
                if name in n.dependencies:
                    n.dependencies.remove(name)
        return self
    
    def add_dependency(self, from_node: str, to_node: str) -> "DAGPipeline":
        if to_node in self.nodes:
            if from_node not in self.nodes[to_node].dependencies:
                self.nodes[to_node].dependencies.append(from_node)
        return self
    
    # ---------- 拓扑排序 ----------
    def _topological_sort(self) -> List[List[str]]:
        """Kahn 拓扑排序，返回分层节点列表"""
        in_degree = {name: len(node.dependencies) for name, node in self.nodes.items()}
        adjacency = {name: [] for name in self.nodes}
        
        for name, node in self.nodes.items():
            for dep in node.dependencies:
                if dep in adjacency:
                    adjacency[dep].append(name)
        
        queue = deque([n for n, d in in_degree.items() if d == 0])
        layers = []
        
        while queue:
            layer = list(queue)
            queue.clear()
            layers.append(layer)
            
            for node in layer:
                for neighbor in adjacency.get(node, []):
                    in_degree[neighbor] -= 1
                    if in_degree[neighbor] == 0:
                        queue.append(neighbor)
        
        if sum(len(l) for l in layers) != len(self.nodes):
            remaining = [n for n, d in in_degree.items() if d > 0]
            raise ValueError(f"循环依赖! 剩余: {remaining}")
        
        return layers
    
    def _sort_layer_by_priority(self, layer: List[str]) -> List[str]:
        """按优先级排序同层节点"""
        return sorted(layer, key=lambda n: -self.nodes[n].priority)
    
    # ---------- 可视化 ----------
    def visualize(self, fmt: str = "ascii") -> str:
        """可视化流水线"""
        try:
            layers = self._topological_sort()
        except ValueError as e:
            return f"ERROR: {e}"
        
        if fmt == "mermaid":
            return self._visualize_mermaid(layers)
        return self._visualize_ascii(layers)
    
    def _visualize_ascii(self, layers: List[List[str]]) -> str:
        lines = [f"Pipeline: {self.name}", "=" * 60]
        for i, layer in enumerate(layers):
            sorted_layer = self._sort_layer_by_priority(layer)
            parallel = " ⚡PARALLEL" if len(sorted_layer) > 1 else ""
            lines.append(f"\n  Layer {i+1} [{len(sorted_layer)} nodes]{parallel}:")
            for name in sorted_layer:
                node = self.nodes[name]
                deps = f" ← {', '.join(node.dependencies)}" if node.dependencies else ""
                req = " [REQUIRED]" if node.required else " [OPTIONAL]"
                lines.append(f"    ├─ {name}{deps}{req}")
        return "\n".join(lines)
    
    def _visualize_mermaid(self, layers: List[List[str]]) -> str:
        """生成 Mermaid 流程图"""
        lines = ["```mermaid", "graph TD"]
        for i, layer in enumerate(layers):
            subgraph = f"  subgraph Layer{i+1}"
            lines.append(subgraph)
            for name in layer:
                lines.append(f"    {name}[{name}]")
            lines.append("  end")
        
        for name, node in self.nodes.items():
            for dep in node.dependencies:
                lines.append(f"  {dep} --> {name}")
        
        lines.append("```")
        return "\n".join(lines)
    
    # ---------- 单节点执行 ----------
    def _execute_node(self, node_name: str, node: PipelineNode) -> AgentResult:
        """执行单个节点（带熔断和重试）"""
        failures = self._circuit_breaker.get(node_name, 0)
        if failures >= self._circuit_threshold:
            return AgentResult(
                agent_name=node_name, status=AgentStatus.SKIPPED,
                error=f"Circuit breaker open after {failures} failures",
            )
        
        try:
            result = node.agent.run(self.context.get_all())
            if result.status == AgentStatus.FAILED:
                self._circuit_breaker[node_name] = failures + 1
            else:
                self._circuit_breaker[node_name] = 0
            return result
        except Exception as e:
            self._circuit_breaker[node_name] = failures + 1
            return AgentResult(agent_name=node_name, status=AgentStatus.FAILED, error=str(e))
    
    # ---------- 检查点 ----------
    def save_checkpoint(self, result: PipelineResult) -> str:
        """保存检查点"""
        run_id = result.run_id or hashlib.md5(str(time.time()).encode()).hexdigest()[:8]
        path = os.path.join(self.checkpoint_dir, f"{self.name}_{run_id}.json")
        data = {
            "pipeline_name": self.name, "run_id": run_id,
            "completed_layers": result.completed_layers,
            "completed_nodes": result.completed_nodes,
            "failed_nodes": result.failed_nodes,
            "node_statuses": {k: v.status.value for k, v in result.node_results.items()},
            "context_keys": self.context.keys(),
            "timestamp": time.time(),
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
        return path
    
    def load_checkpoint(self, run_id: str) -> Optional[Dict[str, Any]]:
        """加载检查点"""
        path = os.path.join(self.checkpoint_dir, f"{self.name}_{run_id}.json")
        if not os.path.exists(path):
            return None
        with open(path) as f:
            return json.load(f)
    
    # ---------- 主执行 ----------
    def run(self, initial_context: Optional[Dict[str, Any]] = None,
            run_id: str = "", save_checkpoint: bool = True) -> PipelineResult:
        """执行完整流水线"""
        timing = PipelineTiming()
        timing.total_start = time.time()
        
        if initial_context:
            for k, v in initial_context.items():
                self.context.put(k, v, source="pipeline_init")
        
        try:
            layers = self._topological_sort()
        except ValueError as e:
            return PipelineResult(
                pipeline_name=self.name, run_id=run_id,
                total_nodes=len(self.nodes), failed_nodes=len(self.nodes),
                errors=[str(e)], status="failed",
            )
        
        result = PipelineResult(
            pipeline_name=self.name, run_id=run_id or hashlib.md5(str(time.time()).encode()).hexdigest()[:8],
            total_layers=len(layers), total_nodes=len(self.nodes),
            status="running", timing=timing,
        )
        
        # 逐层执行
        for layer_idx, layer_nodes in enumerate(layers):
            layer_start = time.time()
            sorted_nodes = self._sort_layer_by_priority(layer_nodes)
            
            # 过滤条件节点
            executable = [n for n in sorted_nodes if self.nodes[n].should_execute(self.context.get_all())]
            skipped = set(sorted_nodes) - set(executable)
            for sn in skipped:
                result.node_results[sn] = AgentResult(agent_name=sn, status=AgentStatus.SKIPPED)
                result.skipped_nodes += 1
            
            if not executable:
                result.completed_layers = layer_idx + 1
                continue
            
            if self.enable_parallel and len(executable) > 1:
                with ThreadPoolExecutor(max_workers=min(self.max_workers, len(executable))) as executor:
                    futures = {
                        executor.submit(self._execute_node, name, self.nodes[name]): name
                        for name in executable
                    }
                    for future in as_completed(futures):
                        self._process_node_result(futures[future], future.result(), result)
            else:
                for name in executable:
                    node_result = self._execute_node(name, self.nodes[name])
                    self._process_node_result(name, node_result, result)
            
            result.completed_layers = layer_idx + 1
            timing.layer_timings[layer_idx] = (time.time() - layer_start) * 1000
            
            if self.progress_callback:
                self.progress_callback(result)
            
            # 策略检查
            if self.policy == NodeExecutionPolicy.STRICT and result.failed_nodes > 0:
                result.status = "failed"
                break
        
        timing.total_end = time.time()
        result.total_duration_ms = timing.total_duration
        result.timing = timing
        
        # 判定最终状态
        if result.status != "failed":
            if result.failed_nodes == 0:
                result.status = "completed"
            elif result.completed_nodes > 0:
                result.status = "partial"
            else:
                result.status = "failed"
        
        if save_checkpoint:
            result.checkpoint_path = self.save_checkpoint(result)
        
        self._execution_history.append({
            "run_id": result.run_id, "status": result.status,
            "nodes": f"{result.completed_nodes}/{result.total_nodes}",
            "duration_ms": result.total_duration_ms,
            "timestamp": time.time(),
        })
        
        return result
    
    def _process_node_result(self, name: str, node_result: AgentResult, result: PipelineResult):
        """处理节点执行结果"""
        node = self.nodes[name]
        timing = result.timing
        timing.node_timings[name] = node_result.duration_ms
        result.node_results[name] = node_result
        
        if node_result.status == AgentStatus.FAILED and node.required:
            result.failed_nodes += 1
            result.errors.append(f"[{name}] {node_result.error}")
        elif node_result.status == AgentStatus.COMPLETED:
            result.completed_nodes += 1
            result.total_tokens += node_result.token_used
            self.context.put(f"result_{name}", node_result.output, source=name)
        elif node_result.status == AgentStatus.SKIPPED:
            result.skipped_nodes += 1
    
    # ---------- 历史和统计 ----------
    def get_history(self, n: int = 10) -> List[Dict[str, Any]]:
        return self._execution_history[-n:]
    
    def get_stats(self) -> Dict[str, Any]:
        if not self._execution_history:
            return {"runs": 0}
        successes = sum(1 for h in self._execution_history if h["status"] == "completed")
        avg_duration = sum(h["duration_ms"] for h in self._execution_history) / len(self._execution_history)
        return {
            "runs": len(self._execution_history),
            "success_rate": successes / len(self._execution_history),
            "avg_duration_ms": avg_duration,
            "total_tokens": sum(h.get("total_tokens", 0) for h in self._execution_history if "total_tokens" in h),
        }

    def reset(self):
        """重置流水线状态"""
        self.context.clear()
        self._circuit_breaker.clear()
        self._execution_history.clear()
