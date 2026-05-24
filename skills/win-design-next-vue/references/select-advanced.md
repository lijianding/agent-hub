# 高级选择器（Select Advanced）复杂场景参考

## 适用场景边界

- 远程搜索选择器
- 异步加载选项
- 级联选择
- 树形选择
- 虚拟化选择器
- 可创建新选项
- 多选与标签模式
- 自定义选项模板

## 推荐模式

### 1. 远程搜索选择器

```vue
<template>
  <w-select
    v-model="selectedValue"
    filterable
    remote
    reserve-keyword
    placeholder="请输入关键词"
    :remote-method="remoteSearch"
    :loading="loading"
    style="width: 240px"
  >
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    />
  </w-select>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface Option {
  value: number;
  label: string;
}

const selectedValue = ref<number>();
const options = ref<Option[]>([]);
const loading = ref(false);

const remoteSearch = async (query: string) => {
  if (query) {
    loading.value = true;
    try {
      // 模拟 API 调用
      await new Promise((resolve) => setTimeout(resolve, 500));
      options.value = [
        { value: 1, label: `${query}-选项1` },
        { value: 2, label: `${query}-选项2` },
        { value: 3, label: `${query}-选项3` },
      ];
    } catch (error) {
      console.error('搜索失败:', error);
    } finally {
      loading.value = false;
    }
  } else {
    options.value = [];
  }
};
</script>
```

### 2. 级联选择器

```vue
<template>
  <w-cascader
    v-model="selectedValue"
    :options="options"
    :props="cascaderProps"
    placeholder="请选择"
    @change="handleChange"
    style="width: 240px"
  />
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface CascaderOption {
  value: string;
  label: string;
  children?: CascaderOption[];
  leaf?: boolean;
}

const selectedValue = ref<string[]>([]);
const options = ref<CascaderOption[]>([]);

const cascaderProps = {
  lazy: true,
  lazyLoad(node: any, resolve: (options: CascaderOption[]) => void) {
    const { level } = node;
    setTimeout(() => {
      const options: CascaderOption[] = [];
      for (let i = 1; i <= 5; i++) {
        options.push({
          value: `${level}-${i}`,
          label: `选项 ${level}-${i}`,
          leaf: level >= 2,
        });
      }
      resolve(options);
    }, 500);
  },
};

const handleChange = (value: string[]) => {
  console.log('选中的值:', value);
};
</script>
```

### 3. 树形选择器

```vue
<template>
  <w-tree-select
    v-model="selectedValue"
    :data="data"
    :props="treeProps"
    :render-after-expand="false"
    placeholder="请选择"
    style="width: 240px"
  />
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface TreeNode {
  id: number;
  label: string;
  children?: TreeNode[];
}

const selectedValue = ref<number>();
const treeProps = {
  value: 'id',
  label: 'label',
  children: 'children',
};

const data = ref<TreeNode[]>([
  {
    id: 1,
    label: '一级 1',
    children: [
      {
        id: 4,
        label: '二级 1-1',
        children: [
          { id: 9, label: '三级 1-1-1' },
          { id: 10, label: '三级 1-1-2' },
        ],
      },
    ],
  },
  {
    id: 2,
    label: '一级 2',
    children: [
      { id: 5, label: '二级 2-1' },
      { id: 6, label: '二级 2-2' },
    ],
  },
]);
</script>
```

### 4. 虚拟化选择器

```vue
<template>
  <w-select-v2
    v-model="selectedValue"
    :options="options"
    placeholder="请选择"
    style="width: 240px"
  />
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface Option {
  value: number;
  label: string;
}

const selectedValue = ref<number>();
const options = ref<Option[]>(
  Array.from({ length: 10000 }).map((_, i) => ({
    value: i,
    label: `选项 ${i}`,
  })),
);
</script>
```

### 5. 可创建新选项

```vue
<template>
  <w-select
    v-model="selectedValue"
    filterable
    allow-create
    default-first-option
    :reserve-keyword="false"
    placeholder="请选择或输入"
    style="width: 240px"
  >
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    />
  </w-select>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface Option {
  value: string;
  label: string;
}

const selectedValue = ref<string>();
const options = ref<Option[]>([
  { value: 'HTML', label: 'HTML' },
  { value: 'CSS', label: 'CSS' },
  { value: 'JavaScript', label: 'JavaScript' },
]);
</script>
```

