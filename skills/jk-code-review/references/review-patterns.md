# JavaScript 代码审查模式库

本文件保存 `jk-code-review` 的详细检查模式、示例和反例。只有实际命中 JavaScript 审查场景时才读取，不作为每次任务的启动上下文。

## 概述

从五个维度对 JavaScript 代码进行系统化质量审查，每个维度给出违规项分级（🔴严重 / 🟡警告 / 🔵建议）。

审查框架：**发现 → 定位 → 诊断 → 修复方案 → 最佳实践引用**，每项检查都有具体行号引用和修复代码。

> **v2.0 更新：** 已合并 `jk-code-review-patterns` 的全部检查项（空指针保护、嵌套循环 O(n²)、事件泄漏、var 声明、未使用参数、定时器清理），不再需要单独调用该 skill。

---

## ES6 语法强制规范（增量代码）

本规范仅适用于**本次需求新增代码**以及**本次修改涉及的增量代码**；存量历史代码如无必要，保持原样不动，避免引入无关改动和回归风险。

### 强制要求

| 规范项 | 禁止写法 | 推荐写法 | 说明 |
|--------|---------|---------|------|
| **变量声明** | `var count = 0;` | `const count = 0;` / `let index = 0;` | 增量代码中全面禁用 `var`，优先 `const`，需要重新赋值时用 `let` |
| **箭头函数** | `arr.map(function(x) { return x * 2; })` | `arr.map(x => x * 2)` | 简单回调、数组方法、纯函数优先使用箭头函数 |
| **模板字符串** | `'Hello, ' + name + '!'` | `` `Hello, ${name}!` `` | 任何字符串拼接优先使用模板字符串 |
| **解构赋值** | `const name = user.name; const age = user.age;` | `const { name, age } = user;` | 对象/数组属性提取优先使用解构 |
| **默认参数** | `function greet(name) { name = name \|\| 'Guest'; }` | `function greet(name = 'Guest') {}` | 函数参数提供默认值 |
| **展开运算符** | `const copy = [].concat(arr);` | `const copy = [...arr];` | 数组/对象浅拷贝与合并优先使用 `...` |
| **对象简写** | `{ name: name, getName: getName }` | `{ name, getName }` | 属性名与变量名相同时使用简写 |
| **异步处理** | 多层回调嵌套 | `async/await` + `try/catch` | 异步逻辑优先使用 `async/await` |
| **数组方法** | `for (let i = 0; i < arr.length; i++) { ... }` | `arr.forEach/map/filter/reduce/find` | 数据遍历/转换优先使用声明式数组方法 |
| **模块化** | 全局变量、IIFE 暴露 | `import/export` | 项目构建支持的前提下，优先使用 ES Module |

### 例外情况

以下情况允许使用 ES5 语法或保留原有风格：

1. **存量代码**：本次未触碰的历史代码，保持原样
2. **需要 `this` 绑定**：构造函数、类方法、需要动态 `this` 的回调仍可使用 `function`
3. **兼容性要求**：目标运行环境不支持特定 ES6 语法，或项目 babel 配置未转译该特性
4. **框架/库约束**：MiniUI、jQuery 等库的特定 API 需要 `function` 回调
5. **团队既有约定**：项目内已有明确统一的旧风格文件，新增代码与其保持边界清晰

### 审查要点

- [ ] 增量代码中是否出现 `var` 声明？
- [ ] 增量代码中是否存在字符串 `+` 拼接？
- [ ] 增量代码中是否有多层回调嵌套？
- [ ] 增量代码中是否存在仅用于 push 的 `for` 循环？
- [ ] 增量代码中是否有可改为解构赋值的重复取值？
- [ ] 本次修改是否意外重构了无关的存量代码？

---

## 一、逻辑问题（Logic）

关注代码行为是否符合预期，是否存在隐形 bug。

### L1 — 空 catch 块静默吞错

**问题：** `catch (e) { }` 丢弃所有异常，线上问题无从排查。

- 🔴 严重影响排障
- 🟡 特定场景可接受（如非关键降级），但必须有注释说明原因

```javascript
// ❌ 静默吞错——线上白屏/数据异常无从排查
try {
  JSON.parse(rawData);
} catch (e) { }

// ❌ 只打 log 不处理——用户看到的是"操作失败"，没有重试/补救
try {
  await submitForm(data);
} catch (e) {
  console.log(e);
}

// ✅ 明确处理策略
try {
  JSON.parse(rawData);
} catch (e) {
  jkUtils.reportError({ message: '配置解析失败', rawData, error: e.message });
  return DEFAULT_CONFIG;
}
```

**检查要点：**
- [ ] 是否存在 `catch (e) { }` 空块？
- [ ] catch 块是否只是 `console.log` 而无用户提示/降级/上报？
- [ ] 如确需忽略，是否有 `// 可忽略：原因是...` 注释？

---

### L2 — 比较运算符混用（== / ===）

**问题：** `==` 在 JS 中触发隐式类型转换，`null == undefined`、`0 == ''`、`' \t\r\n ' == 0` 等模棱两可的结果。

- 🔴 涉及 `null`/`undefined` 判断时
- 🟡 非关键路径

