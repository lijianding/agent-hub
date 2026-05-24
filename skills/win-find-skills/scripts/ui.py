# -*- coding: utf-8 -*-
"""交互界面"""

import sys
import platform
from pathlib import Path
from typing import List, Dict, Optional

# 平台检测
IS_WINDOWS = platform.system() == "Windows"

# 只在非 Windows 系统导入 Unix 专用模块
if not IS_WINDOWS:
    import tty
    import termios


class UI:
    """交互界面"""

    @staticmethod
    def _get_key() -> str:
        """读取单个按键（支持箭头键）"""
        if not sys.stdin.isatty():
            return ""

        if IS_WINDOWS:
            # Windows 平台使用 msvcrt
            try:
                import msvcrt
                ch = msvcrt.getch()
                if ch == b'\xe0':  # Windows 箭头键前缀
                    ch = msvcrt.getch()
                    if ch == b'H':  # 上箭头
                        return "\x1b[A"
                    elif ch == b'P':  # 下箭头
                        return "\x1b[B"
                if ch == b'\x03':  # Ctrl+C
                    return "\x03"
                if ch == b'\r':  # 回车
                    return "\r"
                if ch == b' ':  # 空格
                    return " "
                return ch.decode('utf-8', errors='ignore')
            except Exception:
                return ""
        else:
            # Unix/Linux 平台
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                ch = sys.stdin.read(1)
                if ch == "\x1b":  # ESC sequence
                    ch += sys.stdin.read(2)
                return ch
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    def select_menu(self, options: List[str], title: str = "请选择:") -> int:
        """
        交互式选择菜单

        Args:
            options: 选项列表
            title: 标题

        Returns:
            选中的索引
        """
        if not sys.stdin.isatty():
            # 非交互模式，返回第一个选项
            print(f"\n{title}")
            for i, opt in enumerate(options):
                print(f"  [{i + 1}] {opt}")
            return 0

        current = 0
        while True:
            # 清屏并显示菜单
            sys.stdout.write("\033[H\033[J")
            print(f"\n{title}\n")
            for i, opt in enumerate(options):
                prefix = " > " if i == current else "   "
                print(f"{prefix}{opt}")
            print("\n使用 ↑↓ 选择，回车确认")

            key = self._get_key()
            if key == "\x1b[A":  # Up arrow
                current = (current - 1) % len(options)
            elif key == "\x1b[B":  # Down arrow
                current = (current + 1) % len(options)
            elif key == "\r" or key == "\n":  # Enter
                return current
            elif key == "\x03":  # Ctrl+C
                raise KeyboardInterrupt()

    def select_skills(self, skills: List[Dict], title: str = "选择要安装的技能:") -> List[str]:
        """
        交互式多选技能

        Args:
            skills: 技能列表
            title: 标题

        Returns:
            选中的技能名称列表
        """
        if not sys.stdin.isatty():
            # 非交互模式，返回空列表
            print(f"\n{title}")
            for i, skill in enumerate(skills):
                print(f"  [{i + 1}] {skill['name']} - {skill['description']}")
            return []

        selected = set()
        current = 0
        while True:
            # 清屏并显示菜单
            sys.stdout.write("\033[H\033[J")
            print(f"\n{title} (空格选择，回车确认)\n")

            for i, skill in enumerate(skills):
                tags_str = ", ".join(skill.get("tags", []))
                checkbox = "[x]" if i in selected else "[ ]"
                cursor = " > " if i == current else "   "
                print(f"{cursor}{checkbox} {skill['name']}")
                print(f"       {skill['description']}")
                if tags_str:
                    print(f"       标签: {tags_str}")
                print()

            print("使用 ↑↓ 导航，空格选择/取消，回车确认")

            key = self._get_key()
            if key == "\x1b[A":  # Up arrow
                current = (current - 1) % len(skills)
            elif key == "\x1b[B":  # Down arrow
                current = (current + 1) % len(skills)
            elif key == " ":  # Space
                if current in selected:
                    selected.remove(current)
                else:
                    selected.add(current)
            elif key == "\r" or key == "\n":  # Enter
                return [skills[i]["name"] for i in selected]
            elif key == "\x03":  # Ctrl+C
                raise KeyboardInterrupt()

    def show_main_menu(self) -> str:
        """
        显示主菜单

        Returns:
            用户选择
        """
        print("\n" + "=" * 50)
        print("WinAi Skills 安装工具")
        print("=" * 50)
        print()
        print("请选择操作:")
        print("  1. 列出所有技能")
        print("  2. 搜索技能")
        print("  3. 安装所有技能")
        print("  4. 更新本地缓存")
        print("  5. 网页访问方式")
        print("  0. 退出")
        print()

        try:
            return input("请输入选项 [0-4]: ").strip()
        except EOFError:
            # 非交互式环境
            return "0"

    def show_skill_list(self, skills: List[Dict]) -> List[str]:
        """
        显示技能列表并多选

        Args:
            skills: 技能信息列表

        Returns:
            选中的技能名称列表
        """
        if not skills:
            print("没有找到技能")
            return []

        print(f"\n找到 {len(skills)} 个技能:")
        print()

        for i, skill in enumerate(skills, 1):
            tags_str = ", ".join(skill.get("tags", []))
            print(f"  {i}. {skill['name']} - {skill['description']}")
            if tags_str:
                print(f"     标签: {tags_str}")

        print()
        try:
            input_str = input("选择要安装的技能 (多个用空格或逗号分隔，all=全部): ").strip()
        except EOFError:
            # 非交互式环境，返回空列表
            return []

        if input_str.lower() == "all":
            return [s["name"] for s in skills]

        # 解析输入
        selected = []
        for item in input_str.replace(",", " ").split():
            try:
                idx = int(item) - 1
                if 0 <= idx < len(skills):
                    selected.append(skills[idx]["name"])
            except ValueError:
                # 不是数字，可能是技能名称
                for skill in skills:
                    if skill["name"] == item:
                        selected.append(skill["name"])
                        break

        return selected

    def show_install_plan(self, skill_names: List[str], targets: List) -> bool:
        """
        显示安装计划并确认

        Args:
            skill_names: 技能名称列表
            targets: 目标目录列表

        Returns:
            用户是否确认
        """
        print("\n安装计划:")
        print(f"  技能: {', '.join(skill_names)}")
        print("  目标:")

        for target in targets:
            exists = "[OK]" if Path(target["path"]).exists() else "[X]"
            mode_name = "复制" if target["mode"] == "copy" else "链接"
            print(f"    {exists} {target['name']}: {target['path']} ({mode_name})")

        print()
        try:
            response = input("确认安装? [y/N]: ").strip().lower()
            return response in ("y", "yes")
        except EOFError:
            # 非交互式环境，默认不确认
            return False

    def show_search_results(self, keyword: str, results: List[Dict]) -> List[str]:
        """
        显示搜索结果

        Args:
            keyword: 搜索关键词
            results: 搜索结果

        Returns:
            选中的技能名称列表
        """
        if not results:
            print(f"\n未找到匹配 '{keyword}' 的技能")
            return []

        print(f"\n找到 {len(results)} 个匹配 '{keyword}' 的技能:")
        return self.show_skill_list(results)

    def prompt_for_search(self) -> Optional[str]:
        """
        提示输入搜索关键词

        Returns:
            搜索关键词，取消返回 None
        """
        print()
        try:
            keyword = input("请输入搜索关键词 (多个用逗号分隔，留空取消): ").strip()
            return keyword if keyword else None
        except EOFError:
            # 非交互式环境
            return None

    def show_success(self, message: str):
        """显示成功消息"""
        print(f"[OK] {message}")

    def show_error(self, message: str):
        """显示错误消息"""
        print(f"[X] {message}")

    def show_warning(self, message: str):
        """显示警告消息"""
        print(f"[!]  {message}")

    def show_info(self, message: str):
        """显示信息"""
        print(f"  {message}")

    def show_web_access_info(self):
        """显示网页版访问信息"""
        print()
        print("💻 网页版访问方式：")
        print()
        print("  启动命令：win-find-skills --web")
        print("  访问地址：http://localhost:5678")
        print()
        print("  网页版功能：")
        print("    • 可视化搜索技能")
        print("    • 查看技能详情")
        print("    • 一键安装到项目目录")
        print("    • 实时显示安装状态")
        print()

