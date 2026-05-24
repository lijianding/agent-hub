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
        检测可用的目标目录

        Returns:
            目标目录列表
        """
        targets = []
        targets_config = self.config.get("targets", {})

        # claude 总是包含（主目标，复制模式）
        claude_path = Path(targets_config["claude"]["path"]).expanduser()
        targets.append({
            "name": "claude",
            "path": claude_path,
            "mode": "copy"
        })

        # cursor 存在时才包含（链接模式）
        cursor_config = targets_config.get("cursor", {})
        if cursor_config.get("auto_detect", True):
            cursor_path = Path(cursor_config["path"]).expanduser()
            if cursor_path.exists():
                targets.append({
                    "name": "cursor",
                    "path": cursor_path,
                    "mode": "link"
                })

        # codex 存在时才包含（链接模式）
        codex_config = targets_config.get("codex", {})
        if codex_config.get("auto_detect", True):
            codex_path = Path(codex_config["path"]).expanduser()
            if codex_path.exists():
                targets.append({
                    "name": "codex",
                    "path": codex_path,
                    "mode": "link"
                })

        return targets

    def install(self, skill_name: str, source_dir: Path) -> Dict[str, bool]:
        """
        安装技能到所有目标目录

        Args:
            skill_name: 技能名称
            source_dir: 源目录（缓存中的技能目录）

        Returns:
            各目标目录的安装结果 {target_name: success}
        """
        results = {}

        for target in self.targets:
            target_path = target["path"] / skill_name

            if target["mode"] == "copy":
                results[target["name"]] = self._copy_to_claude(
                    skill_name, source_dir, target_path
                )
            elif target["mode"] == "link":
                results[target["name"]] = self._link_to_other(
                    skill_name, target_path
                )

        return results

    def _copy_to_claude(self, skill_name: str, source: Path, target: Path) -> bool:
        """
        复制到 ~/.claude/skills/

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

    def _link_to_other(self, skill_name: str, target: Path) -> bool:
        """
        链接到 ~/.cursor/skills/ 或 ~/.codex/skills/

        Args:
            skill_name: 技能名称
            target: 目标路径

        Returns:
            是否成功
        """
        # 源是 ~/.claude/skills/<skill_name>
        source = Path("~/.claude/skills").expanduser() / skill_name

        if not source.exists():
            print(f"[!]  源技能不存在: {source}")
            return False

        # 创建目标目录的父目录
        target.parent.mkdir(parents=True, exist_ok=True)

        # 删除已存在的链接/目录
        if target.exists():
            if target.is_symlink():
                target.unlink()
                print(f"  已删除旧链接")
            else:
                print(f"[!]  {target} 是目录而非链接，跳过")
                return False

        # 创建符号链接
        if self._create_symlink(source, target):
            print(f"[OK] 已链接 {target} → {source}")
            return True
        else:
            # 符号链接失败，尝试复制
            return self._fallback_copy(source, target)

    def _create_symlink(self, source: Path, target: Path) -> bool:
        """
        创建符号链接，跨平台兼容

        Args:
            source: 源路径
            target: 目标路径

        Returns:
            是否成功
        """
        if platform.system() == "Windows":
            return self._create_symlink_windows(source, target)
        else:
            return self._create_symlink_unix(source, target)

    def _create_symlink_windows(self, source: Path, target: Path) -> bool:
        """Windows 符号链接"""
        try:
            target.symlink_to(source)
            return True
        except OSError as e:
            if hasattr(e, "winerror") and e.winerror == 1314:
                # 权限错误
                print(f"[!]  需要管理员权限或开发者模式创建符号链接")
                return False
            raise

    def _create_symlink_unix(self, source: Path, target: Path) -> bool:
        """Unix 符号链接"""
        try:
            target.symlink_to(source)
            return True
        except OSError as e:
            print(f"[!]  创建符号链接失败: {e}")
            return False

    def _fallback_copy(self, source: Path, target: Path) -> bool:
        """符号链接失败时的复制 fallback"""
        try:
            shutil.copytree(source, target)
            print(f"[OK] 已复制到 {target} (符号链接失败)")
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
            mode: 安装模式 (copy/link)

        Returns:
            是否成功
        """
        overwrite_policy = self.config.get("install", {}).get("overwrite", {})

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

            if mode == "link":
                return self._link_to_other(skill_name, target)
            else:
                shutil.copytree(source, target)
                print(f"[OK] 已覆盖 {target}")
                return True

        if mode == "link" or overwrite_policy.get("symlink") == "auto":
            # 符号链接直接更新
            if target.is_symlink():
                target.unlink()
                if mode == "link":
                    return self._link_to_other(skill_name, target)
                else:
                    shutil.copytree(source, target)
                    print(f"[OK] 已覆盖 {target}")
                    return True

        # 副本需要确认
        print(f"[!]  {target} 已存在")
        print(f"   请选择: s=跳过, o=覆盖")
        # 这里简化处理，实际应该有交互确认
        # 暂时跳过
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

