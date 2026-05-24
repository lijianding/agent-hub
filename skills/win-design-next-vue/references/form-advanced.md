# 高级表单（Form Advanced）复杂场景参考

## 设计规范

> **重要**: 实现表单时必须遵循 `form-design.md` 中的设计规范：

## 适用场景边界

- 动态表单字段（动态添加/删除）
- 跨字段验证
- 条件显示/隐藏字段
- 复杂表单结构（多步骤、嵌套、折叠面板）
- 表单数据同步与持久化
- 自定义验证规则

## 推荐模式

### 1. 动态表单字段

使用数组管理动态字段，配合 `v-for` 渲染：

```vue
<template>
  <w-form :model="form" :rules="rules" ref="formRef">
    <w-form-item
      v-for="(item, index) in form.items"
      :key="index"
      :label="`项目 ${index + 1}`"
      :prop="`items.${index}.value`"
    >
      <w-input v-model="item.value" />
      <w-button
        v-if="form.items.length > 1"
        type="danger"
        @click="removeItem(index)"
        circle
        :icon="Delete"
      />
    </w-form-item>
    <w-form-item>
      <w-button type="primary" @click="addItem">添加项目</w-button>
      <w-button type="success" @click="submit">提交</w-button>
    </w-form-item>
  </w-form>
</template>

<script lang="ts" setup>
import { reactive } from 'vue';
import type { FormInstance, FormRules } from 'win-design-next';
import { Delete } from '@win-design-next/icons-vue';

interface FormItem {
  value: string;
}

interface FormData {
  items: FormItem[];
}

const formRef = ref<FormInstance>();
const form = reactive<FormData>({
  items: [{ value: '' }],
});

const rules = reactive<FormRules>({
  // 动态规则将在提交时生成
});

const addItem = () => {
  form.items.push({ value: '' });
};

const removeItem = (index: number) => {
  form.items.splice(index, 1);
};

const submit = async () => {
  if (!formRef.value) return;

  // 生成动态规则
  formRef.value.clearValidate();
  const dynamicRules: FormRules = {};
  form.items.forEach((_, index) => {
    dynamicRules[`items.${index}.value`] = [
      { required: true, message: '此项必填', trigger: 'blur' },
    ];
  });
  Object.assign(rules, dynamicRules);

  await formRef.value.validate((valid) => {
    if (valid) {
      console.log('提交:', form);
    }
  });
};
</script>
```

### 2. 跨字段验证

```vue
<template>
  <w-form :model="form" :rules="rules" ref="formRef">
    <w-form-item label="密码" prop="password">
      <w-input v-model="form.password" type="password" show-password />
    </w-form-item>
    <w-form-item label="确认密码" prop="confirmPassword">
      <w-input v-model="form.confirmPassword" type="password" show-password />
    </w-form-item>
    <w-form-item>
      <w-button type="primary" @click="submit">提交</w-button>
    </w-form-item>
  </w-form>
</template>

<script lang="ts" setup>
import { reactive, ref } from 'vue';
import type { FormInstance, FormRules } from 'win-design-next';

interface FormData {
  password: string;
  confirmPassword: string;
}

const formRef = ref<FormInstance>();
const form = reactive<FormData>({
  password: '',
  confirmPassword: '',
});

const validatePass = (rule: any, value: any, callback: any) => {
  if (value === '') {
    callback(new Error('请输入密码'));
  } else {
    if (form.confirmPassword !== '') {
      formRef.value?.validateField('confirmPassword');
    }
    callback();
  }
};

const validatePass2 = (rule: any, value: any, callback: any) => {
  if (value === '') {
    callback(new Error('请再次输入密码'));
  } else if (value !== form.password) {
    callback(new Error('两次输入密码不一致!'));
  } else {
    callback();
  }
};

const rules = reactive<FormRules>({
  password: [{ validator: validatePass, trigger: 'blur' }],
  confirmPassword: [{ validator: validatePass2, trigger: 'blur' }],
});

const submit = async () => {
  if (!formRef.value) return;
  await formRef.value.validate((valid) => {
    if (valid) {
      console.log('验证通过');
    }
  });
};
</script>
```

### 3. 条件显示字段

```vue
<template>
  <w-form :model="form">
    <w-form-item label="用户类型">
      <w-radio-group v-model="form.userType">
        <w-radio label="personal">个人</w-radio>
        <w-radio label="company">企业</w-radio>
      </w-radio-group>
    </w-form-item>

    <w-form-item v-if="form.userType === 'personal'" label="姓名">
      <w-input v-model="form.personalName" />
    </w-form-item>

    <w-form-item v-if="form.userType === 'company'" label="公司名称">
      <w-input v-model="form.companyName" />
    </w-form-item>

    <w-form-item v-if="form.userType === 'company'" label="统一社会信用代码">
      <w-input v-model="form.creditCode" />
    </w-form-item>
  </w-form>
</template>

<script lang="ts" setup>
import { reactive } from 'vue';

interface FormData {
  userType: 'personal' | 'company';
  personalName: string;
  companyName: string;
  creditCode: string;
}

const form = reactive<FormData>({
  userType: 'personal',
  personalName: '',
  companyName: '',
  creditCode: '',
});
</script>
```

