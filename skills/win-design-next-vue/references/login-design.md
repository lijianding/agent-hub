# 登录设计规范（Login Design）

> 适用于 `win-design-next@^1` + Vue 3.3+

---

## 资源文件准备

在创建登录页面之前，必须先将技能目录中的资源文件复制到项目：

```bash
# 复制登录背景图和Logo到项目assets目录
cp /path/to/skill/assets/login-bg.png {project}/src/assets/
cp /path/to/skill/assets/login-logo.png {project}/src/assets/login-logo.png
```

**资源文件说明：**

| 源文件                        | 目标路径                    | 用途         |
| ----------------------------- | --------------------------- | ------------ |
| `skill/assets/login-bg.png`   | `src/assets/login-bg.png`   | 登录页背景图 |
| `skill/assets/login-logo.png` | `src/assets/login-logo.png` | 登录页 Logo  |

---

## 页面布局

| 区域   | 规格                                               |
| ------ | -------------------------------------------------- |
| 背景图 | 全屏铺满 `assets/login-bg.png`                     |
| Logo   | 距顶 90px，距左 106px，高度 68px `assets/logo.png` |
| 登录框 | 宽度 500px，距右 200px（1920）/ 120px（1366）      |

---

## 表单规格

### 问候语

| 项目      | 值                           |
| --------- | ---------------------------- |
| 文案      | `上午好，欢迎登录`           |
| 字号/颜色 | 32px 加粗 / `#000000`        |
| 间距      | 距登录框顶部 56px，距左 48px |

### 输入框（通用）

| 项目         | 值           |
| ------------ | ------------ |
| 宽度/高度    | 404px / 32px |
| 图标尺寸     | 16px × 16px  |
| 图标左边距   | 8px          |
| 图标文字间距 | 16px         |
| 输入框间距   | 16px         |

### 输入框图标

| 输入框   | 图标资源                        | 组件类型   | 说明                             |
| -------- | ------------------------------- | ---------- | -------------------------------- |
| 医院选择 | `<w-icon><Hospital /></w-icon>` | `w-select` | 下拉选择框                       |
| 用户名   | `<w-icon><User /></w-icon>`     | `w-input`  | 普通输入框                       |
| 密码     | `<w-icon><Lock /></w-icon>`     | `w-input`  | 密码输入框，支持 `show-password` |
| 系统选择 | `<w-icon><Theme /></w-icon>`    | `w-select` | 下拉选择框                       |

> **注意**：密码框需要添加 `show-password` 属性，以支持显示/隐藏密码功能。

### 保存账号 & 登录按钮

| 项目     | 规格                                                                                                  |
| -------- | ----------------------------------------------------------------------------------------------------- |
| 保存账号 | 与系统选择框间距 16px，**左对齐**                                                                     |
| 登录按钮 | 使用 `w-button` 组件，`type="primary"`，`size="large"`，必须手动设置 `style="width: 100%"` 限定宽度。 |

> **注意**：
>
> - 保存账号复选框需要设置 `text-align: left` 或 `justify-content: flex-start` 实现左对齐
> - 登录按钮必须使用 `type="primary"`、`size="large"`，并通过 `style="width: 100%"` 手动限定宽度，不要使用 `block` 属性

---

## Vue 3 示例代码

