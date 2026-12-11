# LeetCode 刷題筆記（C++）

每一題一份解答（`probN.cpp`）加一份中文筆記（`probN.md`）。筆記會講為什麼這樣解、畫圖、附實際跑過的驗證紀錄。

## 學習進度

![每天累積解題數](figs/progress.png)

每題算 `probN.cpp` 第一次 commit 的那天（題目列表的「解題日期」也是同一個定義）。解完新題、commit 之後重畫：`python3 figs/progress-figs.py figs`

## 題目列表

| # | 題目 | 難度 | 解題日期 | 解法 | 程式 | 筆記 |
|---|---|---|---|---|---|---|
| 1 | [兩數之和](https://leetcode.com/problems/two-sum/) | Easy | 2026-12-10 | 一趟雜湊表 | [prob1.cpp](prob1.cpp) | [prob1.md](prob1.md) |
| 2 | [兩數相加](https://leetcode.com/problems/add-two-numbers/) | Medium | 2026-12-10 | 逐位相加＋進位 | [prob2.cpp](prob2.cpp) | [prob2.md](prob2.md) |
| 3 | [無重複字元的最長子字串](https://leetcode.com/problems/longest-substring-without-repeating-characters/) | Medium | 2026-12-10 | 滑動窗口＋最後位置表 | [prob3.cpp](prob3.cpp) | [prob3.md](prob3.md) |
| 5 | [最長回文子字串](https://leetcode.com/problems/longest-palindromic-substring/) | Medium | 2026-12-09 | 中心擴展法 | [prob5.cpp](prob5.cpp) | [prob5.md](prob5.md) |
| 6 | [Z 字形變換](https://leetcode.com/problems/zigzag-conversion/) | Medium | 2026-12-10 | 逐列模擬 | [prob6.cpp](prob6.cpp) | [prob6.md](prob6.md) |
| 7 | [整數反轉](https://leetcode.com/problems/reverse-integer/) | Medium | 2026-12-10 | 逐位拆、乘 10 前先查溢位 | [prob7.cpp](prob7.cpp) | [prob7.md](prob7.md) |
| 8 | [字串轉換整數 (atoi)](https://leetcode.com/problems/string-to-integer-atoi/) | Medium | 2026-12-10 | 逐字元掃描、乘 10 前先查溢位 | [prob8.cpp](prob8.cpp) | [prob8.md](prob8.md) |
| 9 | [回文數](https://leetcode.com/problems/palindrome-number/) | Easy | 2026-12-10 | 整個反轉再比、溢位直接回 false | [prob9.cpp](prob9.cpp) | [prob9.md](prob9.md) |
| 11 | [盛最多水的容器](https://leetcode.com/problems/container-with-most-water/) | Medium | 2026-12-10 | 雙指針，每次移矮的那根 | [prob11.cpp](prob11.cpp) | [prob11.md](prob11.md) |
| 12 | [整數轉羅馬數字](https://leetcode.com/problems/integer-to-roman/) | Medium | 2026-12-10 | 逐位拼接法 | [prob12.cpp](prob12.cpp) | [prob12.md](prob12.md) |
| 13 | [羅馬數字轉整數](https://leetcode.com/problems/roman-to-integer/) | Easy | 2026-12-11 | 由右往左，比右邊鄰居小就減 | [prob13.cpp](prob13.cpp) | [prob13.md](prob13.md) |
| 14 | [最長公共前綴](https://leetcode.com/problems/longest-common-prefix/) | Easy | 2026-12-11 | 垂直掃描，先算最短長度 | [prob14.cpp](prob14.cpp) | [prob14.md](prob14.md) |
| 15 | [三數之和](https://leetcode.com/problems/3sum/) | Medium | 2026-12-11 | 排序＋雜湊表查第三個數，三個選擇點都去重 | [prob15.cpp](prob15.cpp) | [prob15.md](prob15.md) |
| 16 | [最接近的三數之和](https://leetcode.com/problems/3sum-closest/) | Medium | 2026-12-11 | 排序＋固定一個數＋雙指針 | [prob16.cpp](prob16.cpp) | [prob16.md](prob16.md) |
| 17 | [電話號碼的字母組合](https://leetcode.com/problems/letter-combinations-of-a-phone-number/) | Medium | 2026-12-11 | 逐層展開，從 `{""}` 開始每層乘上新字母 | [prob17.cpp](prob17.cpp) | [prob17.md](prob17.md) |

## 資料夾

```
probN.cpp       解答：class Solution ＋ main() 跑範例，註解寫預期輸出
probN.md        筆記：為什麼、框架圖、逐步追蹤、驗證、重點整理
figs/           筆記用的圖；probN-figs.py 產生 SVG，再用 inkscape 轉 PNG
logs/           驗證紀錄（sanitizer 輸出、編譯警告、計時）
NOTE-STYLE.md   筆記寫法準則
```

## 編譯與執行

每個 `.cpp` 都是單檔，自己有 `main()`：

```bash
g++ -std=c++17 -O2 prob11.cpp -o prob11 && ./prob11
```

驗證時用的參數（抓未定義行為和記憶體錯誤）：

```bash
g++ -std=c++17 -g -Wall -Wextra -fsanitize=undefined,address prob11.cpp -o prob11 && ./prob11
```

輸出跟 `main()` 裡 `// expected output:` 的註解對一下就好。

## 重畫筆記的圖

需要 Python 3、inkscape、Noto Sans CJK TC 字型：

```bash
python3 figs/prob11-figs.py figs
```

## 筆記寫法

寫新筆記前先看 [NOTE-STYLE.md](NOTE-STYLE.md)。重點：

- 第一段先講「不這樣做會怎樣」（通常是暴力法太慢或會溢位）
- 先全景、再細節：基本概念 → 框架圖 → 逐步追蹤
- 數字要實際跑過，驗證紀錄放 `logs/`
