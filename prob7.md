# LeetCode 7. 整數反轉（逐位拆、乘 10 前先查溢位）

把一個 32 位元有號整數的十進位數字倒過來，倒過來超出 int 範圍就回傳 0。拆位數本身很簡單：`% 10` 拿尾巴、`/ 10` 去掉尾巴、`result * 10 + digit` 接上去。難的是題目**不准用 64 位元**，所以不能「先算再看有沒有超過」：`int` 一旦溢位就是未定義行為（UB），算出來的東西已經不能信了。只能在乘 10 **之前**先問一句：這一步會不會爆？

- 題目：https://leetcode.com/problems/reverse-integer/
- 限制：`-2^31 <= x <= 2^31 - 1`；環境不能存 64 位元整數
- 程式：[prob7.cpp](prob7.cpp)（g++ 11，`-std=c++17`）

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| `digit = x % 10` | 拿出 x 的最後一位；C++11 起 `%` 的正負號跟被除數一樣，`-123 % 10 = -3` |
| `x /= 10` | 去掉最後一位；C++ 除法往 0 截斷，`-123 / 10 = -12` |
| `result * 10 + digit` | 把 digit 接到 result 尾巴 |
| `INT_MAX / 10` | `214748364`；result 比它大，乘 10 就一定爆 |
| `INT_MIN / 10` | `-214748364`（往 0 截斷，不是 `-214748365`） |
| 有號溢位 | `int` 算出範圍外的值是 UB：編譯器可以假設它不會發生，結果不保證是「繞回去」 |

## 2. 框架：從尾巴拆、往尾巴接

![reverse(-123) 每一步](figs/prob7-steps.png)

- **拆**：`digit = x % 10`、`x /= 10`，一直拆到 `x == 0`
- **查**：接上去之前，用 `overflow(result, digit)` 確認 `result * 10 + digit` 不會超出 int
- **接**：`result = result * 10 + digit`

負數不用特判：因為 `%` 跟著被除數的號，負數拆出來的 digit 全是負的，接起來 result 自然是負的。`x = 0` 也不用特判：迴圈一次都不跑，直接回傳 0。

各種寫法比較：

| 寫法 | 合不合題目規定 | 說明 |
|---|---|---|
| 轉字串 → 反轉 → `stoi` | 不太合 | `stoi` 超出範圍會丟例外，要 try/catch；也多了字串配置 |
| 用 `long long` 先算，再跟 `INT_MAX` 比 | **不合**（題目說不能用 64 位元） | 最好寫，對拍時拿來當參考解 |
| **乘 10 前先查（本解）** | **合** | 全程只用 `int`，永遠不會真的溢位 |

### 2.1 檔案地圖

    prob7.cpp                ---- 解答（Solution::overflow、Solution::reverse）＋ main 跑 5 個例子
    logs/prob7-verify.log    ---- 驗證輸出（main、固定測資、隨機對拍、黃格輸入、耗時、拿掉檢查的行為）
    figs/prob7-*.svg / .png  ---- 筆記用圖；figs/prob7-figs.py 產生 svg 並用 inkscape 轉 png

## 3. 總流程

入口：`Solution().reverse(-123)`

    reverse(x)->
        result = 0
        while x != 0:
            digit = x % 10                 ## 1、拿最後一位（負數拿到負的 digit）
            x /= 10                        ## 2、去掉最後一位
            overflow(result, digit)->      ## 3、接上去之前先查（重點關注）
                result >  INT_MAX/10       ##   3.1、正數：乘 10 就爆
                result == INT_MAX/10 且 digit > 7
                result <  INT_MIN/10       ##   3.2、負數：乘 10 就爆
                result == INT_MIN/10 且 digit < -8
            → 會爆就 return 0
            result = result * 10 + digit   ## 4、確定安全才接上去
        return result

## 4. 詳細分析

### 4.1 reverse（[prob7.cpp:18](prob7.cpp#L18)）

```cpp
    int reverse(int x) {
        int result = 0;
        // x 變 0 就代表位數拆完了；x 一開始是 0 時直接回傳 0
        while (x != 0) {
            // 拿最後一位。x 是負的時候 digit 也是負的（-123 % 10 == -3）
            int digit = x % 10;
            // 去掉最後一位，往 0 截斷（-123 / 10 == -12）
            x /= 10;
            // 一定要在「乘 10 之前」查：算完再查已經是 UB，查不準
            if (overflow(result, digit)) {
                return 0; // Overflow detected
            }
            // 走到這裡保證 result * 10 + digit 在 int 範圍內
            result = result * 10 + digit;
        }
        return result;
    }
```

**小結**：每一圈拆一位、接一位，最多 10 圈。尾巴的 0 會自己消失：`120` 第一圈 `0 * 10 + 0 = 0`，result 還是 0，所以 `120 → 21`。正負號完全交給 C++ 的 `%` 和 `/` 處理，不用先取絕對值。這點很重要：如果先寫 `x = abs(x)`，`x = INT_MIN` 時 `abs` 本身就溢位了。

### 4.2 overflow（[prob7.cpp:8](prob7.cpp#L8)）

![乘 10 之前，result 落在哪裡會溢位](figs/prob7-bound.png)

```cpp
    bool overflow(int result, int digit) {
        // 正數：INT_MAX = 2147483647 = 214748364 * 10 + 7
        //   result >  214748364 → 乘 10 至少 2147483650，已經爆了
        //   result == 214748364 → 乘 10 是 2147483640，再加 digit，digit > 7 才爆
        if (result > INT_MAX / 10 || (result == INT_MAX / 10 && digit > 7)) {
            return true; // Overflow for positive numbers
        }
        // 負數：INT_MIN = -2147483648 = -214748364 * 10 - 8
        //   INT_MIN / 10 在 C++ 是往 0 截斷 → -214748364
        //   result == -214748364 時，digit < -8 才爆
        if (result < INT_MIN / 10 || (result == INT_MIN / 10 && digit < -8)) {
            return true; // Overflow for negative numbers
        }
        return false;
    }
```

