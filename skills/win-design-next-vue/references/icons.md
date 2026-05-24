# WinDesign Next 通用图标参考

本文档包含 WinDesign Next 所有通用图标的完整列表和使用说明。

## 安装

```bash
# npm
npm install @win-design-next/icons-vue --registry http://172.16.9.57:8081/repository/npm-group/ --save

# yarn
yarn add @win-design-next/icons-vue --registry http://172.16.9.57:8081/repository/npm-group/ --save

# pnpm
pnpm install @win-design-next/icons-vue --registry http://172.16.9.57:8081/repository/npm-group/ --save
```

## 全局注册

```ts
// main.ts
import * as WinDesignNextIconsVue from '@win-design-next/icons-vue'

const app = createApp(App)
for (const [key, component] of Object.entries(WinDesignNextIconsVue)) {
  app.component(key, component)
}
```

## 使用方式

### 1. 直接使用 SVG 图标组件

```vue
<template>
  <Search />
  <Edit />
  <Delete />
</template>

<script lang="ts" setup>
import { Search, Edit, Delete } from '@win-design-next/icons-vue'
</script>
```

### 2. 结合 w-icon 使用

```vue
<template>
  <w-icon :size="20" color="#409EFC">
    <Search />
  </w-icon>
</template>

<script lang="ts" setup>
import { Search } from '@win-design-next/icons-vue'
</script>
```

### 3. 在按钮中使用

```vue
<template>
  <w-button :icon="Search">搜索</w-button>
  <w-button type="primary">
    <template #icon>
      <Edit />
    </template>
    编辑
  </w-button>
</template>

<script lang="ts" setup>
import { Search, Edit } from '@win-design-next/icons-vue'
</script>
```

### 4. 加载动画

通过添加额外的类名 `is-loading`，图标会在 2 秒内旋转 360 度：

```vue
<template>
  <w-icon class="is-loading">
    <Loading />
  </w-icon>
</template>
```

## w-icon API

### Attributes

| 属性名 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| color | svg 的 fill 颜色 | `string` | 继承颜色 |
| size | SVG 图标的大小，size x size | `number` / `string` | 继承字体大小 |

### Slots

| 名称 | 说明 |
| --- | --- |
| default | 自定义默认内容 |

---

## 图标完整列表

### 通用类

| 图标名称 | 导入方式 | 用途说明 |
| --- | --- | --- |
| `Home` | `import { Home } from '@win-design-next/icons-vue'` | 首页 |
| `Search` | `import { Search } from '@win-design-next/icons-vue'` | 搜索 |
| `Edit` | `import { Edit } from '@win-design-next/icons-vue'` | 编辑 |
| `Delete` | `import { Delete } from '@win-design-next/icons-vue'` | 删除 |
| `Copy` | `import { Copy } from '@win-design-next/icons-vue'` | 复制 |
| `Cut` | `import { Cut } from '@win-design-next/icons-vue'` | 剪切 |
| `Paste` | `import { Paste } from '@win-design-next/icons-vue'` | 粘贴 |
| `Drag` | `import { Drag } from '@win-design-next/icons-vue'` | 拖拽 |
| `Enter` | `import { Enter } from '@win-design-next/icons-vue'` | 进入 |
| `Setting` | `import { Setting } from '@win-design-next/icons-vue'` | 设置 |
| `SettingFilled` | `import { SettingFilled } from '@win-design-next/icons-vue'` | 设置（填充） |
| `Download` | `import { Download } from '@win-design-next/icons-vue'` | 下载 |
| `Date` | `import { Date } from '@win-design-next/icons-vue'` | 日期 |
| `Time` | `import { Time } from '@win-design-next/icons-vue'` | 时间 |
| `User` | `import { User } from '@win-design-next/icons-vue'` | 用户 |
| `CircleLoading` | `import { CircleLoading } from '@win-design-next/icons-vue'` | 圆形加载 |
| `Loading` | `import { Loading } from '@win-design-next/icons-vue'` | 加载 |
| `Others` | `import { Others } from '@win-design-next/icons-vue'` | 更多 |
| `OthersFilled` | `import { OthersFilled } from '@win-design-next/icons-vue'` | 更多（填充） |
| `OthersVertical` | `import { OthersVertical } from '@win-design-next/icons-vue'` | 更多（垂直） |
| `Code` | `import { Code } from '@win-design-next/icons-vue'` | 代码 |
| `Fullscreen` | `import { Fullscreen } from '@win-design-next/icons-vue'` | 全屏 |
| `FullscreenExit` | `import { FullscreenExit } from '@win-design-next/icons-vue'` | 退出全屏 |
| `Filter` | `import { Filter } from '@win-design-next/icons-vue'` | 筛选 |
| `Refresh` | `import { Refresh } from '@win-design-next/icons-vue'` | 刷新 |
| `RefreshRight` | `import { RefreshRight } from '@win-design-next/icons-vue'` | 向右刷新 |
| `RefreshLeft` | `import { RefreshLeft } from '@win-design-next/icons-vue'` | 向左刷新 |
| `Reply` | `import { Reply } from '@win-design-next/icons-vue'` | 回复 |
| `Repost` | `import { Repost } from '@win-design-next/icons-vue'` | 转发 |
| `Skin` | `import { Skin } from '@win-design-next/icons-vue'` | 皮肤/主题 |
| `Star` | `import { Star } from '@win-design-next/icons-vue'` | 星标 |
| `StarFilled` | `import { StarFilled } from '@win-design-next/icons-vue'` | 星标（填充） |

