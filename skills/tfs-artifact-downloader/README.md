# TFS 制品包下载工具

从 TFS 需求链接页签中提取 FTP 制品路径并自动下载制品包。**支持下载相关需求制品包**。

## 目录结构

```
tfs-artifact-downloader/
├── README.md           # 使用说明文档
├── SKILL.md            # Skill 元数据定义
├── config/
│   └── ftp-config.json # FTP 认证配置
└── scripts/
    └── ftp_downloader.py # FTP 下载核心脚本
```

## 主要功能

| 功能 | 说明 |
|------|------|
| **下载主需求制品包** | 从 TFS 链接页签 Hyperlink 获取 FTP 路径 |
| **下载相关需求制品包** | 自动识别 Related 链接并下载相关需求制品包 |
| **智能文件夹命名** | 包含发布时间和相关需求标识 |
| **附件下载** | 可选下载 TFS 附件 |

## 快速使用

### 方式一：通过 Skill 调用（推荐）

```
用户: "下载需求 1690305 的制品包"          # 下载主需求+相关需求
用户: "下载需求 1690305 的 FTP 制品包"     # 仅 FTP
用户: "仅下载需求 1690305 主需求制品包"    # 不下载相关需求
```

### 方式二：直接调用脚本

```bash
# 下载主需求及相关需求
python3 scripts/ftp_downloader.py \
  --work-item-id 1690305 \
  --tfs-pat "your_pat_token" \
  --tfs-collection WN_HIS \
  --output /Users/mac/WinCode/downloads

# 仅下载主需求
python3 scripts/ftp_downloader.py \
  --work-item-id 1690305 \
  --ftp-url "ftp://vstssvr.winning.com.cn/医院产品总部/THIS/2025/04/1690305" \
  --no-related
```

## 相关需求识别

从 TFS 链接信息中识别 `System.LinkTypes.Related` 类型链接：

| TFS API 格式 | MCP 新格式 |
|--------------|-----------|
| `{ rel: "System.LinkTypes.Related", url }` | `{ type: "related", id: 1764545 }` |

示例：主需求 1690305 有相关需求 1764545，脚本自动获取相关需求详情并下载其 FTP 制品包。

## 文件夹命名规则

| 类型 | 格式 | 示例 |
|------|------|------|
| 主需求 | `{需求号}_{发布时间}` | `1690305_202504` |
| 相关需求 | `{需求号}_相关需求_{主需求号}_{发布时间}` | `1764545_相关需求_1690305_202504` |

**发布时间来源优先级**：

1. FTP 路径中的日期：`ftp://.../2025/04/1690305` → `202504`
2. TFS ChangedDate 字段：`2025-09-08T00:56:05.817Z` → `20250908`

## 配置说明

### 一、TFS 账号配置

TFS 认证通过 WinCode 应用配置，**不在本 skills 中配置**。

#### 配置步骤

1. 打开 WinCode 应用
2. 进入 **设置** → **TFS 配置**
3. 配置以下信息：

| 配置项 | 说明 |
|--------|------|
| TFS 服务器地址 | `http://tfs2018-web.winning.com.cn:8080` |
| PAT Token | 从 TFS Web Portal 生成 |

#### PAT Token 生成方法

1. 登录 TFS Web Portal: http://tfs2018-web.winning.com.cn:8080
2. 点击右上角用户图标 → **Security**
3. 进入 **Personal Access Tokens** 页面
4. 点击 **Add** 创建新 Token：
   - **Name**: WinCode-MCP（自定义名称）
   - **Expiration**: 选择有效期（建议 90 天或更长）
   - **Scopes**: 勾选以下权限
     - **Work Items**: Read & Write
     - **Code**: Read
     - **Project**: Read

5. 点击 **Create Token**，复制生成的 Token
6. 将 Token 粘贴到 WinCode 的 TFS 配置中

### 二、FTP 认证配置

FTP 认证在本 skills 的配置文件中设置。

#### 配置文件位置

