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
2. 如果不存在或无效，提示用户输入凭据
3. 调用登录 API：`POST /wxp/training/web/pmisLogin`
4. 保存到本地文件：`accessToken`, `userCode`, `userNote`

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

### 2026-03-24

- 更新 Base URL 为 `https://draft.winning.com.cn/backend`
- 所有 API 请求添加 `X-SOURCE: AGENT` header 标识来源