### 业务类

| 图标名称 | 导入方式 | 用途说明 |
| --- | --- | --- |
| `BedsideCard` | `import { BedsideCard } from '@win-design-next/icons-vue'` | 床头卡 |
| `Freeze` | `import { Freeze } from '@win-design-next/icons-vue'` | 冻结 |
| `Defrost` | `import { Defrost } from '@win-design-next/icons-vue'` | 解冻 |

### 方向类

| 图标名称 | 导入方式 | 用途说明 |
| --- | --- | --- |
| `CaretLeft` | `import { CaretLeft } from '@win-design-next/icons-vue'` | 左三角 |
| `CaretRight` | `import { CaretRight } from '@win-design-next/icons-vue'` | 右三角 |
| `CaretTop` | `import { CaretTop } from '@win-design-next/icons-vue'` | 上三角 |
| `CaretBottom` | `import { CaretBottom } from '@win-design-next/icons-vue'` | 下三角 |
| `ArrowLeft` | `import { ArrowLeft } from '@win-design-next/icons-vue'` | 左箭头 |
| `ArrowUp` | `import { ArrowUp } from '@win-design-next/icons-vue'` | 上箭头 |
| `ArrowRight` | `import { ArrowRight } from '@win-design-next/icons-vue'` | 右箭头 |
| `ArrowDown` | `import { ArrowDown } from '@win-design-next/icons-vue'` | 下箭头 |
| `DArrowLeft` | `import { DArrowLeft } from '@win-design-next/icons-vue'` | 双左箭头 |
| `DArrowBottom` | `import { DArrowBottom } from '@win-design-next/icons-vue'` | 双下箭头 |
| `DArrowRight` | `import { DArrowRight } from '@win-design-next/icons-vue'` | 双右箭头 |
| `DArrowTop` | `import { DArrowTop } from '@win-design-next/icons-vue'` | 双上箭头 |
| `ArrowBottomCircle` | `import { ArrowBottomCircle } from '@win-design-next/icons-vue'` | 下箭头（圆圈） |
| `ArrowTopCircle` | `import { ArrowTopCircle } from '@win-design-next/icons-vue'` | 上箭头（圆圈） |
| `ArrowLeftCircle` | `import { ArrowLeftCircle } from '@win-design-next/icons-vue'` | 左箭头（圆圈） |
| `ArrowRightCircle` | `import { ArrowRightCircle } from '@win-design-next/icons-vue'` | 右箭头（圆圈） |
| `ArrowBottomSolid` | `import { ArrowBottomSolid } from '@win-design-next/icons-vue'` | 下箭头（实心） |
| `ArrowTopSolid` | `import { ArrowTopSolid } from '@win-design-next/icons-vue'` | 上箭头（实心） |
| `ArrowLeftSolid` | `import { ArrowLeftSolid } from '@win-design-next/icons-vue'` | 左箭头（实心） |
| `ArrowRightSolid` | `import { ArrowRightSolid } from '@win-design-next/icons-vue'` | 右箭头（实心） |
| `ArrowLeftRight` | `import { ArrowLeftRight } from '@win-design-next/icons-vue'` | 左右箭头 |
| `ArrowTopBottom` | `import { ArrowTopBottom } from '@win-design-next/icons-vue'` | 上下箭头 |
| `CircleLeft` | `import { CircleLeft } from '@win-design-next/icons-vue'` | 圆形左 |
| `CircleRight` | `import { CircleRight } from '@win-design-next/icons-vue'` | 圆形右 |
| `CircleTop` | `import { CircleTop } from '@win-design-next/icons-vue'` | 圆形上 |
| `CircleBottom` | `import { CircleBottom } from '@win-design-next/icons-vue'` | 圆形下 |
| `Back` | `import { Back } from '@win-design-next/icons-vue'` | 返回 |
| `Bottom` | `import { Bottom } from '@win-design-next/icons-vue'` | 底部 |
| `Top` | `import { Top } from '@win-design-next/icons-vue'` | 顶部 |
| `Right` | `import { Right } from '@win-design-next/icons-vue'` | 右侧 |
| `BottomLeft` | `import { BottomLeft } from '@win-design-next/icons-vue'` | 左下 |
| `BottomRight` | `import { BottomRight } from '@win-design-next/icons-vue'` | 右下 |
| `TopLeft` | `import { TopLeft } from '@win-design-next/icons-vue'` | 左上 |
| `TopRight` | `import { TopRight } from '@win-design-next/icons-vue'` | 右上 |
| `Decrease` | `import { Decrease } from '@win-design-next/icons-vue'` | 减少 |
| `Increase` | `import { Increase } from '@win-design-next/icons-vue'` | 增加 |
| `DirectionRight` | `import { DirectionRight } from '@win-design-next/icons-vue'` | 方向右 |
| `DirectionLeft` | `import { DirectionLeft } from '@win-design-next/icons-vue'` | 方向左 |
| `RightSolid` | `import { RightSolid } from '@win-design-next/icons-vue'` | 右（实心） |
| `LeftSolid` | `import { LeftSolid } from '@win-design-next/icons-vue'` | 左（实心） |
| `BottomSolid` | `import { BottomSolid } from '@win-design-next/icons-vue'` | 下（实心） |
| `TopSolid` | `import { TopSolid } from '@win-design-next/icons-vue'` | 上（实心） |
| `DCaret` | `import { DCaret } from '@win-design-next/icons-vue'` | 双三角 |
| `MoveDown` | `import { MoveDown } from '@win-design-next/icons-vue'` | 下移 |
| `MoveUp` | `import { MoveUp } from '@win-design-next/icons-vue'` | 上移 |
| `Sort` | `import { Sort } from '@win-design-next/icons-vue'` | 排序 |
| `SortDown` | `import { SortDown } from '@win-design-next/icons-vue'` | 降序 |
| `SortUp` | `import { SortUp } from '@win-design-next/icons-vue'` | 升序 |
| `Swap` | `import { Swap } from '@win-design-next/icons-vue'` | 交换 |
| `SwapLeft` | `import { SwapLeft } from '@win-design-next/icons-vue'` | 左交换 |
| `SwapRight` | `import { SwapRight } from '@win-design-next/icons-vue'` | 右交换 |
| `Stretch` | `import { Stretch } from '@win-design-next/icons-vue'` | 拉伸 |
| `Shrink` | `import { Shrink } from '@win-design-next/icons-vue'` | 收缩 |
| `AtBottom` | `import { AtBottom } from '@win-design-next/icons-vue'` | 置底 |
| `BackTop` | `import { BackTop } from '@win-design-next/icons-vue'` | 回到顶部 |

