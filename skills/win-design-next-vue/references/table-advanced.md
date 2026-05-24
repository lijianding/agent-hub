# 高级表格（Table Advanced）复杂场景参考

## 设计规范

> **重要**: 实现表格时必须遵循 `table-design.md` 中的设计规范：

## 适用场景边界

- 大数据量表格（1000+ 行）
- 虚拟滚动表格
- 服务端分页/排序/筛选
- 可编辑单元格
- 树形数据表格
- 固定列/行
- 多选与批量操作
- 自定义列模板

## 推荐模式

### 1. 虚拟滚动表格（TableV2）

对于大数据量（1000+ 行），使用 `w-table-v2` 组件：

```vue
<template>
  <w-table-v2
    :columns="columns"
    :data="data"
    :width="700"
    :height="400"
    fixed
  />
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface TableRow {
  id: number;
  name: string;
  age: number;
  address: string;
}

const generateData = (count: number): TableRow[] => {
  return Array.from({ length: count }).map((_, i) => ({
    id: i,
    name: `Name ${i}`,
    age: Math.floor(Math.random() * 50) + 18,
    address: `Address ${i}`,
  }));
};

const columns = [
  {
    key: 'id',
    dataKey: 'id',
    title: 'ID',
    width: 100,
  },
  {
    key: 'name',
    dataKey: 'name',
    title: 'Name',
    width: 200,
  },
  {
    key: 'age',
    dataKey: 'age',
    title: 'Age',
    width: 100,
  },
  {
    key: 'address',
    dataKey: 'address',
    title: 'Address',
    width: 300,
  },
];

const data = ref<TableRow[]>(generateData(10000));
</script>
```

### 2. 服务端分页表格

```vue
<template>
  <w-table v-loading="loading" :data="tableData" style="width: 100%">
    <w-table-column prop="id" label="ID" width="80" />
    <w-table-column prop="name" label="姓名" width="120" />
    <w-table-column prop="email" label="邮箱" />
    <w-table-column prop="createTime" label="创建时间" width="180" />
    <w-table-column label="操作" width="150" fixed="right">
      <template #default="{ row }">
        <w-button size="small" @click="handleEdit(row)">编辑</w-button>
        <w-button size="small" type="danger" @click="handleDelete(row)"
          >删除</w-button
        >
      </template>
    </w-table-column>
  </w-table>

  <w-pagination
    v-model:current-page="pagination.page"
    v-model:page-size="pagination.size"
    :page-sizes="[10, 20, 50, 100]"
    :total="pagination.total"
    layout="total, sizes, prev, pager, next, jumper"
    @size-change="handleSizeChange"
    @current-change="handlePageChange"
  />
</template>

<script lang="ts" setup>
import { ref, reactive, onMounted } from 'vue';
import { WMessageBox } from 'win-design-next';

interface TableRow {
  id: number;
  name: string;
  email: string;
  createTime: string;
}

const loading = ref(false);
const tableData = ref<TableRow[]>([]);

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0,
});

// 模拟 API 请求
const fetchData = async () => {
  loading.value = true;
  try {
    // 实际项目中这里应该是 API 调用
    // const response = await api.getList({ page, size })
    await new Promise((resolve) => setTimeout(resolve, 500));

    // 模拟数据
    const total = 1000;
    const start = (pagination.page - 1) * pagination.size;
    tableData.value = Array.from({ length: pagination.size }).map((_, i) => ({
      id: start + i + 1,
      name: `用户 ${start + i + 1}`,
      email: `user${start + i + 1}@example.com`,
      createTime: new Date().toISOString(),
    }));
    pagination.total = total;
  } catch (error) {
    console.error('获取数据失败:', error);
  } finally {
    loading.value = false;
  }
};

const handleSizeChange = (size: number) => {
  pagination.size = size;
  pagination.page = 1;
  fetchData();
};

const handlePageChange = (page: number) => {
  pagination.page = page;
  fetchData();
};

const handleEdit = (row: TableRow) => {
  console.log('编辑:', row);
};

const handleDelete = (row: TableRow) => {
  WMessageBox.confirm('确定删除该记录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  })
    .then(() => {
      console.log('删除:', row);
      fetchData();
    })
    .catch(() => {});
};

onMounted(() => {
  fetchData();
});
</script>
```

### 3. 服务端排序

