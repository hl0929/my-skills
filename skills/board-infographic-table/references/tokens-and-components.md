# Token 与组件配方（tokens-and-components）

坐标基准：1600 宽画布（示例 5 带输出高 1504，实际高度由 `build_board.py` 按内容算）。下面给的是配色/字阶/组件配方本体；**要算列宽、行高、断行、画布高，用 `build_board.py` 或按 `anatomy.md` 第 5 节的算法**，不要照抄某一例的像素坐标。画板里 1px = 屏幕 1px，缩放到 800 宽时全部 ÷2。

## 1. 色板

```text
#182f51  墨蓝      标题 / 粗体 / 强调文字
#475769  正文灰    说明带第一行 / 三栏正文 / 次要说明
#4e7fee  主蓝      编号 / 关键数字 / 当前阶段 / 小三角 / 短下划线
#586da4  钢蓝      正式表头（白字）/ 「新方案」列头 / 箭头带两侧文字
#eff4ff  浅蓝-1    说明带、对比格、表体
#e5edff  浅蓝-2    卡片、指标盒
#dfe9fa  浅蓝-3    箭头带（非当前阶段）
#f5f7fa  浅灰      现状/次要底（「用户说」格、旧方案列头）
#fff5e7  奶油      结论 / 价值行
#e8edf3  分隔线    行之间、列之间的 2px 线
#cdd6e3  索引卡描边
#ffffff  白
```

语义固定，不要新增色相：**钢蓝 = 新/正式，亮蓝 = 强调/当前，奶油 = 结论，浅蓝/浅灰 = 分组底**。

## 2. 字阶

| 用途 | 字号 | 字重 | 颜色 |
|---|---|---|---|
| 主标题 | 44 | 700 | 墨蓝 |
| 副标题 | 40 | 700 | 墨蓝 |
| 说明带-背景 | 22 | 400 | 正文灰 |
| 说明带-结论 | 24 | 700 | 墨蓝 |
| 行编号 01–05 | 30 | 700 | 主蓝 |
| 行标签（2 行） | 22 | 700 | 墨蓝 |
| 对比表列头 | 24 | 700 | 墨蓝 / 白 |
| 三栏标题 | 26 | 700 | 墨蓝 |
| 表头（钢蓝条） | 22 | 700 | 白 |
| 正文 / 格内文字 | 19–21 | 400（结论 700） | 正文灰 / 墨蓝 |
| 卡片主标 | 26 | 700 | 墨蓝（主推 = 主蓝） |
| 卡片副标 | 20 | 700 | 墨蓝 |
| 卡片注释 | 18 | 400（主推 = 700） | 正文灰（主推 = 主蓝） |
| 脚注/指标 | 19 | 400 | 墨蓝 |

字体栈：`'PingFang SC','Microsoft YaHei','Noto Sans SC',-apple-system,sans-serif`（不要引入网络字体）。

## 3. 组件配方（SVG）

统一设置：`dominant-baseline="central"`，`text-anchor="middle"`（标题栏用 `start`）。以下 `…` 表示坐标参数。

**① 说明带**
```svg
<rect x="60" y="120" width="1480" height="104" rx="12" fill="#eff4ff"/>
<text x="800" y="162" font-size="22" fill="#475769" text-anchor="middle" dominant-baseline="central">背景一句话</text>
<text x="800" y="200" font-size="24" font-weight="700" fill="#182f51" text-anchor="middle" dominant-baseline="central">结论一句话</text>
```

**② 行索引卡**
```svg
<rect x="60" y="{y0}" width="244" height="{y1-y0}" rx="10" fill="#fff" stroke="#cdd6e3" stroke-width="2"/>
<text x="182" y="{cy-44}" font-size="30" font-weight="700" fill="#4e7fee" text-anchor="middle" dominant-baseline="central">01</text>
<text x="182" y="{cy+6}"  font-size="22" font-weight="700" fill="#182f51" text-anchor="middle">第一行标签</text>
<text x="182" y="{cy+40}" font-size="22" font-weight="700" fill="#182f51" text-anchor="middle">第二行标签</text>
```

**③ 表头 / 色块行**（对比表列头、03 表头、指标盒都同一配方）
```svg
<rect x="{x}" y="{y}" width="{w}" height="60" rx="8" fill="#586da4"/>
<text x="{x+w/2}" y="{y+30}" font-size="24" font-weight="700" fill="#fff" text-anchor="middle" dominant-baseline="central">列头</text>
```

**④ 结论行（奶油底）**
```svg
<rect x="{x}" y="{y}" width="{w}" height="58" rx="8" fill="#fff5e7"/>
<text x="{x+w/2}" y="{y+29}" font-size="21" font-weight="700" fill="#4e7fee" text-anchor="middle" dominant-baseline="central">少思考、少决策、少操作</text>
```

**⑤ 列间小三角（表示"现状 → 新方案"）**
```svg
<polygon points="{x},{y-8} {x+12},{y} {x},{y+8}" fill="#4e7fee"/>
```

**⑥ 三栏短下划线**
```svg
<rect x="{cx-26}" y="{y}" width="52" height="4" rx="2" fill="#4e7fee"/>
```

**⑦ 箭头带（chevron，进深 28）**
```svg
<!-- 两端尖（当前阶段，主蓝 + 白字） -->
<polygon points="x,y0 x+w-28,y0 x+w,y0+29 x+w-28,y0+58 x,y0+58 x+28,y0+29" fill="#4e7fee"/>
<!-- 只尖左（历史阶段，浅蓝 + 钢蓝字） -->
<polygon points="x,y0+29 x+28,y0 x+w,y0 x+w,y0+58 x+28,y0+58" fill="#dfe9fa"/>
<!-- 只尖右（未来阶段） -->
<polygon points="x,y0 x+w-28,y0 x+w,y0+29 x+w-28,y0+58 x,y0+58" fill="#dfe9fa"/>
```

**⑧ 指标盒（05 行）**
```svg
<text x="{cx+cw/2}" y="{y0+22}" font-size="22" font-weight="700" fill="#182f51" text-anchor="middle" dominant-baseline="central">愿意用</text>
<rect x="{cx}" y="{y0+40}" width="{cw}" height="86" rx="10" fill="#e5edff"/>
<text x="{cx+cw/2}" y="{y0+78}" font-size="19" fill="#182f51" text-anchor="middle" dominant-baseline="central">目标任务用户渗透率</text>
```

## 4. 栅格公式（动态算，仅示例值）

```
画布 1600×1480；边距 60；内容宽 1480
左索引卡  x=60  w=244
右内容区  x=324 w=1216
三栏      w=(1216-2*16)/3 = 394.7 → 模板取 392 + 间距 16
四栏      w=(1216-3*16)/4 = 292
对比表    内容区 1216 = 左 184(标签列) + 左列 500 + 间距 16 + 右列 516
行高      390 / 176 / 156 / 196 / 126，行间用 2px 分隔线 + 20px 留白
```

列数可变（2–5 等宽）；`compare` 为 `184 + 8 + N 列等宽`。横带数量可变（1–6）：每增删一条，画布高与分隔线由生成器自动重排，无需手算；优先压在一张图里（建议总高 ≤2000），实在装不下才拆成 2 张 SVG。
