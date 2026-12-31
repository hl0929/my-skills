# 版式、配色与组件（layout-and-tokens）

风格只有一套：**浅灰底 + 一张白色大卡 + 三列语义色 + 四段横带 + 右侧滑入面板**。不要新增视觉语言，只复用下面的 token 和组件类名。

## 1. Token

```css
:root{
  --page:#f2f5f8;          /* 页面底 */
  --surface:#ffffff;       /* 大卡 / 按钮面 */
  --card-shadow:0 6px 26px #172e4108;
  --line:#dce4e9;          /* 主边框 */
  --line-soft:#e3e9ec;     /* 横带分隔线 */
  --line-softer:#edf1f3;   /* 列分隔线 */
  --text:#172e41;          /* 正文 / 标题 */
  --text-2:#526879;        /* label / 次级 */
  --text-3:#607080;        /* small / 脚注 */
  --text-4:#64788a;        /* em / 计数 */
  --accent:#183c50;        /* 主按钮底色（白字） */
  --link:#086a63;
  --panel-shadow:-8px 0 55px #112c4230;
  --backdrop:#10293f55;
  /* 三列语义色：每列覆盖一次，组件用 var(--ink)/var(--bg) 自动跟随 */
  --c0-ink:#086a63; --c0-bg:#e5f5f1;
  --c1-ink:#2452a6; --c1-bg:#eaf0ff;
  --c2-ink:#884921; --c2-bg:#fcf0e4;
  --neutral-ink:#345675;   /* 跨列共性块 */
}
```

- 字体：`-apple-system,"PingFang SC","Microsoft Yahei",sans-serif`，全页单一字族（数字也不换）。
- 字阶：`h1 clamp(24px,2.25vw,36px)`；维度卡 `h3 clamp(19px,1.55vw,25px)`；`label` 13px/650 `letter-spacing:.05em`；`small` 12px/450；正文 14px；`em` 13px。
- 圆角：控件 10px、卡片 14px、大卡 18px、胶囊 999px。
- 阴影只用两处：大卡 `0 6px 26px #172e4108`，面板 `-8px 0 55px #112c4230`。

## 2. 骨架版式

```
<main>                       max-width:1480px; padding:clamp(14px,2vw,32px)
├ header                     左：label + h1 + 副标题；右：主按钮(搜索全部)
├ .sheet                     白卡：border-radius:18px; padding:4px 14px; --cols:3（版式变量）
│  ├ .band  ×2–5             每段一行：grid-template-columns:104px repeat(var(--cols),minmax(0,1fr))
│  │  ├ <label>              段名（14px 灰，垂直居中）
│  │  └ .col.c0/.c1/.c2…     各列，padding:12px; border-left:1px solid var(--line-softer)
│  └ .band + .band           上边 1px var(--line-soft) 分隔
```

**段数与列数都是变量**：`.sheet` 上设 `--cols`（2/3/4/5）即可换列数，`<div class="band">` 增删即可换段数；段内组件按 `layout-recipes.md` 选。整行段用 `.col.span-all`（或 `.col:has(.shared)`；≤840 时自动回到整行）。

段内组件见下表；`content:'›'` 用一条合并选择器统一加：`.tile:before,.row:after,.head:before,.more:after,.card:before`。

## 3. 组件清单

