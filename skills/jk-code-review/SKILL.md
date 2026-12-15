---
name: jk-code-review
description: 综合审查本次增量代码的逻辑正确性、健壮性、性能、内存泄漏、安全、可读性和项目规范。实现完成后、用户要求代码评审、修改 JavaScript，或需要检查空值、分支、循环、事件、定时器、接口、输入和兼容性时使用。
---

# 综合代码审查

## 范围

- 默认只审查任务专属 diff；用户要求全量时区分增量与存量。
- 只报告有证据的问题，不用风格偏好填充 Findings。
- 不运行项目构建和测试；记录静态证据与运行态缺口。

## 渐进读取

先看 patch，再只读取命中主题：

- 变量、比较、分支、switch、数组或数据转换：[`references/correctness.md`](references/correctness.md)
- Promise、事件、定时器、DOM/组件引用、`mini.get/parse`：[`references/robustness-lifecycle.md`](references/robustness-lifecycle.md)
- 嵌套循环、批量数据、重复请求、复杂函数或重构：[`references/performance-maintainability.md`](references/performance-maintainability.md)
- 接口、外部输入、HTML、权限、日志、旧数据/配置或高风险操作：[`references/security-compatibility.md`](references/security-compatibility.md)

不得为“完整”一次性读取全部 Reference。涉及 UI 时根据 Skill `description` 选择专项 Skill；场景不清才读取深度项目策略。

## Micro Change focused

Router 的 Micro Change Gate 持续成立时：

1. 核对 patch 与根因证据、项目内正确模式和验收结果。
2. 检查是否意外触及接口、数据、权限模型、安全边界、公共链路或异步生命周期。
3. 检查兼容性、敏感信息、用户已有改动和无关格式化。
4. 运行目标增量检查，确认没有新增 `var`、宽松相等、未清理事件/定时器或 diff 膨胀。
5. 仅在 patch 命中上方主题时读取对应 Reference。

无法确认或超出 Gate 时切换标准路由，再按 patch 主题扩展审查。

## 审查流程

1. 确认目标 Git 仓库和任务专属 diff。
2. 对照 Source/验收，检查状态流转、边界、默认值和异常路径。
3. 按 patch 主题读取最少 Reference。
4. 检查增量 ES6、兼容性、安全、生命周期、性能和无关改动。
5. 汇总未验证项。

## 输出

Findings 按严重度排序：

```text
[P0/P1/P2/P3] 文件:行号
问题、触发条件、影响和最小修复建议
```

没有发现时写“未发现可操作问题”，随后列 Review 范围和验证缺口。
