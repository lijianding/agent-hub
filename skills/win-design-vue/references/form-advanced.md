# 表单（Form）复杂场景参考

## 适用场景边界

- 动态表单（动态增删 `w-form-item`）
- 跨字段联动校验（字段 A 的值影响字段 B 的校验规则）
- 异步校验（如用户名唯一性检查）
- 复杂嵌套数据结构
- 表单值由外部状态驱动
- 分步表单 / 多表单联动

## 推荐模式

### 1. 表单作为数据源

Form 组件通过 `model` prop 绑定数据对象，使用 `v-model` 更新表单值。

```vue
<template>
  <w-form ref="formRef" :model="formData" :rules="rules">
    <w-form-item label="用户名" prop="username">
      <w-input v-model="formData.username"></w-input>
    </w-form-item>
  </w-form>
</template>

<script>
export default {
  data() {
    return {
      formData: {
        username: '',
      },
      rules: {
        username: [{ required: true, message: '用户名必填', trigger: 'blur' }],
      },
    };
  },
};
</script>
```

### 2. 嵌套字段校验

对于嵌套数据结构，`prop` 使用点号路径：

```vue
<w-form-item label="省份" prop="address.province">
  <w-input v-model="formData.address.province"></w-input>
</w-form-item>
```

## 必须避免的反模式

1. **不要在输入组件上同时使用 `v-model` 和 Form 的初始值**：会导致状态不一致
2. **不要动态修改 `rules` 对象的引用**：保持引用稳定
3. **不要在校验函数中执行副作用**：校验函数应该是纯函数
4. **不要忘记为动态表单项设置唯一的 `prop`**：否则校验会出错

## 常见实践

### 1. 动态表单字段

```vue
<template>
  <w-form :model="formData" :rules="rules" ref="formRef">
    <w-form-item
      v-for="(item, index) in formData.users"
      :key="index"
      :label="`用户 ${index + 1}`"
      :prop="'users.' + index + '.name'"
      :rules="[{ required: true, message: '用户名必填' }]"
    >
      <w-row :gutter="10">
        <w-col :span="18">
          <w-input v-model="item.name"></w-input>
        </w-col>
        <w-col :span="6">
          <w-button type="danger" @click="removeUser(index)">删除</w-button>
        </w-col>
      </w-row>
    </w-form-item>
    <w-form-item>
      <w-button type="primary" @click="addUser">添加用户</w-button>
    </w-form-item>
  </w-form>
</template>

<script>
export default {
  data() {
    return {
      formData: {
        users: [{ name: '' }],
      },
      rules: {},
    };
  },
  methods: {
    addUser() {
      this.formData.users.push({ name: '' });
    },
    removeUser(index) {
      this.formData.users.splice(index, 1);
    },
  },
};
</script>
```

### 2. 跨字段联动校验

```vue
<template>
  <w-form ref="formRef" :model="formData" :rules="rules">
    <w-form-item label="密码" prop="password">
      <w-input v-model="formData.password" type="password"></w-input>
    </w-form-item>
    <w-form-item label="确认密码" prop="confirmPassword">
      <w-input v-model="formData.confirmPassword" type="password"></w-input>
    </w-form-item>
  </w-form>
</template>

<script>
export default {
  data() {
    const validateConfirmPassword = (rule, value, callback) => {
      if (value !== this.formData.password) {
        callback(new Error('两次输入的密码不一致'));
      } else {
        callback();
      }
    };

    return {
      formData: {
        password: '',
        confirmPassword: '',
      },
      rules: {
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { min: 6, message: '密码长度不能少于 6 位', trigger: 'blur' },
        ],
        confirmPassword: [
          { required: true, message: '请确认密码', trigger: 'blur' },
          { validator: validateConfirmPassword, trigger: 'blur' },
        ],
      },
    };
  },
};
</script>
```

### 3. 异步校验

```vue
<script>
export default {
  data() {
    const checkUsernameUnique = (rule, value, callback) => {
      if (!value) {
        return callback();
      }

      // 模拟 API 请求
      fetch(`/api/check-username?name=${value}`)
        .then((response) => response.json())
        .then(({ available }) => {
          if (!available) {
            callback(new Error('用户名已存在'));
          } else {
            callback();
          }
        })
        .catch(() => {
          callback(new Error('校验失败，请重试'));
        });
    };

    return {
      rules: {
        username: [
          { required: true, message: '用户名必填', trigger: 'blur' },
          { validator: checkUsernameUnique, trigger: 'blur' },
        ],
      },
    };
  },
};
</script>
```

### 4. 表单实例方法

```vue
<script>
export default {
  methods: {
    // 校验整个表单
    async validateForm() {
      try {
        await this.$refs.formRef.validate();
        console.log('校验通过');
        return true;
      } catch (error) {
        console.log('校验失败', error);
        return false;
      }
    },

    // 校验指定字段
    async validateField(prop) {
      try {
        await this.$refs.formRef.validateField(prop);
        return true;
      } catch (error) {
        return false;
      }
    },

    // 重置表单
    resetForm() {
      this.$refs.formRef.resetFields();
    },

    // 清除校验状态
    clearValidate(props) {
      this.$refs.formRef.clearValidate(props);
    },
  },
};
</script>
```

