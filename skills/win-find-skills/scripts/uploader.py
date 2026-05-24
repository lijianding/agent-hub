# -*- coding: utf-8 -*-
# scripts/uploader.py
from pathlib import Path
from typing import List, Dict
import re
import subprocess
from skill_validator import SkillValidator


class Uploader:
    """技能上传器"""

    def __init__(self, config: dict):
        self.config = config
        self.cache_dir = Path(config.get("repository", {}).get("cache_dir", "~/.cache/WinAi-Skills")).expanduser()
        self.skills_cache_dir = self.cache_dir / "skills"

    def scan_local_skills(self, source_dir: Path, limit: int = 5) -> List[Dict]:
        """扫描本地技能目录，返回可上传技能列表（过滤云端已存在）

        Args:
            source_dir: 本地技能目录
            limit: 最多返回的技能数量，默认5个

        Returns:
            按修改时间倒序排列的技能列表
        """
        skills = []

        if not source_dir.exists():
            return skills

        for item in source_dir.iterdir():
            if not item.is_dir():
                continue

            skill_md = item / "SKILL.md"
            if not skill_md.exists():
                continue

            # 解析 SKILL.md 获取基本信息
            try:
                content = skill_md.read_text(encoding="utf-8")
                name = self._extract_name(content)
                if name:
                    # 跳过云端已存在的技能
                    if self.check_remote_exists(name):
                        continue
                    # 获取目录修改时间
                    mtime = item.stat().st_mtime
                    skills.append({
                        "name": name,
                        "path": item,
                        "mtime": mtime,
                        "valid": False  # 稍后校验
                    })
            except Exception:
                continue

        # 按修改时间倒序排序（最新的在前）
        skills.sort(key=lambda x: x["mtime"], reverse=True)

        # 限制返回数量
        return skills[:limit]

    def _extract_name(self, content: str) -> str:
        """从 SKILL.md 提取 name"""
        match = re.search(r'^name:\s*(.+)$', content, re.MULTILINE)
        if match:
            return match.group(1).strip()
        return None

    def validate_skill(self, skill_path: Path):
        """校验技能"""
        return SkillValidator.validate(skill_path)

    def check_remote_exists(self, skill_name: str) -> bool:
        """检查云端是否存在同名技能"""
        skill_path = self.skills_cache_dir / skill_name / "SKILL.md"
        return skill_path.exists()

    def create_feature_branch(self, repo_dir: str, skill_name: str) -> bool:
        """新建 feature/{skill_name} 分支"""
        branch_name = f"feature/{skill_name}"

        try:
            result = subprocess.run(
                ["git", "checkout", "-b", branch_name],
                cwd=repo_dir,
                capture_output=True,
                timeout=30
            )
            return result.returncode == 0
        except Exception:
            return False

    def check_current_branch(self, repo_dir: str) -> str:
        """检查当前分支"""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--abbrev-ref", "HEAD"],
                cwd=repo_dir,
                capture_output=True,
                text=True,
                timeout=10,
                check=True
            )
            return result.stdout.strip()
        except Exception:
            return None

    def is_safe_branch(self, branch: str) -> bool:
        """检查是否为安全分支（非 master/main）"""
        if not branch:
            return False
        return branch.lower() not in ["master", "main"]

    def push_to_remote(self, repo_dir: str, skill_name: str) -> bool:
        """推送技能到远程仓库"""
        branch_name = f"feature/{skill_name}"

        try:
            result = subprocess.run(
                ["git", "push", "-u", "origin", branch_name],
                cwd=repo_dir,
                capture_output=True,
                timeout=60
            )
            return result.returncode == 0
        except Exception:
            return False

