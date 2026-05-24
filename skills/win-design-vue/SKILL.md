---
name: win-design
description: WinDesign (Vue 2) component library usage guide, covering win-design 2.x series, including basic components, forms, tables, theme customization, and best practices. Make sure to use this skill whenever the user mentions w-button, w-form, w-table, w-dialog, or any WinDesign component, even if they don't explicitly say "WinDesign".
---

# WinDesign

## S - Scope

- **Target**: `win-design@^2.6` with Vue 2.6+
- **Cover**: Basic components, layout components, navigation components, form components, data display components, notice components, theme customization, internationalization
- **Internal Registry**: Published on `http://172.16.9.57:8081/repository/npm-group/`
- **Component Prefix**: `w-` (e.g., w-button, w-form, w-table)
- **Avoid**: Undocumented internal APIs, DOM manipulation hacks, other UI tech stacks (WinDesign Next for Vue 3, Element UI)

### Default assumptions (when not explicitly specified)

- **Language**: JavaScript with Options API (Vue 2 standard)
- **Style approach**: SCSS variables for theming
- **Form validation**: Use async-validator rules
- **Icons**: Use built-in icon font
- **Imports**: Full import or on-demand import with @win-design/babel-plugin-import

### Scope rules (must follow)

1. Only use APIs documented in WinDesign official documentation
2. Do not invent props, events, or component names
3. Never bypass prop validation; consult official documentation first
4. If encountering potential bugs, clearly inform users
5. Example code must be directly runnable, no pseudo-code or ellipsis placeholders

### Complex triggers (must open corresponding `Reference`)

| Trigger Condition                                                                  | Reference                       |
| ---------------------------------------------------------------------------------- | ------------------------------- |
| Dynamic forms (`w-form-item` add/remove), cross-field validation, async validation | `references/form-advanced.md`   |
| Server-side sorting/filtering/pagination, sortable table, expandable rows          | `references/table-advanced.md`  |
| Remote search, large datasets, group options, custom template                      | `references/select-advanced.md` |
| i18n configuration, dynamic language switching, custom locale                      | `references/i18n.md`            |

## P - Process

### 1) Identify component hierarchy

```
User requirements
  ├── Basic display → Button / Link / Icon / Tag
  ├── Layout structure → Container / Header / Aside / Main / Footer / Row / Col
  ├── Navigation interaction → Menu / Tabs / Breadcrumb / Steps / Dropdown
  ├── Data input → Form / Input / Select / DatePickerPro / Upload / ...
  ├── Data display → Table / Tree / Pagination / Badge / Card
  └── Feedback → Message / Notification / Modal / Drawer / Loading
```

### 2) Clarify context before making suggestions

Before providing component recommendations, confirm:

- Vue version (2.6+ required)
- Whether i18n is configured
- Whether theme customization is needed
- Data volume (affects table performance)
- Whether on-demand import is configured

### 3) Component selection rules

| Scenario               | Recommended Component                | Notes                                          |
| ---------------------- | ------------------------------------ | ---------------------------------------------- |
| Simple list display    | `w-table` with basic columns         | Small data, no complex interaction             |
| Complex data table     | `w-table` with custom columns        | Supports sorting, filtering, custom rendering  |
| Tree data selection    | `w-tree` or `w-cascader`             | Single/multiple tree selection                 |
| Cascading selection    | `w-cascader`                         | Multi-level linked selection                   |
| Simple dropdown        | `w-select`                           | Moderate number of options                     |
| Remote search select   | `w-select` + `filterable` + `remote` | Disable local filtering                        |
| File upload            | `w-upload`                           | Supports drag, multi-file, custom request      |
| Form collection        | `w-form` + `w-form-item`             | Unified validation and submit                  |
| Light notification     | `this.$Message`                      | Operation feedback, auto-dismiss (3000ms)      |
| Important notification | `this.$Notify`                       | Requires user confirmation or contains actions |
| Confirmation action    | `this.$Confirm` / `this.$Msgbox`     | Use for destructive actions                    |
| Side panel details     | `w-drawer`                           | Without interrupting page flow                 |
| Modal dialog           | `w-modal`                            | Primary modal component                        |
| Date selection         | `w-date-picker-pro`                  | Comprehensive date/time picker                 |
| Time selection         | `w-time-picker-pro`                  | Time-only selection                            |

