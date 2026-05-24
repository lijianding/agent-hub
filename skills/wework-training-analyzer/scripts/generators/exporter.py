"""
导出模块
将培训笔记导出为 Markdown、PDF 和 Word 格式
"""

import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from rich.console import Console

# 支持独立运行
_parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)

from config import WeworkConfig, TrainingNote

console = Console()


class Exporter:
    """笔记导出器"""

    def __init__(self, config: WeworkConfig):
        self.config = config
        self.output_dir = config.output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_all(self, note: TrainingNote) -> Dict[str, Path]:
        """
        导出所有格式

        Args:
            note: 培训笔记

        Returns:
            导出文件路径字典
        """
        result = {}

        for format_ in self.config.export_formats:
            if format_ == "markdown":
                result["markdown"] = self.export_markdown(note)
            elif format_ == "pdf":
                result["pdf"] = self.export_pdf(note)
            elif format_ == "word":
                result["word"] = self.export_word(note)

        return result

    def export_markdown(self, note: TrainingNote) -> Path:
        """导出为 Markdown 格式"""
        filename = self._generate_filename(note, "md")
        filepath = self.output_dir / filename

        content = self._build_markdown_content(note)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        console.print(f"[green]Markdown 文件已保存: {filepath}[/green]")
        return filepath

    def _build_markdown_content(self, note: TrainingNote) -> str:
        """构建 Markdown 内容"""
        lines = []

        # 标题
        title = note.video_info.title or "企业微信培训笔记"
        lines.append(f"# {title}")
        lines.append("")
        lines.append(f"> 生成时间: {note.created_at}")
        lines.append(f"> 生成工具: {note.generated_by}")
        lines.append("")

        # 基本信息
        lines.append("## 基本信息")
        lines.append("")
        lines.append(f"| 项目 | 内容 |")
        lines.append(f"| --- | --- |")
        lines.append(f"| 原视频地址 | {note.video_info.url} |")

        if note.video_info.room_id:
            lines.append(f"| 直播间ID | {note.video_info.room_id} |")

        if note.video_info.speaker:
            lines.append(f"| 主讲人 | {note.video_info.speaker} |")

        if note.video_info.duration:
            duration_str = self._format_duration(note.video_info.duration)
            lines.append(f"| 视频时长 | {duration_str} |")

        if note.video_info.download_url:
            lines.append(f"| 视频下载地址 | {note.video_info.download_url} |")

        lines.append("")

        # 内容概要
        if note.content_summary:
            lines.append("## 内容概要")
            lines.append("")
            lines.append(note.content_summary)
            lines.append("")

        # 关键知识点
        if note.key_points:
            lines.append("## 关键知识点")
            lines.append("")
            for i, point in enumerate(note.key_points, 1):
                lines.append(f"{i}. {point}")
            lines.append("")

        # 重要注意事项
        if note.important_notes:
            lines.append("## 重要注意事项")
            lines.append("")
            for i, note_item in enumerate(note.important_notes, 1):
                lines.append(f"- {note_item}")
            lines.append("")

        # 关键时间节点
        if note.timeline:
            lines.append("## 关键时间节点")
            lines.append("")
            lines.append("| 时间 | 内容 |")
            lines.append("| --- | --- |")
            for item in note.timeline:
                lines.append(f"| {item.get('time', '')} | {item.get('content', '')} |")
            lines.append("")

        # 附加学习资源
        if note.additional_resources:
            lines.append("## 附加学习资源")
            lines.append("")
            for resource in note.additional_resources:
                lines.append(f"- {resource}")
            lines.append("")

        return "\n".join(lines)

    def export_pdf(self, note: TrainingNote) -> Optional[Path]:
        """导出为 PDF 格式"""
        filename = self._generate_filename(note, "pdf")
        filepath = self.output_dir / filename

        try:
            # 先生成 Markdown，然后转换为 PDF
            md_path = self.export_markdown(note)

            # 使用 pdfkit 或其他工具转换
            try:
                import pdfkit

                options = {
                    'encoding': 'UTF-8',
                    'enable-local-file-access': None
                }

                pdfkit.from_file(str(md_path), str(filepath), options=options)
                console.print(f"[green]PDF 文件已保存: {filepath}[/green]")
                return filepath

            except ImportError:
                console.print("[yellow]未安装 pdfkit，尝试使用其他方法[/yellow]")

                # 使用 pypandoc 或其他方法
                try:
                    import pypandoc
                    pypandoc.convert_file(
                        str(md_path),
                        'pdf',
                        outputfile=str(filepath),
                        extra_args=['--pdf-engine=xelatex', '-V', 'CJKmainfont=SimSun']
                    )
                    console.print(f"[green]PDF 文件已保存: {filepath}[/green]")
                    return filepath
                except ImportError:
                    console.print("[red]未安装 pypandoc，无法生成 PDF[/red]")
                    console.print("[yellow]请安装: pip install pdfkit 或 pip install pypandoc[/yellow]")
                    return None

        except Exception as e:
            console.print(f"[red]PDF 导出失败: {e}[/red]")
            return None

    def export_word(self, note: TrainingNote) -> Path:
        """导出为 Word 格式"""
        filename = self._generate_filename(note, "docx")
        filepath = self.output_dir / filename

        try:
            from docx import Document
            from docx.shared import Inches, Pt
            from docx.enum.text import WD_ALIGN_PARAGRAPH

            doc = Document()

            # 标题
            title = note.video_info.title or "企业微信培训笔记"
            heading = doc.add_heading(title, level=0)
            heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # 基本信息
            doc.add_heading("基本信息", level=1)

            table = doc.add_table(rows=1, cols=2)
            table.style = 'Table Grid'

            # 添加基本信息行
            info_items = [
                ("原视频地址", note.video_info.url),
                ("直播间ID", note.video_info.room_id or ""),
                ("主讲人", note.video_info.speaker or ""),
                ("视频时长", self._format_duration(note.video_info.duration) if note.video_info.duration else ""),
                ("视频下载地址", note.video_info.download_url or ""),
            ]

            for label, value in info_items:
                if value:
                    row = table.add_row()
                    row.cells[0].text = label
                    row.cells[1].text = value

            # 生成信息
            doc.add_paragraph(f"生成时间: {note.created_at}")
            doc.add_paragraph(f"生成工具: {note.generated_by}")

            # 内容概要
            if note.content_summary:
                doc.add_heading("内容概要", level=1)
                doc.add_paragraph(note.content_summary)

            # 关键知识点
            if note.key_points:
                doc.add_heading("关键知识点", level=1)
                for i, point in enumerate(note.key_points, 1):
                    doc.add_paragraph(f"{i}. {point}")

            # 重要注意事项
            if note.important_notes:
                doc.add_heading("重要注意事项", level=1)
                for note_item in note.important_notes:
                    doc.add_paragraph(note_item, style='List Bullet')

            # 关键时间节点
            if note.timeline:
                doc.add_heading("关键时间节点", level=1)

                timeline_table = doc.add_table(rows=1, cols=2)
                timeline_table.style = 'Table Grid'

                # 表头
                hdr_cells = timeline_table.rows[0].cells
                hdr_cells[0].text = '时间'
                hdr_cells[1].text = '内容'

                for item in note.timeline:
                    row = timeline_table.add_row()
                    row.cells[0].text = item.get('time', '')
                    row.cells[1].text = item.get('content', '')

            # 附加学习资源
            if note.additional_resources:
                doc.add_heading("附加学习资源", level=1)
                for resource in note.additional_resources:
                    doc.add_paragraph(resource, style='List Bullet')

            # 保存文档
            doc.save(str(filepath))
            console.print(f"[green]Word 文件已保存: {filepath}[/green]")
            return filepath

        except ImportError:
            console.print("[red]未安装 python-docx，请运行: pip install python-docx[/red]")
            return None
        except Exception as e:
            console.print(f"[red]Word 导出失败: {e}[/red]")
            return None

    def _generate_filename(self, note: TrainingNote, ext: str) -> str:
        """生成文件名"""
        # 使用视频标题或房间ID作为文件名
        base_name = note.video_info.title or f"training_{note.video_info.room_id}"

        # 清理文件名中的特殊字符
        safe_name = "".join(c if c.isalnum() or c in ('-', '_', ' ') else '_' for c in base_name)

        # 添加日期
        date_str = datetime.now().strftime("%Y%m%d")

        return f"{safe_name}_{date_str}.{ext}"

    def _format_duration(self, seconds: int) -> str:
        """格式化时长"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60

        if hours > 0:
            return f"{hours}小时{minutes}分钟"
        elif minutes > 0:
            return f"{minutes}分钟{secs}秒"
        else:
            return f"{secs}秒"


def export_note(config: WeworkConfig, note: TrainingNote) -> Dict[str, Path]:
    """导出笔记的快捷函数"""
    exporter = Exporter(config)
    return exporter.export_all(note)