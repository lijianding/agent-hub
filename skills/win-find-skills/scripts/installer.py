# -*- coding: utf-8 -*-
"""安装器"""

import os
import platform
import shutil
from pathlib import Path
from typing import List, Dict, Optional


class Installer:
    """安装器"""

    def __init__(self, config: Dict, skip_existing: bool = False, force: bool = False):
        """
        初始化安装器

        Args:
            config: 配置字典
            skip_existing: 是否跳过已存在的技能
            force: 是否强制覆盖已存在的技能
        """
        self.config = config
        self.skip_existing = skip_existing
        self.force = force
        self.targets = self._detect_targets()

    def _detect_targets(self) -> List[Dict]:
        """
        检测可用的目标目录（项目级安装）

        Returns:
            目标目录列表
        """
        targets = []
        targets_config = self.config.get("targets", {})

        # 项目级目录（当前工作目录下的 .claude/skills/）
        project_config = targets_config.get("project", {})
        project_path = Path(project_config.get("path", "./.claude/skills/"))

        # 如果是相对路径，基于当前工作目录
        if not project_path.is_absolute():
            project_path = Path.cwd() / project_path

        targets.append({
            "name": "project",
            "path": project_path,
            "mode": "copy"
        })

        return targets

    def install(self, skill_name: str, source_dir: Path) -> Dict[str, bool]:
        """
        安装技能到项目目录

        Args:
            skill_name: 技能名称
            source_dir: 源目录（缓存中的技能目录）

        Returns:
            各目标目录的安装结果 {target_name: success}
        """
        results = {}

        for target in self.targets:
            target_path = target["path"] / skill_name
            results[target["name"]] = self._copy_to_project(
                skill_name, source_dir, target_path
            )

        return results

    def _copy_to_project(self, skill_name: str, source: Path, target: Path) -> bool:
        """
        复制到项目目录 ./.claude/skills/

        Args:
            skill_name: 技能名称
            source: 源目录
            target: 目标目录

        Returns:
            是否成功
        """
        # 创建目标目录的父目录
        target.parent.mkdir(parents=True, exist_ok=True)

        # 检查目标是否已存在
        if target.exists():
            return self._handle_existing_target(skill_name, source, target, "copy")

        # 复制目录
        try:
            shutil.copytree(source, target)
            print(f"[OK] 已复制到 {target}")
            return True
        except Exception as e:
            print(f"[X] 复制失败: {e}")
            return False

    def _handle_existing_target(self, skill_name: str, source: Path, target: Path, mode: str) -> bool:
        """
        处理已存在的目标

        Args:
            skill_name: 技能名称
            source: 源目录
            target: 目标目录
            mode: 安装模式 (只支持 copy)

        Returns:
            是否成功
        """

        # 跳过已存在的技能
        if self.skip_existing:
            print(f"⊙ 跳过已存在: {target}")
            return True

        # 强制覆盖
        if self.force:
            if target.is_dir():
                shutil.rmtree(target)
            elif target.is_symlink():
                target.unlink()

            shutil.copytree(source, target)
            print(f"[OK] 已覆盖 {target}")
            return True

        # 已存在且不强制覆盖，跳过
        print(f"[!]  {target} 已存在，跳过（使用 --force 强制覆盖）")
        return False

    def get_install_plan(self, skill_names: List[str]) -> List[Dict]:
        """
        获取安装计划

        Args:
            skill_names: 技能名称列表

        Returns:
            安装计划列表
        """
        plan = []

        for skill_name in skill_names:
            item = {
                "skill": skill_name,
                "targets": []
            }

            for target in self.targets:
                target_path = target["path"] / skill_name
                item["targets"].append({
                    "name": target["name"],
                    "path": target["path"],
                    "mode": target["mode"],
                    "exists": target_path.exists()
                })

            plan.append(item)

        return plan

