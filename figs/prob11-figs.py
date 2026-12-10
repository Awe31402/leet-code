"""產生 prob11 筆記用的 SVG（原始檔）並用 inkscape 轉成 PNG。用法：python3 figs/prob11-figs.py figs"""
import sys, os, subprocess

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
BAR = ("#e5e7eb", "#9ca3af")
LEFT = ("#dbeafe", "#2563eb")
RIGHT = ("#fef3c7", "#d97706")
WATER = "#93c5fd"
GOOD = "#16a34a"
BAD = "#dc2626"


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def rect(x, y, w, h, colors, opacity=1):
    fill, stroke = colors
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.5" opacity="{opacity}"/>'


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    subprocess.run(["inkscape", p, "--export-type=png", f"--export-filename={os.path.join(OUT, name + '.png')}",
                    "--export-dpi=192"], check=True, capture_output=True)


def bars(p, x0, base, h, unit, bw, l=None, r=None, water=True, labels=True):
    """畫一排柱子；l、r 是左右指針，water=True 時畫出兩根之間的水。"""
    if water and l is not None and r is not None:
        wh = min(h[l], h[r]) * unit
        p.append(f'<rect x="{x0 + l * bw + bw / 2}" y="{base - wh}" width="{(r - l) * bw}" height="{wh}" fill="{WATER}" opacity="0.55"/>')
    for i, v in enumerate(h):
        c = LEFT if i == l else RIGHT if i == r else BAR
        p.append(rect(x0 + i * bw + bw * 0.3, base - v * unit, bw * 0.4, v * unit, c))
        if labels:
            p.append(text(x0 + i * bw + bw / 2, base + 16, str(v), 12, "middle", "#4b5563"))


# ---------- 圖 1：例 1 的雙指針每一步 ----------
def fig_steps():
    h = [1, 8, 6, 2, 5, 4, 8, 3, 7]
    steps, l, r, best = [], 0, len(h) - 1, 0
    while l < r:
        a = min(h[l], h[r]) * (r - l)
        best = max(best, a)
        steps.append((l, r, a, best))
        if h[l] < h[r]:
            l += 1
        else:
            r -= 1
    cols, cw, ch = 4, 250, 200
    w = cols * cw + 40
    p = head(w, 70 + 2 * ch + 50)
    p.append(text(w / 2, 34, "雙指針：每一步把「比較矮」的那根往內移（例 1，height = [1,8,6,2,5,4,8,3,7]）", 19, "middle", weight="bold"))
    for k, (l, r, a, best) in enumerate(steps):
        x0 = 20 + (k % cols) * cw
        y0 = 60 + (k // cols) * ch
        bw = 24
        base = y0 + 150
        bars(p, x0 + 10, base, h, 14, bw, l, r)
        mv = "移 left" if h[l] < h[r] else "移 right"
        win = a == best and a == 49
        p.append(text(x0 + 10, y0 + 12, f"第 {k + 1} 步", 14, "start", "#111827", "bold"))
        p.append(text(x0 + 10, base + 36, f"min({h[l]},{h[r]})×{r - l} = {a}", 13, "start", GOOD if win else "#111827", "bold" if win else "normal"))
        p.append(text(x0 + 150, base + 36, f"→ {mv}", 13, "start", "#6b7280"))
    p.append(text(w / 2, 70 + 2 * ch + 30, "藍 = left、橙 = right、淺藍 = 這一步裝的水。第 2 步拿到 49，之後都比 49 小；全程只看 8 對，不是 36 對", 14, "middle", "#374151"))
    save("prob11-steps", p)


# ---------- 圖 2：為什麼移矮的那根是安全的 ----------
def fig_why():
    w = 1000
    p = head(w, 510)
    p.append(text(w / 2, 34, "為什麼可以丟掉比較矮的那根？", 21, "middle", weight="bold"))
    h = [3, 5, 8, 4, 7, 6]
    L, R = 0, 5
    # 左：目前這對
    x0, base, unit, bw = 40, 370, 25, 70
    bars(p, x0, base, h, unit, bw, L, R)
    p.append(text(x0 + 3 * bw, 80, f"現在：left 高 {h[L]}，right 高 {h[R]}，寬 {R - L}", 16, "middle", "#111827", "bold"))
    p.append(text(x0 + 3 * bw, 104, f"面積 = min({h[L]},{h[R]}) × {R - L} = {min(h[L], h[R]) * (R - L)}", 15, "middle", "#374151"))
    p.append(text(x0 + 3 * bw, base + 50, "left 比較矮 → 它是卡住水位的那根", 15, "middle", BAD, "bold"))

    # 右：left 跟其他所有 k 配
    tx = 500
    p.append(text(tx, 90, "left 跟 right 左邊任何一根 k 配，會怎樣？", 16, "start", "#111827", "bold"))
    lines = [
        ("寬度：k − left  <  right − left", "一定變窄"),
        ("高度：min(h[left], h[k])  ≤  h[left]", "不可能比 3 高"),
        ("面積：一定 ≤ 現在的 15", "所以全部不用算"),
    ]
    y = 140
    for a, b in lines:
        p.append(text(tx, y, a, 15, "start", "#111827"))
        p.append(text(tx + 330, y, b, 14, "start", BAD, "bold"))
        y += 40
    p.append(f'<rect x="{tx - 10}" y="{y - 10}" width="470" height="110" rx="8" fill="#f3f4f6" stroke="#9ca3af"/>')
    p.append(text(tx + 225, y + 22, "結論：left 已經用到最好了，可以直接丟掉 → ++left", 15, "middle", GOOD, "bold"))
    p.append(text(tx + 225, y + 52, "反過來，如果移高的 right：寬度變小、高度還是被 3 卡住", 14, "middle", "#374151"))
    p.append(text(tx + 225, y + 78, "只會更小，所以不能移高的", 14, "middle", "#374151"))
    p.append(text(w / 2, 485, "每一步丟掉一根柱子，n 根柱子最多 n − 1 步 → O(n)", 16, "middle", "#111827", "bold"))
    save("prob11-why", p)


fig_steps()
fig_why()
