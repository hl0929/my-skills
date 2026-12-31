# 单文件 HTML 交付（standalone-html）

产物就是**一个 `.html` 文件**，不依赖任何平台 SDK、构建工具或服务器。本文件说明 `<head>`、内联约定、交付方式与自检清单。

## 1. `<head>` 模板

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>主题知识地图</title>
  <meta name="description" content="一句话摘要：这张地图覆盖什么、怎么读（也会成为分享卡片的描述）。">
</head>
<body> … </body>
</html>
```

- `viewport` 必写，否则手机上主图会缩成微缩字；带上 `viewport-fit=cover` 才能吃到 `env(safe-area-inset-*)`（见 `viewport-and-hosting.md`）。
- `description` 写「覆盖什么 + 怎么读」，别人只看到链接时也能判断要不要点开。
- 可以把 `<style>` 放 `<head>`、`<script>` 放 `</body>` 前；两段都已内联，不要外部引用。
- 不需要 `use-iframe`、`html-box-height-mode` 这类宿主专属 meta —— 页面自己就是完整文档：根容器随内容自然撑开，不写死 `height:100vh`，这样放进任何容器（新标签、iframe、窄侧栏）都不会被截断。

## 2. 内联与离线约定

| 项 | 要求 |
|---|---|
| 结构 | 单文件：一个 `<style>` + 一个 `<script>`（+ 静态骨架 HTML） |
| 依赖 | 零第三方库：不用 React/Vue/Tailwind/图标库/ECharts |
| 网络 | 零请求：不 `fetch`、不引 CDN、不引远程字体（字体只写 fallback 栈） |
| 资源 | 不内联 base64 图片/字体/长 CSV；需要图用外链 `<img src="https://…" alt="…">` 或纯 CSS/SVG |
| 体积 | 目标 ≤500KB（含全部数据）；超过会影响秒开与传输，按 `content-model.md` 第 5 节压缩 |
| 脚本安全 | `pages` 里的 HTML 串不要出现 `</script>`（会被截断），写成 `<\/script>` 或改写措辞 |
| 兼容 | 只用现代浏览器稳定 API：`<dialog>`、`showModal()`、`:has()`、`closest()`、可选链；不做 polyfill |
| 降级 | JS 关闭/失败时主图仍可读（静态 HTML），只失去面板与搜索 |

## 3. 交付与嵌入

- **直接打开**：双击 `.html` 用浏览器打开即可，`file://` 下必须完全正常（这意味着不能依赖 `fetch` 本地 JSON、不能依赖 ES module 的跨文件 import）。
- **静态托管**：放到任何静态托管/对象存储/Nginx 目录即可；因为无请求、无路由，单文件拷贝就能跑。
- **嵌入容器**：要放进 iframe、文档嵌入块、内部系统页签时，直接复用同一个文件；容器里宽度可能只有 700–900px，按 `layout-and-tokens.md` 的三档断点验收。
- **命名与更新**：文件名用主题命名（如 `onboarding-knowledge-map.html`），内容更新直接替换文件；页面标题栏只写主题范围，不放版本号、日期或版次。

## 4. 自检清单（交付前逐条过）

- [ ] 单文件：只有 `<style>` + `<script>` + 结构；无 `import`/`require`/CDN/`fetch`/远程字体。
- [ ] 断网 + 断 JS 各试一次：断网全功能可用；关 JS 后主图与文案仍可读。
- [ ] 体积：`wc -c *.html` ≤ 500KB。
- [ ] `<head>` 四项齐（charset / viewport / title / description），页面自己撑开高度、无 `100vh` 写死。
- [ ] 视口：320 / 375 / 414 / 768 / 820（文档组件宽）/ 1024 / 1280 / 1440 / 1920 + 900×420（宽而矮的 iframe）都试过；无横向滚动；把 `main` 强制设 `max-width:520px` 也能正确塌成单列（容器查询生效）。
- [ ] 下钻闭环：主图 → 维度页 → 条目页 → 上一级；关闭后重开不会停在旧页；滚动位置与搜索词能恢复。
- [ ] 搜索：能搜到只在详情里出现的词；空结果有文案；计数正确。
- [ ] 键盘：Tab 能走完主图可点块；面板内可继续 Tab；ESC / 点遮罩 / 回到总览都能关；焦点回到触发元素。
- [ ] 控制台零报错；`file://` 与 `http://` 两种打开方式都正常。
