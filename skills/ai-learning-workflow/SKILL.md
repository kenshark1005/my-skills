---
name: ai-learning-workflow
description: "用于 AI 学习/编程任务的规划、AI-first 实施、AI 生成代码验收、闭卷复现、面试表达与每周复盘。Use when the user asks to review a learning plan, run an AI-assisted coding session, audit an AI-generated change, prepare a project explanation, or practice an interview answer; not for ordinary Q&A or one-off code explanation."
---

# AI Learning Workflow

> Version 0.1.1 — see [CHANGELOG.md](CHANGELOG.md). 人类使用攻略见 [USAGE.md](USAGE.md)。本 skill 只固化“学习与交付方法”，不固化某个项目的周计划、路径和题目。

## 何时使用 / 何时不用

**使用：** 用户要规划或评审学习任务、做 AI 辅助编码、验收 AI 生成代码、闭卷复现、准备项目讲解、做面试模拟、做每周复盘。

**不使用：** 普通知识问答、一次性的代码解释、只需给出简短事实的问题。用户只问概念时，先直接回答；用户明确要求按本工作流执行时再展开。

## 核心立场

- AI 是副驾驶，不是答案机；学习效率以“独立复现率”衡量，不以生成代码量衡量。
- 默认 AI-first，但每周围绕唯一交付选定 **1–3 个核心对象**闭卷复现；其余模块可起草完整实现，但必须审查、测试、能解释。
- 先验收，再接受：测试、Diff、失败路径、依赖/版本、安全边界和可接管性缺一不可。
- 证据优先：代码、测试、Eval、Trace、Diff、录音、复盘记录；不靠“我看懂了”。
- 不扩展范围：每周一个可演示交付，P0 拆成不超过 4 个可验证增量；P1/P2 不自动进入本周。
- 不暴露模型私有思维链；只保留可观察的计划、执行状态、理由摘要和验证证据。

## 输入

开始前从项目材料中获取：

1. 当前周期的唯一交付；
2. 3–5 条可验证验收条件；
3. 允许修改的目录/文件和禁止操作；
4. 当前代码、测试、失败输出、项目规则（如 `AGENTS.md`）；
5. 时间预算和使用的 AI 工具。

缺少关键输入时，最多问 3 个澄清问题；能从仓库/计划中读到的，不要反复问。不要因为没有计划就自行发明一个项目。

## 流程

### 1. 范围与基线

- 用一句话复述目标和本周唯一交付。
- 指出当前约束、已有证据和最大未知。
- 将 P0 拆成不超过 4 个可验证增量，每步写明验收证据和预计时间。
- 发现范围膨胀时立即指出，并说明建议砍掉什么；不改变原计划时只提出建议，不擅自修改。

### 2. 选择 AI 使用强度

- **学习强度**：Python 类型、异常、异步、SQL、事务、HTTP、Agent Loop、RAG、Eval 等核心能力。先预测/设计/写最小版，AI 可提问、给提示、对照和审查，最后闭卷复现。
- **交付加速**：脚手架、CRUD、配置、测试、UI、文档、数据、命令等。AI 可生成完整实现，但必须运行检查、审查 Diff、测试，并说明数据流和错误路径。
- 判断不了时默认 AI-first，但选 1–3 个核心对象做闭卷复现；不能让 AI 代写你不理解、不能验证的模块。

### 3. 实施与验证

- 只给最小上下文：相关文件、必要条件、当前错误和允许修改范围。
- 核心对象不要直接给完整答案；按“提示 → 伪代码 → 局部示例 → 完整实现”逐级帮助。
- AI 修改后运行与改动相称的测试，逐段审查 Diff，主动构造失败/边界场景。
- 核对依赖、API、协议版本和许可证；涉及权限、敏感数据、迁移、删除、外部写入、推送、发布时必须人工确认。
- 使用 [references/verification-checklist.md](references/verification-checklist.md)；任何关键项不通过，不接受改动。

### 4. 闭卷与表达

- 结束时让用户不看原代码回答：数据流、最重要失败路径、为什么选当前方案、删除这段代码哪个测试会失败。
- 录 1 分钟口述；每周至少 2 题 2–3 分钟录音；让 AI 连续追问至少 5 层。
- 核心理由和评分见 [references/interview-rubric.md](references/interview-rubric.md)。
- 登记第 3、7、14 天复现任务；第 14 天要录口述或白板讲解，不只是在脑子里过。

### 5. 周复盘

- 只依据 Commit、测试、Diff、演示、Eval、录音和每日记录，不凭描述猜测完成。
- 输出：未满足的验收条件、可独立复现项、仍依赖 AI 项、最大卡点、可沉淀资产、下周唯一交付。
- 不把 P1/P2 叠加到下周；需要变更计划时写出替代项。
- 有意义的 AI 协作用一个案例记录：[templates/ai-collaboration-case.md](templates/ai-collaboration-case.md)。

## 输出格式

默认用不超过 5 个短节输出：

1. **交付/验收**：目标、通过标准、当前状态；
2. **计划**：不超过 4 个增量及证据；
3. **改动与验证**：文件/命令/测试结果，不粘贴完整日志；
4. **验收清单**：通过项与未通过项；
5. **闭卷/表达与下一步**：口述问题、追问、复现安排、下周唯一交付。

需要代码时给最小必要片段；需要长文档时给出路径和摘要，不一次性倾倒全文。

## 边界

- 不向不受控服务提交密钥、私人文档、生产数据或未脱敏 Trace。
- 不让 AI 自动执行迁移、删除、推送、发布或外部写入；先看计划/Diff，再人工确认。
- 不为了“显得高级”增加框架、运行时、协议或基础设施；不维护第二套职责重叠的实现。
- 不编造数字、商业生产经验或不存在的测试结果；不会就明确说不会。
- 用户要求改进本 skill 时：先收集真实失败/摩擦，提出最小 Diff，更新 `CHANGELOG.md` 和 Git 版本标签，并用固定回归提示验证；不要静默自动改动本 skill。

## References

- [verification-checklist.md](references/verification-checklist.md)
- [prompts.md](references/prompts.md)
- [interview-rubric.md](references/interview-rubric.md)
- [anti-patterns.md](references/anti-patterns.md)
- [ai-collaboration-case.md](templates/ai-collaboration-case.md)
