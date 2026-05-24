#!/usr/bin/env python3
"""
FTP 制品包下载模块
仅使用 TFS 链接页签 Hyperlink 中的 FTP URL 定位制品包，附件下载可配置（默认不下载）
支持下载相关需求制品包，文件夹命名包含发布时间和相关需求标识
"""

import ftplib
import os
import re
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple, Optional
from urllib.parse import unquote, urlparse
import urllib.error

SCRIPT_DIR = Path(__file__).parent
CONFIG_DIR = SCRIPT_DIR.parent / "config"

# 附件模块（可选）
try:
    from weberp_downloader import WeberpDownloader
    HAS_ATTACHMENT = True
except ImportError:
    HAS_ATTACHMENT = False


class GBKFTP(ftplib.FTP):
    """GBK编码FTP客户端（支持中文路径）"""
    def __init__(self, host=''):
        super().__init__(host)
        self.encoding = 'gbk'


class FTPDownloader:
    """FTP 下载器 - 仅使用 TFS 超链接 URL"""

    SERVER = "vstssvr.winning.com.cn"

    def __init__(self):
        self._load_config()
        self._ftp = None
        self._verbose = self.config.get("verbose", False)

    def _load_config(self):
        self.config = {}
        cfg_file = CONFIG_DIR / "ftp-config.json"
        if cfg_file.exists():
            try:
                self.config = json.load(open(cfg_file, encoding='utf-8'))
            except:
                pass

    def connect(self) -> bool:
        if self._ftp:
            return True
        try:
            self._ftp = GBKFTP()
            self._ftp.connect(self.SERVER, 21, timeout=30)
            auth = self.config.get("auth", {})
            user = auth.get("username") or os.environ.get("FTP_USERNAME", "")
            pwd = auth.get("password") or os.environ.get("FTP_PASSWORD", "")
            if user and pwd:
                self._ftp.login(user, pwd)
            else:
                self._ftp.login()
            return True
        except Exception as e:
            print(f"FTP连接失败: {e}")
            return False

    def disconnect(self):
        if self._ftp:
            try: self._ftp.quit()
            except: pass
            self._ftp = None

    def _exists(self, path: str) -> bool:
        orig = None
        try:
            orig = self._ftp.pwd()
            self._ftp.cwd(path)
            return True
        except:
            return False
        finally:
            if orig:
                try:
                    self._ftp.cwd(orig)
                except:
                    pass

    def _is_dir(self, path: str) -> bool:
        orig = None
        try:
            orig = self._ftp.pwd()
            self._ftp.cwd(path)
            return True
        except:
            return False
        finally:
            if orig:
                try:
                    self._ftp.cwd(orig)
                except:
                    pass

    def normalize_ftp_url(self, ftp_url: str) -> Tuple[str, str]:
        """将 TFS 超链接中的 FTP URL 标准化为 (url, remote_path)。"""
        if not ftp_url:
            return "", ""

        ftp_url = str(ftp_url).strip().replace("&amp;", "&")
        parsed = urlparse(ftp_url)
        if parsed.scheme.lower() != "ftp":
            return "", ""

        server = parsed.hostname or self.SERVER
        if server.lower() != self.SERVER.lower():
            return "", ""

        remote_path = unquote(parsed.path or "").rstrip("/")
        if not remote_path.startswith("/"):
            remote_path = "/" + remote_path

        return f"ftp://{self.SERVER}{remote_path}", remote_path

    def _remote_dir_exists(self, remote_path: str) -> bool:
        if not remote_path:
            return False
        return self._exists(remote_path)

    def resolve_from_hyperlinks(self, work_item_id: int,
                                ftp_urls: List[str]) -> Tuple[str, bool]:
        """从 TFS 连接超链接中解析并验证 FTP 制品目录。"""
        if not self.connect():
            return "", False

        for preferred_url in ftp_urls or []:
            normalized_url, remote_path = self.normalize_ftp_url(preferred_url)
            if not normalized_url:
                continue

            path_tail = remote_path.rstrip("/").split("/")[-1]
            if str(path_tail) != str(work_item_id):
                continue

            if self._remote_dir_exists(remote_path):
                return normalized_url, True

        return "", False

    def download(self, ftp_path: str, output_dir: str) -> List[str]:
        """递归下载FTP目录"""
        if not self.connect():
            return []

        files = []
        local_path = unquote(ftp_path.replace(f"ftp://{self.SERVER}", ""))

        try:
            self._ftp.cwd(local_path)
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            self._download_recursive(local_path, output_dir, files)
        except:
            pass

        return files

    def _download_recursive(self, remote: str, local: str, files: List[str], depth=0):
        if depth > 10:
            return
        try:
            self._ftp.cwd(remote)
            names = self._ftp.nlst()
            for name in names:
                name = name.rstrip("/").split("/")[-1]
                if name in (".", ".."):
                    continue
                rpath = f"{remote}/{name}"
                lpath = str(Path(local) / name)

                if self._is_dir(rpath):
                    Path(lpath).mkdir(parents=True, exist_ok=True)
                    self._download_recursive(rpath, lpath, files, depth + 1)
                else:
                    try:
                        Path(local).mkdir(parents=True, exist_ok=True)
                        with open(lpath, 'wb') as f:
                            self._ftp.retrbinary(f'RETR {rpath}', f.write)
                        files.append(lpath)
                        if self._verbose:
                            print(f"  ✓ {name}")
                    except:
                        pass
        except:
            pass


