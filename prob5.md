# LeetCode 5. 最長回文子字串（中心擴展法）

給一個字串 `s`，找出其中最長的回文子字串。最直接的暴力法是枚舉所有子字串（O(n²) 個），再逐一檢查是不是回文（每個 O(n)），總共 O(n³)，n = 1000 時大約要做 10⁹ 次比對。中心擴展法換個方向想：**不是去檢查子字串是不是回文，而是從回文的中心往外長**，長不下去就停，這樣可以把複雜度降到 O(n²)，額外空間 O(1)。

- 題目：https://leetcode.com/problems/longest-palindromic-substring/
- 限制：`1 <= s.length <= 1000`，`s` 只包含數字和英文字母
- 程式：[prob5.h](prob5.h)（解答）、[prob5_test.cpp](prob5_test.cpp)（Google Test 單元測試），g++ 12，`-std=c++17`

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| 回文 | 正著讀、反著讀都一樣，例如 `aba`、`abba` |
| 中心 | 回文左右對稱的那條軸。每個回文都有唯一的中心 |
| 奇數中心 | 軸落在一個字元上，例如 `aba` 的 `b`。對應 `expand(i, i)` |
| 偶數中心 | 軸落在兩個字元之間，例如 `abba` 中間的兩個 `b` 之間。對應 `expand(i, i+1)` |
| 擴展 | 從中心開始，只要左右兩邊的字元相同，就同時往外各走一格 |

關鍵性質：**如果 `s[l..r]` 是回文，而且 `s[l-1] == s[r+1]`，那 `s[l-1..r+1]` 也是回文。** 所以從中心往外長的時候，每一步只要比對新加進來的兩個字元，前面已經比過的不用重比。

## 2. 框架：枚舉 2n−1 個中心

![回文的兩種中心](figs/prob5-centers.png)

- **外層**：枚舉所有可能的中心。長度 n 的字串有 n 個字元中心加上 n−1 個間隙中心，共 2n−1 個
- **內層**：從每個中心往外擴展，得到「以這個中心為軸的最長回文」
- **記錄**：只保留目前最長的那個，存成起點 `bestL` 和長度 `bestLen`，最後才 `substr` 一次

每個回文都有唯一的中心，所以只要把 2n−1 個中心都試過，就不會漏掉任何回文。

各種解法比較：

| 解法 | 時間 | 額外空間 | 備註 |
|---|---|---|---|
| 暴力枚舉 + 檢查 | O(n³) | O(1) | 用來對拍驗證 |
| DP：`dp[i][j]` 表示 `s[i..j]` 是不是回文 | O(n²) | O(n²) | n = 1000 時要開 10⁶ 格 |
| **中心擴展（本解）** | **O(n²)** | **O(1)** | 好寫，面試首選 |
| Manacher | O(n) | O(n) | 見 §6 |

### 2.1 檔案地圖

    prob5.h                  ---- 解答（Solution::longestPalindrome），就是貼到 LeetCode 的內容
    prob5_test.cpp           ---- Google Test 單元測試（題目範例、邊界、隨機對拍、n = 1000）
    CMakeLists.txt           ---- 用 /usr/src/googletest 建 gtest；add_problem(probN) 加一題
    logs/prob5-verify.log    ---- 現行版本的 gtest 輸出
    logs/prob5-v1-bugs.log   ---- 第一版（有 bug）的輸出，對照 §4.3
    figs/prob5-*.svg / .png  ---- 筆記用圖；figs/prob5-figs.py 產生 svg 並轉 png

## 3. 總流程

入口：`Solution().longestPalindrome("babad")`

    longestPalindrome(s)->
        for i in 0..n-1:
            expand(i, i)          ## 1、試奇數中心，回傳長度 len1（重點關注：回傳值怎麼算）
            expand(i, i+1)        ## 1、試偶數中心，回傳長度 len2
            len = max(len1, len2)
            if len > bestLen:     ## 2、刷新紀錄，從中心 i 算回起點（重點關注：一條公式通吃奇偶）
                bestL = i - (len-1)/2
        return s.substr(bestL, bestLen)   ## 3、最後只切一次字串

