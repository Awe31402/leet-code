# LeetCode 13. 羅馬數字轉整數（由右往左，比右邊鄰居）

羅馬數字大部分時候是「把每個字母的值加起來」，`VIII` = 5 + 1 + 1 + 1。麻煩的是 4、9 這類減法寫法：`IV` 的 `I` 要減、`VI` 的 `I` 要加，同一個字母要看它**旁邊是誰**才知道正負。如果把六種減法組合（`IV IX XL XC CD CM`）一個一個拿出來比對，分支多又容易漏。其實只要一條規則：**一個字母比它右邊那個小，就是減；否則就是加**。從右往左掃，右邊那個剛好就是上一步看過的，記在一個變數裡就好。

- 題目：https://leetcode.com/problems/roman-to-integer/
- 限制：`1 <= s.length <= 15`，`s` 只含 `I V X L C D M`，保證是 `[1, 3999]` 內的合法羅馬數字
- 程式：[prob13.cpp](prob13.cpp)（g++ 12，`-std=c++17`）
- 反過來的題目：[prob12.md](prob12.md)（整數轉羅馬數字）

## 1. 基本概念

| 字母 | `I` | `V` | `X` | `L` | `C` | `D` | `M` |
|---|---|---|---|---|---|---|---|
| 值 | 1 | 5 | 10 | 50 | 100 | 500 | 1000 |

| 名詞 | 意思 |
|---|---|
| 加法 | 大的在左、小的在右（或一樣大）就相加：`VI` = 6、`III` = 3 |
| 減法 | 小的**緊貼**在大的左邊就相減：`IV` = 4、`CM` = 900。合法的只有六種組合 |
| `currentValue` | 目前這個字母的值 |
| `prevValue` | 上一步處理的字母的值；由右往左掃時，就是**右邊鄰居** |

關鍵觀察：合法羅馬數字裡，減法一定是「一個小的貼在一個大的左邊」，不會有 `IIX` 這種兩個一起減。所以判斷一個字母的正負，只要看它右邊那一個就夠了。

## 2. 框架：一條規則、一次掃描

![只要跟右邊鄰居比](figs/prob13-rule.png)

- **查值**：建構子把 7 個字母和值放進 `romanMap`
- **由右往左掃**：每個字母和 `prevValue`（右邊鄰居）比，小於就減，否則就加
- **記住自己**：處理完把 `prevValue` 換成自己，給左邊那個比

各種寫法比較：

| 寫法 | 怎麼判斷減法 | 備註 |
|---|---|---|
| 枚舉六種減法組合 | 先看兩個字元是不是 `IV`、`IX`、…，是就整組加 4、9、…，跳兩格 | 最直白，但要列六個特例 |
| 由左往右，看 `s[i+1]` | `value(s[i]) < value(s[i+1])` 就減 | 每個字母查兩次表，最後一個要檢查 `i+1` 有沒有越界 |
| **由右往左，看 `prevValue`（本解）** | `cur < prev` 就減 | 右邊鄰居的值已經算過，不用再查；也沒有邊界問題 |

### 2.1 檔案地圖

    prob13.cpp               ---- 解答（Solution 建構子＋romanToInt）＋ main 跑題目三個範例
    logs/prob13-verify.log   ---- 驗證輸出（sanitizer、追蹤、固定測資、跟 prob12 來回轉換窮舉、非法輸入、耗時）
    figs/prob13-*.svg / .png ---- 筆記用圖；figs/prob13-figs.py 產生 svg 並轉 png

## 3. 總流程

入口：`Solution().romanToInt("MCMXCIV")`

    Solution()->                                ## 0、建表：I→1、V→5、…、M→1000
    romanToInt(s)->
        result = 0, prevValue = 0               ## 最右邊的字母沒有右鄰居，prev 從 0 開始，一定是加
        for i = n-1 down to 0:                  ## 1、由右往左（重點關注：為什麼是這個方向）
            cur = romanMap[s[i]]
            if cur < prevValue:                 ## 2、比右邊鄰居小 → 減法組合的左半
                result -= cur
            else:                               ## 3、一樣大或比較大 → 加
                result += cur
            prevValue = cur                     ## 4、自己變成左邊那個的右鄰居
        return result

## 4. 詳細分析

### 4.1 Solution 建構子（[prob13.cpp:8](prob13.cpp#L8)）

```cpp
    Solution() {
        // 兩個平行陣列：第 k 個字母對應第 k 個值
        char characters[] = {'I', 'V', 'X', 'L', 'C', 'D', 'M'};
        int values[] = {1, 5, 10, 50, 100, 500, 1000};
        for (int i = 0; i < 7; i++) {
            romanMap[characters[i]] = values[i];
        }
    }
    。。。
private:
    // 字母 → 值；每個 Solution 物件建一次
    unordered_map<char, int> romanMap;
```

**小結**：把對照表放在成員變數、建構子裡填好，`romanToInt` 被呼叫多次時不用重建。也可以直接寫成 `unordered_map<char, int> romanMap = {{'I', 1}, {'V', 5}, …};`，一行初始化，不用兩個平行陣列。但 key 只有 7 個大寫字母時，雜湊表其實是大材小用，見 §4.3。

### 4.2 romanToInt（[prob13.cpp:16](prob13.cpp#L16)）

