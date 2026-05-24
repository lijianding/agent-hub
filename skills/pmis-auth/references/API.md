# PMIS Authentication API Reference

## Base URL

```
https://draft.winning.com.cn/backend
```

⚠️ **重要**: 此 BASE_URL 为固定值，不可更改。

## Login Endpoint

### Request

- **URL**: `POST /wxp/training/web/pmisLogin`
- **Headers**:
  ```
  Content-Type: application/json
  X-SOURCE: AGENT
  ```
- **Body**:
  ```json
  {
    "userCode": "string",
    "password": "string"
  }
  ```

### Response

#### Success (200)

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "userCode": "tuyong",
    "userNote": "涂勇 (tuyong)"
  }
}
```

#### Failure

```json
{
  "code": 500,
  "message": "登录失败",
  "data": null
}
```

## Local Auth File

### Location

```
~/.draft-manager/auth.json
```

Windows: `C:\Users\{username}\.draft-manager\auth.json`

### Format

```json
{
  "accessToken": "string",
  "userCode": "string",
  "userNote": "string",
  "updatedAt": "2026-03-23T10:00:00Z"
}
```

### Required Fields

| Field | Type | Description |
|-------|------|-------------|
| accessToken | string | JWT token for API authentication |
| userCode | string | User's PMIS code |
| userNote | string | User's display name |
| updatedAt | string | ISO 8601 timestamp of last update |

## Error Handling

| Error | Handling |
|-------|----------|
| Empty credentials | Prompt user to re-enter |
| Invalid password | Show error, allow retry |
| User not found | Check account validity |
| Network error | Retry with backoff |