### 状态类

| 图标名称 | 导入方式 | 用途说明 |
| --- | --- | --- |
| `Check` | `import { Check } from '@win-design-next/icons-vue'` | 勾选 |
| `CircleCheck` | `import { CircleCheck } from '@win-design-next/icons-vue'` | 圆形勾选 |
| `CircleSuccessFilled` | `import { CircleSuccessFilled } from '@win-design-next/icons-vue'` | 成功（填充） |
| `Plus` | `import { Plus } from '@win-design-next/icons-vue'` | 加号 |
| `CirclePlus` | `import { CirclePlus } from '@win-design-next/icons-vue'` | 圆形加号 |
| `CirclePlusFilled` | `import { CirclePlusFilled } from '@win-design-next/icons-vue'` | 圆形加号（填充） |
| `Minus` | `import { Minus } from '@win-design-next/icons-vue'` | 减号 |
| `CircleMinus` | `import { CircleMinus } from '@win-design-next/icons-vue'` | 圆形减号 |
| `CircleMinusFilled` | `import { CircleMinusFilled } from '@win-design-next/icons-vue'` | 圆形减号（填充） |
| `Close` | `import { Close } from '@win-design-next/icons-vue'` | 关闭 |
| `CircleClose` | `import { CircleClose } from '@win-design-next/icons-vue'` | 圆形关闭 |
| `CircleCloseFilled` | `import { CircleCloseFilled } from '@win-design-next/icons-vue'` | 圆形关闭（填充） |
| `Qmark` | `import { Qmark } from '@win-design-next/icons-vue'` | 问号 |
| `CircleQmark` | `import { CircleQmark } from '@win-design-next/icons-vue'` | 圆形问号 |
| `CircleQmarkFilled` | `import { CircleQmarkFilled } from '@win-design-next/icons-vue'` | 圆形问号（填充） |
| `Info` | `import { Info } from '@win-design-next/icons-vue'` | 信息 |
| `CircleInfo` | `import { CircleInfo } from '@win-design-next/icons-vue'` | 圆形信息 |
| `CircleInfoFilled` | `import { CircleInfoFilled } from '@win-design-next/icons-vue'` | 圆形信息（填充） |
| `Warning` | `import { Warning } from '@win-design-next/icons-vue'` | 警告 |
| `CircleWarning` | `import { CircleWarning } from '@win-design-next/icons-vue'` | 圆形警告 |
| `CircleErrorFilled` | `import { CircleErrorFilled } from '@win-design-next/icons-vue'` | 错误（填充） |
| `CircleWarningFilled` | `import { CircleWarningFilled } from '@win-design-next/icons-vue'` | 警告（填充） |
| `WarningTriangle` | `import { WarningTriangle } from '@win-design-next/icons-vue'` | 三角警告 |

