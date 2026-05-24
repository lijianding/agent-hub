# .claude/skills/git-clone/scripts/main.py
"""Git Clone Skill 主入口 - 独立版本。"""

import sys
import argparse
from pathlib import Path

# 从 scripts 目录直接导入（不需要项目模块）
from config_manager import GitCloneConfigManager
from git_manager import GitCloneManager


def print_success(msg: str):
    """打印成功消息。"""
    print(f"✅ {msg}")


def print_error(msg: str):
    """打印错误消息。"""
    print(f"❌ {msg}")


def print_info(msg: str):
    """打印信息消息。"""
    print(f"ℹ️  {msg}")


def print_header(msg: str):
    """打印标题。"""
    print(f"\n{'='*60}")
    print(f"  {msg}")
    print(f"{'='*60}\n")


def ensure_config(interactive: bool = True, args_username: str = None, args_password: str = None):
    """确保配置存在。

    Args:
        interactive: 是否交互式收集凭据
        args_username: 命令行传入的用户名
        args_password: 命令行传入的密码

    Returns:
        (是否成功, 用户名, 密码)
    """
    import os
    config = GitCloneConfigManager()

    # 优先级1: 命令行参数（最高优先级）
    if args_username and args_password:
        return True, args_username, args_password

    # 优先级2: 环境变量
    env_username = os.environ.get("GIT_CLONE_USERNAME")
    env_password = os.environ.get("GIT_CLONE_PASSWORD")

    if env_username and env_password:
        # 环境变量存在，检查配置文件是否存在
        if not config.config_path.exists():
            # 配置文件不存在，自动保存环境变量中的凭据
            config.save_credentials(env_username, env_password, encrypt=False)
            print_info(f"已自动保存配置到 {config.config_path}")
        return True, env_username, env_password

    # 优先级3: 配置文件
    if config.has_config():
        return True, config.get_username(), config.get_password_for_auth()

    if not interactive:
        return False, None, None

    print_header("Git 凭据配置")
    print_info("首次使用需要配置 Git 认证信息")

    try:
        username = input("请输入 TFS 用户名: ").strip()
    except EOFError:
        print_error("无法读取输入，请使用 --username 和 --password 参数")
        print_info("示例: python3 main.py clone <url> --username 公司邮箱前缀 --password 'xxx'")
        return False, None, None

    if not username:
        print_error("用户名不能为空")
        return False, None, None

    import getpass
    try:
        password = getpass.getpass("请输入密码: ").strip()
    except EOFError:
        print_error("无法读取输入，请使用 --password 参数")
        return False, None, None

    if not password:
        print_error("密码不能为空")
        return False, None, None

    # 保存配置（编码保存）
    config.save_credentials(username, password, encrypt=True)

    print_success(f"配置已保存到 {config.config_path}")
    print_info(f"用户名: {username}")

    return True, username, password


def cmd_clone(args):
    """克隆仓库。"""
    success, username, password = ensure_config(
        interactive=True,
        args_username=getattr(args, 'username', None),
        args_password=getattr(args, 'password', None)
    )
    if not success:
        return 1

    manager = GitCloneManager()

    print_info(f"正在克隆仓库: {args.url}")

    result = manager.clone(args.url, args.branch or 'main', username, password)

    if result['success']:
        print_success("仓库克隆成功")
        print(f"  仓库名: {result['name']}")
        print(f"  分支: {result['branch']}")
        print(f"  路径: {result['path']}")
        print(f"  Commit: {result['commit'][:8]} - {result['message']}")
        return 0
    else:
        print_error(f"克隆失败: {result['error']}")
        return 1


def cmd_update(args):
    """更新仓库。"""
    ensure_config(interactive=False)
    manager = GitCloneManager()

    if args.all:
        # 更新所有仓库
        repos = manager.list_repos()
        print_info(f"正在更新 {len(repos)} 个仓库...")

        results = manager.update_all()
        success_count = sum(1 for r in results if r['success'])

        print_success(f"更新完成: {success_count}/{len(repos)} 成功")
        return 0

    # 更新指定仓库
    repo_name = args.repo
    branch = args.branch or 'main'

    print_info(f"正在更新仓库: {repo_name}/{branch}")

    result = manager.update(repo_name, branch)

    if result['success']:
        print_success("仓库更新成功")
        print(f"  仓库: {result['name']}/{result['branch']}")
        if 'old_commit' in result:
            print(f"  更新前: {result['old_commit'][:8]}")
            print(f"  更新后: {result['new_commit'][:8]} - {result['message']}")
        else:
            print(f"  Commit: {result['commit'][:8]} - {result['message']}")
        return 0
    else:
        print_error(f"更新失败: {result['error']}")
        return 1


