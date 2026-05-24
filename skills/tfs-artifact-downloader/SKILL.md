---
name: tfs-artifact-downloader
description: TFS 制品包下载工具 - 从 TFS 链接页签 Hyperlink 中提取 FTP 制品路径并下载制品包。支持自动集合查找、下载相关需求制品包、主需求无FTP时自动检查相关需求。文件夹命名包含发布时间和相关需求标识。
tags: [tfs, ftp, download, artifact, hyperlink, related, auto-collection]
allowed-tools: [Bash, mcp__tfs2018__tfs_get_work_item, mcp__tfs2018__tfs_get_work_item_relations]
output_format: markdown
metadata:
  author: z_tf
  version: '15.0.0'
  update: '新增自动集合查找功能、主需求无FTP时自动检查并下载相关需求制品包'
---

# TFS 制品包下载工具

从 FTP 服务器下载制品包，附件下载可配置（默认不下载）。FTP 路径从需求"链接"页签中的 Hyperlink 获取。**支持自动下载相关需求制品包**。

## 主要功能

1. **下载主需求制品包** - 从 TFS 链接页签 Hyperlink 获取 FTP 路径
2. **下载相关需求制品包** - 自动识别 Related 链接并下载相关需求制品包
3. **智能文件夹命名** - 包含发布时间和相关需求标识

## FTP 路径来源

必须先调用 `tfs_get_work_item_relations`：

```json
{
  "id": 1690305,
  "direction": "all"
}
```

返回的数据格式：

```json
{
  "workItemId": 1690305,
  "relations": [
    { "type": "child", "relationType": "hierarchy", "id": 1731682 },
    { "type": "hyperlink", "relationType": "hyperlink", "url": "ftp://...", "comment": "需求发布地址" },
    { "type": "related", "relationType": "related", "id": 1764545 }
  ],
  "hyperlinks": [
    { "type": "hyperlink", "url": "ftp://vstssvr.winning.com.cn/医院产品总部/THIS/2025/04/1690305", "comment": "需求发布地址" }
  ],
  "summary": { "hierarchy": 3, "hyperlinks": 1, "artifacts": 0, "related": 1, "total": 5 }
}
```

## 相关需求识别

从 `relations` 中识别 `type: "related"` 或 `rel: "System.LinkTypes.Related"`：

- 主需求 1690305 有相关需求 1764545
- 自动获取相关需求详情并下载其 FTP 制品包

## 文件夹命名规则

| 类型 | 格式 | 示例 |
|------|------|------|
| 主需求 | `{需求号}_{发布时间}` | `1690305_202504` |
| 相关需求 | `{需求号}_相关需求_{主需求号}_{发布时间}` | `1764545_相关需求_1690305_202504` |

发布时间来源优先级：
1. FTP 路径中的日期：`ftp://.../2025/04/1690305` → `202504`
2. TFS ChangedDate 字段 → `20250908`

## 配置

配置文件 `config/ftp-config.json`：

```json
{
  "auth": { "username": "ftp_user", "password": "ftp_pass" },
  "download_attachments": false,
  "download_related": true,
  "verbose": false
}
```

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| `download_attachments` | false | 是否下载 TFS 附件 |
| `download_related` | true | 是否下载相关需求制品包 |
| `verbose` | false | 显示详细下载日志 |

## 使用示例

```
用户: "下载需求 1690305 的制品包"          # 下载主需求+相关需求
用户: "下载需求 1690305 的 FTP 制品包"     # 仅 FTP
用户: "下载需求 1690305 的附件"            # 仅附件
用户: "仅下载需求 1690305 主需求制品包"    # 不下载相关需求
```

## 执行流程

1. 从 TFS 获取工作项详情和连接信息
2. 从 `hyperlinks` 或 `relations` 中解析 FTP 超链接
3. 验证 FTP 路径是否存在且路径尾部匹配需求号
4. 递归下载 FTP 制品包到 `{需求号}_{发布时间}` 目录
5. 提取相关需求 ID 并获取相关需求详情
6. 下载每个相关需求的 FTP 制品包到 `{相关需求号}_相关需求_{主需求号}_{发布时间}` 目录
7. 汇总下载结果

## 脚本调用

下载主需求及相关需求：

```bash
python3 scripts/ftp_downloader.py \
  --work-item-id 1690305 \
  --tfs-pat "your_pat_token" \
  --tfs-collection WN_HIS \
  --output /Users/mac/WinCode/downloads
```

仅下载主需求：

```bash
python3 scripts/ftp_downloader.py \
  --work-item-id 1690305 \
  --ftp-url "ftp://vstssvr.winning.com.cn/医院产品总部/THIS/2025/04/1690305" \
  --no-related
```

## 测试验证

需求 1690305 测试结果：
- 主需求: `1690305_202504` - 5 个文件
- 相关需求: `1764545_相关需求_1690305_202504` - FTP 制品包
- 总计: 主需求 + 1 个相关需求制品包