## 4. 詳細分析

### 4.1 expand（[prob5.h:14](prob5.h#L14)）

```cpp
        // 擴張中心法
        // 傳入 (i, i) 是奇數中心，(i, i+1) 是偶數中心；同一個函式處理兩種情況
        auto expand = [&](int left, int right) {
            // 三個條件：左邊沒越界、右邊沒越界、兩端字元相同，才繼續往外走
            // (i, i+1) 若 s[i] != s[i+1]，一次都不會進迴圈，回傳 i+1-i-1 = 0
            while (left >= 0 && right < n && s[left] == s[right]) {
                left--;
                right++;
            }
            // 迴圈結束時 left、right 都「多走了一格」，停在第一個不符合的位置
            // 真正的回文是 [left+1, right-1]，長度 = (right-1) - (left+1) + 1
            return right - left - 1; // length of the palindrome
        };
```

![expand(1,1) 的逐步追蹤](figs/prob5-expand-trace.png)

**小結**：`expand` 回傳「以這個中心為軸的最長回文長度」。最容易寫錯的是回傳值：while 停下來的那一刻，`left`、`right` 已經停在回文的外面，所以長度是 `right - left - 1`，不是 `right - left + 1`。不管是因為**越界**還是**字元不同**停下來，這個公式都成立，所以迴圈結束後不用再檢查是哪個原因停的（第一版就栽在這裡，見 §4.3）。

`expand` 用 lambda、`[&]` 捕捉 `s` 和 `n`，是為了不用把字串當參數傳來傳去；`s` 本身也不會被修改。

### 4.2 longestPalindrome 主迴圈（[prob5.h:22](prob5.h#L22)）

```cpp
        int n = s.size();
        int bestL = 0;
        // 任何非空字串至少有長度 1 的回文（單一字元），所以初始值給 1
        // 這樣 "ab" 這種找不到更長回文的輸入也會回傳 "a"，不會是空字串
        int bestLen = s.empty() ? 0 : 1;
        。。。（expand，見 4.1）
        for (int i = 0; i < n; ++i) {
            int len1 = expand(i, i);     // 奇數 length palindromes
            int len2 = expand(i, i + 1); // 偶數 length palindromes
            int len = max(len1, len2);
            if (len > bestLen) {
                bestLen = len;
                // 從中心 i 和長度 len 算回起點，奇偶通用（見下圖）
                bestL = i - (len - 1) / 2;
            }
        }

        // 迴圈裡只記數字，最後才切一次字串，避免每次刷新都複製子字串
        return s.substr(bestL, bestLen);
```

![從中心 i 和長度 len 算回起點](figs/prob5-bestl.png)

**小結**：每個 `i` 試兩個中心，取比較長的那個。起點公式 `i - (len-1)/2` 同時適用奇數和偶數：奇數時 `i` 剛好在正中間，左邊有 `(len-1)/2` 個字元；偶數時 `i` 是左半的中心，左邊有 `len/2 - 1` 個字元，在整數除法下剛好等於 `(len-1)/2`。

### 4.3 第一版踩過的坑

第一版只用一個 `j` 從字元中心往外擴，`babad` 能過，但其他測資幾乎全錯（[logs/prob5-v1-bugs.log](logs/prob5-v1-bugs.log)）：

| 輸入 | 第一版輸出 | 正確 | 原因 |
|---|---|---|---|
| `aba`、`racecar` | `""` | 整個字串 | while 結束後多了一個檢查：「如果是因為越界才停下來就 `continue`」。但回文擴到字串邊界正是最長的情況，結果反而被丟掉 |
| `cbbd`、`abba` | `""` | `bb`、`abba` | 只試了字元中心，偶數長度的回文永遠找不到 |
| `a`、`ab` | `""` | `a` | `result` 初始是 `""`，只有找到長度 ≥ 3 才會更新 |
| `babad` | `aba` | `bab` 或 `aba` | 碰巧對：`bab` 在 i=1 擴到邊界被丟掉，但 i=2 的 `aba` 沒碰到邊界 |

