# LeetCode 14. 最長公共前綴（垂直掃描）

給一組字串，找出它們共同的最長開頭。直覺做法是拿第一個字串當候選前綴，跟其他字串一個一個比，不合就砍短（水平掃描）。這樣做也對，但如果最後一個字串很短，前面比過的長前綴就白比了。換個方向：**一欄一欄往右看，第 i 欄拿 `strs[0][i]` 當基準，往下問每個字串「你的第 i 個字元也是這個嗎？」**，第一個說不是的人出現就停。另外，公共前綴不可能比最短的字串還長，所以先算出最短長度，迴圈就不會讀出界。

- 題目：https://leetcode.com/problems/longest-common-prefix/
- 限制：`1 <= strs.length <= 200`，`0 <= strs[i].length <= 200`，只含小寫英文字母
- 程式：[prob14.cpp](prob14.cpp)（g++ 12，`-std=c++17`）

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| 公共前綴 | 每個字串都以它開頭的字串；空字串一定是公共前綴 |
| 第 i 欄 | 每個字串的第 i 個字元排成一欄 |
| 基準字元 | `strs[0][i]`，第 i 欄其他字元都要等於它 |
| `minLength` | 最短字串的長度，也是答案長度的上限 |
| 垂直掃描 | 外層走欄 i、內層走字串 j；相對於外層走字串的「水平掃描」 |

關鍵性質：**答案長度 = 第一個「不是全部相同」的欄號**。如果前 `minLength` 欄都相同，答案就是最短字串的長度。

## 2. 框架：先量最短，再逐欄比

![垂直掃描，一欄一欄比](figs/prob14-vertical.png)

- **量上限**：掃一遍算出 `minLength`
- **逐欄比**：`i` 從 0 到 `minLength - 1`，每欄用 `strs[0][i]` 當基準，`j` 從 1 往下比
- **早停**：第一個不同的字元出現，回傳 `strs[0].substr(0, i)`
- **全部通過**：前 `minLength` 欄都相同，回傳 `strs[0].substr(0, minLength)`

各種解法比較（S = 所有字串長度總和，n = 字串數，m = 最短長度）：

| 解法 | 時間 | 優點 | 缺點 |
|---|---|---|---|
| 水平掃描：前綴逐個字串縮短 | O(S) | 好寫 | 短字串在後面時，前面的長前綴白比（見 §4.3） |
| **垂直掃描（本解）** | **O(n × m)**，第一個不同就停 | 比較次數最少，約 n × (答案長度 + 1) | 要先處理「讀出界」，本解用 `minLength` |
| 排序後只比頭尾 | O(S log n) | 只比兩個字串 | 排序本身就比掃描貴 |
| 分治／二分答案長度 | O(S) / O(S log m) | 面試延伸題 | n ≤ 200 時沒必要 |

### 2.1 檔案地圖

    prob14.cpp               ---- 解答（Solution::longestCommonPrefix）＋ main 跑五組範例
    logs/prob14-verify.log   ---- 驗證輸出（sanitizer、逐欄追蹤、固定測資、隨機對拍、耗時）
    figs/prob14-*.svg / .png ---- 筆記用圖；figs/prob14-figs.py 產生 svg 並轉 png

## 3. 總流程

入口：`Solution().longestCommonPrefix({"flower", "flow", "flight"})`

    longestCommonPrefix(strs)->
        minLength = min(每個字串的長度)            ## 1、答案長度的上限（重點關注：防止讀出界）
        for i in 0..minLength-1:                   ## 2、一欄一欄往右
            c = strs[0][i]                          ## 2.1、基準字元
            for j in 1..n-1:
                if strs[j][i] != c:                 ## 2.2、有人不一樣 → 答案就是前 i 個字元
                    return strs[0].substr(0, i)
        return strs[0].substr(0, minLength)         ## 3、前 minLength 欄全部相同

## 4. 詳細分析

### 4.1 longestCommonPrefix（[prob14.cpp:10](prob14.cpp#L10)）

```cpp
    string longestCommonPrefix(vector<string>& strs) {
        // 用 INT_MAX 當「無限大」的初值，存進 size_t；任何字串長度（≤ 200）都比它小
        // 型別對齊的寫法是 SIZE_MAX，或直接用 strs[0].length() 當初值
        size_t minLength = INT_MAX;
        int numStrings = strs.size();

        // 第一遍：找最短長度。公共前綴不可能比最短的字串長
        for (int i = 0; i < numStrings; ++i) {
            minLength = min(minLength, strs[i].length());
        }

        // 第二遍：一欄一欄比。i < minLength 保證每個 strs[j][i] 都在範圍內
        // （int 跟 size_t 比較，有 -Wsign-compare 警告；長度 ≤ 200 不會出事）
        for (int i = 0; i < minLength; i++) {
            // 基準：第 0 個字串的第 i 個字元
            char currentChar = strs[0][i];
            for (int j = 1; j < numStrings; j++) {
                // 有一個不一樣，答案就是前 i 個字元（第 0～i-1 欄都相同）
                if (strs[j][i] != currentChar) {
                    return strs[0].substr(0, i);
                }
            }
        }
        // 前 minLength 欄全部相同：最短的字串整個就是公共前綴
        return strs[0].substr(0, minLength);
    }
```

**小結**：兩遍掃描。第一遍 O(n) 算出上限，第二遍逐欄比，碰到第一個不同就回傳。內層 `j` 從 1 開始，因為 `strs[0]` 是基準，不用跟自己比。只有一個字串時，內層迴圈一次都不跑，結果是 `strs[0]` 整個字串，剛好是對的。有空字串時 `minLength = 0`，第二層迴圈不跑，回傳空字串，也是對的。

