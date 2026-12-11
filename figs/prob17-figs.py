"""產生 prob17 筆記用的 SVG（原始檔）並轉成 PNG。用法：python3 figs/prob17-figs.py figs"""
import sys, os
import cairosvg

OUT = sys.argv[1]
FONT = 'font-family="Noto Sans CJK TC"'
PLAIN = ("#ffffff", "#d1d5db")
EMPTY = ("#f3f4f6", "#9ca3af")
HL = ("#fef3c7", "#d97706")
BAD = ("#fee2e2", "#dc2626")
# 第二層三個字母各一個顏色：同色＝同一輪外層 j
LETTER = {"d": ("#dbeafe", "#2563eb"), "e": ("#dcfce7", "#16a34a"), "f": ("#ede9fe", "#7c3aed")}
TABLE = ["", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"]


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="white"/>']


def text(x, y, s, size=16, anchor="start", color="#111827", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def rect(x, y, w, h, colors, rx=5):
    fill, stroke = colors
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


def line(x1, y1, x2, y2, color="#9ca3af", width=1.5):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>'


def save(name, parts):
    p = os.path.join(OUT, name + ".svg")
    open(p, "w", encoding="utf-8").write("\n".join(parts + ["</svg>"]) + "\n")
    cairosvg.svg2png(url=p, write_to=os.path.join(OUT, name + ".png"), scale=2)


# ---------- 圖 1："23" 逐層展開，ret 怎麼從 1 個變 3 個變 9 個 ----------
def fig_layers():
    digits = "23"
    layers = [[""]]
    for d in digits:
        add = TABLE[ord(d) - ord("1")]
        layers.append([s + c for c in add for s in layers[-1]])   # 跟 prob17.cpp 一樣：外層 j（新字母）、內層 k（舊字串）

    w, h = 1000, 600
    p = head(w, h)
    p.append(text(w / 2, 36, "digits = \"23\"：ret 一層一層長出來（每層 = 舊的每一個 × 新數字的每一個字母）", 20, "middle", weight="bold"))
    B, H = 64, 40
    ys = [100, 220, 360]
    labels = ["初始 ret = {\"\"}", "讀 '2' → \"abc\"", "讀 '3' → \"def\""]
    pos = []
    for li, layer in enumerate(layers):
        n = len(layer)
        gap = 12 if n > 3 else 60
        total = n * B + (n - 1) * gap
        x0 = 170 + (800 - 170 - total) / 2 + 40
        row = []
        for k, s in enumerate(layer):
            x = x0 + k * (B + gap)
            col = EMPTY if s == "" else (LETTER[s[-1]] if li == 2 else PLAIN)
            p.append(rect(x, ys[li], B, H, col))
            p.append(text(x + B / 2, ys[li] + 27, s if s else "\"\"", 18, "middle", "#6b7280" if s == "" else "#111827", "bold"))
            p.append(text(x + B / 2, ys[li] + H + 18, f"[{k}]", 11, "middle", "#9ca3af"))
            row.append((x + B / 2, ys[li], ys[li] + H))
        pos.append(row)
        p.append(text(30, ys[li] + 26, labels[li], 15, "start", "#374151", "bold"))
        p.append(text(30, ys[li] + 48, f"{n} 個", 14, "start", "#6b7280"))
    # 連線：第 li+1 層第 idx 個 = 舊的第 (idx % 舊個數) 個 + 字母
    for li in range(1, len(layers)):
        prev = len(layers[li - 1])
        for idx, s in enumerate(layers[li]):
            k = idx % prev
            x1, _, y1 = pos[li - 1][k]
            x2, y2, _ = pos[li][idx]
            color = LETTER[s[-1]][1] if li == 2 else "#9ca3af"
            p.append(line(x1, y1 + 26, x2, y2, color, 1.8))
    # 分組框：同一個 j 的三個
    x_first = pos[2][0][0] - B / 2 - 5
    for j, c in enumerate("def"):
        xa = pos[2][j * 3][0] - B / 2 - 5
        xb = pos[2][j * 3 + 2][0] + B / 2 + 5
        p.append(f'<rect x="{xa}" y="{ys[2] - 10}" width="{xb - xa}" height="{H + 38}" rx="8" fill="none" stroke="{LETTER[c][1]}" stroke-width="1.5" stroke-dasharray="5,4"/>')
        p.append(text((xa + xb) / 2, ys[2] + H + 50, f"j 指到 '{c}'：k 跑過 a、b、c", 13, "middle", LETTER[c][1], "bold"))
    y = 510
    p.append(text(w / 2, y, "外層 j 挑新字母、內層 k 跑過舊字串 → 輸出順序 ad, bd, cd, ae, …（同一個尾巴排在一起）", 15, "middle", "#374151"))
    p.append(text(w / 2, y + 28, "把兩層迴圈對調（外層 k、內層 j）就變成字典序 ad, ae, af, bd, …；題目說「任意順序」都算對", 15, "middle", "#374151"))
    p.append(text(w / 2, y + 62, "個數 = 各數字字母數相乘：1 × 3 × 3 = 9", 17, "middle", weight="bold"))
    save("prob17-layers", p)


# ---------- 圖 2：digits[i] - '1' 怎麼查表 ----------
def fig_index():
    w, h = 1000, 400
    p = head(w, h)
    p.append(text(w / 2, 36, "table 從 '1' 開始排，所以索引是 digits[i] − '1'", 20, "middle", weight="bold"))
    B, S = 92, 100
    x0 = (w - 9 * S) / 2 + 4
    y_ch, y_idx, y_tab = 90, 165, 230
    p.append(text(x0 - 14, y_ch + 27, "字元", 14, "end", "#6b7280"))
    p.append(text(x0 - 14, y_idx + 27, "−'1'", 14, "end", "#6b7280"))
    p.append(text(x0 - 14, y_tab + 27, "table", 14, "end", "#6b7280"))
    for k in range(9):
        x = x0 + k * S
        ch = str(k + 1)
        col = HL if ch in "23" else (EMPTY if k == 0 else PLAIN)
        p.append(rect(x, y_ch, B, 40, col))
        p.append(text(x + B / 2, y_ch + 27, f"'{ch}'", 17, "middle", weight="bold"))
        p.append(text(x + B / 2, y_ch + 58, f"ASCII {48 + k + 1}", 11, "middle", "#9ca3af"))
        p.append(line(x + B / 2, y_ch + 64, x + B / 2, y_idx - 2))
        p.append(rect(x + B / 2 - 20, y_idx, 40, 40, col))
        p.append(text(x + B / 2, y_idx + 27, str(k), 17, "middle", weight="bold"))
        p.append(line(x + B / 2, y_idx + 40, x + B / 2, y_tab))
        p.append(rect(x, y_tab, B, 40, col))
        s = TABLE[k]
        p.append(text(x + B / 2, y_tab + 27, f"\"{s}\"", 16, "middle", "#6b7280" if not s else "#111827", "bold"))
    p.append(text(x0 + B / 2, y_tab + 64, "'1' 沒字母", 12, "middle", "#6b7280"))
    y = 330
    p.append(text(w / 2, y, "'0' − '1' = −1 → table[−1] 越界（題目保證只有 2～9，所以不會發生）", 15, "middle", BAD[1]))
    p.append(text(w / 2, y + 30, "另一種常見寫法：table 前面放兩個空字串 {\"\", \"\", \"abc\", …}，用 digits[i] − '0' 查，數字＝索引，比較不會算錯", 15, "middle", "#374151"))
    save("prob17-index", p)


# ---------- 圖 3：Origin vs move＋reserve，換層和長大時記憶體怎麼動 ----------
def fig_move():
    w, h = 1000, 640
    p = head(w, h)
    p.append(text(w / 2, 36, "兩種寫法差在哪：換層時「複製 vs 轉移」、長大時「一路搬家 vs 一次配好」", 20, "middle", weight="bold"))
    BLUE, GREEN = ("#dbeafe", "#2563eb"), ("#dcfce7", "#16a34a")
    items = ["ad", "bd", "cd", "ae", "…", "cf"]
    C = 46

    def block(x, y, colors, label=None):
        for k, s in enumerate(items):
            p.append(rect(x + k * C, y, C - 4, 34, colors, 4))
            p.append(text(x + k * C + (C - 4) / 2, y + 23, s, 14, "middle", weight="bold"))

    def ptr(x, y, name, tx, ty, color):
        p.append(rect(x, y, 70, 34, PLAIN, 4))
        p.append(text(x + 35, y + 23, name, 15, "middle", weight="bold"))
        p.append(f'<line x1="{x + 70}" y1="{y + 17}" x2="{tx - 6}" y2="{ty + 17}" stroke="{color}" stroke-width="2" marker-end="url(#arr{color[1:]})"/>')

    for col in ("#2563eb", "#16a34a", "#dc2626", "#9ca3af"):
        p.append(f'<defs><marker id="arr{col[1:]}" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="{col}"/></marker></defs>')

    # 上半：換層
    p.append(text(40, 80, "① 換層", 17, "start", "#111827", "bold"))
    xl, xr = 40, 530
    p.append(text(xl, 108, "ret = tmp;（Origin：複製）", 15, "start", BAD[1], "bold"))
    ptr(xl, 125, "tmp", xl + 120, 125, "#9ca3af")
    block(xl + 120, 125, BLUE)
    ptr(xl, 175, "ret", xl + 120, 175, "#dc2626")
    block(xl + 120, 175, BAD)
    p.append(text(xl, 235, "ret 另配一塊，n 個字串逐一複製；", 13, "start", "#4b5563"))
    p.append(text(xl, 255, "tmp 那塊下一輪迴圈就被釋放 → 白做一份", 13, "start", "#4b5563"))
    p.append(text(xl, 280, "O(n)，65536 個實測 1.46 ms", 14, "start", BAD[1], "bold"))

    p.append(text(xr, 108, "ret = move(tmp);（新版：轉移）", 15, "start", GREEN[1], "bold"))
    ptr(xr, 125, "tmp", xr + 120, 125, "#9ca3af")
    p.append(text(xr + 130, 147, "（空）", 14, "start", "#9ca3af"))
    ptr(xr, 175, "ret", xr + 120, 175, "#16a34a")
    block(xr + 120, 175, GREEN)
    p.append(text(xr, 235, "vector 裡面只是指標＋大小＋容量，", 13, "start", "#4b5563"))
    p.append(text(xr, 255, "把指標交給 ret，tmp 清成空的", 13, "start", "#4b5563"))
    p.append(text(xr, 280, "O(1)，跟有幾個字串無關（0.00006 ms）", 14, "start", GREEN[1], "bold"))
    p.append(line(40, 305, w - 40, 305, "#e5e7eb", 1.5))

    # 下半：長大
    p.append(text(40, 340, "② tmp 長大（以 9 個元素為例）", 17, "start", "#111827", "bold"))
    p.append(text(xl, 368, "不 reserve（Origin）：容量不夠就配 2 倍、全部搬過去", 15, "start", BAD[1], "bold"))
    y = 385
    caps = [1, 2, 4, 8, 16]
    for k, cap in enumerate(caps):
        filled = min(cap, 9) if k == len(caps) - 1 else cap
        for c in range(cap):
            col = BAD if c < filled else PLAIN
            p.append(rect(xl + 110 + c * 18, y + k * 26, 15, 20, col, 2))
        p.append(text(xl + 100, y + k * 26 + 15, f"容量 {cap}", 12, "end", "#6b7280"))
        if k:
            p.append(text(xl + 110 + cap * 18 + 8, y + k * 26 + 15, f"搬 {caps[k - 1]} 個", 12, "start", BAD[1]))
    p.append(text(xl, 530, "配置 5 次、搬 1+2+4+8 = 15 個", 14, "start", BAD[1], "bold"))

    p.append(text(xr, 368, "reserve(9)（新版）：一次配好，之後只往裡面放", 15, "start", GREEN[1], "bold"))
    for c in range(9):
        p.append(rect(xr + 110 + c * 18, y, 15, 20, GREEN, 2))
    p.append(text(xr + 100, y + 15, "容量 9", 12, "end", "#6b7280"))
    p.append(text(xr, 530, "配置 1 次、搬 0 個（個數 = ret.size() × 字母數，事先知道）", 14, "start", GREEN[1], "bold"))

    p.append(text(w / 2, 580, "\"79797979\"（65536 個）實測：Origin 8.39 ms → 只 reserve 6.89 → 只 move 6.08 → 兩個都用 2.39 ms", 15, "middle", "#374151"))
    p.append(text(w / 2, 610, "輸出完全一樣（4680 組窮舉，連順序都相同），只差記憶體怎麼用", 15, "middle", "#374151", "bold"))
    save("prob17-move", p)


fig_layers()
fig_index()
fig_move()
