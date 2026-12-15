---
name: jk-window-popup
description: JKWindow 弹窗样式规范。弹窗私有 CSS 通过 style 标签嵌入 body HTML，并规范 bodyStyle 内边距、标题栏、宽度档位、jk-portlet-footer 和业务模块前缀 ID。
---

## 规则

### 一、弹窗宽度规范

弹窗宽度有 5 档（在 `win.set()` 的 `width` 中设置），**仅适用于本次增量中新创建、此前不存在的弹窗**：

- 新增完整弹窗实例或新增弹窗功能时，按下表选择宽度。
- 修复、扩展存量弹窗时，不检查其现有宽度，不因本次修改的 diff 上下文出现 `width` 而报错，也不得仅为符合五档而顺带修改。
- 需求明确要求调整存量弹窗宽度时，按需求执行。

| 弹窗类型 | 宽度 |
|---------|------|
| 单列表格 / 简单配置表单 | **400px** |
| 图片 + 单列表格 | **600px** |
| 双列表格 | **860px** |
| 三列 / 数据列表 | **940px** |
| 流程类复杂表格 | **1150px** |

### 二、标题栏样式

所有 `JKControl.JKWindow` 弹窗的私有样式必须放在 `body` HTML 字符串开头的 `<style>` 标签内，与内容一起传给 `win.set()`；不得单独添加到所属页面或新建独立 CSS 文件。该 `<style>` 必须包含以弹窗 ID 限定的 `.mini-panel-header-inner` 规则，使标题栏 padding 与 body 区对齐。

```javascript
const body = `<style>
    #salesFeeExportSettingWin .mini-panel-header-inner {
        padding: 12px 8px 12px 20px;
    }
</style>
<div>...</div>`;
```

弹窗 `id` 选择器 + `.mini-panel-header-inner` 选择器确保只作用于该弹窗。

此规则仅适用于 `JKControl.JKWindow` 的同文档 `body` 字符串。`mini.open({ url })` 的内容位于独立 document，按 `jk-mini-open-popup` 的标题栏例外处理。

弹窗其他私有布局、标题、提示和控件覆盖样式也使用同一个 `<style>` 标签，并通过弹窗 ID 或当前业务私有类限定作用域。类名按实际业务定义，不照抄示例类名。

### 三、内边距：必须用 `bodyStyle`，不可在内容 div 写内联 padding

JKWindow 继承自 mini.Window，`bodyStyle` 是标准的 body 样式属性。

**❌ 错误写法：**
```javascript
const html = `<div style="padding-top: 20px;padding-right: 45px;">
                 ...
              </div>
              <div class="jk-portlet-footer background-grey">...</div>`;
win.set({
    width: 400,
    body: html
});
```

**✅ 正确写法：**
```javascript
const html = `<div>
                 ...
              </div>
              <div class="jk-portlet-footer background-grey">...</div>`;
win.set({
    width: 400,
    bodyStyle: 'padding: 14px 20px 60px 20px',
    body: html
});
```

### 四、标准内边距值

| 方位 | 标准值 | 说明 |
|------|--------|------|
| `padding-top` | **14px** | 标题栏下方到内容区 |
| `padding-left` | **20px** | 左侧留白 |
| `padding-right` | **20px** | 右侧留白 |
| `padding-bottom` | **60px** | 为底部按钮栏预留空间 |

