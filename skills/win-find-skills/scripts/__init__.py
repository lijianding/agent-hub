# -*- coding: utf-8 -*-
"""WinAi Skills 安装工具"""

import sys
from pathlib import Path

# 添加 scripts 目录到路径，支持模块间导入
if str(Path(__file__).parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).parent))

__version__ = "1.0.0"

