"""
链接解析模块
解析企业微信培训视频链接，提取关键参数
"""

import sys
import os
import re
from urllib.parse import urlparse, parse_qs
from typing import Optional, Dict, Any

# 支持独立运行
_parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)

from config import VideoInfo


class LinkParser:
    """企业微信链接解析器"""

    # 企业微信直播回放链接模式
    REPLAY_PATTERN = re.compile(
        r"https?://work\.weixin\.qq\.com/live/liveroom/v2/replay"
    )

    # 企业微信直播链接模式
    LIVE_PATTERN = re.compile(
        r"https?://work\.weixin\.qq\.com/live/liveroom"
    )

    # 参数提取模式
    PARAM_PATTERNS = {
        "room_id": re.compile(r"roomid=(\d+)"),
        "oss_vcode": re.compile(r"oss_vcode=([a-f0-9]+)"),
        "version": re.compile(r"version=(\d+\.\d+\.\d+\.\d+)"),
        "platform": re.compile(r"platform=(\w+)"),
        "auth": re.compile(r"last_retry_auth=(\d+)"),
    }

    def __init__(self):
        pass

    def parse(self, url: str) -> Optional[VideoInfo]:
        """
        解析企业微信视频链接

        Args:
            url: 企业微信视频链接

        Returns:
            VideoInfo 对象，如果解析失败返回 None
        """
        if not self._is_valid_url(url):
            return None

        params = self._extract_params(url)

        video_info = VideoInfo(
            url=url,
            room_id=params.get("room_id", ""),
            oss_vcode=params.get("oss_vcode"),
            title=params.get("title"),
            training_theme=params.get("training_theme"),
            speaker=params.get("speaker"),
        )

        return video_info

    def _is_valid_url(self, url: str) -> bool:
        """检查是否为有效的企业微信视频链接"""
        return bool(
            self.REPLAY_PATTERN.match(url) or
            self.LIVE_PATTERN.match(url)
        )

    def _extract_params(self, url: str) -> Dict[str, Any]:
        """
        从URL中提取参数

        Args:
            url: 视频链接

        Returns:
            参数字典
        """
        params = {}

        # 使用正则提取主要参数
        for key, pattern in self.PARAM_PATTERNS.items():
            match = pattern.search(url)
            if match:
                params[key] = match.group(1)

        # 使用 urlparse 提取其他参数
        parsed = urlparse(url)
        query_params = parse_qs(parsed.query)

        for key, values in query_params.items():
            if key not in params and values:
                params[key] = values[0]

        return params

    def get_video_type(self, url: str) -> str:
        """
        获取视频类型

        Args:
            url: 视频链接

        Returns:
            视频类型: 'replay' | 'live' | 'unknown'
        """
        if self.REPLAY_PATTERN.match(url):
            return "replay"
        elif self.LIVE_PATTERN.match(url):
            return "live"
        return "unknown"

    def build_api_url(self, video_info: VideoInfo) -> Optional[str]:
        """
        根据视频信息构建API请求URL

        Args:
            video_info: 视频信息

        Returns:
            API URL
        """
        # 企业微信内部API（需要登录后才能访问）
        # 这里只是构建URL模板，实际请求需要在登录态下进行
        if video_info.room_id:
            return f"https://work.weixin.qq.com/cgi-bin/liveroom/get_replay_info?roomid={video_info.room_id}"
        return None


def parse_wework_link(url: str) -> Optional[VideoInfo]:
    """
    解析企业微信视频链接的快捷函数

    Args:
        url: 企业微信视频链接

    Returns:
        VideoInfo 对象
    """
    parser = LinkParser()
    return parser.parse(url)


# 测试示例
if __name__ == "__main__":
    test_url = "https://work.weixin.qq.com/live/liveroom/v2/replay?ref=playend&roomid=700571305603991651&oss_vcode=163bf79ea33289b4a60fc8ffca0cff5e65&version=5.0.7.70636&platform=mac&last_retry_auth=1776347862259"

    parser = LinkParser()
    info = parser.parse(test_url)

    if info:
        print(f"视频类型: {parser.get_video_type(test_url)}")
        print(f"房间ID: {info.room_id}")
        print(f"OSS验证码: {info.oss_vcode}")
        print(f"平台: {parser._extract_params(test_url).get('platform')}")
        print(f"API URL: {parser.build_api_url(info)}")
    else:
        print("链接解析失败")