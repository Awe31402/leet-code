"""產生 README 的學習進度圖（每天累積解題數）。用法：python3 figs/progress-figs.py figs

資料來源只有 git：每題算 probN.cpp 第一次被 commit 的那天。
還沒 commit 的題目不算；抓不到日期的題目跳過並印警告。
"""
import os
import re
import subprocess
import sys
from datetime import date, datetime, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

OUT = sys.argv[1]
ROOT = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()
PROB = re.compile(r"^prob(\d+)\.cpp$")
LINE = "#2563eb"
FILL = "#dbeafe"


def git(*args):
    return subprocess.check_output(["git", "-C", ROOT, *args], text=True)


def first_commit_dates():
    """回傳 {題號: 第一次 commit 的日期}，只看 HEAD 裡現在有的 probN.cpp。"""
    tracked = [f for f in git("ls-tree", "--name-only", "HEAD").split() if PROB.match(f)]
    found = {}
    for f in tracked:
        days = git("log", "--diff-filter=A", "--follow", "--format=%ad", "--date=short", "--", f).split()
        if not days:
            print(f"警告：找不到 {f} 的 commit 日期，跳過", file=sys.stderr)
            continue
        found[int(PROB.match(f).group(1))] = date.fromisoformat(days[-1])  # 最舊的在最後
    return found


def main():
    solved = first_commit_dates()
    if not solved:
        sys.exit("沒有任何已 commit 的 probN.cpp")

    start, end = min(solved.values()), max(max(solved.values()), date.today())
    days = [start + timedelta(d) for d in range((end - start).days + 1)]
    per_day = {}
    for d in solved.values():
        per_day[d] = per_day.get(d, 0) + 1
    total, counts = 0, []
    for d in days:
        total += per_day.get(d, 0)
        counts.append(total)

    # matplotlib 不會自己掃到 .ttc，要直接把字型檔加進去
    font = subprocess.run(["fc-match", "-f", "%{file}", "Noto Sans CJK TC"],
                          capture_output=True, text=True).stdout
    if font:
        matplotlib.font_manager.fontManager.addfont(font)
        plt.rcParams["font.family"] = matplotlib.font_manager.FontProperties(fname=font).get_name()
    fig, ax = plt.subplots(figsize=(8, 3.6), dpi=150)
    # 最後一天往右延長一段，不然最後一格底下沒有填色
    # date 加小數天會被捨去，畫圖改用 datetime
    pts = [datetime.combine(d, datetime.min.time()) for d in days]
    right = pts[-1] + timedelta(0.8)
    xs, ys = pts + [right], counts + [counts[-1]]
    ax.step(xs, ys, where="post", color=LINE, linewidth=2)
    ax.fill_between(xs, ys, step="post", color=FILL)
    ax.plot(pts, counts, "o", color=LINE, markersize=4)
    ax.annotate(f"{counts[-1]} 題", (pts[-1], counts[-1]), textcoords="offset points",
                xytext=(6, 4), color=LINE, fontweight="bold")

    ax.set_title("LeetCode 累積解題數", loc="left", fontweight="bold")
    ax.set_ylabel("累積題數")
    ax.set_ylim(0, counts[-1] * 1.15 + 1)
    ax.set_xlim(pts[0] - timedelta(0.2), right)
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, len(days) // 8)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d"))
    ax.grid(axis="y", color="#e5e7eb")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()

    path = os.path.join(OUT, "progress.png")
    fig.savefig(path)
    print(f"{path}：{start} 到 {end}，共 {counts[-1]} 題")
    for d in sorted(per_day):
        print(f"  {d}  +{per_day[d]}  {', '.join(str(n) for n in sorted(k for k, v in solved.items() if v == d))}")


if __name__ == "__main__":
    main()
