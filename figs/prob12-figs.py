"""產生 prob12 筆記用的三張 SVG（原始檔）並轉成 PNG。用法：python3 figs/prob12-figs.py figs"""
import sys, os
import cairosvg

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
# (底色, 框線)
ONE = ("#dbeafe", "#2563eb")
FIVE = ("#fef3c7", "#d97706")
TEN = ("#dcfce7", "#16a34a")
PLAIN = ("#ffffff", "#6b7280")
NEW = ("#fef3c7", "#d97706")
BAD = ("#fee2e2", "#dc2626")
B, STEP = 44, 48


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, ch, colors=PLAIN, dashed=False, size=B, fsize=22):
    fill, stroke = colors
    d = ' stroke-dasharray="5,4"' if dashed else ""
    return [f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"{d}/>',
            text(x + size / 2, y + size / 2 + fsize * 0.36, ch, fsize, "middle", "#9ca3af" if dashed else "#111827", "bold")]


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    cairosvg.svg2png(url=p, write_to=os.path.join(OUT, name + ".png"), scale=2)


SYM = "IVXLCDM"


# ---------- 圖 1：symbols 陣列與每一位的「一、五、十」視窗 ----------
def fig_window():
    p = head(820, 540)
    p.append(text(410, 34, "symbols[] 上的滑動視窗：每一位用三個字母", 22, "middle", weight="bold"))
    x0, y0 = 170, 70
    p.append(text(x0 - 20, y0 + 30, "symbols[]", 16, "end", "#4b5563", "bold"))
    for k in range(9):
        if k < 7:
            p += box(x0 + k * STEP, y0, SYM[k])
        else:
            p += box(x0 + k * STEP, y0, "?", BAD, dashed=True)
        p.append(text(x0 + k * STEP + B / 2, y0 + B + 18, str(k), 13, "middle", "#6b7280"))
    p.append(text(x0 + 7 * STEP + B, y0 + B + 38, "陣列只有 0..6", 13, "middle", "#dc2626"))
    rows = [("個位", 0, "1, 5, 10"), ("十位", 2, "10, 50, 100"), ("百位", 4, "100, 500, 1000"), ("千位", 6, "1000")]
    for r, (name, i, vals) in enumerate(rows):
        y = y0 + 110 + r * 72
        p.append(text(x0 - 20, y + 22, f"{name}  i = {i}", 16, "end", weight="bold"))
        for k, (role, col) in enumerate((("一", ONE), ("五", FIVE), ("十", TEN))):
            idx = i + k
            if idx < 7:
                p += box(x0 + idx * STEP, y, SYM[idx], col)
            else:
                p += box(x0 + idx * STEP, y, "?", BAD, dashed=True)
            p.append(text(x0 + idx * STEP + B / 2, y + B + 16, role, 13, "middle", col[1], "bold"))
        nx = x0 + 9 * STEP + 16
        if i < 6:
            p.append(text(nx, y + 28, f"= {vals}", 15))
        else:
            p.append(text(nx, y + 18, "千位只有 0~3（≤ 3999）", 15, color="#dc2626"))
            p.append(text(nx, y + 40, "只用「一」，碰不到 7、8", 15, color="#dc2626"))
    y = y0 + 110 + 4 * 72 + 12
    p.append(f'<rect x="20" y="{y}" width="780" height="40" rx="8" fill="#fffbeb" stroke="#d97706"/>')
    p.append(text(36, y + 26, "相鄰兩位共用一個字母（X、C、M 既是下一位的「十」，也是上一位的「一」）→ 所以 i += 2", 15, weight="bold"))
    save("prob12-window", p)


