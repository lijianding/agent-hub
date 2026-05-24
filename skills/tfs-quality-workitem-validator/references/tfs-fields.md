# TFS 字段映射表

完整的TFS字段映射参考，用于构建WIQL查询语句或者查询结果字段显示。

## 系统字段 (System.*)

| 中文字段 | TFS字段 | 说明 |
|---------|---------|------|
| ID | System.Id | 工作项唯一标识符 |
| 标题 | System.Title | 工作项标题 |
| 描述 | System.Description | 详细描述内容(说明) |
| 工作项类型 | System.WorkItemType | 工作项类型（Bug、需求、任务等） |
| 状态 | System.State | 工作项当前状态 |
| 原因 | System.Reason | 状态变更原因 |
| 创建日期 | System.CreatedDate | 工作项创建日期 |
| 创建人 | System.CreatedBy | 工作项创建者 |
| 更改日期 | System.ChangedDate | 最后修改日期 |
| 更改人 | System.ChangedBy | 最后修改者 |
| 团队项目 | System.TeamProject | 所属团队项目 |
| 区域路径 | System.AreaPath | 区域路径 |
| 迭代路径 | System.IterationPath | 迭代路径 |
| 优先级 | System.AreaId | 区域ID |
| 迭代ID | System.IterationId | 迭代ID |
| 指派给 | System.AssignedTo | 分配给的人员 |
| 修订号 | System.Rev | 修订版本号 |
| 关闭日期 | System.ClosedDate | 关闭日期 |
| 关闭人 | System.ClosedBy | 关闭者 |

## 工作项类型字段 (Microsoft.VSTS.Common.*)

| 中文字段 | TFS字段 | 说明 |
|---------|---------|------|
| 严重性 | Microsoft.VSTS.Common.Severity | 严重程度（仅Bug） |
| 优先级 | Microsoft.VSTS.Common.Priority | 优先级 |
| 激活日期 | Microsoft.VSTS.Common.ActivatedDate | 激活日期 |
| 激活人 | Microsoft.VSTS.Common.ActivatedBy | 激活人 |
| 解决日期 | Microsoft.VSTS.Common.ResolvedDate | 解决日期 |
| 解决人 | Microsoft.VSTS.Common.ResolvedBy | 解决人 |
| 目标日期 | Microsoft.VSTS.Common.TargetResolveDate | 目标解决日期 |
| 风险 | Microsoft.VSTS.Common.Risk | 风险等级 |
| 堆栈级别 | Microsoft.VSTS.Common.StackRank | 堆栈排序 |
| 积压工作优先级 | Microsoft.VSTS.Common.BacklogPriority | 积压工作优先级 |
| 值域 | Microsoft.VSTS.Common.ValueArea | 值域（Business、Architecture） |
| 水印 | Microsoft.VSTS.Common.Watermark | 水印 |
| 专业 | Microsoft.VSTS.Common.Discipline | 专业领域（开发、测试等） |
| 需求分析 | Winning.Demand.Analysis | 需求分析（需求分析内容） |

## CMMI字段 (Microsoft.VSTS.CMMI.*)

| 中文字段 | TFS字段 | 说明 |
|---------|---------|------|
| 录入知识库 | Microsoft.VSTS.CMMI.KnowledgeBase | 知识库关联（是/否） |
| 复盘人 | Microsoft.VSTS.CMMI.ReviewedBy | 复盘人 |
| 复盘日期 | Microsoft.VSTS.CMMI.ReviewedDate | 复盘日期 |
| 测试人 | Microsoft.VSTS.CMMI.TestedBy | 测试人 |
| 测试日期 | Microsoft.VSTS.CMMI.TestedDate | 测试日期 |
| 需要测试 | Microsoft.VSTS.CMMI.RequiresTest | 是否需要测试（必须测试/不需要测试） |
| 需求类型 | Microsoft.VSTS.CMMI.RequirementType | 需求类型（功能性的/接口） |
| 已阻止 | Microsoft.VSTS.CMMI.Blocked | 是否被阻止（是/否） |
| 阻止原因 | Winning.Blocked.Reason | 阻止原因 |


## Agile字段 (Microsoft.VSTS.Agile.*)

| 中文字段 | TFS字段 | 说明 |
|---------|---------|------|
| 故事点 | Microsoft.VSTS.Agile.StoryPoints | 故事点数 |
| 风险 | Microsoft.VSTS.Agile.Risk | 风险 |

## Scrum字段 (Microsoft.VSTS.Scheduling.*)