def _iter_values(value: Any):
    """递归遍历工作项数据中的字符串/字典/列表，用于发现 FTP 超链接。"""
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _iter_values(child)
    elif isinstance(value, list):
        for child in value:
            yield from _iter_values(child)
    elif isinstance(value, str):
        yield value


def extract_ftp_urls_from_work_item(work_item: Dict) -> List[str]:
    """从 TFS 工作项及连接信息中提取 FTP 制品包 URL。

    支持多种数据格式：
    1. TFS API 原始格式: { relations: [{ rel: "Hyperlink", url, attributes: { comment } }] }
    2. MCP 新格式: { hyperlinks: [{ type: "hyperlink", url, comment }] }
    3. 旧版格式: { connections: [{ type: "hyperlink", url }] }
    """
    urls = []

    def add(url: str):
        if not url:
            return
        url = str(url).strip().replace("&amp;", "&")
        if url.lower().startswith("ftp://") and url not in urls:
            urls.append(url)

    # 优先从 hyperlinks 字段提取（MCP 新格式）
    for link in work_item.get("hyperlinks", []) or []:
        if isinstance(link, dict):
            add(link.get("url"))

    # 从 relations 字段提取（TFS API 原始格式）
    relations = work_item.get("relations", []) or []
    if isinstance(relations, dict):
        relations = relations.get("relations", []) or []
    for rel in relations:
        if isinstance(rel, dict):
            # TFS API 格式: rel == "Hyperlink"
            if rel.get("rel") == "Hyperlink":
                add(rel.get("url"))
            # MCP 格式: type == "hyperlink"
            elif rel.get("type") == "hyperlink":
                add(rel.get("url"))
            # 兼容其他格式
            elif rel.get("rel") == "AttachedFile" or rel.get("type") == "artifact":
                # 附件和代码链接不是 FTP 制品包，跳过
                continue

    # 从 connections 字段提取（旧版格式）
    for rel in work_item.get("connections", []) or []:
        if isinstance(rel, dict) and rel.get("type") == "hyperlink":
            add(rel.get("url"))

    # 兼容原始 TFS API / 其他格式：递归扫描所有字符串里的 ftp:// URL
    for value in _iter_values(work_item):
        if isinstance(value, str):
            for match in re.findall(r'ftp://[^\s<>"\']+', value):
                add(match.rstrip(".,;，。；)）]】"))
        elif isinstance(value, dict):
            url = value.get("url")
            if url and isinstance(url, str) and url.lower().startswith("ftp://"):
                add(url)

    return urls


