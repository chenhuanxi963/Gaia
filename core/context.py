"""
Gaia — ContextBus
跨 Agent 共享上下文的统一通信总线

支持：
- 键值对上下文传递
- 上下文版本控制
- 读写锁 (线程安全)
- 历史快照
"""

from typing import Dict, Any, Optional, List
from collections import defaultdict
import threading
import time
import copy


class ContextBus:
    """
    上下文总线
    
    所有 Agent 通过 ContextBus 共享数据。
    上游 Agent 的输出 → ContextBus → 下游 Agent 的输入。
    """
    
    def __init__(self):
        self._data: Dict[str, Any] = {}
        self._history: List[Dict[str, Any]] = []
        self._metadata: Dict[str, Dict[str, Any]] = defaultdict(dict)
        self._lock = threading.RLock()
        self._version: int = 0
    
    def put(self, key: str, value: Any, source: str = "unknown",
            metadata: Optional[Dict[str, Any]] = None) -> None:
        """写入数据"""
        with self._lock:
            self._data[key] = value
            self._version += 1
            self._metadata[key] = {
                "source": source,
                "version": self._version,
                "timestamp": time.time(),
                **(metadata or {}),
            }
    
    def get(self, key: str, default: Any = None) -> Any:
        """读取数据"""
        with self._lock:
            return self._data.get(key, default)
    
    def get_all(self) -> Dict[str, Any]:
        """获取所有数据 (浅拷贝)"""
        with self._lock:
            return dict(self._data)
    
    def snapshot(self) -> Dict[str, Any]:
        """创建上下文快照 (深拷贝)"""
        with self._lock:
            snapshot = copy.deepcopy(self._data)
            self._history.append(snapshot)
            if len(self._history) > 100:
                self._history = self._history[-100:]
            return snapshot
    
    def get_history(self, n: int = 10) -> List[Dict[str, Any]]:
        """获取最近 N 个快照"""
        with self._lock:
            return self._history[-n:]
    
    def get_metadata(self, key: str) -> Dict[str, Any]:
        """获取某个键的元数据"""
        with self._lock:
            return dict(self._metadata.get(key, {}))
    
    @property
    def version(self) -> int:
        return self._version
    
    def clear(self) -> None:
        """清空上下文"""
        with self._lock:
            self._data.clear()
            self._metadata.clear()
            self._version = 0
    
    def keys(self) -> List[str]:
        with self._lock:
            return list(self._data.keys())
    
    def __contains__(self, key: str) -> bool:
        return key in self._data
    
    def __repr__(self) -> str:
        with self._lock:
            keys = list(self._data.keys())
        return f"<ContextBus v{self._version} keys={keys}>"
