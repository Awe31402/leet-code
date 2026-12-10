# LeetCode 8. 字串轉換整數 atoi（逐字元掃描、乘 10 前先查溢位）

把字串開頭的一段數字讀成 int：先跳過空白，再看有沒有一個 `+`／`-`，然後一直讀數字，碰到別的字元就停；超出 int 就夾到 `INT_MAX`／`INT_MIN`。難的不是轉數字，是**什麼時候該停**：`"+-12"`、`"0-1"`、`"  +0 123"` 這種輸入，規則稍微寫鬆一點就會多讀。溢位檢查直接沿用 [prob7](prob7.md) 的 `overflow`，但這次那半句 `digit > 7` 變成必要的。

- 題目：https://leetcode.com/problems/string-to-integer-atoi/
- 限制：`0 <= s.length <= 200`，`s` 由英文字母、數字、`' '`、`'+'`、`'-'`、`'.'` 組成
- 程式：[prob8.cpp](prob8.cpp)（g++ 11，`-std=c++17`）

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| 開頭空白 | 只算 `' '`（題目定義）；`'\t'` 不算，`"\t42"` 回傳 0 |
| 符號 | 最多一個，而且只能出現在數字前面 |
| `hasStarted` | 已經讀到符號或數字了沒；之後再遇到空白或符號就停 |
| `isNegative` | 有沒有讀到 `-` |
| `result` | **一律當正數累加**，最後才看 `isNegative` 加負號 |
| 夾住（clamp） | 超出 int 就回傳 `INT_MAX` 或 `INT_MIN`，不是回傳 0（跟 prob7 不同） |

## 2. 框架：三個階段，一個旗標

![三個階段和幾個例子](figs/prob8-phases.png)

- **跳空白**：`hasStarted == false` 時遇到 `' '` 就跳過
- **讀符號**：第一個 `+`／`-` 記下正負，`hasStarted = true`；之後再遇到符號就停
- **讀數字**：每讀一位先查溢位，再 `result * 10 + digit`
- **停**：其他字元（字母、`.`、已經開始後的空白）都停

程式沒有把三個階段寫成三段迴圈，而是用一個 `hasStarted` 旗標，在同一個 for 迴圈裡分辨。

各種寫法比較：

| 寫法 | 說明 |
|---|---|
| **一個迴圈＋`hasStarted`（本解）** | 一次掃完；但「什麼時候停」散在四個分支裡，要逐一確認 |
| 三段 while：`while (s[i]==' ') i++;` → 看一次符號 → `while (isdigit(s[i]))` | 階段寫在程式結構裡，第二個符號、數字後的空白自然就停了，比較不容易漏 |
| 有限狀態機（start／signed／number／end 四個狀態＋轉移表） | 規則變多時最好擴充，這題有點殺雞用牛刀 |
| 用 `long long` 累加再夾住 | 好寫，但 200 個字元的數字還是會爆 `long long`，一樣要提早停 |

### 2.1 檔案地圖

    prob8.cpp                ---- 解答（isdigit、overflow、myAtoi）＋ main 跑 9 個例子
    logs/prob8-verify.log    ---- 驗證輸出（main、固定測資、隨機對拍、耗時、拿掉某一行的行為）
    figs/prob8-*.svg / .png  ---- 筆記用圖；figs/prob8-figs.py 產生 svg 並用 inkscape 轉 png

## 3. 總流程

入口：`Solution().myAtoi("  -13+8")`

    myAtoi(s)->
        for c in s:
            if c == ' ' 且還沒開始:          ## 1、跳過開頭空白
                continue
            elif c 是 + 或 -:
                if 已經開始: break           ## 2、第二個符號（或數字後的符號）→ 停（重點關注）
                hasStarted = true, 記下正負
            elif isdigit(c):                 ## 3、讀數字
                hasStarted = true
                overflow(result, c - '0')->  ## 3.1、乘 10 前先查，會爆就回傳 INT_MAX／INT_MIN
                result = result * 10 + digit
            else:                            ## 4、其他字元（含開始後的空白）→ 停
                break
        return isNegative ? -result : result ## 5、最後才加負號

## 4. 詳細分析

### 4.1 myAtoi（[prob8.cpp:22](prob8.cpp#L22)）

