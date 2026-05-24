# HTML 样式指南

HTML 日报采用炫酷的暗色玻璃态 (Dark Glassmorphism) 设计风格，包含左侧分类导航索引按钮。

## 基础结构

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <script src="https://cdn.tailwindcss.com"></script>
  <title>工作日报</title>
  <script>
    tailwind.config = {
      theme: {
        extend: {
          colors: {
            primary: '#3B82F6',
            secondary: '#8B5CF6',
            accent: '#F59E0B',
            dark: '#0F172A',
            card: '#1E293B',
            glass: 'rgba(30, 41, 59, 0.8)'
          }
        }
      }
    }
  </script>
</head>
```

## 页面布局

采用左右分栏布局：
- **左侧导航栏**：固定宽度 200px，包含分类索引按钮
- **右侧内容区**：自适应宽度，包含日报主体内容

```html
<body class="bg-dark min-h-screen">
  <div class="flex">
    <!-- 左侧导航 -->
    <aside class="fixed left-0 top-0 h-full w-56 bg-card/80 backdrop-blur-xl border-r border-white/10">
      <nav class="p-4 space-y-2">
        <!-- 分类索引按钮 -->
      </nav>
    </aside>

    <!-- 右侧内容 -->
    <main class="ml-56 flex-1 px-8 py-8">
      <!-- 日报内容 -->
    </main>
  </div>
</body>
```

## 分类索引按钮

每个按钮对应日报的一个章节，点击平滑滚动到对应位置：

```html
<button onclick="scrollToSection('overview')"
  class="nav-btn group flex items-center gap-3 px-4 py-3 rounded-xl bg-white/5 hover:bg-primary/20 transition-all duration-300 cursor-pointer border border-white/10 hover:border-primary/50">
  <span class="w-2 h-2 rounded-full bg-primary group-hover:scale-150 transition-transform"></span>
  <span class="text-slate-300 group-hover:text-white font-medium">今日概览</span>
</button>
```

分类按钮列表：
1. 今日概览 (`overview`)
2. 按项目汇总 (`projects`)
3. 已完成 (`completed`)
4. 进行中 (`in_progress`)
5. 待跟进 (`pending`)
6. 阻塞/延期 (`blocked`)
7. 重点任务 (`key_tasks`)
8. 问题与风险 (`risks`)
9. 明日计划 (`tomorrow`)
10. 总结 (`summary`)

## 玻璃态卡片样式

```html
<div class="glass-card bg-card/60 backdrop-blur-xl rounded-2xl border border-white/10 shadow-xl hover:shadow-primary/5 transition-all duration-300">
  <!-- 卡片内容 -->
</div>
```

## 状态标签样式

使用渐变和发光效果：

- **已完成**：`bg-gradient-to-r from-emerald-500/20 to-emerald-600/20 text-emerald-400 border-emerald-500/30`
- **进行中**：`bg-gradient-to-r from-blue-500/20 to-blue-600/20 text-blue-400 border-blue-500/30`
- **待跟进**：`bg-gradient-to-r from-amber-500/20 to-amber-600/20 text-amber-400 border-amber-500/30`
- **阻塞/延期**：`bg-gradient-to-r from-rose-500/20 to-rose-600/20 text-rose-400 border-rose-500/30`

## 统计卡片样式

```html
<div class="stat-card relative overflow-hidden bg-card/60 backdrop-blur-xl rounded-2xl p-6 border border-white/10">
  <div class="absolute inset-0 bg-gradient-to-br from-primary/5 to-transparent"></div>
  <div class="relative">
    <div class="text-4xl font-bold text-white glow-text">12</div>
    <div class="text-slate-400 text-sm mt-1">总任务数</div>
  </div>
</div>
```

## 任务列表项样式

```html
<div class="task-item group bg-white/5 hover:bg-white/10 rounded-xl p-4 border border-white/5 hover:border-primary/30 transition-all duration-300 cursor-pointer">
  <div class="flex items-center justify-between">
    <div class="flex-1">
      <h3 class="text-white font-medium group-hover:text-primary transition-colors">任务标题</h3>
      <div class="flex items-center gap-2 mt-2">
        <span class="status-tag px-2 py-1 rounded-lg text-xs font-medium">状态</span>
        <span class="text-slate-500 text-xs">项目名称</span>
      </div>
    </div>
    <div class="text-slate-500 text-sm">#ID</div>
  </div>
</div>
```

## 重点任务卡片样式

```html
<div class="key-task-card relative bg-gradient-to-br from-primary/10 to-secondary/10 rounded-2xl p-6 border border-primary/20">
  <div class="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-primary to-secondary rounded-t-2xl"></div>
  <h3 class="text-xl font-bold text-white mb-3">任务名称</h3>
  <ul class="space-y-2 text-slate-300">
    <li class="flex items-center gap-2">
      <span class="w-1.5 h-1.5 rounded-full bg-primary"></span>
      <span>重要性：...</span>
    </li>
  </ul>
</div>
```

## 动画效果

```css
/* 平滑滚动 */
html { scroll-behavior: smooth; }

/* 发光文字效果 */
.glow-text {
  text-shadow: 0 0 20px rgba(59, 130, 246, 0.5);
}

/* 渐入动画 */
.fade-in {
  animation: fadeIn 0.5s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
```

## 打印友好

- 使用 `@media print` 隐藏左侧导航
- 保持内容区域完整显示
- 调整颜色为打印友好版本

## 汇报人信息

在页面顶部显示汇报人：

```html
<header class="mb-8">
  <div class="flex items-center justify-between">
    <div>
      <h1 class="text-3xl font-bold text-white glow-text">工作日报</h1>
      <p class="text-slate-400 mt-2">日期：2026-05-24</p>
    </div>
    <div class="glass-card px-6 py-3 rounded-xl">
      <div class="text-slate-400 text-sm">汇报人</div>
      <div class="text-white font-medium">丁立建</div>
    </div>
  </div>
</header>
```