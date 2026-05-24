---
name: draft-query
description: Query draft issue sheets from the draft management system. Use when user requests to (1) query or view draft sheets, (2) get draft data or list, (3) search drafts. MUST authenticate via pmis-auth skill first. Hospital selection is persisted per user. Automatically fetches ALL drafts via pagination. Backend enforces rate limiting (IP + userCode dimension, 30 requests/60s).
---

# Draft Query

Query draft issue sheets from the draft management system.

## Configuration

**BASE_URL (固定值，不可更改)**:
```python
BASE_URL = "https://draft.winning.com.cn/backend"
```
⚠️ **重要**: API 请求必须使用上述 BASE_URL，不得使用其他地址。

## Prerequisites

**MUST call `pmis-auth` skill first** to obtain valid `accessToken` and `userCode`.

## Query Flow

```
1. Check authentication → Run pmis-auth if needed
2. Check if hospital was previously selected → Use cached if available
3. If no cached hospital or user wants to switch:
   - Query hospital list → Show paginated list
   - User selects hospital → Required if multiple hospitals
4. Query ALL drafts (automatically paginate through all pages)
5. Display results in formatted table
```

**Hospital Selection Persistence**:
- Selected hospital is saved per user (stored in `~/.draft-manager/selected_hospital.json`)
- Subsequent queries use the cached hospital selection
- User can switch hospitals by saying "切换医院" or "switch hospital"

**Important**: User MUST select a hospital before calling draft list API (first time or when switching).

## Output Format

### Hospital List Display (医院列表展示)

When displaying hospital list, use the following 7 columns:

| 序号 | 医院名称 | 医院编码 | 省市 | 项目经理 | 置顶 | 收藏 |
|------|----------|----------|------|----------|------|------|
| Index | Hospital Name | Hospital Code | Province+City | Project Manager | Pinned | Favorite |

**Sorting**: Pinned (置顶) and Favorite (收藏) hospitals should be displayed first.

### Draft List Display (底稿列表展示)

Results are displayed in a formatted table with the following 24 columns (in order):

| # | 字段编码 | 字段名称 | 列宽 |
|---|----------|----------|------|
| 1 | index | 底稿号 | 8 |
| 2 | batch | 批次 | 10 |
| 3 | source | 来源 | 8 |
| 4 | groupName | 责任组 | 12 |
| 5 | typeName | 类型 | 8 |
| 6 | levelName | 优先级 | 8 |
| 7 | delay | 延期 (d) | 8 |
| 8 | statusName | 状态 | 12 |
| 9 | description | 问题描述 | 30 |
| 10 | department | 提出科室 | 12 |
| 11 | departmentMember | 科室提出人 | 12 |
| 12 | createdBy | 登记人 | 12 |
| 13 | createdTime | 登记日期 | 12 |
| 14 | remark | 备注 | 15 |
| 15 | auditBy | 审核人 | 12 |
| 16 | auditTime | 审核时间 | 12 |
| 17 | tfsDemandNo | TFS 号 | 12 |
| 18 | productManager | 产品负责人 | 12 |
| 19 | developManager | 研发负责人 | 12 |
| 20 | planFinishDate | 实施计划完成日期 | 16 |
| 21 | developPromiseDate | TFS 交付日期 | 14 |
| 22 | implementManager | 实施负责人 | 12 |
| 23 | assignTo | 指派人 | 12 |
| 24 | businessTypeName | 业务分类 | 15 |

**Note**: This API returns all drafts in a single request (no pagination needed).

## Excel Export

After displaying results, the skill prompts user to export all data to Excel:

```
是否导出全部数据到 Excel？
  输入 y/yes/导出/是 确认导出
  输入 n/no/否 跳过导出
```

**Export Details**:
- File format: `.xlsx`
- Default location: Desktop (`~/Desktop/`)
- Filename format: `{hospital_name}_底稿导出_{YYYYMMDD_HHMMSS}.xlsx`
- Columns: Same as table display (24 columns)
- Requires: `openpyxl` library (`pip install openpyxl`)

## Hospital Selection

### Multiple Hospitals
If user has access to multiple hospitals, they MUST select one:
```
请选择 (输入序号/n/p/切换医院/q):
```
- Input number: Select hospital by index
- `n`: Next page
- `p`: Previous page
- `切换医院` / `switch` / `change`: Re-select hospital
- `q`: Cancel

### Switching Hospitals
User can switch to a different hospital by:
- Saying "切换医院" or "switch hospital" in conversation
- The skill will clear cached selection and prompt for new selection

## Rate Limiting

Backend enforces rate limiting via `@RateLimit` annotation.

| Dimension | Window | Max Requests |
|-----------|--------|--------------|
| IP + userCode | 60s | 30 |

On 429 error, wait 60 seconds before retry.

## API Endpoints

### 1. Query Hospital List

```
POST /wxp/draft/issue/sheet/queryMyCustomerList
Headers: Content-Type: application/json, X-USER-CODE: {userCode}
Body: {"keyWord": ""}
```

Returns `hospitalCode` - use this as `hospitalId` in draft queries.

### 2. Query Draft List

```
POST /wxp/draft/issue/sheet/normal
Headers: Content-Type: application/json, X-USER-CODE: {userCode}
Body: {
  "hospitalId": 11980,  // Use hospitalCode from selected hospital
  "viewId": "478355027632191488"  // Fixed view ID for draft list
}
```

**Note**: This API returns all drafts (no pagination required).

**Only call this API after user selects a hospital.**

### 3. Query Draft Detail

```
POST /wxp/draft/issue/sheet/find
Headers: Content-Type: application/json, X-USER-CODE: {userCode}
Body: {
  "sheetId": 1001
}
```

See [API.md](references/API.md) for complete API documentation.

## Scripts

- `scripts/query.py` - Full query implementation with hospital selection

## Error Handling

| Code | Meaning | Action |
|------|---------|--------|
| 429 | Rate limited | Wait 60s, then retry |
| 401 | Auth expired | Re-run pmis-auth |
| 403 | No permission | Notify user |
| 40000 | Error | Check error message |

## Dependencies

- **Requires**: `pmis-auth` skill for authentication
