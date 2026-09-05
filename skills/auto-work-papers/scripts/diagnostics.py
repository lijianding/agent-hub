"""
Degraded-capability diagnostics for auto-work-papers.

Optional capabilities (OCR, speech-to-text, history lookup, Excel structure
discovery) must not abort the main flow, but silently swallowing their
exceptions makes failures invisible. Every tolerated failure is reported here
so the operator can see *why* a fallback kicked in.
"""
from __future__ import annotations

import os
import sys


def warn(message: str) -> None:
    """Print a tolerated-failure warning to stderr (never raises)."""
    print(f"[auto-work-papers][warn] {message}", file=sys.stderr)


def is_missing_dependency(exc: BaseException) -> bool:
    """True when a failure only means "this optional engine is not installed".

    Multi-engine fallbacks (paddle -> tesseract, faster-whisper -> whisper)
    probe engines in order, so a missing module is the expected path, not a
    fault. Only real failures deserve a warning.
    """
    return isinstance(exc, (ImportError, ModuleNotFoundError))


def warn_exc(capability: str, exc: BaseException, action: str) -> None:
    """Report a tolerated exception with the fallback that was applied.

    Args:
        capability: Human readable name of the optional capability.
        exc: The caught exception.
        action: What the code does instead, e.g. "按无历史记录处理".
    """
    if is_missing_dependency(exc):
        return
    detail = os.environ.get("AUTO_WORK_PAPERS_DEBUG", "")
    suffix = f" | {type(exc).__name__}: {exc}" if detail else f" | {type(exc).__name__}"
    warn(f"{capability}失败，{action}{suffix}。设 AUTO_WORK_PAPERS_DEBUG=1 查看完整堆栈。")
    if detail:
        import traceback

        traceback.print_exc(file=sys.stderr)