```javascript
// ❌ 模棱两可
if (result == null) { }       // null == undefined → true，但意图不明
if (items.length == 0) { }    // 应显式 === 0
if (status == '1') { }        // 数字字符串混用

// ✅ 意图清晰
if (result === null || result === undefined) { }
// 或简写（当 null/undefined 等价时）
if (result == null) { /* 等价于 result === null || result === undefined */ }

if (items.length === 0) { }
if (String(status) === '1') { }
```

> **例外：** `x == null` 是 `x === null || x === undefined` 的惯用简写，在明确意图时可接受。

**检查要点：**
- [ ] 非 null-check 场景是否用了 `==`？
- [ ] 数字与字符串之间是否用了 `==`？
- [ ] 布尔值是否与数字/字符串混用 `==`？

---

### L3 — 条件判断中的赋值

**问题：** `if (x = getValue())` 将赋值误写为判断，多数情况下是笔误。

- 🔴 大概率是 bug

```javascript
// ❌ 赋值而非判断
if (result = ajaxData.data) { doSomething(result); }

// ✅ 明确意图：抽离赋值
const result = ajaxData.data;
if (result) { doSomething(result); }
```

**检查要点：**
- [ ] `if`/`while`/`for` 条件中是否有 `=` 赋值？

---

### L4 — Switch/Case 缺少 default / 遗漏 break

**问题：** 缺少 `default` 分支和 `break`，新枚举值加入后行为不可控。

- 🔴 缺少 break（fall-through 非意图时）
- 🟡 缺少 default

```javascript
// ❌ 无 default —— 新枚举值无匹配时静默跳过
switch (actionType) {
  case 'approve': return handleApprove();
  case 'reject':  return handleReject();
}

// ❌ 遗漏 break —— fall-through bug
switch (status) {
  case 1: doA();   // ← 缺少 break!
  case 2: doB(); break;
}

// ✅ 完整防御
switch (actionType) {
  case 'approve': return handleApprove();
  case 'reject':  return handleReject();
  default:
    console.warn(`未知 actionType: ${actionType}`);
    return handleUnknown();
}
```

**检查要点：**
- [ ] switch 是否有 `default` 分支？
- [ ] 每个 case 是否有 `break`/`return`（除非故意 fall-through 并注释）？

---

### L5 — 魔法数字/魔法字符串

**问题：** 散落在代码中的字面量，含义不明，多处修改极易遗漏。

- 🟡 影响可维护性
- 🔵 少于 3 处使用可接受

```javascript
// ❌ 魔法数字/字符串散落各处
if (order.status === 3) { /* 3 是什么？ */ }
if (el.offsetWidth > 1366) { /* 1366？ */ }
jkUtils.jkAjax({ sp: 'oms-order-service', ... });

// ✅ 语义化常量
const ORDER_STATUS = { PENDING: 1, APPROVED: 2, REJECTED: 3 };
const BREAKPOINT_MIN_WIDTH = 1366;
const SERVICE_PROVIDER = { ORDER: 'oms-order-service' };

if (order.status === ORDER_STATUS.REJECTED) { }
if (el.offsetWidth > BREAKPOINT_MIN_WIDTH) { }
jkUtils.jkAjax({ sp: SERVICE_PROVIDER.ORDER, ... });
```

**检查要点：**
- [ ] 字面数字（非 0/1）是否散落多处？
- [ ] 字符串 key（如服务名、状态码）是否硬编码？
- [ ] 是否已定义对应的 enum/constant？

---

### L6 — 布尔陷阱（Boolean Trap）

**问题：** `doSomething(data, true, false)` —— 调用方看到 `true/false` 无法理解含义。

- 🔵 可读性建议

```javascript
// ❌ 布尔陷阱
function saveOrder(order, isAsync, skipValidation) { }
saveOrder(order, true, false);  // true/false 什么含义？

// ✅ 选项对象
function saveOrder(order, { isAsync = false, skipValidation = false } = {}) { }
saveOrder(order, { isAsync: true });

// ✅ 或拆分为独立函数
function saveOrderAsync(order) { return saveOrder(order, { isAsync: true }); }
```

**检查要点：**
- [ ] 函数是否有 2+ 个布尔参数？
- [ ] 调用方 `fn(x, true, false)` 是否可改为选项对象？

---

### L7 — 异步循环中的闭包陷阱

**问题：** `for` 循环中用 `var` 声明循环变量，异步回调内捕获的是最终值。

- 🔴 导致所有回调拿到相同值

```javascript
// ❌ 闭包陷阱 —— 所有回调拿到的 i 都是 arr.length
for (var i = 0; i < arr.length; i++) {
  setTimeout(() => console.log(arr[i]), 100);
}

// ✅ let 块级作用域
for (let i = 0; i < arr.length; i++) {
  setTimeout(() => console.log(arr[i]), 100);
}

// ✅ forEach 天然隔离
arr.forEach((item, i) => {
  setTimeout(() => console.log(item), 100);
});
```

**检查要点：**
- [ ] 循环中是否有 `var i` 配合异步操作？
- [ ] 定时器/Promise/AJAX 回调中是否引用了循环变量？

---

### L8 — 变量声明规范（const/let 禁 var）

**问题：** 使用 `var` 声明变量，导致作用域泄漏和潜在 bug。ES6+ 项目应全面使用 `const`/`let`。

- 🔴 增量代码中出现 `var`
- 🟡 存量代码新增行仍用 `var`

