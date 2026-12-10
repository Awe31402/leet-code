"""產生 prob5 筆記用的三張 SVG（原始檔）並轉成 PNG。用法：python3 figs.py <figs 目錄>"""
import sys, os
import cairosvg

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
C = dict(center=("#fef3c7", "#d97706"), match=("#dbeafe", "#2563eb"),
         stop=("#fee2e2", "#dc2626"), plain=("#ffffff", "#6b7280"), dim=("#f3f4f6", "#9ca3af"))
B = 44  # 格子大小
STEP = 48


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#d97706"/></marker></defs>',
            '<rect width="100%" height="100%" fill="white"/>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, ch, kind="plain", dashed=False, idx=None, size=B):
    fill, stroke = C[kind]
    d = ' stroke-dasharray="5,4"' if dashed else ""
    out = [f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"{d}/>',
           text(x + size / 2, y + size / 2 + 8, ch, 22, "middle", "#111827" if not dashed else "#9ca3af", "bold")]
    if idx is not None:
        out.append(text(x + size / 2, y + size + 20, idx, 13, "middle", "#6b7280"))
    return out


def arrow(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#d97706" stroke-width="2.5" marker-end="url(#ar)"/>'


def save(name, parts):
    svg = "\n".join(parts + ["</svg>"]) + "\n"
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write(svg)
    cairosvg.svg2png(url=p, write_to=os.path.join(OUT, name + ".png"), scale=2)


# ---------- 圖 1：奇數中心 vs 偶數中心，以及 2n-1 個中心 ----------
def fig_centers():
    p = head(820, 400)
    p.append(text(410, 34, "回文的兩種中心", 22, "middle", weight="bold"))
    # 左：奇數
    x0, y0 = 40, 110
    p.append(text(x0, 78, "奇數長度：expand(i, i)", 17, weight="bold"))
    p.append(text(x0, 98, "中心是「一個字元」", 14, color="#4b5563"))
    for k, ch in enumerate("babad"):
        kind = "center" if k == 1 else "match" if k in (0, 2) else "plain"
        p += box(x0 + k * STEP, y0 + 20, ch, kind, idx=str(k))
    cx = x0 + 1 * STEP + B / 2
    p.append(arrow(cx - 6, y0 + 8, x0 + B / 2 + 4, y0 + 8))
    p.append(arrow(cx + 6, y0 + 8, x0 + 2 * STEP + B / 2 - 4, y0 + 8))
    p.append(text(x0, y0 + 115, "i = 1 → 得到 \"bab\"，長度 3", 15))
    # 右：偶數
    x0 = 450
    p.append(text(x0, 78, "偶數長度：expand(i, i+1)", 17, weight="bold"))
    p.append(text(x0, 98, "中心在「兩個字元之間」", 14, color="#4b5563"))
    for k, ch in enumerate("cbbd"):
        kind = "match" if k in (1, 2) else "plain"
        p += box(x0 + k * STEP, y0 + 20, ch, kind, idx=str(k))
    gx = x0 + 2 * STEP - 2
    p.append(f'<line x1="{gx}" y1="{y0 - 4}" x2="{gx}" y2="{y0 + 72}" stroke="#d97706" stroke-width="3" stroke-dasharray="6,4"/>')
    p.append(arrow(gx - 6, y0 + 8, x0 + STEP + B / 2, y0 + 8))
    p.append(arrow(gx + 6, y0 + 8, x0 + 2 * STEP + B / 2, y0 + 8))
    p.append(text(x0, y0 + 115, "i = 1 → 得到 \"bb\"，長度 2", 15))
    # 下：2n-1 個中心
    y1 = 290
    p.append(f'<line x1="30" y1="{y1 - 40}" x2="790" y2="{y1 - 40}" stroke="#e5e7eb" stroke-width="2"/>')
    p.append(text(40, y1 - 10, "n = 5 時要試的中心：5 個字元 + 4 個間隙 = 2n − 1 = 9 個", 16, weight="bold"))
    x0 = 40
    for k, ch in enumerate("babad"):
        p += box(x0 + k * STEP, y1 + 10, ch, "plain", size=B)
        p.append(f'<circle cx="{x0 + k * STEP + B / 2}" cy="{y1 + 72}" r="7" fill="#d97706"/>')
        if k < 4:
            p.append(f'<circle cx="{x0 + k * STEP + B + 2}" cy="{y1 + 72}" r="7" fill="white" stroke="#d97706" stroke-width="2.5"/>')
    p.append(f'<circle cx="330" cy="{y1 + 40}" r="7" fill="#d97706"/>')
    p.append(text(345, y1 + 46, "字元中心：expand(i, i)", 15))
    p.append(f'<circle cx="560" cy="{y1 + 40}" r="7" fill="white" stroke="#d97706" stroke-width="2.5"/>')
    p.append(text(575, y1 + 46, "間隙中心：expand(i, i+1)", 15))
    p.append(text(330, y1 + 80, "最後一個 i = n−1 的 expand(i, i+1) 一開始就越界，直接回傳 0", 14, color="#4b5563"))
    save("prob5-centers", p)


# ---------- 圖 2：expand(1,1) 在 "babad" 上的逐步追蹤 ----------
def fig_trace():
    p = head(820, 420)
    p.append(text(410, 34, "expand(1, 1) 在 \"babad\" 上怎麼跑", 22, "middle", weight="bold"))
    s = "babad"
    rows = [(1, 1, "s[1] == s[1] ✓　→ l--, r++", "match"),
            (0, 2, "s[0] == s[2]（b == b）✓　→ l--, r++", "match"),
            (-1, 3, "l < 0，越界 → 停", "stop")]
    x0 = 70
    for n, (l, r, msg, kind) in enumerate(rows):
        y = 70 + n * 95
        p.append(text(20, y + 50, f"第{n + 1}輪", 15, color="#4b5563"))
        for idx in range(-1, 5):
            x = x0 + (idx + 1) * STEP
            if idx == -1:
                k = "stop" if idx == l else "dim"
                p += box(x, y + 18, "", k, dashed=True, idx="-1")
                continue
            if idx in (l, r):
                k = kind
            elif l < idx < r:
                k = "match"
            else:
                k = "plain"
            p += box(x, y + 18, s[idx], k, idx=str(idx))
        for name, pos in (("l", l), ("r", r)):
            label = "l, r" if l == r else name
            if l == r and name == "r":
                continue
            p.append(text(x0 + (pos + 1) * STEP + B / 2, y + 10, label, 15, "middle", C[kind][1], "bold"))
        p.append(text(x0 + 6 * STEP + 20, y + 47, msg, 15))
    y = 70 + 3 * 95 + 10
    p.append(f'<rect x="20" y="{y}" width="780" height="54" rx="8" fill="#fffbeb" stroke="#d97706"/>')
    p.append(text(36, y + 22, "停下來時 l、r 都多走了一格，所以回文是 [l+1, r−1]", 15, weight="bold"))
    p.append(text(36, y + 44, "長度 = (r−1) − (l+1) + 1 = r − l − 1 = 3 − (−1) − 1 = 3　→ \"bab\"", 15))
    save("prob5-expand-trace", p)


# ---------- 圖 3：起點公式 bestL = i - (len-1)/2 ----------
def fig_bestl():
    p = head(820, 400)
    p.append(text(410, 34, "從中心 i 和長度 len 算回起點", 22, "middle", weight="bold"))
    cases = [("奇數：s = \"xabcbay\"，i = 3，len = 5", "xabcbay", 3, 1, 5, False,
              "i 左邊有 (5−1)/2 = 2 個字元 → 起點 = 3 − 2 = 1"),
             ("偶數：s = \"xabbay\"，i = 2，len = 4", "xabbay", 2, 1, 4, True,
              "i 是左半的中心，左邊有 4/2 − 1 = 1 個 = (4−1)/2（整數除法）→ 起點 = 2 − 1 = 1")]
    x0 = 40
    for n, (title, s, i, start, ln, even, msg) in enumerate(cases):
        y = 70 + n * 140
        p.append(text(x0, y, title, 17, weight="bold"))
        for k, ch in enumerate(s):
            kind = "center" if k == i else "match" if start <= k < start + ln else "plain"
            p += box(x0 + k * STEP, y + 16, ch, kind, idx=str(k))
        if even:
            gx = x0 + (i + 1) * STEP - 2
            p.append(f'<line x1="{gx}" y1="{y + 8}" x2="{gx}" y2="{y + 68}" stroke="#d97706" stroke-width="3" stroke-dasharray="6,4"/>')
        p.append(text(x0 + start * STEP + B / 2, y + 100, "↑ bestL", 14, "middle", "#2563eb", "bold"))
        p.append(text(x0 + 8 * STEP, y + 46, msg if not even else msg.split("→")[0], 14))
        if even:
            p.append(text(x0 + 8 * STEP, y + 68, "→" + msg.split("→")[1], 14))
    y = 70 + 2 * 140
    p.append(f'<rect x="20" y="{y - 10}" width="780" height="40" rx="8" fill="#fffbeb" stroke="#d97706"/>')
    p.append(text(36, y + 16, "兩種情況都是 bestL = i − (len−1)/2，所以 prob5.cpp:28 一行就夠，不用分開寫", 15, weight="bold"))
    save("prob5-bestl", p)


fig_centers()
fig_trace()
fig_bestl()
print("ok")