```vue
<template>
  <w-table
    :data="tableData"
    @sort-change="handleSortChange"
    style="width: 100%"
  >
    <w-table-column prop="id" label="ID" sortable="custom" width="80" />
    <w-table-column prop="name" label="姓名" sortable="custom" width="120" />
    <w-table-column prop="email" label="邮箱" />
    <w-table-column
      prop="createTime"
      label="创建时间"
      sortable="custom"
      width="180"
    />
  </w-table>
</template>

<script lang="ts" setup>
import { ref, reactive, onMounted } from 'vue';

interface TableRow {
  id: number;
  name: string;
  email: string;
  createTime: string;
}

const tableData = ref<TableRow[]>([]);

const sortConfig = reactive({
  prop: '',
  order: '',
});

const fetchData = async () => {
  const params = {
    page: 1,
    size: 10,
    sortProp: sortConfig.prop,
    sortOrder: sortConfig.order,
  };
  // 实际项目中这里应该是 API 调用
  console.log('请求参数:', params);
};

const handleSortChange = ({
  prop,
  order,
}: {
  prop: string;
  order: string | null;
}) => {
  sortConfig.prop = prop;
  sortConfig.order =
    order === 'ascending' ? 'asc' : order === 'descending' ? 'desc' : '';
  fetchData();
};

onMounted(() => {
  fetchData();
});
</script>
```

### 4. 可编辑单元格

```vue
<template>
  <w-table :data="tableData" style="width: 100%">
    <w-table-column prop="name" label="姓名" width="180">
      <template #default="{ row }">
        <w-input v-if="row.editing" v-model="row.name" size="small" />
        <span v-else>{{ row.name }}</span>
      </template>
    </w-table-column>
    <w-table-column prop="age" label="年龄" width="180">
      <template #default="{ row }">
        <w-input-number
          v-if="row.editing"
          v-model="row.age"
          size="small"
          :min="0"
          :max="120"
        />
        <span v-else>{{ row.age }}</span>
      </template>
    </w-table-column>
    <w-table-column prop="address" label="地址">
      <template #default="{ row }">
        <w-input
          v-if="row.editing"
          v-model="row.address"
          size="small"
          type="textarea"
          :rows="1"
        />
        <span v-else>{{ row.address }}</span>
      </template>
    </w-table-column>
    <w-table-column label="操作" width="180">
      <template #default="{ row }">
        <w-button v-if="!row.editing" size="small" @click="handleEdit(row)">
          编辑
        </w-button>
        <template v-else>
          <w-button size="small" type="primary" @click="handleSave(row)">
            保存
          </w-button>
          <w-button size="small" @click="handleCancel(row)"> 取消 </w-button>
        </template>
      </template>
    </w-table-column>
  </w-table>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface TableRow {
  id: number;
  name: string;
  age: number;
  address: string;
  editing: boolean;
  backup?: Partial<TableRow>;
}

const tableData = ref<TableRow[]>([
  { id: 1, name: '张三', age: 25, address: '北京市', editing: false },
  { id: 2, name: '李四', age: 30, address: '上海市', editing: false },
  { id: 3, name: '王五', age: 28, address: '广州市', editing: false },
]);

const handleEdit = (row: TableRow) => {
  row.backup = { name: row.name, age: row.age, address: row.address };
  row.editing = true;
};

const handleSave = (row: TableRow) => {
  // 保存逻辑
  console.log('保存:', row);
  row.editing = false;
  delete row.backup;
};

const handleCancel = (row: TableRow) => {
  if (row.backup) {
    row.name = row.backup.name!;
    row.age = row.backup.age!;
    row.address = row.backup.address!;
  }
  row.editing = false;
  delete row.backup;
};
</script>
```

### 5. 树形数据表格

```vue
<template>
  <w-table
    :data="tableData"
    row-key="id"
    :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
    style="width: 100%"
  >
    <w-table-column prop="name" label="名称" width="200" />
    <w-table-column prop="value" label="值" />
    <w-table-column label="操作" width="200">
      <template #default="{ row }">
        <w-button size="small" @click="handleAdd(row)">添加子项</w-button>
        <w-button size="small" type="danger" @click="handleDelete(row)"
          >删除</w-button
        >
      </template>
    </w-table-column>
  </w-table>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface TreeNode {
  id: number;
  name: string;
  value: string;
  children?: TreeNode[];
}

const tableData = ref<TreeNode[]>([
  {
    id: 1,
    name: '根节点 1',
    value: 'Root 1',
    children: [
      { id: 11, name: '子节点 1-1', value: 'Child 1-1' },
      { id: 12, name: '子节点 1-2', value: 'Child 1-2' },
    ],
  },
  {
    id: 2,
    name: '根节点 2',
    value: 'Root 2',
    children: [{ id: 21, name: '子节点 2-1', value: 'Child 2-1' }],
  },
]);

let idCounter = 100;

const handleAdd = (row: TreeNode) => {
  if (!row.children) {
    row.children = [];
  }
  row.children.push({
    id: ++idCounter,
    name: `新节点 ${idCounter}`,
    value: `Value ${idCounter}`,
  });
};

const handleDelete = (row: TreeNode) => {
  // 删除逻辑需要递归查找并删除
  console.log('删除:', row);
};
</script>
```