```javascript
// ❌ var 作用域泄漏
var count = 0;
var name = 'test';
if (true) {
  var count = 1;  // 覆盖了外层的 count!
}

// ✅ const 优先
const MAX_RETRY = 3;          // 不重新赋值 → const
let currentRetry = 0;         // 需要重新赋值 → let
const name = 'test';          // 不重新赋值 → const
```

**检查要点：**
- [ ] 增量代码是否出现 `var`？
- [ ] 声明后不再重新赋值的是否用了 `const`？
- [ ] 需要重新赋值的是否用了 `let`？

---

## 二、健壮性问题（Robustness）

关注代码在边界条件、异常输入下的表现。

### R1 — 深层属性访问缺少空值保护

**问题：** `a.b.c` 在 b 为 null 时抛出 `TypeError`，页面白屏。

- 🔴 外部数据（接口返回、用户输入）必须有保护
- 🟡 内部可控数据

```javascript
// ❌ 深层无保护访问
const city = order.customer.address.city;          // 任一中间节点为 null 即崩溃
const hasGoods = data.goodsList.length > 0;        // goodsList 可能是 null

// ✅ 逐层保护（可选链 + 空值合并）
const city = order?.customer?.address?.city ?? '';
const hasGoods = (data.goodsList?.length ?? 0) > 0;

// ✅ 深层访问提取工具函数
const get = (obj, path, defaultValue) =>
  path.split('.').reduce((acc, key) => acc?.[key], obj) ?? defaultValue;
const city = get(order, 'customer.address.city', '');
```

**检查要点：**
- [ ] 回调函数参数（`function(item)`）的属性访问是否用了 `?.`？
- [ ] 来自 AJAX 响应的数据是否做了 `?.` 保护？
- [ ] 用户输入/URL 参数是否做了空值防御？
- [ ] `mini.get()` 返回值是否判空？
- [ ] 嵌套对象访问（`a.b.c`）中间节点是否可能为 null？

---

### R2 — Promise 未处理 rejection

**问题：** 未 catch 的 Promise rejection 在部分环境下静默，部分环境 crash。

- 🔴 必然导致未捕获异常

```javascript
// ❌ Promise 无 catch
async function loadData() {
  const data = await fetchOrder(id);  // reject 时谁处理？
  return data;
}

// ❌ Promise.all 任一 reject 即全部失败，无降级
const [orders, goods] = await Promise.all([fetchOrders(), fetchGoods()]);

// ✅ await 必须 try/catch 包裹
async function loadData() {
  try {
    const data = await fetchOrder(id);
    return data;
  } catch (e) {
    jkUtils.reportError(e);
    showError('订单加载失败，请重试');
    return null;
  }
}

// ✅ Promise.allSettled 允许部分失败
const results = await Promise.allSettled([fetchOrders(), fetchGoods()]);
const orders = results[0].status === 'fulfilled' ? results[0].value : [];
const goods  = results[1].status === 'fulfilled' ? results[1].value : [];
```

**检查要点：**
- [ ] 每个 `await` 是否在 `try/catch` 内？
- [ ] `.then()` 是否配对了 `.catch()`？
- [ ] `Promise.all` 是否应用 `Promise.allSettled` 允许降级？

---

### R3 — JSON.parse 未防护

**问题：** `JSON.parse` 遇到非法 JSON 直接抛异常，常见于 `localStorage` 读取或接口异常返回。

- 🔴 解析任何非受控来源的 JSON

```javascript
// ❌ 直接 parse
const config = JSON.parse(localStorage.getItem('userConfig'));
const data = JSON.parse(responseText);

// ✅ 安全 parse
function safeJsonParse(str, fallback = null) {
  if (!str || typeof str !== 'string') return fallback;
  try { return JSON.parse(str); }
  catch (e) { return fallback; }
}
const config = safeJsonParse(localStorage.getItem('userConfig'), {});
```

**检查要点：**
- [ ] `JSON.parse(x)` 中 x 的来源是否可控？
- [ ] 是否有对 `localStorage`、URL 参数、接口返回的 JSON 解析做防护？

---

### R4 — 数组操作未检查边界

**问题：** `arr[0]`、`arr[arr.length - 1]` 在空数组时返回 `undefined`，后续 `.xxx` 访问即崩溃。

- 🔴 处理外部数据时

```javascript
// ❌ 未判断空数组
const firstOrder = orders[0];           // undefined on empty
const name = firstOrder.customerName;   // 💥 TypeError

// ✅ 防御式访问
const firstOrder = orders?.[0];
const name = firstOrder?.customerName ?? '';

// ✅ 解构 + 默认值
const [firstOrder = {}] = orders || [];
```

**检查要点：**
- [ ] 数组索引访问前是否判断 `length > 0`？
- [ ] 解构数组时是否给了默认值？

---

### R5 — 事件监听器内存泄漏（on ↔ un 配对）

**问题：** MiniUI `on('click')` 绑定事件但未在组件销毁时 `un('click', handler)`，导致监听器持续持有引用、内存泄漏。

- 🔴 必定导致内存泄漏
- 每次组件创建/销毁累积，长期运行页面越来越慢

```javascript
// ❌ 匿名函数无法解绑
btn.on('click', function() { doSomething(); });
// 组件销毁时无法清理引用

// ✅ 提取命名函数，返回 cleanup
const handleClick = function () {
  doSomething();
};
btn.on('click', handleClick);
// 组件销毁时
return function cleanup() {
  btn.un('click', handleClick);
};
```

