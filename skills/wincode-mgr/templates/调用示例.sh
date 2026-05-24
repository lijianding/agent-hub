#!/usr/bin/env bash
# WinCode 调用示例 v1.1.0

# 推荐：先把令牌存到 ~/.config/wincode/config.json
# 如需临时覆盖，也可直接 export
# export WINCODE_TOKEN='请替换为你的 Token'

# 查询 skills
python scripts/wincode_api.py \
  --show-config \
  --path '/open-api/skills?sortBy=name&sortOrder=asc&search=&page=1&pageSize=20'

# 查询 mcp
python scripts/wincode_api.py \
  --path '/open-api/mcp?sortBy=name&search=&page=1&pageSize=20&isLoggedIn=true'

# 读取某个 skill 的 SKILL.md
python scripts/wincode_api.py \
  --path '/open-api/skills/trace-analysis/items?itemPath=/SKILL.md'

# 下载 skill
python scripts/wincode_api.py \
  --path '/open-api/skills/trace-analysis/download' \
  --download ~/Downloads/trace-analysis.zip

# 查看某个 MCP 详情（注意这里使用数值 ID）
python scripts/wincode_api.py \
  --path '/open-api/mcp/6?isLoggedIn=true'

# MCP 下载接口已探测到，但当前 Bearer Token 会返回 401，使用前需确认额外鉴权方式
python scripts/wincode_api.py \
  --method POST \
  --path '/open-api/mcp/6/download'
