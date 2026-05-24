# Header Design Specification

> 顶部导航设计规范文档

---

## 概述

顶部导航是系统全局导航组件，固定在页面顶部，提供系统 Logo、主导航菜单、用户信息等功能入口。

---

## 资源文件准备

在创建 Header 组件之前，必须先将技能目录中的资源文件复制到项目：

```bash
# 复制 Logo 和头像到项目 assets 目录
cp /path/to/skill/assets/logo.png {project}/src/assets/
cp /path/to/skill/assets/Avatar.png {project}/src/assets/
```

**资源文件说明：**

| 源文件                    | 目标路径                | 用途         |
| ------------------------- | ----------------------- | ------------ |
| `skill/assets/logo.png`   | `src/assets/logo.png`   | 系统 Logo    |
| `skill/assets/Avatar.png` | `src/assets/Avatar.png` | 用户默认头像 |

---

## 1. 整体规格

| 属性     | 规范值                     |
| -------- | -------------------------- |
| 默认尺寸 | `48 × 1920px`              |
| 最小支持 | `48 × 1024px`              |
| 高度     | `48px`（固定）             |
| 宽度     | 自适应                     |
| 背景色   | `#2D5AFA`（1 号色）        |
| 底部横条 | 高度 `4px`，颜色 `#5175F4` |
| 布局方式 | Flexbox 水平布局           |

---

## 2. 布局结构

顶部导航采用 **左-中-右** 三栏布局结构：

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ [Logo]     [导航菜单]                    [消息][设置][日期时间][IP][用户信息] │
│  左侧         中间                                    右侧                      │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. 左侧区域：系统 Logo

### 3.1 规格参数

| 属性     | 值                |
| -------- | ----------------- |
| 图片资源 | `assets/logo.png` |
| 高度     | `34px`（固定）    |
| 宽度     | 自适应            |
| 垂直对齐 | 居中对齐          |
| 左侧边距 | `16px`            |

### 3.2 Vue 3 示例代码

```vue
<template>
  <div class="header-logo">
    <img src="@/assets/logo.png" alt="Logo" class="logo-img" />
  </div>
</template>

<style scoped>
.header-logo {
  margin-left: 16px;
  display: flex;
  align-items: center;
}

.logo-img {
  height: 34px;
  width: auto;
}
</style>
```

---

## 4. 中间区域：导航菜单

### 4.1 布局参数

| 属性        | 值       |
| ----------- | -------- |
| 对齐方式    | 水平居中 |
| 距左侧 Logo | `32px`   |
| 导航项间距  | `8px`    |

### 4.2 菜单组件

使用 WinDesign Next 的 `w-menu` 组件：

```vue
<template>
  <w-menu
    :default-active="activeIndex2"
    class="w3-menu-demo"
    inner
    round
    mode="horizontal"
    bg-color="#2d5afa"
    border-color="#5175F4"
    item-text-color="#fff"
    item-hover-text-color="#fff"
    item-bg-color="rgba(0,0,0,0.2)"
    item-hover-bg-color="rgba(0,0,0,0.2)"
    item-active-text-color="rgba(0,0,0,0.7)"
    item-active-border-color="#5175F4"
    item-active-bg-color="linear-gradient(-180deg, #EAEEFE 0%, #5175F4 98%)"
    @select="handleSelect"
  >
    <w-menu-item index="1">患者中心</w-menu-item>
    <w-menu-item index="2">特殊关注</w-menu-item>
    <w-menu-item index="3">个人设置</w-menu-item>
  </w-menu>
</template>

<script lang="ts" setup>
import { ref } from 'vue';
import { Setting } from '@win-design-next/icons-vue';

const activeIndex = ref('2');

const handleSelect = (key: string, keyPath: string[]) => {
  console.log(key, keyPath);
  // key: 选中的菜单项 index
  // keyPath: 选中菜单项的路径数组
};
</script>

<style scoped>
.w3-menu-demo {
  margin-left: 32px;
}

.w3-menu-demo > .w3-menu-item {
  padding-left: 46px;
  padding-right: 46px;
}
</style>
```

### 4.3 组件属性说明