```cpp
    int myAtoi(string s) {
        bool isNegative = false;
        int result = 0;          // 永遠 >= 0，最後才變號
        bool hasStarted = false; // 讀到符號或數字之後就是 true
        for (char& c : s) {
            if (c == ' ' && !hasStarted) {
                continue; // Skip leading whitespace
            } else if (c == '+' || c == '-') {
                // "+-12"、"0-1"、"-13+8"：符號前面已經有東西，就停在這裡
                // 用 break 跳出迴圈，跟其他「停」的情況走同一個出口（最後那行 return）
                if (hasStarted) {
                    break; // Stop parsing if a sign is encountered after starting
                }
                hasStarted = true;
                isNegative = (c == '-');
                // 不用 continue：if / else if 鏈到這裡就結束，自然進下一圈
            } else if (isdigit(c)) {
                hasStarted = true;
                // 傳進去的 digit 一定是 0～9（正的），所以只有正數那邊的檢查會成立
                // isNegative 時回傳 INT_MIN：見 4.3，"-2147483648" 也是走這條
                if (overflow(result, c - '0')) {
                    return isNegative ? INT_MIN : INT_MAX;
                }
                result = result * 10 + (c - '0');
            } else {
                // 字母、'.'、開始之後的空白（"  +0 123" 的第二個空白）都走這裡
                break;
            }
        }
        // result <= INT_MAX，所以 -result >= -INT_MAX，不會溢位
        return isNegative ? -result : result;
    }
```

**小結**：一個字元一個字元看，`hasStarted` 決定空白和符號是「跳過／記下」還是「停」。所有「停」都是 `break`，最後只有一個正常出口；另一個出口是溢位時直接回傳上下限。數字一律當正數累加，所以溢位只要查一邊；負號最後才加上去，`-result` 最小是 `-INT_MAX`，安全。`"+"`、`"-"`、`""` 這種沒讀到數字的輸入，result 一直是 0，自然回傳 0。

### 4.2 為什麼要 `hasStarted`

把「符號前面已經開始了就停」那個檢查拿掉（改成 `if (false)`），同一個 `main` 後面四筆變成（[logs/prob8-verify.log](logs/prob8-verify.log) 最後一段）：

| 輸入 | 應該是 | 拿掉後 | 錯在哪 |
|---|---|---|---|
| `"0-1"` | 0 | **-1** | 數字後面的 `-` 被當成符號，又接著讀 |
| `"+-12"` | 0 | **-12** | 第二個符號蓋掉第一個 |
| `"  +0 123"` | 0 | 0 | 這筆靠的是「開始後的空白走 `else` 停」，不受影響 |
| `"  -13+8"` | -13 | **138** | `+` 把 `isNegative` 改回 false，又接著讀 8 |

`main` 最後四筆正好是這四種情況，寫得很好。（小提醒：最後一筆 `"  -13+8"` 沒寫期望輸出，應該是 `-13`。）

### 4.3 overflow（[prob8.cpp:12](prob8.cpp#L12)）：跟 prob7 一模一樣，但用法不同

![result 一律當正數累加](figs/prob8-clamp.png)

```cpp
    bool overflow(int result, int digit) {
        // 這題 digit 是 0～9：result == 214748364 時，digit 8、9 都要擋
        // prob7 的 digit 是原數字第一位（最多 2），這半句不會成立；這題會
        if (result > INT_MAX / 10 || (result == INT_MAX / 10 && digit > 7)) {
            return true; // Overflow for positive numbers
        }
        // 這題 result 永遠 >= 0、digit 永遠 >= 0，這個 if 不會成立（留著無害）
        if (result < INT_MIN / 10 || (result == INT_MIN / 10 && digit < -8)) {
            return true; // Overflow for negative numbers
        }
        return false;
    }
```

**小結**：prob7 跟 prob8 剛好是一組對照：

| | prob7 | prob8 |
|---|---|---|
| digit 的範圍 | -9～9，但最後一位最多 ±2 | 0～9 |
| `digit > 7` 那半句 | 對 int 輸入永遠不成立 | **必要** |
| 負數那個 if | 必要（result 會是負的） | 永遠不成立（result >= 0） |