### 文档类

| 图标名称 | 导入方式 | 用途说明 |
| --- | --- | --- |
| `Unfold` | `import { Unfold } from '@win-design-next/icons-vue'` | 展开 |
| `Fold` | `import { Fold } from '@win-design-next/icons-vue'` | 折叠 |
| `List` | `import { List } from '@win-design-next/icons-vue'` | 列表 |
| `ListSolid` | `import { ListSolid } from '@win-design-next/icons-vue'` | 列表（实心） |
| `ListTimeline` | `import { ListTimeline } from '@win-design-next/icons-vue'` | 时间线列表 |
| `ListTree` | `import { ListTree } from '@win-design-next/icons-vue'` | 树形列表 |
| `File` | `import { File } from '@win-design-next/icons-vue'` | 文件 |
| `Excel` | `import { Excel } from '@win-design-next/icons-vue'` | Excel 文件 |
| `Folder` | `import { Folder } from '@win-design-next/icons-vue'` | 文件夹 |
| `FolderO` | `import { FolderO } from '@win-design-next/icons-vue'` | 文件夹（空心） |
| `Pdf` | `import { Pdf } from '@win-design-next/icons-vue'` | PDF 文件 |
| `Picture` | `import { Picture } from '@win-design-next/icons-vue'` | 图片 |
| `Ppt` | `import { Ppt } from '@win-design-next/icons-vue'` | PPT 文件 |
| `Word` | `import { Word } from '@win-design-next/icons-vue'` | Word 文件 |
| `ShareFold` | `import { ShareFold } from '@win-design-next/icons-vue'` | 共享文件夹 |
| `Text` | `import { Text } from '@win-design-next/icons-vue'` | 文本 |
| `Template` | `import { Template } from '@win-design-next/icons-vue'` | 模板 |
| `Qrcode` | `import { Qrcode } from '@win-design-next/icons-vue'` | 二维码 |

