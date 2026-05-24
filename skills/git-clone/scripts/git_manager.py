# .claude/skills/git-clone/scripts/git_manager.py
"""Git 仓库管理器 - 独立版本，不依赖项目模块。"""

import os
import subprocess
import sys
import shutil
import tempfile
from pathlib import Path
from typing import List, Dict, Optional, Tuple


class GitCloneManager:
    """Git 仓库管理器 - 独立实现，支持跨平台。"""

    def __init__(self, storage_dir: Optional[str] = None):
        """初始化仓库管理器。

        Args:
            storage_dir: 存储目录，如果不指定则从配置文件读取

        优先级:
            1. 构造函数参数 storage_dir
            2. 环境变量 GIT_CLONE_REPOS_DIR
            3. 全局配置文件 ~/.cache/skills/git-clone/config.yaml
            4. 项目配置文件 ./config.yaml
            5. 默认值 storage/repos
        """
        if storage_dir:
            self._storage_dir = Path(storage_dir)
        else:
            # 从配置管理器读取存储目录
            try:
                from config_manager import GitCloneConfigManager
                config = GitCloneConfigManager()
                self._storage_dir = config.get_storage_dir()
            except Exception:
                # 回退到默认值
                self._storage_dir = Path('storage/repos')

    @property
    def storage_dir(self) -> Path:
        """获取存储目录。"""
        return self._storage_dir

    def extract_repo_name(self, url: str) -> str:
        """从 URL 提取仓库名。

        Args:
            url: Git 仓库 URL

        Returns:
            仓库名
        """
        # 移除末尾的 .git
        url = url.rstrip('/')
        if url.endswith('.git'):
            url = url[:-4]

        # 提取最后一部分
        parts = url.split('/')
        name = parts[-1] if parts else ''

        return name

    def is_tfs_url(self, url: str) -> bool:
        """检查是否为 TFS URL。

        Args:
            url: Git 仓库 URL

        Returns:
            True 如果是 TFS URL
        """
        return 'tfs' in url.lower()

    def get_stored_credentials(self, url: str) -> Tuple[Optional[str], Optional[str]]:
        """从 ~/.git-credentials 获取存储的凭据。

        Args:
            url: Git 仓库 URL

        Returns:
            (用户名, 密码) 或 (None, None)
        """
        import re
        from urllib.parse import unquote

        credentials_file = Path.home() / '.git-credentials'
        if not credentials_file.exists():
            return None, None

        # 提取目标主机名
        target_host = None
        from urllib.parse import urlparse
        target_parsed = urlparse(url)
        target_host = target_parsed.netloc.split(':')[0]

        try:
            with open(credentials_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue

                    # 使用正则表达式解析：protocol://username:password@host:port/path
                    # 注意：密码可能包含特殊字符如 # * 等
                    match = re.match(r'^(https?://)([^:@]+):([^@]+)@([^:/]+)(?::(\d+))?', line)
                    if match:
                        protocol, username, password, host, port = match.groups()
                        username = unquote(username)
                        password = unquote(password)

                        if host == target_host:
                            return username, password
        except Exception:
            pass

        return None, None

    def clone(self, url: str, branch: str = 'main', username: Optional[str] = None, password: Optional[str] = None) -> Dict[str, any]:
        """克隆仓库。

        Args:
            url: Git 仓库 URL
            branch: 分支名称
            username: 用户名（可选）
            password: 密码（可选）

        Returns:
            操作结果字典
        """
        repo_name = self.extract_repo_name(url)
        repo_path = self._storage_dir / repo_name / branch

        # 临时凭据脚本
        cred_script = None
        try:
            # 检查仓库是否已存在
            if repo_path.exists():
                # 已存在，执行更新
                return self._update_existing(repo_path, url)

            # 确保存储目录存在
            repo_path.parent.mkdir(parents=True, exist_ok=True)

            # 优先使用本地存储的凭据
            if not username or not password:
                stored_user, stored_pass = self.get_stored_credentials(url)
                if stored_user and stored_pass:
                    username = stored_user
                    password = stored_pass

            # 构建克隆命令
            cmd, env = self._build_clone_command(url, branch, username, password, repo_path)
            if env and env.get('_CRED_SCRIPT'):
                cred_script = env['_CRED_SCRIPT']

            # 执行克隆
            result = subprocess.run(
                cmd,
                env=env,
                check=True,
                capture_output=True,
                text=True
            )

            # 获取最新 commit
            commit_hash, commit_msg = self._get_latest_commit(repo_path)

            return {
                'success': True,
                'name': repo_name,
                'branch': branch,
                'url': url,
                'path': str(repo_path),
                'commit': commit_hash,
                'message': commit_msg
            }
        except subprocess.CalledProcessError as e:
            return {
                'success': False,
                'error': f'克隆失败: {e.stderr if e.stderr else str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            # 清理临时脚本
            if cred_script and os.path.exists(cred_script):
                try:
                    os.unlink(cred_script)
                except Exception:
                    pass

    def _build_clone_command(self, url: str, branch: str, username: Optional[str], password: Optional[str], repo_path: Path) -> Tuple[List[str], Optional[Dict]]:
        """构建克隆命令，使用 GIT_ASKPASS 方式传递凭据。

        Args:
            url: Git 仓库 URL
            branch: 分支名称
            username: 用户名
            password: 密码
            repo_path: 目标路径

        Returns:
            (命令列表, 环境变量字典)
        """
        cmd = ['git', 'clone', '--branch', branch, url, str(repo_path)]
        env = None

        # 如果提供了凭据，使用 GIT_ASKPASS 方式传递
        if username and password:
            env = os.environ.copy()
            # 创建临时 askpass 脚本
            fd, script_file = tempfile.mkstemp(suffix='.sh')
            try:
                with os.fdopen(fd, 'w') as f:
                    # 脚本输出用户名和密码（使用 printf 避免 shell 解释特殊字符）
                    f.write('#!/bin/sh\n')
                    # 根据提示输出用户名或密码
                    f.write(f'if echo "$1" | grep -q "Username"; then\n')
                    f.write(f'    printf "%s" "{username}"\n')
                    f.write(f'else\n')
                    f.write(f'    printf "%s" "{password}"\n')
                    f.write(f'fi\n')
                os.chmod(script_file, 0o755)
                env['GIT_ASKPASS'] = script_file
                env['_CRED_SCRIPT'] = script_file  # 标记以便后续清理
            except Exception:
                try:
                    os.unlink(script_file)
                except Exception:
                    pass
                env = None

        return cmd, env

    def _is_windows(self) -> bool:
        """检查是否为 Windows 系统。

        Returns:
            True 如果是 Windows
        """
        return sys.platform == 'win32'

    def _update_existing(self, repo_path: Path, url: str) -> Dict[str, any]:
        """更新已存在的仓库。

        Args:
            repo_path: 仓库路径
            url: 远程 URL

        Returns:
            操作结果
        """
        try:
            # 获取更新前的 commit
            old_commit, _ = self._get_latest_commit(repo_path)

            # 获取当前分支名
            result = subprocess.run(
                ['git', 'rev-parse', '--abbrev-ref', 'HEAD'],
                cwd=str(repo_path),
                check=True,
                capture_output=True,
                text=True
            )
            current_branch = result.stdout.strip()

            # 如果处于 detached HEAD 状态，先尝试获取远程分支并 checkout
            if current_branch == 'HEAD':
                # 尝试从 path 推断分支名（repo_path 最后一段是分支名）
                branch_name = repo_path.name
                # 先 fetch 远程分支信息
                subprocess.run(
                    ['git', 'fetch', 'origin'],
                    cwd=str(repo_path),
                    check=True,
                    capture_output=True,
                    text=True
                )
                # checkout 到对应的本地分支（如果不存在则创建并跟踪远程分支）
                try:
                    subprocess.run(
                        ['git', 'checkout', branch_name],
                        cwd=str(repo_path),
                        check=True,
                        capture_output=True,
                        text=True
                    )
                except subprocess.CalledProcessError:
                    # 本地分支不存在，创建并跟踪远程分支
                    subprocess.run(
                        ['git', 'checkout', '-b', branch_name, '--track', f'origin/{branch_name}'],
                        cwd=str(repo_path),
                        check=True,
                        capture_output=True,
                        text=True
                    )

            # 执行更新（指定当前分支）
            result = subprocess.run(
                ['git', 'pull', 'origin', current_branch if current_branch != 'HEAD' else repo_path.name],
                cwd=str(repo_path),
                check=True,
                capture_output=True,
                text=True
            )

            # 获取更新后的 commit
            new_commit, commit_msg = self._get_latest_commit(repo_path)

            return {
                'success': True,
                'updated': True,
                'path': str(repo_path),
                'old_commit': old_commit,
                'new_commit': new_commit,
                'commit': new_commit,
                'message': commit_msg
            }
        except subprocess.CalledProcessError as e:
            return {
                'success': False,
                'error': f'更新失败: {e.stderr if e.stderr else str(e)}'
            }

    def update(self, repo_name: str, branch: str) -> Dict[str, any]:
        """更新仓库。

        Args:
            repo_name: 仓库名
            branch: 分支名

        Returns:
            操作结果字典
        """
        repo_path = self._storage_dir / repo_name / branch

        if not repo_path.exists():
            return {
                'success': False,
                'error': f'仓库不存在: {repo_name}/{branch}'
            }

        try:
            # 获取更新前的 commit
            old_commit, _ = self._get_latest_commit(repo_path)

            # 执行更新
            subprocess.run(
                ['git', 'pull', 'origin'],
                cwd=str(repo_path),
                check=True,
                capture_output=True,
                text=True
            )

            # 获取更新后的 commit
            new_commit, commit_msg = self._get_latest_commit(repo_path)

            return {
                'success': True,
                'name': repo_name,
                'branch': branch,
                'path': str(repo_path),
                'old_commit': old_commit,
                'new_commit': new_commit,
                'commit': new_commit,
                'message': commit_msg
            }
        except subprocess.CalledProcessError as e:
            return {
                'success': False,
                'error': f'更新失败: {e.stderr if e.stderr else str(e)}'
            }

    def list_repos(self) -> List[Dict[str, any]]:
        """列出所有仓库。

        Returns:
            仓库信息列表
        """
        repos = []

        if not self._storage_dir.exists():
            return repos

        for repo_dir in self._storage_dir.iterdir():
            if not repo_dir.is_dir():
                continue

            for branch_dir in repo_dir.iterdir():
                if not branch_dir.is_dir():
                    continue

                git_dir = branch_dir / '.git'
                if not git_dir.exists():
                    continue

                # 获取仓库信息
                commit_hash, commit_msg = self._get_latest_commit(branch_dir)
                remote_url = self._get_remote_url(branch_dir)

                repos.append({
                    'name': repo_dir.name,
                    'branch': branch_dir.name,
                    'path': str(branch_dir),
                    'url': remote_url,
                    'commit': commit_hash,
                    'message': commit_msg
                })

        return repos

    def clean(self, repo_name: str, branch: str) -> Dict[str, any]:
        """清理仓库。

        Args:
            repo_name: 仓库名
            branch: 分支名

        Returns:
            操作结果字典
        """
        repo_path = self._storage_dir / repo_name / branch

        if not repo_path.exists():
            return {
                'success': False,
                'error': f'仓库不存在: {repo_name}/{branch}'
            }

        try:
            # 计算目录大小
            size = self._get_dir_size(repo_path)

            # 删除目录
            shutil.rmtree(repo_path)

            # 如果仓库名目录为空，也删除
            repo_dir = self._storage_dir / repo_name
            if repo_dir.exists() and not list(repo_dir.iterdir()):
                repo_dir.rmdir()

            return {
                'success': True,
                'name': repo_name,
                'branch': branch,
                'size': size
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def update_all(self) -> List[Dict[str, any]]:
        """更新所有仓库。

        Returns:
            更新结果列表
        """
        results = []
        repos = self.list_repos()

        for repo in repos:
            result = self.update(repo['name'], repo['branch'])
            results.append(result)

        return results

    def _get_latest_commit(self, repo_path: Path) -> Tuple[str, str]:
        """获取最新 commit。

        Args:
            repo_path: 仓库路径

        Returns:
            (commit_hash, commit_message)
        """
        try:
            result = subprocess.run(
                ['git', 'log', '-1', '--format=%H|%s'],
                cwd=str(repo_path),
                check=True,
                capture_output=True,
                text=True
            )
            output = result.stdout.strip()
            if '|' in output:
                hash, msg = output.split('|', 1)
                return hash, msg
            return output, ''
        except:
            return 'unknown', ''

    def _get_remote_url(self, repo_path: Path) -> str:
        """获取远程 URL。

        Args:
            repo_path: 仓库路径

        Returns:
            远程 URL
        """
        try:
            result = subprocess.run(
                ['git', 'config', '--get', 'remote.origin.url'],
                cwd=str(repo_path),
                check=True,
                capture_output=True,
                text=True
            )
            return result.stdout.strip()
        except:
            return ''

    def _get_dir_size(self, path: Path) -> int:
        """获取目录大小（字节）。

        Args:
            path: 目录路径

        Returns:
            大小（字节）
        """
        total = 0
        try:
            for item in path.rglob('*'):
                if item.is_file():
                    try:
                        total += item.stat().st_size
                    except (OSError, PermissionError):
                        # 跳过无法访问的文件
                        pass
        except Exception:
            pass
        return total
