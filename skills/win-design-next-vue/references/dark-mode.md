# 暗黑模式（Dark Mode）复杂场景参考

## 适用场景边界

- 暗黑模式切换
- 跟随系统偏好
- 局部暗黑模式
- 暗黑模式下的自定义颜色
- 持久化用户偏好

## 推荐模式

### 1. 使用 dark 类

WinDesign Next 通过 `<html>` 元素的 `dark` 类控制暗黑模式：

```html
<html class="dark">
  <!-- 暗黑模式 -->
</html>
```

### 2. 导入暗黑模式样式

```ts
// main.ts
import 'win-design-next/theme-chalk/dark/css-vars.css';
```

### 3. 使用 CSS 变量覆盖暗黑色值

```css
html.dark {
  --w3-color-primary: #2d5afa;
  --w3-bg-color: #141414;
  --w3-bg-color-page: #0a0a0a;
}
```

## 必须避免的反模式

1. **使用 id 而非 class**：WinDesign Next 使用 `dark` 类，不是属性或 id
2. **在组件级别设置暗黑模式**：应该在根元素统一设置
3. **硬编码颜色值**：应该使用 CSS 变量
4. **忽略系统偏好变化**：用户可能在使用过程中切换系统主题
5. **忘记持久化用户选择**：使用 localStorage 保存用户偏好

## 暗黑模式 CSS 变量

```css
/* WinDesign Next 暗黑模式默认变量 */
html.dark {
  /* 品牌色 */
  --w3-color-primary: #2d5afa;
  --w3-color-primary-active-bg: #c9d6fb;
  --w3-color-primary-hover: #5175f4;
  --w3-color-primary-press: #1d39c4;
  --w3-color-primary-plain: #eaeefe;
  --w3-color-primary-light: rgba(45, 90, 250, 0.2);
  --w3-color-primary-lighter: rgba(45, 90, 250, 0.1);

  /* 功能色 */
  --w3-color-success: #00ab44;
  --w3-color-warning: #ff8c00;
  --w3-color-danger: #ec0000;
  --w3-color-error: #ec0000;
  --w3-color-info: #999999;

  /* 文字色 */
  --w3-font-color-normal: #000000;
  --w3-font-color-second: #666666;
  --w3-font-color-third: #999999;
  --w3-font-color-placeholder: #999999;
  --w3-font-color-disabled: #999999;

  /* 背景色 */
  --w3-bg-color: #ffffff;
  --w3-bg-color-page: #eaeefe;
  --w3-bg-color-overlay: #ffffff;

  /* 边框 */
  --w3-border-color: #c9c9c9;
  --w3-border-color-light: #e9e9e9;
  --w3-border-color-lighter: #f0f0f0;
  --w3-border-color-dark: #bababa;

  /* 填充 */
  --w3-fill-color: #c9c9c9;
  --w3-fill-color-light: #e9e9e9;
  --w3-fill-color-lighter: #fafafa;
  --w3-fill-color-blank: #ffffff;
  --w3-fill-color-extra-light: #f5f7fa;

  /* 阴影 */
  --w3-box-shadow: 0px 2px 12px 0 rgba(0, 0, 0, 0.1);
  --w3-box-shadow-light: 0px 0px 12px rgba(0, 0, 0, 0.1);
  --w3-box-shadow-lighter: 0px 0px 6px rgba(0, 0, 0, 0.1);
  --w3-box-shadow-dark: 2px 0 4px 0 rgba(0, 0, 0, 0.2);
}
```

## 常见实践

### 1. 基础暗黑模式切换

```vue
<template>
  <w-switch
    v-model="isDark"
    @change="toggleDark"
    active-text="深色"
    inactive-text="浅色"
  />
  <div>
    <p>这是一段文字内容</p>
    <w-button type="primary">主要按钮</w-button>
    <w-button>次要按钮</w-button>
  </div>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

const isDark = ref(false);

const toggleDark = () => {
  if (isDark.value) {
    document.documentElement.classList.add('dark');
  } else {
    document.documentElement.classList.remove('dark');
  }
  localStorage.setItem('dark-mode', String(isDark.value));
};

onMounted(() => {
  const saved = localStorage.getItem('dark-mode');
  if (saved === 'true') {
    isDark.value = true;
    toggleDark();
  }
});
</script>
```

### 2. 暗黑模式 Composable

