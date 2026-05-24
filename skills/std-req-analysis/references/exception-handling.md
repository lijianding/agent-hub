# 异常处理指南

## 目录

- [需求阶段异常](#需求阶段异常)
  - [需求信息不完整](#需求信息不完整)
  - [需求范围蔓延](#需求范围蔓延)
  - [技术约束冲突](#技术约束冲突)
- [开发阶段异常](#开发阶段异常)
  - [依赖缺失错误](#依赖缺失错误)
  - [配置不兼容错误](#配置不兼容错误)
  - [ESLint 版本冲突](#eslint-版本冲突)
  - [路由重复导航错误](#路由重复导航错误)
  - [组件配置错误](#组件配置错误)
  - [默认值逻辑错误](#默认值逻辑错误)

---

## 需求阶段异常

### 需求信息不完整

**问题描述**：客户只提供了模糊的需求描述，缺少关键信息

**处理方式**：
1. 生成初步评估报告，明确标注"待澄清问题"
2. 列出所有需要确认的问题清单
3. 等待用户补充后更新评估报告

**示例输出**：
```markdown
## 待澄清问题

| 问题 | 原因 | 建议提问 |
|--------|----------|------|
| 查询的时间范围 | 未说明是单月查询还是时间段查询 | 请确认需要支持哪种查询方式？ |
| 数据来源 | 不清楚数据从哪个系统获取 | 数据是来自现有的医疗组管理功能吗？ |
```

---

### 需求范围蔓延

**问题描述**：补充需求过程中范围不断扩大，导致项目失控

**处理方式**：
1. 明确区分核心需求和扩展需求
2. 使用 MoSCoW 方法划分优先级（P0-P3）
3. 建议分期实现，先交付核心功能

**MoSCoW 优先级**：
| 优先级 | 名称 | 说明 |
|--------|------|------|
| P0 | Must have | 必须有的功能，否则产品不可用 |
| P1 | Should have | 重要但不是紧急的功能 |
| P2 | Could have | 锦上添花的功能 |
| P3 | Won't have | 本期不做的功能 |

**示例建议**：
```markdown
## 范围建议

当前需求已包含以下核心功能（P0）：
- 医疗组成员查询
- 时间范围筛选
- 导出功能

以下建议作为二期需求（P1/P2）：
- 成员变更历史轨迹
- 数据统计分析
- 自定义报表
```

---

### 技术约束冲突

**问题描述**：需求与现有系统架构存在冲突，无法实现或成本过高

**处理方式**：
1. 在评估报告中明确标注技术风险
2. 提供替代方案建议
3. 需要与技术团队确认可行性后再继续

**示例输出**：
```markdown
## 技术风险评估

| 评估项 | 风险等级 | 说明 |
|--------|----------|------|
| 实时数据同步 | 中 | 现有系统不支持实时推送，需要改造 |
| 性能要求 | 高 | 历史数据量大，查询可能较慢 |

## 替代方案建议

方案1：采用定时同步，延迟5分钟内
方案2：增加缓存层，提升查询性能
```

---

## 开发阶段异常

### 依赖缺失错误

**错误示例**：
```
Module not found: Error: Can't resolve 'sass-loader'
```

**原因分析**：
使用了 `<style lang="scss">` 但未安装 sass-loader 依赖

**解决方案**：
1. 将 `<style lang="scss">` 改为 `<style>`
2. 将 SCSS 嵌套语法转换为普通 CSS 选择器
3. 或安装依赖：
   ```bash
   npm install sass-loader sass -D
   ```

**转换示例**：
```scss
/* SCSS 写法 */
.parent {
  .child {
    color: #333;
    &:hover {
      background: #f5f5f5;
    }
  }
}
```

```css
/* CSS 写法 */
.parent .child {
  color: #333;
}
.parent .child:hover {
  background: #f5f5f5;
}
```

---

### 配置不兼容错误

**错误示例**：
```
options has an unknown property 'overlay'
```

**原因分析**：
webpack-dev-server 新版本废弃了某些配置项

**解决方案**：
1. 移除 vue.config.js 中的 `overlay` 配置
2. 检查其他废弃配置项（如 `disableHostCheck`）

**错误配置示例**：
```javascript
// ❌ 错误（overlay 已废弃）
module.exports = {
  devServer: {
    overlay: {
      warnings: true,
      errors: true
    }
  }
}
```

**正确配置示例**：
```javascript
// ✅ 正确
module.exports = {
  lintOnSave: false,
  devServer: {
    port: 8080,
    open: true
  }
}
```

---

### ESLint 版本冲突

**错误示例**：
```
ESLint 相关依赖与 @vue/cli-service 不兼容
```

**原因分析**：
不同版本的 ESLint 相关包之间存在依赖冲突

**解决方案**：
1. 移除所有 eslint 相关依赖
2. 在 vue.config.js 中设置 `lintOnSave: false`
3. 使用最小化依赖配置

**package.json 正确示例**：
```json
{
  "dependencies": {
    "vue": "^2.6.14",
    "vue-router": "^3.5.3",
    "win-design": "^2.6.12"
  },
  "devDependencies": {
    "@vue/cli-service": "^5.0.0",
    "@vue/cli-plugin-babel": "^5.0.0",
    "vue-template-compiler": "^2.6.14"
  }
}
```

---

### 路由重复导航错误

**错误示例**：
```
NavigationDuplicated: Avoided redundant navigation
```

**原因分析**：
点击已激活的标签时触发了重复的 router.push

**解决方案**：
```javascript
methods: {
  handleTabClick(tabName) {
    // 先检查当前路由，避免重复导航
    if (this.$route.path !== tabName) {
      this.$router.push(tabName).catch(() => {
        // 忽略 NavigationDuplicated 错误
      })
    }
  }
}
```

---

### 组件配置错误

**问题描述**：
标签页点击无效、表格不自适应、组件显示异常等

**解决方案**：
1. 查阅组件库官方文档和示例
2. 检查属性名是否正确（如 `name` vs `label`）
3. 检查是否使用了正确的 slot 语法

**常见错误示例**：

**错误 1：w-tabs 配置错误**
```vue
<!-- ❌ 错误：使用 label 而不是 name -->
<w-tabs v-model="activeTab">
  <w-tab-pane label="标签1">
    内容
  </w-tab-pane>
</w-tabs>
```

```vue
<!-- ✅ 正确 -->
<w-tabs v-model="activeTab" type="card">
  <w-tab-pane name="tab1">
    <template slot="label">
      <span>标签1</span>
    </template>
    内容
  </w-tab-pane>
</w-tabs>
```

**错误 2：表格固定宽度导致不适应**
```vue
<!-- ❌ 错误：使用固定 width -->
<w-table :data="data">
  <w-table-column prop="name" label="姓名" width="120" />
</w-table>
```

```vue
<!-- ✅ 正确：使用 min-width 和 table-layout: auto -->
<w-table :data="data" style="table-layout: auto">
  <w-table-column prop="name" label="姓名" min-width="120" />
</w-table>
```

---

### 默认值逻辑错误

**问题描述**：
选择器被意外禁用、按钮状态错误、加载状态异常等

**原因分析**：
data() 中布尔值默认值设置与业务逻辑相反

**解决方案**：
1. 审查所有布尔值默认值
2. 确保默认值符合大多数用户的使用场景
3. 添加注释说明默认值的业务含义

**错误示例**：
```javascript
// ❌ 错误：默认禁用导致用户无法操作
data() {
  return {
    isDisabled: true,   // 默认禁用
    isEditable: false,  // 默认不可编辑
  }
}
```

**正确示例**：
```javascript
// ✅ 正确：默认可用，根据业务逻辑控制
data() {
  return {
    // 布尔值默认值要符合业务逻辑
    isAdmin: false,      // 默认非管理员
    isLoading: false,   // 默认不加载
    isDisabled: false,  // 默认可用（无权限时禁用）
    isEditable: false,  // 默认不可编辑（有编辑权限时启用）
  }
}
```
