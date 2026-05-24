# std-bug-fixer 单元测试

本目录包含 std-bug-fixer 技能的单元测试。

## 测试文件

| 测试文件 | 测试内容 | 覆盖范围 |
|----------|----------|----------|
| `git-integration.test.mjs` | Git 集成模块测试 | 分支创建、提交、模板生成 |
| `ai-fix-engine-config.test.mjs` | AI 引擎配置测试 | 配置加载、合并、容错 |

## 运行测试

### 使用 Node.js 内置测试运行器

Node.js 18+ 内置了测试运行器，可以直接运行测试：

```bash
# 运行所有测试
node --test tests/

# 运行特定测试文件
node --test tests/git-integration.test.mjs
node --test tests/ai-fix-engine-config.test.mjs

# 带详细输出
node --test --verbose tests/
```

### 使用 Watch 模式（推荐用于开发）

```bash
# 监视文件变化并自动运行测试
node --test --watch tests/
```

## 测试覆盖

### GitIntegration 测试

- ✅ 构造函数默认值
- ✅ 构造函数自定义配置
- ✅ 配置与模板文件一致性
- ✅ 分支名称生成
- ✅ 提交信息生成
- ✅ 分支创建和切换
- ✅ 代码提交
- ✅ 仓库信息获取

### AIFixEngine 配置测试

- ✅ 默认配置完整性
- ✅ 配置与模板文件一致性
- ✅ 用户配置与默认配置合并
- ✅ 嵌套对象合并
- ✅ 数组类型配置处理
- ✅ 配置文件不存在容错
- ✅ 无效 JSON 容错
- ✅ Git 选项构建
- ✅ 运行时配置覆盖

## 添加新测试

1. 在 `tests/` 目录创建新的 `.test.mjs` 文件
2. 使用 Node.js 内置的 `test` 模块：
   ```javascript
   import { describe, it } from 'node:test';
   import assert from 'node:assert';

   describe('功能模块', () => {
     it('应该执行某个操作', () => {
       assert.strictEqual(actual, expected);
     });
   });
   ```
3. 运行测试验证

## CI/CD 集成

在 CI/CD 流程中运行测试：

```yaml
# GitHub Actions 示例
- name: Run tests
  run: node --test tests/
```

## 注意事项

- 测试使用临时目录和文件，运行后自动清理
- Git 操作测试使用独立的临时仓库，不影响实际代码
- 配置测试不会修改实际的配置文件

## 未来计划

- [ ] 添加覆盖率报告
- [ ] 添加集成测试
- [ ] 添加性能测试
- [ ] 添加端到端测试
