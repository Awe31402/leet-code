# LeetCode 6. Z 字形變換（逐列模擬）

把字串按 Z 字形（其實是 N 字形）寫成 `numRows` 列，再一列一列從左到右讀出來。直覺做法是真的開一張 `numRows × n` 的二維格子去填，但格子大部分是空的，還要算每個字元落在哪一欄。其實**欄位根本不重要**：同一列的字元，讀出來的順序就是它們在原字串裡的順序。所以只要知道每個字元該去哪一列，把它接到那一列的字串後面就好。列號就是在 0 和 `numRows - 1` 之間來回彈跳。這次漏掉的，是只有一列、根本彈不起來的情況。

- 題目：https://leetcode.com/problems/zigzag-conversion/
- 限制：`1 <= s.length <= 1000`，`1 <= numRows <= 1000`，`s` 由英文字母、`,`、`.` 組成
- 程式：[prob6.cpp](prob6.cpp)（g++ 12，`-std=c++17`）

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| `rows[r]` | 第 r 列目前收集到的字元，照原字串順序 append |
| `rowIndex` | 目前這個字元要放進哪一列 |
| `step` | 方向：`+1` 往下、`-1` 往上 |
| 轉向 | 下一步會超出 `[0, numRows-1]` 時，把 `step` 反號 |
| 週期 | 列號的變化 `0, 1, …, R-1, R-2, …, 1` 長度是 `2(R-1)`，之後重複 |

`numRows = 4` 時列號是 `0 1 2 3 2 1 | 0 1 2 3 2 1 | …`。注意 `R = 1` 時週期是 `2 × 0 = 0`，代表「彈跳」這個模型在一列時根本不成立，見 §4.2。

## 2. 框架：發牌到各列，再收回來

![rowIndex 在 0 和 3 之間來回彈](figs/prob6-zigzag.png)

- **特判**：`numRows == 1`（彈不起來）直接回傳原字串；`numRows >= n`（字元不夠走到轉彎）也直接回傳，這個只是捷徑
- **發牌**：從左到右走 `s`，`s[i]` 接到 `rows[rowIndex]` 後面，然後決定下一步往上還往下
- **收牌**：`rows[0] + rows[1] + … + rows[R-1]` 就是答案

各種解法比較：

| 解法 | 時間 | 額外空間 | `R = 1` 要不要特判 |
|---|---|---|---|
| 二維格子：真的畫出來再逐列掃 | O(R × n) | O(R × n) | 要（不然不會往右換欄） |
| **逐列模擬（本解）** | **O(n)** | **O(n)** | **要**：會走到 `rows[-1]` |
| 週期公式：第 r 列的字元在 `j + r` 和 `j + 2(R-1) - r` | O(n) | O(1)（不算答案） | 要：週期 = 0，`j += 0` 變成無窮迴圈 |

三種寫法都要特判 `R = 1`，因為一列時「往下走到底再折回來」這件事不存在。

### 2.1 檔案地圖

    prob6.cpp                ---- 解答（Solution::convert）＋ main 跑兩個範例和 ("AB", 1)
    logs/prob6-verify.log    ---- 驗證輸出（main、拿掉特判的行為、排列圖、隨機對拍、耗時）
    figs/prob6-*.svg / .png  ---- 筆記用圖；figs/prob6-figs.py 產生 svg 並轉 png

## 3. 總流程

入口：`Solution().convert("PAYPALISHIRING", 4)`

    convert(s, numRows)->
        if numRows <= 1 or numRows >= n:          ## 1、彈不起來／走不到轉彎，原樣回傳（重點關注：<= 1 這半句）
            return s
        rows = numRows 個空字串
        step = +1, rowIndex = 0
        for i in 0..n-1:
            rows[rowIndex] += s[i]                ## 2、發牌到目前這一列
            if 下一步會出界:                       ## 3、碰到第 0 列或最後一列就轉向
                step = -step
            rowIndex += step
        return rows[0] + rows[1] + … + rows[R-1]  ## 4、逐列收回來

