#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinAi Skills 安装工具 - 命令行入口"""

import os
import sys
import argparse
from pathlib import Path

# 添加 scripts 目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from cache_manager import CacheManager
from search_engine import SearchEngine
from installer import Installer
from ui import UI
from git_config import GitConfig
from uploader import Uploader


def load_config() -> dict:
    """加载配置文件"""
    import yaml

    config_file = Path(__file__).parent.parent / "references" / "config.yaml"
    if config_file.exists():
        with open(config_file, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    return {}


def main():
    """主函数"""
    config = load_config()
    repo_config = config.get("repository", {})

    # 解析命令行参数
    parser = argparse.ArgumentParser(description="WinAi Skills 安装工具")
    parser.add_argument("skills", nargs="*", help="要安装的技能名称")
    parser.add_argument("--list", action="store_true", help="列出所有技能")
    parser.add_argument("--search", metavar="KEYWORD", help="搜索技能")
    parser.add_argument("--install", action="store_true", help="搜索时自动安装（仅当唯一匹配时）")
    parser.add_argument("--skip-existing", action="store_true", help="跳过已存在的技能")
    parser.add_argument("--force", action="store_true", help="覆盖已存在的技能")
    parser.add_argument("--all", action="store_true", help="安装所有技能")
    parser.add_argument("--update", action="store_true", help="更新本地缓存")
    parser.add_argument("--force-clone", action="store_true", help="强制重新克隆缓存")
    parser.add_argument("--offline", action="store_true", help="离线模式（不更新缓存）")
    parser.add_argument("--upload", nargs="*", metavar="SKILL", help="上传技能到远程仓库")
    parser.add_argument("--upload-list", action="store_true", help="列出可上传的技能")
    parser.add_argument("--web", action="store_true", help="启动 Web 服务")

    args = parser.parse_args()

    # 初始化组件
    cache_manager = CacheManager(
        repo_url=repo_config.get("url"),
        cache_dir=repo_config.get("cache_dir", "~/.cache/WinAi-Skills"),
        branch=repo_config.get("branch", "master")
    )
    ui = UI()
    installer = Installer(config, skip_existing=args.skip_existing, force=args.force)

    # 确保缓存存在
    if not args.offline and not args.force_clone:
        if not cache_manager.ensure_cache():
            ui.show_error("缓存初始化失败")
            return 1
    elif args.force_clone:
        if not cache_manager.force_clone():
            ui.show_error("强制克隆失败")
            return 1

    # 如果缓存不存在且离线模式
    if args.offline and not cache_manager.is_cached():
        ui.show_error("离线模式下缓存不存在")
        return 1

    # 加载技能列表
    skills = cache_manager.list_skills()
    search_engine = SearchEngine(skills)

    # 处理命令
    if args.list:
        return cmd_list(ui, search_engine, skills)

    if args.search:
        return cmd_search(ui, installer, cache_manager, search_engine, args.search, args.install)

    if args.all:
        return cmd_install_all(ui, installer, cache_manager, search_engine, skills)

    if args.skills:
        return cmd_install(ui, installer, cache_manager, search_engine, args.skills)

    if args.upload is not None:
        return cmd_upload(ui, cache_manager, config, args.upload)

    if args.upload_list:
        return cmd_upload_list(ui, cache_manager, config)

    if args.web:
        return cmd_web(config)

    # 无参数时显示交互菜单
    return cmd_interactive_menu(ui, installer, cache_manager, search_engine, skills)


def cmd_list(ui: UI, search_engine: SearchEngine, skills: list) -> int:
    """列出所有技能"""
    all_skills = search_engine.list_all()

    if not all_skills:
        print("没有找到技能")
        return 0

    print(f"\n找到 {len(all_skills)} 个技能:")
    print()

    for i, skill in enumerate(all_skills, 1):
        tags_str = ", ".join(skill.get("tags", []))
        print(f"  {i}. {skill['name']} - {skill['description']}")
        if tags_str:
            print(f"     标签: {tags_str}")

    return 0


def cmd_search(ui: UI, installer: Installer, cache_manager: CacheManager,
               search_engine: SearchEngine, keyword: str, auto_install: bool) -> int:
    """搜索技能"""
    results = search_engine.search(keyword)

    if not results:
        print(f"未找到匹配 '{keyword}' 的技能")
        return 0

    # 显示搜索结果
    print(f"\n找到 {len(results)} 个匹配技能:")
    for skill in results:
        print(f"  → {skill['name']} - {skill['description']}")

    # 自动安装：当只有一个匹配结果且启用 --install 时
    if auto_install and len(results) == 1:
        skill_name = results[0]["name"]
        skill_path = cache_manager.get_skill_path(skill_name)
        results = installer.install(skill_name, skill_path)
        if all(results.values()):
            print(f"\n[OK] 已安装 {skill_name}")
        else:
            print(f"\n[X] 安装失败")
        return 0

    return 0


def cmd_install(ui: UI, installer: Installer, cache_manager: CacheManager,
                search_engine: SearchEngine, skill_names: list) -> int:
    """安装指定技能"""
    success_count = 0
    failed_skills = []

    for skill_name in skill_names:
        skill_path = cache_manager.get_skill_path(skill_name)

        # 精确匹配失败，尝试模糊搜索
        if not skill_path:
            fuzzy_results = search_engine.search(skill_name)
            if len(fuzzy_results) == 1:
                # 唯一匹配，直接使用
                matched = fuzzy_results[0]
                print(f"未找到精确匹配 '{skill_name}'，使用: {matched['name']}")
                skill_name = matched['name']
                skill_path = cache_manager.get_skill_path(skill_name)
            elif len(fuzzy_results) > 1:
                print(f"未找到精确匹配 '{skill_name}'，找到多个相关技能:")
                for r in fuzzy_results:
                    print(f"  - {r['name']}")
                print(f"请使用完整技能名称安装")
                failed_skills.append(skill_name)
                continue
            else:
                ui.show_error(f"技能不存在: {skill_name}")
                failed_skills.append(skill_name)
                continue

        results = installer.install(skill_name, skill_path)
        if all(results.values()):
            success_count += 1
        else:
            failed_skills.append(skill_name)

    print()
    ui.show_info(f"已安装 {success_count}/{len(skill_names)} 个技能")
    if failed_skills:
        ui.show_error(f"失败的技能: {', '.join(failed_skills)}")

    return 0 if success_count == len(skill_names) else 1


def cmd_install_all(ui: UI, installer: Installer, cache_manager: CacheManager,
                    search_engine: SearchEngine, skills: list) -> int:
    """安装所有技能"""
    skill_names = [s["name"] for s in skills]
    return cmd_install(ui, installer, cache_manager, search_engine, skill_names)


def cmd_interactive_menu(ui: UI, installer: Installer, cache_manager: CacheManager,
                         search_engine: SearchEngine, skills: list) -> int:
    """交互菜单（数字选择）"""
    while True:
        choice = ui.show_main_menu()

        if choice == "0":  # 退出
            print("\n再见！")
            return 0

        elif choice == "1":  # 列出所有技能
            selected = ui.show_skill_list(search_engine.list_all())
            if selected:
                if ui.show_install_plan(selected, installer.targets):
                    cmd_install(ui, installer, cache_manager, search_engine, selected)

        elif choice == "2":  # 搜索技能
            keyword = ui.prompt_for_search()
            if keyword:
                results = search_engine.search(keyword)
                selected = ui.show_search_results(keyword, results)
                if selected:
                    if ui.show_install_plan(selected, installer.targets):
                        cmd_install(ui, installer, cache_manager, search_engine, selected)

        elif choice == "3":  # 安装所有技能
            skill_names = [s["name"] for s in skills]
            if ui.show_install_plan(skill_names, installer.targets):
                cmd_install(ui, installer, cache_manager, search_engine, skill_names)

        elif choice == "4":  # 更新缓存
            print("\n正在更新缓存...")
            if cache_manager.force_clone():
                ui.show_success("缓存更新成功")
            else:
                ui.show_error("缓存更新失败")

        elif choice == "5":  # 网页访问方式
            ui.show_web_access_info()


def cmd_upload_list(ui: UI, cache_manager: CacheManager, config: dict) -> int:
    """列出可上传的技能"""
    from pathlib import Path
    import platform

    source_dir = Path.home() / ".claude" / "skills"
    uploader = Uploader(config)

    skills = uploader.scan_local_skills(source_dir)

    if not skills:
        print(f"扫描目录: {source_dir}")
        if platform.system() == "Windows":
            print("提示: 将技能放在 %USERPROFILE%\\.claude\\skills\\ 目录下")
        else:
            print("提示: 将技能放在 ~/.claude/skills/ 目录下")
        print("未找到可上传的技能")
        return 0

    print(f"扫描本地技能目录: {source_dir}")
    print(f"\n找到 {len(skills)} 个可上传的本地技能:")
    for skill in skills:
        print(f"  - {skill['name']}")

    return 0


def cmd_upload(ui: UI, cache_manager: CacheManager, config: dict, skill_names: list = None) -> int:
    """上传技能到远程仓库"""
    from pathlib import Path
    import shutil
    import subprocess

    # 1. 确保 Git 配置
    git_cfg = GitConfig()
    cfg = git_cfg.ensure_config()

    if not cfg:
        print("请配置 Git 用户信息:")
        email = input("邮箱 (xxx@winning.com.cn): ").strip()
        if not git_cfg.validate_email(email):
            ui.show_error("邮箱格式不正确")
            return 1
        username = email.split('@')[0]
        cfg = {"username": username, "email": email}
        git_cfg.save_config(cfg)

    print(f"[OK] 用户: {cfg['username']} <{cfg['email']}>")

    # 2. 扫描技能（自动过滤云端已存在）
    source_dir = Path.home() / ".claude" / "skills"
    uploader = Uploader(config)
    skills = uploader.scan_local_skills(source_dir)

    # 3. 校验
    valid_skills = []
    for skill in skills:
        result = uploader.validate_skill(skill["path"])
        if result.valid:
            valid_skills.append(skill)
        else:
            print(f"[!]  {skill['name']} 校验失败: {', '.join(result.errors)}")

    if not valid_skills:
        print("没有可上传的技能")
        return 0

    # 4. 选择技能（命令行模式下必须指定技能名）
    if skill_names:
        selected = [s for s in valid_skills if s["name"] in skill_names]
        if not selected:
            print(f"未找到指定技能: {', '.join(skill_names)}")
            return 1
    else:
        print("请指定要上传的技能名称")
        print("可上传的技能:")
        for s in valid_skills:
            print(f"  - {s['name']}")
        return 1

    # 5. 上传
    cache_dir = uploader.cache_dir
    for skill in selected:
        print(f"\n上传 {skill['name']}...")

        # 先检查当前分支，如果已在目标 feature 分支则无需创建
        current_branch = uploader.check_current_branch(str(cache_dir))
        expected_branch = f"feature/{skill['name']}"

        if current_branch == expected_branch:
            print(f"[OK] 已在目标分支: {current_branch}")
        else:
            # 尝试创建 feature 分支
            # 如果当前在 master/main，创建 feature 分支后会自动切换
            if not uploader.create_feature_branch(str(cache_dir), skill["name"]):
                print(f"[X] 分支创建失败")
                print(f"  当前分支: {current_branch}")
                print(f"  如果在 master/main 分支，请先手动切换到其他分支")
                continue

            print(f"[OK] 已创建并切换到分支: feature/{skill['name']}")

        # 复制文件
        target_dir = cache_dir / "skills" / skill["name"]
        if target_dir.exists():
            shutil.rmtree(target_dir)
        shutil.copytree(skill["path"], target_dir)

        # 提交
        subprocess.run(["git", "add", f"skills/{skill['name']}"], cwd=cache_dir, capture_output=True)
        subprocess.run(
            ["git", "commit", "-m", f"feat: add {skill['name']} skill"],
            cwd=cache_dir,
            capture_output=True
        )

        # 推送前的安全检查
        current_branch = uploader.check_current_branch(str(cache_dir))
        if current_branch and not uploader.is_safe_branch(current_branch):
            print(f"[X] 安全检查失败")
            print(f"  当前分支: {current_branch}")
            print(f"  严禁直接推送到 master/main 分支")
            continue

        # 推送
        if uploader.push_to_remote(str(cache_dir), skill["name"]):
            print(f"[OK] 已上传 {skill['name']}")
            print(f"  分支: feature/{skill['name']}")
            repo_url = config.get('repository', {}).get('url', 'N/A')
            print(f"  仓库: {repo_url}")
            print()
            print(f"下一步: 请手动在 TFS 网页上创建 Pull Request")
            print(f"  1. 访问: {repo_url}/pullrequests")
            print(f"  2. 创建 PR: 将 feature/{skill['name']} 合并到 {config.get('repository', {}).get('branch', 'master')}")
        else:
            print(f"[X] 推送失败")
            print(f"  严禁尝试切换到 master 分支上传")

    return 0


def cmd_web(config: dict) -> int:
    """启动 Web 服务"""
    import subprocess
    from pathlib import Path

    web_dir = Path(__file__).parent.parent / "web"
    app_path = web_dir / "app.py"

    if not app_path.exists():
        print(f"[X] Web 服务文件不存在: {app_path}")
        return 1

    print("========================================")
    print("  WinAi Skills Web Service")
    print("========================================")
    print()
    print("Starting web service...")
    print()

    # 设置环境变量，传递项目根目录
    # 从 web 目录向上找到项目根目录
    project_dir = web_dir.parent.parent.parent.parent  # web -> win-find-skills -> skills -> .claude -> project
    env = os.environ.copy()
    env['PROJECT_DIR'] = str(project_dir)

    print(f"Project directory: {project_dir}")
    print(f"Install directory: {project_dir / '.claude' / 'skills'}")
    print()

    # 使用 subprocess 运行，保持前台运行
    result = subprocess.run([sys.executable, str(app_path)], cwd=web_dir, env=env)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