### 4) Form decision chain

```
Need to collect user input?
  ├── Yes → Use w-form wrapper
  │     ├── Need dynamic add/remove fields? → See form-advanced.md
  │     ├── Need cross-field linking? → See form-advanced.md
  │     └── Simple form → Use w-form-item + rules
  └── No → Use input component directly
```

### 5) Table decision chain

```
Need to display list data?
  ├── Data > 1000 rows? → Consider pagination
  ├── Need server-side pagination/sorting? → See table-advanced.md
  ├── Need expandable rows? → See table-advanced.md
  └── Simple table → Use w-table + w-table-column + data
```

### 6) Theme customization decision chain

```
Need to customize theme?
  ├── Only modify brand color → SCSS variable override
  └── Need i18n → See i18n.md
```

### 7) Route complex scenarios to `Reference`

When identifying trigger conditions from the Complex triggers table, must:

1. Inform user this is a complex scenario
2. Open the corresponding Reference document
3. Provide suggestions based on recommended patterns in Reference

### 8) Accessibility and performance checks

- Ensure form controls have appropriate `label` or `label-width`
- Use pagination for large data scenarios
- Avoid complex calculations in `template`, use `computed`
- Ensure stable `key` for list rendering with `:key`
- Use `v-if` instead of `v-show` for heavy components that are rarely shown

---

## O - Output

### Output should include (as needed)

1. **Component recommendation**: Component name and selection rationale
2. **Code example**: Directly runnable Vue 2 Options API code
3. **Props explanation**: Key props and their usage
4. **Events explanation**: Available events and their payloads
5. **Performance tips**: Notes for large data, frequent updates scenarios
6. **Reference path**: Point to corresponding reference docs for complex scenarios
7. **Official documentation link**: Related component's official documentation URL

### Output forbidden

1. Unverified APIs or props
2. Hack code relying on specific internal implementations
3. Incomplete code snippets (missing imports or key configurations)
4. Code for other tech stacks (WinDesign Next, Element UI)
5. Vue 3 Composition API syntax (unless explicitly requested)

### Regression checklist

- [ ] **Form**: Are `rules` defined, is validation `trigger` correct, is `model` two-way binding correct
- [ ] **Table**: Does `row-key` provide stable unique value, are columns properly configured
- [ ] **Select**: Is `v-model` binding correct, are `filterable` and `remote` properly configured
- [ ] **Dialog**: Is `:visible.sync` used for visibility binding
- [ ] **Message/Notification**: Are service methods called correctly (`this.$Message`, `this.$Notify`)
- [ ] **Upload**: Is `action` URL or `http-request` custom method configured
- [ ] **DatePicker**: Is `value-format` specified for consistent date format
- [ ] **Icons**: Are icons correctly used with `w-icon-` prefix or custom icons

---

## Quick Reference

### Installation

```bash
npm i win-design --registry http://172.16.9.57:8081/repository/npm-group/ -save
```

### Full Import

```javascript
// main.js
import Vue from 'vue';
import WinDesign from 'win-design';
import 'win-design/lib/themes/default.css';
import App from './App.vue';

Vue.use(WinDesign);

new Vue({
  el: '#app',
  render: (h) => h(App),
});
```

### Minimal Example

```vue
<template>
  <w-form :model="formData" :rules="rules" ref="formRef" label-width="100px">
    <w-form-item label="Username" prop="username">
      <w-input
        v-model="formData.username"
        placeholder="Enter username"
      ></w-input>
    </w-form-item>
    <w-form-item>
      <w-button type="primary" @click="submitForm">Submit</w-button>
      <w-button @click="resetForm">Reset</w-button>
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
        username: [
          { required: true, message: 'Please input username', trigger: 'blur' },
        ],
      },
    };
  },
  methods: {
    submitForm() {
      this.$refs.formRef.validate((valid) => {
        if (valid) {
          console.log('Submit successful', this.formData);
        } else {
          console.log('Validation failed');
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

### Official Resources

- Official Documentation: http://wued.winning-health.com.cn:8088/win-design/views/quick-start.html
- Theme Roller: http://wued.winning-health.com.cn:8088/win-design/views/themes.html
- async-validator: https://github.com/yiminghe/async-validator
