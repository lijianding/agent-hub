@echo off
REM MCP Wrapper 启动脚本

echo Starting 5xChat2SQL MCP Wrapper...

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    exit /b 1
)

REM 安装依赖
echo Installing dependencies...
pip install -r requirements.txt -q

REM 启动 MCP 服务器
echo Running MCP server...
python mcp_server.py