def extract_related_work_item_ids(work_item: Dict) -> List[int]:
    """从 TFS 工作项连接信息中提取相关需求 ID。

    支持多种数据格式：
    1. TFS API 原始格式: { relations: [{ rel: "System.LinkTypes.Related", url }] }
    2. MCP 新格式: { relations: [{ type: "related", id }] }
    """
    related_ids = []

    def add_id(related_id):
        if related_id and isinstance(related_id, int) and related_id not in related_ids:
            related_ids.append(related_id)

    # 从 relations 字段提取
    relations = work_item.get("relations", []) or []
    if isinstance(relations, dict):
        relations = relations.get("relations", []) or []
    for rel in relations:
        if isinstance(rel, dict):
            # TFS API 格式: rel == "System.LinkTypes.Related"
            if rel.get("rel") == "System.LinkTypes.Related":
                url = rel.get("url", "")
                # 从 URL 中提取 ID: http://.../workItems/1764545
                match = re.search(r'workItems/(\d+)', url)
                if match:
                    add_id(int(match.group(1)))
            # MCP 格式: type == "related"
            elif rel.get("type") == "related" and rel.get("relationType") == "related":
                add_id(rel.get("id"))

    return related_ids


def extract_publish_date(work_item: Dict, ftp_url: str = None) -> Optional[str]:
    """提取发布时间。

    来源优先级：
    1. FTP 路径中的日期：ftp://.../2025/04/1690305 → 2025-04
    2. TFS ChangedDate 字段：System.ChangedDate → 2025-09-08
    """
    # 从 FTP URL 提取日期
    if ftp_url:
        # 匹配路径中的 YYYY/MM 或 YYYY/MM/DD 格式
        match = re.search(r'/(\d{4})/(\d{2})(?:/\d{2})?/', ftp_url)
        if match:
            return f"{match.group(1)}{match.group(2)}"  # 202504

    # 从 TFS 字段提取日期
    changed_date = work_item.get("fields", {}).get("System.ChangedDate")
    if changed_date:
        try:
            # ISO 格式: 2025-09-08T00:56:05.817Z
            dt = datetime.fromisoformat(changed_date.replace('Z', '+00:00'))
            return dt.strftime("%Y%m%d")  # 20250908
        except:
            pass

    return None


def generate_folder_name(work_item_id: int, publish_date: str = None,
                         is_related: bool = False, related_to_id: int = None) -> str:
    """生成文件夹名称。

    格式：
    - 主需求：{需求号}_{发布时间} 或 {需求号}
    - 相关需求：{需求号}_相关需求_{主需求号}_{发布时间} 或 {需求号}_相关需求_{主需求号}
    """
    parts = [str(work_item_id)]

    if is_related and related_to_id:
        parts.append("相关需求")
        parts.append(str(related_to_id))

    if publish_date:
        parts.append(publish_date)

    return "_".join(parts)


