"""
企业微信培训视频分析与笔记生成工具
主入口模块
"""

import asyncio
import argparse
import sys
import os
from pathlib import Path
from typing import List, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

# 添加当前目录到 Python 路径，支持独立运行
_current_dir = os.path.dirname(os.path.abspath(__file__))
if _current_dir not in sys.path:
    sys.path.insert(0, _current_dir)

from config import WeworkConfig, default_config, VideoInfo, TrainingNote
from extractors.link_parser import LinkParser
from core.browser import WeworkBrowser, create_browser
from extractors.content_extractor import ContentExtractor, extract_video_content
from generators.note_generator import NoteGenerator, generate_note
from generators.exporter import Exporter, export_note

console = Console()


class WeworkTrainingAnalyzer:
    """企业微信培训分析器主类"""

    def __init__(self, config: WeworkConfig = None):
        self.config = config or default_config
        self.link_parser = LinkParser()
        self.browser: Optional[WeworkBrowser] = None
        self.content_extractor = ContentExtractor(self.config)
        self.note_generator = NoteGenerator(self.config)
        self.exporter = Exporter(self.config)

    async def analyze_single(
        self,
        url: str,
        download_video: bool = True
    ) -> TrainingNote:
        """
        分析单个培训视频

        Args:
            url: 视频链接
            download_video: 是否下载视频

        Returns:
            培训笔记
        """
        console.print(Panel(f"[cyan]开始分析: {url}[/cyan]", title="企业微信培训分析器"))

        # 1. 解析链接
        console.print("[cyan]步骤1: 解析视频链接[/cyan]")
        video_info = self.link_parser.parse(url)
        if not video_info:
            console.print("[red]链接解析失败[/red]")
            raise ValueError("无法解析视频链接")

        console.print(f"[green]链接解析成功[/green]")
        console.print(f"  - 视频类型: {self.link_parser.get_video_type(url)}")
        console.print(f"  - 房间ID: {video_info.room_id}")

        # 2. 登录企业微信
        console.print("[cyan]步骤2: 登录企业微信[/cyan]")
        self.browser = await create_browser(self.config)

        if not await self.browser.login():
            console.print("[red]登录失败[/red]")
            await self.browser.close()
            raise RuntimeError("企业微信登录失败")

        # 3. 访问视频页面
        console.print("[cyan]步骤3: 访问视频页面[/cyan]")
        if not await self.browser.access_video_page(video_info):
            console.print("[red]视频页面访问失败[/red]")
            await self.browser.close()
            raise RuntimeError("无法访问视频页面")

        # 4. 提取页面信息
        console.print("[cyan]步骤4: 提取页面信息[/cyan]")
        page_info = await self.browser.extract_page_info()
        console.print(f"[green]页面信息提取完成[/green]")

        # 5. 下载视频（可选）
        video_path = None
        if download_video and self.config.video_download_enabled:
            console.print("[cyan]步骤5: 下载视频[/cyan]")
            if page_info.get("video_src"):
                video_path = self.config.video_download_dir / f"{video_info.room_id}.mp4"
                await self.browser.download_video(page_info["video_src"], video_path)

        # 6. 提取视频内容
        console.print("[cyan]步骤6: 提取视频内容[/cyan]")
        content = {}

        if video_path and video_path.exists():
            content = extract_video_content(self.config, video_path)
        else:
            # 如果没有下载视频，尝试截取屏幕截图
            console.print("[yellow]视频未下载，尝试截取屏幕[/yellow]")
            screenshots = await self.browser.capture_screenshots(interval=30)
            content["ocr_results"] = self.content_extractor.ocr_screenshots(screenshots)

            # 合并OCR结果
            ocr_texts = [ocr["text"] for ocr in content["ocr_results"] if ocr["text"]]
            content["full_text"] = "\n".join(ocr_texts)

        # 7. 生成笔记
        console.print("[cyan]步骤7: 生成培训笔记[/cyan]")
        note = self.note_generator.generate(video_info, content, page_info)

        # 8. 导出笔记
        console.print("[cyan]步骤8: 导出笔记[/cyan]")
        export_paths = self.exporter.export_all(note)

        # 显示导出结果
        table = Table(title="导出文件")
        table.add_column("格式", style="cyan")
        table.add_column("路径", style="green")

        for format_, path in export_paths.items():
            if path:
                table.add_row(format_, str(path))

        console.print(table)

        # 关闭浏览器
        await self.browser.close()

        console.print(Panel("[green]分析完成[/green]", title="结果"))
        return note

    async def analyze_batch(
        self,
        urls: List[str],
        download_video: bool = True
    ) -> List[TrainingNote]:
        """
        批量分析多个培训视频

        Args:
            urls: 视频链接列表
            download_video: 是否下载视频

        Returns:
            笔记列表
        """
        notes = []

        console.print(Panel(
            f"[cyan]批量分析: 共 {len(urls)} 个视频[/cyan]",
            title="企业微信培训分析器"
        ))

        for i, url in enumerate(urls, 1):
            console.print(f"\n[cyan]=== 分析第 {i}/{len(urls)} 个视频 ===[/cyan]")
            try:
                note = await self.analyze_single(url, download_video)
                notes.append(note)
            except Exception as e:
                console.print(f"[red]视频 {i} 分析失败: {e}[/red]")
                continue

        console.print(Panel(
            f"[green]批量分析完成: 成功 {len(notes)}/{len(urls)}[/green]",
            title="批量分析结果"
        ))

        return notes

    async def interactive_mode(self):
        """交互式模式"""
        console.print(Panel(
            "[cyan]企业微信培训视频分析与笔记生成工具[/cyan]\n"
            "[yellow]交互式模式[/yellow]",
            title="欢迎使用"
        ))

        while True:
            console.print("\n[cyan]请选择操作:[/cyan]")
            console.print("  1. 分析单个视频")
            console.print("  2. 批量分析多个视频")
            console.print("  3. 查看配置")
            console.print("  4. 修改配置")
            console.print("  5. 退出")

            choice = input("\n请输入选项 (1-5): ").strip()

            if choice == "1":
                url = input("请输入视频链接: ").strip()
                if url:
                    try:
                        await self.analyze_single(url)
                    except Exception as e:
                        console.print(f"[red]分析失败: {e}[/red]")

            elif choice == "2":
                console.print("[cyan]请输入视频链接（每行一个，空行结束）:[/cyan]")
                urls = []
                while True:
                    url = input().strip()
                    if not url:
                        break
                    urls.append(url)

                if urls:
                    await self.analyze_batch(urls)

            elif choice == "3":
                self._show_config()

            elif choice == "4":
                self._edit_config()

            elif choice == "5":
                console.print("[cyan]感谢使用，再见！[/cyan]")
                break

            else:
                console.print("[red]无效选项[/red]")

    def _show_config(self):
        """显示当前配置"""
        table = Table(title="当前配置")
        table.add_column("配置项", style="cyan")
        table.add_column("值", style="green")

        config_items = [
            ("浏览器无头模式", str(self.config.browser_headless)),
            ("登录超时时间", f"{self.config.login_timeout}秒"),
            ("视频下载", str(self.config.video_download_enabled)),
            ("视频下载目录", str(self.config.video_download_dir)),
            ("音频提取", str(self.config.extract_audio)),
            ("Whisper模型", self.config.whisper_model),
            ("OCR识别", str(self.config.extract_ocr)),
            ("AI模型", self.config.ai_model),
            ("导出格式", ", ".join(self.config.export_formats)),
            ("输出目录", str(self.config.output_dir)),
        ]

        for item, value in config_items:
            table.add_row(item, value)

        console.print(table)

    def _edit_config(self):
        """编辑配置"""
        console.print("[yellow]配置编辑功能开发中...[/yellow]")


