# Vue 组件模板库

> 基于 WinDesign 组件库规范
> 官方文档：http://wued.winning-health.com.cn:8088/win-design/

## 设计规范

### 主题色
```css
--primary-color: #2d5afa;      /* 主题蓝 */
--success-color: #00ab44;      /* 成功绿 */
--warning-color: #e6a23c;      /* 警告黄 */
--danger-color: #f56c6c;       /* 危险红 */
--info-color: #909399;         /* 信息灰 */
```

### 字体
```css
font-family: "PingFang SC", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif;
```

### 间距
```css
--spacing-xs: 4px;
--spacing-sm: 8px;
--spacing-md: 16px;
--spacing-lg: 24px;
--spacing-xl: 32px;
```

---

## 组件命名规范

| 组件 | 标签 | 说明 |
|------|------|------|
| 按钮 | `<w-button>` | 支持 type="primary/success/warning/danger/text" |
| 输入框 | `<w-input>` | 支持 clearable, prefix-icon, suffix-icon |
| 选择器 | `<w-select>` | 配合 `<Option>` 使用（注意：Option 不带 w- 前缀） |
| 日期选择 | `<w-date-picker>` | type="date/datetime/month/year" |
| 数字输入 | `<w-input-number>` | :min, :max, :step |
| 文本域 | `<w-textarea>` | :rows 行数 |
| 表单 | `<w-form>` | :model, :rules, label-width |
| 表单项 | `<w-form-item>` | label, prop（用于验证） |
| 表格 | `<w-table>` | :data, border, stripe |
| 表格列 | `<w-table-column>` | prop, label, width, fixed="right" |
| 分页 | `<w-pagination>` | :current-page, :page-size, :total |
| 对话框 | `<w-dialog>` | :visible.sync, title, width |
| 面板 | `<w-panel>` | title, :collapsible |
| 标签页 | `<w-tabs>` | v-model |
| 标签页面 | `<w-tab-pane>` | label, name |
| 行 | `<w-row>` | :gutter 间距 |
| 列 | `<w-col>` | :span 栅格数（24格） |
| 单选组 | `<w-radio-group>` | v-model |
| 单选 | `<w-radio>` | label |
| 多选组 | `<w-checkbox-group>` | v-model |
| 多选 | `<w-checkbox>` | label |
| 开关 | `<w-switch>` | v-model |
| 描述列表 | `<w-descriptions>` | :column, border |
| 描述项 | `<w-descriptions-item>` | label |
| 卡片 | `<w-card>` | shadow="hover/never" |
| 步骤 | `<w-steps>` | :active |
| 步骤项 | `<w-step>` | title, description |
| 徽章 | `<w-badge>` | :value, is-dot |
| 标签 | `<w-tag>` | type="success/info/warning/danger" |
| 进度条 | `<w-progress>` | :percentage |
| 菜单 | `<w-menu>` | :default-active |
| 菜单项 | `<w-menu-item>` | index |
| 子菜单 | `<w-submenu>` | index |
| 时间线 | `<w-timeline>` |  |
| 时间线项 | `<w-timeline-item>` | timestamp |
| 分割线 | `<w-divider>` |  |

---

## 基础模板

### 主组件模板 (App.vue)

```vue
<template>
  <div class="prototype-container">
    <div class="prototype-header">
      <h1>{{ title }}</h1>
    </div>
    <div class="prototype-content">
      <!-- 子组件区域 -->
    </div>
  </div>
</template>

<script>
export default {
  name: 'PrototypeApp',
  data() {
    return {
      title: '[页面标题]'
    }
  }
}
</script>

<style scoped>
.prototype-container {
  min-height: 100vh;
  background: #f5f7fa;
}
.prototype-header {
  background: #fff;
  padding: 16px 24px;
  border-bottom: 1px solid #dcdfe6;
}
.prototype-header h1 {
  font-size: 18px;
  font-weight: 500;
  color: #303133;
  margin: 0;
}
.prototype-content {
  padding: 24px;
}
</style>
```

### 查询页面模板

