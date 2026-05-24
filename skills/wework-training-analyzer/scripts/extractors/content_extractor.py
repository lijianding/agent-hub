"""
视频内容提取模块
从视频中提取关键内容，包括语音识别和OCR
"""

import sys
import os
import subprocess
import tempfile
from pathlib import Path
from typing import List, Dict, Any, Optional
from rich.console import Console

# 支持独立运行
_parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)

from config import WeworkConfig

console = Console()


class ContentExtractor:
    """视频内容提取器"""

    def __init__(self, config: WeworkConfig):
        self.config = config

    def extract_audio(self, video_path: Path) -> Optional[Path]:
        """
        从视频中提取音频

        Args:
            video_path: 视频文件路径

        Returns:
            音频文件路径
        """
        audio_path = video_path.with_suffix(".wav")

        console.print(f"[cyan]正在提取音频: {video_path}[/cyan]")

        try:
            # 使用 ffmpeg 提取音频
            cmd = [
                "ffmpeg",
                "-i", str(video_path),
                "-vn",  # 不包含视频
                "-acodec", "pcm_s16le",  # WAV格式
                "-ar", "16000",  # 16kHz采样率
                "-ac", "1",  # 单声道
                "-y",  # 覆盖输出文件
                str(audio_path)
            ]

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                console.print(f"[green]音频提取成功: {audio_path}[/green]")
                return audio_path
            else:
                console.print(f"[red]音频提取失败: {result.stderr}[/red]")
                return None

        except FileNotFoundError:
            console.print("[red]未找到 ffmpeg，请先安装[/red]")
            return None
        except Exception as e:
            console.print(f"[red]提取音频出错: {e}[/red]")
            return None

    def transcribe_audio(self, audio_path: Path) -> List[Dict[str, Any]]:
        """
        使用 Whisper 进行语音识别

        Args:
            audio_path: 音频文件路径

        Returns:
            转录结果列表 [{start: float, end: float, text: str}]
        """
        console.print(f"[cyan]正在进行语音识别...[/cyan]")
        console.print(f"[cyan]使用模型: {self.config.whisper_model}[/cyan]")

        try:
            import whisper

            # 加载模型
            model = whisper.load_model(self.config.whisper_model)

            # 转录音频
            result = model.transcribe(str(audio_path), language="zh")

            # 格式化结果
            segments = []
            for segment in result["segments"]:
                segments.append({
                    "start": segment["start"],
                    "end": segment["end"],
                    "text": segment["text"].strip()
                })

            console.print(f"[green]语音识别完成，共 {len(segments)} 个片段[/green]")
            return segments

        except ImportError:
            console.print("[red]未安装 whisper，请运行 pip install whisper[/red]")
            return []
        except Exception as e:
            console.print(f"[red]语音识别出错: {e}[/red]")
            return []

    def ocr_screenshots(
        self, screenshot_paths: List[Path]
    ) -> List[Dict[str, Any]]:
        """
        对截图进行 OCR 文字识别

        Args:
            screenshot_paths: 截图路径列表

        Returns:
            OCR 结果列表
        """
        if not self.config.extract_ocr:
            console.print("[yellow]OCR 功能未启用[/yellow]")
            return []

        console.print(f"[cyan]正在进行 OCR 识别，共 {len(screenshot_paths)} 张图片[/cyan]")

        try:
            import pytesseract
            from PIL import Image

            results = []
            for path in screenshot_paths:
                image = Image.open(path)
                text = pytesseract.image_to_string(
                    image,
                    lang=self.config.ocr_language
                )

                results.append({
                    "image_path": str(path),
                    "text": text.strip(),
                    "timestamp": self._extract_timestamp_from_path(path)
                })

            console.print(f"[green]OCR 识别完成[/green]")
            return results

        except ImportError:
            console.print("[red]未安装 pytesseract，请运行 pip install pytesseract[/red]")
            return []
        except Exception as e:
            console.print(f"[red]OCR 识别出错: {e}[/red]")
            return []

    def _extract_timestamp_from_path(self, path: Path) -> float:
        """从路径中提取时间戳"""
        # 假设截图命名格式为 screenshot_XXs.png
        name = path.stem
        try:
            time_str = name.split("_")[1].replace("s", "")
            return float(time_str)
        except (IndexError, ValueError):
            return 0.0

    def combine_content(
        self,
        transcription: List[Dict],
        ocr_results: List[Dict]
    ) -> str:
        """
        合并语音转录和OCR结果

        Args:
            transcription: 语音转录结果
            ocr_results: OCR 结果

        Returns:
            合并后的完整文本
        """
        # 将转录结果合并为时间顺序文本
        full_text_parts = []

        # 按时间排序转录片段
        sorted_transcription = sorted(transcription, key=lambda x: x["start"])

        for segment in sorted_transcription:
            timestamp = self._format_timestamp(segment["start"])
            full_text_parts.append(f"[{timestamp}] {segment['text']}")

        # 添加 OCR 识别的重要文字（PPT 内容等）
        if ocr_results:
            full_text_parts.append("\n--- PPT/屏幕内容 ---")
            for ocr in ocr_results:
                if ocr["text"]:  # 只添加有内容的
                    timestamp = self._format_timestamp(ocr["timestamp"])
                    full_text_parts.append(f"[{timestamp}] {ocr['text']}")

        return "\n".join(full_text_parts)

    def _format_timestamp(self, seconds: float) -> str:
        """格式化时间戳"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}"

    def extract_key_frames(self, video_path: Path) -> List[Path]:
        """
        提取视频关键帧

        Args:
            video_path: 视频路径

        Returns:
            关键帧路径列表
        """
        output_dir = video_path.parent / "frames"
        output_dir.mkdir(parents=True, exist_ok=True)

        console.print("[cyan]正在提取关键帧...[/cyan]")

        try:
            import cv2

            cap = cv2.VideoCapture(str(video_path))
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            # 每5秒提取一帧
            interval = int(fps * 5)
            frame_paths = []

            frame_count = 0
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                if frame_count % interval == 0:
                    frame_path = output_dir / f"frame_{frame_count // fps:.0f}s.jpg"
                    cv2.imwrite(str(frame_path), frame)
                    frame_paths.append(frame_path)

                frame_count += 1

            cap.release()
            console.print(f"[green]关键帧提取完成，共 {len(frame_paths)} 帧[/green]")
            return frame_paths

        except ImportError:
            console.print("[red]未安装 opencv-python[/red]")
            return []
        except Exception as e:
            console.print(f"[red]关键帧提取出错: {e}[/red]")
            return []


def extract_video_content(
    config: WeworkConfig,
    video_path: Path
) -> Dict[str, Any]:
    """
    提取视频内容的快捷函数

    Args:
        config: 配置
        video_path: 视频路径

    Returns:
        提取结果
    """
    extractor = ContentExtractor(config)

    result = {
        "transcription": [],
        "ocr_results": [],
        "full_text": "",
        "key_frames": []
    }

    # 提取音频
    if config.extract_audio:
        audio_path = extractor.extract_audio(video_path)
        if audio_path:
            # 语音识别
            result["transcription"] = extractor.transcribe_audio(audio_path)

    # 提取关键帧
    result["key_frames"] = extractor.extract_key_frames(video_path)

    # OCR 识别
    if config.extract_ocr and result["key_frames"]:
        result["ocr_results"] = extractor.ocr_screenshots(result["key_frames"])

    # 合并内容
    result["full_text"] = extractor.combine_content(
        result["transcription"],
        result["ocr_results"]
    )

    return result