async def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="企业微信培训视频分析与笔记生成工具"
    )

    parser.add_argument(
        "url",
        nargs="?",
        help="培训视频链接"
    )

    parser.add_argument(
        "-f", "--file",
        help="包含多个视频链接的文件"
    )

    parser.add_argument(
        "-i", "--interactive",
        action="store_true",
        help="交互式模式"
    )

    parser.add_argument(
        "--no-download",
        action="store_true",
        help="不下载视频文件"
    )

    parser.add_argument(
        "--headless",
        action="store_true",
        help="使用无头浏览器模式"
    )

    parser.add_argument(
        "-o", "--output",
        help="输出目录"
    )

    parser.add_argument(
        "--formats",
        default="markdown,pdf,word",
        help="导出格式 (逗号分隔)"
    )

    args = parser.parse_args()

    # 创建配置
    config = WeworkConfig(
        browser_headless=args.headless,
        video_download_enabled=not args.no_download,
        export_formats=args.formats.split(","),
    )

    if args.output:
        config.output_dir = Path(args.output)

    analyzer = WeworkTrainingAnalyzer(config)

    try:
        if args.interactive:
            await analyzer.interactive_mode()

        elif args.file:
            urls = []
            with open(args.file, "r") as f:
                for line in f:
                    url = line.strip()
                    if url and not url.startswith("#"):
                        urls.append(url)
            await analyzer.analyze_batch(urls)

        elif args.url:
            await analyzer.analyze_single(args.url)

        else:
            # 无参数时进入交互模式
            await analyzer.interactive_mode()

    except KeyboardInterrupt:
        console.print("\n[yellow]用户中断[/yellow]")
    except Exception as e:
        console.print(f"[red]程序出错: {e}[/red]")
        raise


if __name__ == "__main__":
    asyncio.run(main())