### 6. 多选与批量操作

```vue
<template>
  <w-table
    ref="tableRef"
    :data="tableData"
    @selection-change="handleSelectionChange"
    style="width: 100%"
  >
    <w-table-column type="selection" width="55" />
    <w-table-column prop="id" label="ID" width="80" />
    <w-table-column prop="name" label="姓名" width="120" />
    <w-table-column prop="email" label="邮箱" />
  </w-table>

  <div style="margin-top: 20px">
    <w-button
      type="danger"
      :disabled="selectedRows.length === 0"
      @click="handleBatchDelete"
    >
      批量删除 ({{ selectedRows.length }})
    </w-button>
    <w-button @click="toggleAllSelection">全选/取消</w-button>
  </div>
</template>

<script lang="ts" setup>
import { ref } from 'vue';
import { WMessageBox } from 'win-design-next';

interface TableRow {
  id: number;
  name: string;
  email: string;
}

const tableRef = ref();
const selectedRows = ref<TableRow[]>([]);

const tableData = ref<TableRow[]>([
  { id: 1, name: '张三', email: 'zhangsan@example.com' },
  { id: 2, name: '李四', email: 'lisi@example.com' },
  { id: 3, name: '王五', email: 'wangwu@example.com' },
  { id: 4, name: '赵六', email: 'zhaoliu@example.com' },
]);

const handleSelectionChange = (selection: TableRow[]) => {
  selectedRows.value = selection;
};

const handleBatchDelete = () => {
  WMessageBox.confirm(
    `确定删除选中的 ${selectedRows.value.length} 条记录吗？`,
    '批量删除',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    },
  )
    .then(() => {
      const ids = selectedRows.value.map((row) => row.id);
      console.log('批量删除:', ids);
      // 实际项目中这里应该是 API 调用
      tableRef.value.clearSelection();
    })
    .catch(() => {});
};

const toggleAllSelection = () => {
  tableRef.value?.toggleAllSelection();
};
</script>
```

### 7. 固定列和表头

```vue
<template>
  <w-table :data="tableData" style="width: 100%" height="400">
    <w-table-column fixed prop="date" label="日期" width="150" />
    <w-table-column prop="name" label="姓名" width="120" />
    <w-table-column prop="province" label="省份" width="120" />
    <w-table-column prop="city" label="市区" width="120" />
    <w-table-column prop="address" label="详细地址" width="300" />
    <w-table-column prop="zip" label="邮编" width="120" />
    <w-table-column fixed="right" label="操作" width="100">
      <template #default>
        <w-button type="primary" link>操作</w-button>
      </template>
    </w-table-column>
  </w-table>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface TableRow {
  date: string;
  name: string;
  province: string;
  city: string;
  address: string;
  zip: string;
}

const tableData = ref<TableRow[]>([
  {
    date: '2016-05-02',
    name: '王小虎',
    province: '上海',
    city: '普陀区',
    address: '上海市普陀区金沙江路 1518 弄',
    zip: '200333',
  },
  {
    date: '2016-05-04',
    name: '王小虎',
    province: '上海',
    city: '普陀区',
    address: '上海市普陀区金沙江路 1517 弄',
    zip: '200333',
  },
]);
</script>
```

### 8. 自定义列模板

```vue
<template>
  <w-table :data="tableData" style="width: 100%">
    <w-table-column prop="name" label="姓名" width="120" />
    <w-table-column prop="age" label="年龄" width="100" />
    <w-table-column label="头像" width="100">
      <template #default="{ row }">
        <w-avatar :src="row.avatar" />
      </template>
    </w-table-column>
    <w-table-column label="状态" width="100">
      <template #default="{ row }">
        <w-tag :type="row.status === 1 ? 'success' : 'danger'">
          {{ row.status === 1 ? '启用' : '禁用' }}
        </w-tag>
      </template>
    </w-table-column>
    <w-table-column label="进度" width="200">
      <template #default="{ row }">
        <w-progress
          :percentage="row.progress"
          :status="row.progress === 100 ? 'success' : undefined"
        />
      </template>
    </w-table-column>
    <w-table-column label="评分" width="200">
      <template #default="{ row }">
        <w-rate v-model="row.rating" disabled show-score text-color="#ff9900" />
      </template>
    </w-table-column>
  </w-table>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface TableRow {
  name: string;
  age: number;
  avatar: string;
  status: number;
  progress: number;
  rating: number;
}

const tableData = ref<TableRow[]>([
  {
    name: '张三',
    age: 25,
    avatar:
      'https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png',
    status: 1,
    progress: 80,
    rating: 4,
  },
  {
    name: '李四',
    age: 30,
    avatar:
      'https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png',
    status: 0,
    progress: 100,
    rating: 5,
  },
]);
</script>
```

