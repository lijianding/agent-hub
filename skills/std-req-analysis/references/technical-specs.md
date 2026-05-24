# 原型设计技术规范

## 前置学习

> 请先系统学习 WinDesign 官方文档：
> http://wued.winning-health.com.cn:8088/win-design/design/neat.html

> 确保已安装 WinDesign 组件库：
> ```bash
> npm i win-design@2.6.12 --registry http://172.16.9.57:8081/repository/npm-group/
> ```

---

## 基本要求

基于 WinDesign 框架和 Vue 2 技术栈，创建符合页面效果的项目：

1. 使用 WinDesign 组件库的常用规范进行页面设计，精确还原目标页面的 UI 布局、色彩方案和交互效果
2. 合理划分页面组件结构
3. 确保代码符合框架规范和最佳实践
4. 实现页面的响应式设计，保证在不同设备上的良好显示效果
5. 使用 `w-` 前缀的组件写法，符合组件库设计规范
6.确保生成页面代码可通过启动服务访问页面

---

## main.js 配置

```javascript
// main.js 入口文件
import WinDesign from 'win-design'
// 默认主题样式文件(内置16套主题，可在『主题定制』中了解详细情况)
import 'win-design/lib/themes/default.css'

// 如果你需要使用行业图标
import 'win-design/lib/themes/iconx.css'
import 'win-design/lib/themes/fonts/iconx.js'

// 如果你需要使用行业标识
import 'win-design/lib/themes/iconi.css'
import 'win-design/lib/themes/fonts/iconi.js'

// 如果你需要使用内置多色头像
import 'win-design/lib/themes/fonts/avatars.js'

// 注册
Vue.use(WinDesign)
```

---

## 项目配置规范

### package.json 最小化依赖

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

⚠️ **避免**以下依赖（易产生版本冲突）：
- eslint
- babel-eslint
- @vue/cli-plugin-eslint

### vue.config.js 安全配置

```javascript
module.exports = {
  lintOnSave: false,  // 禁用 lint
  devServer: {
    port: 8080,
    open: true
    // ⚠️ 不要使用 overlay 配置（webpack-dev-server 新版本不支持）
  }
}
```

---

## 样式规范

### 使用普通 CSS，避免 SCSS 依赖问题

```vue
<!-- ✅ 正确 -->
<style>
.parent .child {
  color: #333;
}
</style>

<!-- ❌ 错误（需要 sass-loader） -->
<style lang="scss">
.parent {
  .child { color: #333; }
}
</style>
```

### SCSS 转 CSS 转换规则

| SCSS 写法 | CSS 写法 |
|-----------|----------|
| `.a { .b { } }` | `.a .b { }` |
| `$color: #333` | 直接使用 `#333` |
| `@mixin` / `@include` | 展开为完整 CSS |

---

## WinDesign 组件使用规范

### w-tabs 标签页（正确配置）

```vue
<w-tabs v-model="activeTab" type="card">
  <w-tab-pane name="/path1">
    <template slot="label">
      <i class="w-icon-user"></i>
      <span>标签1</span>
    </template>
  </w-tab-pane>
</w-tabs>
```

**要点**：
- 使用 `type="card"` 或 `simple="true"`
- w-tab-pane 用 `name` 属性标识，不是 `label`
- 用 `template slot="label"` 自定义标签内容

### w-table 表格（自适应宽度）

```vue
<w-table :data="data" stripe border style="width: 100%; table-layout: auto">
  <w-table-column prop="name" label="姓名" min-width="120" align="center" />
</w-table>
```

**要点**：
- 使用 `min-width` 替代固定 `width`
- 添加 `table-layout: auto` 样式
- 序号列可用固定 `width="80"`

---

## Vue 2 最佳实践

### 路由防重复导航

```javascript
methods: {
  handleTabClick(tabName) {
    if (this.$route.path !== tabName) {
      this.$router.push(tabName).catch(() => {
        // 忽略 NavigationDuplicated 错误
      })
    }
  }
}
```

### data() 默认值设置

```javascript
data() {
  return {
    // ⚠️ 布尔值默认值要符合业务逻辑
    isAdmin: false,      // 默认非管理员
    isLoading: false,    // 默认不加载
    isDisabled: false,   // 默认可用
  }
}
```

### 路由同步监听

```javascript
watch: {
  '$route'(to) {
    this.activeTab = to.path
  }
},
mounted() {
  this.activeTab = this.$route.path
}
```

---

## 代码生成前必检清单

在生成前端代码前，必须确认以下内容：

- [ ] **公司组件库**：检查是否安装 WinDesign 组件库，如未安装则执行命令：
  ```bash
  npm i win-design@2.6.12 --registry http://172.16.9.57:8081/repository/npm-group/
  ```

- [ ] **样式方案**：使用普通 CSS，不使用 `lang="scss"` 除非确认已安装 sass-loader

- [ ] **依赖最小化**：只添加必要依赖，避免 eslint 相关依赖冲突

- [ ] **配置兼容性**：vue.config.js 不使用 overlay 等废弃配置

- [ ] **默认值合理**：data() 中的布尔值默认值符合业务逻辑

- [ ] **路由防重复**：router.push 添加 .catch() 处理

- [ ] **组件配置**：参考官方示例使用正确的属性和 slot

- [ ] **表格自适应**：使用 min-width 替代固定 width

---

## Pencil 原型设计规范

### 画布配置

使用 Pencil MCP 工具绘制原型时，必须遵守以下画布配置：

- **画布大小**：1920 × 1080 像素（固定）
- **画布方向**：横向（landscape）
- **单位**：像素（px）

### WinDesign 组件绘制规范

绘制原型时，必须遵循 WinDesign 组件设计规范：

- 使用 `w-` 前缀的 WinDesign 组件（如 `w-button`、`w-table`、`w-form`）
- 遵循 WinDesign 的颜色、间距、字体规范
- 保持与 WinDesign 一致的交互逻辑（hover 状态、disabled 状态）
- 参考 WinDesign 官方文档：http://wued.winning-health.com.cn:8088/win-design/

### 画布示例配置

```javascript
// Pencil 画布配置示例
{
  width: 1920,
  height: 1080,
  orientation: 'landscape',
  unit: 'px'
}
```