| 类名 | 用途 | 关键样式 |
|---|---|---|
| 按钮基座 | 除 `.head/.pill/.more` 都继承 | `background:white;border:1px solid var(--line);border-radius:10px;padding:10px 14px;text-align:left` + hover/focus-visible 抬升与 `outline:2px solid var(--ink);outline-offset:-1px` |
| `.head` | 维度总览大卡 | `width:100%;height:100%;background:var(--bg);border:0;color:var(--ink);padding:14px 18px`；`strong` 23px 占比、`b` 13px 计数、`h3` 结论句 |
| `.tile` | 代表条目 | `min-height:74px;font-weight:600;overflow-wrap:anywhere`，内含 `<small>` 元信息 |
| `.more` | 「全部 N 条」入口 | `border:0;background:transparent;color:var(--ink);font-size:13px` |
| `.pill` | 关键词要点 | `background:var(--bg);border:0;padding:7px 9px;color:var(--ink)`，`::after{content:' ＋'}` |
| `.shared` | 跨维度共性 | 五列网格；`.col:has(.shared){grid-column:2/-1}` 占后两列；按钮 `#f4f7fa` 底、`--neutral-ink` 字 |
| `.tree` | 面板内嵌套结构 | `background:#f4f7f9;border-radius:10px;padding:14px`；内含 `ol/li`、`p`、`b`（青绿） |
| `.branch` | 分支/判断块 | `border-left:3px solid #93b5cd;background:white;padding:9px;margin:8px 0` |
| `.row` / `.card` | 列表项（面板内） | `width:100%;margin:5px 0`；`.card span{display:block;font-size:14px;margin-top:6px}` |
| `em` | 计数/编号 | `font-style:normal;color:#64788a;font-size:13px` |
| 面板排版 | `#content` 内 | `h2` 标题 + `h4`（`color:#096b63;margin:20px 0 4px`）+ `p`（`line-height:1.8`）+ `small` 兜底说明 |
| `input` | 搜索框 | `width:100%;cursor:text`，继承按钮基座边框 |
| `.stats` / `.stat` | 数字带（可选段） | `display:grid;grid-template-columns:repeat(var(--stat,3),minmax(0,1fr));gap:8px`；`.stat{background:#f4f7f9;border:1px solid #e3e9ec;border-radius:12px;padding:12px 14px}`，`b` 22px 数字、`small` 说明；必须可点并指向支撑它的页 |
| `.cases.one` | 条目少（≤2）的列 | 单列布局，块高撑满，避免半张空卡 |

## 4. `<dialog>` 面板

```css
dialog{width:min(620px,100%);max-width:100%;height:100%;max-height:100%;padding:0;margin:0 0 0 auto;
  border:0;color:inherit;box-shadow:-8px 0 55px #112c4230}
dialog::backdrop{background:#10293f55}
dialog nav{padding:12px 22px;border-bottom:1px solid #dee5ed}   /* 上一级 / 回到总览 */
nav button{padding:6px 14px;font-size:14px}
#content{height:calc(100% - 60px);overflow:auto;overscroll-behavior:contain;padding:26px 28px 76px;overflow-wrap:anywhere}
body:has(dialog[open]){overflow:hidden}
```

## 5. 三档响应式

版式断点写在 `@container map (max-width: …)` 里（`main{container-type:inline-size;container-name:map}`），并在 `@supports not (container-type:inline-size)` 里给一份等价的 `@media` 副本兜底；视口级规则（面板全屏、安全区、矮视口、大屏、触摸）用 `@media`。完整表与验收方法见 `viewport-and-hosting.md`。

| 断点 | 变化 |
|---|---|
| 容器 ≤1120px | 段名列收到 86px；`.col` padding 8；`.pill::after` 隐藏；`.cases` 最小列宽 110px |
| 容器 ≤840px | `.band` 塌成单列（`grid-template-columns:1fr`），`<label>`/`.span-all`/`.shared` 整行；`.col` 左边框改上边框；`.cases` 单列；`.shared` 最小 120px；`h3` 17px |
| 容器 ≤550px | 字号 12px；`.pill` 整行居中；`.cases` / `.stats` 单列；`.shared` 最小 108px |
| 视口 ≤640px | `main` padding 9px（含安全区）；大卡圆角 14px；详情面板全屏；`#content` padding 收紧 |
| 视口高 ≤520px | 压缩 header 与面板留白（宽而矮的 iframe） |
| 视口 ≥1600px | 内容上限 1560px，留白与 tile 放大 |
| `pointer:coarse` | 可点目标 ≥44px，`input{font-size:16px}` |
| `hover:hover` | 仅悬停设备应用 hover 抬升 |

另外 `@media (max-width:1120px)` 起 `.tile` 最小高度下调，550px 时抬高到 92px 保证可点面积。

## 6. 禁忌

- 不加渐变、毛玻璃、阴影堆叠、图标库、第二套字体。
- 不给列换字体或换圆角；不要用颜色表达状态以外的语义。
- 不引入 hover 才出现的内容（触屏与嵌入容器里会丢）。
- 不放 `<img>` 大图/内联 base64（撑爆体积），需要图用外链 + `alt`。