```vue
<template>
  <div class="prototype-container">
    <div class="prototype-header">
      <h1>{{ title }}</h1>
    </div>
    <div class="prototype-content">
      <!-- 查询表单 -->
      <w-panel title="查询条件" :collapsible="false">
        <w-form :model="queryForm" label-width="100px">
          <w-row :gutter="16">
            <w-col :span="6">
              <w-form-item label="查询条件1">
                <w-input v-model="queryForm.field1" placeholder="请输入" clearable />
              </w-form-item>
            </w-col>
            <w-col :span="6">
              <w-form-item label="查询条件2">
                <w-select v-model="queryForm.field2" placeholder="请选择" clearable>
                  <Option label="选项1" value="1" />
                  <Option label="选项2" value="2" />
                </w-select>
              </w-form-item>
            </w-col>
            <w-col :span="6">
              <w-form-item label="查询条件3">
                <w-date-picker
                  v-model="queryForm.field3"
                  type="date"
                  placeholder="请选择日期"
                  style="width: 100%"
                />
              </w-form-item>
            </w-col>
            <w-col :span="6">
              <w-form-item label=" ">
                <w-button type="primary" @click="handleQuery">查询</w-button>
                <w-button @click="handleReset">重置</w-button>
              </w-form-item>
            </w-col>
          </w-row>
        </w-form>
      </w-panel>

      <!-- 查询结果 -->
      <w-panel title="查询结果" class="mt-16">
        <template slot="extra">
          <w-button type="primary" size="small" icon="w-icon-add">新增</w-button>
          <w-button size="small" icon="w-icon-download">导出</w-button>
        </template>
        <w-table :data="tableData" border stripe>
          <w-table-column prop="field1" label="列1" width="120" />
          <w-table-column prop="field2" label="列2" width="150" />
          <w-table-column prop="field3" label="列3" />
          <w-table-column prop="field4" label="列4" width="120" />
          <w-table-column prop="field5" label="列5" width="180" />
          <w-table-column label="操作" width="150" fixed="right">
            <template slot-scope="scope">
              <w-button type="text" size="small">查看</w-button>
              <w-button type="text" size="small">编辑</w-button>
              <w-button type="text" size="small" class="danger-text">删除</w-button>
            </template>
          </w-table-column>
        </w-table>
        <div class="pagination-wrapper">
          <w-pagination
            :current-page="pagination.page"
            :page-size="pagination.size"
            :total="pagination.total"
            @current-change="handlePageChange"
          />
        </div>
      </w-panel>
    </div>
  </div>
</template>

<script>
export default {
  name: 'QueryPage',
  data() {
    return {
      title: '[页面标题]',
      queryForm: {
        field1: '',
        field2: '',
        field3: ''
      },
      tableData: [
        { field1: '示例数据1', field2: '示例数据2', field3: '示例数据3', field4: '示例数据4', field5: '示例数据5' },
        { field1: '示例数据1', field2: '示例数据2', field3: '示例数据3', field4: '示例数据4', field5: '示例数据5' },
        { field1: '示例数据1', field2: '示例数据2', field3: '示例数据3', field4: '示例数据4', field5: '示例数据5' }
      ],
      pagination: {
        page: 1,
        size: 20,
        total: 100
      }
    }
  },
  methods: {
    handleQuery() {
      console.log('查询', this.queryForm)
    },
    handleReset() {
      this.queryForm = {
        field1: '',
        field2: '',
        field3: ''
      }
    },
    handlePageChange(page) {
      this.pagination.page = page
    }
  }
}
</script>

<style scoped>
.mt-16 {
  margin-top: 16px;
}
.pagination-wrapper {
  margin-top: 16px;
  text-align: right;
}
.danger-text {
  color: #f56c6c;
}
.danger-text:hover {
  color: #f78989;
}
</style>
```

### 表单页面模板

