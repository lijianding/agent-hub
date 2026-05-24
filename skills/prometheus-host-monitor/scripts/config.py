#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一配置模块

所有报告统一存储到项目根目录下的 .claude/reports/prometheus-host-monitor/ 目录

目录结构:
.claude/reports/prometheus-host-monitor/
├── data/                           # 扫描数据 (JSON)
├── host_report_*.md                # 主机报告
├── services_report_*.md            # 微服务报告
├── middleware_report_*.md          # 中间件报告
├── database_report_*.md            # 数据库报告
├── comprehensive_report_*.md       # 综合报告
└── merged_report_*.md              # 融合报告
"""

from pathlib import Path
import os

# 技能名称
SKILL_NAME = "prometheus-host-monitor"


def get_project_root() -> Path:
    """获取项目根目录（通过查找 .git 目录）

    优先使用家目录下的 .claude 目录，确保在沙盒环境中也能正确找到路径。

    Returns:
        项目根目录路径
    """
    # 方法0: 优先使用家目录下的 .claude 目录（最可靠）
    home_claude_dir = Path.home() / ".claude"
    if home_claude_dir.exists():
        return Path.home()

    # 方法1: 从脚本文件位置开始向上查找（更可靠）
    script_dir = Path(__file__).resolve().parent  # scripts 目录
    skill_dir = script_dir.parent  # prometheus-host-monitor 目录
    claude_skills_dir = skill_dir.parent  # skills 目录

    # 从 skills 目录向上查找 .git
    current = claude_skills_dir
    for _ in range(10):
        if (current / ".git").exists():
            return current
        parent = current.parent
        if parent == current:
            break
        current = parent

    # 方法2: 从当前工作目录开始向上查找（备选）
    current = Path.cwd()
    for _ in range(10):
        if (current / ".git").exists():
            return current
        parent = current.parent
        if parent == current:
            break
        current = parent

    # 方法3: 使用环境变量（如果设置了）
    if "PROJECT_ROOT" in os.environ:
        env_root = Path(os.environ["PROJECT_ROOT"])
        if env_root.exists():
            return env_root

    # 最后回退：从脚本位置推断（假设标准目录结构）
    # scripts/ -> prometheus-host-monitor/ -> skills/ -> .claude/ -> 项目根目录
    inferred_root = claude_skills_dir.parent.parent  # .claude 的父目录
    if (inferred_root / ".git").exists():
        return inferred_root

    # 如果都找不到，返回家目录
    return Path.home()


# 统一报告根目录: .claude/reports/prometheus-host-monitor/
def get_reports_base_dir() -> Path:
    """获取报告基础目录"""
    project_root = get_project_root()
    reports_dir = project_root / ".claude" / "reports" / SKILL_NAME
    reports_dir.mkdir(parents=True, exist_ok=True)
    return reports_dir

# 缓存目录，避免重复计算
_reports_base_dir = None

def get_reports_dir() -> Path:
    """获取报告目录（带缓存）"""
    global _reports_base_dir
    if _reports_base_dir is None:
        _reports_base_dir = get_reports_base_dir()
    return _reports_base_dir

def get_data_dir() -> Path:
    """获取数据存储目录"""
    data_dir = get_reports_dir() / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir

def print_paths():
    """打印所有路径配置"""
    print("=" * 60)
    print("路径配置")
    print("=" * 60)
    print(f"报告目录: {get_reports_dir()}")
    print(f"数据目录: {get_data_dir()}")
    print("=" * 60)


if __name__ == "__main__":
    print_paths()
