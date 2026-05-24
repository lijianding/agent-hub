"""
Dependency detection and optional installation for OCR/STT media ingestion.
"""
from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class DependencyStatus:
    kind: str
    python_packages: Dict[str, bool] = field(default_factory=dict)
    binaries: Dict[str, bool] = field(default_factory=dict)
    notes: List[str] = field(default_factory=list)

    @property
    def ready(self) -> bool:
        return all(self.python_packages.values()) and all(self.binaries.values())


PYTHON_IMPORTS = {
    "Pillow": "PIL",
    "pytesseract": "pytesseract",
    "paddleocr": "paddleocr",
    "openai-whisper": "whisper",
    "faster-whisper": "faster_whisper",
}


def has_import(package_name: str) -> bool:
    import_name = PYTHON_IMPORTS.get(package_name, package_name)
    return importlib.util.find_spec(import_name) is not None


def check_dependencies(kind: str = "all", include_optional: bool = True) -> Dict[str, DependencyStatus]:
    statuses: Dict[str, DependencyStatus] = {}

    if kind in ("all", "image"):
        image = DependencyStatus(kind="image")
        image.python_packages["Pillow"] = has_import("Pillow")
        image.python_packages["pytesseract"] = has_import("pytesseract")
        if include_optional:
            image.python_packages["paddleocr"] = has_import("paddleocr")
        image.binaries["tesseract"] = shutil.which("tesseract") is not None
        if image.python_packages.get("paddleocr"):
            image.notes.append("PaddleOCR 可用，将优先用于中文截图识别。")
        if not image.binaries["tesseract"]:
            image.notes.append("缺少 tesseract 系统程序；pytesseract 需要它才能运行。")
        statuses["image"] = image

    if kind in ("all", "audio"):
        audio = DependencyStatus(kind="audio")
        audio.python_packages["openai-whisper"] = has_import("openai-whisper")
        if include_optional:
            audio.python_packages["faster-whisper"] = has_import("faster-whisper")
        audio.binaries["ffmpeg"] = shutil.which("ffmpeg") is not None
        if audio.python_packages.get("faster-whisper"):
            audio.notes.append("faster-whisper 可用，将优先用于音频转写。")
        if not audio.binaries["ffmpeg"]:
            audio.notes.append("缺少 ffmpeg；Whisper 需要它读取多数音频格式。")
        statuses["audio"] = audio

    return statuses


def install_python_packages(packages: List[str]) -> None:
    missing = [pkg for pkg in packages if not has_import(pkg)]
    if not missing:
        return
    subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])


def install_system_binaries(binaries: List[str]) -> None:
    missing = [binary for binary in binaries if shutil.which(binary) is None]
    if not missing:
        return
    if shutil.which("brew") is None:
        raise RuntimeError(
            "缺少系统依赖 "
            + ", ".join(missing)
            + "，且未检测到 Homebrew。请手动安装后重试。"
        )
    packages = []
    if "tesseract" in missing:
        packages.extend(["tesseract", "tesseract-lang"])
    if "ffmpeg" in missing:
        packages.append("ffmpeg")
    if packages:
        subprocess.check_call(["brew", "install", *packages])


def ensure_dependencies(
    kind: str,
    auto_install: bool = False,
    install_system: bool = False,
    include_heavy: bool = False,
) -> Dict[str, DependencyStatus]:
    if auto_install:
        if kind in ("all", "image"):
            image_packages = ["Pillow", "pytesseract"]
            if include_heavy:
                image_packages.append("paddleocr")
            install_python_packages(image_packages)
            if install_system:
                install_system_binaries(["tesseract"])
        if kind in ("all", "audio"):
            audio_packages = ["openai-whisper"]
            if include_heavy:
                audio_packages.append("faster-whisper")
            install_python_packages(audio_packages)
            if install_system:
                install_system_binaries(["ffmpeg"])
    return check_dependencies(kind=kind)


def format_status(statuses: Dict[str, DependencyStatus]) -> str:
    lines: List[str] = []
    for kind, status in statuses.items():
        lines.append(f"[{kind}] ready={status.ready}")
        for name, ok in status.python_packages.items():
            lines.append(f"  python:{name} = {'OK' if ok else 'MISSING'}")
        for name, ok in status.binaries.items():
            lines.append(f"  bin:{name} = {'OK' if ok else 'MISSING'}")
        for note in status.notes:
            lines.append(f"  note: {note}")
    return "\n".join(lines)

