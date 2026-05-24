# 表格（Table）复杂场景参考

## 适用场景边界

- 服务端排序/筛选/分页
- 可排序表格
- 可展开行
- 树形表格数据
- 固定列/表头
- 行选择、批量操作
- 自定义渲染、合并单元格
- 表格内编辑

## 推荐模式

### 1. 稳定的 `row-key`

**必须**为每行数据提供稳定且唯一的 `row-key`，这是表格功能正常工作的基础。

```vue
<w-table :data="tableData" row-key="id">
  <w-table-column prop="name" label="姓名"></w-table-column>
</w-table>
```

### 2. 受控状态统一管理

分页、排序状态通过事件统一管理：

```vue
<w-table :data="tableData" @sort-change="handleSortChange">
  <w-table-column prop="name" label="姓名" sortable="custom"></w-table-column>
</w-table>
```

## 必须避免的反模式

1. **不设置 `row-key`**：会导致行选择、展开等功能异常
2. **在大数据量场景不分页**：会导致页面卡顿
3. **混用受控和非受控状态**：导致状态不一致
4. **在 template 中使用复杂计算**：应使用 computed

## 常见实践

### 1. 服务端分页排序

```vue
<template>
  <div>
    <w-table
      :data="tableData"
      v-loading="loading"
      row-key="id"
      @sort-change="handleSortChange"
    >
      <w-table-column prop="id" label="ID" sortable="custom"></w-table-column>
      <w-table-column
        prop="name"
        label="姓名"
        sortable="custom"
      ></w-table-column>
      <w-table-column prop="status" label="状态">
        <template slot-scope="scope">
          <w-tag :type="scope.row.status === 1 ? 'success' : 'danger'">
            {{ scope.row.status === 1 ? '启用' : '禁用' }}
          </w-tag>
        </template>
      </w-table-column>
    </w-table>

    <w-pagination
      @size-change="handleSizeChange"
      @current-change="handleCurrentChange"
      :current-page="pagination.currentPage"
      :page-sizes="[10, 20, 50, 100]"
      :page-size="pagination.pageSize"
      layout="total, sizes, prev, pager, next, jumper"
      :total="pagination.total"
    ></w-pagination>
  </div>
</template>

<script>
export default {
  data() {
    return {
      tableData: [],
      loading: false,
      pagination: {
        currentPage: 1,
        pageSize: 10,
        total: 0,
      },
      sortInfo: {
        prop: 'id',
        order: 'ascending',
      },
    };
  },
  created() {
    this.fetchData();
  },
  methods: {
    async fetchData() {
      this.loading = true;
      try {
        const params = {
          page: this.pagination.currentPage,
          pageSize: this.pagination.pageSize,
          sortProp: this.sortInfo.prop,
          sortOrder: this.sortInfo.order,
        };

        const response = await this.$http.get('/api/list', { params });
        this.tableData = response.data.list;
        this.pagination.total = response.data.total;
      } catch (error) {
        this.$Message.error('获取数据失败');
      } finally {
        this.loading = false;
      }
    },
    handleSizeChange(val) {
      this.pagination.pageSize = val;
      this.fetchData();
    },
    handleCurrentChange(val) {
      this.pagination.currentPage = val;
      this.fetchData();
    },
    handleSortChange({ prop, order }) {
      this.sortInfo.prop = prop;
      this.sortInfo.order = order;
      this.fetchData();
    },
  },
};
</script>
```

### 2. 行选择与批量操作

```vue
<template>
  <div>
    <div style="margin-bottom: 16px;">
      <w-button
        type="danger"
        :disabled="selectedRows.length === 0"
        @click="batchDelete"
      >
        批量删除 ({{ selectedRows.length }})
      </w-button>
    </div>

    <w-table
      ref="tableRef"
      :data="tableData"
      row-key="id"
      @selection-change="handleSelectionChange"
    >
      <w-table-column type="selection" width="55"></w-table-column>
      <w-table-column prop="id" label="ID"></w-table-column>
      <w-table-column prop="name" label="姓名"></w-table-column>
    </w-table>
  </div>
</template>

<script>
export default {
  data() {
    return {
      tableData: [
        { id: 1, name: '张三' },
        { id: 2, name: '李四' },
      ],
      selectedRows: [],
    };
  },
  methods: {
    handleSelectionChange(selection) {
      this.selectedRows = selection;
    },
    batchDelete() {
      this.$Confirm('确定要删除选中的数据吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      })
        .then(() => {
          const ids = this.selectedRows.map((row) => row.id);
          console.log('删除', ids);
          this.$Message.success('删除成功');
          this.$refs.tableRef.clearSelection();
        })
        .catch(() => {});
    },
  },
};
</script>
```

### 3. 可展开行

```vue
<template>
  <w-table :data="tableData" row-key="id">
    <w-table-column type="expand">
      <template slot-scope="props">
        <w-form label-position="left" inline class="table-expand">
          <w-form-item label="商品名称">
            <span>{{ props.row.name }}</span>
          </w-form-item>
          <w-form-item label="商品 ID">
            <span>{{ props.row.id }}</span>
          </w-form-item>
          <w-form-item label="商品描述">
            <span>{{ props.row.description }}</span>
          </w-form-item>
        </w-form>
      </template>
    </w-table-column>
    <w-table-column prop="id" label="ID"></w-table-column>
    <w-table-column prop="name" label="商品名称"></w-table-column>
  </w-table>
</template>

<script>
export default {
  data() {
    return {
      tableData: [
        { id: 1, name: '商品A', description: '这是商品A的详细描述' },
        { id: 2, name: '商品B', description: '这是商品B的详细描述' },
      ],
    };
  },
};
</script>

<style>
.table-expand {
  padding: 20px;
}
.table-expand .el-form-item {
  margin-right: 0;
  margin-bottom: 0;
  width: 50%;
}
</style>
```

