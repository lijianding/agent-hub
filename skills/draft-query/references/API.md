# Draft Query API Reference

## Base URL

```
https://draft.winning.com.cn/backend
```

⚠️ **重要**: 此 BASE_URL 为固定值，不可更改。所有 API 端点都是基于此 URL 的路径。

**完整 API 地址示例**:
- 医院列表：`https://draft.winning.com.cn/backend/wxp/draft/issue/sheet/queryMyCustomerList`
- 底稿列表：`https://draft.winning.com.cn/backend/wxp/draft/issue/sheet/normal`
- 底稿详情：`https://draft.winning.com.cn/backend/wxp/draft/issue/sheet/find`

## Common Headers

所有 API 请求必须携带以下 Headers：

```
Content-Type: application/json
X-USER-CODE: {userCode}
X-AGENT-TOKEN: {accessToken}
X-SOURCE: AGENT
```

| Header | 说明 | 来源 |
|--------|------|------|
| Content-Type | 内容类型 | 固定值 |
| X-USER-CODE | 用户编码 | 登录接口返回 |
| X-AGENT-TOKEN | 访问令牌 | 登录接口返回的 accessToken |
| X-SOURCE | 请求来源 | 固定值 `AGENT` |

## Response Codes

| Code | Meaning |
|------|---------|
| 20000 | Success |
| 40000 | Error |
| 429 | Rate limited |

## Endpoints

### 1. Query Hospital List

Get list of hospitals the user has access to.

**Request**

```
POST /wxp/draft/issue/sheet/queryMyCustomerList
```

**Body**

```json
{
  "keyWord": ""
}
```

**Response**

```json
{
  "code": 20000,
  "message": "成功",
  "data": [
    {
      "id": "445555569283049472",
      "userCode": "10909",
      "hospitalCode": "11980",
      "hospitalName": "卫宁健康未来医院",
      "province": "上海市",
      "city": "上海市",
      "favorite": true,
      "pinned": true,
      "projectId": "220",
      "projectManagerName": "刘军军(3958)"
    }
  ]
}
```

**Note**: Use `hospitalCode` as `hospitalId` in draft list query.

### 2. Query Draft List

Get all draft issue sheets (no pagination required).

**Request**

```
POST /wxp/draft/issue/sheet/normal
```

**Body**

```json
{
  "hospitalId": 11980,
  "viewId": "478355027632191488"
}
```

**Important**:
- `hospitalId`: Use `hospitalCode` from hospital list response (Integer type)
- `viewId`: Fixed to `"478355027632191488"`
- This API returns all drafts in a single request (no pagination needed)

**Response**

```json
{
  "code": 20000,
  "message": "成功",
  "data": {
    "list": [
      {
        "sheetId": 1001,
        "title": "门诊挂号优化需求",
        "type": "2",
        "level": "1",
        "status": 2
      }
    ],
    "draftCount": 0
  }
}
```

### 3. Query Draft Detail

Get detail of a specific draft sheet.

**Request**

```
POST /wxp/draft/issue/sheet/find
```

**Body**

```json
{
  "sheetId": 1001
}
```

## Error Responses

### 429 Rate Limited

```json
{
  "code": 429,
  "message": "请求过于频繁，请稍后再试"
}
```

### 40000 Error

```json
{
  "code": 40000,
  "message": "错误信息"
}
```