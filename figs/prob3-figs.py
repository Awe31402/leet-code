"""產生 prob3 筆記用的 SVG（原始檔）並轉成 PNG。用法：python3 figs/prob3-figs.py figs"""
import sys, os
import cairosvg

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
# (底色, 框線)
WIN = ("#dbeafe", "#2563eb")     # 窗口內
NEW = ("#dcfce7", "#16a34a")     # 剛加進來的 end
STALE = ("#f3f4f6", "#9ca3af")   # 窗口外（map 裡的舊紀錄）
BAD = ("#fee2e2", "#dc2626")     # 窗口內有重複
PLAIN = ("#ffffff", "#d1d5db")
B, STEP = 40, 44


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>',
            '<defs><marker id="ar" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto">'
            '<path d="M0,0 L12,6 L0,12 z" fill="#dc2626"/></marker></defs>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def box(x, y, ch, colors=PLAIN, fsize=20):
    fill, stroke = colors
    return [f'<rect x="{x}" y="{y}" width="{B}" height="{B}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
            text(x + B / 2, y + B / 2 + fsize * 0.36, ch, fsize, "middle", "#111827", "bold")]


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    cairosvg.svg2png(url=p, write_to=os.path.join(OUT, name + ".png"), scale=2)


def run(s, check):
    """回傳每一步 (end, start, map 在更新前的內容)"""
    start, m, rows = 0, {}, []
    for end, c in enumerate(s):
        before = dict(m)
        if c in m and (not check or m[c] >= start):
            start = m[c] + 1
        rows.append((end, start, before))
        m[c] = end
    return rows


def strip(p, x0, y, s, start, end, dup_bad=False):
    """畫一列字元，[start,end] 是窗口"""
    win = s[start:end + 1]
    bad = dup_bad and len(set(win)) != len(win)
    for k, ch in enumerate(s):
        if start <= k <= end:
            col = BAD if bad else (NEW if k == end else WIN)
        else:
            col = PLAIN
        p += box(x0 + k * STEP, y, ch, col)
    return bad


# ---------- 圖 1：框架。map 存「最後出現位置」，可能在窗口外 ----------
def fig_window():
    s = "abcabcbb"
    p = head(860, 430)
    p.append(text(430, 34, "滑動窗口：end 每步右移一格，start 只會往右", 22, "middle", weight="bold"))
    x0, y0 = 250, 80
    for k in range(len(s)):
        p.append(text(x0 + k * STEP + B / 2, y0 - 10, str(k), 13, "middle", "#6b7280"))
    # 狀態：end=4 處理 'b'（前一個 b 在 1，在窗口內）
    start, end = 2, 4
    strip(p, x0, y0, s, start, end)
    p.append(text(x0 - 16, y0 + 27, "s", 18, "end", "#4b5563", "bold"))
    sx, ex = x0 + start * STEP + B / 2, x0 + end * STEP + B / 2
    p.append(text(sx, y0 + B + 24, "start", 15, "middle", "#2563eb", "bold"))
    p.append(text(ex, y0 + B + 24, "end", 15, "middle", "#16a34a", "bold"))
    p.append(text(x0 + 8 * STEP + 10, y0 + 27, "窗口 = s[start..end]", 15, "start", "#2563eb"))
    # map
    my = 220
    p.append(text(x0 - 16, my + 4, "charIndexMap", 16, "end", "#4b5563", "bold"))
    p.append(text(x0 - 16, my + 24, "（處理 end=4 之前）", 13, "end", "#6b7280"))
    entries = [("a", 3, True), ("b", 1, False), ("c", 2, True)]
    for i, (ch, idx, inwin) in enumerate(entries):
        x = x0 + i * 150
        col = WIN if inwin else STALE
        p.append(f'<rect x="{x}" y="{my - 18}" width="130" height="44" rx="6" fill="{col[0]}" stroke="{col[1]}" stroke-width="2"/>')
        p.append(text(x + 65, my + 10, f"'{ch}' → {idx}", 18, "middle", weight="bold"))
        p.append(text(x + 65, my + 48, "窗口內" if inwin else "窗口外（舊紀錄）", 13, "middle",
                      "#2563eb" if inwin else "#6b7280"))
    p.append(text(430, 330, "map 只記「最後一次出現在哪」，start 右移時不會刪掉左邊的紀錄", 16, "middle", weight="bold"))
    p.append(text(430, 358, "所以查到 map[c] 時，要先問：這個位置還在窗口裡嗎？（map[c] >= start）", 16, "middle", "#dc2626", "bold"))
    p.append(text(430, 392, "在窗口內 → start = map[c] + 1 縮窗；在窗口外 → 當作沒看過", 15, "middle", "#4b5563"))
    save("prob3-window", p)


# ---------- 圖 2：ccbbcc 逐步追蹤，v1 vs v2 ----------
def fig_trace():
    s = "ccbbcc"
    r1, r2 = run(s, False), run(s, True)
    w = 1060
    p = head(w, 560)
    p.append(text(w / 2, 34, "\"ccbbcc\" 逐步追蹤：舊版在 end=4 讓 start 往回跳", 22, "middle", weight="bold"))
    cols = [(60, "舊版（只查有沒有出現過）", r1, True), (600, "修正版（再查 map[c] >= start）", r2, False)]
    y0 = 100
    for x0, title, rows, is_v1 in cols:
        p.append(text(x0 + 200, 72, title, 17, "middle", "#dc2626" if is_v1 else "#16a34a", "bold"))
        prev = 0
        for i, (end, start, before) in enumerate(rows):
            y = y0 + i * 70
            p.append(text(x0 + 30, y + 26, f"end={end}", 14, "end", "#4b5563"))
            bad = strip(p, x0 + 44, y, s, start, end, dup_bad=True)
            L = end - start + 1
            info = f"start={start}  len={L}"
            p.append(text(x0 + 44 + 6 * STEP + 8, y + 20, info, 14, "start", "#dc2626" if bad else "#111827",
                          "bold" if bad else "normal"))
            if is_v1 and start < prev:
                p.append(text(x0 + 44 + 6 * STEP + 8, y + 40, f"map['c']=1，start 3→2", 13, "start", "#dc2626", "bold"))
                ax = x0 + 44 + prev * STEP + B / 2
                bx = x0 + 44 + start * STEP + B / 2
                p.append(f'<path d="M{ax},{y - 4} Q{(ax + bx) / 2},{y - 22} {bx + 4},{y - 2}" fill="none" stroke="#dc2626" stroke-width="2.5" marker-end="url(#ar)"/>')
            prev = start
    p.append(text(w / 2, 530, "紅框：窗口裡有兩個 b，卻被算成長度 3。舊版回傳 3，正確答案是 2", 16, "middle", "#dc2626", "bold"))
    save("prob3-trace-ccbbcc", p)


fig_window()
fig_trace()
