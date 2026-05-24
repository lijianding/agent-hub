# 集成笔记

## VueUse 集成

WinDesign Next 可与 VueUse 配合使用：

```ts
import { useDark, useToggle } from '@vueuse/core';

const isDark = useDark();
const toggleDark = useToggle(isDark);
```

## 国际化 (i18n)

```ts
import zhCn from 'win-design-next/dist/locale/zh-cn.mjs';
import en from 'win-design-next/dist/locale/en.mjs';

// 在组件中使用
<w-config-provider :locale="zhCn">
  <app />
</w-config-provider>
```

**可用语言：**

- `zh-cn` - 简体中文
- `en` - 英文
