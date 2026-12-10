# LeetCode 3. 無重複字元的最長子字串（滑動窗口＋最後位置表）

給一個字串 `s`，找出不含重複字元的最長子字串長度。暴力法是枚舉每個起點，往右走到第一個重複字元為止，最壞 O(n²)；n = 5×10⁴ 時要做約 10⁹ 次。滑動窗口的想法是：**右端 `end` 每步往右一格，左端 `start` 只在出現重複時往右跳，兩個指標都只往右走**，所以總共只走 O(n) 步。這次寫錯的地方，就是讓 `start` 往回走了。

- 題目：https://leetcode.com/problems/longest-substring-without-repeating-characters/
- 限制：`0 <= s.length <= 5 * 10^4`，`s` 由英文字母、數字、符號和空白組成
- 程式：[prob3.cpp](prob3.cpp)（g++ 12，`-std=c++17`）

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| 窗口 | `s[start..end]`（兩端都含），隨時保持「裡面沒有重複字元」 |
| `end` | 右端，每輪加一，把 `s[end]` 拉進窗口 |
| `start` | 左端，`s[end]` 跟窗口裡某個字元重複時，跳到那個字元的下一格 |
| `charIndexMap[c]` | 字元 `c` **最後一次出現的位置**。注意：不是「窗口裡有沒有 `c`」 |
| 舊紀錄 | `start` 往右跳之後，左邊被丟出窗口的字元還留在 map 裡，位置 `< start` |

兩個不變式：

1. 每輪結束時，`s[start..end]` 沒有重複字元
2. **`start` 只增不減**（窗口的左端不會往回長）

## 2. 框架：一個指標掃，一張表記位置

![滑動窗口與 map 的舊紀錄](figs/prob3-window.png)

- **擴**：`end` 往右一格，新字元 `c = s[end]` 進窗口
- **縮**：如果 `c` 上次出現的位置**在窗口內**，`start` 直接跳到它的下一格；在窗口外就不用動
- **記**：用 `end - start + 1` 更新最大值，再把 `map[c]` 改成 `end`

map 裡的紀錄只會被覆蓋，不會被刪掉。這是「懶刪除」：不在 `start` 移動時清表，改成**查表時再判斷紀錄還有沒有效**。這個判斷就是 `map[c] >= start`，漏掉它就是這次的 bug（§4.2）。

各種寫法比較：

| 寫法 | 縮窗方式 | 時間 | 會不會踩這次的坑 |
|---|---|---|---|
| 暴力：每個起點往右走 | — | O(n²) | 不會；用來對拍 |
| `unordered_set` ＋ while 縮窗 | 重複時 `erase(s[start++])`，一格一格移，直到重複字元被移出去 | O(n)（每個字元進出各一次） | 不會：set 真的只裝窗口內的字元 |
| **`unordered_map` 存最後位置（本解）** | `start` 一次跳到 `map[c] + 1` | O(n) | **會**：map 裡有窗口外的舊紀錄，要檢查 `>= start` |
| `int last[128]` 陣列取代 map | 同上 | O(n)，常數最小 | 會，同上 |

### 2.1 檔案地圖

    prob3.cpp                ---- 解答（Solution::lengthOfLongestSubstring）＋ main 跑範例和 ccbbcc
    logs/prob3-verify.log    ---- 舊版 vs 修正版：固定測資、逐步追蹤、隨機對拍、耗時
    figs/prob3-*.svg / .png  ---- 筆記用圖；figs/prob3-figs.py 產生 svg 並轉 png

## 3. 總流程

入口：`Solution().lengthOfLongestSubstring("ccbbcc")`

    lengthOfLongestSubstring(s)->
        start = 0, maxLength = 0
        for end in 0..n-1:
            c = s[end]
            if c 在 map 裡 且 map[c] >= start:   ## 1、重複，而且重複的那個還在窗口裡（重點關注：這次漏掉後半句）
                start = map[c] + 1               ## 1.1、左端跳過那個字元
            maxLength = max(maxLength, end - start + 1)   ## 2、窗口現在合法，量長度
            map[c] = end                         ## 3、更新最後位置（舊紀錄被覆蓋，不會刪除）
        return maxLength                         ## 4、迴圈內每步都量過，結尾不用再補

## 4. 詳細分析

### 4.1 lengthOfLongestSubstring（[prob3.cpp:8](prob3.cpp#L8)）