**检查要点：**
- [ ] `.on('click', ...)` 是否配对了 `.un('click', handler)`？
- [ ] 绑定事件是否使用了匿名函数（导致无法解绑）？
- [ ] 组件/窗口 `destroy`/`hide` 时是否清理了监听器？
- [ ] `on('cellclick', ...)` / `on('selectionchanged', ...)` 等同理需要配对解绑？

---

### R6 — 定时器清理（setInterval / setTimeout 配对）

**问题：** `setInterval`/`setTimeout` 在组件/窗口销毁时未清除，回调继续执行访问已销毁的 DOM。

- 🔴 必定导致内存泄漏和潜在报错

```javascript
// ❌ 未清除定时器
const timer = setInterval(() => { refresh(); }, 5000);
// 组件销毁时 clearInterval 未调用

// ✅ 在组件销毁时清理
const timer = setInterval(() => { refresh(); }, 5000);
// 组件销毁时
return function cleanup() {
  clearInterval(timer);
};
```

**检查要点：**
- [ ] `setInterval` 是否配对了 `clearInterval`？
- [ ] `setTimeout` 是否配对了 `clearTimeout`（仅当需要中途取消时）？
- [ ] 定时器回调是否在 `destroy`/`hide` 时清除？

---

### R7 — 正则表达式全局标志陷阱

**问题：** 带 `g` 标志的正则对象有 `lastIndex` 状态，循环/多次调用时交替 true/false。

- 🔴 导致偶现 bug，极难排查

```javascript
// ❌ g 标志的 lastIndex 陷阱
const re = /^[a-z]+$/g;
re.test('abc');  // true，lastIndex = 3
re.test('abc');  // false！lastIndex 从 3 开始
re.test('abc');  // true（lastIndex 重置）

// ✅ 每次新建，或不用 g
const isValid = (s) => /^[a-z]+$/.test(s);  // 去掉 g，每次都从头匹配
```

**检查要点：**
- [ ] 带 `/g` 的 RegExp 是否被多次 `.test()` 调用？
- [ ] 带 `/g` 的 RegExp 是否应在每次使用前重置 `.lastIndex = 0`？

---

### R8 — 嵌套循环 O(n²) 性能（Map/Set 降维）

**问题：** `filter`/`map`/`forEach` 内部嵌套 `.find`/`.some` 线性搜索，复杂度 O(n²)。数据量大时页面卡顿。

- 🔴 数据量 > 100 时影响明显
- 🟡 小数据量视情况

```javascript
// ❌ O(n²) — 每次 filter 都遍历 failData
rows.filter(row => !failData.some(fail => fail.id === row.id));

// ❌ O(n²) — 每次 map 都 find sourceRows
failData.map(fail => sourceRows.find(r => r.id === fail.id));

// ❌ O(n²) — 每次 forEach 都 find rows
failData.forEach(fail => rows.find(r => r.id === fail.id));

// ✅ O(n) — 预建 Set/Map
const failIdSet = new Set(failData.map(f => String(f.businessId)));
return rows.filter(row => !failIdSet.has(String(row.invoiceId)));

const rowMap = new Map(sourceRows.map(r => [String(r.invoiceId), r]));
return failData.map(fail => rowMap.get(String(fail.businessId)));

const rowMap = new Map(rows.map(r => [String(r.invoiceId), r]));
failData.forEach(fail => {
  const row = rowMap.get(String(fail.businessId));
  // 处理逻辑...
});
```

**检查要点：**
- [ ] 循环内是否有 `.find()` 或 `.some()` 调用？
- [ ] `filter` 回调内是否有遍历另一个数组？
- [ ] `map` 回调内是否有搜索另一个数组？
- [ ] 能否用 `Map`/`Set` 预先建索引？

---

### R9 — `mini.parse()` 未限定范围（全页扫描性能）

**问题：** `mini.parse()` 无参调用会扫描整个 DOM 树，而实际需要的通常只是新注入的一小片控件，全扫是浪费。

- 🟡 弹窗/对话框内动态注入控件时
- 🟡 页面局部刷新后重新解析时

```javascript
// ❌ 全页扫描——每次都重新解析整个页面的控件
mini.showMessageBox(content);
mini.parse();

// ✅ 限定范围——给目标容器加 ID，仅解析该子树
// HTML 中用 <div id='targetRoot'> 包裹需要解析的内容
mini.showMessageBox(content);
mini.parse('targetRoot');  // mini.byId → document.getElementById('targetRoot') → 仅解析该子树
```

> `mini.parse(str)` 接受字符串 ID：底层 `mini.byId` → `document.getElementById(id)` 获取 DOM 元素，`mini._doParse(el)` 仅解析该元素子树。内部已含 `!el` 时 fallback 到 `document.body` 的兜底逻辑。

**检查要点：**
- [ ] 每个 `mini.parse()` 调用是否可以用容器 ID 限定范围？
- [ ] 目标 HTML 是否有根容器 ID 可供 `mini.parse('id')` 定位？
- [ ] 无参调用时，是否实际只需解析页面的一小部分？

---

### R10 — `mini.get()` 返回值未判空

**问题：** `mini.get(id)` 在组件未渲染或 ID 不存在时返回 `null`/`undefined`，直接 `.getValue()` 抛 TypeError。

