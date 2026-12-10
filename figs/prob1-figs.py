"""產生 prob1 筆記用的 SVG（原始檔）並轉成 PNG。用法：python3 figs/prob1-figs.py figs"""
import sys, os
import cairosvg

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
CUR = ("#dcfce7", "#16a34a")     # 目前的 i
SEEN = ("#dbeafe", "#2563eb")    # 已經存進 map
HIT = ("#fef3c7", "#d97706")     # 找到的 complement
BAD = ("#fee2e2", "#dc2626")
PLAIN = ("#ffffff", "#d1d5db")
B, STEP = 44, 52


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, ch, colors=PLAIN, w=B, fsize=20):
    fill, stroke = colors
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{B}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
            text(x + w / 2, y + B / 2 + fsize * 0.36, ch, fsize, "middle", "#111827", "bold")]


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    cairosvg.svg2png(url=p, write_to=os.path.join(OUT, name + ".png"), scale=2)


# ---------- 圖 1：一趟掃描，先查再存 ----------
def fig_onepass():
    nums, target = [3, 2, 4], 6
    p = head(900, 470)
    p.append(text(450, 34, "nums = [3, 2, 4]，target = 6：先查 complement，再把自己存進去", 21, "middle", weight="bold"))
    x0, y0 = 110, 80
    p.append(text(x0 + 1.5 * STEP, y0 - 10, "nums", 14, "middle", "#6b7280"))
    p.append(text(x0 + 3 * STEP + 60, y0 - 10, "查 map 前的內容（值 → index）", 14, "start", "#6b7280"))
    for i in range(3):
        y = y0 + i * 110
        c = target - nums[i]
        p.append(text(x0 - 14, y + 28, f"i={i}", 15, "end", "#4b5563", "bold"))
        seen = {nums[k]: k for k in range(i)}
        for k, v in enumerate(nums):
            col = CUR if k == i else (HIT if (k < i and v == c) else (SEEN if k < i else PLAIN))
            p += box(x0 + k * STEP, y, str(v), col)
        mx = x0 + 3 * STEP + 60
        if not seen:
            p += box(mx, y, "（空）", PLAIN, w=110, fsize=15)
        for j, (v, k) in enumerate(seen.items()):
            p += box(mx + j * 120, y, f"{v} → {k}", HIT if v == c else SEEN, w=110, fsize=17)
        hit = c in seen
        msg = f"complement = 6 − {nums[i]} = {c}"
        p.append(text(mx + 260, y + 18, msg, 15, "start"))
        p.append(text(mx + 260, y + 40, f"找到 → 回傳 [{seen[c]}, {i}]" if hit else f"沒有 → 存 {nums[i]} → {i}",
                      15, "start", "#d97706" if hit else "#2563eb", "bold"))
    p.append(text(450, 420, "i=0 時 map 還是空的，所以 3 不會跟自己配成 3 + 3（順序反過來就會回傳 [0, 0]）", 15, "middle", "#dc2626", "bold"))
    p.append(text(450, 446, "綠：目前的 i　藍：已存進 map　橘：找到的 complement", 13, "middle", "#6b7280"))
    save("prob1-onepass", p)


fig_onepass()
