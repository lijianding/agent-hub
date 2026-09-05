"""
FTP 下载工具 - 命令行入口

用法:
    # 下载单个文件
    python download.py --path "/FTP-测试部/xxx/kettle" --file pdi-kettle.7z

    # 从 JSON 批量下载（文件列表格式见 examples.json）
    python download.py --batch examples.json

    # 指定输出目录
    python download.py --path "..." --file xxx.7z --output ./my_downloads

    # 列出远程目录
    python download.py --list "/FTP-测试部/测试部发布目录"

    # 使用自定义配置文件
    python download.py --config my_config.json --list "/"
"""

import argparse
import json
import os
import sys

from ftp_downloader import (
    connect_ftp,
    download_by_paths,
    download_file,
    load_config,
    navigate_path,
    parse_name,
)


def cmd_download(args, config):
    """下载单个文件"""
    output_dir = args.output or config.get("download", {}).get("output_dir", "./downloads")
    os.makedirs(output_dir, exist_ok=True)

    targets = {args.file: [args.path]}
    results = download_by_paths(config, targets, output_dir)

    print(f"\n{'=' * 60}")
    print("下载结果:")
    for fn, ok in results.items():
        print(f"  {fn}: {'成功' if ok else '失败'}")

    return 0 if all(results.values()) else 1


def cmd_batch(args, config):
    """批量下载"""
    with open(args.batch, "r", encoding="utf-8") as f:
        targets = json.load(f)

    output_dir = args.output or config.get("download", {}).get("output_dir", "./downloads")
    results = download_by_paths(config, targets, output_dir)

    print(f"\n{'=' * 60}")
    print("批量下载结果:")
    ok_count = 0
    for fn, ok in results.items():
        status = "成功" if ok else "失败"
        print(f"  {fn}: {status}")
        if ok:
            ok_count += 1
    print(f"\n  总计: {ok_count}/{len(results)} 成功")

    return 0 if ok_count == len(results) else 1


def cmd_list(args, config):
    """列出远程目录"""
    ftp = connect_ftp(config)
    try:
        ok = navigate_path(ftp, args.list)
        if not ok:
            print(f"无法导航到: {args.list}")
            return 1
        items = ftp.list_dir()
        if items:
            print(f"\n目录内容 ({ftp.pwd()}):")
            for line in items:
                print(f"  {parse_name(line)}")
        else:
            print("目录为空或无法读取")
    finally:
        try:
            ftp.quit()
        except Exception:
            pass
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="FTP 智能下载工具 - 支持中文目录名和混合编码",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--config",
        default=None,
        help="配置文件路径 (默认: 同目录下 config.json)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="本地输出目录 (覆盖 config.json 中的设置)",
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--path",
        help="远程目录路径 (配合 --file 使用)",
    )
    group.add_argument(
        "--batch",
        help="批量下载 JSON 文件路径",
    )
    group.add_argument(
        "--list",
        metavar="REMOTE_PATH",
        help="列出远程目录内容",
    )

    parser.add_argument(
        "--file",
        help="要下载的文件名 (配合 --path 使用)",
    )

    args = parser.parse_args()

    config = load_config(args.config)

    if args.list:
        return cmd_list(args, config)
    elif args.batch:
        return cmd_batch(args, config)
    elif args.path and args.file:
        return cmd_download(args, config)
    else:
        parser.error("--path 需要配合 --file 使用")
        return 2


if __name__ == "__main__":
    sys.exit(main())