| 属性                       | 值                                                  | 说明           |
| -------------------------- | --------------------------------------------------- | -------------- |
| `default-active`           | 当前激活菜单项的 index                              | 默认选中项     |
| `mode`                     | `horizontal`                                        | 水平模式       |
| `inner`                    | -                                                   | 内嵌模式       |
| `round`                    | -                                                   | 圆角样式       |
| `bg-color`                 | `#2d5afa`                                           | 菜单背景色     |
| `border-color`             | `#5175F4`                                           | 菜单边框色     |
| `item-text-color`          | `#fff`                                              | 菜单项字体颜色 |
| `item-hover-text-color`    | `#fff`                                              | 悬停字体颜色   |
| `item-bg-color`            | `rgba(0,0,0,0.2)`                                   | 菜单项背景色   |
| `item-hover-bg-color`      | `rgba(0,0,0,0.2)`                                   | 悬停背景色     |
| `item-active-text-color`   | `rgba(0,0,0,0.7)`                                   | 激活项字体颜色 |
| `item-active-border-color` | `#5175F4`                                           | 激活项边框色   |
| `item-active-bg-color`     | `linear-gradient(-180deg, #EAEEFE 0%, #5175F4 98%)` | 激活项背景渐变 |

### 4.4 导航项配置

| 序号 | 名称     | 图标 | 说明   |
| ---- | -------- | ---- | ------ |
| 1    | 患者中心 |      | 有图标 |
| 2    | 特殊关注 | -    | 无图标 |
| 3    | 个人设置 |      | 有图标 |

---

## 5. 右侧区域：功能与用户信息

右侧区域从左到右依次排列以下元素：

### 5.1 元素排列顺序

| 序号 | 元素     | 来源                                        | 间距              |
| ---- | -------- | ------------------------------------------- | ----------------- |
| 1    | 消息图标 | `Bell` from `@win-design-next/icons-vue`    | -                 |
| 2    | 设置图标 | `Setting` from `@win-design-next/icons-vue` | 距消息 `16px`     |
| 3    | 日期时间 | 自定义组件                                  | 距设置 `16px`     |
| 4    | IP 地址  | 文本                                        | 距日期时间 `16px` |
| 5    | 用户头像 | `assets/Avatar.png`                         | 距 IP `16px`      |
| 6    | 用户名   | 文本                                        | 距头像 `8px`      |

### 5.2 右侧边距

- 消息图标距右侧边距：**`395px`**（可根据实际布局调整）
- 用户名距右侧边距：**`16px`**

### 5.3 Vue 3 示例代码

```vue
<template>
  <div class="header-right">
    <!-- 消息图标 -->
    <Bell class="header-icon" />

    <!-- 设置图标 -->
    <Setting class="header-icon setting-icon" />

    <!-- 日期时间 -->
    <div class="datetime">
      <div class="date">{{ currentDate }}</div>
      <div class="time">{{ currentTime }}</div>
    </div>

    <!-- IP 地址 -->
    <span class="ip-address">{{ ipAddress }}</span>

    <!-- 用户信息 -->
    <div class="user-info">
      <img src="@/assets/Avatar.png" alt="用户头像" class="avatar" />
      <span class="username">{{ username }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { Bell, Setting } from '@win-design-next/icons-vue';

const currentDate = ref('');
const currentTime = ref('');
const ipAddress = ref('192.168.100');
const username = ref('欧阳娜');

let timer: number | null = null;

const updateDateTime = () => {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  const hours = String(now.getHours()).padStart(2, '0');
  const minutes = String(now.getMinutes()).padStart(2, '0');

  currentDate.value = `${year}-${month}-${day}`;
  currentTime.value = `${hours}:${minutes}`;
};

onMounted(() => {
  updateDateTime();
  timer = window.setInterval(updateDateTime, 60000); // 每分钟更新
});

onUnmounted(() => {
  if (timer) {
    clearInterval(timer);
  }
});
</script>

<style scoped>
.header-right {
  display: flex;
  align-items: center;
  margin-right: 16px;
}

.header-icon {
  font-size: 16px;
  width: 16px;
  height: 16px;
  color: #fff;
  cursor: pointer;
}

.setting-icon {
  margin-left: 16px;
}

.datetime {
  margin-left: 16px;
  font-size: 14px;
  color: #fff;
  text-align: left;
  line-height: 1.4;
}

.ip-address {
  margin-left: 16px;
  font-size: 14px;
  color: #fff;
}

.user-info {
  margin-left: 16px;
  display: flex;
  align-items: center;
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  object-fit: cover;
}

.username {
  margin-left: 8px;
  font-size: 16px;
  font-weight: bold;
  color: #fff;
}
</style>
```

