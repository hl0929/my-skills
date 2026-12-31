<div align="center">
  <img src="assets/banner.svg" alt="my-skills: an anime mascot keeping a shelf of skill cards" width="100%">
  <h1>my-skills</h1>
  <p>个人 Agent Skill 收藏库：一个 skill 一个目录，把内容变成一张图。</p>
</div>

## 安装与使用

把需要的 skill 目录复制到你的 Agent skills 目录即可（每个目录自包含）：

```bash
git clone https://github.com/hl0929/my-skills.git
cp -r my-skills/skills/<skill-name> ~/.agents/skills/   # 也可以是 ~/.claude/skills/，看你用的 Agent
```

装好后直接描述需求就会自动触发，比如「把这个主题画成一张知识地图」、「把这些内容画成一页纸的画板风图表」；也可以直接点名对应的 skill。

| Skill | 额外依赖 |
|---|---|
| `board-infographic-table` | Python 3（仅标准库） |
| `interactive-knowledge-map` | 无，产物是单文件 HTML，浏览器双击即开 |

## Skills

| Skill | 产出物 | 适合做什么 | 不适合做什么 |
|---|---|---|---|
| [board-infographic-table](skills/board-infographic-table/SKILL.md) | 单个 `.svg`（宽 1600，高自适应，纯 rect/text/polygon，无外链） | 一页看懂的知识图、概念卡、术语体系、机制流程、方案对比、复盘/对标 | 需要点击交互、纯数据图表（折线/柱状） |
| [interactive-knowledge-map](skills/interactive-knowledge-map/SKILL.md) | 单个自包含 `.html`（CSS/JS 内联，无构建、无 CDN，≤500KB） | 领域知识全景、分类盘点、能力/竞品格局，可点开看详情与依据、支持全量搜索 | 静态长图、数据可视化、后端/登录态页面、PPT |
