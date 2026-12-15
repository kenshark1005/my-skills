---
name: jk-static-css-first
description: 修改、修复或审查样式时使用。样式问题优先静态 CSS 或 class，禁止用 JS 直接改 element.style 打补丁；只有运行时才能确定的值才允许 JS 写入。
---

# 样式改动：静态 CSS 优先

AI 遇到样式问题，倾向用 JS 在运行时改 `element.style` 把问题「盖掉」，而不是去改样式表或调整选择器。这是修症状，会把时序、层叠、状态同步问题留给下一个人。

## 核心判据

**值在写代码时是已知的 → 静态 CSS；必须运行时才知道（实测尺寸、滚动位置、拖拽偏移）→ 才允许 JS。**

判断不了时问一句：**「这条样式为什么不能在样式表里表达？」** 答不出来，就回去改 CSS。

## 规则

### 一、默认写在 CSS 或 class 上

| ❌ 错误 | ✅ 正确 |
|---------|---------|
| `el.style.display = open ? 'block' : 'none'` | `el.classList.toggle('is-open', open)` |
| `el.style.color = '#ff0000'` | 加 class，或由 CSS 变量驱动 |
| `el.style.marginTop = '8px'` | 改样式表里的 `margin-top` |
| `el.style.visibility = 'hidden'` | `el.classList.add('is-hidden')` |

状态、可见性、颜色、间距、圆角、字号，全部属于 CSS 本职，不写进 JS。

### 二、允许 JS 写样式（白名单）

- **实测值**：`getBoundingClientRect()` 后算出的定位、尺寸
- **运行时偏移**：滚动位置、拖拽偏移、虚拟列表 `transform`
- **CSS 变量**：`el.style.setProperty('--x', v)`，值由 CSS 消费，允许
- **第三方组件强制内联**：组件只接受 style 对象传参时，在注释写明原因

### 三、禁止清单

- `setTimeout` / 轮询等布局完成后才改样式（时序补丁）
- 用 `el.style.display` 切状态
- 已知常量写进 `style` 属性
- 加 `!important` 压冲突（先查选择器层级）
- `el.setAttribute('style', ...)`、`el.style.cssText = ...`

### 四、与已有内联样式的关系

历史页面普遍使用 inline `style` 属性（见 `jk-prompt-text-spec` 的示例），这不算违规。**违规的是 JS 在运行时改样式**。新增样式优先落在样式表或 `<style>` 块；能给 class 就不写 inline。

## 违规扫描

```bash
# JS 直接赋值 element.style 属性
grep -rn "\.style\.[A-Za-z]\+\s*=" src/ --include=*.js | grep -v node_modules

# 整段覆盖 style / cssText
grep -rn "setAttribute(\s*['\"]style\|\.cssText\s*=" src/ --include=*.js | grep -v node_modules
```

扫描结果按「白名单」逐条判断，不直接判违规（例如 `setProperty` 写 CSS 变量应放行）。

## ESLint 兜底

本工作区未安装 ESLint 运行器（仅 `src/crm` 有配置文件）；接入 ESLint 的仓库加这条规则，先 `warn`，基线清理后升 `error`：

```js
// eslint no-restricted-syntax
'no-restricted-syntax': [
  'warn',
  {
    selector: 'AssignmentExpression > MemberExpression[object.property.name="style"]',
    message: '样式优先静态 CSS；只有运行时才能确定的值才允许改 element.style，并注释原因',
  },
  {
    selector: 'CallExpression[callee.property.name="setAttribute"][arguments.0.value="style"]',
    message: '样式优先静态 CSS；整段覆盖 style 属性前先说明为什么 CSS 表达不了',
  },
]
```

## 检查清单

- [ ] 样式是否落在 CSS 或 class 上，而不是 JS 运行时赋值？
- [ ] 是否新增了 `el.style.x = ...` / `cssText` / `setAttribute('style')`？
- [ ] 是否用 `setTimeout` 等布局完成再改样式？
- [ ] 状态切换是否用 class，而不是 `style.display`？
- [ ] 确需 JS 写样式的，原因是否写在注释里？

## 审查要点

- diff 里改样式却落在 `.js` → 问一句「为什么不是 CSS」
- 出现 `!important` → 先看选择器层级是否已经乱了
- 出现 `style.setProperty` 写 CSS 变量 → 放行
- 出现 `classList.toggle` / 属性选择器 / `:has()` 能表达的状态 → 要求改回 CSS
