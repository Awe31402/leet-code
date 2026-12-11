"""產生 prob13 筆記用的 SVG（原始檔）並轉成 PNG。用法：python3 figs/prob13-figs.py figs"""
import sys, os
import cairosvg

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
ADD = ("#dcfce7", "#16a34a")
SUB = ("#fee2e2", "#dc2626")
PLAIN = ("#ffffff", "#d1d5db")
CUR = ("#dbeafe", "#2563eb")
VAL = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
B, STEP = 48, 64


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>',
            '<defs><marker id="ar" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#6b7280"/></marker></defs>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, ch, colors, fsize=22, w=B, h=B):
    fill, stroke = colors
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
            text(x + w / 2, y + h / 2 + fsize * 0.36, ch, fsize, "middle", "#111827", "bold")]


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    cairosvg.svg2png(url=p, write_to=os.path.join(OUT, name + ".png"), scale=2)


def signs(s):
    """由右往左：比右邊鄰居小就減"""
    out = [0] * len(s)
    prev = 0
    for i in range(len(s) - 1, -1, -1):
        c = VAL[s[i]]
        out[i] = -c if c < prev else c
        prev = c
    return out


# ---------- 圖 1：MCMXCIV 由右往左逐步追蹤 ----------
def fig_trace():
    s = "MCMXCIV"
    sg = signs(s)
    w = 900
    p = head(w, 560)
    p.append(text(w / 2, 34, "\"MCMXCIV\" 由右往左：比右邊（上一個看到的）小就減，否則加", 20, "middle", weight="bold"))
    x0, y0 = 240, 70
    p.append(text(x0 - 20, y0 + 32, "字元", 15, "end", "#4b5563", "bold"))
    p.append(text(x0 - 20, y0 + B + 30, "值", 15, "end", "#4b5563", "bold"))
    p.append(text(x0 - 20, y0 + B + 62, "符號", 15, "end", "#4b5563", "bold"))
    for i, ch in enumerate(s):
        x = x0 + i * STEP
        p += box(x, y0, ch, ADD if sg[i] > 0 else SUB)
        p.append(text(x + B / 2, y0 + B + 30, str(VAL[ch]), 15, "middle", "#4b5563"))
        p.append(text(x + B / 2, y0 + B + 62, ("+" if sg[i] > 0 else "−") + str(VAL[ch]), 16, "middle",
                      "#16a34a" if sg[i] > 0 else "#dc2626", "bold"))
    # 掃描方向
    ay = y0 + B + 84
    p.append(f'<line x1="{x0 + 6 * STEP + B}" y1="{ay}" x2="{x0}" y2="{ay}" stroke="#6b7280" stroke-width="2" marker-end="url(#ar)"/>')
    p.append(text(x0 + 3 * STEP + B / 2, ay + 22, "i 從最後一個往前走", 13, "middle", "#6b7280"))
    # 逐步表
    ty = 280
    hdr = ["i", "字元", "cur", "prev", "動作", "result"]
    cx = [190, 260, 340, 430, 530, 640]
    for k, h in enumerate(hdr):
        p.append(text(cx[k], ty, h, 14, "middle", "#6b7280", "bold"))
    res, prev = 0, 0
    for r, i in enumerate(range(len(s) - 1, -1, -1)):
        y = ty + 28 + r * 30
        c = VAL[s[i]]
        sub = c < prev
        res += -c if sub else c
        col = "#dc2626" if sub else "#16a34a"
        vals = [str(i), s[i], str(c), str(prev), (f"{c} < {prev} → −{c}" if sub else f"+{c}"), str(res)]
        for k, v in enumerate(vals):
            p.append(text(cx[k], y, v, 15, "middle", col if k == 4 else "#111827", "bold" if k in (4, 5) else "normal"))
        prev = c
    p.append(text(w / 2, ty + 28 + 7 * 30 + 10, "1000 − 100 + 1000 − 10 + 100 − 1 + 5 = 1994", 17, "middle", weight="bold"))
    save("prob13-trace", p)


# ---------- 圖 2：為什麼只要看右邊鄰居 ----------
def fig_rule():
    w = 900
    p = head(w, 400)
    p.append(text(w / 2, 34, "減法只會是「小的緊貼在大的左邊」，所以每個字元只要跟右邊鄰居比", 20, "middle", weight="bold"))
    rows = [
        ("由左往右", "看 s[i+1]（要往前偷看一格，最後一個要判斷邊界）", "IX", 0, "i"),
        ("由右往左（本解）", "看 prev（剛剛處理過的，就是右邊鄰居）", "IX", 0, "prev"),
    ]
    for r, (title, desc, s, focus, kind) in enumerate(rows):
        y = 80 + r * 140
        p.append(text(60, y + 10, title, 17, "start", "#2563eb" if r else "#4b5563", "bold"))
        p.append(text(60, y + 36, desc, 14, "start", "#4b5563"))
        x0 = 600
        p += box(x0, y - 16, "I", CUR)
        p += box(x0 + STEP, y - 16, "X", PLAIN)
        if kind == "i":
            p.append(text(x0 + B / 2, y + B + 6, "s[i]", 13, "middle", "#2563eb", "bold"))
            p.append(text(x0 + STEP + B / 2, y + B + 6, "s[i+1]", 13, "middle", "#6b7280", "bold"))
            p.append(f'<line x1="{x0 + B + 2}" y1="{y + 8}" x2="{x0 + STEP - 4}" y2="{y + 8}" stroke="#6b7280" stroke-width="2" marker-end="url(#ar)"/>')
        else:
            p.append(text(x0 + B / 2, y + B + 6, "cur", 13, "middle", "#2563eb", "bold"))
            p.append(text(x0 + STEP + B / 2, y + B + 6, "prev", 13, "middle", "#6b7280", "bold"))
            p.append(f'<line x1="{x0 + STEP - 4}" y1="{y + 8}" x2="{x0 + B + 2}" y2="{y + 8}" stroke="#6b7280" stroke-width="2" marker-end="url(#ar)"/>')
        p.append(text(x0 + 2 * STEP + 6, y + 14, "1 < 10 → −1", 15, "start", "#dc2626", "bold"))
    p.append(text(w / 2, 340, "兩種方向判斷的是同一件事：s[i] 比它右邊那個小嗎？", 16, "middle", weight="bold"))
    p.append(text(w / 2, 368, "由右往左的好處：右邊鄰居已經算過了，不用再查表一次，也不用檢查 i+1 會不會越界", 14, "middle", "#4b5563"))
    save("prob13-rule", p)


fig_trace()
fig_rule()