### 6. 多选与标签模式

```vue
<template>
  <w-select
    v-model="selectedValues"
    multiple
    filterable
    allow-create
    default-first-option
    placeholder="请选择标签"
    style="width: 100%"
  >
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    />
  </w-select>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface Option {
  value: string;
  label: string;
}

const selectedValues = ref<string[]>(['HTML', 'CSS']);
const options = ref<Option[]>([
  { value: 'HTML', label: 'HTML' },
  { value: 'CSS', label: 'CSS' },
  { value: 'JavaScript', label: 'JavaScript' },
  { value: 'TypeScript', label: 'TypeScript' },
  { value: 'Vue', label: 'Vue' },
  { value: 'React', label: 'React' },
]);
</script>
```

### 7. 自定义选项模板

```vue
<template>
  <w-select
    v-model="selectedValue"
    placeholder="请选择用户"
    style="width: 240px"
  >
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    >
      <div style="display: flex; align-items: center">
        <w-avatar :size="32" :src="item.avatar" style="margin-right: 8px" />
        <div>
          <div style="font-weight: bold">{{ item.name }}</div>
          <div style="font-size: 12px; color: #909399">{{ item.email }}</div>
        </div>
      </div>
    </w-option>
  </w-select>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface UserOption {
  value: number;
  label: string;
  name: string;
  email: string;
  avatar: string;
}

const selectedValue = ref<number>();
const options = ref<UserOption[]>([
  {
    value: 1,
    label: '张三',
    name: '张三',
    email: 'zhangsan@example.com',
    avatar:
      'https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png',
  },
  {
    value: 2,
    label: '李四',
    name: '李四',
    email: 'lisi@example.com',
    avatar:
      'https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png',
  },
]);
</script>
```

### 8. 分组选择器

```vue
<template>
  <w-select v-model="selectedValue" placeholder="请选择" style="width: 240px">
    <w-option-group
      v-for="group in groups"
      :key="group.label"
      :label="group.label"
    >
      <w-option
        v-for="item in group.options"
        :key="item.value"
        :label="item.label"
        :value="item.value"
      />
    </w-option-group>
  </w-select>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface Option {
  value: string;
  label: string;
}

interface OptionGroup {
  label: string;
  options: Option[];
}

const selectedValue = ref<string>();
const groups = ref<OptionGroup[]>([
  {
    label: '热门城市',
    options: [
      { value: 'Shanghai', label: '上海' },
      { value: 'Beijing', label: '北京' },
    ],
  },
  {
    label: '城市名',
    options: [
      { value: 'Chengdu', label: '成都' },
      { value: 'Shenzhen', label: '深圳' },
      { value: 'Guangzhou', label: '广州' },
      { value: 'Dalian', label: '大连' },
    ],
  },
]);
</script>
```

### 9. 远程搜索防抖优化

```ts
// utils/debounce.ts
export function debounce<T extends (...args: any[]) => any>(
  func: T,
  wait: number,
): (...args: Parameters<T>) => void {
  let timeout: ReturnType<typeof setTimeout> | null = null;

  return function executedFunction(...args: Parameters<T>) {
    const later = () => {
      timeout = null;
      func(...args);
    };

    if (timeout) {
      clearTimeout(timeout);
    }
    timeout = setTimeout(later, wait);
  };
}
```

```vue
<template>
  <w-select
    v-model="selectedValue"
    filterable
    remote
    reserve-keyword
    placeholder="请输入关键词"
    :remote-method="debouncedRemoteSearch"
    :loading="loading"
    style="width: 240px"
  >
    <w-option
      v-for="item in options"
      :key="item.value"
      :label="item.label"
      :value="item.value"
    />
  </w-select>
</template>

<script lang="ts" setup>
import { ref } from 'vue';
import { debounce } from '@/utils/debounce';

interface Option {
  value: number;
  label: string;
}

const selectedValue = ref<number>();
const options = ref<Option[]>([]);
const loading = ref(false);

const remoteSearch = async (query: string) => {
  if (query) {
    loading.value = true;
    try {
      // 模拟 API 调用
      await new Promise((resolve) => setTimeout(resolve, 500));
      options.value = [
        { value: 1, label: `${query}-选项1` },
        { value: 2, label: `${query}-选项2` },
      ];
    } catch (error) {
      console.error('搜索失败:', error);
    } finally {
      loading.value = false;
    }
  } else {
    options.value = [];
  }
};

const debouncedRemoteSearch = debounce(remoteSearch, 300);
</script>
```

