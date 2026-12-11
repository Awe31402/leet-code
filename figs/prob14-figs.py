"""產生 prob14 筆記用的 SVG（原始檔）並轉成 PNG。用法：python3 figs/prob14-figs.py figs"""
import sys, os
import cairosvg

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
SAME = ("#dcfce7", "#16a34a")
DIFF = ("#fee2e2", "#dc2626")
BASE = ("#dbeafe", "#2563eb")
PLAIN = ("#ffffff", "#d1d5db")
OFF = ("#f3f4f6", "#e5e7eb")
B, STEP = 42, 48


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, ch, colors, fsize=20):
    fill, stroke = colors
    return [f'<rect x="{x}" y="{y}" width="{B}" height="{B}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
            text(x + B / 2, y + B / 2 + fsize * 0.36, ch, fsize, "middle", "#111827", "bold")]


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    cairosvg.svg2png(url=p, write_to=os.path.join(OUT, name + ".png"), scale=2)


# ---------- 圖 1：垂直掃描，一欄一欄比 ----------
def fig_vertical():
    strs = ["flower", "flow", "flight"]
    m = min(len(s) for s in strs)
    stop = next(i for i in range(m) if any(s[i] != strs[0][i] for s in strs))
    w = 860
    p = head(w, 430)
    p.append(text(w / 2, 34, "垂直掃描：第 i 欄拿 strs[0][i] 當基準，往下逐列比", 21, "middle", weight="bold"))
    x0, y0 = 200, 90
    for i in range(6):
        p.append(text(x0 + i * STEP + B / 2, y0 - 12, str(i), 13, "middle", "#6b7280"))
    for j, s in enumerate(strs):
        y = y0 + j * 58
        p.append(text(x0 - 16, y + 27, f"strs[{j}]", 15, "end", "#4b5563", "bold"))
        for i, ch in enumerate(s):
            if i >= m:
                col = OFF
            elif i < stop:
                col = SAME
            elif i == stop:
                if j == 0:
                    col = BASE
                else:
                    col = SAME if ch == strs[0][i] else DIFF
            else:
                col = PLAIN
            p += box(x0 + i * STEP, y, ch, col)
    # minLength 線
    lx = x0 + m * STEP - 3
    p.append(f'<line x1="{lx}" y1="{y0 - 28}" x2="{lx}" y2="{y0 + 3 * 58}" stroke="#6b7280" stroke-width="2" stroke-dasharray="6,4"/>')
    p.append(text(lx + 6, y0 - 26, "minLength = 4", 13, "start", "#6b7280", "bold"))
    # 停止欄
    sx = x0 + stop * STEP
    p.append(f'<rect x="{sx - 5}" y="{y0 - 5}" width="{B + 10}" height="{3 * 58 - 6}" rx="8" fill="none" stroke="#dc2626" stroke-width="2.5"/>')
    p.append(text(x0 + 7 * STEP, y0 + 58 + 4, "i = 2：'i' ≠ 'o'", 16, "start", "#dc2626", "bold"))
    p.append(text(x0 + 7 * STEP, y0 + 58 + 30, "→ 回傳 strs[0].substr(0, 2) = \"fl\"", 16, "start", "#111827", "bold"))
    y1 = y0 + 3 * 58 + 40
    p.append(text(w / 2, y1, "綠：這一欄全部相同　藍：基準字元　紅：第一個不同　灰：超過 minLength，不會被讀到", 13, "middle", "#6b7280"))
    p.append(text(w / 2, y1 + 36, "公共前綴不可能比最短的字串長，所以先算 minLength，迴圈就不會讀出界", 16, "middle", weight="bold"))
    p.append(text(w / 2, y1 + 64, "一碰到不同就停：比較次數 ≈ 字串數 × (答案長度 + 1)", 15, "middle", "#4b5563"))
    save("prob14-vertical", p)


# ---------- 圖 2：水平 vs 垂直，最後一個字串很短時 ----------
def fig_compare():
    strs = ["abcdefg", "abcdefg", "abcdefg", "x"]
    w = 920
    p = head(w, 420)
    p.append(text(w / 2, 34, "同一組輸入，兩種掃描順序做了多少次字元比較", 21, "middle", weight="bold"))
    # 左：水平
    x0, y0 = 90, 90
    p.append(text(x0 + 3.5 * 36, y0 - 20, "水平：前綴逐個字串縮短", 16, "middle", "#4b5563", "bold"))
    cnt_h = 0
    pref = strs[0]
    for j, s in enumerate(strs):
        y = y0 + j * 50
        for i, ch in enumerate(s):
            if j == 0:
                col = BASE
            else:
                k = 0
                while k < len(pref) and k < len(s) and pref[k] == s[k]:
                    k += 1
                col = SAME if i < k else (DIFF if i == k and i < len(pref) else PLAIN)
            p.append(f'<rect x="{x0 + i * 36}" y="{y}" width="32" height="32" rx="5" fill="{col[0]}" stroke="{col[1]}" stroke-width="2"/>')
            p.append(text(x0 + i * 36 + 16, y + 22, ch, 16, "middle", weight="bold"))
        if j > 0:
            k = 0
            while k < len(pref) and k < len(s) and pref[k] == s[k]:
                k += 1
            c = k + (1 if k < min(len(pref), len(s)) else 0)
            cnt_h += c
            p.append(text(x0 + 7 * 36 + 14, y + 22, f"比 {c} 次", 14, "start", "#4b5563"))
            pref = pref[:k]
    p.append(text(x0 + 3.5 * 36, y0 + 4 * 50 + 30, f"共 {cnt_h} 次", 17, "middle", "#dc2626", "bold"))
    # 右：垂直
    x1 = 520
    p.append(text(x1 + 3.5 * 36, y0 - 20, "垂直（本解）：先算 minLength = 1", 16, "middle", "#2563eb", "bold"))
    for j, s in enumerate(strs):
        y = y0 + j * 50
        for i, ch in enumerate(s):
            if i >= 1:
                col = OFF
            elif j == 0:
                col = BASE
            else:
                col = SAME if ch == strs[0][0] else DIFF
            p.append(f'<rect x="{x1 + i * 36}" y="{y}" width="32" height="32" rx="5" fill="{col[0]}" stroke="{col[1]}" stroke-width="2"/>')
            p.append(text(x1 + i * 36 + 16, y + 22, ch, 16, "middle", weight="bold"))
    p.append(text(x1 + 3.5 * 36, y0 + 4 * 50 + 30, "共 3 次（只比第 0 欄）", 17, "middle", "#16a34a", "bold"))
    p.append(text(w / 2, 380, "水平掃描先把長前綴比完，才被最後一個短字串砍掉；垂直掃描一欄一欄走，第一個不同就停", 15, "middle", "#4b5563"))
    save("prob14-compare", p)


fig_vertical()
fig_compare()
