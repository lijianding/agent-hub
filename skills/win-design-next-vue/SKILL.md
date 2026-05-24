---
name: win-design-next-vue
description: WinDesign Next Vue 3 component library usage guide for medical/healthcare applications. Covers component installation, basic components, forms, tables, theme customization, dark mode, and best practices. Use whenever working with WinDesign Next components (w- prefix), theming, dark mode, or any Vue 3 project using win-design-next package from internal registry.
---

# WinDesign Next

## S - Scope

- **Target**: `win-design-next@^1` with Vue 3.3+
- **Cover**: Basic components, layout components, navigation components, input components, data display components, feedback components, theme customization (5 built-in themes), dark mode, internationalization
- **Internal Registry**: Published on `http://172.16.9.57:8081/repository/npm-group/`
- **Component Prefix**: `w-` (e.g., w-button, w-form, w-table)
- **Avoid**: Undocumented internal APIs, DOM manipulation hacks, other Element UI tech stacks (Element UI for Vue 2)

### Default assumptions (when not explicitly specified)

- **Language**: TypeScript + `<script setup>` syntax
- **Style approach**: CSS variables (preferred) over SCSS
- **CSS Reset**: Use `normalize.css` for consistent cross-browser styling
- **Provider**: Use a single `w-config-provider` at the app root for unified configuration
- **Icons**: Use `@win-design-next/icons-vue` icon library. **MUST verify icon exists in `references/icons.md` before using. If not found, create custom SVG component.**

### Scope rules (must follow)

1. Only use APIs documented in TDesign official documentation
2. Do not invent props, events, or component names
3. Never use `@ts-ignore` to bypass type checking; consult official type definitions first for type issues
4. If encountering potential bugs or documentation-behavior inconsistencies, clearly inform users and guide them to submit an Issue
5. Example code must be directly runnable, no pseudo-code or ellipsis placeholders

### Complex triggers (must open corresponding `Reference`)

| Trigger Condition                                                    | Reference                        |
| -------------------------------------------------------------------- | -------------------------------- |
| **完整组件列表（必看）**                                             | `references/components.md`       |
| 设计规范（颜色、字体、布局、CSS 变量）                               | `references/design-specs.md`     |
| 创建新项目（完整流程、配置、示例）                                   | `references/project-setup.md`    |
| Advanced theme customization (multiple variables, dynamic switching) | `references/theming-advanced.md` |
| Dark mode implementation (system preference, partial dark)           | `references/dark-mode.md`        |
| Advanced forms (dynamic fields, complex validation)                  | `references/form-advanced.md`    |
| Advanced tables (virtual scroll, editable cells, server operations)  | `references/table-advanced.md`   |
| Complex selects (async search, cascading, tree)                      | `references/select-advanced.md`  |
| login design（登录页设计规范）                                       | `references/login-design.md`     |
| header design（导航栏设计规范）                                      | `references/header-design.md`    |
| menu design（菜单设计规范）                                          | `references/menu-design.md`      |
| Icon usage (通用图标完整列表，**必须先读取此文件验证图标存在**)      | `references/icons.md`            |
| Business icons (行业标识/医疗图标完整列表)                           | `references/icons-business.md`   |
| table design（表格设计规范）                                         | `references/table-design.md`     |
| form design（表单设计规范）                                          | `references/form-design.md`      |
| 集成笔记（VueUse、国际化、自动导入）                                 | `references/integration.md`      |
| banner design（患者 Banner 设计规范）                                | `references/banner-design.md`    |

## C - Context

### 1) When to use WinDesign Next

Use WinDesign Next when:

- Building medical/healthcare applications
- Working with Vue 3 ecosystem on internal projects
- Need consistent design system with pre-built components
- Require internationalization (i18n) support
- Need dark mode theming
- Require 5 built-in themes: 主色蓝, 山梗紫, 芙蓉粉, 松柏绿, 落栗棕

## P - Process

### 1) Identify component hierarchy

```
User requirements
  ├── Basic display → Button / Link / Icon
  ├── Layout structure → Row / Col  / Space / Divider
  ├── Navigation interaction → Menu / Tabs / Breadcrumb / Steps / Pagination
  ├── Data input → Form / Input / Select / DatePicker / Upload / ...
  ├── Data display → Table / List / Tree / Card / Descriptions / ...
  └──Feedback → Message / Notification / Dialog / Drawer / Loading
```

### 2) Read design specifications BEFORE creating pages

**IMPORTANT**: Before creating any page or component, you MUST read `references/design-specs.md` to ensure:

- Correct color usage (primary, success, warning, danger, info colors)
- Correct border colors (`#e9e9e9` for light borders, `#c9c9c9` for module dividers)
- Correct font sizes (32/28/24/20/16/12px for H1-H6, 14px for base)
- Correct spacing (8px module spacing, 16px component spacing)
- Using CSS variables instead of hardcoded values

### 3) Clarify context before making suggestions

Before providing component recommendations, confirm:

- Vue version (3.3+ recommended)
- Whether `w-config-provider` is configured
- Whether dark mode support is needed
- Whether there are special i18n requirements
- Data volume (affects whether virtual scroll is needed)

