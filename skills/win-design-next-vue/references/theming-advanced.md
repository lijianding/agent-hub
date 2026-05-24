# 主题定制（Theming）复杂场景参考

## 适用场景边界

- 深度主题定制（超出简单品牌色修改）
- 动态切换主题（运行时切换）
- 组件级样式覆盖
- CSS 变量与 Design Token 使用

## 推荐模式

### 1. 使用 CSS 变量覆盖 Design Token

WinDesign Next 基于 CSS 变量构建主题系统，优先通过覆盖 CSS 变量定制：

```css
:root {
  --w3-color-primary: #2d5afa;
  --w3-color-primary-active-bg: #c9d6fb;
  --w3-color-primary-hover: #5175f4;
  --w3-color-primary-press: #1d39c4;
  --w3-color-primary-plain: #eaeefe;
  --w3-color-primary-light: rgba(45, 90, 250, 0.2);
  --w3-color-primary-lighter: rgba(45, 90, 250, 0.1);
}
```

### 2. ConfigProvider 配置全局主题

```vue
<template>
  <w-config-provider :theme="theme">
    <app />
  </w-config-provider>
</template>

<script lang="ts" setup>
const theme = 'calendula';
</script>
```

## 必须避免的反模式

1. **直接修改组件内部类名样式**：升级后可能失效
2. **使用 `!important` 强制覆盖**：难以维护和调试
3. **在每个组件上单独设置主题**：应该统一在根级别配置
4. **修改 node_modules 中的样式文件**：不会被版本控制
5. **混用 SCSS 变量和 CSS 变量**：选择一种方案保持一致性

## CSS 变量体系

### 基础色彩变量

```css
:root {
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
  --w3-color-success-hover: #08c955;
  --w3-color-success-press: #186c3a;
  --w3-color-success-plain: #e8f6ee;
  --w3-color-success-light: rgba(0, 171, 68, 0.2);
  --w3-color-success-lighter: rgba(0, 171, 68, 0.1);

  --w3-color-warning: #ff8c00;
  --w3-color-warning-hover: #ffac48;
  --w3-color-warning-press: #db5b03;
  --w3-color-warning-plain: #fff0df;
  --w3-color-warning-light: rgba(255, 140, 0, 0.2);
  --w3-color-warning-lighter: rgba(255, 140, 0, 0.1);

  --w3-color-danger: #ec0000;
  --w3-color-danger-hover: #ff5555;
  --w3-color-danger-press: #b61e1e;
  --w3-color-danger-plain: #ffe7e7;
  --w3-color-danger-light: rgba(236, 0, 0, 0.2);
  --w3-color-danger-lighter: rgba(236, 0, 0, 0.1);

  --w3-color-error: #ec0000;
  --w3-color-error-hover: #ff5555;
  --w3-color-error-press: #b61e1e;
  --w3-color-error-plain: #ffe7e7;
  --w3-color-error-light: rgba(236, 0, 0, 0.2);
  --w3-color-error-lighter: rgba(236, 0, 0, 0.1);

  --w3-color-info: #999999;
  --w3-color-info-hover: #b1b1b1;
  --w3-color-info-press: #7d7d7d;
  --w3-color-info-plain: #f4f3f3;
  --w3-color-info-light: rgba(153, 153, 153, 0.2);
  --w3-color-info-lighter: rgba(153, 153, 153, 0.1);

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

  /* 圆角 */
  --w3-border-radius-base: 4px;
  --w3-border-radius-small: 2px;
  --w3-border-radius-round: 16px;
  --w3-border-radius-circle: 100%;

  /* 字体 */
  --w3-font-size-extra-large: 20px;
  --w3-font-size-large: 18px;
  --w3-font-size-medium: 16px;
  --w3-font-size-base: 14px;
  --w3-font-size-small: 13px;
  --w3-font-size-extra-small: 12px;

  /* 间距 */
  --w3-component-size-large: 36px;
  --w3-component-size: 32px;
  --w3-component-size-small: 28px;
  --w3-component-size-mini: 24px;
}
```

