# 视口与宿主适配（viewport-and-hosting）

地图会被**各种视口**打开：手机、平板、笔记本、外接显示器、窄侧栏，以及各种 iframe（自建页面里的 `<iframe>`、文档嵌入块、飞书 HTML 小组件这类「宽度受限 + 高度由宿主决定」的容器）。骨架已内置一套适配，本文件说明规则、断点与验收方法；**不要自己重写响应式**，只按这里的清单验收。

## 1. 三条原则

1. **不写死高度**：`html / body` 不设 `height:100vh`；根容器随内容自然撑开。高度由宿主决定（iframe 给多高就多高），页面只在自身需要滚动的地方滚动（详情面板 `#content`）。
2. **断点按「容器宽度」算，不只看视口**：`main` 设为 `container-type:inline-size; container-name:map`，所有版式断点用 `@container map (max-width: …)`；再用 `@supports not (container-type:inline-size)` 里的 `@media` 副本兜底老浏览器。
   - 好处：被塞进 520px 窄栏 / iframe 时，即使外层屏幕 2560px，版式也会正确塌成单列。
   - 视口级的东西（面板全屏、安全区、矮视口）仍用 `@media`。
3. **所有格子里都要能收缩**：网格子项 `min-width:0`，文本 `overflow-wrap:anywhere`，禁止给根容器写死像素宽度。

## 2. 断点表

| 条件 | 触发 | 版式变化 |
|---|---|---|
| 容器 ≤1120px | `@container` | 段名列 104→86px，内边距收紧，胶囊隐藏 `＋`，`.cases` 最小列宽 110px |
| 容器 ≤840px | `@container` | `.band` 单列堆叠；`<label>` 与 `.span-all` / `.shared` 整行；`.col` 左边框改上边框；`.cases` 单列；`.shared` 最小 120px |
| 容器 ≤550px | `@container` | 字号 12px、`.pill` 整行居中、`.stats` 单列、`.cases` 单列、`.shared` 最小 108px |
| 视口 ≤640px | `@media` | 页面左右内边距 9px（含安全区）、大卡圆角 14px、**详情面板全屏**（`width:100%`、去阴影）、面板内边距收紧 |
| 视口高 ≤520px | `@media` | 压缩 header 与面板留白，让宽而矮的 iframe 首屏仍看到主体 |
| 视口 ≥1600px | `@media` | 内容上限 1560px、留白放大、tile 加大（大屏不空旷） |
| `pointer:coarse` | `@media` | 可点目标 ≥44px（`.pill/.more/.row/nav button`）、输入框 16px 防 iOS 缩放 |
| `hover:hover` | `@media` | 仅在有悬停能力的设备上应用 hover 抬升（触屏不粘滞） |
| `prefers-reduced-motion` | `@media` | 关掉所有 transition / animation |

数值是参考，可按内容调整，但要保证四档（≤550 / ≤840 / ≤1120 / ≥1120）都有定义。

## 3. 面板在各类容器里的行为

```css
dialog{position:fixed;inset:0 0 0 auto;margin:0;
  width:min(620px,100%);
  height:100vh;height:100dvh;max-height:100vh;max-height:100dvh;  /* dvh 跟随移动端地址栏 / iframe 视口 */
  overflow:hidden}
dialog[open]{display:flex;flex-direction:column}   /* 不用 calc 算高度：nav 多一行也不破版 */
#content{flex:1 1 auto;min-height:0;overflow:auto;
  padding-bottom:calc(76px + env(safe-area-inset-bottom,0px));outline:none}
```

- **手机**：`@media (max-width:640px)` 面板铺满（宽 100%、无阴影），`nav` 可换行，`#content` 才是滚动区。
- **自动高度的 iframe**（文档嵌入块 / 飞书 HTML 小组件常见）：iframe 高度会随内容变长，`position:fixed` 贴合 iframe 视口；面板高度 `100dvh` 可能很高 —— 若宿主支持，优先把嵌入设成**视口高 / 固定高**（如 600–800px），体验最像"抽屉"；实在只能自动高度时，把地图主图控制在 1 屏内、避免超长。
- **固定高度 iframe（自定义页面 / 侧栏）**：什么都不用做，`#content` 内部滚，`overscroll-behavior:contain` 防止滚到底后带动宿主滚动。
- **超窄容器（≤320px）**：`.band` 已单列，`.cases` 单列，`.pill` 整行；不会出现横向滚动。
- **打印**：不专门适配；要留档就截图或导出 PDF（面板需先关闭）。