### 4. 树形表格数据

```vue
<template>
  <w-table
    :data="treeData"
    row-key="id"
    :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
  >
    <w-table-column prop="name" label="名称"></w-table-column>
    <w-table-column prop="type" label="类型"></w-table-column>
  </w-table>
</template>

<script>
export default {
  data() {
    return {
      treeData: [
        {
          id: 1,
          name: '部门 A',
          type: '部门',
          children: [
            { id: 11, name: '小组 A-1', type: '小组' },
            { id: 12, name: '小组 A-2', type: '小组' },
          ],
        },
        {
          id: 2,
          name: '部门 B',
          type: '部门',
          children: [{ id: 21, name: '小组 B-1', type: '小组' }],
        },
      ],
    };
  },
};
</script>
```

### 5. 固定列和表头

```vue
<template>
  <w-table :data="tableData" height="400" border style="width: 100%">
    <w-table-column prop="id" label="ID" fixed width="100"></w-table-column>
    <w-table-column prop="name" label="姓名" width="200"></w-table-column>
    <w-table-column prop="age" label="年龄" width="150"></w-table-column>
    <w-table-column prop="address" label="地址" width="300"></w-table-column>
    <w-table-column prop="email" label="邮箱" width="250"></w-table-column>
    <w-table-column prop="phone" label="电话" width="200"></w-table-column>
    <w-table-column label="操作" fixed="right" width="150">
      <template slot-scope="scope">
        <w-button size="mini" @click="handleEdit(scope.row)">编辑</w-button>
        <w-button size="mini" type="danger" @click="handleDelete(scope.row)"
          >删除</w-button
        >
      </template>
    </w-table-column>
  </w-table>
</template>
```

### 6. 合并单元格

```vue
<template>
  <w-table :data="tableData" :span-method="objectSpanMethod" border>
    <w-table-column prop="category" label="分类"></w-table-column>
    <w-table-column prop="name" label="名称"></w-table-column>
    <w-table-column prop="price" label="价格"></w-table-column>
  </w-table>
</template>

<script>
export default {
  data() {
    return {
      tableData: [
        { id: 1, category: '水果', name: '苹果', price: 5 },
        { id: 2, category: '水果', name: '香蕉', price: 3 },
        { id: 3, category: '蔬菜', name: '白菜', price: 2 },
        { id: 4, category: '蔬菜', name: '萝卜', price: 4 },
      ],
    };
  },
  methods: {
    objectSpanMethod({ row, column, rowIndex, columnIndex }) {
      if (columnIndex === 0) {
        // 第一列合并相同分类
        if (rowIndex === 0 || rowIndex === 2) {
          return {
            rowspan: 2,
            colspan: 1,
          };
        } else {
          return {
            rowspan: 0,
            colspan: 0,
          };
        }
      }
    },
  },
};
</script>
```

### 7. 自定义表头

```vue
<template>
  <w-table :data="tableData">
    <w-table-column prop="name" label="姓名"></w-table-column>
    <w-table-column label="操作">
      <template slot="header" slot-scope="scope">
        <w-input v-model="search" size="mini" placeholder="输入关键字搜索" />
      </template>
      <template slot-scope="scope">
        <w-button size="mini" @click="handleEdit(scope.row)">编辑</w-button>
      </template>
    </w-table-column>
  </w-table>
</template>

<script>
export default {
  data() {
    return {
      search: '',
      tableData: [{ name: '张三' }, { name: '李四' }],
    };
  },
};
</script>
```

## 常见问题与建议

### Q: 如何获取当前选中行？

```javascript
// 获取选中行数据
const selection = this.$refs.tableRef.selection;

// 或者通过 @selection-change 事件
handleSelectionChange(selection) {
  this.selectedRows = selection;
}
```

### Q: 如何清空选中状态？

```javascript
this.$refs.tableRef.clearSelection();
```

### Q: 如何默认选中某些行？

```javascript
// 在数据加载后调用
this.$nextTick(() => {
  this.tableData.forEach((row) => {
    if (row.selected) {
      this.$refs.tableRef.toggleRowSelection(row, true);
    }
  });
});
```

### Q: 如何实现单选？

使用 `highlight-current-row` 和 `@current-change` 事件：

```vue
<w-table
  :data="tableData"
  highlight-current-row
  @current-change="handleCurrentChange"
>
  <!-- columns -->
</w-table>

<script>
export default {
  methods: {
    handleCurrentChange(currentRow) {
      console.log('当前选中行', currentRow);
    },
  },
};
</script>
```

## 最小示例

```vue
<template>
  <w-table :data="tableData" border style="width: 100%">
    <w-table-column prop="id" label="ID" width="100"></w-table-column>
    <w-table-column prop="name" label="姓名" width="200"></w-table-column>
    <w-table-column prop="age" label="年龄" width="100"></w-table-column>
    <w-table-column prop="address" label="地址"></w-table-column>
  </w-table>
</template>

<script>
export default {
  data() {
    return {
      tableData: [
        { id: 1, name: '张三', age: 25, address: '北京市朝阳区' },
        { id: 2, name: '李四', age: 30, address: '上海市浦东新区' },
        { id: 3, name: '王五', age: 28, address: '广州市天河区' },
      ],
    };
  },
};
</script>
```

## 与主 Skill 的回跳说明

- 若问题只涉及"是否使用 Table"或"简单列表展示"，回到主 Skill 的组件选型规则
- 若涉及 Table 内嵌 Form 校验，查阅 `form-advanced.md`

## 参考文档

- Table 组件文档：http://wued.winning-health.com.cn:8088/win-design/views/table.html
