# 患者 Banner 设计规范（Patient Banner Design）

患者 Banner 用于在页面顶部展示患者的核心身份信息，帮助医护人员快速识别患者。整体布局从左到右依次为：患者头像 → 患者基本信息 → 分隔线 → 患者详情信息。

---

## 1. 整体布局

```
[患者头像]  患者姓名
           年龄 | 性别  |  患者详情信息
```

**布局结构说明：**

| 区域   | 内容                | 说明                   |
| ------ | ------------------- | ---------------------- |
| 左侧   | 患者头像            | 50×50px                |
| 中部   | 患者姓名 + 年龄性别 | 姓名突出显示           |
| 分隔区 | 竖线                | 分隔基本信息与详细信息 |
| 右侧   | 患者详情信息        | 表单字段组合           |

---

## 2. 患者头像

| 属性       | 规格        |
| ---------- | ----------- |
| 尺寸       | 50 × 50 px  |
| 位置       | Banner 左侧 |
| 与姓名间距 | 12 px       |

---

## 3. 患者基本信息

### 患者姓名

| 属性 | 规格         |
| ---- | ------------ |
| 字号 | 32 px        |
| 字重 | Bold（加粗） |
| 颜色 | #000000      |

### 年龄与性别

| 属性     | 规格       |
| -------- | ---------- |
| 字号     | 13 px      |
| 颜色     | #666666    |
| 内容示例 | 32 岁 · 男 |

---

## 4. 信息分隔线

用于分隔患者基本信息与患者详情信息。

| 属性         | 规格       |
| ------------ | ---------- |
| 距离年龄右侧 | 16 px      |
| 高度         | 32 px      |
| 颜色         | #E5E5E5    |
| 类型         | 垂直分隔线 |

---

## 5. 患者详情信息

患者详情信息位于分隔线右侧，用于展示患者关键登记信息。

| 属性       | 规格           |
| ---------- | -------------- |
| 距离分隔线 | 16 px          |
| 字号       | 13 px          |
| 颜色       | #000000        |
| 内容类型   | 纯文本表单字段 |

### 字段规范

患者详情信息应按照表单规范展示以下字段：

| 字段            | 示例                      |
| --------------- | ------------------------- |
| 门诊号 / 住院号 | 12345678                  |
| 卡号            | 888888888                 |
| 费用类型        | 医保 / 自费               |
| 身份证号        | 320XXXXXXXXXXXXX          |
| 联系电话        | 138XXXXXXXX               |
| 联系地址        | 江苏省南京市 XXX 路 XX 号 |

---

## 6. 完整代码示例

```vue
<template>
  <div class="patient-banner">
    <!-- 患者头像 -->
    <img
      :src="patientAvatar"
      alt="患者头像"
      class="avatar"
    />

    <!-- 患者基本信息 -->
    <div class="basic-info">
      <span class="name">{{ patientInfo.name }}</span>
      <span class="age-gender">{{ patientInfo.age }} 岁 · {{ patientInfo.gender }}</span>
    </div>

    <!-- 分隔线 -->
    <div class="divider"></div>

    <!-- 患者详情信息 -->
    <div class="detail-info">
      <span>门诊号：{{ patientInfo.outpatientNo }}</span>
      <span class="separator">|</span>
      <span>卡号：{{ patientInfo.cardNo }}</span>
      <span class="separator">|</span>
      <span>费用类型：{{ patientInfo.feeType }}</span>
      <span class="separator">|</span>
      <span>身份证号：{{ maskIdCard(patientInfo.idCard) }}</span>
      <span class="separator">|</span>
      <span>联系电话：{{ maskPhone(patientInfo.phone) }}</span>
    </div>
  </div>
</template>

<script lang="ts" setup>
import { reactive } from 'vue';
import patientAvatar from '@/assets/Avatar.png';

const patientInfo = reactive({
  name: '张三',
  age: 32,
  gender: '男',
  outpatientNo: '12345678',
  cardNo: '888888888',
  feeType: '医保',
  idCard: '320123199001011234',
  phone: '13812345678',
});

// 身份证脱敏
const maskIdCard = (idCard: string) => {
  if (!idCard || idCard.length < 18) return idCard;
  return idCard.substring(0, 6) + '********' + idCard.substring(14);
};

// 手机号脱敏
const maskPhone = (phone: string) => {
  if (!phone || phone.length < 11) return phone;
  return phone.substring(0, 3) + '****' + phone.substring(7);
};
</script>

<style scoped>
.patient-banner {
  display: flex;
  align-items: center;
  padding: 16px;
  background-color: #ffffff;
  border-bottom: 1px solid #e5e5e5;
}

.avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  margin-right: 12px;
  object-fit: cover;
}

.basic-info {
  display: flex;
  flex-direction: column;
}

.name {
  font-size: 32px;
  font-weight: bold;
  color: #000000;
  line-height: 1;
}

.age-gender {
  font-size: 13px;
  color: #666666;
  margin-top: 4px;
}

.divider {
  width: 1px;
  height: 32px;
  background-color: #e5e5e5;
  margin: 0 16px;
}

.detail-info {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 13px;
  color: #000000;
}

.separator {
  color: #d1d5db;
}
</style>
```

