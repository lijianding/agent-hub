# -*- coding: utf-8 -*-
# scripts/git_config.py
import subprocess
import re
from pathlib import Path
from typing import Optional, Dict
import yaml


class GitConfig:
    """Git 配置管理"""

    CONFIG_FILE = Path.home() / ".cache" / "WinAi-Skills" / "upload_config.yaml"

    def get_from_git_config(self) -> Optional[Dict]:
        """从 git config 获取配置"""
        try:
            name_result = subprocess.run(
                ["git", "config", "user.name"],
                capture_output=True, text=True, timeout=5
            )
            email_result = subprocess.run(
                ["git", "config", "user.email"],
                capture_output=True, text=True, timeout=5
            )

            if name_result.returncode == 0 and email_result.returncode == 0:
                username = name_result.stdout.strip()
                email = email_result.stdout.strip()
                return {"username": username, "email": email}
        except Exception:
            pass
        return None

    def validate_email(self, email: str) -> bool:
        """验证邮箱格式：xxxx@winning.com.cn"""
        pattern = r'^.+@winning\.com\.cn$'
        return bool(re.match(pattern, email))

    def save_config(self, config: Dict):
        """保存配置到本地"""
        self.CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(self.CONFIG_FILE, "w", encoding="utf-8") as f:
            yaml.dump({"git": config}, f, allow_unicode=True)

    def load_config(self) -> Optional[Dict]:
        """加载本地配置"""
        if self.CONFIG_FILE.exists():
            with open(self.CONFIG_FILE, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                return data.get("git")
        return None

    def ensure_config(self) -> Optional[Dict]:
        """确保有可用配置：
        1. 本地存储
        2. git config
        3. 返回 None（需用户输入）
        """
        # 1. 检查本地存储
        local = self.load_config()
        if local:
            return local

        # 2. 检查 git config
        git_cfg = self.get_from_git_config()
        if git_cfg and self.validate_email(git_cfg["email"]):
            self.save_config(git_cfg)
            return git_cfg

        # 3. 需要用户输入
        return None