def download_artifacts(work_item: Dict, output_dir: str = "./downloads",
                       include_ftp: bool = True,
                       include_attachments: bool = None,
                       include_related: bool = True,
                       main_work_item_id: int = None) -> Dict:
    """
    下载制品包（支持下载相关需求制品包）

    Args:
        work_item: TFS工作项数据
        output_dir: 输出目录
        include_ftp: 是否下载FTP制品包。必须从工作项连接信息中提供 FTP 超链接
        include_attachments: 是否下载附件（None时从配置读取，默认False）
        include_related: 是否下载相关需求制品包（默认True）
        main_work_item_id: 主需求ID（用于标识相关需求的文件夹命名）
    """
    # 加载配置
    config = {}
    cfg_file = CONFIG_DIR / "ftp-config.json"
    if cfg_file.exists():
        try:
            config = json.load(open(cfg_file, encoding='utf-8'))
        except:
            pass

    # 附件下载配置（默认不下载）
    if include_attachments is None:
        include_attachments = config.get("download_attachments", False)

    # 相关需求下载配置（默认下载）
    if include_related is None:
        include_related = config.get("download_related", True)

    work_item_id = work_item.get("id")
    if not work_item_id:
        raise ValueError("work_item.id is required")

    # 判断是否为相关需求
    is_related = main_work_item_id is not None and main_work_item_id != work_item_id

    # 提取发布时间
    ftp_urls = extract_ftp_urls_from_work_item(work_item)
    publish_date = extract_publish_date(work_item, ftp_urls[0] if ftp_urls else None)

    # 生成文件夹名称
    folder_name = generate_folder_name(
        work_item_id,
        publish_date,
        is_related,
        main_work_item_id
    )

    result = {
        "work_item_id": work_item_id,
        "title": work_item.get("fields", {}).get("System.Title", ""),
        "publish_date": publish_date,
        "folder_name": folder_name,
        "output_dir": str(Path(output_dir) / folder_name),
        "is_related": is_related,
        "main_work_item_id": main_work_item_id,
        "ftp": {"found": False, "url": "", "source": "", "candidate_urls": [], "files": []},
        "attachments": {"enabled": include_attachments, "files": []},
        "related": {"enabled": include_related, "items": []}
    }

    # FTP下载
    if include_ftp:
        downloader = FTPDownloader()
        result["ftp"]["candidate_urls"] = ftp_urls
        url, found = downloader.resolve_from_hyperlinks(work_item_id, ftp_urls)
        if found:
            result["ftp"]["found"] = True
            result["ftp"]["url"] = url
            result["ftp"]["source"] = "tfs_hyperlink"
            download_dir = str(Path(output_dir) / folder_name)
            files = downloader.download(url, download_dir)
            result["ftp"]["files"] = files
            print(f"FTP制品包下载完成: {len(files)}个文件")
            if is_related:
                print(f"  [相关需求 {work_item_id} <- 主需求 {main_work_item_id}]")
        else:
            if ftp_urls:
                print("TFS连接信息中的FTP路径不可访问或与需求号不匹配")
            else:
                print("未从TFS连接信息中找到FTP超链接")
        downloader.disconnect()

    # 附件下载
    if include_attachments and HAS_ATTACHMENT:
        att_dir = str(Path(output_dir) / folder_name / f"{work_item_id}_附件")
        Path(att_dir).mkdir(parents=True, exist_ok=True)
        att_downloader = WeberpDownloader()
        attachments = att_downloader.extract_attachments_from_work_item(work_item)
        if attachments:
            results = att_downloader.download_all_attachments(attachments, att_dir)
            result["attachments"]["files"] = [r["local_path"] for r in results if r.get("success")]
            print(f"附件下载完成: {len(result['attachments']['files'])}个文件")
        att_downloader.close()

    return result


def download_with_related(work_item: Dict, output_dir: str = "./downloads",
                          include_attachments: bool = None,
                          tfs_pat: str = None, tfs_collection: str = None,
                          auto_collection: bool = True) -> Dict:
    """
    下载主需求及相关需求制品包

    Args:
        work_item: TFS主需求工作项数据
        output_dir: 输出目录
        include_attachments: 是否下载附件
        tfs_pat: TFS PAT Token（用于查询相关需求详情）
        tfs_collection: TFS 集合名称
        auto_collection: 是否自动查找集合（默认True）

    Returns:
        包含主需求和相关需求下载结果的字典
    """
    work_item_id = work_item.get("id")
    if not work_item_id:
        raise ValueError("work_item.id is required")

    # 下载主需求制品包
    main_result = download_artifacts(
        work_item,
        output_dir,
        include_ftp=True,
        include_attachments=include_attachments,
        include_related=False,  # 先不下载相关需求，单独处理
        main_work_item_id=None
    )
    main_result["related"]["items"] = []

    # 提取相关需求 ID
    related_ids = extract_related_work_item_ids(work_item)
    if not related_ids:
        print("未找到相关需求链接")
        return main_result

    print(f"\n发现 {len(related_ids)} 个相关需求: {related_ids}")

    # 如果主需求无 FTP 链接，优先检查相关需求是否有 FTP 链接
    main_has_ftp = main_result["ftp"]["found"]
    if not main_has_ftp:
        print("⚠️ 主需求无 FTP 制品包链接，尝试从相关需求获取制品包...")

    # 下载每个相关需求的制品包
    for related_id in related_ids:
        print(f"\n--- 处理相关需求 {related_id} ---")
        try:
            # 获取相关需求详情（自动查找集合）
            if auto_collection:
                related_item, found_collection = fetch_work_item_auto_collection(related_id, tfs_pat)
            else:
                related_item = fetch_work_item(related_id, tfs_pat, tfs_collection)

            if not related_item:
                print(f"无法获取相关需求 {related_id} 详情")
                continue

            # 检查相关需求是否有 FTP 链接
            related_ftp_urls = extract_ftp_urls_from_work_item(related_item)
            if related_ftp_urls:
                print(f"✓ 相关需求 {related_id} 有 FTP 链接: {related_ftp_urls[0]}")
            else:
                print(f"相关需求 {related_id} 无 FTP 链接")
                # 如果主需求也无 FTP，继续检查其他相关需求
                if not main_has_ftp:
                    continue

            # 下载相关需求制品包
            related_result = download_artifacts(
                related_item,
                output_dir,
                include_ftp=True,
                include_attachments=include_attachments,
                include_related=False,
                main_work_item_id=work_item_id  # 标记为相关需求
            )
            main_result["related"]["items"].append(related_result)

        except Exception as e:
            print(f"下载相关需求 {related_id} 失败: {e}")

    # 汇总结果
    total_files = len(main_result["ftp"]["files"])
    for item in main_result["related"]["items"]:
        total_files += len(item.get("ftp", {}).get("files", []))

    print(f"\n=== 下载汇总 ===")
    print(f"主需求 {work_item_id}: {len(main_result['ftp']['files'])} 个文件")
    print(f"相关需求: {len(main_result['related']['items'])} 个需求, 共 {total_files - len(main_result['ftp']['files'])} 个文件")
    print(f"总计: {total_files} 个文件")

    # 如果主需求无 FTP 但下载了相关需求
    if not main_has_ftp and total_files > 0:
        print("\n💡 提示: 主需求无 FTP 链接，制品包来自相关需求")

    return main_result