**小結**：把「`result * 10 + digit > INT_MAX`」改寫成「`result > (INT_MAX - digit) / 10`」的整數版本：先比較乘 10 之前的 result，只有剛好等於 `INT_MAX / 10` 的時候才需要看 digit。所有比較都在 `int` 範圍內完成，不會有任何一步溢位。正數和負數分開寫，因為兩邊的上限不對稱（`7` 和 `8`）。

### 4.3 `digit > 7` 這半句其實永遠不會成立

`result` 要等於 `214748364`（9 位數），一定是拆了 9 位、還剩最後 1 位要接，而這最後一位就是**原數字的第一位**。int 最大是 `2147483647`，10 位數的 int 第一位只能是 `1` 或 `2`，不可能 `> 7`。

實際能走到黃格的輸入只有一組：x 的後 9 位倒過來要等於 `214748364`，也就是 x = `d463847412`，而 d 只能是 1（`2463847412` 已經超過 int）。驗證裡把 d = 1～9、正負都列出來，只有 `±1463847412` 是 int，它們的 digit 是 `±1`，結果是 `±2147483641`，沒溢位（[logs/prob7-verify.log](logs/prob7-verify.log)「走到 result == ±INT_MAX/10 的 int」那段）。

那為什麼還要寫？因為 `overflow` 是一個通用的「`result * 10 + digit` 會不會爆」檢查，不依賴「輸入是 int」這個前提。換到 LeetCode 8（字串轉整數 atoi），digit 來自字串、可以是 0～9 任何一個，這半句就是必要的。留著它，函式本身就是對的；拿掉它，正確性就得靠一段要想一下才看得懂的推論。

### 4.4 為什麼不能「算完再檢查」

把 `overflow` 拿掉，拿題目的溢位例子 `1534236469` 跑（[logs/prob7-verify.log](logs/prob7-verify.log) 最後兩段）：

| 編譯方式 | 看到什麼 |
|---|---|
| 一般 `-O2` | 輸出 `1056389759`，exit 0：**沒 crash、答案錯** |
| `-fsanitize=undefined` | `runtime error: signed integer overflow: 964632435 * 10 cannot be represented in type 'int'` |

第一種最危險：看起來像一個正常的數字。而且「繞回去變成奇怪的數，我再判斷一下」這條路也走不通，因為有號溢位是 UB，編譯器可以假設它不會發生，把你事後的判斷整段優化掉。

> 檢查習慣：每次寫 `a * 10 + b` 這種會長大的運算，先問「上一步的值最大可能多少？」。測的時候開 `-fsanitize=undefined`，UB 會當場被抓出來。

## 5. 驗證

驗證環境：g++ 11 `-O2 -std=c++17 -fsanitize=undefined`，x86_64。完整輸出在 [logs/prob7-verify.log](logs/prob7-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| main | 開 UBSan 編譯執行 `prob7.cpp` | `321`、`-321`、`21`、`0`、`0`，跟題目一致，UBSan 沒報錯 |
| 固定測資 | `0`、`±1`、`±10`、`100`、`INT_MAX`、`INT_MIN`、`INT_MAX-1`、`INT_MIN+1`、`±1463847412`（剛好不溢位）、`±1463847413`（剛好溢位）、`1000000003`、`1000000002` 等 26 筆 | 全部跟 `long long` 參考解一致 |
| 隨機對拍 | 100 萬組（seed 12345，其中 1/3 縮到 5 位數以內），跟「轉字串反轉、用 `long long` 判斷」的參考解比較 | 失敗 0 組；其中 280092 組是溢位的情況 |
| 黃格輸入 | 列出所有 `±d463847412`（d = 1～9） | 只有 `±1463847412` 是 int，digit = ±1，不溢位 |
| 拿掉 `overflow` | 一般編譯 / 開 UBSan | 前者默默輸出 `1056389759`；後者報 signed integer overflow |
| 耗時 | 100 萬次隨機 `reverse` | 約 24 ms（含 UBSan） |

## 6. 複雜度與延伸

- **時間 O(log |x|)**：十進位位數，int 最多 10 位，所以實際上是常數
- **空間 O(1)**
- **另一種寫法**：把兩個 if 合成「`result > INT_MAX/10 || result < INT_MIN/10` 就回傳 0」。依照 §4.3 的推論，對 int 輸入這樣就夠了；但它依賴「輸入是 int」，搬到別的題目要重新想
- **`main` 的小提醒**：`main` 一開始印出 `INT_MAX`、`INT_MIN` 是很好的習慣，邊界數字自己看過一次才記得住
- **同類題**：8（字串轉整數 atoi，一樣的溢位檢查，而且 `digit > 7` 那半句變成必要）、9（回文數，反轉一半就好，避開溢位）

## 7. 重點整理

- 拆位：`% 10` 拿尾巴、`/ 10` 去尾巴、`* 10 + digit` 接尾巴
- C++ 的 `%` 跟著被除數的號，負數不用特判，也**不要**先取 `abs`（`abs(INT_MIN)` 會溢位）
- **溢位要在乘 10 之前查**：比 `INT_MAX / 10`，剛好相等才看 digit；算完再查是 UB
- 正負兩邊上限不對稱：正數最後一位 7，負數最後一位 8
- 對 int 輸入，`digit > 7` 那半句永遠不會成立，但留著讓檢查函式本身就是對的
- 一句話：先看路再踩油門，撞了再看就來不及了

## 參考

- LeetCode 7：https://leetcode.com/problems/reverse-integer/
