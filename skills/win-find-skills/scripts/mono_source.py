# -*- coding: utf-8 -*-
"""WinAi 单仓(monorepo) 技能源：包装原 CacheManager，提供与 WinCodeSource 一致的统一接口。"""

from pathlib import Path
from typing import Dict, List, Optional

from cache_manager import CacheManager


class MonoSource:
    """单仓聚合技能源（skills/ 目录下放置所有 skill）。"""

    def __init__(self, name: str, repo_url: str, cache_dir: str, branch: str = "master"):
        self.name = name
        self.repo_url = repo_url
        self.branch = branch
        self.cache_dir = Path(cache_dir).expanduser()
        self._cm = CacheManager(repo_url=repo_url, cache_dir=str(cache_dir), branch=branch)
        self._skills: Optional[List[Dict]] = None

    def ensure_cache(self) -> bool:
        return self._cm.ensure_cache()

    def force_clone(self) -> bool:
        return self._cm.force_clone()

    def update(self) -> bool:
        return self._cm.ensure_cache()

    def list_skills(self) -> List[Dict]:
        if self._skills is None:
            self._skills = self._cm.list_skills()
            for s in self._skills:
                s["source"] = self.name
                s["repo_url"] = self.repo_url
                s["branch"] = self.branch
        return self._skills

    def has_skill(self, name: str) -> bool:
        return any(s["name"] == name for s in self.list_skills())

    def get_skill_path(self, name: str) -> Optional[Path]:
        return self._cm.get_skill_path(name)

    def is_cached(self) -> bool:
        return self._cm.is_cached()

    def config(self) -> Dict:
        return {
            "url": self.repo_url,
            "branch": self.branch,
            "cache_dir": str(self.cache_dir),
        }
