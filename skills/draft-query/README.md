# Draft Query Skill

底稿问题单查询技能，从底稿管理系统查询底稿问题单。

## 前置条件

**必须先完成认证**（二选一）：

1. **环境变量方式（推荐）**：在 `~/.zshrc` 中设置 `PMIS_USER_CODE` 和 `PMIS_PASSWORD`，自动完成认证
2. **手动方式**：先调用 `pmis-auth` 技能获取有效的 `accessToken` 和 `userCode`

```python
from pathlib import Path
import json
import os

AUTH_FILE = Path.home() / ".draft-manager" / "auth.json"

def ensure_auth() -> dict:
    # 1. 优先从缓存文件加载
    if AUTH_FILE.exists():
        with open(AUTH_FILE, "r", encoding="utf-8") as f:
            auth = json.load(f)
        if auth.get("accessToken"):
            return auth
    # 2. 尝试环境变量自动登录
    user_code = os.environ.get("PMIS_USER_CODE", "").strip()
    password = os.environ.get("PMIS_PASSWORD", "").strip()
    if user_code and password:
        # 调用登录接口并缓存 token...
        pass
    raise Exception("请先配置 PMIS_USER_CODE/PMIS_PASSWORD 环境变量或运行 pmis-auth 技能")
```

## API 配置

### Base URL

```
https://draft.winning.com.cn/backend
```

### 请求头

所有 API 请求必须携带以下 Headers：

| Header | 说明 | 值 |
|--------|------|-----|
| Content-Type | 内容类型 | `application/json` |
| X-USER-CODE | 用户编码 | 登录接口返回的 `userCode` |
| X-AGENT-TOKEN | 访问令牌 | 登录接口返回的 `accessToken` |
| X-SOURCE | 请求来源 | `AGENT` |

### 请求示例

```python
headers = {
    "Content-Type": "application/json",
    "X-USER-CODE": auth["userCode"],
    "X-AGENT-TOKEN": auth["accessToken"],
    "X-SOURCE": "AGENT"
}
```

## 限流说明

后端通过 `@RateLimit` 注解实现限流。

| 维度 | 时间窗口 | 最大请求数 |
|------|----------|------------|
| IP + userCode | 60秒 | 30次 |

遇到 429 错误时，请等待 60 秒后重试。

详见 [RATE_LIMITING.md](references/RATE_LIMITING.md)

## API 端点

### 1. 查询医院列表

```
POST /wxp/draft/issue/sheet/queryMyCustomerList
Headers: Content-Type: application/json, X-USER-CODE: {userCode}, X-AGENT-TOKEN: {accessToken}, X-SOURCE: AGENT
Body: {"keyWord": ""}
```

返回 `hospitalCode`，用作底稿查询的 `hospitalId`。

### 2. 查询底稿列表

```
POST /wxp/draft/issue/sheet/normal
Headers: Content-Type: application/json, X-USER-CODE: {userCode}, X-AGENT-TOKEN: {accessToken}, X-SOURCE: AGENT
Body: {
  "hospitalId": 11980,
  "viewId": "478355027632191488",
  "paginationInfo": {"currentPage": 1, "pageSize": 20}
}
```

完整 API 文档见 [API.md](references/API.md)

## 脚本文件

| 文件 | 说明 |
|------|------|
| `scripts/query.py` | 完整查询实现 |

## 错误处理

| Code | 含义 | 处理方式 |
|------|------|----------|
| 429 | 限流 | 等待 60 秒后重试 |
| 401 | 认证过期 | 重新运行 pmis-auth |
| 403 | 无权限 | 通知用户 |
| 500 | 服务器错误 | 稍后重试 |

## 依赖关系

- **依赖**: `pmis-auth` 技能进行认证

## 更新日志

### 2026-07-15

- 新增环境变量自动认证：无缓存 token 时从 `PMIS_USER_CODE` / `PMIS_PASSWORD` 自动登录
- skill 代码中不包含任何明文密码

### 2026-03-24

- 更新 Base URL 为 `https://draft.winning.com.cn/backend`
- 所有 API 请求添加 `X-AGENT-TOKEN` header（值为 accessToken）
- 所有 API 请求添加 `X-SOURCE: AGENT` header 标识来源