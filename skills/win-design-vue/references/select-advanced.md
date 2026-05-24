# 选择器（Select）复杂场景参考

## 适用场景边界

- 远程搜索
- 大数据量选项
- 分组选项
- 自定义模板
- 多选
- 虚拟滚动（大数据量）

## 推荐模式

### 1. 基础用法

```vue
<template>
  <w-select v-model="value" placeholder="请选择">
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    ></w-option>
  </w-select>
</template>

<script>
export default {
  data() {
    return {
      value: '',
      options: [
        { value: 'option1', label: '选项1' },
        { value: 'option2', label: '选项2' },
      ],
    };
  },
};
</script>
```

### 2. 使用 value-key 处理对象值

当选项值是对象时，使用 `value-key` 指定唯一标识：

```vue
<w-select v-model="value" value-key="id" placeholder="请选择">
  <w-option
    v-for="item in options"
    :key="item.id"
    :label="item.name"
    :value="item"
  ></w-option>
</w-select>
```

## 必须避免的反模式

1. **大数据量不使用远程搜索**：会导致页面卡顿
2. **远程搜索时未禁用本地过滤**：会导致搜索结果异常
3. **多选时 value-key 不一致**：会导致选中状态异常
4. **在 option 中使用复杂对象**：应使用 value-key

## 常见实践

### 1. 远程搜索

```vue
<template>
  <w-select
    v-model="value"
    filterable
    remote
    reserve-keyword
    placeholder="请输入关键词"
    :remote-method="remoteMethod"
    :loading="loading"
  >
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    ></w-option>
  </w-select>
</template>

<script>
export default {
  data() {
    return {
      value: '',
      options: [],
      loading: false,
    };
  },
  methods: {
    async remoteMethod(query) {
      if (query) {
        this.loading = true;
        try {
          const response = await this.$http.get('/api/search', {
            params: { q: query },
          });
          this.options = response.data.map((item) => ({
            value: item.id,
            label: item.name,
          }));
        } catch (error) {
          this.$Message.error('搜索失败');
        } finally {
          this.loading = false;
        }
      } else {
        this.options = [];
      }
    },
  },
};
</script>
```

### 2. 分组选项

```vue
<template>
  <w-select v-model="value" placeholder="请选择">
    <w-option-group
      v-for="group in options"
      :key="group.label"
      :label="group.label"
    >
      <w-option
        v-for="item in group.options"
        :key="item.value"
        :label="item.label"
        :value="item.value"
      ></w-option>
    </w-option-group>
  </w-select>
</template>

<script>
export default {
  data() {
    return {
      value: '',
      options: [
        {
          label: '热门城市',
          options: [
            { value: 'beijing', label: '北京' },
            { value: 'shanghai', label: '上海' },
          ],
        },
        {
          label: '其他城市',
          options: [
            { value: 'guangzhou', label: '广州' },
            { value: 'shenzhen', label: '深圳' },
          ],
        },
      ],
    };
  },
};
</script>
```

### 3. 多选

```vue
<template>
  <w-select v-model="value" multiple placeholder="请选择">
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    ></w-option>
  </w-select>
</template>

<script>
export default {
  data() {
    return {
      value: [],
      options: [
        { value: 'option1', label: '选项1' },
        { value: 'option2', label: '选项2' },
        { value: 'option3', label: '选项3' },
      ],
    };
  },
};
</script>
```

### 4. 自定义模板

```vue
<template>
  <w-select v-model="value" placeholder="请选择">
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    >
      <span style="float: left">{{ item.label }}</span>
      <span style="float: right; color: #8492a6; font-size: 13px">{{
        item.desc
      }}</span>
    </w-option>
  </w-select>
</template>

<script>
export default {
  data() {
    return {
      value: '',
      options: [
        { value: 'option1', label: '选项1', desc: '描述1' },
        { value: 'option2', label: '选项2', desc: '描述2' },
      ],
    };
  },
};
</script>
```

### 5. 可搜索

```vue
<template>
  <w-select v-model="value" filterable placeholder="请选择">
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    ></w-option>
  </w-select>
</template>
```

### 6. 创建新条目

```vue
<template>
  <w-select
    v-model="value"
    multiple
    filterable
    allow-create
    default-first-option
    placeholder="请选择或输入"
  >
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    ></w-option>
  </w-select>
</template>

<script>
export default {
  data() {
    return {
      value: [],
      options: [
        { value: 'option1', label: '选项1' },
        { value: 'option2', label: '选项2' },
      ],
    };
  },
};
</script>
```

### 7. 全选功能

```vue
<template>
  <w-select
    v-model="selectedValues"
    multiple
    placeholder="请选择"
    @change="handleChange"
  >
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    ></w-option>
  </w-select>
  <w-checkbox v-model="checkAll" @change="handleCheckAllChange"
    >全选</w-checkbox
  >
</template>

<script>
export default {
  data() {
    return {
      selectedValues: [],
      checkAll: false,
      options: [
        { value: '1', label: '选项1' },
        { value: '2', label: '选项2' },
        { value: '3', label: '选项3' },
      ],
    };
  },
  computed: {
    allValues() {
      return this.options.map((item) => item.value);
    },
  },
  methods: {
    handleChange(val) {
      this.checkAll = val.length === this.options.length;
    },
    handleCheckAllChange(val) {
      this.selectedValues = val ? this.allValues : [];
    },
  },
};
</script>
```

## 常见问题与建议

### Q: 远程搜索时如何防抖？

```vue
<template>
  <w-select
    v-model="value"
    filterable
    remote
    :remote-method="debouncedRemoteMethod"
  >
    <!-- options -->
  </w-select>
</template>

<script>
import { debounce } from 'lodash';

export default {
  data() {
    return {
      value: '',
      options: [],
    };
  },
  created() {
    this.debouncedRemoteMethod = debounce(this.remoteMethod, 300);
  },
  methods: {
    async remoteMethod(query) {
      // 搜索逻辑
    },
  },
};
</script>
```

### Q: 如何清空选择？

```vue
<template>
  <w-select v-model="value" clearable placeholder="请选择">
    <!-- options -->
  </w-select>
</template>
```

### Q: 如何禁用某些选项？

```vue
<w-option
  v-for="item in options"
  :key="item.value"
  :label="item.label"
  :value="item.value"
  :disabled="item.disabled"
></w-option>
```

### Q: 多选时如何限制数量？

```vue
<template>
  <w-select
    v-model="value"
    multiple
    :multiple-limit="3"
    placeholder="最多选择3个"
  >
    <!-- options -->
  </w-select>
</template>
```

## 最小示例

```vue
<template>
  <w-select v-model="value" placeholder="请选择">
    <w-option label="选项1" value="1"></w-option>
    <w-option label="选项2" value="2"></w-option>
    <w-option label="选项3" value="3"></w-option>
  </w-select>
</template>

<script>
export default {
  data() {
    return {
      value: '',
    };
  },
};
</script>
```

## 与主 Skill 的回跳说明

- 若问题只涉及"是否使用 Select"或"基本下拉选择"，回到主 Skill 的组件选型规则
- 若涉及表单校验，查阅 `form-advanced.md`

## 参考文档

- Select 组件文档：http://wued.winning-health.com.cn:8088/win-design/views/select.html