### 10. 异步加载的级联选择器（从服务端获取）

```vue
<template>
  <w-cascader
    v-model="selectedValue"
    :options="options"
    :props="cascaderProps"
    placeholder="请选择省/市/区"
    @change="handleChange"
    style="width: 300px"
  />
</template>

<script lang="ts" setup>
import { ref } from 'vue';

interface RegionOption {
  value: string;
  label: string;
  leaf?: boolean;
}

const selectedValue = ref<string[]>([]);
const options = ref<RegionOption[]>([]);

const cascaderProps = {
  lazy: true,
  lazyLoad: async (node: any, resolve: (options: RegionOption[]) => void) => {
    const { level, value, data } = node;
    const options: RegionOption[] = [];

    try {
      // 模拟 API 调用
      await new Promise((resolveTimeout) => setTimeout(resolveTimeout, 500));

      if (level === 0) {
        // 省份
        options.push(
          { value: 'beijing', label: '北京市' },
          { value: 'shanghai', label: '上海市' },
          { value: 'guangdong', label: '广东省' },
        );
      } else if (level === 1) {
        // 城市
        if (value === 'beijing') {
          options.push(
            { value: 'dongcheng', label: '东城区', leaf: true },
            { value: 'xicheng', label: '西城区', leaf: true },
          );
        } else if (value === 'shanghai') {
          options.push(
            { value: 'huangpu', label: '黄浦区', leaf: true },
            { value: 'xuhui', label: '徐汇区', leaf: true },
          );
        } else if (value === 'guangdong') {
          options.push(
            { value: 'guangzhou', label: '广州市', leaf: false },
            { value: 'shenzhen', label: '深圳市', leaf: false },
          );
        }
      } else if (level === 2) {
        // 区县
        if (value === 'guangzhou') {
          options.push(
            { value: 'tianhe', label: '天河区', leaf: true },
            { value: 'yuexiu', label: '越秀区', leaf: true },
          );
        } else if (value === 'shenzhen') {
          options.push(
            { value: 'futian', label: '福田区', leaf: true },
            { value: 'nanshan', label: '南山区', leaf: true },
          );
        }
      }
    } catch (error) {
      console.error('加载数据失败:', error);
    }

    resolve(options);
  },
};

const handleChange = (value: string[]) => {
  console.log('选中的区域:', value);
};
</script>
```

## 常见问题与建议

### Q: 远程搜索时如何处理防抖？

使用防抖函数避免频繁请求：

```ts
const debouncedRemoteSearch = debounce(remoteSearch, 300);
```

### Q: 如何在选择器中使用自定义模板？

使用 `w-option` 的默认插槽：

```vue
<w-option :value="item.value" :label="item.label">
  <div>自定义内容</div>
</w-option>
```

### Q: 级联选择器如何处理动态加载？

设置 `lazy: true` 并实现 `lazyLoad` 方法：

```ts
const cascaderProps = {
  lazy: true,
  lazyLoad: async (node, resolve) => {
    // 加载数据后调用 resolve
    resolve(options);
  },
};
```

### Q: 如何处理选择器的禁用状态？

```vue
<w-select v-model="value" :disabled="disabled">
  <!-- options -->
</w-select>
```

或者在选项级别禁用：

```vue
<w-option
  v-for="item in options"
  :key="item.value"
  :label="item.label"
  :value="item.value"
  :disabled="item.disabled"
/>
```

## 最小示例

```vue
<template>
  <w-select v-model="value" placeholder="请选择" style="width: 240px">
    <w-option label="选项1" value="1" />
    <w-option label="选项2" value="2" />
  </w-select>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

const value = ref('');
</script>
```

## 参考文档

- WinDesign Next Select 文档: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/select.html
- WinDesign Next SelectV2 文档: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/select-v2.html
- WinDesign Next Cascader 文档: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/cascader.html
- WinDesign Next TreeSelect 文档: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/tree-select.html
