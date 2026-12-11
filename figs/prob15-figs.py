"""產生 prob15 筆記用的 SVG（原始檔）並轉成 PNG。用法：python3 figs/prob15-figs.py figs"""
import sys, os
import cairosvg

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
I_ = ("#dbeafe", "#2563eb")
J_ = ("#fef3c7", "#d97706")
K_ = ("#dcfce7", "#16a34a")
BAD = ("#fee2e2", "#dc2626")
SKIP = ("#f3f4f6", "#9ca3af")
PLAIN = ("#ffffff", "#d1d5db")
B, STEP = 46, 54


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>',
            '<defs><marker id="ar" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#16a34a"/></marker></defs>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, ch, colors, fsize=19, w=B):
    fill, stroke = colors
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{B}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
            text(x + w / 2, y + B / 2 + fsize * 0.36, ch, fsize, "middle", "#111827", "bold")]


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    cairosvg.svg2png(url=p, write_to=os.path.join(OUT, name + ".png"), scale=2)


# ---------- 圖 1：框架。排序、建表（值 → 最後 index），兩層迴圈 + 查 complement ----------
def fig_frame():
    nums = [-4, -1, -1, 0, 1, 2]
    last = {}
    for k, v in enumerate(nums):
        last[v] = k
    w = 900
    p = head(w, 470)
    p.append(text(w / 2, 34, "排序後固定前兩個數，第三個數用雜湊表查：值存在，而且位置在 j 後面", 20, "middle", weight="bold"))
    x0, y0 = 220, 90
    p.append(text(x0 - 20, y0 + 30, "排序後", 15, "end", "#4b5563", "bold"))
    i, j = 1, 3          # -1, 0 → complement 1 在 index 4
    k = last[-(nums[i] + nums[j])]
    for t, v in enumerate(nums):
        col = I_ if t == i else J_ if t == j else K_ if t == k else PLAIN
        p += box(x0 + t * STEP, y0, str(v), col)
        p.append(text(x0 + t * STEP + B / 2, y0 - 10, str(t), 13, "middle", "#6b7280"))
    for t, lab, c in ((i, "i", "#2563eb"), (j, "j", "#d97706"), (k, "第三個", "#16a34a")):
        p.append(text(x0 + t * STEP + B / 2, y0 + B + 22, lab, 14, "middle", c, "bold"))
    # map
    my = 210
    p.append(text(x0 - 20, my + 28, "numberMap", 15, "end", "#4b5563", "bold"))
    p.append(text(x0 - 20, my + 48, "值 → 最後 index", 12, "end", "#6b7280"))
    for t, (v, idx) in enumerate(sorted(last.items())):
        hit = v == -(nums[i] + nums[j])
        p += box(x0 + t * 92, my, f"{v} → {idx}", K_ if hit else PLAIN, fsize=16, w=82)
    p.append(text(x0 + 92 + 41, my + B + 20, "兩個 -1 只留一筆（最後的 index 2）", 13, "middle", "#6b7280"))
    ty = 310
    p.append(text(w / 2, ty, "i = 1（-1）、j = 3（0）→ complement = −(−1 + 0) = 1", 17, "middle", weight="bold"))
    p.append(text(w / 2, ty + 30, "numberMap[1] = 4 > j = 3 → 加入 [-1, 0, 1]", 17, "middle", "#16a34a", "bold"))
    p.append(text(w / 2, ty + 72, "「> j」同時保證兩件事：第三個數不會重用 i、j 那一格；三個數依位置排好，值也是由小到大", 15, "middle", "#4b5563"))
    p.append(text(w / 2, ty + 100, "存「最後」的 index：同一個值有好幾個時，只要最後那個在 j 後面就能用", 15, "middle", "#4b5563"))
    save("prob15-frame", p)


# ---------- 圖 2：重複解從哪來：三個選擇點 ----------
def fig_dedup():
    w = 960
    p = head(w, 560)
    p.append(text(w / 2, 34, "重複解來自「相同的值在不同位置」：三個選擇點都要去重", 21, "middle", weight="bold"))
    # 上：[0,0,0,0] 第一版
    x0, y0 = 250, 80
    p.append(text(60, y0 + 30, "第一版 [0,0,0,0]", 16, "start", "#dc2626", "bold"))
    rows = [(0, 1, 3), (1, 2, 3)]
    for r, (i, j, k) in enumerate(rows):
        y = y0 + r * 60
        for t in range(4):
            col = I_ if t == i else J_ if t == j else K_ if t == k else PLAIN
            p += box(x0 + t * STEP, y, "0", col)
        p.append(text(x0 + 4 * STEP + 14, y + 30, f"i={i} j={j} → [0,0,0]", 16, "start", "#dc2626", "bold"))
    p.append(text(x0 + 4 * STEP + 210, y0 + 60, "i 換了位置，值還是 0", 14, "start", "#dc2626"))
    p.append(text(x0 + 4 * STEP + 210, y0 + 82, "→ 同一組又找一次", 14, "start", "#dc2626"))
    # 中：表格
    ty = 240
    hdr = ["選擇點", "第一版", "修正版"]
    cx = [140, 420, 720]
    for k, h in enumerate(hdr):
        p.append(text(cx[k], ty, h, 15, "middle", "#6b7280", "bold"))
    data = [
        ("第一個數 i", "沒有去重 → [0,0,0] 兩次", "nums[i] == nums[i-1] 就跳過", "#dc2626"),
        ("第二個數 j", "用 break 擋，但漏解", "j > i+1 且 nums[j] == nums[j-1] 就跳過", "#dc2626"),
        ("第三個數", "numberMap 一個值一筆，天然去重", "同左", "#16a34a"),
    ]
    for r, (a, b, c, col) in enumerate(data):
        y = ty + 34 + r * 34
        p.append(text(cx[0], y, a, 15, "middle", weight="bold"))
        p.append(text(cx[1], y, b, 15, "middle", col))
        p.append(text(cx[2], y, c, 15, "middle", "#16a34a"))
    # 下：[-2,0,1,1,2] break 漏解
    y1 = 400
    nums = [-2, 0, 1, 1, 2]
    p.append(text(60, y1 + 30, "第一版 [-2,0,1,1,2]", 16, "start", "#dc2626", "bold"))
    for t, v in enumerate(nums):
        col = I_ if t == 0 else J_ if t == 1 else K_ if t == 4 else PLAIN
        p += box(x0 + t * STEP, y1, str(v), col)
    p.append(text(x0 + 5 * STEP + 14, y1 + 20, "i=0 j=1 → [-2,0,2]，break", 16, "start", "#111827", "bold"))
    p.append(text(x0 + 5 * STEP + 14, y1 + 44, "j=2 的 [-2,1,1] 根本沒試到", 16, "start", "#dc2626", "bold"))
    p.append(text(w / 2, 520, "break 是兩數之和「只有一組解」的習慣；這題要所有解，去重要靠跳過相同的值，不能靠提早離開", 15, "middle", "#4b5563"))
    save("prob15-dedup", p)


fig_frame()
fig_dedup()