### 图表类

| 图标名称 | 导入方式 | 用途说明 |
| --- | --- | --- |
| `BarChart` | `import { BarChart } from '@win-design-next/icons-vue'` | 柱状图 |
| `LineChart` | `import { LineChart } from '@win-design-next/icons-vue'` | 折线图 |
| `PieChart` | `import { PieChart } from '@win-design-next/icons-vue'` | 饼图 |

### 媒体类

| 图标名称 | 导入方式 | 用途说明 |
| --- | --- | --- |
| `Bell` | `import { Bell } from '@win-design-next/icons-vue'` | 铃铛/通知 |
| `Computer` | `import { Computer } from '@win-design-next/icons-vue'` | 电脑 |
| `Mobile` | `import { Mobile } from '@win-design-next/icons-vue'` | 手机 |
| `PauseCircle` | `import { PauseCircle } from '@win-design-next/icons-vue'` | 暂停（圆圈） |
| `Play` | `import { Play } from '@win-design-next/icons-vue'` | 播放 |
| `Voice` | `import { Voice } from '@win-design-next/icons-vue'` | 声音 |
| `VoiceOff` | `import { VoiceOff } from '@win-design-next/icons-vue'` | 静音 |
| `Video` | `import { Video } from '@win-design-next/icons-vue'` | 视频 |
| `TurnOff` | `import { TurnOff } from '@win-design-next/icons-vue'` | 关闭 |
| `Volume` | `import { Volume } from '@win-design-next/icons-vue'` | 音量 |
| `Stop` | `import { Stop } from '@win-design-next/icons-vue'` | 停止 |
| `NotificationClose` | `import { NotificationClose } from '@win-design-next/icons-vue'` | 关闭通知 |
| `Telephone` | `import { Telephone } from '@win-design-next/icons-vue'` | 电话 |

### 系统类

| 图标名称 | 导入方式 | 用途说明 |
| --- | --- | --- |
| `Database` | `import { Database } from '@win-design-next/icons-vue'` | 数据库 |
| `DatabaseException` | `import { DatabaseException } from '@win-design-next/icons-vue'` | 数据库异常 |

### 其他类