## 4. 詳細分析

### 4.1 convert（[prob6.cpp:8](prob6.cpp#L8)）

```cpp
    string convert(string s, int numRows) {
        // 兩種情況直接回傳：
        //   numRows <= 1：只有一列，彈跳模型不成立（見 4.2），一定要有
        //   numRows >= n：字元不夠走到最後一列，每列最多一個字元，讀出來就是原字串；
        //                 拿掉也不會錯，只是省一次模擬（實測見 §5）
        // s.length() 是 size_t；走到 || 右邊時 numRows 已經 >= 2，轉成無號不會出事
        if (numRows <= 1 || numRows >= s.length()) {
            return s;
        }

        // 每一列一個字串；也可以直接寫 vector<string> rows(numRows);
        vector<string> rows;
        for (int i = 0; i < numRows; ++i) {
            rows.push_back("");
        }

        int step = 1;       // +1 往下、-1 往上
        int rowIndex = 0;
        for (int i = 0; i < s.length(); ++i) {
            // 同一列的字元，讀出來的順序 = 在 s 裡的順序，所以直接 append，不用管欄位
            rows[rowIndex] += s[i];

            // 先看「下一步」會不會出界，會的話就轉向：
            //   rowIndex + step >= numRows：往下走到底（最後一列）
            //   rowIndex + step < 0      ：往上走到頂（第 0 列）
            // 這個寫法假設另一邊還有空間；numRows = 1 時兩邊都沒有
            if (rowIndex + step >= numRows || rowIndex + step < 0) {
                step = -step;
            }

            rowIndex += step;
        }

        // 逐列接起來
        string result = "";
        for (const string& row : rows) {
            result += row;
        }
        return result;
    }
```

**小結**：每個字元只做一次 append，最後全部接起來，O(n)。關鍵觀察是不需要知道欄位：Z 字形只決定字元「進哪一列」，同一列裡的順序跟原字串一樣。轉向判斷看的是「下一步」而不是「這一步」，所以 `rowIndex` 永遠不會超出範圍，**前提是 `numRows >= 2`**。

### 4.2 這次漏掉的邊界：`numRows = 1`

`main` 裡標了 `"AB", 1 <- edge case missed!!`。沒有 `numRows <= 1` 這個特判時：

![numRows = 1 時同時撞到上下邊界](figs/prob6-onerow.png)

| 步驟 | rowIndex | step | 發生什麼 |
|---|---|---|---|
| i=0 | 0 | +1 | 寫 `A` 到 `rows[0]`；`0 + 1 >= 1`，撞到下邊界，step 改成 −1 |
| — | 0 + (−1) = **−1** | −1 | 轉向後往上走，但上面也沒有列 |
| i=1 | −1 | −1 | 寫 `B` 到 `rows[-1]`：越界，未定義行為 |

實測（[logs/prob6-verify.log](logs/prob6-verify.log)）：

- 開 `-D_GLIBCXX_ASSERTIONS`：`vector::operator[]` 的檢查直接 abort
- 不開（一般編譯）：**沒有 crash，默默輸出 `A`，exit code 0**。`B` 被寫到 `rows` 前面的記憶體去了

第二種最危險：程式看起來正常結束，只是答案少一個字。如果沒有在 `main` 寫期望輸出、自己對一次，很容易以為對了。

**為什麼會漏掉**：轉向邏輯的心智模型是「往下撞牆就往上、往上撞牆就往下」，默認了「另一邊還有空間」。一列時上牆和下牆是同一道牆，轉完方向馬上又出界。從週期也看得出來：`2(R-1) = 0`，根本沒有可以彈跳的距離。不只是本解，週期公式解會變成 `j += 0` 的無窮迴圈，常見的 `if (r == 0 || r == R-1) step = -step;` 寫法也會走到 `rows[1]` 越界。

