# WinDesign Next 组件列表

> **重要**: 只能使用以下组件，禁止使用不存在的组件！

## 基础组件 (Basic)

- `w-button` - 按钮
- `w-button-group` - 按钮组
- `w-icon` - 图标
- `w-link` - 链接
- `w-text` - 文本
- `w-divider` - 分割线

## 表单组件 (Form)

- `w-form` - 表单
- `w-form-item` - 表单项
- `w-input` - 输入框
- `w-input-number` - 数字输入框
- `w-input-tag` - 标签输入框
- `w-textarea` - 文本域
- `w-select` - 选择器
- `w-option` - 选项
- `w-option-group` - 选项组
- `w-select-v2` - 虚拟化选择器
- `w-checkbox` - 多选框
- `w-checkbox-button` - 多选框按钮
- `w-checkbox-group` - 多选框组
- `w-radio` - 单选框
- `w-radio-button` - 单选框按钮
- `w-radio-group` - 单选框组
- `w-switch` - 开关
- `w-slider` - 滑块
- `w-rate` - 评分
- `w-date-picker` - 日期选择器
- `w-date-picker-panel` - 日期选择面板
- `w-time-picker` - 时间选择器
- `w-time-select` - 时间选择
- `w-cascader` - 级联选择器
- `w-cascader-panel` - 级联面板
- `w-color-picker` - 颜色选择器
- `w-color-picker-panel` - 颜色选择面板
- `w-upload` - 上传
- `w-transfer` - 穿梭框
- `w-autocomplete` - 自动补全
- `w-mention` - 提及

## 数据展示 (Data Display)

- `w-table` - 表格
- `w-table-column` - 表格列
- `w-table-v2` - 虚拟化表格
- `w-table-select` - 表格选择器
- `w-pagination` - 分页
- `w-tree` - 树形控件
- `w-tree-v2` - 虚拟化树
- `w-tree-select` - 树形选择
- `w-list` - 列表
- `w-list-item` - 列表项
- `w-list-item-meta` - 列表项元信息
- `w-descriptions` - 描述列表
- `w-descriptions-item` - 描述列表项
- `w-statistic` - 统计数值
- `w-countdown` - 倒计时
- `w-tag` - 标签
- `w-check-tag` - 可选标签
- `w-badge` - 徽章
- `w-progress` - 进度条
- `w-avatar` - 头像
- `w-image` - 图片
- `w-image-viewer` - 图片查看器
- `w-calendar` - 日历
- `w-timeline` - 时间线
- `w-timeline-item` - 时间线项
- `w-carousel` - 走马灯
- `w-carousel-item` - 走马灯项
- `w-skeleton` - 骨架屏
- `w-skeleton-item` - 骨架屏项
- `w-empty` - 空状态
- `w-result` - 结果

## 导航组件 (Navigation)

- `w-menu` - 菜单
- `w-menu-item` - 菜单项
- `w-menu-item-group` - 菜单项组
- `w-sub-menu` - 子菜单
- `w-tabs` - 标签页
- `w-tab-pane` - 标签页面板
- `w-breadcrumb` - 面包屑
- `w-breadcrumb-item` - 面包屑项
- `w-dropdown` - 下拉菜单
- `w-dropdown-menu` - 下拉菜单列表
- `w-dropdown-item` - 下拉菜单项
- `w-page-header` - 页头
- `w-steps` - 步骤条
- `w-step` - 步骤
- `w-anchor` - 锚点
- `w-anchor-link` - 锚点链接
- `w-segmented` - 分段控制器

## 布局组件 (Layout)

- `w-container` - 布局容器
- `w-header` - 顶栏容器
- `w-aside` - 侧边栏容器
- `w-main` - 主要区域容器
- `w-footer` - 底栏容器
- `w-row` - 行
- `w-col` - 列
- `w-space` - 间距
- `w-splitter` - 分割面板
- `w-splitter-panel` - 分割面板项
- `w-affix` - 固钉
- `w-backtop` - 回到顶部

## 反馈组件 (Feedback)

- `w-dialog` - 对话框
- `w-modal` - 模态框
- `w-drawer` - 抽屉
- `w-tooltip` - 文字提示
- `w-popover` - 气泡弹出框
- `w-popper` - 弹出层
- `w-popconfirm` - 气泡确认框
- `w-alert` - 警告
- `w-message` - 消息提示（组件形式，推荐用函数调用）
- `w-notification` - 通知（组件形式，推荐用函数调用）
- `w-message-box` - 消息弹框（组件形式，推荐用函数调用）
- `w-loading` - 加载（组件形式，推荐用函数调用）
- `w-card` - 卡片

## 其他组件 (Others)

- `w-config-provider` - 全局配置
- `w-scrollbar` - 滚动条
- `w-collapse` - 折叠面板
- `w-collapse-item` - 折叠面板项
- `w-collapse-transition` - 折叠过渡
- `w-watermark` - 水印
- `w-tour` - 漫游式引导
- `w-tour-step` - 漫游式引导步骤
- `w-title` - 标题
- `w-status` - 状态
- `w-fake-arrow` - 仿箭头
- `w-auto-resizer` - 自动调整大小

## 函数式调用 (Function Calls)

以下不是组件，而是函数调用方式：

```ts
// 消息提示
import { WMessage } from 'win-design-next';
WMessage.success('操作成功');
WMessage.warning('警告信息');
WMessage.error('错误信息');
WMessage.info('提示信息');

// 通知
import { WNotification } from 'win-design-next';
WNotification({
  title: '标题',
  message: '消息内容',
  type: 'success',
  duration: 3000,
});

// 消息弹框
import { WMessageBox } from 'win-design-next';
WMessageBox.confirm('确定删除吗？', '提示', {
  confirmButtonText: '确定',
  cancelButtonText: '取消',
  type: 'warning',
});

// 加载
import { WLoading } from 'win-design-next';
const loading = WLoading.service({ lock: true, text: '加载中...' });
loading.close();
```

## 常见错误

| ❌ 错误 | ✅ 正确 | 说明 |
|--------|--------|------|
| `w-virtualized-select` | `w-select-v2` | 虚拟化选择器 |
| `w-virtualized-table` | `w-table-v2` | 虚拟化表格 |
| `w-loading` (作为组件) | `WLoading.service()` | Loading 是函数调用 |
| `w-message` (作为组件) | `WMessage.success()` | Message 是函数调用 |
| `w-notification` (作为组件) | `WNotification()` | Notification 是函数调用 |
| `w-message-box` (作为组件) | `WMessageBox.confirm()` | MessageBox 是函数调用 |
| `w-form-item` 不在 `w-form` 内 | 必须在 `w-form` 内 | FormItem 必须在 Form 内 |
| `w-option` 不在 `w-select` 内 | 必须在 `w-select` 内 | Option 必须在 Select 内 |
