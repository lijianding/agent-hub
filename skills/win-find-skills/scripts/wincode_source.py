# -*- coding: utf-8 -*-
"""WinCode 技能源：TFS 项目(WinCode/Skill)下每个 skill 一个独立 git 仓库。

与 WinAi-Skills 的「单仓聚合」不同，WinCode/Skill 项目下有 1700+ 个独立仓库，
每个仓库即一个 skill。本模块：
  1. 通过 TFS REST API 枚举项目下所有仓库（缓存到 repos.json）
  2. 按需抓取每个仓库根的 SKILL.md 建立描述索引（缓存到 descriptions.json，并发）
  3. 安装时再按需克隆单个仓库到本地缓存
认证复用 ~/.netrc（通过 curl --netrc 调用，避免 Python 侧处理 NTLM/Basic）。
"""

import json
import re
import shutil
import subprocess
import concurrent.futures
from pathlib import Path
from typing import Dict, List, Optional

_TFS_BASE = "http://tfs2018-web.winning.com.cn:8080/tfs"


class WinCodeSource:
    def __init__(self, name: str, collection: str, project: str,
                 api_version: str, cache_dir: str, branch: str = "master"):
        self.name = name
        self.collection = collection
        self.project = project
        self.api_version = api_version
        self.branch = branch
        self.cache_dir = Path(cache_dir).expanduser()
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._repos: Optional[List[Dict]] = None

    # ---------- 底层 HTTP（curl --netrc，复用现有凭据）----------
    @staticmethod
    def _http_get(url: str, timeout: int = 30) -> Optional[str]:
        try:
            r = subprocess.run(
                ["curl", "-sS", "--netrc", "-m", str(timeout), url],
                capture_output=True, check=True
            )
            # 部分仓库的 SKILL.md 可能含非 UTF-8 字节，容错解码避免整体中断
            return r.stdout.decode("utf-8", errors="replace")
        except subprocess.CalledProcessError:
            return None
        except UnicodeDecodeError:
            return None

    # ---------- 枚举仓库 ----------
    def enumerate_repos(self, force: bool = False) -> List[Dict]:
        cache = self.cache_dir / "repos.json"
        if self._repos is not None:
            return self._repos
        if cache.exists() and not force:
            try:
                self._repos = json.loads(cache.read_text(encoding="utf-8"))
                return self._repos
            except Exception:
                pass
        url = (f"{_TFS_BASE}/{self.collection}/_apis/git/repositories"
               f"?api-version={self.api_version}")
        txt = self._http_get(url)
        if not txt:
            return []
        try:
            data = json.loads(txt)
        except Exception:
            return []
        repos: List[Dict] = []
        for v in data.get("value", []):
            if v.get("project", {}).get("name") != self.project:
                continue
            nm = v.get("name")
            if not nm:
                continue
            repos.append({
                "name": nm,
                "repo_url": f"{_TFS_BASE}/{self.collection}/{self.project}/_git/{nm}",
                "branch": self.branch,
            })
        cache.write_text(json.dumps(repos, ensure_ascii=False, indent=2),
                         encoding="utf-8")
        self._repos = repos
        return repos

    def repo_names(self) -> set:
        return {r["name"] for r in self.enumerate_repos()}

    # ---------- 描述索引（SKILL.md）----------
    def build_descriptions(self, force: bool = False,
                           workers: int = 20) -> Dict[str, Dict]:
        cache = self.cache_dir / "descriptions.json"
        if cache.exists() and not force:
            try:
                return json.loads(cache.read_text(encoding="utf-8"))
            except Exception:
                pass
        repos = self.enumerate_repos()
        result: Dict[str, Dict] = {}

        def fetch(rep: Dict):
            nm = rep["name"]
            try:
                url = (f"{_TFS_BASE}/{self.collection}/{self.project}"
                       f"/_apis/git/repositories/{nm}/items"
                       f"?path=/SKILL.md&api-version={self.api_version}")
                txt = self._http_get(url, timeout=20)
                if not txt or not txt.lstrip().startswith("---"):
                    return nm, None
                return nm, self._parse_frontmatter(txt)
            except Exception:
                return nm, None

        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            for nm, meta in ex.map(fetch, repos):
                if meta:
                    result[nm] = meta
        cache.write_text(json.dumps(result, ensure_ascii=False, indent=2),
                         encoding="utf-8")
        return result

    @staticmethod
    def _parse_frontmatter(content: str) -> Optional[Dict]:
        m = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
        if not m:
            return None
        fm: Dict[str, str] = {}
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                fm[k.strip()] = v.strip().strip('"').strip("'")
        tags_raw = fm.get("tags", "")
        tags = [t.strip() for t in tags_raw.split(",") if t.strip()]
        return {
            "name": fm.get("name", ""),
            "description": fm.get("description", ""),
            "tags": tags,
        }

    # ---------- 统一技能源接口 ----------
    def list_skills(self) -> List[Dict]:
        descs = (self.build_descriptions()
                 if (self.cache_dir / "descriptions.json").exists() else {})
        skills: List[Dict] = []
        for rep in self.enumerate_repos():
            nm = rep["name"]
            meta = descs.get(nm)
            skills.append({
                "name": nm,
                "description": meta.get("description", "") if meta else "",
                "tags": meta.get("tags", []) if meta else [],
                "source": self.name,
                "repo_url": rep["repo_url"],
                "branch": rep["branch"],
            })
        return skills

    def has_skill(self, name: str) -> bool:
        return name in self.repo_names()

    def get_skill_path(self, name: str) -> Optional[Path]:
        if not self.has_skill(name):
            return None
        target = self.cache_dir / name
        if not target.exists():
            rep = next((r for r in self.enumerate_repos() if r["name"] == name), None)
            if not rep:
                return None
            try:
                subprocess.run(
                    ["git", "clone", "--branch", self.branch, "--depth", "1",
                     rep["repo_url"], str(target)],
                    capture_output=True, text=True, check=True
                )
            except subprocess.CalledProcessError:
                return None
        return target

    def ensure_cache(self) -> bool:
        return bool(self.enumerate_repos())

    def update_index(self) -> bool:
        self.enumerate_repos(force=True)
        self.build_descriptions(force=True)
        return True

    def force_clone(self) -> bool:
        # 重新枚举 + 重建描述索引
        return self.update_index()

    def is_cached(self) -> bool:
        return (self.cache_dir / "repos.json").exists()

    def config(self) -> Dict:
        return {
            "url": f"{_TFS_BASE}/{self.collection}/{self.project}/_git",
            "branch": self.branch,
            "cache_dir": str(self.cache_dir),
        }