```ts
// composables/useDarkMode.ts
import { ref, watch, onMounted, onUnmounted } from 'vue';

export type ThemeMode = 'light' | 'dark' | 'auto';

const STORAGE_KEY = 'theme-mode';

export function useDarkMode() {
  const mode = ref<ThemeMode>('light');
  const isDark = ref(false);
  let mediaQuery: MediaQueryList | null = null;

  const getSystemTheme = (): boolean => {
    return window.matchMedia('(prefers-color-scheme: dark)').matches;
  };

  const applyTheme = (dark: boolean) => {
    isDark.value = dark;
    if (dark) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  };

  const handleSystemChange = (e: MediaQueryListEvent) => {
    if (mode.value === 'auto') {
      applyTheme(e.matches);
    }
  };

  const setMode = (newMode: ThemeMode) => {
    mode.value = newMode;
    localStorage.setItem(STORAGE_KEY, newMode);

    if (newMode === 'auto') {
      applyTheme(getSystemTheme());
    } else {
      applyTheme(newMode === 'dark');
    }
  };

  const toggle = () => {
    if (mode.value === 'auto') {
      setMode(isDark.value ? 'light' : 'dark');
    } else {
      setMode(mode.value === 'dark' ? 'light' : 'dark');
    }
  };

  const init = () => {
    const savedMode = localStorage.getItem(STORAGE_KEY) as ThemeMode | null;
    if (savedMode) {
      setMode(savedMode);
    } else {
      // 默认跟随系统
      setMode('auto');
    }

    mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
    mediaQuery.addEventListener('change', handleSystemChange);
  };

  const cleanup = () => {
    mediaQuery?.removeEventListener('change', handleSystemChange);
  };

  return {
    mode,
    isDark,
    setMode,
    toggle,
    init,
    cleanup,
  };
}
```

```vue
<template>
  <w-radio-group v-model="mode" @change="setMode">
    <w-radio-button label="light">浅色</w-radio-button>
    <w-radio-button label="dark">深色</w-radio-button>
    <w-radio-button label="auto">跟随系统</w-radio-button>
  </w-radio-group>
</template>

<script lang="ts" setup>
import { useDarkMode } from '@/composables/useDarkMode';

const { mode, isDark, setMode, init, cleanup } = useDarkMode();

onMounted(() => {
  init();
});

onUnmounted(() => {
  cleanup();
});
</script>
```

### 3. 使用 VueUse

```vue
<template>
  <w-switch
    v-model="isDark"
    @change="toggleDark"
    active-text="深色"
    inactive-text="浅色"
  />
</template>

<script lang="ts" setup>
import { useDark, useToggle } from '@vueuse/core';

const isDark = useDark();
const toggleDark = useToggle(isDark);
</script>
```

### 4. 暗黑模式切换按钮组件

```vue
<template>
  <w-tooltip content="切换主题" placement="bottom">
    <w-button circle @click="toggle">
      {{ isDark ? '浅色' : '深色' }}
    </w-button>
  </w-tooltip>
</template>

<script lang="ts" setup>
import { useDark, useToggle } from '@vueuse/core';

const isDark = useDark();
const toggle = useToggle(isDark);
</script>
```

### 5. 局部暗黑模式

```vue
<template>
  <div class="light-section">这是浅色区域的内容</div>
  <div class="dark-section">
    这个区域使用暗黑模式
    <w-button type="primary">按钮</w-button>
  </div>
</template>

<style scoped>
.dark-section {
  --w3-bg-color: #141414;
  --w3-bg-color-page: #0a0a0a;
  --w3-font-color-normal: #e5eaf3;
  --w3-font-color-second: #cfd3dc;
  --w3-fill-color: #2b2b2c;
  --w3-border-color: #4c4d4f;
  background-color: var(--w3-bg-color);
  color: var(--w3-text-color-primary);
  padding: 20px;
  border-radius: 4px;
}
</style>
```

### 6. 暗黑模式自定义颜色

```css
/* styles/dark-custom.css */
/* 浅色模式 */
:root {
  --w3-color-primary: #409eff;
  --custom-bg: #ffffff;
  --custom-text: #303133;
}

/* 暗黑模式 */
html.dark {
  /* 调整品牌色以适应暗黑背景 */
  --w3-color-primary: #2d5afa;
  --w3-color-primary-active-bg: #c9d6fb;
  --w3-color-primary-hover: #5175f4;
  --w3-color-primary-press: #1d39c4;
  --w3-color-primary-plain: #eaeefe;
  --w3-color-primary-light: rgba(45, 90, 250, 0.2);
  --w3-color-primary-lighter: rgba(45, 90, 250, 0.1);

  /* 自定义变量 */
  --custom-bg: #141414;
  --custom-text: #e5eaf3;

  /* 调整功能色 */
  --w3-color-success: #00ab44;
  --w3-color-warning: #ff8c00;
  --w3-color-danger: #ec0000;
  --w3-color-error: #ec0000;

  /* 调整图表等可视化元素的颜色 */
  --chart-line-color: #2d5afa;
  --chart-area-color: rgba(45, 90, 250, 0.2);
}
```