```vue
<template>
  <div class="prototype-container">
    <div class="prototype-header">
      <h1>{{ title }}</h1>
      <div class="header-actions">
        <w-button @click="handleCancel">取消</w-button>
        <w-button type="primary" @click="handleSave">保存</w-button>
      </div>
    </div>
    <div class="prototype-content">
      <w-panel title="基本信息" :collapsible="false">
        <w-form :model="formData" :rules="rules" ref="formRef" label-width="120px">
          <w-row :gutter="16">
            <w-col :span="12">
              <w-form-item label="字段1" prop="field1">
                <w-input v-model="formData.field1" placeholder="请输入" clearable />
              </w-form-item>
            </w-col>
            <w-col :span="12">
              <w-form-item label="字段2" prop="field2">
                <w-select v-model="formData.field2" placeholder="请选择" clearable>
                  <Option label="选项1" value="1" />
                  <Option label="选项2" value="2" />
                </w-select>
              </w-form-item>
            </w-col>
          </w-row>
          <w-row :gutter="16">
            <w-col :span="12">
              <w-form-item label="字段3" prop="field3">
                <w-date-picker
                  v-model="formData.field3"
                  type="date"
                  placeholder="请选择日期"
                  style="width: 100%"
                />
              </w-form-item>
            </w-col>
            <w-col :span="12">
              <w-form-item label="字段4" prop="field4">
                <w-input-number v-model="formData.field4" :min="0" style="width: 100%" />
              </w-form-item>
            </w-col>
          </w-row>
          <w-form-item label="字段5" prop="field5">
            <w-radio-group v-model="formData.field5">
              <w-radio label="1">选项1</w-radio>
              <w-radio label="2">选项2</w-radio>
            </w-radio-group>
          </w-form-item>
          <w-form-item label="字段6" prop="field6">
            <w-checkbox-group v-model="formData.field6">
              <w-checkbox label="1">选项1</w-checkbox>
              <w-checkbox label="2">选项2</w-checkbox>
              <w-checkbox label="3">选项3</w-checkbox>
            </w-checkbox-group>
          </w-form-item>
          <w-form-item label="字段7" prop="field7">
            <w-textarea v-model="formData.field7" :rows="3" placeholder="请输入" />
          </w-form-item>
          <w-form-item label="字段8" prop="field8">
            <w-switch v-model="formData.field8" />
          </w-form-item>
        </w-form>
      </w-panel>
    </div>
  </div>
</template>

<script>
export default {
  name: 'FormPage',
  data() {
    return {
      title: '[页面标题]',
      formData: {
        field1: '',
        field2: '',
        field3: '',
        field4: 0,
        field5: '1',
        field6: [],
        field7: '',
        field8: false
      },
      rules: {
        field1: [{ required: true, message: '请输入', trigger: 'blur' }],
        field2: [{ required: true, message: '请选择', trigger: 'change' }]
      }
    }
  },
  methods: {
    handleSave() {
      this.$refs.formRef.validate(valid => {
        if (valid) {
          console.log('保存', this.formData)
        }
      })
    },
    handleCancel() {
      console.log('取消')
    }
  }
}
</script>

<style scoped>
.header-actions {
  position: absolute;
  right: 24px;
  top: 16px;
}
.prototype-header {
  position: relative;
}
</style>
```

### 详情页面模板

```vue
<template>
  <div class="prototype-container">
    <div class="prototype-header">
      <h1>{{ title }}</h1>
      <div class="header-actions">
        <w-button @click="handleEdit">编辑</w-button>
        <w-button @click="handleBack">返回</w-button>
      </div>
    </div>
    <div class="prototype-content">
      <w-descriptions :column="2" border>
        <w-descriptions-item label="字段1">{{ detailData.field1 }}</w-descriptions-item>
        <w-descriptions-item label="字段2">{{ detailData.field2 }}</w-descriptions-item>
        <w-descriptions-item label="字段3">{{ detailData.field3 }}</w-descriptions-item>
        <w-descriptions-item label="字段4">{{ detailData.field4 }}</w-descriptions-item>
        <w-descriptions-item label="字段5" :span="2">{{ detailData.field5 }}</w-descriptions-item>
      </w-descriptions>

      <w-panel title="详细信息" :collapsible="false" class="mt-16">
        <w-table :data="detailData.list" border stripe>
          <w-table-column prop="col1" label="列1" />
          <w-table-column prop="col2" label="列2" />
          <w-table-column prop="col3" label="列3" />
        </w-table>
      </w-panel>
    </div>
  </div>
</template>

<script>
export default {
  name: 'DetailPage',
  data() {
    return {
      title: '[页面标题]',
      detailData: {
        field1: '示例数据',
        field2: '示例数据',
        field3: '示例数据',
        field4: '示例数据',
        field5: '示例数据',
        list: [
          { col1: '数据1', col2: '数据2', col3: '数据3' }
        ]
      }
    }
  },
  methods: {
    handleEdit() {
      console.log('编辑')
    },
    handleBack() {
      console.log('返回')
    }
  }
}
</script>

<style scoped>
.header-actions {
  position: absolute;
  right: 24px;
  top: 16px;
}
.prototype-header {
  position: relative;
}
.mt-16 {
  margin-top: 16px;
}
</style>
```