教訓：範例測資會過不代表對，邊界要另外測，包括單一字元、整串都是回文、偶數長度。

## 5. 驗證

用 Google Test（系統的 googletest 1.12.1 原始碼，由 CMake 一起建）寫單元測試，測試在 [prob5_test.cpp](prob5_test.cpp)：

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release   # 第一次才需要
cmake --build build -j4
ctest --test-dir build --output-on-failure       # 或直接 ./build/prob5_test
```

| 測試 | 檢查什麼 | 結果 |
|---|---|---|
| `Example1_Babad`、`Example2_Cbbd` | 題目範例；`babad` 用 `AnyOf` 同時接受 `bab`、`aba` | 通過 |
| `EdgeCases/*`（參數化，13 組） | 單一字元、沒有重複字元（要回傳 `a` 不是空字串）、貼齊左右邊界、偶數長度、全部相同、反轉陷阱 `abacdfgdcaba`、數字 | 通過 |
| `MatchesBruteForceOnRandomStrings` | 20000 組長度 0～14、字母只有 `{a,b,c}` 的隨機字串（字母少才容易出現回文），固定種子；檢查回傳值是回文、是 `s` 的子字串、長度等於 O(n³) 暴力解 | 通過 |
| `MaxLengthAllSame`、`MaxLengthPalindromeInMiddle` | n = 1000（題目上限），包含 O(n²) 最壞情況 `aaaa…a` | 通過 |

18 個測試全部通過，總共 12 ms（g++ 12 Release，aarch64），輸出在 [logs/prob5-verify.log](logs/prob5-verify.log)。

**測試有沒有用？** 把 §4.3 的第一版換進 `prob5.h` 跑同一套測試，18 個裡有 17 個失敗，只有碰巧答對的 `Example1_Babad` 通過。§4.3 列的三個 bug 都會被抓到。

## 6. 複雜度與延伸

- **時間 O(n²)**：2n−1 個中心，每個最多擴 n/2 步。最壞情況是 `aaaa…a`，見 §5
- **空間 O(1)**：只用了幾個整數（不算回傳的字串）
- **更快的做法：Manacher，O(n)**。中心擴展慢在每個中心都從 0 開始擴。Manacher 記住目前右邊界最遠的回文 `[C - p[C], R]`，處理 `i` 時，`i` 對 `C` 的鏡像點 `2C - i` 已經算過，`p[i]` 可以直接從 `min(R - i, p[2C - i])` 開始擴，只有超過 `R` 的部分才要真的去比對。`R` 只會往右移，所以總比對次數是 O(n)。另外在字元之間插入 `#`（`abba` → `#a#b#b#a#`），所有回文都變成奇數長度，不用再分奇偶處理。n ≤ 1000 時用不到，面試被追問「能不能更快」時再講

## 7. 重點整理

- 每個回文都有唯一的中心，枚舉 2n−1 個中心（n 個字元 + n−1 個間隙）就不會漏
- 奇數用 `expand(i, i)`，偶數用 `expand(i, i+1)`，同一個函式處理兩種
- while 停下來時左右指標都已經在回文外面，所以長度是 `right - left - 1`；不管是越界還是字元不同停的，公式都一樣，不用再多做判斷
- 起點 `i - (len-1)/2` 奇偶通用
- 迴圈裡只記起點和長度，最後才 `substr` 一次
- 一句話：不要去檢查子字串是不是回文，而是從中心讓它自己長出來

## 參考

- LeetCode 5：https://leetcode.com/problems/longest-palindromic-substring/
- Manacher's algorithm：https://en.wikipedia.org/wiki/Longest_palindromic_substring#Manacher's_algorithm