# ---------- 圖 2：0~9 每個數字用「一、五、十」怎麼拼 ----------
def fig_patterns():
    pats = ["", "1", "11", "111", "15", "5", "51", "511", "5111", "1T"]
    branch = ["1~3 分支（迴圈 0 次）", "1~3 分支", "1~3 分支", "1~3 分支", "digit == 4",
              "5~8 分支", "5~8 分支", "5~8 分支", "5~8 分支", "digit == 9"]
    lines = ["prob12.cpp:33", "", "", "", "prob12.cpp:28", "prob12.cpp:19", "", "", "", "prob12.cpp:14"]
    p = head(860, 560)
    p.append(text(430, 34, "每一位數字 0~9 的拼法（只看「一、五、十」三個角色）", 22, "middle", weight="bold"))
    cols = [50, 130, 330, 480]
    for x, h in zip(cols, ["數字", "拼法", "十位的例子", "程式哪個分支處理"]):
        p.append(text(x, 76, h, 15, color="#4b5563", weight="bold"))
    tens = {"1": ("X", ONE), "5": ("L", FIVE), "T": ("C", TEN)}
    roles = {"1": ("一", ONE), "5": ("五", FIVE), "T": ("十", TEN)}
    for d in range(10):
        y = 90 + d * 44
        if d in (4, 5, 9):
            p.append(f'<rect x="40" y="{y - 2}" width="800" height="42" rx="6" fill="#f9fafb"/>')
        p.append(text(cols[0] + 14, y + 27, str(d), 20, "middle", weight="bold"))
        for k, c in enumerate(pats[d]):
            p += box(cols[1] + k * 40, y + 2, roles[c][0], roles[c][1], size=36, fsize=17)
        ex = "".join(tens[c][0] for c in pats[d]) or "（空）"
        p.append(text(cols[2], y + 27, f"{d * 10} → {ex}", 17))
        p.append(text(cols[3], y + 27, branch[d], 15))
        if lines[d]:
            p.append(text(cols[3] + 230, y + 27, lines[d], 13, color="#6b7280"))
    save("prob12-patterns", p)


# ---------- 圖 3：1994 逐輪追蹤 ----------
def fig_trace():
    rounds = [(1994, 4, 0, "IV", ""), (199, 9, 2, "XC", "IV"), (19, 9, 4, "CM", "XCIV"), (1, 1, 6, "M", "CMXCIV")]
    p = head(820, 470)
    p.append(text(410, 34, "intToRoman(1994)：從個位往高位，每輪把新的一段接在 result 前面", 20, "middle", weight="bold"))
    hx = [30, 110, 180, 240, 380, 470]
    for x, h in zip(hx, ["num", "digit", "i", "視窗(一五十)", "這一位", "result（橘色＝這輪接上的）"]):
        p.append(text(x, 76, h, 14, color="#4b5563", weight="bold"))
    for r, (num, d, i, piece, old) in enumerate(rounds):
        y = 92 + r * 72
        p.append(text(hx[0], y + 28, str(num), 17))
        p.append(text(hx[1] + 16, y + 28, str(d), 17, "middle", "#d97706", "bold"))
        p.append(text(hx[2] + 6, y + 28, str(i), 17))
        win = "".join(SYM[k] if k < 7 else "-" for k in range(i, i + 3))
        p.append(text(hx[3], y + 28, f"{win[0]} {win[1]} {win[2]}", 17))
        p.append(text(hx[4], y + 28, piece, 18, weight="bold"))
        for k, ch in enumerate(piece + old):
            p += box(hx[5] + k * 38, y + 6, ch, NEW if k < len(piece) else PLAIN, size=34, fsize=17)
    y = 92 + 4 * 72 + 4
    p.append(text(hx[0], y + 20, "num = 0 → 結束，回傳 MCMXCIV", 16, weight="bold"))
    p.append(f'<rect x="20" y="{y + 40}" width="780" height="40" rx="8" fill="#fffbeb" stroke="#d97706"/>')
    p.append(text(36, y + 66, "用 % 10 取數字只能從低位拿起，所以要「往前接」(prepend)；位數之間互不影響", 15, weight="bold"))
    save("prob12-trace-1994", p)


fig_window()
fig_patterns()
fig_trace()
print("ok")
