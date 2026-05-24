# .claude/skills/git-clone/scripts/config_manager.py
"""Git Clone 配置管理器 - 独立版本。"""

import base64
import hashlib
import os
import yaml
from pathlib import Path
from typing import Optional, Dict, Any


# 环境变量名称
ENV_USERNAME = "GIT_CLONE_USERNAME"
ENV_PASSWORD = "GIT_CLONE_PASSWORD"
ENV_REPOS_DIR = "GIT_CLONE_REPOS_DIR"


class SimplePasswordManager:
    """简单的密码管理器，使用 base64 编码（仅作为基础混淆，非安全加密）。

    注意：这只是为了避免明文存储密码在配置文件中。
    对于生产环境，建议使用系统凭据管理器（如 macOS Keychain、Windows Credential Manager）。
    """

    @staticmethod
    def encrypt(password: str) -> str:
        """编码密码。

        Args:
            password: 明文密码

        Returns:
            编码后的字符串
        """
        # 使用 base64 编码，并添加一个简单的盐值
        salt = "git-clone-skill-salt"
        combined = password + salt
        encoded = base64.b64encode(combined.encode('utf-8')).decode('utf-8')
        return encoded

    @staticmethod
    def decrypt(encoded: str) -> str:
        """解码密码。

        Args:
            encoded: 编码后的字符串

        Returns:
            明文密码
        """
        try:
            salt = "git-clone-skill-salt"
            decoded = base64.b64decode(encoded.encode('utf-8')).decode('utf-8')
            # 移除盐值
            if decoded.endswith(salt):
                return decoded[:-len(salt)]
            return decoded
        except Exception:
            return ""


class GitCloneConfigManager:
    """管理 git-clone skill 的配置。"""

    def __init__(self, config_path: Optional[str] = None):
        """初始化配置管理器。

        Args:
            config_path: config.yaml 文件路径，默认使用全局配置文件
        """
        if config_path:
            self.config_path = Path(config_path)
        else:
            # 优先使用全局配置文件
            self.config_path = Path.home() / '.cache/skills/git-clone/config.yaml'

        # 回退配置路径（当前工作目录的 config.yaml）
        self._fallback_path = Path.cwd() / 'config.yaml'

    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件。

        Returns:
            配置字典
        """
        # 尝试加载独立配置
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return yaml.safe_load(f) or {}
            except Exception:
                pass

        # 回退到项目配置
        if self._fallback_path.exists():
            try:
                with open(self._fallback_path, 'r', encoding='utf-8') as f:
                    return yaml.safe_load(f) or {}
            except Exception:
                pass

        return {}

    def _save_config(self, config: Dict[str, Any]) -> None:
        """保存配置到文件。

        Args:
            config: 配置字典
        """
        # 总是保存到全局配置文件
        config_path = Path.home() / '.cache/skills/git-clone/config.yaml'
        # 确保目录存在
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    def _get_from_env(self, key: str) -> Optional[str]:
        """从环境变量获取配置。

        Args:
            key: 环境变量名称

        Returns:
            环境变量值或 None
        """
        return os.environ.get(key)

    def has_config(self) -> bool:
        """检查是否存在 Git 凭据配置。

        Returns:
            True 如果配置存在
        """
        # 优先检查环境变量
        if self._get_from_env(ENV_USERNAME) and self._get_from_env(ENV_PASSWORD):
            return True

        config = self._load_config()
        username = self._get_value(config, 'git', 'username')
        # 支持明文密码或编码密码
        password = (
            self._get_value(config, 'git', 'password') or
            self._get_value(config, 'git', 'password_encrypted')
        )
        return bool(username and password)

    def get_username(self) -> Optional[str]:
        """获取用户名。

        Returns:
            用户名或 None

        优先级: 环境变量 > 全局配置 > 项目配置
        """
        # 优先从环境变量获取
        username = self._get_from_env(ENV_USERNAME)
        if username:
            return username

        # 回退到配置文件
        config = self._load_config()
        return self._get_value(config, 'git', 'username')

    def get_password(self) -> Optional[str]:
        """获取明文密码。

        Returns:
            明文密码或 None

        优先级: 环境变量 > 全局配置 > 项目配置
        """
        # 优先从环境变量获取
        password = self._get_from_env(ENV_PASSWORD)
        if password:
            return password

        # 回退到配置文件
        config = self._load_config()
        return self._get_value(config, 'git', 'password')

    def get_password_encrypted(self) -> Optional[str]:
        """获取编码密码。

        Returns:
            编码密码或 None
        """
        config = self._load_config()
        return self._get_value(config, 'git', 'password_encrypted')

    def get_password_for_auth(self) -> Optional[str]:
        """获取用于认证的密码（优先明文）。

        Returns:
            明文密码。如果配置的是编码密码，则返回解码后的密码。
        """
        # 优先返回明文密码
        plaintext = self.get_password()
        if plaintext:
            return plaintext

        # 如果没有明文密码，尝试解码
        encrypted = self.get_password_encrypted()
        if encrypted:
            try:
                return SimplePasswordManager.decrypt(encrypted)
            except Exception:
                # 解码失败，返回 None
                return None

        return None

    def save_credentials(self, username: str, password: str, encrypt: bool = True) -> None:
        """保存凭据到配置文件。

        Args:
            username: 用户名
            password: 密码
            encrypt: 是否编码密码（默认 True）
        """
        config = self._load_config()

        # 确保 git 节点存在
        if 'git' not in config:
            config['git'] = {}

        # 保存用户名
        config['git']['username'] = username

        if encrypt:
            # 编码密码
            try:
                config['git']['password_encrypted'] = SimplePasswordManager.encrypt(password)
                # 清除明文密码
                config['git'].pop('password', None)
            except Exception:
                # 编码失败，保存明文
                config['git']['password'] = password
                config['git'].pop('password_encrypted', None)
        else:
            # 保存明文密码
            config['git']['password'] = password
            # 清除编码密码
            config['git'].pop('password_encrypted', None)

        # 保存到文件
        self._save_config(config)

    def get_storage_dir(self) -> Path:
        """获取仓库存储目录。

        Returns:
            存储目录路径

        优先级: 环境变量 > 全局配置 > 项目配置 > 默认值
        """
        # 优先从环境变量获取
        repos_dir = self._get_from_env(ENV_REPOS_DIR)
        if repos_dir:
            return Path(repos_dir)

        # 回退到配置文件
        config = self._load_config()
        # 支持两种格式
        repos_dir = (
            self._get_value(config, 'storage', 'repos_dir') or
            self._get_value(config, 'git', 'repos_dir') or
            'storage/repos'
        )
        return Path(repos_dir)

    def _get_value(self, config: Dict, *keys: str) -> Optional[Any]:
        """从嵌套字典中获取值，支持多种路径。

        Args:
            config: 配置字典
            *keys: 键路径

        Returns:
            值或 None
        """
        # 尝试直接路径
        value = config
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
                if value is None:
                    break
            else:
                return None

        if value is not None:
            return value

        # 尝试项目配置路径 storage.git.*
        if keys[0] == 'git':
            value = config
            for key in ['storage', 'git'] + list(keys[1:]):
                if isinstance(value, dict):
                    value = value.get(key)
                    if value is None:
                        break
                else:
                    return None
            return value

        return None