```cpp
    int romanToInt(string s) {
        int result = 0;
        // 最右邊的字母沒有右鄰居；prev 從 0 開始，任何字母都 >= 0，所以第一步一定是加
        int prevValue = 0;

        // s.length() - 1 是 size_t 運算再轉成 int；題目保證長度 >= 1，不會出事
        // （空字串時 0 - 1 會繞回 SIZE_MAX，轉成 int 在 g++ 上是 -1，迴圈剛好不執行）
        for (int i = s.length() - 1; i >= 0; i--) {
            // 注意：[] 查不到 key 時會插入一筆值為 0 的資料（見 4.3）
            int currentValue = romanMap[s[i]];
            // 規則只有一條：比右邊鄰居小就是減法組合的左半，要減
            // 用 < 而不是 <=：III、XX 這種相同字母要相加
            if (currentValue < prevValue) {
                result -= currentValue;
            } else {
                result += currentValue;
            }
            // 往左走一步，自己就變成下一個字母的右鄰居
            prevValue = currentValue;
        }
        return result;
    }
```

![MCMXCIV 逐步追蹤](figs/prob13-trace.png)

**小結**：由右往左掃一次，每個字母查一次表，再和右邊鄰居比大小決定正負。`MCMXCIV` 拆開來就是 `+1000 −100 +1000 −10 +100 −1 +5`：三個減號剛好對應 `CM`、`XC`、`IV` 三組減法的左半。

為什麼方向選由右往左：由左往右也可以，但判斷 `s[i]` 時要先偷看 `s[i+1]`，等於每個字母查兩次表，而且最後一個字母要另外檢查 `i+1 < n`。由右往左時，「右邊鄰居」就是剛處理完的那個，值已經存在 `prevValue` 裡了，迴圈內不需要任何邊界判斷。

### 4.3 兩個小地方

**1. `romanMap[s[i]]` 會偷偷插入**

`[]` 查不到 key 時，會先插入一筆 `{key, 0}` 再回傳 0。題目保證只有 7 個合法字母，所以不影響答案。但如果輸入有別的字元，例如 `"ABC"`，回傳的會是 100：`A`、`B` 被當成 0，而且表裡從此多了 `'A'`、`'B'` 兩筆。只想查、不想插入時，用 `find` 或 `at`（查不到會丟例外）。

**2. 雜湊表對 7 個字母來說太重了**

key 是 `char`，範圍很小，直接開 `int value[128]` 陣列，`value['I'] = 1` …，查表就是一次陣列存取。實測 1～3999 全部轉一次，平均每個字串：

| 查表方式 | 平均耗時 |
|---|---|
| `unordered_map<char, int>`（本解） | 91.6 ns |
| `int[128]` 陣列 | 9.3 ns |

差了大約 10 倍：雜湊表每次要算 hash、找 bucket、比 key，陣列只要一次記憶體存取。另一種常見寫法是 `switch (c) { case 'I': return 1; … }`，編譯器通常會把它變成跳躍表，速度跟陣列差不多。n ≤ 15 時兩種在 LeetCode 上都看不出差別，但「key 範圍小就用陣列」是值得養成的習慣（prob3 也是同樣情況，見 [prob3.md §6](prob3.md)）。

## 5. 驗證

驗證環境：g++ 12 `-O2 -std=c++17`，aarch64。完整輸出在 [logs/prob13-verify.log](logs/prob13-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| main | `-Wall -Wextra -fsanitize=address,undefined` 編譯執行 `prob13.cpp` | 沒有警告；輸出 `1994`、`58`、`3`，跟題目一致 |
| 追蹤 | 印出 `MCMXCIV` 每一步的 cur、prev、result | 5 → 4 → 104 → 94 → 1094 → 994 → 1994 |
| 固定測資 | 範例，加上六種減法組合各一、`I`、`MMMCMXCIX`（3999）、`MDCLXVI`（每個字母各一次）、`CDXLIV` | 全部正確 |
| 窮舉來回轉換 | 1～3999 每個數先用 [prob12](prob12.md) 的 `intToRoman` 轉成羅馬數字，再用本解轉回來 | 3999 個全部轉回原值；由左往右的寫法也是 0 失敗 |
| 非法輸入（只是觀察） | `IIII`、`IC`、`VX`、`MMMM`、`ABC` | 4、99、5、4000、100：不檢查合法性，照規則照算 |
| 耗時 | 1～3999 全部轉一次，重複 200 輪 | 平均 91.6 ns／字串；換成 `int[128]` 是 9.3 ns |

窮舉來回轉換同時驗證了兩題：只要 prob12 或 prob13 有一個錯，轉回來就對不上。

## 6. 複雜度與延伸

- **時間 O(n)**：每個字母查一次表、比較一次。n ≤ 15，實際上是常數
- **空間 O(1)**：對照表固定 7 筆
- **驗證合法性**：題目保證輸入合法，所以 `IC`（應寫成 `XCIX`）、`VX`、`IIII` 都照算不報錯。如果要檢查，最簡單的方法是把結果用 prob12 轉回羅馬數字，跟原字串比對，不一樣就是不合法
- **同類題**：12（反過來，整數轉羅馬數字）、273（整數轉英文單字，也是「逐段查表再拼起來」）

## 7. 重點整理

- 一條規則：字母比它**右邊鄰居**小就減，否則就加；不用列六種減法組合
- 由右往左掃，右邊鄰居就是 `prevValue`，不用偷看 `s[i+1]`，也沒有邊界問題
- 用 `<` 不是 `<=`：`III` 這種相同字母要相加
- `romanMap[c]` 查不到會插入 0；key 只有 7 個字母時，`int[128]` 陣列比 `unordered_map` 快約 10 倍
- 跟 prob12 窮舉 1～3999 來回轉換，兩題一起驗證
- 一句話：每個字母只要回頭看一眼右邊的鄰居，就知道自己是加還是減

## 參考

- LeetCode 13：https://leetcode.com/problems/roman-to-integer/
