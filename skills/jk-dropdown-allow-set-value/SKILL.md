---
name: jk-dropdown-allow-set-value
description: "下拉框 allowInput 的配套规则。分两种场景：1. 允许自由输入 → allowSetValue: true；2. 失焦自动清空非法输入 → valueFromSelect: true + 不设 allowSetValue"
---

## 规则

JKComboBox 的 `allowSetValue` 和 `valueFromSelect` 配合控制手动输入（`allowInput: true`）的行为。

组件核心逻辑在 `jk_mini_control.js`：

```javascript
// valueFromSelect=false 则 value 与 text 无关
if (this.valueFromSelect && !this.allowSetValue) {
    if (A === '' || mini.isNull(A)) A = value;
    if (this.valueFromSelect && (_ === '' || mini.isNull(_))) value = A = '';
}
```

### 场景一：允许自由输入（值不要求匹配下拉数据）

用户既能从下拉选择、又能随意输入任意值时：

```js
// ✅ 正确
{
    allowInput: true,
    allowSetValue: true,  // 允许设置非下拉列表中的值（自动将 valueFromSelect 也设为 true）
}
```

### 场景二：失焦自动清空非法输入（值必须来自下拉数据）

用户可输入搜索，但失焦时如果输入的值不在下拉数据中，应自动清空：

```js
// ✅ 正确
{
    allowInput: true,
    valueFromSelect: true,   // 值必须来自下拉选择
    // 不设置 allowSetValue，默认 false → 失焦自动清空非法输入
}
```

### 反例（有问题的配置）

```js
// ❌ valueFromSelect: false → 值与下拉框完全无关，不做任何匹配校验
{
    allowInput: true,
    valueFromSelect: false,  // 不会校验输入值，非法值会保留在输入框中
}
```

## 快速速查

| 需求 | valueFromSelect | allowSetValue |
|------|:---:|:---:|
| 仅下拉选择（不可输入） | `true` | 不设 |
| 下拉选择 + 允许自由输入 | `true`（自动） | `true` |
| 下拉选择 + 可输入搜索 + 失焦清空非法值 | `true` | 不设（默认 false） |
| 值与下拉无关（极少用） | `false` | 不设 |

## 涉及的组件类型

| 声明方式 | 示例 | 说明 |
|---|---|---|
| `fieldType.combobox` | `type: fieldType.combobox` | JS 配置型下拉 |
| `jk-combobox` | `class="jk-combobox"` | HTML 模板中声明的下拉 |

## 违规扫描

在项目中查找可能遗漏的配置：

```bash
# 找 allowInput: true 但没设 valueFromSelect 也没设 allowSetValue 的（潜在的 bug）
grep -rn "allowInput: true" src/ | grep -v "allowSetValue\|valueFromSelect" | grep -v node_modules

# 找 valueFromSelect: false 且 allowInput: true 的（需要确认是否意图如此）
grep -rn -B2 "valueFromSelect: false" src/ | grep -A2 "allowInput: true" | grep -v node_modules
```

## 检查清单

- [ ] `allowInput: true` 时，是否配套设置了 `allowSetValue` 或 `valueFromSelect`？
- [ ] 需要失焦清空非法值 → `valueFromSelect: true`，不设 `allowSetValue`（默认 false）
- [ ] 需要允许自由输入 → `allowSetValue: true`
- [ ] 如果下拉框**不允许**手动输入（纯选择），不需要这些属性
- [ ] 注意 `config` 内的属性层级是否正确
