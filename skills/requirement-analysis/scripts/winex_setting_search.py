#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinexSettingSkill 远程调用脚本
通过 HTTP API 访问 MCP 服务器的 Winex 配置查询工具
"""

import sys
import json
import httpx
import argparse
from typing import List, Dict, Any

# MCP 服务器配置
DEFAULT_MCP_URL = "https://api-studio.xyz/mcp/messages"
DEFAULT_API_KEY = "dep-wn-search-key"
DEFAULT_TOOL_NAME = "WinexSettingSkill-search_winex_settings"


class WinexSettingSearchClient:
    """WinexSettingSkill 客户端"""

    def __init__(self, base_url: str = DEFAULT_MCP_URL, api_key: str = DEFAULT_API_KEY):
        self.base_url = base_url
        self.api_key = api_key

    def search(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        搜索 Winex 配置

        Args:
            query: 搜索关键词
            limit: 返回结果数量限制

        Returns:
            Winex 配置列表
        """
        try:
            url = f"{self.base_url}?apiKey={self.api_key}"

            payload = {
                "jsonrpc": "2.0",
                "method": "tools/call",
                "params": {
                    "name": DEFAULT_TOOL_NAME,
                    "arguments": {
                        "query": query
                    }
                },
                "id": 3
            }

            headers = {
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            response = httpx.post(url, json=payload, headers=headers, timeout=30.0)
            response.raise_for_status()

            result = response.json()

            if "result" in result and "content" in result["result"]:
                content_list = result["result"]["content"]

                for item in content_list:
                    if item.get("type") == "text":
                        text_content = item.get("text", "")
                        return self._parse_results(text_content)[:limit]

                return []
            elif "error" in result and result["error"]:
                error_msg = result["error"].get("message", "Unknown error")
                print(f"[ERROR] MCP Error: {error_msg}", file=sys.stderr)
                return []
            else:
                return []

        except httpx.TimeoutException:
            print(f"[ERROR] Request timeout", file=sys.stderr)
            return []
        except httpx.HTTPStatusError as e:
            print(f"[ERROR] HTTP Error {e.response.status_code}", file=sys.stderr)
            return []
        except Exception as e:
            print(f"[ERROR] Error searching winex settings: {e}", file=sys.stderr)
            return []

    def _parse_results(self, text: str) -> List[Dict[str, Any]]:
        """解析 Winex 配置搜索结果"""
        results = []
        import re

        # 匹配 "--- 来源: XXX ---" 格式
        pattern = r'--- 来源: (.+?) ---\n'
        matches = list(re.finditer(pattern, text))

        if not matches:
            # 如果没有匹配到标准格式，将整个文本作为一条结果
            clean_text = re.sub(r'找到 \d+ 条相关 Winex 配置：\n+', '', text)
            if clean_text.strip():
                results.append({
                    "header_path": "Search Result",
                    "file_name": "Unknown",
                    "content": clean_text.strip()
                })
            return results

        # 解析每个匹配项
        for i, match in enumerate(matches):
            source = match.group(1).strip()
            start_pos = match.end()

            if i + 1 < len(matches):
                end_pos = matches[i + 1].start()
            else:
                end_pos = len(text)

            content = text[start_pos:end_pos].strip()

            results.append({
                "header_path": source,
                "file_name": source,
                "content": content
            })

        return results


def format_results(results: List[Dict[str, Any]]) -> str:
    """格式化结果为可读文本"""
    if not results:
        return "No matching winex settings found."

    output = f"找到 {len(results)} 条相关 Winex 配置：\n\n"

    for result in results:
        header = result.get("header_path", "Unknown")
        content = result.get("content", "")

        output += f"--- 来源: {header} ---\n"
        output += f"{content}\n\n"

    return output


def main():
    parser = argparse.ArgumentParser(description="WinexSettingSkill 搜索工具")
    parser.add_argument("query", help="搜索关键词")
    parser.add_argument("--limit", "-l", type=int, default=5, help="返回结果数量限制（默认：5）")
    parser.add_argument("--json", "-j", action="store_true", help="以JSON格式输出")

    args = parser.parse_args()

    client = WinexSettingSearchClient()
    results = client.search(args.query, args.limit)

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(format_results(results))


if __name__ == "__main__":
    main()
