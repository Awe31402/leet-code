"""產生 prob8 筆記用的 SVG（原始檔）並用 inkscape 轉成 PNG。用法：python3 figs/prob8-figs.py figs"""
import sys, os, subprocess

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
SKIP = ("#f3f4f6", "#9ca3af")   # 跳過的空白
SIGN = ("#fef3c7", "#d97706")   # 符號
DIG = ("#dbeafe", "#2563eb")    # 數字
STOP = ("#fee2e2", "#dc2626")   # 停下來的那個字元
IGN = ("#ffffff", "#e5e7eb")    # 停下來之後的字元，沒讀
OK = ("#dcfce7", "#16a34a")
B = 44


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>',
            '<defs><marker id="ar" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#6b7280"/></marker></defs>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, w, h, s, colors, fsize=18, dashed=False):
    fill, stroke = colors
    d = ' stroke-dasharray="5,4"' if dashed else ""
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"{d}/>',
            text(x + w / 2, y + h / 2 + fsize * 0.36, s, fsize, "middle", "#111827", "bold")]


def arrow(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#6b7280" stroke-width="2" marker-end="url(#ar)"/>'


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    subprocess.run(["inkscape", p, "--export-type=png", f"--export-filename={os.path.join(OUT, name + '.png')}",
                    "--export-dpi=192"], check=True, capture_output=True)


def classify(s):
    """跟 prob8.cpp 一樣的規則，回傳每個字元的角色"""
    roles, started, stopped = [], False, False
    for c in s:
        if stopped:
            roles.append("ign")
        elif c == " " and not started:
            roles.append("skip")
        elif c in "+-":
            if started:
                roles.append("stop"); stopped = True
            else:
                roles.append("sign"); started = True
        elif c.isdigit():
            roles.append("dig"); started = True
        else:
            roles.append("stop"); stopped = True
    return roles


# ---------- 圖 1：三個階段，加上幾個例子每個字元的角色 ----------
def fig_phases():
    w = 1000
    p = head(w, 600)
    p.append(text(w / 2, 34, "myAtoi：跳空白 → 最多一個符號 → 讀數字 → 遇到別的就停", 21, "middle", weight="bold"))
    # 上半：階段
    xs = [60, 290, 520, 760]
    labels = [("跳過開頭空白", SKIP), ("讀一個 + / -", SIGN), ("讀數字", DIG), ("停", STOP)]
    for x, (t, col) in zip(xs, labels):
        p += box(x, 70, 180, 50, t, col, 17)
    for a, b in zip(xs, xs[1:]):
        p.append(arrow(a + 184, 95, b - 4, 95))
    p.append(text(150, 145, "hasStarted = false", 14, "middle", "#6b7280"))
    p.append(text(495, 145, "第一個符號或數字 → hasStarted = true", 14, "middle", "#6b7280"))
    p.append(text(850, 145, "空白、字母、第二個符號、結尾", 14, "middle", "#6b7280"))
    p.append(text(w / 2, 175, "（符號可以沒有：空白後面直接是數字也行）", 14, "middle", "#6b7280"))

    # 下半：例子
    cols = {"skip": SKIP, "sign": SIGN, "dig": DIG, "stop": STOP, "ign": IGN}
    examples = [("  -13+8", "-13"), ("+-12", "0"), ("  +0 123", "0"), ("4193 with", "4193"), ("words 987", "0")]
    y = 210
    for s, ans in examples:
        p.append(text(40, y + 29, f"\"{s}\"", 16, "start", "#4b5563", "bold"))
        roles = classify(s)
        for i, (c, r) in enumerate(zip(s, roles)):
            p += box(230 + i * 50, y, B, B, "␣" if c == " " else c, cols[r], 18, dashed=(r == "ign"))
        p.append(text(230 + 10 * 50 + 30, y + 29, f"→ {ans}", 18, "start", "#111827", "bold"))
        y += 64
    p.append(text(w / 2, y + 22, "灰：跳過　黃：符號　藍：數字　紅：停在這裡　虛線：沒讀到", 14, "middle", "#6b7280"))
    save("prob8-phases", p)


# ---------- 圖 2：result 一律累加成正數，結尾才加負號 ----------
def fig_clamp():
    w = 1000
    p = head(w, 440)
    p.append(text(w / 2, 34, "result 一律當正數累加，結尾才變號；溢位時直接回傳上下限", 21, "middle", weight="bold"))
    rows = [
        ("\"2147483647\"", "214748364 × 10 + 7", "7 ≤ 7，安全", OK, "2147483647"),
        ("\"2147483648\"", "214748364 × 10 + 8", "8 > 7，溢位", STOP, "INT_MAX"),
        ("\"-2147483647\"", "214748364 × 10 + 7", "安全，最後 -result", OK, "-2147483647"),
        ("\"-2147483648\"", "214748364 × 10 + 8", "8 > 7，溢位", SIGN, "INT_MIN ✔"),
    ]
    p.append(text(150, 82, "輸入", 15, "middle", "#4b5563", "bold"))
    p.append(text(420, 82, "最後一步", 15, "middle", "#4b5563", "bold"))
    p.append(text(670, 82, "overflow(result, digit)", 15, "middle", "#4b5563", "bold"))
    p.append(text(885, 82, "回傳", 15, "middle", "#4b5563", "bold"))
    y = 100
    for inp, step, verdict, col, out in rows:
        p.append(text(150, y + 29, inp, 16, "middle", "#111827", "bold"))
        p += box(300, y, 240, B, step, DIG, 16)
        p += box(570, y, 200, B, verdict, col, 15)
        p.append(text(885, y + 29, out, 17, "middle", "#111827", "bold"))
        y += 60
    p.append(text(w / 2, y + 28, "\"-2147483648\" 其實沒有超出 int，但正數 result 裝不下 2147483648，所以走溢位那條路。", 15, "middle", weight="bold"))
    p.append(text(w / 2, y + 56, "剛好「夾到下限」的值就是 INT_MIN 本身，答案碰巧是對的（黃色）。", 15, "middle", weight="bold"))
    p.append(text(w / 2, y + 86, "因為 result 永遠 ≥ 0，overflow 的負數那個 if 在這題不會成立", 14, "middle", "#6b7280"))
    save("prob8-clamp", p)


fig_phases()
fig_clamp()
