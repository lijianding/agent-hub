"""统一的数据模型定义"""

from dataclasses import dataclass
from typing import List, Dict, Any
from datetime import datetime

@dataclass
class Finding:
    """单个诊断发现"""
    category: str            # "cpu" | "memory" | "disk" ...
    severity: str            # "critical" | "warning" | "normal"
    message: str
    value: float
    threshold: float
    recommendation: str

@dataclass
class MetricPoint:
    """统一的数据点"""
    name: str
    labels: Dict[str, str]
    value: float
    timestamp: datetime = None

@dataclass
class MetricSeries:
    """统一的时间序列"""
    name: str
    labels: Dict[str, str]
    points: List[MetricPoint]

@dataclass
class ScanResult:
    """统一的扫描结果模型"""
    target: str              # 目标名称（主机/服务名）
    target_type: str         # "host" | "service" | "middleware"
    status: str              # "critical" | "warning" | "normal" | "offline"
    metrics: Dict[str, Any]  # 原始指标
    findings: List[Finding]  # 诊断发现
    timestamp: datetime
