---
name: jk-form-search-spec
description: 吉客云表单、数据录入、校验、下拉、筛选和搜索规范。设计、修改或审查输入框、必填状态、长度与字符限制、区间校验、枚举、ComboBox、筛选栏、表头过滤、模糊搜索或查询条件时使用。
---

# 吉客云表单与筛选规范

## 读取规则

1. 完整读取 [`references/form-search.md`](references/form-search.md)。
2. `allowInput`、`allowSetValue` 或 `valueFromSelect` 场景同时读取 `jk-dropdown-allow-set-value`。
3. 表格内编辑、表头过滤或表格多选同时读取 `jk-grid-table-spec`。
4. 场景规则未覆盖或冲突时，读取 `.project-docs/standards/ui-v2.3/specification.md` 的相关章节。

所有规则在本项目中均为强制规则。

## 执行流程

1. 确认字段类型、是否必填、是否可编辑、数据来源和允许值范围。
2. 确认校验触发时机、失败反馈、焦点定位和提交阻断行为。
3. 评估枚举数量和数据量，选择直接展示、本地搜索或远程搜索。
4. 区分录入型下拉与查询型下拉，不把筛选行为错误套到新增表单。
5. 检查空值、非法值、旧数据值和权限禁用态。
6. 保持最小改动并沿用当前模块已有组件。

## 输出

修改或审查后说明：

- 字段状态、校验和搜索策略。
- 命中的专项 Skill。
- 空值、非法值、旧数据和大数据量场景中的未验证项。

