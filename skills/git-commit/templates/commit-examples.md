### 示例 1: 简单功能添加

**变更内容**：添加了一个新的用户验证方法

```
feat(auth): 添加邮箱验证功能
```

### 示例 2: Bug 修复

**变更内容**：修复了登录后 token 过期未处理的 bug

```
fix(auth): 修复 token 过期未自动刷新的问题

当 access token 过期时，应使用 refresh token 自动获取新的 token，
而不是直接跳转登录页
```

### 示例 3: 重构

**变更内容**：将配置管理代码抽取为独立类

```
refactor(config): 抽取 ConfigManager 类

将散落在各处的配置加载逻辑统一到 ConfigManager 中，
提高代码可维护性
```

### 示例 4: 文档更新

**变更内容**：更新了 README 和 API 文档

```
docs: 更新项目文档和 API 说明

- 添加快速开始指南
- 更新 API 接口文档
- 补充部署说明
```