### 4) ConfigProvider configuration first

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

### 5) Component selection rules

| Scenario               | Recommended Component              | Notes                                          |
| ---------------------- | ---------------------------------- | ---------------------------------------------- |
| Simple list display    | `List` or `Descriptions`           | Small data, no complex interaction             |
| Complex data table     | `Table`                            | Supports sorting, filtering, pagination        |
| Large data table       | `Table` + `TableV2`                | Use TableV2 for virtual scroll                 |
| Tree data selection    | `TreeSelect`                       | Single/multiple tree selection                 |
| Cascading selection    | `Cascader`                         | Multi-level linked selection                   |
| Simple dropdown        | `Select`                           | Moderate number of options                     |
| Remote search select   | `Select` + `filterable` + `remote` | Disable local filtering                        |
| Virtual scroll select  | `SelectV2`                         | For large datasets with virtual scrolling      |
| Table dropdown         | `TableSelect`                      | Dropdown table selection (v1.1.5+)             |
| File upload            | `Upload`                           | Supports drag, multi-file, custom request      |
| Form collection        | `Form` + `FormItem`                | Unified validation and submit                  |
| Light notification     | `WMessage`                         | Operation feedback, auto-dismiss (3000ms)      |
| Important notification | `WNotification`                    | Requires user confirmation or contains actions |
| Confirmation action    | `WMessageBox.confirm`              | Use for destructive actions                    |
| Side panel details     | `WDrawer`                          | Without interrupting page flow                 |
| Modal dialog           | `WDialog` or `WModal`              | Primary modal components                       |
| Date selection         | `DatePicker`                       | Comprehensive date/time picker                 |
| Time selection         | `TimePicker`                       | Time-only selection                            |
| Color selection        | `ColorPicker`                      | Color value input                              |
| Progress display       | `Progress` or `WLoading`           | Progress indicator vs loading state            |

### 6) Form decision chain

```
Need to collect user input?
  ├── Yes → Use Form wrapper
  │     ├── Need dynamic add/remove fields? → See form-advanced.md
  │     ├── Need cross-field linking? → See form-advanced.md
  │     └── Simple form → Use FormItem + rules
  └── No → Use input component directly
```

### 7) Table decision chain

```
Need to display list data?
  ├── Data > 1000 rows? → Use TableV2 + :columns (虚拟滚动)
  ├── Need server-side pagination/sorting? → See table-advanced.md
  ├── Need editable cells? → See table-advanced.md
  └── Simple table → Use Table + <w-table-column> 子组件
```

**重要**:
- `w-table` 必须使用 `<w-table-column>` 子组件定义列
- `w-table-v2` 必须使用 `:columns` 属性定义列
- 禁止在 `w-table` 上使用 `:columns` 属性

### 8) Theme customization decision chain

```
Need to customize theme?
  ├── Use built-in theme? → Use ConfigProvider theme prop
  │   ├── 主色蓝 (default)
  │   ├── 山梗紫 (sauce-purple)
  │   ├── 芙蓉粉 (maternity-pink)
  │   ├── 松柏绿 (innovation-green)
  │   └── 落栗棕 (calendula)
  ├── Only modify brand color → ConfigProvider theme prop
  ├── Deep customization → See theming-advanced.md
  └── Dark mode → See dark-mode.md
```

### 9) Route complex scenarios to `Reference`

When identifying trigger conditions from the Complex triggers table, must:

1. Inform user this is a complex scenario
2. Open the corresponding Reference document
3. Provide suggestions based on recommended patterns in Reference

### 10) Accessibility and performance checks

- Ensure form controls have appropriate `label`
- Enable virtual scroll or pagination for large data scenarios
- Avoid complex calculations in `template`, use `computed`
- Ensure stable `key` for list rendering

---

## O - Output

### Output should include (as needed)

1. **Component recommendation**: Component name and selection rationale
2. **Minimal configuration**: Required ConfigProvider setup
3. **Code example**: Directly runnable `<script setup>` code
4. **Performance tips**: Notes for large data, frequent updates scenarios
5. **Reference path**: Point to corresponding reference docs for complex scenarios
6. **Official documentation link**: Related component's official documentation URL

### Output forbidden

1. Unverified APIs or props
2. Hack code relying on specific internal implementations
3. Incomplete code snippets (missing imports or key configurations)
4. Code for other TDesign tech stacks (React/Miniprogram)
5. Syntax incompatible with user's Vue

### Regression checklist

