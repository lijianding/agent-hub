# 设计规范

## 颜色规范

| 分类       | 主色      | 悬停色    | 点击色    | 背景色    | 边框色                 |
| ---------- | --------- | --------- | --------- | --------- | ---------------------- |
| **主题色** | `#2D5AFA` | `#5175F4` | `#1D39C4` | `#EAEEFE` | `rgba(45,90,250,.2)`   |
| **成功色** | `#00AB44` | `#08C955` | `#186C3A` | `#E8F6EE` | `rgba(0,171,68,.2)`    |
| **警告色** | `#FF8C00` | `#FFA500` | `#CC7000` | `#FFF4E6` | `rgba(255,140,0,.2)`   |
| **危险色** | `#EC0000` | `#FF1A1A` | `#B80000` | `#FFECEC` | `rgba(236,0,0,.2)`     |
| **信息色** | `#999999` | `#ADADAD` | `#7A7A7A` | `#F5F5F5` | `rgba(153,153,153,.2)` |
| **背景色** | `#CAD2EA` |
| **模块色** | `#FFFFFF` |           |           |

## 文字与字体

> **字体规定**: 项目统一使用 **思源黑体**（Source Han Sans / Noto Sans SC）

| 分类         | 项目                    | 值                                         |
| ------------ | ----------------------- | ------------------------------------------ |
| **字体**     | 主字体                  | 思源黑体（Source Han Sans / Noto Sans SC） |
| **文字颜色** | 标题/强调               | `#000000`                                  |
|              | 次要信息                | `#666666`                                  |
|              | 提示/置灰/占位符/禁用   | `#999999`                                  |
|              | 反白文字                | `#FFFFFF`                                  |
| **字体大小** | 超大/大/中/基础/小/超小 | `20px / 18px / 16px / 14px / 13px / 12px`  |

## 线条与阴影

| 分类         | 项目                      | 值                                                               |
| ------------ | ------------------------- | ---------------------------------------------------------------- |
| **线条颜色** | 模块分割线/文本/更浅/最浅 | `#BABABA / #C9C9C9 / #E9E9E9 / #F0F0F0`                          |
| **阴影**     | 常规/浅/更浅/深           | `0 2px 12px / 0 0 12px / 0 0 6px / 2px 0 4px` (rgba 0,0,0,.1~.2) |

## 布局规范

| 分类         | 项目                    | 值                                                   |
| ------------ | ----------------------- | ---------------------------------------------------- |
| **布局尺寸** | 顶部导航高度            | `48px`                                               |
|              | 左侧菜单宽度            | `200px`                                              |
| **布局间距** | 模块间距                | `8px`                                                |
| **组件间距** | 按钮/表格/分页/内容边框 | `16px`                                               |
| **间距规范** | 允许使用                | `4 / 8 / 12 / 16 / 20 / 24 / 28 / 32 / 36 / 40 / 48` |
| **标题层级** | H1~H6                   | `32 / 28 / 24 / 20 / 16 / 12`                        |

## 圆角

| 项目         | 值  |
| ------------ | --- |
| 内容区域圆角 | 0   |
| 左侧菜单圆角 | 0   |
| 顶部导航圆角 | 0   |

## CSS 变量

```css
:root {
  /* Brand colors */
  --w3-color-primary: #2d5afa;
  --w3-color-success: #00ab44;
  --w3-color-warning: #ff8c00;
  --w3-color-danger: #ec0000;
  --w3-color-error: #ec0000;
  --w3-color-info: #999999;

  /* Background colors */
  --w3-bg-color: #ffffff;
  --w3-bg-color-page: #eaeefe;
  --w3-bg-color-overlay: #ffffff;

  /* Text colors */
  --w3-font-color-normal: #000000;
  --w3-font-color-second: #666666;
  --w3-font-color-third: #999999;
  --w3-font-color-placeholder: #999999;

  /* Border colors */
  --w3-border-color: #c9c9c9;
  --w3-border-color-light: #e9e9e9;
  --w3-border-color-lighter: #f0f0f0;

  /* Font sizes */
  --w3-font-size-extra-large: 20px;
  --w3-font-size-large: 18px;
  --w3-font-size-medium: 16px;
  --w3-font-size-base: 14px;
  --w3-font-size-small: 13px;
  --w3-font-size-extra-small: 12px;

  /* Border radius */
  --w3-border-radius-base: 4px;
  --w3-border-radius-small: 2px;
  --w3-border-radius-round: 16px;
  --w3-border-radius-circle: 100%;

  /* Box shadow */
  --w3-box-shadow: 0px 2px 12px 0 rgba(0, 0, 0, 0.1);
  --w3-box-shadow-light: 0px 0px 12px rgba(0, 0, 0, 0.1);
  --w3-box-shadow-lighter: 0px 0px 6px rgba(0, 0, 0, 0.1);
  --w3-box-shadow-dark: 2px 0 4px 0 rgba(0, 0, 0, 0.2);
}
```