### 4. 多步骤表单（步骤条）

```vue
<template>
  <w-steps :active="activeStep" finish-status="success" align-center>
    <w-step title="基本信息" />
    <w-step title="详细信息" />
    <w-step title="完成" />
  </w-steps>

  <w-form v-if="activeStep === 0" :model="form.step1">
    <w-form-item label="用户名">
      <w-input v-model="form.step1.username" />
    </w-form-item>
    <w-form-item label="邮箱">
      <w-input v-model="form.step1.email" />
    </w-form-item>
    <w-button type="primary" @click="nextStep">下一步</w-button>
  </w-form>

  <w-form v-if="activeStep === 1" :model="form.step2">
    <w-form-item label="手机号">
      <w-input v-model="form.step2.phone" />
    </w-form-item>
    <w-form-item label="地址">
      <w-input v-model="form.step2.address" />
    </w-form-item>
    <w-button @click="prevStep">上一步</w-button>
    <w-button type="primary" @click="nextStep">下一步</w-button>
  </w-form>

  <div v-if="activeStep === 2">
    <w-result icon="success" title="提交成功">
      <template #sub-title>
        <p>您的信息已成功提交</p>
        <w-button @click="reset">重新填写</w-button>
      </template>
    </w-result>
  </div>
</template>

<script lang="ts" setup>
import { reactive, ref } from 'vue';

const activeStep = ref(0);

interface FormData {
  step1: {
    username: string;
    email: string;
  };
  step2: {
    phone: string;
    address: string;
  };
}

const form = reactive<FormData>({
  step1: {
    username: '',
    email: '',
  },
  step2: {
    phone: '',
    address: '',
  },
});

const nextStep = () => {
  if (activeStep.value < 2) {
    activeStep.value++;
  }
};

const prevStep = () => {
  if (activeStep.value > 0) {
    activeStep.value--;
  }
};

const reset = () => {
  activeStep.value = 0;
  form.step1.username = '';
  form.step1.email = '';
  form.step2.phone = '';
  form.step2.address = '';
};
</script>
```

### 5. 表单数据持久化

```ts
// composables/useFormPersist.ts
import { watch, onMounted } from 'vue';

export function useFormPersist<T extends Record<string, any>>(
  form: T,
  storageKey: string,
  options?: {
    autosave?: boolean;
    onSave?: (data: T) => void;
    onLoad?: (data: T) => void;
  },
) {
  const { autosave = true, onSave, onLoad } = options || {};

  const load = () => {
    try {
      const saved = localStorage.getItem(storageKey);
      if (saved) {
        const data = JSON.parse(saved) as T;
        Object.assign(form, data);
        onLoad?.(data);
      }
    } catch (e) {
      console.error('Failed to load form data:', e);
    }
  };

  const save = () => {
    try {
      const data = JSON.stringify(form);
      localStorage.setItem(storageKey, data);
      onSave?.(form);
    } catch (e) {
      console.error('Failed to save form data:', e);
    }
  };

  const clear = () => {
    localStorage.removeItem(storageKey);
  };

  if (autosave) {
    watch(
      form,
      () => {
        save();
      },
      { deep: true },
    );
  }

  onMounted(() => {
    load();
  });

  return {
    load,
    save,
    clear,
  };
}
```

```vue
<template>
  <w-form :model="form">
    <w-form-item label="用户名">
      <w-input v-model="form.username" />
    </w-form-item>
    <w-form-item label="邮箱">
      <w-input v-model="form.email" />
    </w-form-item>
    <w-button type="primary" @click="submit">提交</w-button>
    <w-button @click="clearData">清除数据</w-button>
  </w-form>
</template>

<script lang="ts" setup>
import { reactive } from 'vue';
import { useFormPersist } from '@/composables/useFormPersist';

interface FormData {
  username: string;
  email: string;
}

const form = reactive<FormData>({
  username: '',
  email: '',
});

const { save, clear: clearData } = useFormPersist(form, 'user-form', {
  autosave: true,
  onSave: (data) => {
    console.log('Form data saved:', data);
  },
});

const submit = () => {
  save();
  console.log('提交:', form);
};
</script>
```

### 6. 嵌套表单与折叠面板

