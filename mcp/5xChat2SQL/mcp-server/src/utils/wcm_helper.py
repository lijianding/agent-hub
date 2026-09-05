"""
Windows Credential Manager 辅助模块

通过 ctypes 直接调用 Win32 API (advapi32.dll)，零依赖读取/写入凭据。
仅支持 Windows 平台，非 Windows 环境静默回退。
"""

import ctypes
import ctypes.wintypes
import sys
from typing import Optional

# --- Windows API 常量 ---
CRED_TYPE_GENERIC = 1
CRED_PERSIST_LOCAL_MACHINE = 2
ERROR_NOT_FOUND = 1168

# --- CREDENTIAL 结构体 ---
class CREDENTIAL(ctypes.Structure):
    _fields_ = [
        ("Flags", ctypes.wintypes.DWORD),
        ("Type", ctypes.wintypes.DWORD),
        ("TargetName", ctypes.wintypes.LPCWSTR),
        ("Comment", ctypes.wintypes.LPCWSTR),
        ("LastWritten", ctypes.wintypes.FILETIME),
        ("CredentialBlobSize", ctypes.wintypes.DWORD),
        ("CredentialBlob", ctypes.POINTER(ctypes.c_byte)),
        ("Persist", ctypes.wintypes.DWORD),
        ("AttributeCount", ctypes.wintypes.DWORD),
        ("Attributes", ctypes.c_void_p),
        ("TargetAlias", ctypes.wintypes.LPCWSTR),
        ("UserName", ctypes.wintypes.LPCWSTR),
    ]

_PCREDENTIAL = ctypes.POINTER(CREDENTIAL)


def _ensure_windows() -> bool:
    """非 Windows 系统直接返回 False"""
    return sys.platform == "win32"


def get_password(target: str = "5xChat2SQL_DB") -> Optional[str]:
    """
    从 Windows Credential Manager 读取密码。

    Args:
        target: 凭据目标名称，默认 "5xChat2SQL_DB"

    Returns:
        密码字符串，未找到或出错时返回 None
    """
    if not _ensure_windows():
        return None

    try:
        cred_handle = _PCREDENTIAL()
        advapi32 = ctypes.windll.advapi32

        # CredReadW(TargetName, Type, Flags, &Credential)
        if not advapi32.CredReadW(
            target,
            CRED_TYPE_GENERIC,
            0,
            ctypes.byref(cred_handle),
        ):
            error = ctypes.GetLastError()
            if error == ERROR_NOT_FOUND:
                return None
            return None

        cred = cred_handle.contents

        # 凭据内容以宽字节 (UTF-16-LE) 存储
        blob_size = cred.CredentialBlobSize
        if blob_size == 0 or not cred.CredentialBlob:
            advapi32.CredFree(cred_handle)
            return None

        raw = ctypes.cast(
            cred.CredentialBlob,
            ctypes.POINTER(ctypes.c_byte * blob_size),
        ).contents

        password = bytes(raw[:blob_size]).decode("utf-16-le")

        advapi32.CredFree(cred_handle)
        return password

    except Exception:
        return None


def set_password(
    target: str = "5xChat2SQL_DB",
    password: str = "",
    description: str = "5xChat2SQL 数据库密码",
) -> bool:
    """
    将密码写入 Windows Credential Manager。

    Args:
        target: 凭据目标名称
        password: 要存储的密码
        description: 凭据描述

    Returns:
        成功返回 True，失败返回 False
    """
    if not _ensure_windows():
        return False

    try:
        advapi32 = ctypes.windll.advapi32

        # 密码以 UTF-16-LE 编码
        encoded = (password + "\0").encode("utf-16-le")
        blob_size = len(encoded)

        blob = (ctypes.c_byte * blob_size).from_buffer_copy(encoded)

        cred = CREDENTIAL(
            Flags=0,
            Type=CRED_TYPE_GENERIC,
            TargetName=target,
            Comment=description,
            LastWritten=ctypes.wintypes.FILETIME(0, 0),
            CredentialBlobSize=blob_size,
            CredentialBlob=ctypes.cast(blob, ctypes.POINTER(ctypes.c_byte)),
            Persist=CRED_PERSIST_LOCAL_MACHINE,
            AttributeCount=0,
            Attributes=None,
            TargetAlias=None,
            UserName=None,
        )

        if not advapi32.CredWriteW(ctypes.byref(cred), 0):
            return False

        return True

    except Exception:
        return False