## 4. 宿主/嵌入配套

```html
<a ...>`：外链用绝对地址 + `target="_blank" rel="noopener noreferrer"`（在 iframe 里也能正常新窗打开）
```

- `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`：加了 `viewport-fit=cover` 才吃到 `env(safe-area-inset-*)`，刘海/圆角屏不贴边。页面已用 `max(9px, env(safe-area-inset-*))` 保护四边。
- **iframe 嵌出**：`<iframe src="knowledge-map.html" style="width:100%;height:640px;border:0" title="知识地图"></iframe>` —— 给明确高度并加 `title`（可访问性）。
- **文档小组件类容器**：要"文档流自然撑开"就让它按内容长高（我们的页面不写死高度，天然合规）；要"块内单屏/滚动"就给固定高度。两种都不需要改页面。
- **不要依赖宿主能力**：不开新窗口、不访问剪贴板、不用 `alert/confirm`、不用 `postMessage`；全部交互都在页内完成。
- **不出网**：无 CDN、无远程字体、无 `fetch`；离线打开与内网嵌入都正常。
- **降级**：JS 关闭时主图仍是静态 HTML（只丢面板与搜索），不要用 JS 生成主图骨架。

## 5. 验收脚本思路（可选）

浏览器控制台或 DevTools 设备模拟里逐档过一遍，重点看 4 个量：

```js
// 1 有没有横向滚动
document.documentElement.scrollWidth <= innerWidth + 1

// 2 三段是否都塌到位（值应为 1 / 1 / 1，宽屏为 label+cols / 2 / 3）
['.band', '.cases', '.stats'].map(s =>
  getComputedStyle(document.querySelector(s)).gridTemplateColumns.split(' ').length)

// 3 容器查询对不对：把 main 强制变窄，版式是否跟着塌（而不是等视口变窄）
document.querySelector('main').style.maxWidth = '520px'   // 再查 .band

// 4 面板：打开后是否铺满 / 内部可滚 / 关闭后重开不残留
```

推荐验收尺寸：`320×640`、`375×812`、`414×896`、`768×1024`、`820×600`（文档组件宽度）、`1024×768`、`1280×800`、`1440×900`、`1920×1080`、`900×420`（宽而矮的 iframe）、以及容器强制 520px 的桌面视口。

## 6. 常见坑

| 现象 | 原因 / 解法 |
|---|---|
| 手机上按钮/胶囊半截溢出 | 缺 `min-width:0` 或 `overflow-wrap:anywhere`；`.pill` 在 ≤550px 要整行 |
| 用 `repeat(auto-fit,minmax(min(100%,168px),1fr))` 后列数变 1 | 百分比作轨道最小值时 auto-fit 无法计算；改成固定最小宽（如 `minmax(150px,1fr)`），窄屏用断点显式 `1fr` |
| 单列堆叠时 `.span-all` 跑到第二列 | 用了 `grid-column:2/-1` 硬编码；单列断点里必须重置为 `1 / -1` |
| iframe 里没有占满屏 / 高度被截 | 页面写死了 `height:100vh`；应去掉，让宿主决定高度 |
| 移动端面板被地址栏挡住 | 只用 `100vh`；补 `100dvh`（先写 `vh` 再写 `dvh`）兜底 |
| 刘海屏内容贴边 | 缺 `viewport-fit=cover` 或没写 `env(safe-area-inset-*)` |
| 触屏点一下 hover 状态粘住 | hover 样式没包在 `@media (hover:hover)` 里 |
| 面板内滚到底带动宿主滚动 | 缺 `overscroll-behavior:contain` |
| 老浏览器（无容器查询）版式错乱 | 忘了写 `@supports not (container-type:inline-size)` 里的 `@media` 副本 |