```vue
<template>
  <w-form :model="form">
    <w-collapse v-model="activeNames" accordion>
      <w-collapse-item title="基本信息" name="1">
        <w-form-item label="姓名">
          <w-input v-model="form.basic.name" />
        </w-form-item>
        <w-form-item label="年龄">
          <w-input-number v-model="form.basic.age" :min="0" :max="120" />
        </w-form-item>
      </w-collapse-item>

      <w-collapse-item title="联系方式" name="2">
        <w-form-item label="邮箱">
          <w-input v-model="form.contact.email" />
        </w-form-item>
        <w-form-item label="手机">
          <w-input v-model="form.contact.phone" />
        </w-form-item>
      </w-collapse-item>

      <w-collapse-item title="地址信息" name="3">
        <w-form-item label="省份">
          <w-input v-model="form.address.province" />
        </w-form-item>
        <w-form-item label="城市">
          <w-input v-model="form.address.city" />
        </w-form-item>
        <w-form-item label="详细地址">
          <w-input v-model="form.address.detail" type="textarea" />
        </w-form-item>
      </w-collapse-item>
    </w-collapse>

    <w-form-item>
      <w-button type="primary" @click="submit">提交</w-button>
    </w-form-item>
  </w-form>
</template>

<script lang="ts" setup>
import { reactive, ref } from 'vue';

interface FormData {
  basic: {
    name: string;
    age: number;
  };
  contact: {
    email: string;
    phone: string;
  };
  address: {
    province: string;
    city: string;
    detail: string;
  };
}

const activeNames = ref<string[]>(['1']);
const form = reactive<FormData>({
  basic: {
    name: '',
    age: 0,
  },
  contact: {
    email: '',
    phone: '',
  },
  address: {
    province: '',
    city: '',
    detail: '',
  },
});

const submit = () => {
  console.log('提交:', form);
};
</script>
```

### 7. 表单重置与清除验证

```vue
<template>
  <w-form :model="form" :rules="rules" ref="formRef" label-width="100px">
    <w-form-item label="用户名" prop="username">
      <w-input v-model="form.username" />
    </w-form-item>
    <w-form-item label="邮箱" prop="email">
      <w-input v-model="form.email" />
    </w-form-item>
    <w-form-item>
      <w-button type="primary" @click="submit">提交</w-button>
      <w-button @click="resetForm">重置表单</w-button>
      <w-button @click="clearValidate">清除验证</w-button>
    </w-form-item>
  </w-form>
</template>

<script lang="ts" setup>
import { reactive, ref } from 'vue';
import type { FormInstance, FormRules } from 'win-design-next';

interface FormData {
  username: string;
  email: string;
}

const formRef = ref<FormInstance>();
const form = reactive<FormData>({
  username: '',
  email: '',
});

const rules = reactive<FormRules>({
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' },
  ],
});

const submit = async () => {
  if (!formRef.value) return;
  await formRef.value.validate((valid) => {
    if (valid) {
      console.log('验证通过:', form);
    }
  });
};

const resetForm = () => {
  formRef.value?.resetFields();
};

const clearValidate = () => {
  formRef.value?.clearValidate();
};

// 部分重置
const resetPartial = () => {
  formRef.value?.resetFields(['username']);
};
</script>
```

## 常见问题与建议

### Q: 动态表单的验证如何处理？

1. 使用数组管理动态字段
2. 使用 `form-item` 的 `:prop` 属性指定验证路径
3. 在提交时动态生成验证规则

### Q: 表单数据持久化导致验证问题？

1. 在加载数据后清除验证状态
2. 使用 `resetFields()` 重置表单而不是手动赋值
3. 考虑在数据加载时显示加载状态

### Q: 如何实现表单字段的异步验证？

```ts
const validateUsername = async (rule: any, value: any, callback: any) => {
  if (!value) {
    callback(new Error('请输入用户名'));
    return;
  }

  try {
    const exists = await checkUsernameExists(value);
    if (exists) {
      callback(new Error('用户名已存在'));
    } else {
      callback();
    }
  } catch (error) {
    callback(new Error('验证失败，请重试'));
  }
};

const rules = reactive<FormRules>({
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { validator: validateUsername, trigger: 'blur' },
  ],
});
```

## 最小示例

```vue
<template>
  <w-form :model="form" :rules="rules" ref="formRef">
    <w-form-item label="用户名" prop="username">
      <w-input v-model="form.username" />
    </w-form-item>
    <w-form-item>
      <w-button type="primary" @click="submit">提交</w-button>
    </w-form-item>
  </w-form>
</template>

<script lang="ts" setup>
import { reactive, ref } from 'vue';
import type { FormInstance, FormRules } from 'win-design-next';

const formRef = ref<FormInstance>();
const form = reactive({ username: '' });
const rules = reactive<FormRules>({
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
});

const submit = async () => {
  await formRef.value?.validate();
  console.log(form);
};
</script>
```

## 参考文档

- WinDesign Next Form 文档: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/form.html