```cpp
    int lengthOfLongestSubstring(string s) {
        int start  = 0;
        int end   = 0;
        int maxLength = 0;
        // key：字元；value：這個字元最後一次出現的位置（可能已經在窗口外）
        unordered_map<char, int> charIndexMap;

        // s.length() 是 size_t，跟 int 比較會有 -Wsign-compare 警告；
        // 題目 n ≤ 5×10^4 不會出事，但習慣上可寫 end < (int)s.size()
        while (end < s.length()) {
            char endChar = s[end];

            // 兩個條件都要成立才縮窗：
            //   1. 這個字元以前出現過
            //   2. 它上次出現的位置還在窗口裡（>= start），不是已經被丟掉的舊紀錄
            // 少了第 2 條，start 可能被設成比現在更小的值，窗口往回長（見 4.2）
            if (charIndexMap.find(endChar) != charIndexMap.end()
                && charIndexMap[endChar] >= start) {
                start = charIndexMap[endChar] + 1;
            }

            // 走到這裡 s[start..end] 一定沒有重複，直接量長度
            maxLength = max(maxLength, end - start + 1);
            // 不管有沒有縮窗，都把最後位置改成 end
            charIndexMap[endChar] = end;
            end++;
        }

        // 迴圈每一步都已經用 end - start + 1 更新過，這裡不用再 max 一次
        return maxLength;
    }
```

**小結**：`end` 掃一遍，`start` 只往右跳。整個演算法的正確性靠「`start` 只增不減」：窗口只會從左邊丟字元、從右邊加字元。if 裡的 `>= start` 就是在守這個不變式。

等價又更短的寫法是用 `max` 讓 `start` 不會變小，不必分兩個條件：

```cpp
            if (charIndexMap.count(endChar))
                start = max(start, charIndexMap[endChar] + 1);
```

### 4.2 這次犯的錯：`start` 往回跳

舊版的 if 只有前半句：

```cpp
            // If can find the character in the map and its index is greater than or equal to start, update start
            if (charIndexMap.find(endChar) != charIndexMap.end()) {   // ← 少了 && charIndexMap[endChar] >= start
                start = charIndexMap[endChar] + 1;
            }
            ...
        return max(maxLength, end - start);   // ← 多餘的補丁
```

![ccbbcc 逐步追蹤：舊版 vs 修正版](figs/prob3-trace-ccbbcc.png)

`"ccbbcc"` 在 end=4 出事：

- end=3 處理第二個 `b`，`start` 跳到 3，窗口是 `"b"`。這時 map 裡的 `'c' → 1` 已經在窗口外
- end=4 處理 `c`，舊版只看到「`c` 出現過」，就設 `start = 1 + 1 = 2`，**`start` 從 3 退回 2**
- 窗口變成 `"bbc"`，裡面有兩個 `b`，卻被算成長度 3

最小反例是 `"abba"`（[logs/prob3-verify.log](logs/prob3-verify.log)）：

| 輸入 | 正確 | 舊版 | 出事的那一步 |
|---|---|---|---|
| `abcabcbb`、`bbbbb`、`pwwkew`、`pw` | 3、1、3、2 | 全對 | — |
| `ccbbcc` | 2 | 3 | end=4，`map['c']=1 < start=3`，start 3→2 |
| `abba` | 2 | 3 | end=3，`map['a']=0 < start=2`，start 2→1 |
| `tmmzuxt` | 5 | 6 | end=6，`map['t']=0 < start=2`，start 2→1 |
| 隨機 10 萬組（長度 0～12，字母 `{a,b,c,d}`） | — | **錯 39.2%** | — |

觸發條件是：字元 X 出現過，然後**另一個字元 Y 重複**，讓 `start` 跳過了 X 的舊位置，接著 X 又出現。也就是 `X … Y Y … X` 這種交錯。題目的四個範例剛好都沒有這種形狀，所以舊版全過。

### 4.3 思路盲點

**盲點 1：把 map 當成「窗口裡有哪些字元」**

這是根本原因。`find(c) != end()` 回答的是「`c` 在整個歷史裡出現過嗎」，但要問的是「`c` 現在在窗口裡嗎」。map 只在 `end` 那一側寫入，`start` 往右跳時沒有人把左邊的紀錄刪掉，所以 map 裡的內容 ⊇ 窗口內容，裡面混著舊紀錄。

如果寫的是 set ＋ erase 的版本，set 確實等於窗口，`count(c)` 就是正確的判斷。這次是**用了 map 跳躍的寫法，卻帶著 set 版本的想法去寫條件**。

> 自問：我的資料結構存的是「現在的狀態」還是「歷史紀錄」？如果是歷史，查到的東西有沒有過期？