---

## 6. 日期时间组件

### 6.1 规格参数

| 属性     | 值                 |
| -------- | ------------------ |
| 格式     | `YYYY-MM-DD HH:mm` |
| 示例     | `2023-08-01 10:30` |
| 字体大小 | `14px`             |
| 颜色     | `#FFFFFF`          |
| 对齐方式 | 左对齐             |

### 6.2 布局结构

```
┌─────────────┐
│ 2023-08-01  │  ← 日期（上方）
│   10:30     │  ← 时间（下方）
└─────────────┘
    左对齐
```

### 6.3 Vue 3 独立组件示例

```vue
<!-- components/DateTimeDisplay.vue -->
<template>
  <div class="datetime-display">
    <div class="date">{{ dateStr }}</div>
    <div class="time">{{ timeStr }}</div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue';
import dayjs from 'dayjs';

const now = ref(dayjs());
let timer: number | null = null;

const dateStr = computed(() => now.value.format('YYYY-MM-DD'));
const timeStr = computed(() => now.value.format('HH:mm'));

onMounted(() => {
  timer = window.setInterval(() => {
    now.value = dayjs();
  }, 60000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});
</script>

<style scoped>
.datetime-display {
  font-size: 14px;
  color: #fff;
  text-align: left;
  line-height: 1.4;
}
</style>
```

---

## 7. IP 地址显示

| 属性     | 值            |
| -------- | ------------- |
| 示例     | `192.168.100` |
| 字体大小 | `14px`        |
| 颜色     | `#FFFFFF`     |

---

## 8. 用户信息

### 8.1 用户头像

| 属性     | 值                  |
| -------- | ------------------- |
| 图片资源 | `assets/Avatar.png` |
| 形状     | 圆形                |
| 尺寸     | `32 × 32px`         |

### 8.2 用户名

| 属性       | 值             |
| ---------- | -------------- |
| 示例       | `欧阳娜`       |
| 字体大小   | `16px`         |
| 字重       | `bold`（加粗） |
| 颜色       | `#FFFFFF`      |
| 距头像间距 | `8px`          |
| 距右侧边距 | `16px`         |

---

## 9. 完整 Header 组件示例

```vue
<!-- components/AppHeader.vue -->
<template>
  <header class="app-header">
    <!-- 左侧：Logo -->
    <div class="header-left">
      <img src="@/assets/logo.png" alt="Logo" class="logo" />
    </div>

    <!-- 中间：导航菜单 -->
    <nav class="header-center">
      <w-menu
        :default-active="activeIndex"
        class="w3-menu-demo"
        inner
        round
        mode="horizontal"
        bg-color="#2d5afa"
        border-color="#5175F4"
        item-text-color="#fff"
        item-hover-text-color="#fff"
        item-bg-color="rgba(0,0,0,0.2)"
        item-hover-bg-color="rgba(0,0,0,0.2)"
        item-active-text-color="rgba(0,0,0,0.7)"
        item-active-border-color="#5175F4"
        item-active-bg-color="linear-gradient(-180deg, #EAEEFE 0%, #5175F4 98%)"
        @select="handleMenuSelect"
      >
        <w-menu-item index="1"> 患者中心 </w-menu-item>
        <w-menu-item index="2">特殊关注</w-menu-item>
        <w-menu-item index="3"> 个人设置 </w-menu-item>
      </w-menu>
    </nav>

    <!-- 右侧：功能区 -->
    <div class="header-right">
      <Bell class="icon-btn" />
      <Setting class="icon-btn" />

      <div class="datetime">
        <div>{{ currentDate }}</div>
        <div>{{ currentTime }}</div>
      </div>

      <span class="ip-text">{{ ipAddress }}</span>

      <div class="user-info">
        <img src="@/assets/Avatar.png" alt="头像" class="avatar" />
        <span class="username">{{ username }}</span>
      </div>
    </div>
  </header>
</template>

<script lang="ts" setup>
import { ref, onMounted, onUnmounted } from 'vue';
import { Bell, Setting } from '@win-design-next/icons-vue';

// 菜单配置
const activeIndex = ref('2');

const handleMenuSelect = (key: string, keyPath: string[]) => {
  console.log(key, keyPath);
  // key: 选中的菜单项 index
  // keyPath: 选中菜单项的路径数组
};

// 日期时间
const currentDate = ref('');
const currentTime = ref('');
let timer: number | null = null;

const updateDateTime = () => {
  const now = new Date();
  currentDate.value = `${now.getFullYear()}-${String(
    now.getMonth() + 1,
  ).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;
  currentTime.value = `${String(now.getHours()).padStart(2, '0')}:${String(
    now.getMinutes(),
  ).padStart(2, '0')}`;
};

