"""
笔记生成模块
使用 AI 模型生成结构化的培训笔记
"""

import sys
import os
import json
from typing import Dict, Any, List, Optional
from rich.console import Console
from datetime import datetime

# 支持独立运行
_parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)

from config import WeworkConfig, TrainingNote, VideoInfo

console = Console()


class NoteGenerator:
    """培训笔记生成器"""

    def __init__(self, config: WeworkConfig):
        self.config = config
        self._init_ai_client()

    def _init_ai_client(self):
        """初始化 AI 客户端"""
        try:
            from openai import OpenAI

            self.client = OpenAI(
                api_key=self.config.ai_api_key,
                base_url=self.config.ai_api_base
            )
            console.print(f"[green]AI 客户端初始化成功，模型: {self.config.ai_model}[/green]")
        except ImportError:
            console.print("[red]未安装 openai 库[/red]")
            self.client = None
        except Exception as e:
            console.print(f"[red]AI 客户端初始化失败: {e}[/red]")
            self.client = None

    def generate(
        self,
        video_info: VideoInfo,
        content: Dict[str, Any],
        page_info: Dict[str, Any]
    ) -> TrainingNote:
        """
        生成培训笔记

        Args:
            video_info: 视频基本信息
            content: 提取的内容（转录+OCR）
            page_info: 页面提取的信息

        Returns:
            TrainingNote 对象
        """
        console.print("[cyan]正在生成培训笔记...[/cyan]")

        # 更新视频信息
        if page_info:
            video_info.title = page_info.get("title")
            video_info.speaker = page_info.get("speaker")
            video_info.download_url = page_info.get("video_src")
            if page_info.get("duration_text"):
                video_info.duration = self._parse_duration(page_info["duration_text"])

        # 使用 AI 分析内容
        if self.client and content.get("full_text"):
            analysis = self._ai_analyze(content["full_text"])
        else:
            analysis = self._manual_analyze(content)

        # 构建笔记对象
        note = TrainingNote(
            video_info=video_info,
            content_summary=analysis.get("summary", ""),
            key_points=analysis.get("key_points", []),
            important_notes=analysis.get("important_notes", []),
            timeline=analysis.get("timeline", []),
            additional_resources=analysis.get("resources", []),
            created_at=datetime.now().isoformat(),
        )

        console.print("[green]培训笔记生成完成[/green]")
        return note

    def _ai_analyze(self, full_text: str) -> Dict[str, Any]:
        """使用 AI 分析内容"""
        if not self.client:
            return {}

        prompt = f"""
你是一个专业的培训内容分析专家。请分析以下培训视频的转录内容，生成结构化的培训笔记。

内容：
{full_text}

请按以下格式输出（JSON格式）：
1. summary: 培训内容概要（200字以内）
2. key_points: 关键知识点列表（5-10个要点）
3. important_notes: 重要注意事项列表（3-5条）
4. timeline: 关键时间节点列表（格式：[{time: "时间点", content: "内容描述"}]）
5. resources: 附加学习资源或参考链接（如有提及）

请只输出JSON，不要添加其他内容。
"""

        try:
            response = self.client.chat.completions.create(
                model=self.config.ai_model,
                messages=[
                    {"role": "system", "content": "你是一个专业的培训内容分析专家。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000,
            )

            result_text = response.choices[0].message.content

            # 解析 JSON
            # 去除可能的 markdown 代码块标记
            if result_text.startswith("```"):
                result_text = result_text.strip()
                lines = result_text.split("\n")
                result_text = "\n".join(lines[1:-1])

            analysis = json.loads(result_text)
            return analysis

        except json.JSONDecodeError as e:
            console.print(f"[yellow]JSON 解析失败: {e}[/yellow]")
            return self._fallback_analyze(full_text)
        except Exception as e:
            console.print(f"[red]AI 分析失败: {e}[/red]")
            return self._fallback_analyze(full_text)

    def _fallback_analyze(self, full_text: str) -> Dict[str, Any]:
        """备用的简单分析方法"""
        # 简单的文本分析
        lines = full_text.split("\n")

        # 提取关键时间点
        timeline = []
        for line in lines:
            if line.startswith("[") and "]" in line:
                time_end = line.index("]")
                time_str = line[1:time_end]
                content = line[time_end + 1:].strip()
                if content:
                    timeline.append({"time": time_str, "content": content})

        # 简单摘要（取前500字）
        summary = full_text[:500] + "..." if len(full_text) > 500 else full_text

        return {
            "summary": summary,
            "key_points": [],
            "important_notes": [],
            "timeline": timeline[:20],  # 最多20个时间点
            "resources": []
        }

    def _manual_analyze(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """手动分析（无AI时使用）"""
        transcription = content.get("transcription", [])

        timeline = []
        full_text_parts = []

        for segment in transcription:
            time_str = self._format_time(segment["start"])
            text = segment.get("text", "")
            if text:
                timeline.append({"time": time_str, "content": text})
                full_text_parts.append(text)

        summary = " ".join(full_text_parts[:10])[:200]

        return {
            "summary": summary + "...",
            "key_points": [],
            "important_notes": [],
            "timeline": timeline[:30],
            "resources": []
        }

    def _parse_duration(self, duration_text: str) -> Optional[int]:
        """解析时长文本"""
        # 常见格式："1:30:00", "90:00", "1小时30分钟"
        try:
            parts = duration_text.replace("小时", ":").replace("分钟", "").split(":")
            if len(parts) == 3:
                return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
            elif len(parts) == 2:
                return int(parts[0]) * 60 + int(parts[1])
        except Exception:
            pass
        return None

    def _format_time(self, seconds: float) -> str:
        """格式化时间"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        return f"{minutes:02d}:{secs:02d}"


def generate_note(
    config: WeworkConfig,
    video_info: VideoInfo,
    content: Dict[str, Any],
    page_info: Dict[str, Any]
) -> TrainingNote:
    """生成笔记的快捷函数"""
    generator = NoteGenerator(config)
    return generator.generate(video_info, content, page_info)