```
config/ftp-config.json
```

#### 配置示例

```json
{
  "_comment": "TFS 制品包下载工具配置文件",

  "auth": {
    "username": "dlj@winning.com.cn",
    "password": "your_password_here",
    "_comment": "FTP 服务器认证信息（vstssvr.winning.com.cn）"
  },

  "download_attachments": false,
  "_comment_download_attachments": "是否下载 TFS 附件（默认 false）",

  "download_related": true,
  "_comment_download_related": "是否下载相关需求制品包（默认 true）",

  "verbose": false,
  "_comment_verbose": "是否显示详细下载日志"
}
```

#### 配置项说明

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `auth.username` | string | 空 | FTP 登录用户名 |
| `auth.password` | string | 空 | FTP 登录密码 |
| `download_attachments` | boolean | false | 是否下载 TFS 附件 |
| `download_related` | boolean | true | 是否下载相关需求制品包 |
| `verbose` | boolean | false | 显示详细下载日志 |

#### FTP 服务器信息

| 项目 | 值 |
|------|-----|
| 服务器地址 | `vstssvr.winning.com.cn` |
| 端口 | 21 |
| 编码 | GBK（支持中文路径） |

## 输出目录

下载文件保存位置：

```
/Users/mac/WinCode/downloads/
├── 1690305_202504/              # 主需求
│   └── THIS5.0_病区系统/
│       ├── Winning.Bqgl.UI.Bjz.dll
│       ├── Winning.Bqgl.Interfaces.Ward.dll
│       └── 服务/WardWebService.rar
└── 1764545_相关需求_1690305_202504/  # 相关需求
    └── (FTP 目录内容)
```

## 测试验证

需求 1690305 测试结果：

| 项目 | 结果 |
|------|------|
| 主需求 1690305 | ✅ 下载成功，5 个文件 |
| 文件夹名称 | `1690305_202504` |
| 发布时间 | 202504（从 FTP 路径提取） |
| 相关需求 1764545 | ✅ 已识别并创建文件夹 |
| 相关需求文件夹 | `1764545_相关需求_1690305_202504` |
| 相关需求文件数 | 0（FTP 目录为空，制品包尚未上传） |

## 常见问题

### Q1: 提示 "未找到 FTP 超链接"

**原因**: 需求未在 TFS 链接页签中配置 Hyperlink

**解决**: 在 TFS Web Portal 中为需求添加链接：
- 链接类型: Hyperlink
- URL: `ftp://vstssvr.winning.com.cn/.../{需求号}`
- 注释: 需求发布地址

### Q2: 相关需求下载 0 个文件

**原因**: 相关需求的 FTP 目录为空（制品包尚未上传或已被删除）

**解决**: 确认相关需求是否已发布制品包，联系发布人员

### Q3: FTP 连接失败

**原因**: 认证信息未配置或错误

**解决**:
1. 检查 `config/ftp-config.json` 配置
2. 确认用户名密码正确
3. 测试 FTP 连接: `ftp vstssvr.winning.com.cn`

### Q4: TFS API 返回 401

**原因**: PAT Token 无效或过期

**解决**:
1. 登录 TFS Web Portal 重新生成 PAT Token
2. 在 WinCode 设置中更新 PAT Token
3. 重启 WinCode 应用

## 版本历史

| 版本 | 日期 | 更新内容 |
|------|------|----------|
| 14.0.0 | 2025-05-15 | 新增下载相关需求制品包，文件夹命名包含发布时间和相关需求标识 |
| 13.0.0 | 2025-05-15 | 优化 FTP 路径解析，支持多种数据格式 |
| 12.0.0 | 2025-05-08 | 改为仅使用 TFS Hyperlink 获取 FTP 路径 |

## 相关链接

- TFS Web Portal: http://tfs2018-web.winning.com.cn:8080
- FTP 服务器: vstssvr.winning.com.cn:21
- WinCode 设置: 应用菜单 → 设置 → TFS 配置