- 🔴 弹窗/对话框内动态创建的组件
- 🟡 页面初始化不确定时

```javascript
// ❌ 直接链式调用
const val = mini.get('isIgnoreAfterStart').getValue();

// ✅ 可选链 + 默认值
const val = mini.get('isIgnoreAfterStart')?.getValue() || 0;
```

**检查要点：**
- [ ] `mini.get(id).xxx()` 是否加了 `?.` 判空？
- [ ] 返回值是否给了合理的默认值？

## 三、可读性问题（Readability）

关注代码是否易于理解、维护和交接。

### C1 — 函数过长 / 圈复杂度过高

**问题：** 单函数 > 50 行，嵌套深度 > 4，条件分支 > 5 → 难以理解和测试。

- 🟡 超过 50 行
- 🔴 超过 100 行

```javascript
// ❌ 巨型函数——加载+渲染+事件绑定混在一起
function initPage() {
  // 加载数据...
  // 渲染表格...
  // 绑定事件...
  // 校验逻辑...
  // 导出逻辑...（全部挤在 initPage）
}

// ✅ 职责拆分
function initPage() {
  const state = createPageState();
  bindEvents(state);
  loadAndRender(state);
}
function createPageState() { /* ... */ }
function bindEvents(state) { /* ... */ }
function loadAndRender(state) { /* ... */ }
```

**检查要点：**
- [ ] 是否有 > 100 行的函数？
- [ ] 一个函数是否做了 3+ 件不同的事？
- [ ] 嵌套 if-else 是否 > 3 层？

---

### C2 — 嵌套三元表达式

**问题：** `a ? b : c ? d : e` 强迫读者脑编译，极易误解优先级。

- 🔴 嵌套三元

```javascript
// ❌ 嵌套三元
const label = isNew ? '新建' : isEdit ? '修改' : isCopy ? '复制' : '查看';

// ✅ if-else 或 lookup map
const LABEL_MAP = { new: '新建', edit: '修改', copy: '复制', view: '查看' };
const label = LABEL_MAP[mode] || '查看';

// ✅ 或提取函数
function getLabel(mode) {
  if (mode === 'new')  return '新建';
  if (mode === 'edit') return '修改';
  if (mode === 'copy') return '复制';
  return '查看';
}
```

**检查要点：**
- [ ] 三元表达式是否嵌套？
- [ ] 三元条件是否超过两个分支？

---

### C3 — 变量命名不精确

**问题：** `data`、`info`、`list`、`tmp`、`x` 等泛化命名不表达业务含义。

- 🟡 影响理解
- 🔵 上下文清晰时可接受

```javascript
// ❌ 泛化命名
const data = await fetchData();
const list = data.list.map(x => x.id);
const tmp = list.filter(x => x > 0);

// ✅ 业务语义命名
const orderResponse = await fetchOrderList();
const orderIds = orderResponse.list.map(order => order.id);
const validOrderIds = orderIds.filter(id => id > 0);
```

**检查要点：**
- [ ] 是否有 `data`/`info`/`list`/`tmp`/`obj`/`x` 等泛化变量名？
- [ ] 变量名是否表达了"是什么"，而不仅仅是"是什么类型"？
- [ ] 布尔变量是否用了 `is`/`has`/`can`/`should` 前缀？

---

### C4 — 注释与代码不一致 / 过期注释

**问题：** 代码改了但注释没更新，误导后来者。

- 🟡 误导性注释比没注释更糟

```javascript
// ❌ 过期注释
// 获取订单列表（每月1号缓存刷新）
async function getOrderList(page, size) {
  // 实际改为实时查询，但注释仍说"缓存"
}
```

**检查要点：**
- [ ] 注释是否与代码逻辑一致？
- [ ] 注释的日期/版本信息是否已过时？
- [ ] 是否有"待完成 TODO"超过 3 个月？

---

### C5 — 重复代码（Copy-Paste）

**问题：** 相同/相似逻辑出现在 2+ 处，修改时极易遗漏。

- 🟡 3 处以上 → 影响维护
- 🔴 5 处以上

```javascript
// ❌ 重复的格式化逻辑
const date1 = String(d.getFullYear()) + '-' + String(d.getMonth()+1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0');
const date2 = String(t.getFullYear()) + '-' + String(t.getMonth()+1).padStart(2,'0') + '-' + String(t.getDate()).padStart(2,'0');

// ✅ 提取公用函数
function formatDate(d) {
  return [d.getFullYear(), String(d.getMonth()+1).padStart(2,'0'), String(d.getDate()).padStart(2,'0')].join('-');
}
```

**检查要点：**
- [ ] 是否存在 5+ 行几乎完全相同的代码块？
- [ ] 是否有多处相同的错误处理/校验/转换逻辑？
- [ ] "改了 A 没改 B" 是否是一个风险点？

---

### C6 — 未使用参数

**问题：** 事件处理函数声明了未使用的参数，产生 lint warning，且误导阅读者以为会用到。

- 🔵 风格建议

```javascript
// ❌ e 从未使用
btn.on('click', function (e) {
  doSomething();
});

// ✅ 移除未使用参数
btn.on('click', function () {
  doSomething();
});
```

**检查要点：**
- [ ] 事件回调参数 `e`/`event` 是否被实际使用？
- [ ] 未使用的函数参数是否已移除？

---

