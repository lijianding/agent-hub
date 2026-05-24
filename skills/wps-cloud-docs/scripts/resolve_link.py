#!/usr/bin/env python3
"""Resolve basic metadata from a WPS/KDocs shared URL."""

from __future__ import annotations

import argparse
import json
import re
import sys
from urllib.parse import urlparse


SHORT_LINK_RE = re.compile(r"/l/([A-Za-z0-9_-]+)")


def resolve(url: str) -> dict:
    parsed = urlparse(url)
    match = SHORT_LINK_RE.search(parsed.path)
    return {
        "input": url,
        "scheme": parsed.scheme,
        "host": parsed.netloc,
        "path": parsed.path,
        "short_link_id": match.group(1) if match else None,
        "is_kdocs": parsed.netloc.endswith("kdocs.cn") or parsed.netloc.endswith("wps.cn"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Resolve a WPS/KDocs shared link.")
    parser.add_argument("url")
    args = parser.parse_args()
    json.dump(resolve(args.url), sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