---

## 7. 响应式设计（两行布局）

在小屏设备中，建议使用两行布局，优先展示关键字段：

```vue
<template>
  <div class="patient-banner responsive">
    <!-- 第一行：头像 + 基本信息 + 关键字段 -->
    <div class="first-row">
      <!-- 患者头像 -->
      <img
        :src="patientAvatar"
        alt="患者头像"
        class="avatar"
      />

      <!-- 患者基本信息 -->
      <div class="basic-info">
        <span class="name">{{ patientInfo.name }}</span>
        <span class="age-gender">{{ patientInfo.age }} 岁 · {{ patientInfo.gender }}</span>
      </div>

      <!-- 分隔线（仅大屏显示） -->
      <div class="divider desktop-only"></div>
    </div>

    <!-- 第二行：详细信息（小屏）/ 同一行（大屏） -->
    <div class="detail-info responsive">
      <span>门诊号：{{ patientInfo.outpatientNo }}</span>
      <span>费用类型：{{ patientInfo.feeType }}</span>
      <span class="hide-mobile">卡号：{{ patientInfo.cardNo }}</span>
      <span class="hide-mobile">身份证号：{{ maskIdCard(patientInfo.idCard) }}</span>
      <span class="hide-tablet">联系电话：{{ maskPhone(patientInfo.phone) }}</span>
    </div>
  </div>
</template>

<style scoped>
.patient-banner.responsive {
  flex-wrap: wrap;
  gap: 8px 0;
}

.first-row {
  display: flex;
  align-items: center;
  width: 100%;
}

.desktop-only {
  display: none;
}

@media (min-width: 1024px) {
  .desktop-only {
    display: block;
  }

  .patient-banner.responsive {
    flex-wrap: nowrap;
  }
}

.detail-info.responsive {
  flex-wrap: wrap;
  margin-left: 62px;
}

@media (min-width: 1024px) {
  .detail-info.responsive {
    margin-left: 0;
  }
}

.hide-mobile {
  display: none;
}

.hide-tablet {
  display: none;
}

@media (min-width: 768px) {
  .hide-mobile {
    display: inline;
  }
}

@media (min-width: 1024px) {
  .hide-tablet {
    display: inline;
  }
}
</style>
```

---

## 8. 设计建议

1. **信息密度**：Banner 信息应单行或两行展示，避免过度换行
2. **字段分隔**：字段之间建议使用间距或分隔符（如 `·` 或 `|`）
3. **敏感信息**：身份证号、联系电话等敏感信息可适当脱敏显示
4. **响应式**：在小屏设备中，优先展示关键字段（门诊/住院号、费用类型），其他信息可收起或折叠展示
5. **固定定位**：Banner 通常固定在页面顶部，使用 `position: sticky` 或 `position: fixed`

---

## 9. CSS 样式速查表

| 元素       | CSS 样式                                              |
| ---------- | ----------------------------------------------------- |
| 头像       | `width: 50px; height: 50px; border-radius: 50%;`     |
| 姓名       | `font-size: 32px; font-weight: bold; color: #000;`    |
| 年龄性别   | `font-size: 13px; color: #666;`                       |
| 分隔线     | `width: 1px; height: 32px; background: #e5e5e5;`      |
| 详情信息   | `font-size: 13px; color: #000;`                       |
| 字段分隔符 | `color: #d1d5db;`                                     |
| 容器       | `display: flex; align-items: center; padding: 16px;`  |

---

## 10. 相关资源

- **头像资源**：复制 `assets/Avatar.png` 到项目 `src/assets/` 目录
- **设计规范**：参见 `references/design-specs.md`
- **表单规范**：参见 `references/form-design.md`