## 四、设计模式（Design Patterns）

用经典模式消除复杂条件分支、降低耦合、提升扩展性。

### D1 — 策略模式替代 if-else 链 / switch

**问题：** 长的 if-else 链和 switch 违反开闭原则，新增分支需修改原函数。

- 🔴 分支 > 5 个
- 🟡 分支 3-5 个且业务会持续扩展

```javascript
// ❌ if-else 链——新增计费方式要改这里
function calcFee(type, amount) {
  if (type === 'fixed')       return 10;
  else if (type === 'percent') return amount * 0.05;
  else if (type === 'tiered')  return amount > 1000 ? amount * 0.03 : amount * 0.05;
  // 加一种？继续堆 else if...
}

// ✅ 策略模式——新增只需加一个 key
const feeStrategies = {
  fixed:   (amount) => 10,
  percent: (amount) => amount * 0.05,
  tiered:  (amount) => amount > 1000 ? amount * 0.03 : amount * 0.05,
};
function calcFee(type, amount) {
  const strategy = feeStrategies[type];
  if (!strategy) throw new Error(`未知计费类型: ${type}`);
  return strategy(amount);
}
```

**检查要点：**
- [ ] if-else 链是否 > 5 个分支？
- [ ] switch 的分支是否会持续增加？
- [ ] 是否可以用 Map/对象字面量替代？

---

### D2 — 责任链模式处理多步骤校验/审批

**问题：** 复杂的校验逻辑写成嵌套 if-else，新增校验规则困难。

```javascript
// ❌ 嵌套校验
function validateOrder(order) {
  if (!order.customerId) return '缺少客户';
  if (!order.goodsList || order.goodsList.length === 0) return '缺少货品';
  if (order.totalAmount <= 0) return '金额无效';
  // 新增校验 → 加一行
}

// ✅ 责任链：每个 validator 独立，可复用可组合
const validators = [
  (o) => !o.customerId && '缺少客户',
  (o) => (!o.goodsList?.length) && '缺少货品',
  (o) => o.totalAmount <= 0 && '金额无效',
];
function validateOrder(order) {
  for (const fn of validators) {
    const error = fn(order);
    if (error) return error;
  }
  return null;
}
// 新增校验 → validators.push(fn)，主流程不动
```

**检查要点：**
- [ ] 校验/处理流程是否有 3+ 步骤？
- [ ] 步骤之间是否独立（有清晰的输入输出）？
- [ ] 是否适合用管道/责任链组合？

---

### D3 — 发布-订阅模式解耦跨模块通信

**问题：** 模块 A 直接调用模块 B 的函数，强耦合导致互相引用、无法独立测试。

- 🟡 跨模块调用

```javascript
// ❌ 强耦合——omsUtils 直接依赖 quotation_config
const quotationConfig = omsUtils.getQuotationConfig();
quotationConfig.refreshGrid();

// ✅ 发布-订阅解耦
// 模块 A：发布事件
jkUtils.emit('order:statusChanged', { orderId, newStatus });
// 模块 B：订阅事件
jkUtils.on('order:statusChanged', ({ orderId, newStatus }) => {
  if (this.currentOrderId === orderId) this.refresh();
});
```

**检查要点：**
- [ ] 是否有跨模块的直接函数调用？
- [ ] 一处状态变更是否需要通知多个模块？
- [ ] 是否适合用 event bus 解耦？

---

### D4 — 单例模式管理全局状态

**问题：** 全局变量散落各处，无统一入口，状态变更不可追踪。

```javascript
// ❌ 散落的全局状态
var currentOrderId = null;
var isEditing = false;
// 任何地方都能随意改，排查困难

// ✅ 单例模块管理状态
const PageState = (function() {
  let _orderId = null;
  let _editing = false;
  return {
    get orderId() { return _orderId; },
    set orderId(val) {
      _orderId = val;
      jkUtils.emit('pageState:orderIdChanged', val);
    },
    get isEditing() { return _editing; },
    set isEditing(val) { _editing = val; },
  };
})();
```

**检查要点：**
- [ ] 是否有模块级别的 `var xxx = null` 全局变量？
- [ ] 该状态的读写是否散落在 3+ 处？
- [ ] 是否适合封装为带 getter/setter 的单例？

---

### D5 — 工厂模式统一对象创建

**问题：** 多处 `new` + 散落的初始化逻辑，构造函数参数列表膨胀。

```javascript
// ❌ 散落的列配置创建——结构不统一
var col1 = { field: 'id', header: 'ID', width: 80 };
var col2 = { field: 'name', header: '名称', width: 120, allowSort: true };
// 缺了属性？配错字段名？——靠人工核对

// ✅ 工厂函数保证一致性和默认值
function createColumn(config) {
  return {
    field:      config.field,
    header:     config.header,
    width:      config.width   || 100,
    allowSort:  config.allowSort || false,
    align:      config.align   || 'left',
    sortType:   config.sortType || null,
  };
}
const col1 = createColumn({ field: 'id', header: 'ID', width: 80 });
const col2 = createColumn({ field: 'name', header: '名称', width: 120, allowSort: true });
```

**检查要点：**
- [ ] 是否有 3+ 处相似结构的对象字面量创建？
- [ ] 对象结构是否缺少统一的默认值？
- [ ] 是否适合用工厂函数封装？

---

## 五、函数式编程（Functional Programming）