```vue
<template>
  <div class="login-page">
    <!-- Logo -->
    <img class="logo" :src="logoImg" alt="logo" />

    <!-- 登录框 -->
    <div class="login-box">
      <div class="greeting">上午好，欢迎登录</div>

      <!-- 使用 w-form 包裹所有表单项 -->
      <w-form ref="formRef" :model="form" :rules="rules">
        <w-form-item prop="hospital">
          <w-select v-model="form.hospital" placeholder="请选择医院">
            <template #prefix>
              <w-icon><Hospital /></w-icon>
            </template>
            <w-option value="hospital1" label="人民医院" />
            <w-option value="hospital2" label="中心医院" />
          </w-select>
        </w-form-item>

        <w-form-item prop="username">
          <w-input v-model="form.username" placeholder="请输入用户名">
            <template #prefix>
              <w-icon><User /></w-icon>
            </template>
          </w-input>
        </w-form-item>

        <w-form-item prop="password">
          <w-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            show-password
          >
            <template #prefix>
              <w-icon><Lock /></w-icon>
            </template>
          </w-input>
        </w-form-item>

        <w-form-item prop="system">
          <w-select v-model="form.system" placeholder="请选择系统">
            <template #prefix>
              <w-icon><Theme /></w-icon>
            </template>
            <w-option value="his" label="HIS系统" />
            <w-option value="lis" label="LIS系统" />
          </w-select>
        </w-form-item>

        <div class="form-item checkbox-item">
          <w-checkbox v-model="form.remember">保存账号</w-checkbox>
        </div>

        <div class="form-item button-item">
          <w-button
            type="primary"
            size="large"
            style="width: 100%"
            :loading="loading"
            @click="handleLogin"
          >
            登录
          </w-button>
        </div>
      </w-form>
    </div>

    <div class="footer">© 2026 卫宁健康 版权所有</div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue';
import { WMessage } from 'win-design-next';
import type { FormInstance, FormRules } from 'win-design-next';
import { Hospital, User, Lock, Theme } from '@win-design-next/icons-vue';
import logoImg from '@/assets/login-logo.png';

interface LoginForm {
  hospital: string;
  username: string;
  password: string;
  system: string;
  remember: boolean;
}

const formRef = ref<FormInstance>();
const loading = ref(false);
const form = reactive<LoginForm>({
  hospital: '',
  username: '',
  password: '',
  system: '',
  remember: false,
});

// 四个输入框都是必填项的验证规则
const rules = reactive<FormRules<LoginForm>>({
  hospital: [{ required: true, message: '请选择医院', trigger: 'change' }],
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  system: [{ required: true, message: '请选择系统', trigger: 'change' }],
});

const handleLogin = async () => {
  if (!formRef.value) return;

  // 使用 w-form 的 validate 方法进行表单验证
  await formRef.value.validate((valid) => {
    if (!valid) return;

    loading.value = true;
    setTimeout(() => {
      WMessage.success('登录成功！');
      loading.value = false;
    }, 1000);
  });
};
</script>

<style scoped>
.login-page {
  position: relative;
  height: 100vh;
  width: 100%;
  background: url('@/assets/login-bg.png') no-repeat center center;
  background-size: cover;
}

.logo {
  position: absolute;
  top: 90px;
  left: 106px;
  height: 68px;
  width: auto;
}

.login-box {
  position: absolute;
  top: 50%;
  right: 200px;
  transform: translateY(-50%);
  width: 500px;
  background: #ffffff;
  border-radius: 8px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
  padding: 0 48px 48px;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

.greeting {
  font-size: 32px;
  font-weight: 500;
  color: #000000;
  margin-top: 56px;
  margin-bottom: 40px;
}

/* w-form-item 默认会有 margin-bottom，无需额外设置 */
.form-item {
  margin-bottom: 16px;
}

.form-item.checkbox-item {
  margin-bottom: 0;
  text-align: left;
}

.form-item.button-item {
  margin-top: 16px;
}

.footer {
  position: absolute;
  bottom: 40px;
  width: 100%;
  text-align: center;
  font-size: 12px;
  color: #666666;
}
</style>
```

---

## 资源清单

| 文件   | 路径                      | 用途       | 来源                   |
| ------ | ------------------------- | ---------- | ---------------------- |
| 背景图 | `src/assets/login-bg.png` | 登录页背景 | 从技能 assets 目录复制 |
| Logo   | `src/assets/logo.png`     | 页面 Logo  | 从技能 assets 目录复制 |

---

## 图标说明

输入框图标使用 `@win-design-next/icons-vue` 图标库，无需额外创建 SVG 文件：

| 输入框   | 图标组件   | 导入路径                     |
| -------- | ---------- | ---------------------------- |
| 医院选择 | `Hospital` | `@win-design-next/icons-vue` |
| 用户名   | `User`     | `@win-design-next/icons-vue` |
| 密码     | `Lock`     | `@win-design-next/icons-vue` |
| 系统选择 | `Theme`    | `@win-design-next/icons-vue` |

> **提示**：使用图标库前需先安装依赖：`npm install @win-design-next/icons-vue --registry http://172.16.9.57:8081/repository/npm-group/`