### 5. 条件渲染表单项

```vue
<template>
  <w-form :model="formData" :rules="rules" ref="formRef">
    <w-form-item label="用户类型" prop="userType">
      <w-radio-group v-model="formData.userType">
        <w-radio label="personal">个人</w-radio>
        <w-radio label="enterprise">企业</w-radio>
      </w-radio-group>
    </w-form-item>

    <w-form-item
      v-if="formData.userType === 'enterprise'"
      label="公司名称"
      prop="companyName"
      :rules="[{ required: true, message: '公司名称必填' }]"
    >
      <w-input v-model="formData.companyName"></w-input>
    </w-form-item>
  </w-form>
</template>

<script>
export default {
  data() {
    return {
      formData: {
        userType: 'personal',
        companyName: '',
      },
    };
  },
};
</script>
```

### 6. 分步表单

```vue
<template>
  <div>
    <w-steps :active="currentStep" finish-status="success">
      <w-step title="基本信息"></w-step>
      <w-step title="详细信息"></w-step>
      <w-step title="完成"></w-step>
    </w-steps>

    <w-form ref="formRef" :model="formData" :rules="currentRules">
      <template v-if="currentStep === 0">
        <w-form-item label="姓名" prop="name">
          <w-input v-model="formData.name"></w-input>
        </w-form-item>
      </template>

      <template v-if="currentStep === 1">
        <w-form-item label="邮箱" prop="email">
          <w-input v-model="formData.email"></w-input>
        </w-form-item>
      </template>

      <w-form-item>
        <w-button v-if="currentStep > 0" @click="prevStep">上一步</w-button>
        <w-button v-if="currentStep < 2" type="primary" @click="nextStep"
          >下一步</w-button
        >
        <w-button v-if="currentStep === 2" type="primary" @click="submit"
          >提交</w-button
        >
      </w-form-item>
    </w-form>
  </div>
</template>

<script>
export default {
  data() {
    return {
      currentStep: 0,
      formData: {
        name: '',
        email: '',
      },
      stepRules: [
        { name: [{ required: true, message: '姓名必填' }] },
        {
          email: [
            { required: true, message: '邮箱必填' },
            { type: 'email', message: '请输入有效的邮箱' },
          ],
        },
        {},
      ],
    };
  },
  computed: {
    currentRules() {
      return this.stepRules[this.currentStep];
    },
  },
  methods: {
    async nextStep() {
      try {
        await this.$refs.formRef.validate();
        this.currentStep++;
      } catch (error) {
        console.log('校验失败');
      }
    },
    prevStep() {
      this.currentStep--;
    },
    submit() {
      console.log('提交', this.formData);
    },
  },
};
</script>
```

## 常见问题与建议

### Q: 动态表单项校验不生效？

确保每个动态项有唯一的 `prop`，使用 `'list.' + index + '.field'` 形式。

### Q: 表单重置后校验状态未清除？

调用 `resetFields()` 方法会同时重置值和校验状态。如果只想清除校验状态，使用 `clearValidate()`。

### Q: 异步校验导致提交时机不对？

使用 `await this.$refs.formRef.validate()` 等待所有校验（包括异步校验）完成。

### Q: 如何监听字段值变化？

```vue
<template>
  <w-form :model="formData" @submit.native.prevent="onSubmit">
    <w-form-item label="名称" prop="name">
      <w-input v-model="formData.name" @change="onNameChange"></w-input>
    </w-form-item>
  </w-form>
</template>

<script>
export default {
  methods: {
    onNameChange(value) {
      console.log('名称变化', value);
    },
  },
};
</script>
```

## 最小示例

```vue
<template>
  <w-form ref="formRef" :model="formData" :rules="rules" label-width="100px">
    <w-form-item label="用户名" prop="username">
      <w-input v-model="formData.username"></w-input>
    </w-form-item>
    <w-form-item label="邮箱" prop="email">
      <w-input v-model="formData.email"></w-input>
    </w-form-item>
    <w-form-item>
      <w-button type="primary" @click="submitForm">提交</w-button>
      <w-button @click="resetForm">重置</w-button>
    </w-form-item>
  </w-form>
</template>

<script>
export default {
  data() {
    return {
      formData: {
        username: '',
        email: '',
      },
      rules: {
        username: [{ required: true, message: '用户名必填', trigger: 'blur' }],
        email: [
          { required: true, message: '邮箱必填', trigger: 'blur' },
          { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' },
        ],
      },
    };
  },
  methods: {
    submitForm() {
      this.$refs.formRef.validate((valid) => {
        if (valid) {
          console.log('提交成功', this.formData);
          this.$Message.success('提交成功');
        } else {
          console.log('校验失败');
          return false;
        }
      });
    },
    resetForm() {
      this.$refs.formRef.resetFields();
    },
  },
};
</script>
```

## 与主 Skill 的回跳说明

- 若问题只涉及"是否使用 Form"或"基本校验规则"，回到主 Skill 的表单决策链
- 若涉及 Form 配合其他组件（如 Dialog 中的表单），查阅对应组件的 Reference

## 参考文档

- Form 组件文档：http://wued.winning-health.com.cn:8088/win-design/views/form.html
- async-validator：https://github.com/yiminghe/async-validator
