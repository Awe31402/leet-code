"""產生 prob16 筆記用的 SVG（原始檔）並轉成 PNG。用法：python3 figs/prob16-figs.py figs"""
import sys, os
import cairosvg

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
PATH = ("#dbeafe", "#2563eb")
BEST = ("#dcfce7", "#16a34a")
CUT = ("#f3f4f6", "#e5e7eb")
PLAIN = ("#ffffff", "#d1d5db")
BAD = ("#fee2e2", "#dc2626")
I_ = ("#fef3c7", "#d97706")


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def rect(x, y, w, h, colors, rx=5):
    fill, stroke = colors
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    cairosvg.svg2png(url=p, write_to=os.path.join(OUT, name + ".png"), scale=2)


# ---------- 圖 1：固定 i 後，(l, r) 的總和表；每一步刪掉一列或一欄 ----------
def fig_matrix():
    nums = sorted([4, 0, 5, -5, 3, 3, 0, -4, -5])   # [-5,-5,-4,0,0,3,3,4,5]
    target, i = -2, 0
    n = len(nums)
    # 走一次雙指針，記錄路徑和每一步刪掉什麼
    path, l, r = [], i + 1, n - 1
    best = None
    while l < r:
        s = nums[i] + nums[l] + nums[r]
        if best is None or abs(s - target) < abs(best - target):
            best = s
        path.append((l, r, s))
        if s < target:
            l += 1
        elif s > target:
            r -= 1
        else:
            break
    on_path = {(a, b) for a, b, _ in path}
    # 每一格什麼時候被刪
    cut = set()
    for a, b, s in path:
        if s < target:      # 刪掉第 a 列中 b 左邊的格子
            cut |= {(a, c) for c in range(a + 1, b)}
        elif s > target:    # 刪掉第 b 欄中 a 下面的格子
            cut |= {(c, b) for c in range(a + 1, b)}
    C = 46
    w = 980
    p = head(w, 600)
    p.append(text(w / 2, 34, f"固定 i（nums[0] = −5），target = −2：(l, r) 所有組合的總和", 20, "middle", weight="bold"))
    x0, y0 = 170, 110
    # 欄標題 r、列標題 l
    for c in range(i + 2, n):
        p.append(text(x0 + (c - i - 2) * C + C / 2, y0 - 26, f"r={c}", 12, "middle", "#6b7280"))
        p.append(text(x0 + (c - i - 2) * C + C / 2, y0 - 8, str(nums[c]), 14, "middle", "#111827", "bold"))
    for a in range(i + 1, n - 1):
        p.append(text(x0 - 46, y0 + (a - i - 1) * C + C / 2 + 5, f"l={a}", 12, "end", "#6b7280"))
        p.append(text(x0 - 10, y0 + (a - i - 1) * C + C / 2 + 5, str(nums[a]), 14, "end", "#111827", "bold"))
    for a in range(i + 1, n - 1):
        for c in range(i + 2, n):
            x, y = x0 + (c - i - 2) * C, y0 + (a - i - 1) * C
            if c <= a:
                continue
            s = nums[i] + nums[a] + nums[c]
            if (a, c) in on_path:
                col = BEST if s == best else PATH
            elif (a, c) in cut:
                col = CUT
            else:
                col = PLAIN
            p.append(rect(x + 2, y + 2, C - 4, C - 4, col))
            p.append(text(x + C / 2, y + C / 2 + 5, str(s), 14, "middle",
                          "#9ca3af" if col == CUT else "#111827", "bold" if (a, c) in on_path else "normal"))
    # 路徑序號
    for k, (a, b, s) in enumerate(path):
        x, y = x0 + (b - i - 2) * C, y0 + (a - i - 1) * C
        p.append(f'<circle cx="{x + C - 8}" cy="{y + 9}" r="8" fill="#2563eb"/>')
        p.append(text(x + C - 8, y + 13, str(k + 1), 10, "middle", "#ffffff", "bold"))
    # 說明
    tx = x0 + 8 * C + 40
    p.append(text(tx, y0 + 4, "表的性質（排序過）：", 15, "start", weight="bold"))
    p.append(text(tx, y0 + 30, "往右（r 變大）總和變大", 14, "start", "#4b5563"))
    p.append(text(tx, y0 + 54, "往下（l 變大）總和變大", 14, "start", "#4b5563"))
    p.append(text(tx, y0 + 96, "從右上角出發：", 15, "start", weight="bold"))
    p.append(text(tx, y0 + 122, "sum < target → 這一列左邊", 14, "start", "#4b5563"))
    p.append(text(tx, y0 + 144, "    全都更小，整列刪掉，l++", 14, "start", "#4b5563"))
    p.append(text(tx, y0 + 170, "sum > target → 這一欄下面", 14, "start", "#4b5563"))
    p.append(text(tx, y0 + 192, "    全都更大，整欄刪掉，r--", 14, "start", "#4b5563"))
    steps = "  ".join(f"{k+1}:{s}" for k, (_, _, s) in enumerate(path))
    p.append(text(tx, y0 + 236, "走過的格子（藍）：", 15, "start", weight="bold"))
    p.append(text(tx, y0 + 262, steps, 14, "start", "#2563eb"))
    p.append(text(tx, y0 + 296, f"這個 i 最接近的是 {best}（綠）", 15, "start", "#16a34a", "bold"))
    yb = y0 + 7 * C + 40
    p.append(text(w / 2, yb, "灰：被刪掉、沒算過的格子　白：第 5 步總和剛好等於 target，提早回傳，沒走到", 15, "middle", "#4b5563"))
    yb += 28
    p.append(text(w / 2, yb, "每走一步刪一整列或一整欄，所以每個 i 最多走 n 步", 15, "middle", "#4b5563"))
    p.append(text(w / 2, yb + 28, "被刪的格子不可能比走過的格子更接近 target：它們跟 target 在同一側，而且更遠", 15, "middle", "#4b5563"))
    p.append(text(w / 2, yb + 64, "28 格只算了 " + str(len(path)) + " 格；n 個 i 各走 O(n) 步 → 總共 O(n²)", 17, "middle", weight="bold"))
    save("prob16-matrix", p)


