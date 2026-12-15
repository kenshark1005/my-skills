---
name: jk-window-flex-form-layout
description: 吉客云 JKControl.JKWindow 简单双列表单的 Flex 布局规范。新增、修改或审查双列表单，或处理内嵌 style、.mini-col-* 栅格、固定像素控件宽度、共享 fieldTitle、14px 行列间距及 Tooltip 对齐时使用。
---

# JKWindow 双列表单 Flex 布局

## 专项路由

1. 同时读取 [`jk-window-popup`](../jk-window-popup/SKILL.md)，核对 `bodyStyle`、footer、标题栏和 ID 规范。
2. 涉及输入框、下拉框、必填校验或禁用态时，同时读取 [`jk-form-search-spec`](../jk-form-search-spec/SKILL.md)。
3. 弹窗由 `mini.open()` 创建时停止套用本 Skill，改用 [`jk-mini-open-popup`](../jk-mini-open-popup/SKILL.md)。

## 适用边界

适用于由 `JKControl.JKWindow` 创建、字段数量较少、每行两个字段且底部使用 `jk-portlet-footer` 的简单录入或修改弹窗，包括新建双列表单和存量布局迁移。

不适用于：

- `mini.open()` 加载的独立 HTML 内容页。
- 单列表格、双表格、复杂流程表格、动态列数或需要断点响应式换行的弹窗。
- 需要改变字段、接口、权限或业务状态的功能改造；这些变更必须按对应业务流程处理。

## 布局规则

1. 将弹窗私有 CSS 放在 `body` HTML 字符串开头的 `<style>` 标签内，与表单内容一起传给 `win.set()`；不得单独添加到所属页面或新建独立 CSS 文件。内嵌样式必须同时包含以弹窗 ID 限定的 `.mini-panel-header-inner` 标题栏规则。
2. 使用 `bodyStyle` 管理弹窗内边距，不在内容根节点叠加内联 padding。
3. 按业务内容、控件形态和视觉验收确定弹窗宽度；Flex 布局不规定固定宽度或默认宽度。
4. 将表单根容器设为纵向 Flex，每一业务行设为横向 Flex；布局类必须受弹窗 ID 或业务私有作用域约束。
5. 将每个字段容器设为 `flex: 1 1 0` 和 `min-width: 0`，使两列等宽并允许长内容安全收缩。
6. 将字段容器内的 MiniUI 控件宽度设为 `100%`，由 Flex 列决定实际宽度。
7. 字段标题使用当前业务私有且以 `-form-title` 结尾的类名，例如 `oms-order-settle-other-payment-form-title`。
8. 禁止使用公共 `fieldTitle`，也不得照抄 `manual-charge-form-title` 等其他业务实例类名。
9. 字段标题默认使用 `margin-bottom: 10px` 和 `color: #58666e`；当前需求另有明确视觉值时，以当前需求为准。
10. 长标题带 Tooltip 时使用当前业务私有的标题组合类，通过 Flex 对齐文字与图标，并为文字容器保留 `min-width: 0`。
11. 行间距和列间距均强制为 `14px`：表单根容器使用 `gap: 14px` 控制业务行间距，每一横向业务行使用 `gap: 14px` 控制两列间距；不得改用其他像素值或依赖剩余空间形成间距。
12. 修改存量表单时，保留控件 `name / id / required / enabled / visible`、Tooltip 标识、footer、接口、事件、权限和业务状态。

## 禁止模式

- 只给控件设置 `width: 100%`，却不给字段容器设置 `min-width: 0`。
- 同时保留 `.mini-col-*` 栅格和 Flex，让两套布局规则竞争。
- 使用或修改公共 `.fieldTitle`、公共 MiniUI 控件样式。
- 照抄其他业务的 `*-form-title` 或弹窗宽度。
- 将业务行间距或两列间距设置为非 `14px`，或用父子边距模拟 `14px` 行列间距。
- 为修复列间距继续叠加 `margin-left` 或固定控件宽度。
- 把弹窗私有样式添加到所属页面或独立 CSS 文件，使按需加载的弹窗样式与实现分离。

## 静态验证

1. 对 JavaScript 模板执行语法检查，对目标文件执行 `git diff --check`。
2. 对比字段数量和关键属性，确认业务契约未丢失。
3. 确认私有 CSS 位于 `body` HTML 的 `<style>` 中，包含以弹窗 ID 限定的标题栏样式，且页面或独立 CSS 文件没有本次新增的弹窗私有样式。
4. 扫描旧 `.mini-col-*`、固定控件宽度、公共 `fieldTitle` 和照抄的历史业务标题类残留。
5. 检查表单根容器和每一横向业务行分别使用 `gap: 14px`，确认行间距和列间距没有其他像素值或额外边距叠加。
6. 检查字段容器的 `flex: 1 1 0`、`min-width: 0` 及控件 `width: 100%`。
7. 将长标题换行、Tooltip 位置、MiniUI 实际宽度、横向溢出和 footer 位置列为真实页面人工验证项。

## 输出要求

- 说明内嵌 `<style>`、双列 Flex 布局、强制 `14px` 行列间距、业务私有标题类和未修改的业务契约。
- 区分项目强制规范、当前业务确认值和历史案例证据。
- 记录旧栅格、固定控件宽度、公共 `fieldTitle`、照抄历史业务标题类和横向溢出的残留检查结果。
- 未完成真实页面验证时明确列出，不得仅凭静态检查声称视觉验收通过。