---

## 常用组件片段

### 对话框

```vue
<w-dialog
  :visible.sync="dialogVisible"
  :title="dialogTitle"
  width="600px"
  @close="handleDialogClose"
>
  <w-form :model="dialogForm" label-width="100px">
    <w-form-item label="字段1">
      <w-input v-model="dialogForm.field1" placeholder="请输入" clearable />
    </w-form-item>
    <w-form-item label="字段2">
      <w-select v-model="dialogForm.field2" placeholder="请选择" clearable>
        <Option label="选项1" value="1" />
        <Option label="选项2" value="2" />
      </w-select>
    </w-form-item>
  </w-form>
  <div slot="footer">
    <w-button @click="dialogVisible = false">取消</w-button>
    <w-button type="primary" @click="handleDialogConfirm">确定</w-button>
  </div>
</w-dialog>
```

### 标签页

```vue
<w-tabs v-model="activeTab">
  <w-tab-pane label="标签1" name="tab1">内容1</w-tab-pane>
  <w-tab-pane label="标签2" name="tab2">内容2</w-tab-pane>
  <w-tab-pane label="标签3" name="tab3">内容3</w-tab-pane>
</w-tabs>
```

### 卡片列表

```vue
<w-row :gutter="16">
  <w-col :span="6" v-for="(item, index) in cardList" :key="index">
    <w-card shadow="hover" class="stat-card">
      <div class="card-title">{{ item.title }}</div>
      <div class="card-value">{{ item.value }}</div>
    </w-card>
  </w-col>
</w-row>

<style scoped>
.stat-card {
  text-align: center;
}
.card-title {
  color: #909399;
  font-size: 14px;
  margin-bottom: 8px;
}
.card-value {
  color: #303133;
  font-size: 24px;
  font-weight: bold;
}
</style>
```

### 步骤条

```vue
<w-steps :active="activeStep" align-center>
  <w-step title="步骤1" description="描述1" />
  <w-step title="步骤2" description="描述2" />
  <w-step title="步骤3" description="描述3" />
</w-steps>
```

### 标签

```vue
<w-tag>默认</w-tag>
<w-tag type="success">成功</w-tag>
<w-tag type="info">信息</w-tag>
<w-tag type="warning">警告</w-tag>
<w-tag type="danger">危险</w-tag>
```

### 开关

```vue
<w-switch v-model="value" />
<w-switch v-model="value" active-text="开启" inactive-text="关闭" />
```

### 徽章

```vue
<w-badge :value="12">
  <w-button>消息</w-button>
</w-badge>
<w-badge is-dot>
  <w-button>通知</w-button>
</w-badge>
```

### 进度条

```vue
<w-progress :percentage="50" />
<w-progress :percentage="100" status="success" />
<w-progress :percentage="70" status="warning" />
<w-progress :percentage="30" status="danger" />
```

### 时间线

```vue
<w-timeline>
  <w-timeline-item timestamp="2024-01-01">事件1</w-timeline-item>
  <w-timeline-item timestamp="2024-01-02">事件2</w-timeline-item>
  <w-timeline-item timestamp="2024-01-03" color="#2d5afa">事件3</w-timeline-item>
</w-timeline>
```

### 分割线

```vue
<w-divider />
<w-divider>分割线文字</w-divider>
```

---

## 按钮规范

### 按钮类型