def fetch_work_item(work_item_id: int, pat: str = None, collection: str = None) -> Optional[Dict]:
    """从 TFS API 获取工作项详情（包含链接信息）

    Args:
        work_item_id: 工作项 ID
        pat: TFS PAT Token
        collection: TFS 集合名称

    Returns:
        工作项数据字典，或 None（失败时）
    """
    import urllib.request
    import base64

    # 默认值
    if not pat:
        pat = os.environ.get("TFS_PAT", "")
    if not collection:
        collection = os.environ.get("TFS_DEFAULT_COLLECTION", "WN_HIS")

    tfs_url = f"http://tfs2018-web.winning.com.cn:8080/tfs/{collection}/_apis/wit/workitems/{work_item_id}?$expand=relations&api-version=4.1"

    try:
        # 构建认证头
        auth_header = f"Basic {base64.b64encode(f':{pat}'.encode()).decode()}"

        req = urllib.request.Request(
            tfs_url,
            headers={
                "Authorization": auth_header,
                "Content-Type": "application/json"
            }
        )

        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.load(response)
            return data

    except Exception as e:
        print(f"获取工作项 {work_item_id} 失败: {e}")
        return None


def fetch_work_item_auto_collection(work_item_id: int, pat: str = None) -> Tuple[Optional[Dict], str]:
    """自动在所有 TFS 集合中查找工作项

    Args:
        work_item_id: 工作项 ID
        pat: TFS PAT Token

    Returns:
        (工作项数据字典, 集合名称)，或 (None, "")（失败时）
    """
    import urllib.request
    import base64

    if not pat:
        pat = os.environ.get("TFS_PAT", "")

    # 所有已知集合
    collections = ["WINNING-6.0", "WN_HIS", "WN_TECH", "WN_PH-Platform", "wn_his"]

    for collection in collections:
        tfs_url = f"http://tfs2018-web.winning.com.cn:8080/tfs/{collection}/_apis/wit/workitems/{work_item_id}?$expand=relations&api-version=4.1"

        try:
            auth_header = f"Basic {base64.b64encode(f':{pat}'.encode()).decode()}"

            req = urllib.request.Request(
                tfs_url,
                headers={
                    "Authorization": auth_header,
                    "Content-Type": "application/json"
                }
            )

            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.load(response)
                print(f"✓ 在集合 {collection} 找到工作项 {work_item_id}")
                return data, collection

        except urllib.error.HTTPError as e:
            if e.code == 404:
                continue  # 尝试下一个集合
            print(f"集合 {collection}: HTTP {e.code}")
        except Exception as e:
            print(f"集合 {collection}: 错误 - {e}")

    print(f"❌ 工作项 {work_item_id} 在所有集合中均未找到")
    return None, ""