这些值是 [全局弹窗规范](http://192.168.89.90/#/globalstyle/globalpopup/) 中标注的标准值。

### 五、底部按钮栏 `jk-portlet-footer`

下列按钮栏 CSS 是框架既有样式说明，不要在页面或独立 CSS 文件中重复添加；业务需要局部覆盖时，把覆盖规则写入弹窗 `body` HTML 的 `<style>`：
```css
.jk-portlet-footer {
    position: absolute;
    bottom: 0;
    left: 0;
    height: 34px;
    padding: 6px 0;
    width: 100%;
    text-align: center;
    z-index: 998;
}
```

- 绝对定位在底部，不占文档流
- 因此 `bodyStyle` 的 `padding-bottom: 60px` 就是为它预留的空间
- 按钮规范：
  - 新增弹窗：**保存并继续、保存、取消**（3 个）
  - 修改弹窗：**保存、取消**（2 个）
  - 查看详情：**复制、关闭** 或仅 **关闭**
  - 操作确认类：**确定、取消**

### 六、不要设固定高度

弹窗高度应由内容自动撑开，不设 `height`：

```javascript
// ✅ 正确
win.set({
    width: 400,
    bodyStyle: 'padding: 14px 20px 60px 20px',
    body: html
});

// ❌ 错误 - 固定高度会导致内容溢出或无谓空白
win.set({
    width: 400,
    height: 200,
    bodyStyle: 'padding: 14px 20px 60px 20px',
    body: html
});
```

### 七、弹窗 ID 命名

`win.set()` 的 `id` 属性统一使用 **业务模块前缀 + 功能描述 + `Win`**，避免不同模块间 ID 冲突：

```javascript
// ✅ 正确 - 包含业务模块前缀
{ id: 'salesFeeExportSettingWin' }  // 销售费用 - 导出设置

// ❌ 错误 - 太通用，容易冲突
{ id: 'exportSettingWin' }
{ id: 'settingWin' }  // 多个模块都有 settingWin
```

| 弹窗用途 | ID |
|---------|-----|
| 销售费用 - 分摊到货品 | `salesFeeAllotGoodsWin` |
| 销售费用 - 转核算设置 | `salesFeeCheckSettingWin` |
| 销售费用 - 编辑 | `salesFeeEditWin` |
| 销售费用 - 手动冲销 | `salesFeeManualChargeWin` |
| 销售费用 - 导出设置 | `salesFeeExportSettingWin` |
| 销售费用 - 归集设置 | `salesFeeCollectSettingWin` |

### 八、实际案例：导出设置弹窗

以销售费用查询的导出设置弹窗为例，完整实现代码：

```javascript
// === 2. 构造弹窗内容 ===
const getBody = function () {
    const html = `<style>
                    #salesFeeExportSettingWin .mini-panel-header-inner {
                        padding: 12px 8px 12px 20px;
                    }
                  </style>
                  <div style="font-size: 13px;">
                    <div>请设置需要导出的数据项：</div>
                    <div style="display: flex;justify-content:space-between;margin-top: 10px;padding-right: 45px;">
                        <span id="orderFeeData" class="jk-mini-checkbox" text="销售费用单" value=1 readOnly=true></span>
                        <span id="apportionedGoodsData" class="jk-mini-checkbox" text="分摊到货品明细" value=1 readOnly=true></span>
                        <span id="orderDetailData" class="jk-mini-checkbox" text="销售单明细" value=1></span>
                    </div>
                    <div style="margin-top: 15px;color: #6d6d6d">*销售单明细数据将导出为独立的表格页</div>
                  </div>
                  <div class="jk-portlet-footer background-grey">
                      <a id="btn_save" class="mini-button">确定</a>
                      <a id="btn_close" class="cancelbtn mini-button">取消</a>
                  </div>`;
    return html;
};

// === 3. 创建弹窗 ===
const win = new JKControl.JKWindow();
win.set({
    id: 'salesFeeExportSettingWin',
    title: '导出设置',
    width: 400,
    bodyStyle: 'padding: 14px 20px 60px 20px',
    body: getBody()
});
win.on('hide', function () {
    win.destroy();
});

// === 4. 绑定按钮事件 ===
const btnConfirm = mini.get('btn_save');
const batchCancel = mini.get('btn_close');

batchCancel.on('click', function () {
    win.hide();
});

btnConfirm.on('click', function () {
    // 处理保存逻辑...
    jkUtils.layer({ state: 'success', content: '保存成功' });
    win.hide();
});

win.show();
```

### 九、完整示例（通用）

```javascript
const html = `<style>
                #salesFeeExportSettingWin .mini-panel-header-inner {
                    padding: 12px 8px 12px 20px;
                }
              </style>
              <div>
                <div class="form-field">
                    <span class="jk-mini-checkbox" text="选项一" value="1"></span>
                </div>
                <div style="margin-top: 15px;color: #6d6d6d">*提示说明文字</div>
              </div>
              <div class="jk-portlet-footer background-grey">
                  <a id="btn_save" class="mini-button">${jkUtils.jki18n('oms_tip_0623', '确定')}</a>
                  <a id="btn_close" class="cancelbtn mini-button">${jkUtils.jki18n('oms_enum_onlieSendStatus_6', '取消')}</a>
              </div>`;

const win = new JKControl.JKWindow();
win.set({
    id: 'salesFeeExportSettingWin',
    title: '导出设置',
    width: 400,
    bodyStyle: 'padding: 14px 20px 60px 20px',
    body: html
});
win.on('hide', function () {
    win.destroy();
});
// ... 绑定按钮事件
win.show();
```

### 十、检查清单

- [ ] 若本次新增了此前不存在的弹窗，其宽度是否符合内容类型（400/600/860/940/1150px）？存量弹窗跳过此项。
- [ ] JKWindow 私有样式是否放在 `body` HTML 开头的 `<style>` 中，而不是页面或独立 CSS 文件？
- [ ] 内嵌 `<style>` 是否包含标题栏 `.mini-panel-header-inner` 的 `padding: 12px 8px 12px 20px`，并受弹窗 ID 约束？
- [ ] `padding` 写在 `bodyStyle` 上，而不是内容 div 的内联样式？
- [ ] `padding-bottom` 是否为 60px（为 footer 留空间）？
- [ ] 是否没有设固定 `height`？
- [ ] 弹窗 `id` 是否使用 **业务模块前缀 + 功能描述 + `Win`**？
- [ ] 内容 div 是否只用 `font-size` 等文本样式，不用 padding？
- [ ] 底部按钮数量是否符合弹窗类型（新增/修改/查看/确认）？
