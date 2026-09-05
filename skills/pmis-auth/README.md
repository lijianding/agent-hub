# PMIS Authentication Skill

PMIS 系统认证技能，提供用户认证功能并保存令牌到本地供后续 API 调用使用。

## 快速开始

```python
from scripts.auth import ensure_authenticated

auth = ensure_authenticated()
print(f"认证用户: {auth['userNote']}")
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
| X-SOURCE | 请求来源 | `AGENT` |

## 认证流程

1. 检查本地认证文件 `~/.draft-manager/auth.json`
2. 如果不存在或无效，尝试从环境变量 `PMIS_USER_CODE` + `PMIS_PASSWORD` 自动登录
3. 如果环境变量未设置，提示用户手动输入凭据
4. 调用登录 API：`POST /wxp/training/web/pmisLogin`
5. 保存到本地文件：`accessToken`, `userCode`, `userNote`

## 环境变量认证（推荐）

在 `~/.zshrc` 中配置环境变量，可实现免手动输入自动认证：

```bash
export PMIS_USER_CODE="你的工号"
export PMIS_PASSWORD="你的密码"
```

> **安全提示**：密码仅存储在本地 shell 配置文件中，skill 代码中不包含任何明文密码。

## 本地认证文件

### 存储位置

```
~/.draft-manager/auth.json
```

Windows: `C:\Users\{username}\.draft-manager\auth.json`

### 文件格式

```json
{
  "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "userCode": "10909",
  "userNote": "涂勇",
  "updatedAt": "2026-03-23T10:00:00Z"
}
```

## 脚本文件

| 文件 | 说明 |
|------|------|
| `scripts/auth.py` | 完整认证实现 |
| `scripts/check_auth.py` | 验证本地认证文件 |

## 依赖关系

- **被依赖**: `draft-query` 技能及其他底稿管理技能
- **依赖**: 无

## 更新日志

### 2026-07-15

- 新增环境变量认证：优先从 `PMIS_USER_CODE` / `PMIS_PASSWORD` 自动登录，无需手动输入
- 认证优先级调整为：缓存文件 → 环境变量 → 手动输入
- skill 代码中不包含任何明文密码

### 2026-03-24

- 更新 Base URL 为 `https://draft.winning.com.cn/backend`
- 所有 API 请求添加 `X-SOURCE: AGENT` header 标识来源