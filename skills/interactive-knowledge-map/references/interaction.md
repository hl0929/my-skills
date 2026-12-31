# 交互实现（interaction）

全页只有三件事：**事件委托 + 一个 `<dialog>` + 一个 `stack`**，再加一个搜索。约 50 行 JS，无框架、无依赖。

## 1. DOM 约定

```html
<main> … 可点元素都带 data-key="…" … </main>
<dialog id="panel" aria-label="详情">
  <nav><button id="prev">← 上一级</button><button id="exit">回到总览　×</button></nav>
  <div id="content" tabindex="-1"></div>
</dialog>
```

- 主图里的 `<button data-key="g0">`、`.tile`、`.pill`、`.row` 都是原生 `<button>`，键盘 Tab 天然可达。
- 面板内容由 `pages[key]` 注入，**内部可以继续放 `data-key`**，所以下钻是递归的，不需要额外路由。
- `#content` 加 `tabindex="-1"` 才能用 `focus()` 把焦点搬进面板（否则键盘会留在背景上）。

## 2. 核心 JS

```js
const get = id => document.getElementById(id), panel = get('panel'), area = get('content'), stack = [];
const pages = { "g0":"…", "s0":"…", "all":"…" };   // 预渲染 HTML 字符串

function draw(){
  const d = stack[stack.length - 1];
  area.innerHTML = pages[d.key];
  get('prev').textContent = stack.length > 1 ? '← 上一级' : '← 总览';
  if (!panel.open) panel.showModal();
  const inp = area.querySelector('input');
  if (inp) {                       // 列表页：接搜索 + 初始化计数
    if (d.q) inp.value = d.q;
    inp.addEventListener('input', () => filterList(inp.value));
    filterList(inp.value || '');
  }
  area.focus({preventScroll:true});
  area.scrollTop = d.y;            // 回到上一级时恢复滚动位置
  if (inp && !d.q) inp.focus();
}

document.addEventListener('click', ev => {
  const el = ev.target.closest('[data-key]');
  if (!el) return;
  if (stack.length) {              // 离开当前页前存住滚动与搜索词
    const d = stack[stack.length - 1];
    d.y = area.scrollTop;
    d.q = area.querySelector('input')?.value;
  }
  stack.push({key: el.dataset.key, y: 0});
  draw();
});

get('exit').onclick = () => { stack.length = 0; panel.close(); };
get('prev').onclick = () => { stack.pop(); stack.length ? draw() : (stack.length = 0, panel.close()); };
panel.oncancel = ev => { ev.preventDefault(); stack.length = 0; panel.close(); };     // 拦原生 ESC，自己收尾
panel.onclick = ev => {                                                              // 点遮罩左侧关闭
  if (ev.target === panel && ev.clientX < panel.getBoundingClientRect().left) {
    stack.length = 0; panel.close();
  }
};
```

要点：
1. **状态放栈**：`{key, y, q}` 三项缺一不可——返回后滚动位置、搜索词、命中计数都要保持原样。
2. **`stack.length = 0` 不能忘**：直接 `panel.close()` 会让下次打开沿用旧栈，出现"回到中途页"。
3. **`panel.oncancel` 必须 `preventDefault()`**，否则按 ESC 后栈还留着。
4. 打开时锁背景滚动用 `body:has(dialog[open]){overflow:hidden}`（不用 JS 改 class）。
5. 面板用 `dialog[open]{display:flex;flex-direction:column}` + `#content{flex:1;min-height:0;overflow:auto}`，高度写 `100dvh`（先写 `100vh` 兜底），不要用 `calc(100% - 60px)` 这类写死偏移；手机上 `@media (max-width:640px)` 让它全屏（详见 `viewport-and-hosting.md`）。

## 3. 搜索

```js
function filterList(q){
  let n = 0;
  for (const el of area.querySelectorAll('.card')) {
    el.hidden = !(el.textContent + pages[el.dataset.key]).toLowerCase()
                    .includes(q.trim().toLowerCase());
    if (!el.hidden) n++;
  }
  const amount = get('amount');
  if (amount) amount.textContent = n ? n + ' 条' : '没有匹配项，请换一个关键词';
}
```

- 匹配 `el.textContent + pages[el.dataset.key]`：既能搜主图里的展示文案，也能命中**详情页全文**（用户记得的词往往只在详情里）。
- 计数写到列表页里的 `<em id="amount">`，空结果必须有文案（不要只留空白）。
- 不做防抖：条目量 ≤150 时同步过滤比 debounce 更跟手；超过 300 条再考虑 `requestIdleCallback` 或先砍条目。

## 4. 可访问性

- 所有可点块用 `<button>`；不要在 `div` 上绑 click。
- `<dialog aria-label="详情">`；列表容器 `aria-live="polite"` 让计数变化可播报。
- 焦点：进入面板 `area.focus({preventScroll:true})`；搜索页打开且无查询词时把焦点给输入框。
- 焦点可见：`button:focus-visible{outline:2px solid var(--ink);outline-offset:-1px}`。
- 关闭后焦点：`<dialog>` 原生关闭会把焦点还给触发元素，不要手动抢。

## 5. 性能与体积

- `pages` 在 `<script>` 里是普通对象字面量，**不要** `JSON.parse` 大字符串（多一层转义、体积更大）；字符串里的 `"` 用 `\"` 转义或外层用单引号。
- 单个 `pages` 值建议 ≤3KB；超过就拆一级（加 `c#` 中间分组）。
- 首屏只渲染主图 + 一个隐藏 `<dialog>`，明细按需 `innerHTML`——所以即使总量 150 条也很轻。
- 面板打开时不要做布局抖动操作（`scrollTop` 赋值放在 `innerHTML` 之后、`focus` 之前）。

## 6. 常见坑

| 现象 | 原因 / 解法 |
|---|---|
| 点外链没反应 | 别用相对路径（单独发出去的 HTML 找不到兄弟文件）；只放绝对地址 + `target="_blank" rel="noopener noreferrer"` |
| 文案里出现 `</script>` | `pages` 里的 HTML 串含该标签会截断脚本；改写为 `<\/script>` 或换描述方式 |
| 打开面板后页面还能滚 | 漏了 `body:has(dialog[open]){overflow:hidden}` |
| 返回列表后搜索词没了 | `draw()` 里没回填 `inp.value` / 没调 `filterList` |
| 第二次点开停在旧页 | 关闭时没清栈（`stack.length = 0`）或 `oncancel` 没 `preventDefault()` |
| 宽表横向滚动 | 漏 `overflow-wrap:anywhere`，或根容器写死了像素宽度 |
| 手机上胶囊溢出 | `.pill{width:100%;text-align:center}` 没在 ≤550px 断点里打开 |
