#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
board-infographic-table 生成器：按 spec.json 输出「画板风信息图表」SVG。
布局不写死：band 数量、每 band 的类型（可省略 type 自动推断）、列数、文案行数都由内容决定，画布高度自动计算。
所有文字都来自 spec，脚本里不含任何示例文案。
用法：
  python3 build_board.py spec.json -o out.svg
  python3 build_board.py spec.json > out.svg
"""
import sys, json, html

# ---------------- 设计 token ----------------
INK = "#182f51"
BODY = "#475769"
BLUE = "#4e7fee"
STEEL = "#586da4"
LB1 = "#eff4ff"
LB2 = "#e5edff"
LB3 = "#dfe9fa"
GRAY = "#f5f7fa"
CREAM = "#fff5e7"
LINE = "#e8edf3"
CARD_BORDER = "#cdd6e3"
WHITE = "#ffffff"
FONT = "'PingFang SC','Microsoft YaHei','Noto Sans SC',-apple-system,sans-serif"

W = 1600
MARGIN = 60
INDEX_W = 244
GUTTER = 20          # 索引卡与内容区间距
COL_GAP = 16
BAND_GAP = 40
BOTTOM_PAD = 40

warnings = []
def warn(msg):
    warnings.append(msg)

def is_cjk(ch):
    o = ord(ch)
    return (0x2E80 <= o <= 0x9FFF) or (0xF900 <= o <= 0xFAFF) or (0xFF00 <= o <= 0xFFEF) or (0x3000 <= o <= 0x303F)

def text_w(s, size):
    w = 0.0
    for ch in s:
        if ch == " ":
            w += 0.32 * size
        elif is_cjk(ch) or ch in "·•—…“”‘’（）《》、，。：；！？":
            w += 1.0 * size
        elif ch.isupper():
            w += 0.66 * size
        else:
            w += 0.56 * size
    return w

def _tokens(para):
    """把段落切成不可拆的 token：CJK 单字 / 连续 ASCII 词（含数字与符号）/ 空格"""
    toks, buf = [], ""
    for ch in para:
        if ch == " ":
            if buf: toks.append(buf); buf = ""
            toks.append(" ")
        elif is_cjk(ch) or ch in "“”‘’（）《》、，。：；！？":
            if buf: toks.append(buf); buf = ""
            toks.append(ch)
        else:
            buf += ch
    if buf: toks.append(buf)
    return toks

def wrap_text(s, size, max_w):
    """按宽度断行：CJK 可逐字断，ASCII 词保持完整（不拆 RDMA 这类词）；支持显式 \\n"""
    out = []
    for para in str(s).split("\n"):
        para = para.strip()
        if not para:
            out.append("")
            continue
        cur = ""
        for tk in _tokens(para):
            if tk == " ":
                if cur:
                    cur += " "
                continue
            cand = cur + tk
            if text_w(cand, size) <= max_w or not cur.strip():
                cur = cand
            else:
                out.append(cur.rstrip())
                cur = tk
        if cur.strip():
            out.append(cur.rstrip())
    # 避免最后一行只剩 1–2 个字（把上一行末字挪下来）
    for i in range(1, len(out)):
        guard = 0
        while len(out[i]) <= 2 and len(out[i - 1]) > 5 and guard < 2 and is_cjk(out[i - 1][-1]):
            out[i] = out[i - 1][-1] + out[i]
            out[i - 1] = out[i - 1][:-1]
            guard += 1
    return out

def fit(text, size, max_w, max_lines):
    """返回 (lines, size)：超行数先降字号（每次 -1，最低 size-3），仍超出则告警"""
    s = size
    lines = wrap_text(text, s, max_w)
    while len(lines) > max_lines and s > size - 4:
        s -= 1
        lines = wrap_text(text, s, max_w)
    if len(lines) > max_lines:
        warn("文本超出 %d 行上限（%s…）：已截断" % (max_lines, str(text)[:14]))
        lines = lines[:max_lines]
    return lines, s

# ---------------- SVG 原语 ----------------
class Svg:
    def __init__(self):
        self.parts = []
    def add(self, s): self.parts.append(s)
    def rect(self, x, y, w, h, fill, rx=10, stroke=None, sw=0):
        s = '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s"' % (x, y, w, h, rx, fill)
        if stroke: s += ' stroke="%s" stroke-width="%s"' % (stroke, sw)
        self.add(s + "/>")
    def poly(self, pts, fill):
        self.add('<polygon points="%s" fill="%s"/>' % (" ".join("%.1f,%.1f" % p for p in pts), fill))
    def line(self, x1, y1, x2, y2, color=LINE, w=2):
        self.add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"/>' % (x1, y1, x2, y2, color, w))
    def text(self, x, y, t, size, fill, weight=400, anchor="middle", opacity=None):
        s = ('<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" font-weight="%s" fill="%s" '
             'text-anchor="%s" dominant-baseline="central"' % (x, y, FONT, size, weight, fill, anchor))
        if opacity: s += ' fill-opacity="%s"' % opacity
        self.add(s + ">%s</text>" % html.escape(str(t), quote=True))
    def lines(self, x, y, arr, size, fill, weight=400, lh=None):
        lh = lh or round(size * 1.45)
        for i, t in enumerate(arr):
            self.text(x, y + i * lh, t, size, fill, weight)


def _as_list(x):
    if x is None: return []
    return x if isinstance(x, list) else [x]

def _norm_col(c):
    """允许简写：字符串 -> {head: 字符串}"""
    if isinstance(c, str): return {"head": c}
    return c or {}

def _norm_row(r):
    if isinstance(r, (list, tuple)): return {"label": "", "cells": list(r)}
    if isinstance(r, str): return {"label": "", "cells": [r]}
    return r or {}

def infer_type(band):
    """没写 type 时按字段自动判断，避免套固定版式"""
    t = band.get("type")
    if t and t != "auto": return t
    if band.get("root") is not None: return "tree"
    if band.get("layers") is not None: return "layers"
    cols = [_norm_col(c) for c in (band.get("cols") or [])]
    if cols and any(("term" in c or "desc" in c) for c in cols): return "defs"
    if cols and any("step" in c for c in cols): return "flow"
    if band.get("items") is not None and not (cols and any("badge" in c or "title" in c for c in cols)): return "list"
    if band.get("rows") is not None and (band.get("quote") is not None or any("cells" in _norm_row(r) for r in band.get("rows") or [])):
        return "compare"
    if cols and any(("badge" in c or "title" in c or "sub" in c) for c in cols): return "stages"
    if cols and any(c.get("tone") for c in cols): return "headed"
    if cols and any(c.get("lines") is not None or c.get("text") is not None or c.get("head") for c in cols): return "points"
    if band.get("rows") is not None: return "list"
    return "list"

def normalize(spec):
    for b in spec.get("bands") or []:
        t = infer_type(b)
        b["type"] = t
        if t in ("points", "headed", "metrics", "stages", "defs", "tree", "flow"):
            b["cols"] = [_norm_col(c) for c in (b.get("cols") or [])]
        if t == "layers":
            b["layers"] = [it if isinstance(it, dict) else {"label": str(it)} for it in (b.get("layers") or b.get("items") or [])]
        if t == "compare":
            b["cols"] = [_norm_col(c) for c in (b.get("cols") or [])]
            b["rows"] = [_norm_row(r) for r in (b.get("rows") or [])]
    return spec

# ---------------- 版式参数 ----------------
def band_geometry(band, content_x, content_w):
    """决定 band 的列宽分配；返回列宽/间距等"""
    t = band["type"]
    cols = band.get("cols") or []
    n = len(cols)
    if t == "compare":
        hdr = band.get("cols") or []
        n = max(1, len(hdr))
        label_w = band.get("labelWidth", 184)
        gap = COL_GAP
        cell_w = (content_w - label_w - 8 - gap * n) / n if n else content_w
        return dict(n=n, label_w=label_w, header_w=label_w, cell_w=cell_w, gap=gap)
    if n <= 1:
        return dict(n=1, col_w=content_w, gap=COL_GAP)
    gap = COL_GAP
    col_w = (content_w - gap * (n - 1)) / n
    return dict(n=n, col_w=col_w, gap=gap)

# ---------------- 各 band 的渲染（返回高度） ----------------
def render_compare(svg, band, x, y, w, g):
    label_w, gap, cell_w, n = g["label_w"], g["gap"], g["cell_w"], g["n"]
    cy = y
    quote = band.get("quote")
    if quote:
        h = 56
        lw = band.get("quoteLabelWidth", label_w)
        svg.rect(x, cy, lw, h, GRAY, rx=8)
        svg.text(x + lw / 2, cy + h / 2, quote.get("label", ""), 22, INK, 700)
        svg.rect(x + lw + 8, cy, w - lw - 8, h, LB1, rx=8)
        qlines, qs = fit(quote.get("text", ""), 24, w - lw - 8 - 40, 1)
        svg.text(x + lw + 8 + (w - lw - 8) / 2, cy + h / 2, qlines[0] if qlines else "", qs, BLUE, 700)
        cy += h + 8
    hh = band.get("headerHeight", 60)
    cols = band.get("cols") or []
    for i, c in enumerate(cols):
        cx = x + label_w + 8 + i * (cell_w + gap)
        tone = c.get("tone", "muted")
        fill = STEEL if tone == "steel" else (LB2 if tone == "accent" else GRAY)
        color = WHITE if tone == "steel" else (BLUE if tone == "accent" else INK)
        svg.rect(cx, cy, cell_w, hh, fill, rx=8)
        hl, hs = fit(c.get("head", ""), 24, cell_w - 28, 1)
        svg.text(cx + cell_w / 2, cy + hh / 2, hl[0] if hl else "", hs, color, 700)
    cy += hh + 10
    rows = band.get("rows") or []
    rh = band.get("rowHeight", 58)
    for ri, r in enumerate(rows):
        cells = r.get("cells") or []
        hl_row = bool(r.get("highlight"))
        svg.text(x + label_w / 2, cy + rh / 2, r.get("label", ""), 22, INK, 700)
        for i in range(n):
            cx = x + label_w + 8 + i * (cell_w + gap)
            txt = cells[i] if i < len(cells) else ""
            fill = CREAM if hl_row else LB1
            svg.rect(cx, cy, cell_w, rh, fill, rx=8)
            strong = hl_row and i == n - 1
            color = BLUE if strong else (INK if hl_row else BODY)
            lns, fs = fit(txt, 21, cell_w - 28, 2)
            lh = round(fs * 1.38)
            ty = cy + rh / 2 - (len(lns) - 1) * lh / 2
            svg.lines(cx + cell_w / 2, ty, lns, fs, color, 700 if hl_row else 400, lh)
        # 列间小三角
        for i in range(n - 1):
            ax = x + label_w + 8 + (i + 1) * (cell_w + gap) - gap + gap / 2
            ax = x + label_w + 8 + i * (cell_w + gap) + cell_w + gap / 2
            ay = cy + rh / 2
            svg.poly([(ax - 6, ay - 8), (ax + 6, ay), (ax - 6, ay + 8)], BLUE)
        cy += rh + (8 if ri < len(rows) - 1 else 0)
    return cy - y

def render_points(svg, band, x, y, w, g):
    cols = band.get("cols") or []
    n = max(1, len(cols))
    cw = (w - COL_GAP * (n - 1)) / n
    top_pad = 16
    head_size = band.get("headSize", 26)
    body_size = band.get("size", 20)
    lh = round(body_size * 1.45)
    # 先算所有列的行数，决定统一高度
    wrapped = []
    for c in cols:
        lines, fs = fit("\n".join(c.get("lines") or [c.get("text", "")]), body_size, cw - 28, 3)
        wrapped.append((c, lines, fs))
    max_lines = max([len(w[1]) for w in wrapped] or [1])
    h = top_pad + 36 + 20 + 4 + 26 + max_lines * lh + 18
    for i, (c, lines, fs) in enumerate(wrapped):
        cx = x + i * (cw + COL_GAP)
        svg.text(cx + cw / 2, y + top_pad + 18, c.get("head", ""), head_size, INK, 700)
        if band.get("underline", True):
            svg.rect(cx + cw / 2 - 26, y + top_pad + 36 + 18, 52, 4, BLUE, rx=2)
        by = y + top_pad + 36 + 20 + 4 + 26 + lh / 2
        svg.lines(cx + cw / 2, by, lines, fs, BODY, 400, lh)
        if i < n - 1 and band.get("divider", True):
            svg.line(cx + cw + COL_GAP / 2, y + 8, cx + cw + COL_GAP / 2, y + h - 8, LINE, 2)
    return h

def render_headed(svg, band, x, y, w, g):
    cols = band.get("cols") or []
    n = max(1, len(cols))
    cw = (w - COL_GAP * (n - 1)) / n
    head_h = 54
    body_size = band.get("size", 20)
    lh = round(body_size * 1.4)
    wrapped = []
    for c in cols:
        lines, fs = fit("\n".join(c.get("lines") or [c.get("text", "")]), body_size, cw - 32, 3)
        wrapped.append((c, lines, fs))
    max_lines = max([len(w[1]) for w in wrapped] or [1])
    body_h = 26 + max_lines * lh + 12
    for i, (c, lines, fs) in enumerate(wrapped):
        cx = x + i * (cw + COL_GAP)
        tone = c.get("tone", "steel")
        hfill = STEEL if tone == "steel" else (BLUE if tone == "accent" else GRAY)
        hcolor = WHITE if tone in ("steel", "accent") else INK
        svg.rect(cx, y, cw, head_h, hfill, rx=8)
        svg.text(cx + cw / 2, y + head_h / 2, c.get("head", ""), 22, hcolor, 700)
        svg.rect(cx, y + head_h + 4, cw, body_h, LB1, rx=8)
        by = y + head_h + 4 + 18 + lh / 2
        svg.lines(cx + cw / 2, by, lines, fs, BODY, 400, lh)
    return head_h + 4 + body_h

def render_stages(svg, band, x, y, w, g):
    cols = band.get("cols") or []
    n = max(1, len(cols))
    cw = (w - COL_GAP * (n - 1)) / n
    bh = 58
    d = 28
    has_note = any(c.get("note") for c in cols)
    card_h = 22 + 34 + 30 + (26 if has_note else 0) + 20
    for i, c in enumerate(cols):
        cx = x + i * (cw + COL_GAP)
        cur = bool(c.get("current"))
        if n == 1: tip = "none"
        elif i == 0: tip = "left"
        elif i == n - 1: tip = "right"
        else: tip = "both"
        fill = BLUE if cur else LB3
        tcol = WHITE if cur else STEEL
        if tip == "both":
            pts = [(cx, y + bh / 2), (cx + d, y), (cx + cw - d, y), (cx + cw, y + bh / 2),
                   (cx + cw - d, y + bh), (cx + d, y + bh)]
        elif tip == "left":
            pts = [(cx, y + bh / 2), (cx + d, y), (cx + cw, y), (cx + cw, y + bh), (cx + d, y + bh)]
        elif tip == "right":
            pts = [(cx, y), (cx + cw - d, y), (cx + cw, y + bh / 2), (cx + cw - d, y + bh), (cx, y + bh)]
        else:
            pts = [(cx, y), (cx + cw, y), (cx + cw, y + bh), (cx, y + bh)]
        svg.poly(pts, fill)
        svg.text(cx + cw / 2, y + bh / 2, c.get("badge", ""), 22, tcol, 700)
        cy2 = y + bh + 8
        card_fill = LB2 if (cur or c.get("tone") != "gray") else GRAY
        svg.rect(cx, cy2, cw, card_h, card_fill, rx=10)
        svg.text(cx + cw / 2, cy2 + 22 + 13, c.get("title", ""), 26, BLUE if cur else INK, 700)
        svg.text(cx + cw / 2, cy2 + 22 + 34 + 16, c.get("sub", ""), 20, INK, 700)
        if c.get("note"):
            svg.text(cx + cw / 2, cy2 + 22 + 34 + 30 + 14, c["note"], 18, BLUE if cur else BODY, 700 if cur else 400)
    return bh + 8 + card_h

def render_metrics(svg, band, x, y, w, g):
    cols = band.get("cols") or []
    n = max(1, len(cols))
    cw = (w - COL_GAP * (n - 1)) / n
    size = band.get("size", 19)
    lh = round(size * 1.42)
    wrapped = []
    for c in cols:
        lines, fs = fit("\n".join(c.get("lines") or [c.get("text", "")]), size, cw - 28, 3)
        wrapped.append((c, lines, fs))
    max_lines = max([len(w[1]) for w in wrapped] or [1])
    head_h = 44
    box_h = 18 + max_lines * lh + 16
    for i, (c, lines, fs) in enumerate(wrapped):
        cx = x + i * (cw + COL_GAP)
        svg.text(cx + cw / 2, y + 18, c.get("head", ""), 22, INK, 700)
        svg.rect(cx, y + head_h, cw, box_h, LB2, rx=10)
        by = y + head_h + 18 + (max_lines - 1) * lh / 2 + lh / 2
        svg.lines(cx + cw / 2, by, lines, fs, INK, 400, lh)
    return head_h + box_h

def render_list(svg, band, x, y, w, g):
    items = band.get("items") or band.get("rows") or []
    items = [it if isinstance(it, dict) else {"text": str(it)} for it in items]
    label_w = band.get("labelWidth", 184)
    size = band.get("size", 20)
    lh = round(size * 1.42)
    cy = y
    for i, it in enumerate(items):
        lines, fs = fit(it.get("text", ""), size, w - label_w - 8 - 40, 3)
        rh = max(56, 26 + len(lines) * lh)
        tone = it.get("tone", "plain")
        fill = CREAM if tone == "cream" else (GRAY if tone == "muted" else LB1)
        if it.get("label") is not None:
            svg.rect(x, cy, label_w, rh, GRAY, rx=8)
            svg.text(x + label_w / 2, cy + rh / 2, it["label"], 22, INK, 700)
        bx = x + (label_w + 8 if it.get("label") is not None else 0)
        bw = w - (label_w + 8 if it.get("label") is not None else 0)
        svg.rect(bx, cy, bw, rh, fill, rx=8)
        ty = cy + rh / 2 - (len(lines) - 1) * lh / 2
        svg.lines(bx + bw / 2, ty, lines, fs, BODY if tone != "cream" else INK, 700 if tone == "cream" else 400, lh)
        cy += rh + (8 if i < len(items) - 1 else 0)
    return cy - y



def lines_of(obj, keys=("lines", "text", "desc", "body", "content")):
    """从对象里取正文行：支持字符串或字符串数组"""
    for k in keys:
        v = obj.get(k)
        if v is None: continue
        if isinstance(v, list): return [str(x) for x in v]
        return [str(v)]
    return []

def render_defs(svg, band, x, y, w, g):
    """知识卡：N 张术语卡（term + desc）"""
    cols = band.get("cols") or []
    n = max(1, len(cols))
    cw = (w - COL_GAP * (n - 1)) / n
    term_size = band.get("termSize", 24)
    size = band.get("size", 19)
    lh = round(size * 1.42)
    wrapped = []
    for c in cols:
        raw = lines_of(c) or [""]
        lines, fs = fit("\n".join(raw), size, cw - 32, 4)
        wrapped.append((c, lines, fs))
    max_lines = max([len(w[1]) for w in wrapped] or [1])
    h = 18 + 30 + 10 + max_lines * lh + 18
    for i, (c, lines, fs) in enumerate(wrapped):
        cx = x + i * (cw + COL_GAP)
        tone = c.get("tone", "plain")
        fill = CREAM if tone == "cream" else (GRAY if tone == "muted" else LB1)
        svg.rect(cx, y, cw, h, fill, rx=10)
        term = c.get("term") or c.get("head") or ""
        tl, ts = fit(term, term_size, cw - 32, 1)
        svg.text(cx + cw / 2, y + 18 + 15, tl[0] if tl else "", ts, BLUE if tone == "accent" else INK, 700)
        by = y + 18 + 30 + 10 + lh / 2
        svg.lines(cx + cw / 2, by, lines, fs, BODY, 400, lh)
    return h

def render_tree(svg, band, x, y, w, g):
    """层级：可选 root 盒子 + 竖向连线 + N 个分支卡（head + lines / items）"""
    cols = band.get("cols") or []
    n = max(1, len(cols))
    cw = (w - COL_GAP * (n - 1)) / n
    cy = y
    root = band.get("root")
    if root:
        rh = 54
        svg.rect(x, cy, w, rh, LB2, rx=10)
        rl, rs = fit(root, 24, w - 48, 1)
        svg.text(x + w / 2, cy + rh / 2, rl[0] if rl else "", rs, INK, 700)
        cy += rh
        # 竖向连线 + 横向分支线
        svg.line(x + w / 2, cy, x + w / 2, cy + 14, LINE, 2)
        centers = [x + i * (cw + COL_GAP) + cw / 2 for i in range(n)]
        svg.line(centers[0], cy + 14, centers[-1], cy + 14, LINE, 2)
        for cx in centers:
            svg.line(cx, cy + 14, cx, cy + 28, LINE, 2)
        cy += 28
    size = band.get("size", 19)
    lh = round(size * 1.42)
    wrapped = []
    for c in cols:
        raw = lines_of(c)
        if c.get("items"):
            raw += [("· " + it if isinstance(it, str) else "· " + str(it.get("text", ""))) for it in c["items"]]
        raw = raw or [""]
        lines, fs = fit("\n".join(raw), size, cw - 32, 4)
        wrapped.append((c, lines, fs))
    max_lines = max([len(w[1]) for w in wrapped] or [1])
    head_h = 42
    ch = 14 + head_h + 8 + max_lines * lh + 14
    for i, (c, lines, fs) in enumerate(wrapped):
        cx = x + i * (cw + COL_GAP)
        svg.rect(cx, cy, cw, ch, LB1, rx=10)
        svg.text(cx + cw / 2, cy + 14 + head_h / 2, c.get("head", ""), 22, INK, 700)
        by = cy + 14 + head_h + 8 + lh / 2
        svg.lines(cx + cw / 2, by, lines, fs, BODY, 400, lh)
    return cy + ch - y

def render_layers(svg, band, x, y, w, g):
    """分层/堆栈：左 label 条 + 右内容条（每层一行，从上到下堆叠）"""
    layers = band.get("layers") or band.get("items") or []
    layers = [it if isinstance(it, dict) else {"label": str(it)} for it in layers]
    label_w = band.get("labelWidth", 244)
    size = band.get("size", 19)
    lh = round(size * 1.42)
    cy = y
    for i, it in enumerate(layers):
        raw = lines_of(it) or [""]
        lines, fs = fit("\n".join(raw), size, w - label_w - 8 - 40, 3)
        rh = max(54, 24 + len(lines) * lh)
        tone = it.get("tone", "plain")
        lfill = STEEL if tone == "steel" else (BLUE if tone == "accent" else LB2)
        lcolor = WHITE if tone in ("steel", "accent") else INK
        svg.rect(x, cy, label_w, rh, lfill, rx=10)
        ll, ls = fit(it.get("label", ""), 21, label_w - 32, 2)
        lyp = cy + rh / 2 - (len(ll) - 1) * 14
        svg.lines(x + label_w / 2, lyp, ll, ls, lcolor, 700, 28)
        bx = x + label_w + 8
        bw = w - label_w - 8
        svg.rect(bx, cy, bw, rh, GRAY if tone == "muted" else LB1, rx=10)
        ty = cy + rh / 2 - (len(lines) - 1) * lh / 2
        svg.lines(bx + bw / 2, ty, lines, fs, BODY, 400, lh)
        cy += rh + (8 if i < len(layers) - 1 else 0)
    return cy - y

def render_flow(svg, band, x, y, w, g):
    """流程/因果链：N 个方框 + 框间箭头；每框 step / title / lines"""
    cols = band.get("cols") or []
    n = max(1, len(cols))
    arrow_gap = 26
    cw = (w - arrow_gap * (n - 1)) / n
    size = band.get("size", 18)
    lh = round(size * 1.42)
    wrapped = []
    for c in cols:
        raw = lines_of(c) or [""]
        lines, fs = fit("\n".join(raw), size, cw - 32, 3)
        wrapped.append((c, lines, fs))
    max_lines = max([len(w[1]) for w in wrapped] or [1])
    top = 20
    has_step = any(c.get("step") for c in cols)
    step_h = 26 if has_step else 0
    h = top + step_h + 34 + 8 + max_lines * lh + 18
    for i, (c, lines, fs) in enumerate(wrapped):
        cx = x + i * (cw + arrow_gap)
        tone = c.get("tone", "plain")
        fill = CREAM if tone == "cream" else (GRAY if tone == "muted" else LB1)
        svg.rect(cx, y, cw, h, fill, rx=10)
        ty = y + top
        if has_step and c.get("step"):
            svg.text(cx + cw / 2, ty + step_h / 2 - 2, c["step"], 16, BLUE, 700)
            ty += step_h
        svg.text(cx + cw / 2, ty + 16, c.get("title", c.get("head", "")), 22, INK, 700)
        by = ty + 34 + 8 + lh / 2
        svg.lines(cx + cw / 2, by, lines, fs, BODY, 400, lh)
        if i < n - 1:
            ax = cx + cw + arrow_gap / 2
            ay = y + h / 2
            svg.poly([(ax - 7, ay - 9), (ax + 7, ay), (ax - 7, ay + 9)], BLUE)
    return h

RENDERERS = {
    "compare": render_compare,
    "points": render_points,
    "headed": render_headed,
    "stages": render_stages,
    "metrics": render_metrics,
    "list": render_list,
    "defs": render_defs,
    "tree": render_tree,
    "layers": render_layers,
    "flow": render_flow,
}

# ---------------- 主体 ----------------
def build(spec):
    spec = normalize(spec)
    svg = Svg()
    index_w = spec.get("indexWidth", INDEX_W)
    left_x = MARGIN
    right_x = MARGIN + index_w + GUTTER
    right_w = (W - MARGIN) - right_x
    full_w = W - 2 * MARGIN

    cy = 40
    # 标题栏（全部可选：没有标题就不画）
    title = spec.get("title") or {}
    ttext = title.get("text", "")
    sub = title.get("subtitle", "")
    title_h = 80
    if ttext or sub:
        if ttext:
            svg.text(left_x, cy + 24, ttext, 44, INK, 700, anchor="start")
        if sub:
            sx = left_x
            if ttext:
                div_x = left_x + text_w(ttext, 44) + 30
                slines, ssz = fit(sub, 40, (W - MARGIN) - (div_x + 28), 2)
                title_h = 80 if len(slines) <= 1 else 80 + 46
                svg.line(div_x, cy - 4, div_x, cy + (52 if len(slines) <= 1 else 98), "#dbe2ec", 2)
                sx = div_x + 28
            else:
                slines, ssz = fit(sub, 40, (W - MARGIN) - left_x, 2)
                title_h = 80 if len(slines) <= 1 else 80 + 46
            for i, ln in enumerate(slines):
                svg.text(sx, cy + 24 + i * 46, ln, ssz, INK, 700, anchor="start")
        cy += title_h if sub else 80

    # 说明带（可选）
    note = spec.get("note")
    if note:
        note = [note] if isinstance(note, str) else note
        pad = 22
        lh1, lh2 = 30, 34
        h = pad + (lh1 if len(note) > 0 else 0) + (lh2 if len(note) > 1 else 0) + pad
        svg.rect(MARGIN, cy, full_w, h, LB1, rx=12)
        ty = cy + pad
        for i, line in enumerate(note[:2]):
            sz = 22 if i == 0 else 24
            lh = lh1 if i == 0 else lh2
            lns, fs = fit(line, sz, full_w - 80, 1)
            svg.text(W / 2, ty + lh / 2, lns[0] if lns else "", fs, BODY if i == 0 else INK, 400 if i == 0 else 700)
            ty += lh
        cy += h + 26

    # 各 band：先算高度，再定总高，最后画（分隔线需要知道 y）
    bands = spec.get("bands") or []
    # 两趟：第一趟只算高度（用一个临时 svg）
    measured = []
    for b in bands:
        bx = left_x if b.get("index", True) else MARGIN
        bw = full_w
        if b.get("index", True):
            bw = right_w
            bx = right_x
        renderer = RENDERERS.get(b.get("type", "list"))
        if not renderer:
            warn("未知 band 类型：%s，按 list 处理" % b.get("type"))
            renderer = render_list
        tmp = Svg()
        g = band_geometry(b, bx, bw)
        h = renderer(tmp, b, bx, 0, bw, g)
        measured.append((b, bx, bw, renderer, h))

    for i, (b, bx, bw, renderer, h) in enumerate(measured):
        has_index = b.get("index", True)
        if has_index:
            idx = b.get("index")
            if idx is True or idx in (None, ""):
                idx = "%02d" % (i + 1)
            label = b.get("label") or []
            if isinstance(label, str): label = [label]
            svg.rect(left_x, cy, index_w, h, WHITE, rx=10, stroke=CARD_BORDER, sw=2)
            nlines = len(label)
            lh = 32
            # 编号 + 标签整体垂直居中
            total_h = 34 + 14 + nlines * lh
            ty = cy + (h - total_h) / 2
            svg.text(left_x + index_w / 2, ty + 17, idx, 30, BLUE, 700)
            for j, ln in enumerate(label[:3]):
                svg.text(left_x + index_w / 2, ty + 34 + 14 + lh * j + lh / 2, ln, 22, INK, 700)
        renderer(svg, b, bx, cy, bw, band_geometry(b, bx, bw))
        cy += h
        if i < len(measured) - 1:
            mid = cy + BAND_GAP / 2
            svg.line(MARGIN, mid, W - MARGIN, mid, LINE, 2)
            cy += BAND_GAP

    H = cy + BOTTOM_PAD
    head = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 %d" width="1600" height="%d" '
            'role="img" aria-label="%s">' % (int(H), int(H), html.escape(spec.get("aria", title.get("text", "信息图表")))))
    body = [head, '<rect x="0" y="0" width="1600" height="%d" rx="0" fill="%s"/>' % (int(H), WHITE)]
    body.extend(svg.parts)
    body.append("</svg>")
    return "\n".join(body) + "\n"

def main():
    args = sys.argv[1:]
    spec_path = None
    out_path = None
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-o", "--output"):
            out_path = args[i + 1]; i += 2
        elif a in ("-h", "--help"):
            print(__doc__); return
        else:
            spec_path = a; i += 1
    if not spec_path:
        print(__doc__); sys.exit(1)
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    svg_text = build(spec)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg_text)
    else:
        sys.stdout.write(svg_text)
    for w in warnings:
        print("WARN: " + w, file=sys.stderr)
    if out_path:
        print("wrote %s (%d bytes)" % (out_path, len(svg_text.encode())))

if __name__ == "__main__":
    main()
