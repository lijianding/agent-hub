"""
设置数据库密码到 Windows Credential Manager

用法：
    python scripts/set_db_password.py

将从 .env 文件中读取 DB_PASSWORD，写入 Windows Credential Manager。
写入成功后，可安全删除 .env 中的 DB_PASSWORD 行（不影响其他配置）。
"""

import os
import sys

# 将项目根目录加入 sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils.wcm_helper import set_password, get_password


def main():
    # 尝试从 .env 获取当前密码
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    password = None

    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("DB_PASSWORD="):
                    # 去掉可能存在的引号
                    raw = line.split("=", 1)[1].strip().strip("\"'")
                    if raw and raw != "your_password":
                        password = raw
                    break

    if not password:
        print("未在 .env 中找到 DB_PASSWORD，请输入：")
        import getpass
        password = getpass.getpass("数据库密码: ")

    target = "5xChat2SQL_DB"
    success = set_password(target, password)

    if success:
        print(f"✅ 密码已成功写入 Windows Credential Manager (目标: {target})")

        # 验证
        verify = get_password(target)
        if verify == password:
            print("✅ 验证通过：读取结果一致")
        else:
            print("⚠️ 验证失败：读取结果不匹配")

        print()
        print("下一步：可安全删除 .env 文件中的 DB_PASSWORD 行，")
        print("        或保留作为 WCM 不可用时的回退。")
    else:
        print("❌ 写入失败，请确认你在 Windows 系统上运行此脚本。")
        sys.exit(1)


if __name__ == "__main__":
    main()