```ts
// main.ts
import 'win-design-next/dist/index.css';
import 'win-design-next/theme-chalk/dark/css-vars.css';
import './styles/dark-custom.css';
```

### 7. 防止暗黑模式闪烁

```html
<!-- index.html 或 app.html -->
<!DOCTYPE html>
<html>
  <head>
    <!-- 在 CSS 加载前同步设置主题 -->
    <script>
      (function () {
        const savedTheme = localStorage.getItem('theme-mode');
        const prefersDark = window.matchMedia(
          '(prefers-color-scheme: dark)',
        ).matches;
        const isDark =
          savedTheme === 'dark' || (savedTheme === 'auto' && prefersDark);
        if (isDark) {
          document.documentElement.classList.add('dark');
        }
      })();
    </script>
    <link
      rel="stylesheet"
      href="/win-design-next/theme-chalk/dark/css-vars.css"
    />
  </head>
  <body>
    <div id="app"></div>
  </body>
</html>
```

### 8. 图片和媒体的暗黑模式适配

```vue
<template>
  <div>
    <img :src="logoSrc" alt="Logo" />
  </div>
</template>

<script lang="ts" setup>
import { useDark } from '@vueuse/core';

const isDark = useDark();

const logoSrc = computed(() => {
  return isDark.value ? '/logo-dark.svg' : '/logo-light.svg';
});
</script>
```

## 常见问题与建议

### Q: 主题切换时页面闪烁？

1. 在 `<head>` 中添加同步脚本，在 CSS 加载前设置主题类
2. 确保暗黑模式样式文件在主样式文件之后加载
3. 考虑使用 SSR 预渲染主题

### Q: 某些组件颜色不对？

1. 确保使用 CSS 变量而非硬编码颜色值
2. 检查是否有 `!important` 覆盖
3. 确认组件是否支持暗黑模式（WinDesign Next 2.2.0+ 才支持）

### Q: 如何检测当前是否为暗黑模式？

```ts
const isDark = document.documentElement.classList.contains('dark');
// 或使用 VueUse
import { useDark } from '@vueuse/core';
const isDark = useDark();
```

### Q: 暗黑模式下图表颜色不协调？

使用 CSS 变量动态设置图表配置：

```ts
import { useCssVar } from '@vueuse/core';

const primaryColor = useCssVar('--w3-color-primary');
const textColor = useCssVar('--w3-text-color-primary');

const chartOptions = computed(() => ({
  color: [primaryColor.value, '#67c23a', '#e6a23c', '#f56c6c'],
  textStyle: {
    color: textColor.value,
  },
}));
```

## 最小示例

```vue
<template>
  <w-switch v-model="isDark" @change="toggle" />
  <p>当前主题：{{ isDark ? '暗黑' : '浅色' }}</p>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

const isDark = ref(false);

const toggle = () => {
  if (isDark.value) {
    document.documentElement.classList.add('dark');
  } else {
    document.documentElement.classList.remove('dark');
  }
};
</script>
```

## 完整的暗黑模式切换组件

```vue
<template>
  <w-dropdown trigger="click" @command="handleCommand">
    <w-button :icon="currentIcon" circle />
    <template #dropdown>
      <w-dropdown-menu>
        <w-dropdown-item command="light">
          <w-icon><Sunny /></w-icon>
          浅色模式
        </w-dropdown-item>
        <w-dropdown-item command="dark">
          <w-icon><Moon /></w-icon>
          深色模式
        </w-dropdown-item>
        <w-dropdown-item command="auto" divided>
          <w-icon><Monitor /></w-icon>
          跟随系统
        </w-dropdown-item>
      </w-dropdown-menu>
    </template>
  </w-dropdown>
</template>

<script lang="ts" setup>
import { computed } from 'vue';
import { Sunny, Moon, Monitor } from '@win-design-next/icons-vue';
import { useDarkMode } from '@/composables/useDarkMode';

const { mode, setMode } = useDarkMode();

const currentIcon = computed(() => {
  switch (mode.value) {
    case 'light':
      return Sunny;
    case 'dark':
      return Moon;
    case 'auto':
      return Monitor;
    default:
      return Sunny;
  }
});

const handleCommand = (command: string) => {
  setMode(command as 'light' | 'dark' | 'auto');
};
</script>
```

## 与主 Skill 的回跳说明

- 若问题只涉及"简单主题切换"，回到主 Skill 的主题定制决策链
- 若涉及深度主题定制（颜色、间距等），查阅 `theming-advanced.md`

## 参考文档

- WinDesign Next 暗黑模式文档: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/dark-mode.html
- WinDesign Next CSS 变量参考: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/theming.html
- VueUse useDark: https://vueuse.org/core/useDark/
- CSS Media Queries (prefers-color-scheme): https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-color-scheme
