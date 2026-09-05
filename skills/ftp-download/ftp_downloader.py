"""
FTP Downloader - 支持中文目录名的智能 FTP 下载工具
自动处理 GBK/UTF-8 混合编码，适用于中文 Windows FTP 服务器。
"""

import json
import os
import re
from ftplib import FTP, error_perm, error_temp
from pathlib import Path
from typing import Optional


class SmartFTP(FTP):
    """
    智能 FTP 客户端：
    - 发送命令用 UTF-8（支持中文目录名）
    - 接收数据用 latin-1（任意字节都不会报错）
    - 逐行自动检测 GBK/UTF-8 编码
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.encoding = "latin-1"

    def putline(self, line: str):
        """发送命令时使用 UTF-8 编码"""
        self.sock.sendall(line.encode("utf-8"))
        self.sock.sendall(b"\r\n")

    def list_dir(self) -> Optional[list[str]]:
        """列出当前目录，返回解码后的行列表"""
        raw_data = bytearray()
        try:
            self.retrbinary("LIST", raw_data.extend)
        except Exception:
            # 数据连接偶发中断（如 '150 Opening...' 后无数据），
            # 先 abort 释放残留数据连接，再重试一次。
            try:
                self.abort()
            except Exception:
                pass
            try:
                self.retrbinary("LIST", raw_data.extend)
            except Exception:
                return None

        lines = []
        for raw_line in raw_data.split(b"\n"):
            raw_line = raw_line.rstrip(b"\r")
            if not raw_line:
                continue
            lines.append(self._decode_line(raw_line))
        return lines

    @staticmethod
    def _decode_line(raw: bytes) -> str:
        """逐行尝试多种编码解码"""
        for enc in ("utf-8", "gbk", "cp936"):
            try:
                return raw.decode(enc)
            except (UnicodeDecodeError, LookupError):
                continue
        return raw.decode("latin-1")


def parse_name(line: str) -> str:
    """从 LIST 行中提取文件名"""
    parts = line.split(None, 8)
    if len(parts) >= 9:
        return parts[8]
    parts = line.split(None, 3)
    if len(parts) >= 4:
        return parts[3]
    return line.strip()


def normalize_ftp_path(path: str) -> str:
    """
    修正 Git Bash / MSYS 对前导 '/' 参数的改写。

    MSYS 会把 '/FTP-测试部' 改写成 'C:/Program Files/Git/FTP-测试部'，
    导致路径首段变成 'C:' 而无法匹配。这里剥掉被注入的盘符与 MSYS 根目录
    前缀，恢复为以 '/' 开头的 FTP 绝对路径。
    """
    if not path:
        return path
    m = re.match(r"^[A-Za-z]:[\\/]+(.*)$", path)
    if not m:
        return path
    rest = m.group(1)  # e.g. 'Program Files/Git/FTP-测试部/...'
    parts = [p for p in rest.split("/") if p]
    # 剥掉 MSYS 根目录特征段（Program Files / Git 等），保留真正的 FTP 路径
    while parts and re.search(r"program\s*files|^git$", parts[0], re.I):
        parts.pop(0)
    return "/" + "/".join(parts)


def load_config(config_path: Optional[str] = None) -> dict:
    """加载配置文件"""
    if config_path is None:
        config_path = Path(__file__).parent / "config.json"
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def connect_ftp(config: dict) -> SmartFTP:
    """根据配置创建 FTP 连接。

    凭据（用户名/密码）必须从环境变量读取，避免明文写入配置文件：
      - WINNING_FTP_USER
      - WINNING_FTP_PASS
    非敏感的连接信息（host/port/timeout）仍取自 config.json。
    """
    ftp_cfg = config["ftp"]
    dl_cfg = config.get("download", {})

    user = os.environ.get("WINNING_FTP_USER")
    password = os.environ.get("WINNING_FTP_PASS")
    if not user or not password:
        raise RuntimeError(
            "缺少 FTP 凭据：请先设置环境变量 WINNING_FTP_USER 与 WINNING_FTP_PASS"
        )

    host = ftp_cfg.get("host") or os.environ.get("WINNING_FTP_HOST")
    port = ftp_cfg.get("port", 21)

    ftp = SmartFTP()
    ftp.connect(host, port, timeout=dl_cfg.get("timeout", 60))
    ftp.login(user, password)
    return ftp


def navigate_path(ftp: SmartFTP, path: str) -> bool:
    """
    逐级导航到目标路径。
    每级先 LIST 再匹配目录名，支持中文路径。
    """
    path = normalize_ftp_path(path)
    ftp.cwd("/")
    parts = [p for p in path.split("/") if p]

    for i, target in enumerate(parts):
        items = ftp.list_dir()
        if items is None:
            print(f"  Step {i + 1}/{len(parts)}: LIST 失败，尝试重连...")
            return False

        found = False
        for line in items:
            name = parse_name(line)
            if name == target:
                try:
                    ftp.cwd(name)
                    print(f"  Step {i + 1}/{len(parts)}: '{target}' -> OK")
                    found = True
                    break
                except error_perm:
                    continue

        if not found:
            print(f"  Step {i + 1}/{len(parts)}: '{target}' 未找到")
            print(f"  当前目录内容:")
            for line in items[:20]:
                print(f"    {parse_name(line)}")
            return False

    print(f"  已到达: {ftp.pwd()}")
    return True


def download_file(
    ftp: SmartFTP,
    filename: str,
    local_dir: str,
) -> Optional[str]:
    """
    从当前目录下载指定文件。
    返回本地文件路径，失败返回 None。
    """
    local_path = os.path.join(local_dir, filename)
    print(f"\n>> 下载 '{filename}' (来自 {ftp.pwd()})")
    try:
        with open(local_path, "wb") as f:
            ftp.retrbinary(f"RETR {filename}", f.write)
        size = os.path.getsize(local_path)
        if size > 1024 * 1024:
            print(f"  OK - {size / 1024 / 1024:.1f} MB -> {local_path}")
        else:
            print(f"  OK - {size / 1024:.1f} KB -> {local_path}")
        return local_path
    except Exception as e:
        print(f"  [下载失败] {e}")
        if os.path.exists(local_path):
            os.remove(local_path)
        return None


def download_by_paths(
    config: dict,
    targets: dict[str, list[str]],
    output_dir: Optional[str] = None,
) -> dict[str, bool]:
    """
    批量下载文件。

    Args:
        config: 配置字典（来自 load_config）
        targets: {文件名: [候选远程路径列表]}
        output_dir: 本地输出目录，默认使用配置中的 output_dir

    Returns:
        {文件名: 是否成功}
    """
    dl_cfg = config.get("download", {})
    if output_dir is None:
        output_dir = dl_cfg.get("output_dir", "./downloads")
    os.makedirs(output_dir, exist_ok=True)

    ftp = connect_ftp(config)
    results = {}

    try:
        for filename, candidate_paths in targets.items():
            print(f"\n{'=' * 60}")
            print(f"目标: {filename}")
            downloaded = False

            for idx, path in enumerate(candidate_paths):
                print(f"\n--- 尝试 {idx + 1}: {path} ---")
                ok = navigate_path(ftp, path)
                if ok:
                    if download_file(ftp, filename, output_dir):
                        results[filename] = True
                        downloaded = True
                        break
                    else:
                        items = ftp.list_dir()
                        if items:
                            print("  当前目录文件列表:")
                            for line in items[:10]:
                                print(f"    {parse_name(line)}")

            if not downloaded:
                results[filename] = False

    finally:
        try:
            ftp.quit()
        except Exception:
            pass

    return results
