# 项目创建与配置指南

> 本文档介绍如何创建一个内置 WinDesignNext 的 Vue3 项目

---

## 完整创建流程

当需要创建新的 Vue3 项目时，按以下步骤执行：

### 步骤1: 创建 Vue3 项目

```bash
npm create vite@latest <项目名> -- --template vue-ts
```

### 步骤2: 进入项目目录

```bash
cd <项目名>
```

### 步骤3: 安装 WinDesign Next 和图标库

```bash
# 必须使用内网源，同时安装组件库和图标库
npm install win-design-next @win-design-next/icons-vue --registry http://172.16.9.57:8081/repository/npm-group/ --save
```

### 步骤4: 安装 CSS Reset

```bash
# 安装 normalize.css - 跨浏览器样式一致性
npm install normalize.css --save
```

### 步骤5: 配置 main.ts

```ts
import { createApp } from 'vue';
import WinDesignNext from 'win-design-next';
import 'normalize.css'; // CSS Reset - 必须在组件库样式之前引入
import 'win-design-next/dist/index.css';
import App from './App.vue';

const app = createApp(App);

app.use(WinDesignNext);
app.mount('#app');
```

### 步骤6: 修改全局样式

修改 `src/style.css`，确保 `#app` 占满全屏，不要设置固定宽度或间距：

```css
#app {
  width: 100%;
  height: 100%;
}
```

> **注意**：Vite 创建的 Vue 项目默认会给 `#app` 设置 `max-width: 1280px` 和 `padding: 2rem`，这会导致页面不能全屏显示。必须修改为上述样式。

### 步骤7: 配置 Vite 别名（可选）

```ts
// vite.config.ts
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    port: 3000,
    host: true
  }
})
```

### 步骤8: 运行项目验证

```bash
npm run dev
```

---

## 创建项目后必须做的事

1. 安装 `win-design-next` 和 `@win-design-next/icons-vue`
2. 安装 `normalize.css`
3. 在 main.ts 中引入样式（注意顺序：normalize.css → win-design-next）
4. **修改 `src/style.css`，移除默认的 1280px 宽度限制**（见步骤6）
5. 运行 `npm run dev` 确保项目能正常启动
6. 创建一个简单示例页面（包含按钮、输入框等基础组件）验证配置成功

---

## 样式引入顺序（重要）

正确的样式引入顺序：

```ts
// main.ts
import 'normalize.css';           // 1. CSS Reset - 最先引入
import 'win-design-next/dist/index.css';  // 2. 组件库样式
```

**为什么这个顺序很重要？**
- `normalize.css` 需要最先加载，确保跨浏览器的基础样式一致性
- WinDesign Next 样式在 normalize 之后，可以正确覆盖默认样式

---

## 示例页面

创建一个简单的示例页面验证配置：

```vue
<template>
  <div class="demo-page">
    <h2>WinDesign Next 示例</h2>
    <div class="demo-section">
      <w-button type="primary">主要按钮</w-button>
      <w-button type="success">成功按钮</w-button>
      <w-button type="danger">危险按钮</w-button>
    </div>
    <div class="demo-section">
      <w-input
        v-model="inputValue"
        placeholder="请输入内容"
        style="width: 200px"
      />
    </div>
  </div>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

const inputValue = ref('');
</script>

<style scoped>
.demo-page {
  padding: 20px;
}

.demo-section {
  margin: 16px 0;
}
</style>
```

---

## 注意事项

1. **需要连接公司内网** - 组件库在公司内部仓库，外网无法访问
2. **项目名称只能用英文、数字和中划线** - 例如：`my-project`、`hospital-system`
3. **安装失败请检查网络** - 确认能访问 `http://172.16.9.57:8081`
4. **样式引入顺序** - normalize.css 必须在 win-design-next 之前引入
