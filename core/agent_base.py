"""
Gaia — Agent 基类
所有 10 个专业化 Agent 的抽象基类
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from enum import Enum
import time


class AgentStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class AgentResult:
    """Agent 执行结果"""
    agent_name: str
    status: AgentStatus = AgentStatus.IDLE
    output: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    token_used: int = 0
    duration_ms: float = 0.0
    retries: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


class GaiaAgent(ABC):
    """
    Gaia Agent 基类
    
    所有 Gaia Agent 必须继承此类，实现 execute() 方法。
    框架自动处理重试、超时、日志和上下文传递。
    """
    
    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        self.name = name
        self.config = config or {}
        self.max_retries = self.config.get("max_retries", 3)
        self.timeout_seconds = self.config.get("timeout_seconds", 300)
        self.context: Dict[str, Any] = {}
    
    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> AgentResult:
        """
        执行 Agent 核心逻辑
        
        Args:
            context: 从 ContextBus 传入的共享上下文
            
        Returns:
            AgentResult: 执行结果
        """
        pass
    
    def run(self, context: Dict[str, Any]) -> AgentResult:
        """
        运行 Agent，带重试和错误处理
        """
        self.context = context
        start_time = time.time()
        
        for attempt in range(self.max_retries + 1):
            try:
                result = self.execute(context)
                result.duration_ms = (time.time() - start_time) * 1000
                result.retries = attempt
                result.agent_name = self.name
                if result.status != AgentStatus.FAILED:
                    result.status = AgentStatus.COMPLETED
                return result
            except Exception as e:
                if attempt == self.max_retries:
                    return AgentResult(
                        agent_name=self.name,
                        status=AgentStatus.FAILED,
                        error=f"Failed after {attempt+1} attempts: {str(e)}",
                        duration_ms=(time.time() - start_time) * 1000,
                        retries=attempt,
                    )
                time.sleep(min(2 ** attempt, 30))  # 指数退避
    
    def validate_context(self, required_keys: List[str]) -> Optional[str]:
        """验证上下文是否包含必需的键"""
        missing = [k for k in required_keys if k not in self.context]
        if missing:
            return f"Missing required context keys: {missing}"
        return None
    
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}({self.name})>"
