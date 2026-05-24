# Sidebar Navigation（左侧菜单）设计规范

## 1. 组件说明

Sidebar Navigation 用于系统主要功能导航，位于页面左侧，用于展示系统功能入口及层级结构。

### 组件包含

- Menu Search（菜单搜索）
- Menu Navigation（菜单导航）
- Collapse Toggle（展开/收起控制）

### 组件结构

```
SidebarNavigation
├─ MenuSearch
├─ MenuNavigation
└─ CollapseToggle
```

### 布局结构

```
┌──────────────────────┐
│  [搜索框]            │
├──────────────────────┤
│                      │
│  一级菜单            │
│  二级菜单            │
│  一级菜单            │
│  一级菜单            │
│  ...                 │
│                      │
├──────────────────────┤
│  展开 / 收起         │
└──────────────────────┘
```

---

## 2. 整体规格

| 属性           | 值             |
| -------------- | -------------- |
| 默认宽度       | 140px          |
| 收起宽度       | 64px           |
| 高度           | `100vh - 48px` |
| 顶部导航高度   | 48px           |
| 一级菜单背景色 | #EAEEFE        |
| 外边距         | 4px            |

**高度计算：**

```
Sidebar Height = 100vh - 48px
```

---

## 3. 布局结构

```
┌──────────────────────┐
│                      │
│  一级菜单            │
│  二级菜单            │
│  一级菜单            │
│  一级菜单            │
│  ...                 │
│                      │
├──────────────────────┤
│  展开 / 收起         │
└──────────────────────┘
```

---

## 4. 菜单功能

菜单使用 `w-menu` 组件实现，支持：

- 一级菜单
- 二级菜单
- 图标菜单
- 禁用菜单
- 折叠菜单

**Icon 来源：**

```ts
import { Computer, Home, Star } from '@win-design-next/icons-vue';
```

---

## 5. 菜单结构示例

| 一级菜单 | 二级菜单 |
| -------- | -------- |
| 工作台   | -        |
| 患者建档 | -        |
| 挂号登记 | -        |

---

## 6. Vue 示例

### Template

```vue
<template>
  <div class="sidebar-container">
    <!-- 顶部搜索框 -->
    <div class="sidebar-search">
      <w-input
        v-model="searchKeyword"
        placeholder="搜索菜单"
        :prefix-icon="Search"
        clearable
        size="small"
      />
    </div>

    <w-menu
      default-active="2-1"
      :collapse="isCollapse"
      class="sidebar-menu"
      @open="handleOpen"
      @close="handleClose"
    >
      <w-menu-item index="1">
        <w-icon><Home /></w-icon>
        <template #title>工作台</template>
      </w-menu-item>

      <w-sub-menu index="2">
        <template #title>
          <w-icon><Star /></w-icon>
          <span>会诊申请</span>
        </template>
        <w-menu-item index="2-1">申请查询</w-menu-item>
        <w-menu-item index="2-2">新建会诊</w-menu-item>
      </w-sub-menu>

      <w-menu-item index="3" disabled>
        <w-icon><Home /></w-icon>
        <template #title>会诊任务</template>
      </w-menu-item>

      <w-menu-item index="4">
        <w-icon><Computer /></w-icon>
        <template #title>会诊审核</template>
      </w-menu-item>

      <w-menu-item index="5">
        <w-icon><Home /></w-icon>
        <template #title>随访管理</template>
      </w-menu-item>

      <w-menu-item index="6">
        <w-icon><Computer /></w-icon>
        <template #title>会诊统计</template>
      </w-menu-item>
    </w-menu>

    <!-- 底部展开/收起控制区 -->
    <div class="collapse-toggle" @click="toggleCollapse">
      <w-icon>
        <Fold v-if="!isCollapse" />
        <Unfold v-else />
      </w-icon>
    </div>
  </div>
</template>
```

### Script

```vue
<script lang="ts" setup>
import { ref } from 'vue';
import {
  Computer,
  Home,
  Star,
  Fold,
  Unfold,
  Search,
} from '@win-design-next/icons-vue';

const emit = defineEmits<{
  (e: 'collapse-change', collapsed: boolean): void;
}>();

const isCollapse = ref(false);
const searchKeyword = ref('');

const handleOpen = (key: string, keyPath: string[]) => {
  console.log('open', key, keyPath);
};

const handleClose = (key: string, keyPath: string[]) => {
  console.log('close', key, keyPath);
};

const toggleCollapse = () => {
  isCollapse.value = !isCollapse.value;
  emit('collapse-change', isCollapse.value);
};
</script>
```

### Style

```vue
<style scoped>
.sidebar-container {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 48px);
  background-color: #eaeefe;
}

.sidebar-search {
  padding: 12px 4px;
  border-bottom: 1px solid #ebeef5;
  display: flex;
  justify-content: center;
}

.sidebar-search :deep(.w3-input),
.sidebar-search :deep(.w3-input__wrapper) {
  width: 140px;
}

.sidebar-menu {
  flex: 1;
  border-right: none;
  background-color: #eaeefe;
}

.sidebar-menu:not(.w3-menu--collapse) {
  width: 140px;
}

.collapse-toggle {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 40px;
  cursor: pointer;
  background-color: #eaeefe;
  border-top: 1px solid #dcdfe6;
}

.collapse-toggle:hover {
  background-color: #d9e1fc;
}
</style>
```