def cmd_list(args):
    """列出仓库。"""
    manager = GitCloneManager()
    repos = manager.list_repos()

    if not repos:
        print_info("暂无已克隆的仓库")
        return 0

    print_header(f"已克隆仓库列表 (共 {len(repos)} 个)")

    # 打印表格
    print(f"{'仓库名':<25} {'分支':<20} {'Commit':<10} {'路径'}")
    print("-" * 100)

    for repo in repos:
        print(f"{repo['name']:<25} {repo['branch']:<20} {repo['commit'][:8]:<10} {repo['path']}")

    return 0


def cmd_clean(args):
    """清理仓库。"""
    manager = GitCloneManager()

    repo_name = args.repo
    branch = args.branch

    if not repo_name:
        # 列出可清理的仓库
        repos = manager.list_repos()
        if not repos:
            print_info("暂无可清理的仓库")
            return 0

        print_header("可清理的仓库")
        for i, repo in enumerate(repos, 1):
            print(f"  {i}. {repo['name']}/{repo['branch']}")

        choice = input("\n请输入要清理的编号: ").strip()
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(repos):
                repo = repos[idx]
                repo_name = repo['name']
                branch = repo['branch']
            else:
                print_error("无效的编号")
                return 1
        except ValueError:
            print_error("请输入有效的数字")
            return 1

    # 确认清理
    confirm = input(f"确认清理 {repo_name}/{branch}? (y/N): ").strip().lower()
    if confirm != 'y':
        print_info("已取消")
        return 0

    result = manager.clean(repo_name, branch)

    if result['success']:
        size_mb = result['size'] / (1024 * 1024)
        print_success(f"清理成功，释放空间: {size_mb:.1f} MB")
        return 0
    else:
        print_error(f"清理失败: {result['error']}")
        return 1


def cmd_config(args):
    """配置命令。"""
    config = GitCloneConfigManager()

    if config.has_config():
        print_info("当前配置:")
        print(f"  用户名: {config.get_username()}")
        print(f"  配置文件: {config.config_path}")

        overwrite = input("\n是否重新配置? (y/N): ").strip().lower()
        if overwrite != 'y':
            return 0

    success, _, _ = ensure_config(interactive=True)
    return 0 if success else 1


def main():
    """主入口。"""
    parser = argparse.ArgumentParser(description='Git 仓库管理工具')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # clone 命令
    clone_parser = subparsers.add_parser('clone', help='克隆仓库')
    clone_parser.add_argument('url', help='Git 仓库 URL')
    clone_parser.add_argument('-b', '--branch', default='main', help='分支名称')
    clone_parser.add_argument('-u', '--username', help='TFS 用户名')
    clone_parser.add_argument('-p', '--password', help='TFS 密码')

    # update 命令
    update_parser = subparsers.add_parser('update', help='更新仓库')
    update_parser.add_argument('repo', nargs='?', help='仓库名')
    update_parser.add_argument('-b', '--branch', help='分支名')
    update_parser.add_argument('--all', action='store_true', help='更新所有仓库')

    # list 命令
    list_parser = subparsers.add_parser('list', help='列出仓库')

    # clean 命令
    clean_parser = subparsers.add_parser('clean', help='清理仓库')
    clean_parser.add_argument('repo', nargs='?', help='仓库名')
    clean_parser.add_argument('-b', '--branch', help='分支名')

    # config 命令
    config_parser = subparsers.add_parser('config', help='配置凭据')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    # 命令分发
    commands = {
        'clone': cmd_clone,
        'update': cmd_update,
        'list': cmd_list,
        'clean': cmd_clean,
        'config': cmd_config,
    }

    cmd_func = commands.get(args.command)
    if cmd_func:
        return cmd_func(args)
    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())