## 常见实践

### 1. 修改品牌色

```css
/* styles/theme.css */
:root {
  /* 定义新的品牌色 */
  --w3-color-primary: #722ed1;
  --w3-color-primary-active-bg: #9254de;
  --w3-color-primary-hover: #b37feb;
  --w3-color-primary-press: #d3adf7;
  --w3-color-primary-plain: #efdbff;
  --w3-color-primary-light: #f9f0ff;
  --w3-color-primary-lighter: #531dab;
}
```

```ts
// main.ts
import 'win-design-next/dist/index.css';
import './styles/theme.css'; // 在组件样式之后引入
```

### 2. 动态切换主题

```vue
<template>
  <w-radio-group v-model="currentTheme" @change="handleThemeChange">
    <w-radio-button label="default">默认</w-radio-button>
    <w-radio-button label="blue">蓝色</w-radio-button>
    <w-radio-button label="green">绿色</w-radio-button>
    <w-radio-button label="purple">紫色</w-radio-button>
  </w-radio-group>
  <w-button type="primary">主题按钮</w-button>
</template>

<script lang="ts" setup>
import { ref, onMounted } from 'vue';

type ThemeType = 'default' | 'blue' | 'green' | 'purple';

const themes = {
  default: {
    primary: '#2d5afa',
    primaryLight3: '#79bbff',
    primaryDark2: '#337ecc',
  },
  blue: {
    primary: '#1890ff',
    primaryLight3: '#40a9ff',
    primaryDark2: '#096dd9',
  },
  green: {
    primary: '#52c41a',
    primaryLight3: '#73d13d',
    primaryDark2: '#389e0d',
  },
  purple: {
    primary: '#722ed1',
    primaryLight3: '#9254de',
    primaryDark2: '#531dab',
  },
};

const currentTheme = ref<ThemeType>('default');

const handleThemeChange = (theme: ThemeType) => {
  const root = document.documentElement;
  const themeConfig = themes[theme];

  root.style.setProperty('--w3-color-primary', themeConfig.primary);
  root.style.setProperty(
    '--w3-color-primary-active-bg',
    themeConfig.primaryLight3,
  );
  root.style.setProperty('--w3-color-primary-hover', themeConfig.primaryDark2);

  // 持久化到 localStorage
  localStorage.setItem('win-design-next-theme', theme);
};

onMounted(() => {
  // 从 localStorage 恢复主题
  const savedTheme = localStorage.getItem('win-design-next-theme') as ThemeType;
  if (savedTheme && themes[savedTheme]) {
    currentTheme.value = savedTheme;
    handleThemeChange(savedTheme);
  }
});
</script>
```

### 3. SCSS 变量覆盖（构建时）

```scss
// styles/element/index.scss
@forward 'win-design-next/theme-chalk/src/common/var.scss' with (
  $colors: (
    'primary': (
      'base': #722ed1,
    ),
  ),
  $button: (
    'border-radius': (
      'base': 8px,
    ),
  )
);
```

```ts
// vite.config.ts
import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';
import { resolve } from 'path';

export default defineConfig({
  plugins: [vue()],
  css: {
    preprocessorOptions: {
      scss: {
        additionalData: `@use "${resolve(__dirname, 'src/styles/element/index.scss')}" as *;`,
      },
    },
  },
});
```

### 4. 组件级样式覆盖

```vue
<template>
  <w-button class="custom-button">自定义按钮</w-button>
</template>

<style scoped>
.custom-button {
  --w3-button-bg-color: #722ed1;
  --w3-button-border-color: #722ed1;
  --w3-button-hover-bg-color: #9254de;
  --w3-button-hover-border-color: #9254de;
  --w3-button-active-bg-color: #531dab;
  --w3-button-active-border-color: #531dab;
  --w3-border-radius-base: 8px;
}
</style>
```

### 5. 使用 VueUse 的 useCssVar