用 FP 思维消除副作用、降低复杂度、提升可测试性。

### F1 — 纯函数 vs 副作用函数分离

**问题：** 数据处理混入 DOM 操作、AJAX 调用、全局状态修改，无法独立测试和复用。

- 🔴 核心业务逻辑不应有副作用
- 🟡 通用工具函数

```javascript
// ❌ 计算 + 渲染 + 副作用混在一起
function processOrders(orders) {
  const validOrders = orders.filter(o => o.amount > 0);
  mini.get('grid').setData(validOrders);        // DOM 副作用
  localStorage.setItem('lastCount', validOrders.length);  // storage 副作用
  updateBadge(validOrders.length);              // 全局状态副作用
  return validOrders;
}

// ✅ 纯函数：只做数据变换，可测试可复用
function filterValidOrders(orders) {
  return orders.filter(o => o.amount > 0);
}

// 副作用集中在调用层
function processOrders(orders) {
  const validOrders = filterValidOrders(orders);
  mini.get('grid')?.setData(validOrders);
  localStorage.setItem('lastCount', validOrders.length);
  updateBadge(validOrders.length);
}
```

**检查要点：**
- [ ] 函数是否同时做了"计算"和"副作用"？
- [ ] 数据处理函数是否可以提取为纯函数？
- [ ] 纯函数部分是否可以单独测试？

---

### F2 — map/filter/reduce 替代命令式循环

**问题：** for 循环声明临时数组 + push，代码啰嗦且意图不明确。

- 🔵 风格建议

```javascript
// ❌ 命令式：意图隐藏在循环体中
const validIds = [];
for (let i = 0; i < orders.length; i++) {
  if (orders[i].status === 1) {
    validIds.push(orders[i].id);
  }
}

// ✅ 声明式：读代码即读意图
const validIds = orders
  .filter(o => o.status === 1)
  .map(o => o.id);
```

**检查要点：**
- [ ] for 循环是否只是 filter + push / map + push？
- [ ] 是否可以用链式调用表达数据流？

---

### F3 — 不可变数据（避免直接修改入参）

**问题：** 直接修改传入的对象/数组，导致调用方引用也被改变，产生非预期的副作用。

- 🔴 修改共享对象

```javascript
// ❌ 直接修改入参——调用方的 order 也被改了！
function formatOrder(order) {
  order.statusName = STATUS_MAP[order.status];  // 修改原对象
  order.createTime = new Date(order.createTime).toLocaleString();
  return order;
}

// ✅ 返回新对象
function formatOrder(order) {
  return {
    ...order,
    statusName: STATUS_MAP[order.status],
    createTime: new Date(order.createTime).toLocaleString(),
  };
}
```

**检查要点：**
- [ ] 函数内是否有 `obj.xxx = yyy` 修改参数属性？
- [ ] 数组是否有 `push`/`splice`/`sort`（会修改原数组）？
- [ ] 是否应改为返回新对象/新数组？

---

### F4 — 提前返回（Guard Clause）减少嵌套

**问题：** 多条件判断嵌套成金字塔，阅读理解困难。

- 🔵 风格建议

```javascript
// ❌ 嵌套金字塔
function getDiscount(order) {
  if (order) {
    if (order.customer) {
      if (order.customer.level) {
        return DISCOUNT_MAP[order.customer.level] || 0;
      }
    }
  }
  return 0;
}

// ✅ 提前返回，flat is better than nested
function getDiscount(order) {
  if (!order?.customer?.level) return 0;
  return DISCOUNT_MAP[order.customer.level] || 0;
}
```

**检查要点：**
- [ ] 条件判断是否嵌套 > 3 层？
- [ ] 是否可以用提前返回展开？

---

### F5 — 函数组合（Compose / Pipe）

**问题：** 多步数据变换写成临时变量赋值链，中间变量污染作用域。

```javascript
// ❌ 中间变量污染作用域
const raw = orders.filter(o => o.status === 1);
const withAmount = raw.map(o => ({ ...o, total: o.price * o.qty }));
const sorted = withAmount.sort((a, b) => b.total - a.total);

// ✅ 管道组合——数据流清晰且无中间变量泄漏
const pipe = (...fns) => (x) => fns.reduce((v, f) => f(v), x);
const processOrders = pipe(
  (orders) => orders.filter(o => o.status === 1),
  (orders) => orders.map(o => ({ ...o, total: o.price * o.qty })),
  (orders) => orders.sort((a, b) => b.total - a.total),
);
const result = processOrders(orders);
```

**检查要点：**
- [ ] 是否有多余的中间变量仅用于数据传递？
- [ ] 数据变换流是否适合用管道/组合表达？

---

### F6 — 柯里化与部分应用（谨慎使用）

**问题：** 某些函数调用时部分参数总是相同的，每次都传参啰嗦。

- 🔵 风格建议，团队共识为准

```javascript
// ❌ 重复传相同前缀参数
jkUtils.jkAjax({ sp: 'oms-order-service', sv: 'getOrderList', page: 1 });
jkUtils.jkAjax({ sp: 'oms-order-service', sv: 'getOrderDetail', orderId: 123 });

// ✅ 部分应用消除重复
const orderApi = (sv) => (params) => jkUtils.jkAjax({ sp: 'oms-order-service', sv, ...params });
const getOrderList = orderApi('getOrderList');
const getOrderDetail = orderApi('getOrderDetail');

getOrderList({ page: 1 });
getOrderDetail({ orderId: 123 });
```

