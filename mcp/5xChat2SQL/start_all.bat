@echo off
REM 5xChat2SQL 一键启动脚本
REM 启动 FastAPI 服务和 MCP 包装器

echo ============================================
echo  5xChat2SQL 一键启动脚本
echo ============================================
echo.

REM 步骤 1: 检查 Python
echo [步骤 1] 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] Python 未安装或不在 PATH 中
    pause
    exit /b 1
)
echo [成功] Python 已安装

REM 步骤 2: 检查依赖
echo.
echo [步骤 2] 检查 MCP SDK 依赖...
python -c "import mcp" >nul 2>&1
if errorlevel 1 (
    echo [安装] 正在安装 MCP SDK...
    python -m pip install mcp httpx -q
)
echo [成功] MCP SDK 已就绪

REM 步骤 3: 检查 FastAPI 服务依赖
echo.
echo [步骤 3] 检查 FastAPI 依赖...
cd /d "D:\agent-hub\mcp\5xChat2SQL\mcp-server"
python -c "import fastapi" >nul 2>&1
if errorlevel 1 (
    echo [安装] 正在安装 FastAPI 依赖...
    pip install -r requirements.txt -q
)
echo [成功] FastAPI 依赖已就绪

REM 步骤 4: 检查 .env 配置
echo.
echo [步骤 4] 检查数据库配置...
if not exist ".env" (
    echo [警告] .env 文件不存在
    echo [提示] 请先配置数据库连接:
    echo   1. 复制 .env.example 为 .env
    echo   2. 编辑 .env 设置数据库连接信息
    echo.
    echo 按任意键继续启动（数据库功能可能无法使用）...
    pause >nul
) else (
    echo [成功] 配置文件已存在
)

REM 步骤 5: 启动 FastAPI 服务
echo.
echo [步骤 5] 启动 FastAPI 服务...
echo [提示] 服务将在 http://localhost:8000 运行
echo [提示] API 文档: http://localhost:8000/docs
echo.
start "5xChat2SQL FastAPI" cmd /k python main.py
echo [成功] FastAPI 服务已启动

REM 等待服务启动
timeout /t 3 /nobreak >nul

REM 步骤 6: 检查服务状态
echo.
echo [步骤 6] 验证服务状态...
python -c "import httpx; r=httpx.get('http://localhost:8000'); print('服务响应:', r.status_code)" >nul 2>&1
if errorlevel 1 (
    echo [警告] 服务可能未完全启动，请稍候
) else (
    echo [成功] 服务已响应
)

echo.
echo ============================================
echo  启动完成！
echo ============================================
echo.
echo  FastAPI 服务: http://localhost:8000
echo  API 文档: http://localhost:8000/docs
echo.
echo  MCP 配置文件:
echo    - C:\Users\Admin\.mcp.json
echo    - D:\agent-hub\.mcp.json
echo.
echo  下一步:
echo    1. 重启 Claude Code 使 MCP 加载
echo    2. 在 Claude 中使用 /mcp list 查看状态
echo.
pause