"""
浏览器自动化模块
使用 Playwright 实现企业微信登录和页面操作
"""

import asyncio
import sys
import os
import time
from pathlib import Path
from typing import Optional, Dict, Any, List
from playwright.async_api import async_playwright, Page, Browser, BrowserContext
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

# 支持独立运行
_parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)

from config import WeworkConfig, VideoInfo

console = Console()


class WeworkBrowser:
    """企业微信浏览器自动化类"""

    def __init__(self, config: WeworkConfig):
        self.config = config
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self._is_logged_in = False

    async def start(self) -> None:
        """启动浏览器"""
        console.print("[cyan]启动浏览器...[/cyan]")

        playwright = await async_playwright().start()

        # 配置浏览器启动参数
        launch_options = {
            "headless": self.config.browser_headless,
            "timeout": self.config.browser_timeout,
        }

        # 如果配置了用户数据目录，用于保持登录状态
        if self.config.user_data_dir:
            self.context = await playwright.chromium.launch_persistent_context(
                user_data_dir=str(self.config.user_data_dir),
                **launch_options
            )
            self.browser = self.context.browser
        else:
            self.browser = await playwright.chromium.launch(**launch_options)
            self.context = await self.browser.new_context()

        self.page = await self.context.new_page()
        console.print("[green]浏览器启动成功[/green]")

    async def close(self) -> None:
        """关闭浏览器"""
        if self.browser:
            await self.browser.close()
            console.print("[cyan]浏览器已关闭[/cyan]")

    async def login(self) -> bool:
        """
        登录企业微信

        Returns:
            是否登录成功
        """
        if not self.page:
            await self.start()

        console.print("[cyan]正在访问企业微信登录页面...[/cyan]")
        await self.page.goto(self.config.login_url)

        # 检查是否已经登录
        if await self._check_login_status():
            console.print("[green]已检测到登录状态，无需重新登录[/green]")
            self._is_logged_in = True
            return True

        # 等待用户扫码登录
        console.print("[yellow]请在浏览器中扫码登录企业微信[/yellow]")
        console.print(f"[yellow]等待时间: {self.config.login_timeout}秒[/yellow]")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("等待登录...", total=None)

            start_time = time.time()
            while time.time() - start_time < self.config.login_timeout:
                if await self._check_login_status():
                    progress.update(task, description="登录成功!")
                    self._is_logged_in = True
                    return True
                await asyncio.sleep(2)

            progress.update(task, description="登录超时")
            return False

    async def _check_login_status(self) -> bool:
        """检查是否已登录"""
        try:
            # 检查页面URL或元素来判断登录状态
            current_url = self.page.url
            # 登录成功后会跳转到管理后台
            if "wework_admin" in current_url and "login" not in current_url:
                return True

            # 检查是否有用户信息元素
            user_element = await self.page.query_selector(".user-info, .avatar")
            if user_element:
                return True

            return False
        except Exception:
            return False

    async def access_video_page(self, video_info: VideoInfo) -> bool:
        """
        访问视频页面

        Args:
            video_info: 视频信息

        Returns:
            是否成功访问
        """
        if not self._is_logged_in:
            console.print("[red]请先登录企业微信[/red]")
            return False

        console.print(f"[cyan]正在访问视频页面: {video_info.url}[/cyan]")
        await self.page.goto(video_info.url)

        # 等待视频加载
        await self.page.wait_for_load_state("networkidle")

        # 检查视频是否可播放
        video_element = await self.page.query_selector("video")
        if video_element:
            console.print("[green]视频页面加载成功[/green]")
            return True

        console.print("[yellow]未找到视频元素，可能需要等待[/yellow]")
        await asyncio.sleep(5)
        return True

    async def extract_page_info(self) -> Dict[str, Any]:
        """
        提取页面信息

        Returns:
            页面信息字典
        """
        info = {}

        try:
            # 提取标题
            title_element = await self.page.query_selector("h1, .title, .video-title")
            if title_element:
                info["title"] = await title_element.inner_text()

            # 提取主讲人
            speaker_element = await self.page.query_selector(".speaker, .author, .presenter")
            if speaker_element:
                info["speaker"] = await speaker_element.inner_text()

            # 提取时长
            duration_element = await self.page.query_selector(".duration, .time")
            if duration_element:
                info["duration_text"] = await duration_element.inner_text()

            # 提取视频源地址
            video_element = await self.page.query_selector("video")
            if video_element:
                info["video_src"] = await video_element.get_attribute("src")

                # 获取视频的所有源
                sources = await video_element.query_selector_all("source")
                if sources:
                    info["video_sources"] = []
                    for source in sources:
                        src = await source.get_attribute("src")
                        type_ = await source.get_attribute("type")
                        info["video_sources"].append({"src": src, "type": type_})

            # 提取页面描述
            desc_element = await self.page.query_selector(".description, .summary, .intro")
            if desc_element:
                info["description"] = await desc_element.inner_text()

            # 提取时间信息
            time_element = await self.page.query_selector(".start-time, .live-time")
            if time_element:
                info["start_time"] = await time_element.inner_text()

        except Exception as e:
            console.print(f"[red]提取页面信息出错: {e}[/red]")

        return info

    async def download_video(self, video_url: str, save_path: Path) -> bool:
        """
        下载视频

        Args:
            video_url: 视频URL
            save_path: 保存路径

        Returns:
            是否下载成功
        """
        console.print(f"[cyan]正在下载视频: {video_url}[/cyan]")

        try:
            # 使用浏览器的下载功能
            # 或者直接请求视频URL（如果已登录，cookie会自动携带）

            # 获取cookies
            cookies = await self.context.cookies()

            # 这里简化处理，实际可能需要处理重定向和认证
            # 使用 playwright 的下载功能更可靠

            async with self.page.expect_download() as download_info:
                # 触发下载（如果页面有下载按钮）
                download_button = await self.page.query_selector(".download, .download-btn")
                if download_button:
                    await download_button.click()
                    download = await download_info.value
                    await download.save_as(save_path)
                    console.print(f"[green]视频已保存到: {save_path}[/green]")
                    return True

            console.print("[yellow]页面无下载按钮，尝试直接获取视频源[/yellow]")
            # 如果没有下载按钮，尝试直接获取视频源URL并下载
            return await self._download_video_direct(video_url, save_path, cookies)

        except Exception as e:
            console.print(f"[red]下载视频出错: {e}[/red]")
            return False

    async def _download_video_direct(
        self, video_url: str, save_path: Path, cookies: List[Dict]
    ) -> bool:
        """直接下载视频"""
        import aiohttp

        cookie_str = "; ".join([f"{c['name']}={c['value']}" for c in cookies])

        headers = {
            "Cookie": cookie_str,
            "Referer": self.page.url,
            "User-Agent": await self.page.evaluate("navigator.userAgent"),
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(video_url, headers=headers) as response:
                    if response.status == 200:
                        save_path.parent.mkdir(parents=True, exist_ok=True)
                        with open(save_path, "wb") as f:
                            while chunk := await response.content.read(1024 * 1024):
                                f.write(chunk)
                        console.print(f"[green]视频下载完成[/green]")
                        return True
                    else:
                        console.print(f"[red]下载失败: HTTP {response.status}[/red]")
                        return False
        except Exception as e:
            console.print(f"[red]下载出错: {e}[/red]")
            return False

    async def capture_screenshots(
        self, interval: int = 30, output_dir: Path = None
    ) -> List[Path]:
        """
        截取视频播放过程中的截图

        Args:
            interval: 截图间隔（秒）
            output_dir: 输出目录

        Returns:
            截图路径列表
        """
        if output_dir is None:
            output_dir = Path("./output/screenshots")

        output_dir.mkdir(parents=True, exist_ok=True)
        screenshots = []

        console.print(f"[cyan]开始截取视频截图，间隔: {interval}秒[/cyan]")

        # 获取视频时长
        video_element = await self.page.query_selector("video")
        if not video_element:
            console.print("[red]未找到视频元素[/red]")
            return screenshots

        duration = await video_element.evaluate("v => v.duration")

        # 播放视频并截图
        await video_element.evaluate("v => v.play()")

        current_time = 0
        while current_time < duration:
            await video_element.evaluate(f"v => v.currentTime = {current_time}")
            await asyncio.sleep(1)  # 等待视频帧加载

            screenshot_path = output_dir / f"screenshot_{current_time:.0f}s.png"
            await self.page.screenshot(path=str(screenshot_path))
            screenshots.append(screenshot_path)

            console.print(f"[green]截图保存: {screenshot_path}[/green]")
            current_time += interval

        return screenshots


async def create_browser(config: WeworkConfig) -> WeworkBrowser:
    """创建浏览器实例"""
    browser = WeworkBrowser(config)
    await browser.start()
    return browser