## 常见问题与建议

### Q: 表格性能如何优化？

1. **使用虚拟滚动**：大数据量使用 `w-table-v2`
2. **避免复杂计算**：使用 `computed` 缓存计算结果
3. **合理使用 `key`**：为动态行设置稳定的 `key`
4. **按需加载**：使用分页或虚拟滚动
5. **减少响应式数据**：对于不变的数据使用 `markRaw`

### Q: 如何实现列的拖拽排序？

使用 `sortablejs` 库：

```vue
<template>
  <w-table ref="tableRef" :data="tableData" style="width: 100%">
    <w-table-column
      v-for="column in columns"
      :key="column.prop"
      :prop="column.prop"
      :label="column.label"
      :width="column.width"
    />
  </w-table>
</template>

<script lang="ts" setup>
import { ref, onMounted } from 'vue';
import Sortable from 'sortablejs';

interface Column {
  prop: string;
  label: string;
  width: number;
}

const tableRef = ref();
const columns = ref<Column[]>([
  { prop: 'name', label: '姓名', width: 120 },
  { prop: 'age', label: '年龄', width: 100 },
  { prop: 'address', label: '地址', width: 300 },
]);

onMounted(() => {
  const header = tableRef.value?.$el.querySelector(
    '.w3-table__header-wrapper thead tr',
  );
  Sortable.create(header, {
    animation: 150,
    onEnd: (evt) => {
      const { oldIndex, newIndex } = evt;
      const movedItem = columns.value.splice(oldIndex, 1)[0];
      columns.value.splice(newIndex, 0, movedItem);
    },
  });
});
</script>
```

### Q: 如何实现表格数据的合并单元格？

```vue
<template>
  <w-table
    :data="tableData"
    :span-method="arraySpanMethod"
    border
    style="width: 100%"
  >
    <w-table-column prop="id" label="ID" width="180" />
    <w-table-column prop="name" label="姓名" />
    <w-table-column prop="amount1" label="数值 1（元）" />
    <w-table-column prop="amount2" label="数值 2（元）" />
    <w-table-column prop="amount3" label="数值 3（元）" />
  </w-table>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface TableRow {
  id: string;
  name: string;
  amount1: string;
  amount2: string;
  amount3: string;
}

const tableData = ref<TableRow[]>([
  {
    id: '12987122',
    name: '王小虎',
    amount1: '234',
    amount2: '3.2',
    amount3: '10',
  },
  {
    id: '12987123',
    name: '王小虎',
    amount1: '165',
    amount2: '4.43',
    amount3: '12',
  },
  {
    id: '12987124',
    name: '王小虎',
    amount1: '324',
    amount2: '1.9',
    amount3: '9',
  },
  {
    id: '12987125',
    name: '王小虎',
    amount1: '621',
    amount2: '2.2',
    amount3: '17',
  },
  {
    id: '12987126',
    name: '王小虎',
    amount1: '539',
    amount2: '4.1',
    amount3: '15',
  },
]);

const arraySpanMethod = ({
  rowIndex,
  columnIndex,
}: {
  rowIndex: number;
  columnIndex: number;
}) => {
  if (rowIndex % 2 === 0) {
    if (columnIndex === 1) {
      return [1, 2];
    } else if (columnIndex === 2) {
      return [0, 0];
    }
  }
};
</script>
```

## 最小示例

```vue
<template>
  <w-table :data="data" style="width: 100%">
    <w-table-column prop="date" label="日期" width="180" />
    <w-table-column prop="name" label="姓名" width="180" />
    <w-table-column prop="address" label="地址" />
  </w-table>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

const data = ref([
  { date: '2024-01-01', name: '张三', address: '北京' },
  { date: '2024-01-02', name: '李四', address: '上海' },
]);
</script>
```

## 参考文档

- WinDesign Next Table 文档: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/table.html
- WinDesign Next TableV2 文档: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/table-v2.html
