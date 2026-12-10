"""產生 prob9 筆記用的 SVG（原始檔）並用 inkscape 轉成 PNG。用法：python3 figs/prob9-figs.py figs"""
import sys, os, subprocess

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
X = ("#dbeafe", "#2563eb")      # x（還沒處理）
REV = ("#dcfce7", "#16a34a")    # reverse
DIG = ("#fef3c7", "#d97706")    # 這一步的 digit
BAD = ("#fee2e2", "#dc2626")
GRAY = ("#f3f4f6", "#9ca3af")
B = 44


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, w, h, s, colors, fsize=17):
    fill, stroke = colors
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
            text(x + w / 2, y + h / 2 + fsize * 0.36, s, fsize, "middle", "#111827", "bold")]


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    subprocess.run(["inkscape", p, "--export-type=png", f"--export-filename={os.path.join(OUT, name + '.png')}",
                    "--export-dpi=192"], check=True, capture_output=True)


# ---------- 圖 1：整個反轉再比（本解），121 vs 10，加上溢位為什麼可以直接 false ----------
def fig_whole():
    w = 1000
    p = head(w, 560)
    p.append(text(w / 2, 34, "本解：整個數字反轉，再跟原數比", 21, "middle", weight="bold"))

    def run(x0, y0, x):
        orig, rev, steps = x, 0, []
        while x > 0:
            d = x % 10
            steps.append((x, d, rev * 10 + d))
            rev = rev * 10 + d
            x //= 10
        p.append(text(x0, y0, f"x = {orig}", 18, "start", "#111827", "bold"))
        p.append(text(x0 + 60, y0 + 34, "x", 14, "middle", "#4b5563", "bold"))
        p.append(text(x0 + 160, y0 + 34, "digit", 14, "middle", "#4b5563", "bold"))
        p.append(text(x0 + 290, y0 + 34, "reverse", 14, "middle", "#4b5563", "bold"))
        y = y0 + 46
        for xv, d, r in steps:
            p.extend(box(x0 + 10, y, 100, B, str(xv), X))
            p.extend(box(x0 + 130, y, 60, B, str(d), DIG))
            p.extend(box(x0 + 220, y, 140, B, str(r), REV))
            y += 54
        same = rev == orig
        p.append(text(x0 + 185, y + 26, f"{rev} {'==' if same else '!='} {orig} → {'true' if same else 'false'}",
                      18, "middle", "#16a34a" if same else "#dc2626", "bold"))

    run(70, 80, 121)
    run(560, 80, 10)
    p.append(text(560 + 185, 330, "尾巴是 0 的正數，反轉後 0 跑到最前面消失，一定不是回文", 13, "middle", "#6b7280"))

    p.extend(box(70, 390, 860, 120, "", GRAY))
    p.append(text(500, 425, "為什麼反轉溢位時可以直接回傳 false？", 17, "middle", "#111827", "bold"))
    p.append(text(500, 457, "回文反轉後就是自己，而自己 ≤ INT_MAX；反轉會超過 INT_MAX 的數，一定不是回文", 15, "middle", "#374151"))
    p.append(text(500, 487, "例：1000000003 → 3000000001 > INT_MAX，所以不用算完就知道答案", 15, "middle", "#374151"))
    save("prob9-whole", p)


# ---------- 圖 2：只反轉一半（延伸解），1221 和 12321 ----------
def fig_half():
    w = 1000
    p = head(w, 530)
    p.append(text(w / 2, 34, "延伸：只反轉後半，x ≤ reverse 時停，根本不會溢位", 21, "middle", weight="bold"))

    def run(x0, y0, x):
        orig, rev, rows = x, 0, [(x, 0)]
        while x > rev:
            rev = rev * 10 + x % 10
            x //= 10
            rows.append((x, rev))
        p.append(text(x0, y0, f"x = {orig}", 18, "start", "#111827", "bold"))
        p.append(text(x0 + 70, y0 + 34, "x（前半）", 14, "middle", "#4b5563", "bold"))
        p.append(text(x0 + 240, y0 + 34, "reverse（後半倒過來）", 14, "middle", "#4b5563", "bold"))
        y = y0 + 46
        for i, (xv, r) in enumerate(rows):
            last = i == len(rows) - 1
            p.extend(box(x0 + 10, y, 120, B, str(xv), X))
            p.extend(box(x0 + 170, y, 140, B, str(r), REV if last else GRAY))
            p.append(text(x0 + 330, y + 28, "停（x ≤ reverse）" if last else "x > reverse，繼續", 13, "start",
                          "#16a34a" if last else "#6b7280", "bold" if last else "normal"))
            y += 54
        if x == rev:
            msg = f"偶數位：x == reverse（{x} == {rev}）→ true"
        else:
            msg = f"奇數位：x == reverse / 10（{x} == {rev} / 10）→ true"
        p.append(text(x0 + 10, y + 26, msg, 15, "start", "#16a34a", "bold"))
        p.append(text(x0 + 10, y + 50, "中間那一位不用比，丟掉" if x != rev else "", 13, "start", "#6b7280"))

    run(60, 80, 1221)
    run(540, 80, 12321)
    p.append(text(w / 2, 480, "reverse 最多只有一半的位數（≤ 5 位），永遠在 int 範圍內，不需要 overflow 檢查", 15, "middle", "#111827", "bold"))
    p.append(text(w / 2, 508, "要先排除尾巴是 0 的正數（例：10 → x = 0、reverse = 1，會被誤判成 0 == 1 / 10）", 14, "middle", "#6b7280"))
    save("prob9-half", p)


fig_whole()
fig_half()
