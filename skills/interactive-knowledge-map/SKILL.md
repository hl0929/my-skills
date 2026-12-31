---
name: interactive-knowledge-map
description: 把任意主题做成「可点击的知识地图 / 内容地图」单文件 HTML。视觉语言固定（浅灰底 + 白色大卡 + 三列语义色 + 1px 边框 + 右侧滑入详情面板 + 全量搜索），但版式随内容形状动态调整：列数 2–5、段数 2–5、可选数字带/阶段列/层级树/主次布局，按内容量选配方而不是套模板。只依赖 HTML/CSS/JS 本身：双击即可离线打开；已内置容器查询 + 视口断点，手机 / 平板 / 笔记本 / 大屏显示器 / 各种 iframe 与文档小组件里都能自适应。当用户要整理某个领域的知识全景/内容地图/分类盘点、要做能点开看依据的交互页、或要求「做成这种知识地图风格」时使用。
---

# interactive-knowledge-map

把任何主题（技术、产品、行业、研究、方法论、课程……）压缩成**一屏看得全、点得开、搜得到**的知识地图，输出为**一个自包含的 `.html` 文件**。

两条原则：
1. **视觉语言固定**：配色、圆角、边框、字体、面板、搜索页都不重新设计。
2. **版式随内容变**：几列、几段、每段用什么块，由内容形状决定。先用 `references/layout-recipes.md` 选配方，再写 HTML —— 不要为了"四段齐"硬凑空段，也不要为了"三列"把两个维度拆成三个。

## 何时用

- 用：某个领域的知识/内容地图、分类盘点、能力或方案全景、竞品格局、研究结论图、术语体系索引；希望读者能有选择地自己点开看细节和边界。
- 不用：纯静态长图、柱状/饼图等数据图表、需要后端/登录/实时数据的页面、PPT/幻灯片、几十行以上的散文正文。

## 走法

0. 复制 `assets/knowledge-map-skeleton.html`（响应式已内置，不要重写 CSS）。
1. **量内容**（30 秒）：回答 4 个问题——一级维度几个？有先后顺序吗？有层级吗？有关键数字吗？
2. **选版式**：按 `references/layout-recipes.md` 的配方表选 R1–R7（三列地图 / 双列对照 / 四列矩阵 / 主次布局 / 阶段流程 / 层级树 / 清单索引），定下 `--cols` 与段序。
3. **建模**：按 `references/content-model.md` 拆维度 → 条目 → 要点 → 共性，并给每个条目写五段式详情（定义 → 结构 → 依据 → 边界 → 相关）。
4. **搭页面**：复制 `assets/knowledge-map-skeleton.html`，改 `--cols`、增删 band、替换 `pages` 字典；CSS 只加 token 级别的新类，不改既有类。
5. **收尾**：按 `references/standalone-html.md` 检查 `<head>`、内联、离线、宽度，交付这一个 `.html`。

## 版式可调的三件事

| 可调 | 怎么调 | 依据 |
|---|---|---|
| **列数** | `.sheet` 上设 `--cols:2/3/4/5`，所有 band 自动跟随（CSS 已用变量） | 一级维度数 / 阶段数 |
| **段数与段序** | 增减 `.band`；不需要的段直接不写；必要段可拆两段（如「高频要求」+「常见误区」） | 内容强度：哪段最弱就删哪段 |
| **段内组件** | `.head` 大卡 / `.cases+.tile` / `.pill` / `.shared` / `.stats` 数字带 / `.row` 列表，按 `layout-recipes.md` 第 5 节对照选 | 条目数量、是否有嵌套、是否有数字 |

固定不变的只有：**第一段是总览**（维度总览或数字带）、**最后一段是跨维度的东西**（共性 / 前提 / 误区，`.shared` 整行横跨）、**详情面板与搜索页必须存在**。

## 视觉常量（不要重设计）