拿掉 `digit > 7` 那半句，`"2147483648"` 一般編譯會**默默輸出 `-2147483648`**（溢位繞回去，連正負號都錯），開 UBSan 則報 `signed integer overflow: 2147483640 + 8`（[logs/prob8-verify.log](logs/prob8-verify.log)）。上一題說「留著讓檢查函式本身就是對的」，這題就派上用場了。

**`"-2147483648"` 是怎麼對的**：result 是正數，裝不下 `2147483648`，所以最後一步 `214748364 × 10 + 8` 被判成溢位，回傳 `INT_MIN`。這個數其實沒有超出 int，只是「夾到下限」的值剛好就是它自己，答案碰巧正確。如果題目改成「溢位回傳 0」，這個寫法就會把 `"-2147483648"` 錯判成 0。想讓它不靠巧合，可以改成負數直接用負的累加（`result * 10 - digit`），這時就輪到負數那個 if 派上用場。

### 4.4 isdigit（[prob8.cpp:8](prob8.cpp#L8)）

```cpp
    // 自己寫的版本：只認 '0'～'9'
    // 標準的 std::isdigit(int) 收 char 時，負的 char（非 ASCII）是 UB，自己寫反而安全
    // 名字跟 <cctype> 的 isdigit 一樣，在 class 裡面會優先用這個成員函式
    bool isdigit (char c) {
        return c >= '0' && c <= '9';
    }
```

**小結**：一行就夠，不用 `<cctype>`。名字撞到標準函式庫雖然不會出錯，但讀的人可能以為是標準的那個；改成 `isDigit` 比較清楚。

## 5. 驗證

驗證環境：g++ 11 `-O2 -std=c++17 -fsanitize=undefined`，x86_64。完整輸出在 [logs/prob8-verify.log](logs/prob8-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| main | 開 UBSan 編譯執行 `prob8.cpp` | `42`、`-42`、`4193`、`0`、`-2147483648`、`0`、`0`、`0`、`-13`，UBSan 沒報錯 |
| 固定測資 | 空字串、全空白、單獨 `+`／`-`、`"+ 1"`、`"1 2"`、`"3.14159"`、`±2147483647`、`±2147483648`、`-2147483649`、前面很多 0 的大數、20 位數、`"\t42"` 等 37 筆 | 全部跟 `long long` 參考解一致 |
| 隨機對拍 | 100 萬組（seed 12345），長度 0～15，字元取自 `" +-0123456789a."`（數字佔一半多） | 失敗 0 組 |
| 拿掉 `digit > 7` | `"2147483648"`、`"2147483649"`，一般編譯 / 開 UBSan | 前者輸出 `-2147483648`、`-2147483647`；後者報 signed integer overflow |
| 拿掉 `hasStarted` 符號檢查 | 跑原本的 `main` | `"0-1"→-1`、`"+-12"→-12`、`"  -13+8"→138` |
| 耗時 | 100 萬次（一半是 200 個 `7`，一半是 `"   -1234567890xyz"`） | 約 30 ms（含 UBSan） |

## 6. 複雜度與延伸

- **時間 O(n)**：每個字元最多看一次；溢位後馬上回傳，不會讀完 200 位
- **空間 O(1)**
- **小改進**：
  - 參數改成 `const string& s`，省一次複製；`for (char c : s)` 也不用 `&`
  - ~~符號分支的 `return` 改成 `break`~~：已改（同時拿掉多餘的 `continue`），驗證結果不變
  - `main` 最後一筆補上 `// expected output: -13`
- **同類題**：7（整數反轉，同一個 `overflow`）、65（有效數字，同樣是逐字元判斷，規則更多，用狀態機比較好寫）

## 7. 重點整理

- 三個階段：跳空白 → 最多一個符號 → 讀數字；之後任何非數字都停
- 用 `hasStarted` 擋住「第二個符號」和「數字後的符號」：`"+-12"`、`"0-1"`、`"-13+8"` 都靠它
- result 一律當正數累加，最後才變號；`-result` 不會溢位
- 這題的 digit 是 0～9，**`digit > 7` 那半句是必要的**；拿掉後 `"2147483648"` 會變成負數
- `"-2147483648"` 走的是溢位路線，夾到下限剛好等於答案，屬於碰巧對
- 一句話：該停的時候要停，停晚一步就多讀一個字

## 參考

- LeetCode 8：https://leetcode.com/problems/string-to-integer-atoi/