- [ ] **ConfigProvider**: Is root component configured, are theme tokens effective
- [ ] **Form**: Are `rules` defined, is validation trigger (`trigger`) correct, is `model` two-way binding correct
- [ ] **Table**: Does `row-key` provide stable unique value, is `columns` cached with `computed`
- [ ] **Select**: Is local filtering disabled for remote search (`filterable` + `:filter` returns true)
- [ ] **Tree/TreeSelect**: Does `keys` config match data structure, does async load `load` function return Promise
- [ ] **Dark Mode**: Is `theme-mode` attribute added to `<html>` or root element
- [ ] **Icons**: Are icons correctly imported from `@win-design-next/icons-vue`? Have you verified each icon name exists in `references/icons.md`? If icon not found, did you create a custom SVG component?
- [ ] **TypeScript**: Are component props types correct, do event callback parameter types match
- [ ] **CSS Reset**: Is `normalize.css` imported before WinDesign Next styles in main.ts
- [ ] **CSS Class Prefix**: Are all CSS selectors using `.w3-` prefix instead of `.w-`? WinDesign Next components render with `.w3-*` class names (e.g., `.w3-input`, `.w3-menu-item`, `.w3-table__header-wrapper`)

## Quick Reference

### Installation

```bash
# WinDesign Next 组件库
npm install win-design-next --registry http://172.16.9.57:8081/repository/npm-group/ --save

# Icon library
npm install @win-design-next/icons-vue --registry http://172.16.9.57:8081/repository/npm-group/ --save

# CSS Reset - 跨浏览器样式一致性
npm install normalize.css --save
```

### Full Import

```ts
// main.ts
import { createApp } from 'vue';
import WinDesignNext from 'win-design-next';
import 'normalize.css'; // CSS Reset - 必须在组件库样式之前引入
import 'win-design-next/dist/index.css';
import App from './App.vue';

const app = createApp(App);

app.use(WinDesignNext);
app.mount('#app');
```

## Best Practices

1. **Use TypeScript** for type safety and better IDE support
2. **Use CSS variables** for theming instead of SCSS (preferred for runtime changes)
3. **Use normalize.css** for consistent cross-browser styling (import before component library)
4. **Provide stable keys** for list items
5. **Use computed** for derived data instead of methods in templates
6. **Handle loading states** for async operations
7. **Use appropriate feedback** (Message for quick feedback, Notification for important alerts)
8. **Responsive design** - use w-row/w-col for grid layouts
9. **Use internal registry** - always configure npm registry for WinDesign packages
10. **Use built-in themes** - prefer ConfigProvider themes over custom CSS when possible
11. **Only use icons from icons.md** - always verify icon names against `references/icons.md` before using. If icon not found, either use a similar icon from the list OR create a custom SVG component
12. **Copy assets from skill directory** - when creating login/header components, copy required assets from skill's `assets/` folder to project

---

## Icon Usage Rules

**IMPORTANT**: Only use icons that exist in `references/icons.md`. Common mistakes to avoid:

**Before using any icon, verify it exists in `references/icons.md`**

---

## Asset Files Rules

When creating components that require assets (login page, header, etc.), always copy required files from skill's `assets/` directory:

**Login page assets:**

```bash
cp /path/to/skill/assets/login-bg.png {project}/src/assets/
cp /path/to/skill/assets/login-logo.png {project}/src/assets/logo.png
```

**Header assets:**

```bash
cp /path/to/skill/assets/logo.png {project}/src/assets/
cp /path/to/skill/assets/Avatar.png {project}/src/assets/
```

**Available assets in skill directory:**
| File | Usage |
|------|-------|
| `login-bg.png` | Login page background |
| `login-logo.png` | Login page logo |
| `logo.png` | Header/system logo |
| `Avatar.png` | Default user avatar |

---

## Anti-Patterns to Avoid

1. **Don't use v-for without keys** - always provide stable keys
2. **Don't inline complex logic** in templates - use computed or methods
3. **Don't ignore TypeScript types** - define proper interfaces
4. **Don't hardcode theme colors** - use CSS variables
5. **Don't use native confirm/alert** - use WMessageBox instead
6. **Don't forget loading states** - show WLoading for async operations
7. **Don't override component styles with !important** - use CSS variables or scoped styles
8. **Don't modify node_modules** - customize via proper theming methods
9. **Don't forget internal registry** - always use internal npm registry URL
10. **Don't use wrong component prefix** - components use 'w-' prefix, not 'el-'
11. **Don't guess icon names** - always verify icons exist in `references/icons.md` before using. If not found, use a similar icon from the list OR create a custom SVG component
12. **Create custom SVG when needed** - if no suitable icon exists in the library, create a custom SVG component instead of guessing icon names
13. **Don't hardcode asset paths** - copy assets from skill directory and import them properly
14. **Don't use wrong input slots** - use `#prefix` and `#suffix`, NOT `#prefixIcon` or `#suffixIcon`
15. **Don't import normalize.css after component library** - must import before `win-design-next/dist/index.css`
16. **Don't use wrong CSS class prefix** - component rendered classes use `.w3-` prefix (e.g., `.w3-input`, `.w3-menu-item`, `.w3-table__header-wrapper`), NOT `.w-` prefix

---

### Official Resources

- Official Documentation: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/overview.html
- Installation Guide: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/installation.html
- Design Specifications: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/guide/welcome.html
- TFS Repository: http://tfs2018-web.winning.com.cn:8080/tfs/WN_HIS/UED/_git/win-design-next
- Internal NPM Registry: http://172.16.9.57:8081/repository/npm-group/
