---
name: jk-mini-open-popup
description: mini.open() 弹窗样式规范。内容页私有 CSS 通过 style 标签嵌入被加载 HTML，外层标题栏按跨 document 例外处理，并规范 .main-content、表单表格、设置按钮、底部按钮栏和 inputs-table 边距。
---

## 规则

### 一、mini.open() 弹窗与 JKWindow 弹窗的区别

弹窗分两种创建方式，样式控制方式完全不同：

| 维度 | `new JKControl.JKWindow()` | `mini.open({ url })` |
|---|---|---|
| 内容形式 | JS 字符串 `body` | **独立 HTML 页面**（`<body>` + CSS） |
| 间距控制 | `bodyStyle` 属性 | 独立 HTML 内的 `<style>`（`.main-content` 等） |
| 标题栏 | 与 body 同一 document，可由内嵌 CSS 调整 | 外层标题在父 document，内容页 CSS 无法控制 |
| 底部按钮 | 写在 body HTML 中 + 绝对定位 | 页面文档流中的按钮容器 |

> 本 skill 规范的是 **`mini.open()`** 弹窗。JKWindow 弹窗规范见 `jk-window-popup` skill。

内容页私有样式必须写在 `mini.open()` 所加载的独立 HTML 内的 `<style>` 标签中，不新建独立 CSS 文件。样式通过页面私有 ID 或当前业务私有类限定作用域，类名按实际业务定义，不照抄示例。

`mini.open({ url })` 的内容通常位于 iframe 的独立 document，内容页 `<style>` 不能跨 document 匹配父页面中的 `.mini-panel-header-inner`。因此不要把外层标题栏规则写入被加载 HTML；确需调整外层标题栏时，沿用调用方父页面已有的 mini.open 标题栏处理方式。这是 JKWindow“标题栏随 body 内嵌样式”规则的唯一例外。

### 二、内容页面结构

`mini.open()` 加载的页面应有完整结构：

```html
<body>
    <div class="main-content">
        <!-- 表单区域 -->
        <div id="xxxForm">...</div>

        <!-- 子表/表格区域 -->
        <div id="xxxContent" class="mini-fit">...</div>

        <!-- 底部操作栏 -->
        <div class="operation-group">...</div>

        <!-- 底部按钮栏 -->
        <div class="jk-portlet-footer jk-fix-footer background-grey">
            <a id="btnSave" class="large-button mini-button savebtn">保存</a>
            <a id="btnCancel" class="large-button mini-button cancelbtn">取消</a>
        </div>
    </div>
</body>
```

### 三、内容区容器 `.main-content`

`.main-content` 是弹窗内容的总容器，CSS 要点：

```html
<style>
    .main-content {
        width: calc(100% - 20px);
        height: calc(100% - 56px);
        padding-right: 20px;
        padding-top: 14px;
    }
</style>
```

| 属性 | 值 | 说明 |
|------|-----|------|
| `width` | `calc(100% - Npx)` | 收缩宽度，避免内容贴到弹窗内边框 |
| `padding-top` | **14px** | 标题栏下方到内容区的间距 |
| `padding-right` | **20px** | 右侧留白，与外层窗口边缘保持呼吸空间 |

**⚠️ 宽度与 padding-right 必须平衡：**

miniui 全局默认 `box-sizing: content-box`，此时元素总宽 = `width + padding`。  
当 `padding-right: 20px` 时，`width` 必须设为 `calc(100% - 20px)`，总宽才等于父容器 100%，否则出现水平滚动条：

```
width: calc(100% - 20px) + padding-right: 20px = 100% ✅
width: calc(100% - 14px) + padding-right: 20px = 100% + 6px ❌ 多出6px，产生滚动条
```

`height: calc(100% - 56px)` 为底部按钮栏（约 56px）预留垂直空间。按钮栏在文档流中，不绝对定位。

### 四、表单表格布局

弹窗内若有单据主表（表单字段表格），推荐结构：

```html
<div id="xxxForm">
    <div id="btnMainSetting" class="mini-button form-setting-btn">
        <i class="fa fa-gear setting-icon"></i>
    </div>
    <table id="xxxFormTable" class="inputs-table add-table" border="1">
    </table>
</div>
```

**要点：**

1. **设置按钮必须在 `<table>` 外部**，作为 `#xxxForm` 的直接子级。  
   ❌ `<table><div id="btnMainSetting">...</div></table>` 是非法 HTML，浏览器会移出 div 导致定位错乱。  
   ✅ `<div id="xxxForm"><div id="btnMainSetting">...</div><table>...</table></div>`

2. **按钮定位**在表单右下角：
   ```html
   <style>
       #xxxForm {
           position: relative;
           padding-right: 32px;   /* 等于按钮宽度，给按钮腾出空间 */
       }
       .form-setting-btn {
           position: absolute;
           bottom: 1px;
           right: 0;
           z-index: 9;
       }
       .form-setting-btn .setting-icon {
           font-size: 14px;
           color: #70828c;
           margin-right: 0;
       }
   </style>
   ```

   - 按钮宽 **32px**（`1px border + 10px padding + 14px icon + 10px padding + 1px border`）
   - `padding-right: 32px` 让表格内容不会被按钮遮挡
   - `bottom: 1px` 留一丝缝隙，不贴底

3. **表格覆盖共享样式**时用 id 选择器，避免影响其他表格：
   ```html
   <style>
       #xxxFormTable {
           margin-left: 20px;
       }
   </style>
   ```
   `.inputs-table` 在 `jk-miniui.css` 中定义 `margin: 0 18px 10px`，要改某个弹窗的表格边距时用 `#xxxFormTable` 覆盖，不要直接改 `.inputs-table`。

### 五、底部按钮栏

底部按钮使用 `jk-portlet-footer`：

```html
<div class="jk-portlet-footer jk-fix-footer background-grey">
    <a id="btnSave" class="large-button mini-button savebtn">保存</a>
    <a id="btnCancel" class="large-button mini-button cancelbtn">取消</a>
</div>
```

注意：
- 按钮栏在**文档流**中（不是绝对定位），因此 `.main-content` 的 `height: calc(100% - 56px)` 就是为了给它留空间
- 按钮规范同 JKWindow 弹窗：
  - 新增弹窗：**保存并继续、保存、取消**
  - 修改弹窗：**保存、取消**
  - 查看详情：**复制、关闭** 或仅 **关闭**

### 六、子表/货品表格区域

子表容器与表单之间用 splitter 分隔：

```html
<style>
    #goodsContent {
        padding: 0 0 0 20px;   /* 左侧与表单对齐 */
    }
</style>
```

`padding-left` 应与 `.main-content` 的视觉缩进保持一致。

### 七、检查清单

- [ ] 使用 `mini.open()` 还是 `JKWindow`？前者用本规范，后者用 `jk-window-popup`
- [ ] 内容页私有样式是否写在被加载 HTML 的 `<style>` 中，而不是独立 CSS 文件？
- [ ] 是否没有尝试用 iframe 内容页 `<style>` 控制父 document 的外层标题栏？
- [ ] `.main-content` 的 `width` 和 `padding-right` 是否平衡（`content-box` 下总宽不超 100%）？
- [ ] 设置按钮是否在 `<table>` 外部（作为父容器的直接子级）？
- [ ] 表单容器 `padding-right` 是否等于按钮宽度（约 32px）？
- [ ] 表格边距覆盖是否用 id 选择器（如 `#xxxFormTable`）而非全局 `.inputs-table`？
- [ ] 底部按钮栏在文档流中，`.main-content` 高度是否为其预留空间？
- [ ] 子表区域 `padding-left` 是否与表单视觉对齐？
