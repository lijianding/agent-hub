#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""将本地 Skill 目录同步到 TFS Git 仓库。"""

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional

import requests

TFS_BASE_URL = "http://tfs2018-web.winning.com.cn:8080/tfs/WinCode"
SKILL_PROJECT_NAME = "Skill"
SKILL_PROJECT_ID = "a764974e-20f2-4a5a-b483-6ef9c2d8ba30"
DEFAULT_BRANCH = "master"


def fail(message: str, code: int = 1) -> int:
    print(f"错误：{message}", file=sys.stderr)
    return code


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_skill_name(skill_md: Path) -> str:
    text = load_text(skill_md)
    match = re.search(r"(?ms)^---\s*\n(.*?)\n---", text)
    if not match:
        raise ValueError(f"未找到 frontmatter: {skill_md}")
    frontmatter = match.group(1)
    name_match = re.search(r'(?m)^name:\s*["\']?(.+?)["\']?\s*$', frontmatter)
    if not name_match:
        raise ValueError(f"未找到 name 字段: {skill_md}")
    name = name_match.group(1).strip()
    if not name:
        raise ValueError(f"name 字段为空: {skill_md}")
    return name


def resolve_source(source: Path) -> tuple[Path, Path]:
    source = source.expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(f"路径不存在: {source}")

    if source.is_file():
        if source.name.lower() != "skill.md":
            raise ValueError("如果传文件路径，目前只支持直接传 SKILL.md")
        skill_dir = source.parent
        skill_md = source
    else:
        skill_dir = source
        skill_md = skill_dir / "SKILL.md"

    if not skill_md.exists():
        raise FileNotFoundError(f"未找到 SKILL.md: {skill_md}")

    return skill_dir, skill_md


def load_pat(cli_pat: Optional[str]) -> str:
    pat = cli_pat or os.environ.get("TFS_PAT")
    if not pat:
        raise ValueError("缺少 TFS_PAT。请传 --pat 或先设置环境变量 TFS_PAT")
    return pat


def build_auth_headers(pat: str) -> dict:
    token = base64.b64encode(f":{pat}".encode("utf-8")).decode("ascii")
    return {
        "Authorization": f"Basic {token}",
        "Content-Type": "application/json",
    }


def ensure_repo(repo_name: str, pat: str, tfs_base_url: str, project_id: str) -> str:
    api_url = f"{tfs_base_url}/_apis/git/repositories?api-version=4.1"
    headers = build_auth_headers(pat)
    payload = {"name": repo_name, "project": {"id": project_id}}

    response = requests.post(api_url, headers=headers, data=json.dumps(payload), timeout=60)
    if response.status_code in (200, 201):
        data = response.json()
        return data.get("remoteUrl") or f"{tfs_base_url}/{SKILL_PROJECT_NAME}/_git/{repo_name}"

    text = response.text or ""
    if response.status_code == 409 or "already exists" in text.lower() or "已存在" in text:
        return f"{tfs_base_url}/{SKILL_PROJECT_NAME}/_git/{repo_name}"

    raise RuntimeError(f"创建仓库失败: HTTP {response.status_code} -> {text[:500]}")


def run_git(args: list[str], cwd: Path, extra_env: Optional[dict] = None, check: bool = True) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=check,
    )


def ensure_git_identity(workdir: Path) -> None:
    try:
        name = run_git(["config", "--get", "user.name"], workdir).stdout.strip()
        email = run_git(["config", "--get", "user.email"], workdir).stdout.strip()
    except subprocess.CalledProcessError:
        name = ""
        email = ""

    if not name:
        run_git(["config", "user.name", "Codex"], workdir)
    if not email:
        run_git(["config", "user.email", "codex@example.local"], workdir)


def copy_skill_dir(source_dir: Path, temp_dir: Path) -> Path:
    target_dir = temp_dir / source_dir.name
    shutil.copytree(source_dir, target_dir)
    git_dir = target_dir / ".git"
    if git_dir.exists():
        shutil.rmtree(git_dir)
    return target_dir


def sync_repo(source_dir: Path, remote_url: str, pat: str, branch: str, commit_message: str) -> None:
    with tempfile.TemporaryDirectory(prefix="wincode_sync_") as temp_root:
        workdir = copy_skill_dir(source_dir, Path(temp_root))
        run_git(["init"], workdir)
        run_git(["checkout", "-b", branch], workdir)
        ensure_git_identity(workdir)
        run_git(["remote", "add", "origin", remote_url], workdir)
        run_git(["add", "."], workdir)

        status = run_git(["status", "--porcelain"], workdir)
        if not (status.stdout or "").strip():
            print("提示：没有可提交的文件变更。")
            return

        run_git(["commit", "-m", commit_message], workdir)
        auth = base64.b64encode(f":{pat}".encode("utf-8")).decode("ascii")
        run_git(
            ["-c", f"http.extraheader=Authorization: Basic {auth}", "push", "-u", "origin", branch],
            workdir,
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="将本地 Skill 目录同步到 TFS Git 仓库")
    parser.add_argument("source", help="本地 Skill 目录，或该目录下的 SKILL.md 文件路径")
    parser.add_argument("--repo-name", help="远程仓库名；默认读取 SKILL.md 的 name")
    parser.add_argument("--pat", help="TFS PAT；未传则读取环境变量 TFS_PAT")
    parser.add_argument("--tfs-base-url", default=TFS_BASE_URL, help="TFS 基础地址")
    parser.add_argument("--project-id", default=SKILL_PROJECT_ID, help="TFS 项目 ID")
    parser.add_argument("--branch", default=DEFAULT_BRANCH, help="默认 master")
    parser.add_argument("--commit-message", help="提交信息")
    args = parser.parse_args()

    try:
        source_dir, skill_md = resolve_source(Path(args.source))
        repo_name = args.repo_name or parse_skill_name(skill_md)
        pat = load_pat(args.pat)
        remote_url = ensure_repo(repo_name, pat, args.tfs_base_url, args.project_id)
        commit_message = args.commit_message or f"feat: sync {repo_name} skill"

        print(f"SOURCE: {source_dir}")
        print(f"SKILL_MD: {skill_md}")
        print(f"REPO: {repo_name}")
        print(f"REMOTE: {remote_url}")

        sync_repo(source_dir, remote_url, pat, args.branch, commit_message)
        print("同步完成。")
        return 0
    except Exception as exc:
        return fail(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