def main():
    import argparse
    parser = argparse.ArgumentParser(description="FTP制品包下载（支持相关需求和自动集合查找）")
    parser.add_argument("--work-item-id", type=int, required=True)
    parser.add_argument("--output", default="./downloads")
    parser.add_argument("--ftp-url", action="append", default=[], help="TFS链接页签中的FTP超链接，可重复传入")
    parser.add_argument("--work-item-json", help="包含 relations/connections 的工作项JSON文件")
    parser.add_argument("--with-attachments", action="store_true", help="同时下载附件")
    parser.add_argument("--with-related", action="store_true", default=True, help="下载相关需求制品包（默认启用）")
    parser.add_argument("--no-related", action="store_true", help="不下载相关需求制品包")
    parser.add_argument("--tfs-pat", help="TFS PAT Token（用于查询相关需求详情）")
    parser.add_argument("--tfs-collection", default="WN_HIS", help="TFS 集合名称（仅指定集合时使用）")
    parser.add_argument("--auto-collection", action="store_true", default=True, help="自动在所有集合中查找工作项（默认启用）")
    parser.add_argument("--no-auto-collection", action="store_true", help="不自动查找集合，使用指定集合")
    args = parser.parse_args()

    include_related = args.with_related and not args.no_related
    auto_collection = args.auto_collection and not args.no_auto_collection

    # 如果提供了 TFS PAT，自动获取工作项详情
    if args.tfs_pat or os.environ.get("TFS_PAT"):
        pat = args.tfs_pat or os.environ.get("TFS_PAT")
        if auto_collection:
            print(f"自动查找工作项 {args.work_item_id}...")
            work_item, collection = fetch_work_item_auto_collection(args.work_item_id, pat)
        else:
            work_item = fetch_work_item(args.work_item_id, pat, args.tfs_collection)

        if not work_item:
            print(f"❌ 无法获取工作项 {args.work_item_id} 详情")
            return

        # 打印工作项基本信息
        print(f"\n=== 工作项信息 ===")
        print(f"标题: {work_item.get('fields', {}).get('System.Title', '')}")
        print(f"类型: {work_item.get('fields', {}).get('System.WorkItemType', '')}")
        print(f"状态: {work_item.get('fields', {}).get('System.State', '')}")

        # 如果手动指定了 FTP URL，添加到工作项数据
        if args.ftp_url:
            work_item.setdefault("connections", [])
            for ftp_url in args.ftp_url:
                work_item["connections"].append({"type": "hyperlink", "url": ftp_url})
    else:
        # 无 TFS PAT 时，需要手动提供 FTP URL 或 JSON 文件
        if args.work_item_json:
            with open(args.work_item_json, encoding="utf-8") as f:
                work_item = json.load(f)
            work_item.setdefault("id", args.work_item_id)
        else:
            work_item = {"id": args.work_item_id}

        if args.ftp_url:
            work_item.setdefault("connections", [])
            for ftp_url in args.ftp_url:
                work_item["connections"].append({"type": "hyperlink", "url": ftp_url})

    # 下载制品包
    if include_related and (args.tfs_pat or os.environ.get("TFS_PAT")):
        result = download_with_related(
            work_item,
            args.output,
            include_attachments=args.with_attachments,
            tfs_pat=args.tfs_pat,
            tfs_collection=args.tfs_collection,
            auto_collection=auto_collection
        )
    else:
        # 仅下载主需求
        result = download_artifacts(
            work_item,
            args.output,
            include_attachments=args.with_attachments,
            include_related=False
        )

    print(f"\n结果: {result['work_item_id']}")
    print(f"文件夹: {result.get('folder_name', result['work_item_id'])}")
    print(f"发布时间: {result.get('publish_date', '未知')}")
    print(f"FTP: {'找到' if result['ftp']['found'] else '未找到'}")
    if result['ftp']['found']:
        print(f"文件数: {len(result['ftp']['files'])}")

    # 如果主需求无 FTP 但有相关需求制品包
    if not result['ftp']['found'] and result.get('related', {}).get('items'):
        total_related_files = sum(len(item.get('ftp', {}).get('files', [])) for item in result['related']['items'])
        if total_related_files > 0:
            print(f"\n💡 制品包来自相关需求，共 {total_related_files} 个文件")


if __name__ == "__main__":
    main()