**盲點 2：註解寫對了，code 沒寫**

舊版第 17 行註解寫著 "its index is greater than or equal to start"，條件其實已經想到了，只是沒寫進 if。腦中的版本是對的，所以讀自己的 code 時會自動「補上」那半句，很難看出來。

> 做法：寫完後把註解一句一句對到 code，每個條件都要找得到對應的那一行。

**盲點 3：沒有檢查「`start` 只增不減」這個不變式**

滑動窗口兩個指標都只往右走，這是 O(n) 的來源，也是正確性的來源。只要有一行在設 `start = …`，就該問一句：新值會不會比舊值小？這次如果問了，`map[c] + 1` 有可能小於 `start` 這件事馬上就會浮出來。直接寫 `start = max(start, …)` 就把不變式寫在 code 上了。

**盲點 4：在結尾補 `max(maxLength, end - start)`，而不是想清楚迴圈**

迴圈裡每一步都已經用 `end - start + 1` 量過窗口，迴圈結束時的窗口在最後一輪也已經量過，所以這行一定不會改變答案。加這種「保險」通常表示對迴圈的不變式沒把握，而且它也救不了真正的 bug：`ccbbcc` 錯在迴圈中間，結尾補多少次都沒用。

> 習慣：不確定迴圈對不對時，去找不變式，或用小例子手動追一遍，不要在結尾加補丁。

**盲點 5：測資只有範例**

四個範例都過，就以為寫對了。這題的 bug 要 `X … Y Y … X` 這種形狀才會觸發，但隨機字串裡很常見（10 萬組錯 39%）。範例會過不代表對；prob5 的第一版也是這樣（見 [prob5.md §4.3](prob5.md)）。

> 習慣：寫一個暴力解對拍，字母集取小一點（`{a,b,c,d}`），重複才會多，這類 bug 幾秒內就抓得到。

## 5. 驗證

驗證環境：g++ 12 `-O2 -std=c++17`，aarch64。完整輸出在 [logs/prob3-verify.log](logs/prob3-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| 固定測資 | 題目範例加上 `""`、`"a"`、`" "`、`"au"`、`"dvdf"`、`"abba"`、`"tmmzuxt"`、`"abcdefg"` | 修正版全對；舊版錯 `ccbbcc`、`abba`、`tmmzuxt` |
| 逐步追蹤 | 印出每一步的 `start`、窗口、長度 | 舊版在 `ccbbcc` 的 end=4、`abba` 的 end=3 標出「start 往回跳」 |
| 隨機對拍 | 10 萬組長度 0～12、字母 `{a,b,c,d}`，跟 O(n²) 暴力比較（seed 12345） | 舊版錯 39179 組（第一個反例 `dcbddc`）；修正版錯 0 組 |
| 耗時 | n = 50000（題目上限）隨機可列印 ASCII | 約 1 ms |

## 6. 複雜度與延伸

- **時間 O(n)**：`end` 走 n 步，每步一次 map 查詢／寫入（平均 O(1)）
- **空間 O(min(n, Σ))**：Σ 是字元集大小，ASCII 最多 128 個 key
- **更快的常數**：字元集固定時用 `int last[128]`，初值填 -1，就不用 `find`；條件寫成 `start = max(start, last[c] + 1)`，-1 + 1 = 0 不會影響 `start`，連「出現過沒」都不用判斷
- **小細節**：`find` 之後又用 `[]` 會查兩次表；可以存下 iterator（`auto it = m.find(c); if (it != m.end() && it->second >= start)`）
- **同類題**：只要是「窗口＋記錄最後位置」，都要處理舊紀錄，例如 LeetCode 159／340（最多 k 種字元的最長子字串）、904（水果成籃）

## 7. 重點整理

- 滑動窗口：`end` 每步右移，`start` 只在重複時往右跳，兩個都不會往回走
- map 存的是**最後位置**，`start` 移動時不會刪除，所以裡面有窗口外的舊紀錄
- 縮窗條件是「出現過**而且** `map[c] >= start`」，或直接寫 `start = max(start, map[c] + 1)`
- 這次的錯：少了 `>= start`，`start` 往回跳，窗口裡有重複還被算進長度；`abba` 是最小反例
- 結尾的 `max(maxLength, end - start)` 是多餘的補丁，迴圈裡已經量過
- 註解跟 code 要逐句對照；範例會過不代表對，用暴力解對拍
- 一句話：查表查到的是歷史，先確認它還在窗口裡，再拿來用

## 參考

- LeetCode 3：https://leetcode.com/problems/longest-substring-without-repeating-characters/
