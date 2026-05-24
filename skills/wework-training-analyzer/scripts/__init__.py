"""
企业微信培训视频分析与笔记生成工具
"""

from .main import WeworkTrainingAnalyzer, main
from .config import WeworkConfig, VideoInfo, TrainingNote, default_config
from .extractors.link_parser import LinkParser, parse_wework_link

__version__ = "1.0.0"
__all__ = [
    "WeworkTrainingAnalyzer",
    "WeworkConfig",
    "VideoInfo",
    "TrainingNote",
    "LinkParser",
    "parse_wework_link",
    "default_config",
    "main",
]