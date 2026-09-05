"""
Image OCR and audio transcription for work-paper ingestion.
"""
from __future__ import annotations

import os
import shutil
from typing import Any, Dict, List, Optional

from dependency_manager import ensure_dependencies
from diagnostics import warn_exc
from memo_parser import parse_memo_to_records
from schema import WorkbookSpec


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}
AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".amr", ".mp4"}


def ocr_image(
    image_path: str,
    auto_install: bool = False,
    install_system: bool = False,
    include_heavy: bool = False,
) -> str:
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"图片文件不存在: {image_path}")
    ensure_dependencies("image", auto_install=auto_install, install_system=install_system, include_heavy=include_heavy)

    text = _ocr_with_paddle(image_path)
    if text:
        return text

    text = _ocr_with_tesseract(image_path)
    if text:
        return text

    return (
        f"[需要手动处理] 图片文件: {os.path.basename(image_path)}\n"
        "未检测到可用的生产级OCR引擎。建议安装 PaddleOCR，或安装 Pillow+pytesseract+tesseract。"
    )


def transcribe_audio(
    audio_path: str,
    auto_install: bool = False,
    install_system: bool = False,
    include_heavy: bool = False,
) -> str:
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"音频文件不存在: {audio_path}")
    ensure_dependencies("audio", auto_install=auto_install, install_system=install_system, include_heavy=include_heavy)

    text = _transcribe_with_faster_whisper(audio_path)
    if text:
        return text
    text = _transcribe_with_openai_whisper(audio_path)
    if text:
        return text

    return (
        f"[需要手动处理] 音频文件: {os.path.basename(audio_path)}\n"
        "未检测到可用转写环境。建议安装 openai-whisper 或 faster-whisper，并确保 ffmpeg 可用。"
    )


def extract_issues_from_image(
    image_path: str,
    spec: Optional[WorkbookSpec] = None,
    history_records: Optional[List[Dict[str, Any]]] = None,
    auto_install: bool = False,
    install_system: bool = False,
    include_heavy: bool = False,
) -> List[Dict[str, Any]]:
    text = ocr_image(image_path, auto_install=auto_install, install_system=install_system, include_heavy=include_heavy)
    if text.startswith("[需要手动处理]"):
        return [{"问题描述": text}]
    return parse_memo_to_records(text, source_type="text", spec=spec, history_records=history_records)


def extract_issues_from_audio(
    audio_path: str,
    spec: Optional[WorkbookSpec] = None,
    history_records: Optional[List[Dict[str, Any]]] = None,
    auto_install: bool = False,
    install_system: bool = False,
    include_heavy: bool = False,
) -> List[Dict[str, Any]]:
    text = transcribe_audio(audio_path, auto_install=auto_install, install_system=install_system, include_heavy=include_heavy)
    if text.startswith("[需要手动处理]"):
        return [{"问题描述": text}]
    return parse_memo_to_records(text, source_type="text", spec=spec, history_records=history_records)


def _ocr_with_paddle(image_path: str) -> str:
    try:
        from paddleocr import PaddleOCR

        ocr = PaddleOCR(use_angle_cls=True, lang="ch", show_log=False)
        result = ocr.ocr(image_path, cls=True)
        lines: List[str] = []
        for page in result or []:
            for item in page or []:
                if len(item) >= 2:
                    text, score = item[1][0], item[1][1]
                    if text and float(score) >= 0.55:
                        lines.append(str(text).strip())
        return "\n".join(line for line in lines if line).strip()
    except Exception:
        return ""


def _ocr_with_tesseract(image_path: str) -> str:
    if shutil.which("tesseract") is None:
        return ""
    try:
        import pytesseract
        from PIL import Image

        img = Image.open(image_path)
        img = _preprocess_for_ocr(img)
        text = pytesseract.image_to_string(img, lang="chi_sim+eng", config="--psm 6")
        return text.strip()
    except Exception:
        return ""


def _preprocess_for_ocr(img):
    try:
        from PIL import ImageEnhance, ImageFilter, ImageOps

        img = ImageOps.exif_transpose(img)
        if max(img.size) < 1800:
            scale = 1800 / max(img.size)
            img = img.resize((int(img.width * scale), int(img.height * scale)))
        img = img.convert("L")
        img = ImageOps.autocontrast(img)
        img = ImageEnhance.Contrast(img).enhance(1.8)
        img = img.filter(ImageFilter.MedianFilter(3))
        return img
    except Exception as exc:
        warn_exc("OCR 图像预处理", exc, "使用原图继续识别")
        return img


def _transcribe_with_faster_whisper(audio_path: str) -> str:
    try:
        from faster_whisper import WhisperModel

        model_size = os.environ.get("AUTO_WORK_PAPERS_WHISPER_MODEL", "small")
        model = WhisperModel(model_size, device="auto", compute_type="auto")
        segments, _info = model.transcribe(audio_path, language="zh", vad_filter=True)
        return "".join(segment.text for segment in segments).strip()
    except Exception:
        return ""


def _transcribe_with_openai_whisper(audio_path: str) -> str:
    try:
        import whisper

        model_size = os.environ.get("AUTO_WORK_PAPERS_WHISPER_MODEL", "small")
        model = whisper.load_model(model_size)
        result = model.transcribe(audio_path, language="zh", fp16=False)
        return str(result.get("text", "")).strip()
    except Exception:
        return ""