- **底**：页面 `#f2f5f8`，一张白色大卡承载全部内容（`border-radius:18px`，极淡阴影）。
- **列色**：青绿 `#086a63/#e5f5f1`、蓝 `#2452a6/#eaf0ff`、琥珀褐 `#884921/#fcf0e4`，按列序循环；颜色只区分列，不装饰。
- **层级**：只用 1px 边框 + 圆角（控件 10 / 卡片 14 / 容器 18）+ 极淡阴影，不用渐变、毛玻璃、图标库。
- **字体**：系统中文栈单一字族（`-apple-system,"PingFang SC","Microsoft YaHei",sans-serif`），不引远程字体。
- **可点暗示**：块右上角 `content:'›'`；胶囊用 `' ＋'` 表示可展开。
- **触感**：hover/focus 抬 1px + 淡阴影 + `outline:2px solid var(--ink)`；`:active{transform:none}`；`transition .15s`。

## 交互骨架（约 50 行 JS，不引框架）

- 内容 = 一个**预渲染 HTML 字符串字典** `pages = {"g0":"…","s0":"…","all":"…"}`；点带 `data-key` 的块就 `innerHTML = pages[key]`，下钻天然可递归。
- 浮层 = 全页唯一 `<dialog id="panel">`，从右侧滑入（`margin:0 0 0 auto;height:100%;width:min(620px,100%)`），点遮罩左侧 / ESC / 「回到总览」关闭。
- 导航 = `stack = [{key, y, q}]`：记住滚动位置与搜索词，`← 上一级` 出栈重绘。
- 搜索 = 遍历 `.card` 的 `el.textContent + pages[el.dataset.key]` 小写子串匹配（能命中详情全文），实时更新「N 条」。
- 可访问性：原生 `<button>`、`aria-label`、`aria-live`、`focus({preventScroll:true})`、`body:has(dialog[open]){overflow:hidden}`。

## 预算与红线

- **单文件自包含**：CSS/JS/数据全部内联，无构建、无 CDN、无 `fetch`、无远程字体、无内联 base64 大图；目标 **≤ 500KB**。
- 条目数经验值：主图各列 3–6 个代表条目，全量页 ≤ 150 条；超了加一层中间分组或砍详情。
- **视口与宿主**：不写死高度（宿主给多高就多高）；断点按容器宽度（`@container`）而非只看视口，窄 iframe / 侧栏里也会正确塌成单列；面板用 `100dvh` + flex + `env(safe-area-inset-*)`，手机上全屏；触屏可点目标 ≥44px；详见 `references/viewport-and-hosting.md`。
- 链接只用绝对地址 + `target="_blank" rel="noopener noreferrer"`；不依赖登录态或同目录兄弟文件。
- 无 JS 也要能读：主图是静态 HTML，脚本只负责面板与搜索。
- 每个可点块都要有对应 `pages` 条目；没有详情就先补，不确定就删掉这块，不要留死链。

## 参考

| 文件 | 内容 |
|---|---|
| `references/layout-recipes.md` | **先看这个**：4 个问题选版式、R1–R7 配方表、`--cols` 自适应、数字带、组件选择表、密度自适应、决策清单 |
| `references/content-model.md` | 建模法：维度拆解、段内内容表、key 命名、五段式详情模板、条目预算 |
| `references/layout-and-tokens.md` | 配色 token、band 网格公式、组件清单、`<dialog>` 面板样式、断点规则 |
| `references/interaction.md` | `<dialog>` 路由与栈、搜索、键盘与可访问性、体积与性能、常见坑 |
| `references/viewport-and-hosting.md` | 视口与宿主适配：断点表、容器查询、面板在各类 iframe / 文档组件里的行为、验收尺寸与常见坑 |
| `references/standalone-html.md` | 单文件 HTML 的 `<head>`、离线与内联约定、交付与嵌入、自检清单 |
| `assets/knowledge-map-skeleton.html` | 可运行骨架：`--cols` 变量 + 数字带 + 四段横带 + 详情面板 + 搜索页 |
