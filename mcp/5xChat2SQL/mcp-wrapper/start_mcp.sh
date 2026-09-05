#!/bin/bash
# MCP Wrapper 启动脚本

echo "Starting 5xChat2SQL MCP Wrapper..."

# 检查 Python 是否安装
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 is not installed"
    exit 1
fi

# 安装依赖
echo "Installing dependencies..."
pip3 install -r requirements.txt -q

# 启动 MCP 服务器
echo "Running MCP server..."
python3 mcp_server.py