```vue
<template>
  <div>
    <w-slider v-model="primaryHue" :min="0" :max="360" />
    <w-button type="primary" :style="{ backgroundColor: primaryColor }">
      动态颜色按钮
    </w-button>
  </div>
</template>

<script lang="ts" setup>
import { ref, computed } from 'vue';
import { useCssVar } from '@vueuse/core';

const primaryHue = ref(204); // WinDesign Next default hue

const primaryColor = computed(() => `hsl(${primaryHue.value}, 100%, 50%)`);

// 动态更新 CSS 变量
watch(primaryHue, (hue) => {
  const root = document.documentElement;
  root.style.setProperty('--w3-color-primary', `hsl(${hue}, 100%, 50%)`);
  root.style.setProperty(
    '--w3-color-primary-active-bg',
    `hsl(${hue}, 100%, 70%)`,
  );
  root.style.setProperty('--w3-color-primary-hover', `hsl(${hue}, 100%, 80%)`);
  root.style.setProperty('--w3-color-primary-press', `hsl(${hue}, 100%, 90%)`);
  root.style.setProperty('--w3-color-primary-plain', `hsl(${hue}, 100%, 95%)`);
  root.style.setProperty('--w3-color-primary-light', `hsl(${hue}, 100%, 98%)`);
});
</script>
```

### 6. 响应式主题

```css
/* styles/responsive.css */
:root {
  /* 默认桌面端 */
  --w3-font-size-base: 14px;
  --w3-component-size: 32px;
  --w3-border-radius-base: 4px;
}

/* 移动端适配 */
@media (max-width: 768px) {
  :root {
    --w3-font-size-base: 16px;
    --w3-component-size: 40px;
    --w3-border-radius-base: 6px;
  }
}
```

### 7. 主题配置持久化

```ts
// composables/useTheme.ts
import { ref, watch } from 'vue';

export interface ThemeConfig {
  primaryColor: string;
  borderRadius: 'small' | 'default' | 'large';
  fontSize: 'small' | 'default' | 'large';
}

const STORAGE_KEY = 'win-design-next-theme-config';

const defaultConfig: ThemeConfig = {
  primaryColor: '#2d5afa',
  borderRadius: 'default',
  fontSize: 'default',
};

export function useTheme() {
  const config = ref<ThemeConfig>({ ...defaultConfig });

  // 从存储中加载配置
  const loadConfig = () => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {
        config.value = { ...defaultConfig, ...JSON.parse(saved) };
      }
    } catch (e) {
      console.warn('Failed to load theme config', e);
    }
  };

  // 应用主题配置
  const applyConfig = (newConfig: Partial<ThemeConfig>) => {
    config.value = { ...config.value, ...newConfig };
    const root = document.documentElement;

    // 应用主色
    root.style.setProperty('--w3-color-primary', config.value.primaryColor);

    // 应用圆角
    const radiusMap: Record<ThemeConfig['borderRadius'], string> = {
      small: '2px',
      default: '4px',
      large: '8px',
    };
    root.style.setProperty(
      '--w3-border-radius-base',
      radiusMap[config.value.borderRadius],
    );

    // 应用字体大小
    const fontSizeMap: Record<ThemeConfig['fontSize'], string> = {
      small: '12px',
      default: '14px',
      large: '16px',
    };
    root.style.setProperty(
      '--w3-font-size-base',
      fontSizeMap[config.value.fontSize],
    );

    // 持久化
    localStorage.setItem(STORAGE_KEY, JSON.stringify(config.value));
  };

  // 重置配置
  const resetConfig = () => {
    applyConfig(defaultConfig);
  };

  return {
    config,
    loadConfig,
    applyConfig,
    resetConfig,
  };
}
```