---

## 7. 菜单折叠功能

菜单支持两种状态：

| 状态     | 说明     |
| -------- | -------- |
| expand   | 展开菜单 |
| collapse | 收起菜单 |

**控制变量：**

```ts
const isCollapse = ref(false);
```

---

## 8. 底部展开/收起控制区

| 属性   | 值      |
| ------ | ------- |
| 宽度   | 140px   |
| 高度   | 40px    |
| 对齐   | 左对齐  |
| 背景色 | #EAEEFE |

**Icon 资源：**

- `assets/展开.png`
- `assets/收起.png`

---

## 9. 交互规则

| 状态 | Icon      | 行为     |
| ---- | --------- | -------- |
| 展开 | 展开 Icon | 展开菜单 |
| 收起 | 收起 Icon | 收起菜单 |

**交互逻辑：**

1. 点击按钮切换 `isCollapse`
2. Icon 随状态变化
3. 菜单宽度随状态变化

---

## 10. 完整布局示例

将左侧菜单与顶部导航结合使用：

```vue
<template>
  <div class="main-layout">
    <!-- 顶部导航 -->
    <header class="header">
      <!-- 顶部导航内容 -->
    </header>

    <!-- 主体区域 -->
    <div class="main-container">
      <!-- 左侧菜单 -->
      <aside class="sidebar" :class="{ 'is-collapse': isCollapse }">
        <AppSidebar @collapse-change="handleCollapseChange" />
      </aside>

      <!-- 内容区域 -->
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script lang="ts" setup>
import { ref } from 'vue';
import AppSidebar from '@/components/AppSidebar.vue';

const isCollapse = ref(false);

const handleCollapseChange = (collapsed: boolean) => {
  isCollapse.value = collapsed;
};
</script>

<style scoped>
.main-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
}

.header {
  height: 48px;
  background-color: #2b5fdc;
}

.main-container {
  display: flex;
  flex: 1;
  overflow: hidden;
  background-color: #eaeefe;
}

.sidebar {
  width: 140px;
  margin: 4px;
  border-radius: 8px;
  transition: width 0.3s;
  background-color: #fff;
}

.sidebar.is-collapse {
  width: 64px;
}

.content {
  flex: 1;
  padding: 16px;
  overflow: auto;
  background-color: #f5f7fa;
}
</style>
```

---

## 11. 注意事项

1. **菜单项唯一标识**：每个 `w-menu-item` 的 `index` 属性必须唯一
2. **图标使用**：统一从 `@win-design-next/icons-vue` 导入，**必须先在 `references/icons.md` 中验证图标是否存在**
3. **折叠动画**：菜单折叠时有内置过渡动画，父容器需添加 `transition` 实现宽度过渡
4. **路由集成**：可配合 `vue-router` 使用，通过 `router` 属性启用路由模式
5. **默认展开**：使用 `default-openeds` 属性设置默认展开的子菜单
6. **容器联动**：菜单外层容器需要监听 `collapse-change` 事件，同步更新宽度

### 常用图标对照表

| 用途      | 正确图标                              | 错误图标（不存在） |
| --------- | ------------------------------------- | ------------------ |
| 用户      | `User`                                | `UserFilled`       |
| 用户组    | `UserGroup`                           | -                  |
| 日期/日历 | `Date`                                | `Calendar`         |
| 统计图表  | `BarChart` / `LineChart` / `PieChart` | `DataAnalysis`     |
| 展开      | `Unfold`                              | `Expand`           |
| 折叠      | `Fold`                                | -                  |
| 首页      | `Home`                                | -                  |
| 星标      | `Star`                                | -                  |
| 设置      | `Setting`                             | -                  |
| 电脑      | `Computer`                            | -                  |
| 搜索      | `Search`                              | -                  |

### 路由模式示例

```vue
<template>
  <w-menu :default-active="activeMenu" router :collapse="isCollapse">
    <w-menu-item index="/dashboard">
      <w-icon><Home /></w-icon>
      <template #title>工作台</template>
    </w-menu-item>

    <w-sub-menu index="/consultation">
      <template #title>
        <w-icon><Star /></w-icon>
        <span>会诊申请</span>
      </template>
      <w-menu-item index="/consultation/query">申请查询</w-menu-item>
      <w-menu-item index="/consultation/create">新建会诊</w-menu-item>
    </w-sub-menu>
  </w-menu>
</template>

<script lang="ts" setup>
import { computed } from 'vue';
import { useRoute } from 'vue-router';
import { Home, Star } from '@win-design-next/icons-vue';

const route = useRoute();
const activeMenu = computed(() => route.path);
</script>
```