| 图标名称 | 导入方式 | 用途说明 |
| --- | --- | --- |
| `Atlas` | `import { Atlas } from '@win-design-next/icons-vue'` | 图集 |
| `Attach` | `import { Attach } from '@win-design-next/icons-vue'` | 附件 |
| `Bad` | `import { Bad } from '@win-design-next/icons-vue'` | 差评 |
| `Barcode` | `import { Barcode } from '@win-design-next/icons-vue'` | 条形码 |
| `Batch` | `import { Batch } from '@win-design-next/icons-vue'` | 批量 |
| `BatchPrintSettings` | `import { BatchPrintSettings } from '@win-design-next/icons-vue'` | 批量打印设置 |
| `Branch` | `import { Branch } from '@win-design-next/icons-vue'` | 分支 |
| `ClickOn` | `import { ClickOn } from '@win-design-next/icons-vue'` | 点击 |
| `CloseLoop` | `import { CloseLoop } from '@win-design-next/icons-vue'` | 闭环 |
| `Cloud` | `import { Cloud } from '@win-design-next/icons-vue'` | 云 |
| `CloudDownload` | `import { CloudDownload } from '@win-design-next/icons-vue'` | 云下载 |
| `Control` | `import { Control } from '@win-design-next/icons-vue'` | 控制 |
| `Element` | `import { Element } from '@win-design-next/icons-vue'` | 元素 |
| `EqualRatioSquare` | `import { EqualRatioSquare } from '@win-design-next/icons-vue'` | 等比 |
| `Export` | `import { Export } from '@win-design-next/icons-vue'` | 导出 |
| `Female` | `import { Female } from '@win-design-next/icons-vue'` | 女性 |
| `Fixed` | `import { Fixed } from '@win-design-next/icons-vue'` | 固定 |
| `Flag` | `import { Flag } from '@win-design-next/icons-vue'` | 标记 |
| `Flow` | `import { Flow } from '@win-design-next/icons-vue'` | 流程 |
| `ForbidLeft` | `import { ForbidLeft } from '@win-design-next/icons-vue'` | 禁止左 |
| `ForbidRight` | `import { ForbidRight } from '@win-design-next/icons-vue'` | 禁止右 |
| `Good` | `import { Good } from '@win-design-next/icons-vue'` | 好评 |
| `Guide` | `import { Guide } from '@win-design-next/icons-vue'` | 引导 |
| `HistoryLeft` | `import { HistoryLeft } from '@win-design-next/icons-vue'` | 历史左 |
| `HistoryRight` | `import { HistoryRight } from '@win-design-next/icons-vue'` | 历史右 |
| `Hospital` | `import { Hospital } from '@win-design-next/icons-vue'` | 医院 |
| `Hourglass` | `import { Hourglass } from '@win-design-next/icons-vue'` | 沙漏 |
| `Key` | `import { Key } from '@win-design-next/icons-vue'` | 密钥 |
| `Layout` | `import { Layout } from '@win-design-next/icons-vue'` | 布局 |
| `Like` | `import { Like } from '@win-design-next/icons-vue'` | 点赞 |
| `Link` | `import { Link } from '@win-design-next/icons-vue'` | 链接 |
| `Location` | `import { Location } from '@win-design-next/icons-vue'` | 位置 |
| `Lock` | `import { Lock } from '@win-design-next/icons-vue'` | 锁定 |
| `Male` | `import { Male } from '@win-design-next/icons-vue'` | 男性 |
| `Man` | `import { Man } from '@win-design-next/icons-vue'` | 男 |
| `MaximizeSquare` | `import { MaximizeSquare } from '@win-design-next/icons-vue'` | 最大化 |
| `Node` | `import { Node } from '@win-design-next/icons-vue'` | 节点 |
| `Portfolio` | `import { Portfolio } from '@win-design-next/icons-vue'` | 作品集 |
| `Preview` | `import { Preview } from '@win-design-next/icons-vue'` | 预览 |
| `Print` | `import { Print } from '@win-design-next/icons-vue'` | 打印 |
| `Property` | `import { Property } from '@win-design-next/icons-vue'` | 属性 |
| `Quit` | `import { Quit } from '@win-design-next/icons-vue'` | 退出 |
| `Rank` | `import { Rank } from '@win-design-next/icons-vue'` | 排名 |
| `Recover` | `import { Recover } from '@win-design-next/icons-vue'` | 恢复 |
| `Remarks` | `import { Remarks } from '@win-design-next/icons-vue'` | 备注 |
| `RestoreSquare` | `import { RestoreSquare } from '@win-design-next/icons-vue'` | 还原 |
| `Save` | `import { Save } from '@win-design-next/icons-vue'` | 保存 |
| `Scan` | `import { Scan } from '@win-design-next/icons-vue'` | 扫描 |
| `Send` | `import { Send } from '@win-design-next/icons-vue'` | 发送 |
| `SendFilled` | `import { SendFilled } from '@win-design-next/icons-vue'` | 发送（填充） |
| `Server` | `import { Server } from '@win-design-next/icons-vue'` | 服务器 |
| `Share` | `import { Share } from '@win-design-next/icons-vue'` | 分享 |
| `Signature` | `import { Signature } from '@win-design-next/icons-vue'` | 签名 |
| `Stamp` | `import { Stamp } from '@win-design-next/icons-vue'` | 印章 |
| `Talk` | `import { Talk } from '@win-design-next/icons-vue'` | 对话 |
| `Theme` | `import { Theme } from '@win-design-next/icons-vue'` | 主题 |
| `Tool` | `import { Tool } from '@win-design-next/icons-vue'` | 工具 |
| `Undo` | `import { Undo } from '@win-design-next/icons-vue'` | 撤销 |
| `Unknown` | `import { Unknown } from '@win-design-next/icons-vue'` | 未知 |
| `Unlink` | `import { Unlink } from '@win-design-next/icons-vue'` | 取消链接 |
| `Unlock` | `import { Unlock } from '@win-design-next/icons-vue'` | 解锁 |
| `Upload` | `import { Upload } from '@win-design-next/icons-vue'` | 上传 |
| `UserGroup` | `import { UserGroup } from '@win-design-next/icons-vue'` | 用户组 |
| `Verify` | `import { Verify } from '@win-design-next/icons-vue'` | 验证 |
| `ViewGridCard` | `import { ViewGridCard } from '@win-design-next/icons-vue'` | 卡片视图 |
| `ViewGridDetail` | `import { ViewGridDetail } from '@win-design-next/icons-vue'` | 详情视图 |
| `ViewGridList` | `import { ViewGridList } from '@win-design-next/icons-vue'` | 列表视图 |
| `ViewOff` | `import { ViewOff } from '@win-design-next/icons-vue'` | 隐藏 |
| `ViewSolid` | `import { ViewSolid } from '@win-design-next/icons-vue'` | 查看（实心） |
| `Woman` | `import { Woman } from '@win-design-next/icons-vue'` | 女 |
| `ZoomIn` | `import { ZoomIn } from '@win-design-next/icons-vue'` | 放大 |
| `ZoomOut` | `import { ZoomOut } from '@win-design-next/icons-vue'` | 缩小 |

