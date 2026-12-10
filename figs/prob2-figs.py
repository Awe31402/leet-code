"""產生 prob2 筆記用的 SVG（原始檔）並轉成 PNG。用法：python3 figs/prob2-figs.py figs"""
import sys, os
import cairosvg

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
NODE = ("#dbeafe", "#2563eb")
NUL = ("#f3f4f6", "#9ca3af")
RES = ("#dcfce7", "#16a34a")
TAIL = ("#fef3c7", "#d97706")
B, STEP = 46, 86


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>',
            '<defs><marker id="ar" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#6b7280"/></marker></defs>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, ch, colors, fsize=20, dashed=False):
    fill, stroke = colors
    d = ' stroke-dasharray="5,4"' if dashed else ""
    return [f'<rect x="{x}" y="{y}" width="{B}" height="{B}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"{d}/>',
            text(x + B / 2, y + B / 2 + fsize * 0.36, ch, fsize, "middle", "#9ca3af" if dashed else "#111827", "bold")]


def arrow(x1, y, x2):
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="#6b7280" stroke-width="2" marker-end="url(#ar)"/>'


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    cairosvg.svg2png(url=p, write_to=os.path.join(OUT, name + ".png"), scale=2)


def lst(p, x0, y, digits, n, colors, last_col=None):
    for k in range(n):
        x = x0 + k * STEP
        if k < len(digits):
            col = last_col if (last_col and k == len(digits) - 1) else colors
            p += box(x, y, str(digits[k]), col)
            if k < len(digits) - 1:
                p.append(arrow(x + B, y + B / 2, x + STEP - 2))
        else:
            p += box(x, y, "0", NUL, dashed=True)


# ---------- 圖 1：逆序存放 = 從個位開始直式加法 ----------
def fig_add():
    a, b = [9, 9, 9, 9, 9, 9, 9], [9, 9, 9, 9]
    res, carry, cs = [], 0, []
    for i in range(8):
        x = a[i] if i < len(a) else 0
        y = b[i] if i < len(b) else 0
        cs.append(carry)
        s = x + y + carry
        res.append(s % 10)
        carry = s // 10
    w = 900
    p = head(w, 470)
    p.append(text(w / 2, 34, "逆序存放：串列頭就是個位，照著走就是直式加法", 22, "middle", weight="bold"))
    x0 = 130
    p.append(text(x0 - 20, 80, "第幾位", 14, "end", "#6b7280"))
    for k in range(8):
        p.append(text(x0 + k * STEP + B / 2, 80, str(k), 14, "middle", "#6b7280"))
    rows = [("carry 進來", None, 108), ("l1", a, 150), ("l2", b, 226), ("結果", res, 330)]
    for name, d, y in rows:
        p.append(text(x0 - 20, y + 30 if d is not None else y + 6, name, 16, "end", "#4b5563", "bold"))
    for k in range(8):
        p.append(text(x0 + k * STEP + B / 2, 114, str(cs[k]), 16, "middle", "#d97706" if cs[k] else "#9ca3af", "bold"))
    lst(p, x0, 150, a, 8, NODE)
    lst(p, x0, 226, b, 8, NODE)
    p.append(f'<line x1="{x0 - 10}" y1="302" x2="{x0 + 7 * STEP + B + 10}" y2="302" stroke="#111827" stroke-width="2"/>')
    lst(p, x0, 330, res, 8, RES, last_col=TAIL)
    tx = x0 + 7 * STEP + B / 2
    p.append(text(tx, 400, "只有 carry", 14, "middle", "#d97706", "bold"))
    p.append(text(w / 2, 432, "灰色虛線：串列已經走完（num == nullptr），nodeToDight 回傳 0", 15, "middle", "#4b5563"))
    p.append(text(w / 2, 458, "while (num1 || num2 || carry)：兩條都走完、但還有 carry 時，要多做一輪生出最後一個節點", 15, "middle", "#d97706", "bold"))
    save("prob2-add", p)


fig_add()