> 檢查習慣：參數一進來，先試它的**最小值**（`numRows = 1`、`s.length() = 1`），問一句「我的模型在這裡還成立嗎？」。

### 4.3 `numRows >= s.length()` 不是必要的

這半句看起來也是邊界處理，但拿掉它重跑同一組 10 萬筆隨機測資，仍然 0 失敗（[logs/prob6-verify.log](logs/prob6-verify.log) 最後一段）。原因是 `numRows >= n` 時 `rowIndex` 只會一路往下、還沒走到最後一列字元就用完了，每列最多一個字元，接起來剛好是原字串。迴圈本來就處理得了，所以它只是捷徑。

分清楚「一定要的特判」和「只是捷徑」：前者拿掉會錯，要寫註解說明為什麼；後者拿掉也對，可以留著，但不要以為它在保護什麼。

## 5. 驗證

驗證環境：g++ 12 `-O2 -std=c++17`，aarch64。完整輸出在 [logs/prob6-verify.log](logs/prob6-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| main | 直接編譯執行 `prob6.cpp` | `PAHNAPLSIIGYIR`、`PINALSIGYAHRPI`、`AB`，跟題目一致 |
| 拿掉 `numRows <= 1` | 開 `_GLIBCXX_ASSERTIONS` 跑 / 一般編譯跑 | 前者 abort；後者輸出 `A`、exit 0（少了 `B`） |
| 固定測資 | 範例加上 `("A",1)`、`("AB",2)`、`("ABC",2)`、`("ABCD",2)`、`("ABC",3)`、`("ABC",5)`、`numRows = 1000`、含 `,` `.` | 全部跟畫格子的參考解一致 |
| 隨機對拍 | 10 萬組長度 1～40、`numRows` 1～45（seed 12345），跟「真的畫二維格子再逐列讀」比較；順便驗證週期公式解 | 本解失敗 0 組；週期公式解失敗 0 組 |
| 拿掉 `numRows >= n` | 同一組隨機測資 | 仍然 0 失敗，證實只是捷徑 |
| 耗時 | n = 1000（題目上限），`numRows` = 2、3、10、999 各一次 | 共約 155 µs |

## 6. 複雜度與延伸

- **時間 O(n)**：每個字元 append 一次，最後接起來再 O(n)
- **空間 O(n)**：`rows` 合計 n 個字元
- **週期公式（不用 `rows`）**：週期 `cyc = 2(R-1)`。第 r 列在每個週期起點 `j` 會有 `s[j + r]`；中間列（`0 < r < R-1`）還有斜線上的 `s[j + cyc - r]`。照列號 r 從 0 到 R−1、每列 `j` 從 0 每次加 `cyc`，直接拼出答案，除了答案以外只用 O(1) 空間。同樣要先特判 `R = 1`
- **小改進**：`vector<string> rows(numRows);` 一行就建好；`for (char c : s)` 也比 `i < s.length()` 少一個 sign-compare 警告
- **同類題**：54／59（螺旋矩陣，也是「走到邊界就轉向」，一樣要注意只有一列或一欄的情況）

## 7. 重點整理

- 欄位不重要：同一列的字元順序就是原字串順序，所以只要決定每個字元進哪一列
- 列號在 0 和 R−1 之間彈跳，週期 `2(R-1)`；碰到邊界就把 `step` 反號
- **`numRows = 1` 一定要特判**：上下邊界是同一列，轉向後立刻出界，寫到 `rows[-1]`；一般編譯下不會 crash，只會默默少一個字
- `numRows >= n` 只是捷徑，拿掉也對
- 習慣：參數先試最小值；測 UB 時開 `-D_GLIBCXX_ASSERTIONS` 或 `-fsanitize=address,undefined`
- 一句話：彈跳要有兩道牆，只有一道牆時就別彈了

## 參考

- LeetCode 6：https://leetcode.com/problems/zigzag-conversion/
