#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinAi Skills & MCP Installer - 精简版
支持：技能搜索/安装、MCP 搜索/安装/卸载
"""

import os
import sys
import re
import json
import subprocess
import argparse
import platform
import shutil
from pathlib import Path
from typing import Optional, List, Dict

# 配置
CONFIG = {
    "repo_url": "http://tfs2018-web.winning.com.cn:8080/tfs/WINNING-6.0/_git/WinAi-Skills",
    "branch": "master",
    "cache_dir": Path.home() / ".cache" / "WinAi-Skills",
    "skills_dir": Path.home() / ".claude" / "skills",
    "mcp_install_dir": Path.home() / ".claude" / "mcp",
    "claude_config": Path.home() / ".claude.json",
}


def run_cmd(cmd: List[str], cwd: Optional[Path] = None, check: bool = True) -> subprocess.CompletedProcess:
    """执行命令"""
    return subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
        check=check,
        shell=True
    )


def ensure_cache() -> bool:
    """确保缓存存在，不存在则克隆"""
    cache_dir = CONFIG["cache_dir"]
    skills_dir = cache_dir / "skills"

    if skills_dir.exists():
        return True

    print(f"正在克隆仓库到 {cache_dir}...")
    cache_dir.parent.mkdir(parents=True, exist_ok=True)

    try:
        run_cmd([
            "git", "clone",
            "--branch", CONFIG["branch"],
            "--depth", "1",
            CONFIG["repo_url"],
            str(cache_dir)
        ])
        print("[OK] 克隆成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[X] 克隆失败: {e.stderr}")
        return False


def rebuild_mcp(mcp_dir: Path) -> bool:
    """重新编译单个 MCP（npm install + npm run build）"""
    package_json = mcp_dir / "package.json"
    if not package_json.exists():
        return False

    print(f"  正在重新编译 {mcp_dir.name}...")

    # npm install
    try:
        run_cmd(["npm", "install"], cwd=mcp_dir)
        print(f"    [OK] 依赖安装完成")
    except subprocess.CalledProcessError as e:
        print(f"    [!] 依赖安装失败: {e.stderr}")

    # npm run build（如果有 build 脚本）
    try:
        pkg = json.loads(package_json.read_text(encoding="utf-8"))
        if "build" in pkg.get("scripts", {}):
            run_cmd(["npm", "run", "build"], cwd=mcp_dir)
            print(f"    [OK] 编译完成")
    except subprocess.CalledProcessError as e:
        print(f"    [!] 编译失败: {e.stderr}")

    return True


def rebuild_installed_mcps():
    """检查已安装的 MCP 并重新编译"""
    installed = list_installed_mcps()
    if not installed:
        return

    cache_mcp_dir = CONFIG["cache_dir"] / "mcp"
    rebuilt = []

    for name in installed:
        mcp_path = cache_mcp_dir / name
        if mcp_path.exists() and (mcp_path / "package.json").exists():
            if rebuild_mcp(mcp_path):
                rebuilt.append(name)

    if rebuilt:
        print(f"[OK] 已重新编译 {len(rebuilt)} 个 MCP: {', '.join(rebuilt)}")
    else:
        print("[OK] 已安装的 MCP 无需编译")


def update_cache(rebuild: bool = True) -> bool:
    """更新缓存（git pull），并自动重新编译已安装的 MCP"""
    cache_dir = CONFIG["cache_dir"]

    if not (cache_dir / ".git").exists():
        print("[!] 缓存不存在，正在初始化...")
        return ensure_cache()

    print("正在更新缓存...")
    try:
        run_cmd(["git", "pull", "origin", CONFIG["branch"]], cwd=cache_dir)
        print("[OK] 更新成功")
    except subprocess.CalledProcessError as e:
        print(f"[X] 更新失败: {e.stderr}")
        return False

    # 自动重新编译已安装的 MCP
    if rebuild:
        print("\n正在检查已安装的 MCP...")
        rebuild_installed_mcps()

    return True


# ============== Skills ==============

def parse_skill(skill_dir: Path) -> Optional[Dict]:
    """解析技能目录的 SKILL.md"""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return None

    content = skill_md.read_text(encoding="utf-8")

    name = skill_dir.name
    description = ""
    tags = []

    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            fm = parts[1]
            name_match = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
            if name_match:
                name = name_match.group(1).strip()
            desc_match = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)
            if desc_match:
                description = desc_match.group(1).strip()
            tags_match = re.search(r"^tags:\s*\[(.+)\]$", fm, re.MULTILINE)
            if tags_match:
                tags = [t.strip() for t in tags_match.group(1).split(",")]

    return {"name": name, "dir": skill_dir.name, "description": description, "tags": tags}


def list_skills() -> List[Dict]:
    """列出所有可用技能"""
    skills_dir = CONFIG["cache_dir"] / "skills"
    if not skills_dir.exists():
        return []

    skills = []
    for item in skills_dir.iterdir():
        if item.is_dir() and not item.name.startswith("."):
            skill = parse_skill(item)
            if skill:
                skills.append(skill)
    return skills


def search_skills(keyword: str) -> List[Dict]:
    """搜索技能"""
    all_skills = list_skills()
    keyword_lower = keyword.lower()

    results = []
    for skill in all_skills:
        if (keyword_lower in skill["name"].lower() or
            keyword_lower in skill["description"].lower() or
            any(keyword_lower in tag.lower() for tag in skill["tags"])):
            results.append(skill)
    return results


def create_symlink(source: Path, target: Path) -> bool:
    """创建符号链接（跨平台）"""
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists() or target.is_symlink():
        if target.is_symlink() or target.is_dir():
            if platform.system() == "Windows":
                if target.is_dir() and not target.is_symlink():
                    shutil.rmtree(target)
                else:
                    target.unlink()
            else:
                shutil.rmtree(target)
        else:
            target.unlink()

    try:
        if platform.system() == "Windows":
            source_abs = source.resolve()
            target_abs = target.resolve()
            run_cmd(["cmd", "/c", "mklink", "/J", str(target_abs), str(source_abs)], check=False)
            if target.exists():
                return True
            target.symlink_to(source_abs)
        else:
            target.symlink_to(source)
        return True
    except Exception as e:
        print(f"[X] 创建链接失败: {e}")
        return False


def install_skill(skill_name: str) -> bool:
    """安装技能（创建符号链接）"""
    skills_cache = CONFIG["cache_dir"] / "skills"
    target_dir = CONFIG["skills_dir"]

    skill_path = None
    exact_match = skills_cache / skill_name
    if exact_match.exists():
        skill_path = exact_match
    else:
        for item in skills_cache.iterdir():
            if item.is_dir() and skill_name.lower() in item.name.lower():
                skill_path = item
                break

    if not skill_path:
        print(f"[X] 未找到技能: {skill_name}")
        return False

    target_path = target_dir / skill_path.name
    print(f"安装: {skill_path.name}")
    print(f"  源: {skill_path}")
    print(f"  目标: {target_path}")

    if create_symlink(skill_path, target_path):
        print(f"[OK] 已安装 {skill_path.name}")
        return True
    return False


# ============== MCP ==============

def parse_mcp(mcp_dir: Path) -> Optional[Dict]:
    """解析 MCP 目录的 package.json"""
    package_json = mcp_dir / "package.json"
    if not package_json.exists():
        return None

    try:
        content = json.loads(package_json.read_text(encoding="utf-8"))
        return {
            "name": content.get("name", mcp_dir.name),
            "dir": mcp_dir.name,
            "description": content.get("description", ""),
            "version": content.get("version", "0.0.0"),
        }
    except:
        return {"name": mcp_dir.name, "dir": mcp_dir.name, "description": "", "version": "0.0.0"}


def list_mcps() -> List[Dict]:
    """列出所有可用 MCP"""
    mcp_dir = CONFIG["cache_dir"] / "mcp"
    if not mcp_dir.exists():
        return []

    mcps = []
    for item in mcp_dir.iterdir():
        if item.is_dir() and not item.name.startswith("."):
            mcp = parse_mcp(item)
            if mcp:
                mcps.append(mcp)
    return mcps


def search_mcps(keyword: str) -> List[Dict]:
    """搜索 MCP"""
    all_mcps = list_mcps()
    keyword_lower = keyword.lower()

    results = []
    for mcp in all_mcps:
        if (keyword_lower in mcp["name"].lower() or
            keyword_lower in mcp["description"].lower()):
            results.append(mcp)
    return results


def load_claude_config() -> Dict:
    """加载 ~/.claude.json"""
    config_path = CONFIG["claude_config"]
    if config_path.exists():
        return json.loads(config_path.read_text(encoding="utf-8"))
    return {}


def save_claude_config(config: Dict):
    """保存 ~/.claude.json"""
    config_path = CONFIG["claude_config"]
    config_path.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")


def install_mcp(mcp_name: str) -> bool:
    """安装 MCP（复制 + npm install + 更新配置）"""
    mcp_cache = CONFIG["cache_dir"] / "mcp"
    mcp_install_dir = CONFIG["mcp_install_dir"]

    # 查找 MCP
    mcp_path = None
    exact_match = mcp_cache / mcp_name
    if exact_match.exists():
        mcp_path = exact_match
    else:
        for item in mcp_cache.iterdir():
            if item.is_dir() and mcp_name.lower() in item.name.lower():
                mcp_path = item
                break

    if not mcp_path:
        print(f"[X] 未找到 MCP: {mcp_name}")
        return False

    mcp_install_dir.mkdir(parents=True, exist_ok=True)
    target_path = mcp_install_dir / mcp_path.name

    print(f"安装 MCP: {mcp_path.name}")
    print(f"  源: {mcp_path}")
    print(f"  目标: {target_path}")

    # 复制目录
    if target_path.exists():
        shutil.rmtree(target_path)

    shutil.copytree(mcp_path, target_path)
    print("  [OK] 复制完成")

    # npm install
    package_json = target_path / "package.json"
    if package_json.exists():
        print("  正在安装依赖...")
        try:
            run_cmd(["npm", "install"], cwd=target_path)
            print("  [OK] 依赖安装完成")
        except subprocess.CalledProcessError as e:
            print(f"  [!] 依赖安装失败: {e.stderr}")

    # 检查是否有 dist 目录，如果没有则尝试编译
    dist_dir = target_path / "dist"
    if not dist_dir.exists():
        pkg = json.loads(package_json.read_text(encoding="utf-8"))
        if "build" in pkg.get("scripts", {}):
            print("  正在编译...")
            try:
                run_cmd(["npm", "run", "build"], cwd=target_path)
                print("  [OK] 编译完成")
            except subprocess.CalledProcessError as e:
                print(f"  [!] 编译失败: {e.stderr}")

    # 更新 ~/.claude.json
    print("  正在更新配置...")
    config = load_claude_config()

    if "mcpServers" not in config:
        config["mcpServers"] = {}

    # 构建 MCP 命令
    mcp_server_name = mcp_path.name
    dist_index = dist_dir / "index.js" if dist_dir.exists() else target_path / "index.js"

    if dist_index.exists():
        entry_point = str(dist_index)
    else:
        # 尝试从 package.json 获取入口
        pkg = json.loads(package_json.read_text(encoding="utf-8"))
        bin_path = pkg.get("bin", {})
        if bin_path:
            entry_point = str(target_path / list(bin_path.values())[0])
        else:
            entry_point = str(target_path / "index.js")

    # Windows 使用 cmd /c node
    if platform.system() == "Windows":
        config["mcpServers"][mcp_server_name] = {
            "command": "cmd",
            "args": ["/c", "node", entry_point],
            "type": "stdio"
        }
    else:
        config["mcpServers"][mcp_server_name] = {
            "command": "node",
            "args": [entry_point],
            "type": "stdio"
        }

    save_claude_config(config)
    print("  [OK] 配置已更新")
    print(f"\n[OK] MCP {mcp_server_name} 安装成功")
    print("  重启 Claude Code 以生效")
    return True


def uninstall_mcp(mcp_name: str) -> bool:
    """卸载 MCP（删除目录 + 更新配置）"""
    mcp_install_dir = CONFIG["mcp_install_dir"]

    # 查找已安装的 MCP
    mcp_path = mcp_install_dir / mcp_name
    if not mcp_path.exists():
        # 尝试模糊匹配
        for item in mcp_install_dir.iterdir():
            if item.is_dir() and mcp_name.lower() in item.name.lower():
                mcp_path = item
                break

    if not mcp_path.exists():
        print(f"[X] 未找到已安装的 MCP: {mcp_name}")
        return False

    # 删除目录
    print(f"删除: {mcp_path}")
    shutil.rmtree(mcp_path)

    # 更新配置
    config = load_claude_config()
    server_name = mcp_path.name

    if "mcpServers" in config and server_name in config["mcpServers"]:
        del config["mcpServers"][server_name]
        save_claude_config(config)
        print(f"[OK] 已从配置中移除 {server_name}")

    print(f"[OK] MCP {server_name} 已卸载")
    return True


def list_installed_mcps() -> List[str]:
    """列出已安装的 MCP"""
    config = load_claude_config()
    return list(config.get("mcpServers", {}).keys())


# ============== Main ==============

def main():
    parser = argparse.ArgumentParser(description="WinAi Skills & MCP Installer")
    parser.add_argument("name", nargs="?", help="要安装的技能/MCP名称")
    parser.add_argument("--search", "-s", metavar="KEYWORD", help="搜索技能")
    parser.add_argument("--list", "-l", action="store_true", help="列出所有技能")
    parser.add_argument("--update", "-u", action="store_true", help="更新缓存")
    parser.add_argument("--init", action="store_true", help="初始化缓存")

    # MCP 相关参数
    parser.add_argument("--mcp", action="store_true", help="操作 MCP 而非技能")
    parser.add_argument("--mcp-search", metavar="KEYWORD", help="搜索 MCP")
    parser.add_argument("--mcp-list", action="store_true", help="列出所有可用 MCP")
    parser.add_argument("--mcp-installed", action="store_true", help="列出已安装的 MCP")
    parser.add_argument("--mcp-uninstall", metavar="NAME", help="卸载 MCP")

    args = parser.parse_args()

    # MCP 操作
    if args.mcp_search:
        if not ensure_cache():
            return 1
        results = search_mcps(args.mcp_search)
        if not results:
            print(f"未找到匹配 '{args.mcp_search}' 的 MCP")
            return 0
        print(f"\n找到 {len(results)} 个 MCP:\n")
        for mcp in results:
            print(f"  → {mcp['dir']}")
            if mcp['description']:
                print(f"    {mcp['description']}")
        return 0

    if args.mcp_list:
        if not ensure_cache():
            return 1
        mcps = list_mcps()
        if not mcps:
            print("没有找到 MCP（缓存目录: ~/.cache/WinAi-Skills/mcp/）")
            return 0
        print(f"\n共 {len(mcps)} 个 MCP:\n")
        for i, mcp in enumerate(mcps, 1):
            print(f"  {i}. {mcp['dir']}")
            if mcp['description']:
                print(f"     {mcp['description']}")
        return 0

    if args.mcp_installed:
        installed = list_installed_mcps()
        if not installed:
            print("未安装任何 MCP")
            return 0
        print(f"\n已安装 {len(installed)} 个 MCP:\n")
        for name in installed:
            print(f"  • {name}")
        return 0

    if args.mcp_uninstall:
        return 0 if uninstall_mcp(args.mcp_uninstall) else 1

    if args.mcp and args.name:
        return 0 if install_mcp(args.name) else 1

    # Skills 操作
    if args.init:
        return 0 if ensure_cache() else 1

    if args.update:
        return 0 if update_cache(rebuild=True) else 1

    if not ensure_cache():
        return 1

    if args.list:
        skills = list_skills()
        if not skills:
            print("没有找到技能")
            return 0
        print(f"\n共 {len(skills)} 个技能:\n")
        for i, skill in enumerate(skills, 1):
            print(f"  {i}. {skill['dir']}")
            if skill['description']:
                print(f"     {skill['description']}")
        return 0

    if args.search:
        results = search_skills(args.search)
        if not results:
            print(f"未找到匹配 '{args.search}' 的技能")
            return 0
        print(f"\n找到 {len(results)} 个匹配:\n")
        for skill in results:
            print(f"  → {skill['dir']}")
            if skill['description']:
                print(f"    {skill['description']}")
        return 0

    if args.name:
        return 0 if install_skill(args.name) else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