```vue
<!-- 主要按钮 -->
<w-button type="primary">主要按钮</w-button>

<!-- 成功按钮 -->
<w-button type="success">成功按钮</w-button>

<!-- 警告按钮 -->
<w-button type="warning">警告按钮</w-button>

<!-- 危险按钮 -->
<w-button type="danger">危险按钮</w-button>

<!-- 文本按钮 -->
<w-button type="text">文本按钮</w-button>

<!-- 默认按钮 -->
<w-button>默认按钮</w-button>
```

### 按钮尺寸

```vue
<w-button size="large">大型按钮</w-button>
<w-button>默认按钮</w-button>
<w-button size="small">小型按钮</w-button>
<w-button size="mini">超小按钮</w-button>
```

### 带图标的按钮

```vue
<w-button icon="w-icon-search">搜索</w-button>
<w-button type="primary" icon="w-icon-add">新增</w-button>
<w-button type="primary" icon="w-icon-edit">编辑</w-button>
<w-button type="danger" icon="w-icon-delete">删除</w-button>
```

---

## 表格规范

### 基础表格

```vue
<w-table :data="tableData" border stripe>
  <w-table-column prop="name" label="姓名" />
  <w-table-column prop="age" label="年龄" />
  <w-table-column prop="address" label="地址" />
</w-table>
```

### 带状态的表格

```vue
<w-table :data="tableData" border>
  <w-table-column prop="name" label="姓名" />
  <w-table-column prop="status" label="状态">
    <template slot-scope="scope">
      <w-tag :type="scope.row.status === '启用' ? 'success' : 'info'">
        {{ scope.row.status }}
      </w-tag>
    </template>
  </w-table-column>
  <w-table-column label="操作" width="200">
    <template slot-scope="scope">
      <w-button type="text" size="small" @click="handleView(scope.row)">查看</w-button>
      <w-button type="text" size="small" @click="handleEdit(scope.row)">编辑</w-button>
      <w-button type="text" size="small" class="danger-text" @click="handleDelete(scope.row)">删除</w-button>
    </template>
  </w-table-column>
</w-table>
```

---

## 生成规范

### 1. 页面类型判断

根据功能需求判断页面类型，选择对应模板：
- **查询类功能** → 查询页面模板
- **新增/编辑类功能** → 表单页面模板
- **查看详情类功能** → 详情页面模板
- **混合类功能** → 组合使用多个模板

### 2. 组件命名

- 主组件：`App.vue`
- 功能子组件：[功能英文/拼音] + `.vue`
- 示例：`MemberQuery.vue`, `PatientList.vue`, `DoctorSchedule.vue`

### 3. 组件结构

```vue
<template>
  <!-- 1. 容器 -->
  <div class="prototype-container">
    <!-- 2. 头部 -->
    <div class="prototype-header">
      <h1>{{ title }}</h1>
    </div>
    <!-- 3. 内容区 -->
    <div class="prototype-content">
      <!-- 功能组件 -->
    </div>
  </div>
</template>

<script>
export default {
  name: 'ComponentName',
  data() {
    return {
      // 数据
    }
  },
  methods: {
    // 方法
  }
}
</script>

<style scoped>
/* 样式 */
</style>
```

### 4. 重要注意事项

1. **Option 组件不带 `w-` 前缀**：
   ```vue
   <!-- 正确 -->
   <w-select v-model="value">
     <Option label="选项1" value="1" />
   </w-select>

   <!-- 错误 -->
   <w-select v-model="value">
     <w-option label="选项1" value="1" />
   </w-select>
   ```

2. **日期选择器需要设置宽度**：
   ```vue
   <w-date-picker v-model="value" style="width: 100%" />
   ```

3. **数字输入框需要设置宽度**：
   ```vue
   <w-input-number v-model="value" style="width: 100%" />
   ```

4. **表单验证需要设置 prop**：
   ```vue
   <w-form :model="formData" :rules="rules" ref="formRef">
     <w-form-item label="字段" prop="fieldName">
       <w-input v-model="formData.fieldName" />
     </w-form-item>
   </w-form>
   ```

5. **表格操作列固定在右侧**：
   ```vue
   <w-table-column label="操作" width="150" fixed="right">
   ```

6. **按钮样式规范**：
   - 主要操作：`type="primary"`
   - 危险操作：`type="danger"` 或 `class="danger-text"`
   - 次要操作：默认
   - 文本操作：`type="text"`
