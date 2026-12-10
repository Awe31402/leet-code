"""產生 prob7 筆記用的 SVG（原始檔）並用 inkscape 轉成 PNG。用法：python3 figs/prob7-figs.py figs"""
import sys, os, subprocess

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
X = ("#dbeafe", "#2563eb")      # x（還沒處理的部分）
DIG = ("#fef3c7", "#d97706")    # 這一步拿出來的 digit
RES = ("#dcfce7", "#16a34a")    # result
BAD = ("#fee2e2", "#dc2626")
OK = ("#dcfce7", "#16a34a")
WARN = ("#fef3c7", "#d97706")


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>',
            '<defs><marker id="ar" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#9ca3af"/></marker></defs>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, w, h, s, colors, fsize=18):
    fill, stroke = colors
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
            text(x + w / 2, y + h / 2 + fsize * 0.36, s, fsize, "middle", "#111827", "bold")]


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    subprocess.run(["inkscape", p, "--export-type=png", f"--export-filename={os.path.join(OUT, name + '.png')}",
                    "--export-dpi=192"], check=True, capture_output=True)


# ---------- 圖 1：reverse(-123) 每一步的 x、digit、result ----------
def fig_steps():
    x, result, rows = -123, 0, []
    while x != 0:
        d = int(x - int(x / 10) * 10)   # 跟 C++ 一樣往 0 截斷
        x = int(x / 10)
        rows.append((d, x, result, result * 10 + d))
        result = result * 10 + d
    w = 940
    p = head(w, 120 + 70 * len(rows) + 70)
    p.append(text(w / 2, 34, "reverse(-123)：每一步從 x 尾巴拿一位，接到 result 尾巴", 21, "middle", weight="bold"))
    cols = [(150, "digit = x % 10"), (370, "x /= 10"), (640, "result = result × 10 + digit")]
    for cx, t in cols:
        p.append(text(cx, 82, t, 15, "middle", "#4b5563", "bold"))
    y = 100
    prev_x = -123
    for i, (d, nx, before, after) in enumerate(rows):
        p.append(text(40, y + 30, f"第 {i + 1} 步", 15, "start", "#6b7280"))
        p += box(100, y, 100, 44, str(d), DIG)
        p += box(300, y, 140, 44, f"{prev_x} → {nx}", X, 16)
        p += box(520, y, 240, 44, f"{before} × 10 + ({d}) = {after}", RES, 16)
        prev_x = nx
        y += 70
    p.append(text(w / 2, y + 16, "C++ 的 % 跟著被除數的正負號：-123 % 10 = -3，不是 7", 16, "middle", weight="bold"))
    p.append(text(w / 2, y + 44, "所以負數不用特別處理：digit 全是負的，result 自然就是負的", 15, "middle", "#4b5563"))
    save("prob7-steps", p)


# ---------- 圖 2：乘 10 之前，result 落在哪裡會溢位 ----------
def fig_bound():
    w = 1000
    p = head(w, 470)
    p.append(text(w / 2, 34, "乘 10 之前先檢查：result × 10 + digit 會不會超出 int", 21, "middle", weight="bold"))

    def band(y, label, cells):
        p.append(text(40, y + 30, label, 16, "start", "#111827", "bold"))
        x = 200
        for wd, t, col in cells:
            p.extend(box(x, y, wd, 46, t, col, 15))
            x += wd + 8

    band(80, "正數這邊", [
        (240, "result < 214748364：安全", OK),
        (280, "== 214748364：看 digit", WARN),
        (220, "> 214748364：一定溢位", BAD),
    ])
    p.append(text(200 + 248 + 140, 150, "digit ≤ 7 安全（2147483647 最後一位是 7）", 14, "middle", "#92400e"))

    band(190, "負數這邊", [
        (240, "result > -214748364：安全", OK),
        (280, "== -214748364：看 digit", WARN),
        (220, "< -214748364：一定溢位", BAD),
    ])
    p.append(text(200 + 248 + 140, 260, "digit ≥ -8 安全（-2147483648 最後一位是 8）", 14, "middle", "#92400e"))

    p.append(text(w / 2, 320, "INT_MAX / 10 = 214748364、INT_MIN / 10 = -214748364（C++ 除法往 0 截斷）", 15, "middle", "#4b5563"))
    p.append(text(w / 2, 362, "黃色那格其實碰不到 digit 超標：result 已經是 9 位數時，", 16, "middle", weight="bold"))
    p.append(text(w / 2, 390, "digit 是原數字的第一位，int 的第一位最多是 2，不可能 > 7", 16, "middle", weight="bold"))
    p.append(text(w / 2, 426, "唯一走到黃格的輸入：±1463847412，digit = ±1 → ±2147483641（不溢位）", 15, "middle", "#4b5563"))
    save("prob7-bound", p)


fig_steps()
fig_bound()