```vue
<!-- ThemeSettings.vue -->
<template>
  <w-form :model="config" label-width="120px">
    <w-form-item label="主题色">
      <w-color-picker
        v-model="config.primaryColor"
        @change="handleColorChange"
      />
    </w-form-item>
    <w-form-item label="圆角">
      <w-radio-group v-model="config.borderRadius" @change="handleConfigChange">
        <w-radio-button label="small">小</w-radio-button>
        <w-radio-button label="default">默认</w-radio-button>
        <w-radio-button label="large">大</w-radio-button>
      </w-radio-group>
    </w-form-item>
    <w-form-item label="字体大小">
      <w-radio-group v-model="config.fontSize" @change="handleConfigChange">
        <w-radio-button label="small">小</w-radio-button>
        <w-radio-button label="default">默认</w-radio-button>
        <w-radio-button label="large">大</w-radio-button>
      </w-radio-group>
    </w-form-item>
    <w-form-item>
      <w-button @click="resetConfig">重置</w-button>
    </w-form-item>
  </w-form>
</template>

<script lang="ts" setup>
import { useTheme } from '@/composables/useTheme';
import type { ThemeConfig } from '@/composables/useTheme';

const { config, loadConfig, applyConfig, resetConfig } = useTheme();

onMounted(() => {
  loadConfig();
});

const handleColorChange = (color: string) => {
  applyConfig({ primaryColor: color });
};

const handleConfigChange = () => {
  applyConfig({});
};

const resetConfig = () => {
  resetConfig();
};
</script>
```

## 常见问题与建议

### Q: 主题变量没有生效？

1. 确保自定义样式在组件库样式之后引入
2. 检查 CSS 变量名是否正确（以 `--w3-` 开头）
3. 使用浏览器开发者工具检查变量是否被覆盖
4. 确认是否有其他样式文件覆盖了这些变量

### Q: 如何查看所有可用的 CSS 变量？

1. 查看 WinDesign Next 源码中的 SCSS 变量定义
2. 在浏览器开发者工具的 Elements 面板中查看 `:root` 样式
3. 参考官方文档的组件文档，每个组件都会列出相关的 CSS 变量

### Q: 动态主题切换后部分组件样式没更新？

1. 确保使用 CSS 变量而非硬编码颜色值
2. 某些样式可能在组件初始化时计算，需要强制更新
3. 检查是否有其他样式文件使用了 `!important` 覆盖

### Q: 如何在 SSR 中使用主题？

```ts
// nuxt.config.ts 或 SSR 配置
export default {
  css: ['win-design-next/dist/index.css', '~/styles/theme.css'],
  app: {
    head: {
      htmlAttrs: {
        class: 'custom-theme',
      },
    },
  },
};
```

### Q: CSS 变量 vs SCSS 变量如何选择？

**CSS 变量**：

- 适用于运行时动态切换主题
- 浏览器原生支持，性能较好
- 适用于简单到中等复杂度的主题定制

**SCSS 变量**：

- 适用于构建时的主题定制
- 需要重新编译才能生效
- 适用于深度定制和完全替换主题

## 最小示例

```vue
<template>
  <w-button @click="changeColor">切换颜色</w-button>
</template>

<script lang="ts" setup>
const colors = ['#2d5afa', '#67c23a', '#e6a23c', '#f56c6c'];
let currentIndex = 0;

const changeColor = () => {
  currentIndex = (currentIndex + 1) % colors.length;
  const root = document.documentElement;
  root.style.setProperty('--w3-color-primary', colors[currentIndex]);
};
</script>
```

## 与主 Skill 的回跳说明

- 若问题只涉及"简单品牌色修改"，回到主 Skill 的主题定制决策链
- 若涉及暗黑模式，查阅 `dark-mode.md`
- 若涉及特定组件的高级用法，查阅对应的组件参考文档

## 参考文档

- WinDesign Next 主题文档: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/dark-mode.html
- WinDesign Next CSS 变量参考: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/theming.html
- VueUse useCssVar: https://vueuse.org/core/useCssVar/
- CSS Custom Properties (MDN): https://developer.mozilla.org/en-US/docs/Web/CSS/Using_CSS_custom_properties