| 中文字段 | TFS字段 | 说明 |
|---------|---------|------|
| 剩余工作 | Microsoft.VSTS.Scheduling.RemainingWork | 剩余工作小时数 |
| 原始估算 | Microsoft.VSTS.Scheduling.OriginalEstimate | 原始估算小时数 |
| 完成工作 | Microsoft.VSTS.Scheduling.CompletedWork | 已完成工作小时数 |
| 开始日期 | Microsoft.VSTS.Scheduling.StartDate | 开始日期 |
| 完成日期 | Microsoft.VSTS.Scheduling.FinishDate | 完成日期 |

## 链接字段

| 中文字段 | TFS字段 | 说明 |
|---------|---------|------|
| 链接类型 | System.Links.LinkType | 链接类型 |
| 相关工作项ID | System.Links.RelatedWorkItemId | 相关工作项ID |

## 附件字段

| 中文字段 | TFS字段 | 说明 |
|---------|---------|------|
| 附件名称 | System.AttachedFile.FileName | 附件文件名 |
| 附件大小 | System.AttachedFile.FileSize | 附件文件大小 |

## 其他常用字段

| 中文字段 | TFS字段 | 说明 |
|---------|---------|------|
| 标签 | System.Tags | 标签列表（用分号分隔） |
| 产品分类 | RaD.Center | 产品分类 |
| 版本号 | Winning.Prod.Version | 产品版本号 （仅需求有）|
| 产品名称 | Winning.Product.Name | 产品名称 |
| 模块名称 | Winning.Module.Name | 模块名称 （仅需求有）|
| 实施名 | Pmis.User.Name | 提单的实施人员 |
| 客户名称 | Winning.Custom.Name | 客户名称 | 仅需求有） |


## 审计字段

| 中文字段 | TFS字段 | 说明 |
|---------|---------|------|
| 授权人 | System.AuthorizedAs | 授权用户 |
| 授权日期 | System.AuthorizedDate | 授权日期 |
| 链接计数 | System.RelatedLinkCount | 相关链接数量 |
| 外部链接计数 | System.ExternalLinkCount | 外部链接数量 |
| 附件计数 | System.AttachedFileCount | 附件数量 |

## 常用字段组合

### Bug查询常用字段
- System.Id
- System.Title
- System.State
- System.CreatedDate
- System.CreatedBy
- System.ChangedDate
- System.ChangedBy
- Microsoft.VSTS.Common.Severity
- Microsoft.VSTS.Common.Priority
- Microsoft.VSTS.Common.ResolvedDate
- Microsoft.VSTS.Common.ResolvedBy
- System.AreaPath
- System.IterationPath
- System.AssignedTo

### 需求查询常用字段
- System.Id
- System.Title
- System.State
- System.CreatedDate
- System.CreatedBy
- System.ChangedDate
- System.ChangedBy
- Microsoft.VSTS.Common.Priority
- Microsoft.VSTS.CMMI.KnowledgeBase
- System.AreaPath
- System.IterationPath
- System.AssignedTo

### 任务查询常用字段
- System.Id
- System.Title
- System.State
- System.CreatedDate
- System.ChangedDate
- System.ChangedBy
- Microsoft.VSTS.Common.Discipline
- Microsoft.VSTS.Common.Priority
- System.AreaPath
- System.IterationPath
- System.AssignedTo
- Microsoft.VSTS.Scheduling.RemainingWork
- Microsoft.VSTS.Scheduling.OriginalEstimate

## 字段数据类型

| 字段类型 | 说明 | 示例 |
|---------|------|------|
| String | 字符串 | System.Title |
| DateTime | 日期时间 | System.CreatedDate |
| Integer | 整数 | System.Id |
| Boolean | 布尔值 | Microsoft.VSTS.CMMI.KnowledgeBase |
| Double | 双精度浮点数 | Microsoft.VSTS.Scheduling.RemainingWork |
| PlainText | 纯文本 | System.Description |
| HTML | HTML格式 | System.Description |

## 注意事项

1. **字段名大小写敏感**：TFS字段名严格区分大小写
2. **方括号引用**：在WIQL中使用方括号，如 `[System.Id]`
3. **字符串值引号**：字符串值使用单引号，如 `'Bug'`
4. **日期格式**：日期使用 `YYYY-MM-DD` 格式
5. **日期比较**：
   - `>= '2026-01-19'`：从该日期开始（包含）
   - `> '2026-01-19'`：从该日期之后（不包含）
   - `<= '2026-01-22'`：到该日期为止（包含）
   - `< '2026-01-22'`：到该日期之前（不包含）
6. **布尔值**：布尔字段使用 `'True'` 或 `'False'` 或 `'是'` 或 `'否'`
7. **多值字段**：标签等多值字段用分号分隔，如 `'标签1;标签2;标签3'`
8. **转义**：单引号需要用两个单引号转义，如 `O''Connor`
