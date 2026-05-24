# -*- coding: utf-8 -*-
"""缓存仓库管理"""

import os
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional, Dict

from skill_parser import SkillParser


class CacheManager:
    """缓存仓库管理"""

    def __init__(self, repo_url: str, cache_dir: str, branch: str = "master"):
        """
        初始化缓存管理器

        Args:
            repo_url: TFS 仓库 URL
            cache_dir: 缓存目录路径
            branch: 仓库分支
        """
        self.repo_url = repo_url
        self.cache_dir = Path(cache_dir).expanduser()
        self.branch = branch
        self.skills_dir = self.cache_dir / "skills"

    def ensure_cache(self) -> bool:
        """
        确保缓存存在且最新

        Returns:
            是否成功
        """
        if not self.skills_dir.exists():
            return self._clone()
        return self._update()

    def _clone(self) -> bool:
        """
        克隆仓库到缓存目录

        Returns:
            是否成功
        """
        print(f"正在克隆仓库到 {self.cache_dir}...")

        # 删除可能存在的旧缓存
        if self.cache_dir.exists():
            shutil.rmtree(self.cache_dir)

        # 创建父目录
        self.cache_dir.parent.mkdir(parents=True, exist_ok=True)

        # 执行克隆
        try:
            result = subprocess.run(
                [
                    "git", "clone",
                    "--branch", self.branch,
                    "--depth", "1",
                    self.repo_url,
                    str(self.cache_dir)
                ],
                capture_output=True,
                text=True,
                check=True
            )
            print("[OK] 克隆成功")
            return True
        except subprocess.CalledProcessError as e:
            print(f"[X] 克隆失败: {e.stderr}")
            return False

    def _update(self) -> bool:
        """
        更新缓存仓库

        Returns:
            是否成功
        """
        print(f"正在更新缓存 {self.cache_dir}...")

        # 检查是否是 git 仓库
        if not self._is_git_repo():
            print(f"[!]  {self.cache_dir} 不是 git 仓库")
            return self._handle_corrupted_cache()

        # 检查 remote URL
        current_url = self._get_git_remote()
        if current_url and current_url != self.repo_url:
            print(f"[!]  缓存仓库 URL 不匹配")
            print(f"   当前: {current_url}")
            print(f"   期望: {self.repo_url}")
            return False

        # 检查本地修改
        if self._has_local_changes():
            print("[!]  缓存仓库有本地修改")
            print("   使用 --force-clone 重新克隆，或手动处理")
            return False

        # 执行 pull
        try:
            subprocess.run(
                ["git", "pull", "origin", self.branch],
                cwd=self.cache_dir,
                capture_output=True,
                text=True,
                check=True
            )
            print("[OK] 更新成功")
            return True
        except subprocess.CalledProcessError as e:
            print(f"[X] 更新失败: {e.stderr}")
            return False

    def force_clone(self) -> bool:
        """
        强制重新克隆

        Returns:
            是否成功
        """
        if self.cache_dir.exists():
            print(f"正在删除旧缓存 {self.cache_dir}...")
            shutil.rmtree(self.cache_dir)
        return self._clone()

    def _is_git_repo(self) -> bool:
        """检查是否是 git 仓库"""
        git_dir = self.cache_dir / ".git"
        return git_dir.exists()

    def _get_git_remote(self) -> Optional[str]:
        """获取 git remote URL"""
        try:
            result = subprocess.run(
                ["git", "remote", "get-url", "origin"],
                cwd=self.cache_dir,
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError:
            return None

    def _has_local_changes(self) -> bool:
        """检查是否有本地修改（忽略 upload_config.yaml）"""
        try:
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=self.cache_dir,
                capture_output=True,
                text=True,
                check=True
            )
            # 过滤掉 upload_config.yaml 文件的修改
            lines = [line for line in result.stdout.strip().split('\n')
                     if line and 'upload_config.yaml' not in line]
            return bool(lines)
        except subprocess.CalledProcessError:
            return False

    def _handle_corrupted_cache(self) -> bool:
        """处理损坏的缓存"""
        print(f"[!]  缓存目录损坏或不是 git 仓库")
        print("   请手动删除后重试，或使用 --force-clone")
        return False

    def get_skill_path(self, skill_name: str) -> Optional[Path]:
        """
        获取技能在缓存中的路径

        Args:
            skill_name: 技能名称

        Returns:
            技能路径，不存在返回 None
        """
        skill_path = self.skills_dir / skill_name
        return skill_path if skill_path.exists() else None

    def list_skills(self) -> List[Dict]:
        """
        列出所有技能

        Returns:
            技能信息列表
        """
        if not self.skills_dir.exists():
            return []
        return SkillParser.parse_all(self.skills_dir)

    def is_cached(self) -> bool:
        """检查缓存是否存在"""
        return self.skills_dir.exists()

