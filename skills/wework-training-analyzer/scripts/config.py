"""
企业微信培训视频分析与笔记生成工具
配置模块
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from pathlib import Path


class WeworkConfig(BaseModel):
    """企业微信配置"""
    # 登录相关
    login_url: str = Field(
        default="https://work.weixin.qq.com/wework_admin/frame",
        description="企业微信管理后台登录地址"
    )
    auto_login: bool = Field(
        default=False,
        description="是否自动登录（需要配置二维码扫码）"
    )
    login_timeout: int = Field(
        default=120,
        description="登录超时时间（秒）"
    )

    # 视频提取相关
    video_download_enabled: bool = Field(
        default=True,
        description="是否启用视频下载"
    )
    video_download_dir: Path = Field(
        default=Path("./output/videos"),
        description="视频下载目录"
    )
    video_format: str = Field(
        default="mp4",
        description="视频格式"
    )

    # 内容提取相关
    extract_audio: bool = Field(
        default=True,
        description="是否提取音频用于语音识别"
    )
    whisper_model: str = Field(
        default="base",
        description="Whisper 模型大小 (tiny/base/small/medium/large)"
    )
    extract_ocr: bool = Field(
        default=True,
        description="是否启用 OCR 文字识别"
    )
    ocr_language: str = Field(
        default="chi_sim+eng",
        description="OCR 语言"
    )

    # 笔记生成相关
    ai_model: str = Field(
        default="gpt-4",
        description="AI 模型名称"
    )
    ai_api_key: Optional[str] = Field(
        default=None,
        description="AI API Key"
    )
    ai_api_base: Optional[str] = Field(
        default=None,
        description="AI API Base URL"
    )
    note_template: str = Field(
        default="standard",
        description="笔记模板类型"
    )

    # 导出相关
    export_formats: List[str] = Field(
        default=["markdown", "pdf", "word"],
        description="导出格式列表"
    )
    output_dir: Path = Field(
        default=Path("./output/notes"),
        description="笔记输出目录"
    )

    # 浏览器相关
    browser_headless: bool = Field(
        default=False,
        description="是否使用无头浏览器模式"
    )
    browser_timeout: int = Field(
        default=30000,
        description="浏览器操作超时时间（毫秒）"
    )
    user_data_dir: Optional[Path] = Field(
        default=None,
        description="浏览器用户数据目录（用于保持登录状态）"
    )


class VideoInfo(BaseModel):
    """视频信息模型"""
    url: str = Field(description="视频链接地址")
    room_id: str = Field(description="直播间ID")
    oss_vcode: Optional[str] = Field(default=None, description="OSS验证码")
    title: Optional[str] = Field(default=None, description="视频标题")
    training_theme: Optional[str] = Field(default=None, description="培训主题")
    speaker: Optional[str] = Field(default=None, description="主讲人")
    duration: Optional[int] = Field(default=None, description="时长（秒）")
    start_time: Optional[str] = Field(default=None, description="开始时间")
    download_url: Optional[str] = Field(default=None, description="下载地址")
    thumbnail: Optional[str] = Field(default=None, description="缩略图")


class TrainingNote(BaseModel):
    """培训笔记模型"""
    video_info: VideoInfo = Field(description="视频基本信息")

    # 内容概要
    content_summary: str = Field(default="", description="内容概要")
    key_points: List[str] = Field(default_factory=list, description="关键知识点")
    important_notes: List[str] = Field(default_factory=list, description="重要注意事项")

    # 时间节点
    timeline: List[dict] = Field(
        default_factory=list,
        description="关键时间节点 [{time: str, content: str}]"
    )

    # 附加资源
    additional_resources: List[str] = Field(
        default_factory=list,
        description="附加学习资源链接"
    )

    # 元数据
    created_at: str = Field(default="", description="生成时间")
    generated_by: str = Field(default="wework-training-analyzer", description="生成工具")


# 默认配置实例
default_config = WeworkConfig()