// 用户信息
const ipAddress = ref('192.168.100');
const username = ref('欧阳娜');

onMounted(() => {
  updateDateTime();
  timer = window.setInterval(updateDateTime, 60000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});
</script>

<style scoped>
.app-header {
  height: 48px;
  background-color: #2d5afa;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  position: relative;
}

.app-header::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 4px;
  background-color: #5175f4;
}

/* 左侧 */
.header-left {
  display: flex;
  align-items: center;
}

.logo {
  height: 34px;
  width: auto;
}

/* 中间 */
.header-center {
  flex: 1;
  display: flex;
  justify-content: center;
  margin-left: 32px;
}

.w3-menu-demo {
  margin-left: 32px;
  flex: 1;
  display: flex;
  justify-content: center;
}

.w3-menu-demo .w3-menu-item {
  padding-left: 46px;
  padding-right: 46px;
}

/* 右侧 */
.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.icon-btn {
  font-size: 16px;
  width: 16px;
  height: 16px;
  color: #fff;
  cursor: pointer;
}

.datetime {
  font-size: 14px;
  color: #fff;
  text-align: left;
  line-height: 1.4;
}

.ip-text {
  font-size: 14px;
  color: #fff;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
}

.username {
  font-size: 16px;
  font-weight: bold;
  color: #fff;
  margin-right: 16px;
}
</style>
```

---

## 10. 响应式适配

| 屏幕宽度 | 适配说明                       |
| -------- | ------------------------------ |
| `1920px` | 默认设计宽度，完整显示所有元素 |
| `1024px` | 最小支持宽度，保持布局完整性   |

---

## 11. 图标依赖

```typescript
// 安装依赖
// npm install @win-design-next/icons-vue

// 导入图标
import { Bell, Setting } from '@win-design-next/icons-vue';
```

---

## 12. 资源文件

| 文件     | 路径                    | 用途         | 来源                   |
| -------- | ----------------------- | ------------ | ---------------------- |
| Logo     | `src/assets/logo.png`   | 系统 Logo    | 从技能 assets 目录复制 |
| 默认头像 | `src/assets/Avatar.png` | 用户默认头像 | 从技能 assets 目录复制 |

> **提示**：资源文件需从技能 assets 目录复制到项目，参考"资源文件准备"章节。

---

## 13. 颜色参考

| 颜色名称         | 色值              | 用途                 |
| ---------------- | ----------------- | -------------------- |
| 1 号色（主色）   | `#2D5AFA`         | 导航背景色           |
| 边框色           | `#5175F4`         | 菜单边框、激活项边框 |
| 白色             | `#FFFFFF`         | 文字、图标颜色       |
| 半透明黑         | `rgba(0,0,0,0.2)` | 悬停/默认背景        |
| 半透明黑（文字） | `rgba(0,0,0,0.7)` | 激活项文字颜色       |

---

## 14. TypeScript 类型定义

```typescript
// types/header.ts

import type { Component } from 'vue';

/** 导航菜单项 */
export interface MenuItem {
  index: string;
  label: string;
  icon?: Component;
}

/** w-menu 组件属性 */
export interface MenuProps {
  defaultActive: string;
  mode?: 'horizontal' | 'vertical';
  inner?: boolean;
  round?: boolean;
  bgColor?: string;
  borderColor?: string;
  itemTextColor?: string;
  itemHoverTextColor?: string;
  itemBgColor?: string;
  itemHoverBgColor?: string;
  itemActiveTextColor?: string;
  itemActiveBorderColor?: string;
  itemActiveBgColor?: string;
}

/** 用户信息 */
export interface UserInfo {
  username: string;
  avatar?: string;
  ipAddress?: string;
}
```

---