# ---------- 圖 2：第一版為什麼會卡死 ----------
def fig_stuck():
    nums = [-5, -5, -4, 0, 0, 3, 3, 4, 5]
    target = -2
    l, r = 0, 8
    x = target - nums[l] - nums[r]
    B, S = 48, 58
    w = 900
    p = head(w, 400)
    p.append(text(w / 2, 34, "第一版只有 left、right 兩個指針，第三個數寫死成 nums[left+1]", 20, "middle", weight="bold"))
    x0, y0 = 170, 90
    for k, v in enumerate(nums):
        col = I_ if k in (l, r) else (BAD if k in (l + 1, r - 1) else PLAIN)
        p.append(rect(x0 + k * S, y0, B, B, col, 6))
        p.append(text(x0 + k * S + B / 2, y0 + 31, str(v), 19, "middle", weight="bold"))
        p.append(text(x0 + k * S + B / 2, y0 - 10, str(k), 12, "middle", "#6b7280"))
    for k, lab in ((l, "left"), (r, "right"), (l + 1, "left+1"), (r - 1, "right−1")):
        p.append(text(x0 + k * S + B / 2, y0 + B + 22, lab, 13, "middle", "#d97706" if k in (l, r) else "#dc2626", "bold"))
    y1 = 210
    p.append(text(w / 2, y1, f"x = target − nums[left] − nums[right] = −2 − (−5) − 5 = {x}", 17, "middle", weight="bold"))
    p.append(text(w / 2, y1 + 32, f"left++ 要 x ≥ nums[right−1] = {nums[r-1]}：不成立", 16, "middle", "#dc2626"))
    p.append(text(w / 2, y1 + 58, f"right-- 要 x ≤ nums[left+1] = {nums[l+1]}：不成立", 16, "middle", "#dc2626"))
    p.append(text(w / 2, y1 + 96, "兩個 if 都不成立 → left、right 都不動 → 下一輪一模一樣 → 無窮迴圈", 17, "middle", "#dc2626", "bold"))
    p.append(text(w / 2, y1 + 132, "只要 x 落在 nums[left+1] 和 nums[right−1] 之間就會卡住；隨機測資 45% 卡死", 15, "middle", "#4b5563"))
    p.append(text(w / 2, y1 + 158, "while 迴圈的每一輪都必須「保證」有東西在動，不能只是「通常」會動", 15, "middle", "#4b5563"))
    save("prob16-stuck", p)


fig_matrix()
fig_stuck()
