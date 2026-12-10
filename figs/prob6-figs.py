"""產生 prob6 筆記用的 SVG（原始檔）並轉成 PNG。用法：python3 figs/prob6-figs.py figs"""
import sys, os
import cairosvg

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
DOWN = ("#dbeafe", "#2563eb")   # 往下走
UP = ("#dcfce7", "#16a34a")     # 往上走
TURN = ("#fef3c7", "#d97706")   # 轉向的那一格（第 0 列、最後一列）
BAD = ("#fee2e2", "#dc2626")
PLAIN = ("#ffffff", "#d1d5db")
B = 40


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>',
            '<defs><marker id="ar" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#9ca3af"/></marker>'
            '<marker id="arr" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto">'
            '<path d="M0,0 L12,6 L0,12 z" fill="#dc2626"/></marker></defs>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, ch, colors, fsize=19, dashed=False, w=B):
    fill, stroke = colors
    d = ' stroke-dasharray="5,4"' if dashed else ""
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{B}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"{d}/>',
            text(x + w / 2, y + B / 2 + fsize * 0.36, ch, fsize, "middle", "#111827", "bold")]


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    cairosvg.svg2png(url=p, write_to=os.path.join(OUT, name + ".png"), scale=2)


def zigzag(s, R):
    """回傳每個字元的 (row, step)：跟 prob6.cpp 一樣的走法"""
    out, step, r = [], 1, 0
    for ch in s:
        out.append((r, step))
        if r + step >= R or r + step < 0:
            step = -step
        r += step
    return out


# ---------- 圖 1：字元照時間順序排一排，用列號上下彈跳 ----------
def fig_zigzag():
    s, R = "PAYPALISHIRING", 4
    pos = zigzag(s, R)
    DX, DY = 52, 58
    w = 1000
    p = head(w, 640)
    p.append(text(w / 2, 34, "\"PAYPALISHIRING\"，numRows = 4：rowIndex 在 0 和 3 之間來回彈", 21, "middle", weight="bold"))
    x0, y0 = 150, 80
    # 上半：時間軸（x = 第幾個字元，y = rowIndex）
    for r in range(R):
        p.append(text(x0 - 24, y0 + r * DY + 26, f"rows[{r}]", 15, "end", "#4b5563", "bold"))
    for i, (r, step) in enumerate(pos):
        x, y = x0 + i * DX, y0 + r * DY
        if i + 1 < len(pos):
            nr = pos[i + 1][0]
            p.append(f'<line x1="{x + B / 2}" y1="{y + B / 2}" x2="{x0 + (i + 1) * DX + B / 2}" y2="{y0 + nr * DY + B / 2}" stroke="#d1d5db" stroke-width="2"/>')
    for i, (r, step) in enumerate(pos):
        x, y = x0 + i * DX, y0 + r * DY
        col = TURN if r in (0, R - 1) else (DOWN if step > 0 else UP)
        p += box(x, y, s[i], col)
        p.append(text(x + B / 2, y0 + R * DY + 4, str(i), 12, "middle", "#9ca3af"))
    p.append(text(x0 - 24, y0 + R * DY + 4, "i", 12, "end", "#9ca3af"))
    p.append(text(w / 2, y0 + R * DY + 36, "週期 = 2 × (numRows − 1) = 6：0 1 2 3 2 1 | 0 1 2 3 2 1 | 0 1", 15, "middle", "#4b5563"))
    # 下半：每列串起來
    yb = y0 + R * DY + 70
    p.append(text(x0 - 24, yb - 6, "每列各自 +=", 14, "end", "#6b7280"))
    for r in range(R):
        y = yb + r * 50
        p.append(text(x0 - 24, y + 26, f"rows[{r}]", 15, "end", "#4b5563", "bold"))
        k = 0
        for i, (rr, step) in enumerate(pos):
            if rr == r:
                col = TURN if r in (0, R - 1) else (DOWN if step > 0 else UP)
                p += box(x0 + k * 46, y, s[i], col)
                k += 1
    res = "".join(s[i] for r in range(R) for i, (rr, _) in enumerate(pos) if rr == r)
    p.append(text(x0 + 5 * 46 + 30, yb + 2 * 50 - 4, f"依序接起來 → \"{res}\"", 17, "start", "#111827", "bold"))
    p.append(text(x0 + 5 * 46 + 30, yb + 2 * 50 + 22, "橘：碰到邊界、下一步轉向　藍：往下　綠：往上", 13, "start", "#6b7280"))
    save("prob6-zigzag", p)


# ---------- 圖 2：numRows = 1 時，上下邊界是同一列 ----------
def fig_onerow():
    w = 900
    p = head(w, 330)
    p.append(text(w / 2, 34, "numRows = 1 沒有特判時：同一步就同時撞到上下兩個邊界", 21, "middle", weight="bold"))
    x0, y0 = 250, 110
    p += box(x0 - 80, y0, "rows[-1]", BAD, fsize=15, dashed=True, w=72)
    p += box(x0, y0, "rows[0]", PLAIN, fsize=15, w=72)
    p.append(text(x0 - 44, y0 - 12, "陣列外", 13, "middle", "#dc2626", "bold"))
    p.append(text(x0 + 36, y0 - 12, "唯一的一列", 13, "middle", "#4b5563"))
    lines = [
        ("i=0：寫 'A' 到 rows[0]", "#111827"),
        ("0 + step(1) >= 1 → 撞到下邊界，step 改成 −1", "#111827"),
        ("rowIndex = 0 + (−1) = −1", "#dc2626"),
        ("i=1：寫 'B' 到 rows[−1] → 越界（未定義行為）", "#dc2626"),
    ]
    for k, (t, c) in enumerate(lines):
        p.append(text(x0 + 110, y0 + 4 + k * 30, t, 16, "start", c, "bold" if c == "#dc2626" else "normal"))
    p.append(f'<path d="M{x0 + 36},{y0 + B + 6} Q{x0 - 4},{y0 + B + 40} {x0 - 44},{y0 + B + 8}" fill="none" stroke="#dc2626" stroke-width="2.5" marker-end="url(#arr)"/>')
    p.append(text(w / 2, 262, "反轉方向的前提是「另一邊還有空間」；只有一列時，往上往下都出界", 16, "middle", weight="bold"))
    p.append(text(w / 2, 292, "實測：開 _GLIBCXX_ASSERTIONS 直接 abort；不開時默默輸出 \"A\"，exit 0", 15, "middle", "#4b5563"))
    save("prob6-onerow", p)


fig_zigzag()
fig_onerow()