---

## 常见使用场景

### 表格操作按钮

```vue
<template>
  <w-table :data="tableData">
    <w-table-column label="操作" width="200">
      <template #default="{ row }">
        <w-button type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</w-button>
        <w-button type="danger" link :icon="Delete" @click="handleDelete(row)">删除</w-button>
      </template>
    </w-table-column>
  </w-table>
</template>

<script lang="ts" setup>
import { Edit, Delete } from '@win-design-next/icons-vue'
</script>
```

### 状态图标展示

```vue
<template>
  <div class="status-list">
    <span><CircleSuccessFilled style="color: #00ab44" /> 成功</span>
    <span><CircleWarningFilled style="color: #ff8c00" /> 警告</span>
    <span><CircleErrorFilled style="color: #ec0000" /> 错误</span>
    <span><CircleInfoFilled style="color: #2d5afa" /> 信息</span>
  </div>
</template>

<script lang="ts" setup>
import {
  CircleSuccessFilled,
  CircleWarningFilled,
  CircleErrorFilled,
  CircleInfoFilled
} from '@win-design-next/icons-vue'
</script>
```

### 文件类型图标

```vue
<template>
  <div class="file-list">
    <div v-for="file in files" :key="file.name">
      <component :is="getFileIcon(file.type)" />
      <span>{{ file.name }}</span>
    </div>
  </div>
</template>

<script lang="ts" setup>
import { Excel, Word, Pdf, Picture, File } from '@win-design-next/icons-vue'

const getFileIcon = (type: string) => {
  const iconMap: Record<string, any> = {
    xlsx: Excel,
    xls: Excel,
    docx: Word,
    doc: Word,
    pdf: Pdf,
    png: Picture,
    jpg: Picture,
    jpeg: Picture,
  }
  return iconMap[type] || File
}
</script>
```

---

## 相关链接

- 官方图标文档: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/icon.html
- 行业标识图标: 参考 `icons-business.md`