`strs[0]` 在空陣列時會出界，但題目保證 `strs.length >= 1`。

### 4.2 `minLength` 的角色

`minLength` 同時做了兩件事：

1. **防止讀出界**：`i < minLength` 保證每個 `strs[j][i]` 都在 `[0, size)` 內
2. **處理「全部相同」的收尾**：例如 `["abc", "abcd", "ab"]`，前 2 欄都相同，迴圈正常跑完，最後的 return 回傳 `"ab"`

其實不先算 `minLength` 也能寫，只是要靠一個比較冷門的規則：C++11 起，`s[s.size()]` 保證回傳 `'\0'`。外層改成 `i < strs[0].size()`，某個比較短的字串走到結尾時，`strs[j][i]` 會讀到 `'\0'`，而輸入只有小寫字母，一定不相等，於是就在這裡回傳。i 不可能超過 `size()`，因為剛好等於時就已經回傳了。這個變體我也跑了 10 萬組隨機測資，並開 `-D_GLIBCXX_ASSERTIONS` 和 ASan 檢查，結果都是 0 失敗、沒有報錯（[logs/prob14-verify.log](logs/prob14-verify.log)）。不過這樣寫依賴一個多數人不熟的規則，讀的人要多想一步。本解先算 `minLength`，意圖一看就懂，多花的那一遍 O(n) 很值得。

### 4.3 為什麼選垂直，不選水平

![水平 vs 垂直的比較次數](figs/prob14-compare.png)

水平掃描是拿 `strs[0]` 當候選前綴，再依序跟每個字串比、砍短。如果前面的字串都很像、最後一個很短（`["abcdefg", "abcdefg", "abcdefg", "x"]`），前兩輪各比 7 次都白費，最後才被 `"x"` 砍成空字串，總共比了 15 次。垂直掃描先算出 `minLength = 1`，只比第 0 欄，總共 3 次。

公平起見，垂直掃描算 `minLength` 還要多走一遍 n 個字串，但那只是讀長度，不比字元。兩種寫法最壞都是 O(S)，差別在**最好情況**：垂直掃描的比較次數只跟答案長度有關，不受個別長字串影響。

## 5. 驗證

驗證環境：g++ 12 `-O2 -std=c++17`，aarch64。完整輸出在 [logs/prob14-verify.log](logs/prob14-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| main | `-Wall -Wextra -fsanitize=address,undefined` 編譯執行 `prob14.cpp` | 一個 `-Wsign-compare` 警告（第 19 行）；輸出 `"fl"`、`""`、`"inters"`、`""`、`"throne"`，跟註解一致 |
| 逐欄追蹤 | 印出 `["flower","flow","flight"]` 每欄的比較 | `minLength = 4`；i=0、1 全部相同；i=2 時 `'i' ≠ 'o'`，回傳 `"fl"` |
| 固定測資 | 範例加上單一字串 `["a"]`、`[""]`、空字串在前／後、前綴就是最短字串（`["abc","abcd","ab"]`）、`["aaa","aa","a"]`、第一個字元就不同 | 全部跟水平掃描的參考解一致 |
| 隨機對拍 | 10 萬組：1～8 個字串，共用前綴 0～5 個字元再接 0～3 個隨機字元，字母只有 `{a,b}`，含空字串（seed 12345） | 本解失敗 0；不算 `minLength` 的變體失敗 0；排序比頭尾失敗 0 |
| sanitizer | 同一組對拍開 `-fsanitize=address,undefined -D_GLIBCXX_ASSERTIONS` 再跑 | 沒有任何越界或 UB 報告 |
| 耗時 | 200 個字串 × 200 字元（題目上限），全部相同／只有最後一格不同 | 平均約 37 µs／次 |

## 6. 複雜度與延伸

- **時間 O(n × m)**：n 個字串、最短長度 m；第一個不同就停，實際是 O(n × (答案長度 + 1))，再加上算 `minLength` 的 O(n)
- **空間 O(1)**：不算回傳的字串
- **小改進**：`minLength` 初值用 `strs[0].length()`，就不需要 `<climits>` 和 `INT_MAX`；迴圈變數改成 `size_t`，就沒有 sign-compare 警告
- **排序比頭尾**：字典序排序後，最小和最大的兩個字串差最多，它們的公共前綴就是全部的公共前綴。很短，但多了 O(S log n) 的排序
- **Trie**：如果是「同一組字串、很多次查詢」（例如每次加一個字串就要問公共前綴），建一棵前綴樹，從根往下走到第一個分岔或字串結尾的節點
- **同類題**：208（實作 Trie）、1268（搜尋建議系統，也是前綴＋排序）

## 7. 重點整理

- 垂直掃描：外層走欄、內層走字串，`strs[0][i]` 當基準，第一個不同就回傳 `substr(0, i)`
- 先算 `minLength`：答案不可能比最短字串長，同時保證 `strs[j][i]` 不會出界
- 前 `minLength` 欄都相同時，迴圈正常結束，回傳最短長度的前綴
- 單一字串、空字串都不用特判，迴圈自然處理
- 比水平掃描好的地方：比較次數只跟答案長度有關，不會被一個很短的字串拖累
- 一句話：一欄一欄點名，第一個答錯的人出現就下課

## 參考

- LeetCode 14：https://leetcode.com/problems/longest-common-prefix/