> ⚠️ 柯里化在团队不熟悉 FP 时可能降低可读性，仅在参数高度重复的场景使用。

---

## 审查报告模板

审查完成后，按以下结构输出报告：

```markdown
## 📋 代码审查报告

**文件：** `path/to/file.js`
**审查范围：** 行 X–Y / 全文
**审查时间：** YYYY-MM-DD

### 🔴 严重问题（必须修复）
| # | 行号 | 类别 | 问题 | 修复建议 |
|---|------|------|------|---------|
| 1 | L42  | R1 | goodsList 未做空值保护 | `data.goodsList?.length ?? 0` |

### 🟡 警告（建议修复）
| # | 行号 | 类别 | 问题 | 修复建议 |
|---|------|------|------|---------|

### 🔵 建议（可选优化）
| # | 行号 | 类别 | 问题 | 修复建议 |
|---|------|------|------|---------|

### 📊 统计
- 总问题数：N
- 🔴严重：X 🟡警告：Y 🔵建议：Z
- 代码行数：L
- 每百行问题密度：N/L*100

> ⚠️ **增量代码 ES6 必查项**（审查增量代码时必须在报告中覆盖）：
> - [ ] 是否出现 `var` 声明？
> - [ ] 是否存在字符串 `+` 拼接？
> - [ ] 是否有多层回调嵌套？
> - [ ] 是否有可改为 `map`/`filter` 的 `for` 循环 push？
> - [ ] 是否有可改为解构赋值的重复 `obj.xxx` 取值？
> - [ ] 是否意外重构了无关的存量代码？
```

---

## HTML 报告输出规范

当用户要求生成 HTML 格式的代码审查报告时，必须将 HTML 文件保存到项目根目录下的 `.code-review` 文件夹中。

### 保存路径

```
DF.JackYun.Web.Common/.code-review/code_review_report_YYYYMMDD.html
```

- 目录：`d:\Project\DF.JackYun.Web.Common\.code-review`
- 文件名：`code_review_report_YYYYMMDD.html`
- `YYYYMMDD` 为当前日期，例如 `code_review_report_20260608.html`

### 文件内容要求

HTML 报告应包含以下模块：

1. **概览卡片**：已修复问题数、严重问题数、警告问题数、可选建议数
2. **已修复问题列表**：文件、类别、问题描述、修复方式
3. **剩余问题列表**：严重 / 警告 / 建议分级展示
4. **代码片段**：关键修复后的代码示例
5. **样式规范**：使用简洁的卡片式布局，颜色区分问题等级

### 注意事项

- 若 `.code-review` 目录不存在，自动创建
- 同一天多次生成报告时，使用相同日期文件名会覆盖旧报告；如需保留历史版本，可在文件名后追加序号
- 生成完成后，向用户报告文件的完整绝对路径

---

## 快速速查表

| 场景 | 检查项 |
|------|--------|
| AJAX 返回数据 | R1 空值保护 → R2 Promise catch → R3 JSON.parse |
| 事件绑定 | R5 on/un 配对 → C6 匿名函数→未使用参数 |
| 条件分支 > 5 | D1 策略模式 → L4 default 分支 → C1 函数过长 |
| 循环 + 搜索 | R8 嵌套循环 O(n²) → F2 map/filter 替代 for |
| 全局变量 | L8 var 声明 → D4 单例模式 → F1 副作用分离 |
| 修改入参 | F3 不可变数据 |
| 定时器 | R6 setInterval/clearInterval 配对 |
| 正则验证 | R7 g 标志陷阱 |
| 多步骤校验 | D2 责任链模式 |
| 跨模块调用 | D3 发布-订阅 |
| 临时变量链 | F5 函数组合 |
| **增量代码 ES6** | **禁 var → 箭头函数 → 模板字符串 → 解构 → async/await** |
| 字符串拼接 | 模板字符串 `` `Hello, ${name}!` `` |
| for 循环 push | map/filter/reduce 声明式替代 |
| 属性重复取值 | 解构赋值 `const { a, b } = obj;` |
| 多层回调嵌套 | async/await + try/catch |
| 对象创建散落 | D5 工厂模式统一创建 |
| mini.parse 全扫 | R9 缩小解析范围 → `mini.parse('containerId')` |
| mini.get 链式调用 | R10 `?.getValue() \|\| default` 判空 |

---

## 与其他 Skill 的分工

| Skill | 关注领域 |
|-------|---------|
| `jk-code-review`（本 skill） | **全维度**：逻辑 / 健壮性 / 可读性 / 设计模式 / 函数式编程 |
| `jk-grid-table-spec` | 表格 UI 组件规范 |
| `jk-window-popup` | JKWindow 弹窗样式规范 |
| `jk-mini-open-popup` | mini.open() 弹窗样式规范 |
| `jk-prompt-text-spec` | 提示文字规范 |
| `jk-static-css-first` | 样式优先静态 CSS，禁止 JS 直接改 element.style |
| `jk-dropdown-allow-set-value` | 下拉框输入行为规范 |
| `ui-spec-reviewer`（agent） | 吉客云 UI 交互设计规范全面审查 |

> **`jk-code-review-patterns` 已合并入本 skill（v2.0），无需单独调用。**
