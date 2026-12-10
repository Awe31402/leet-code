# LeetCode 9. 回文數（整個反轉再比、溢位直接回 false）

判斷一個整數正著讀、倒著讀是不是一樣。最直覺的做法是轉成字串再比，但題目的進階要求是**不轉字串**。不轉字串，就是把數字倒過來（跟 [prob7](prob7.md) 一樣的拆位），再跟原數比。新的問題又來了：倒過來可能超出 int。這題的好處是，**會溢位的數一定不是回文**，所以溢位時直接回 false 就好，不用像 prob7 那樣想要回傳什麼。

- 題目：https://leetcode.com/problems/palindrome-number/
- 限制：`-2^31 <= x <= 2^31 - 1`；進階：不轉成字串
- 程式：[prob9.cpp](prob9.cpp)（g++ 11，`-std=c++17`）

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| 回文數 | 十進位數字正讀倒讀一樣：`121`、`1221`、`0` |
| 負數 | 一定不是回文：`-121` 倒過來是 `121-` |
| 尾巴是 0 的正數 | 一定不是回文：`10` 倒過來是 `01`，開頭不能是 0 |
| `reverse` | 把 x 的位數倒過來的值，拆位方法跟 prob7 一樣 |
| `overflow(result, digit)` | `result * 10 + digit` 會不會超過 `INT_MAX`；這題換了一種寫法（§4.2） |

## 2. 框架：倒過來，跟自己比

![整個反轉再比，以及為什麼溢位可以直接 false](figs/prob9-whole.png)

- **排除負數**：`x < 0` 直接 false
- **拆位反轉**：`digit = x % 10`、先查溢位、`reverse = reverse * 10 + digit`、`x /= 10`
- **比較**：`reverse == original`

溢位時直接回 false 的理由：如果 x 是回文，`reverse` 就等於 x 自己，而 x ≤ `INT_MAX`，所以不可能溢位。反過來說，**會溢位就一定不是回文**。

各種寫法比較：

| 寫法 | 時間 | 空間 | 溢位要不要處理 |
|---|---|---|---|
| 轉字串，頭尾往中間比 | O(d) | O(d) | 不用；但不符合進階要求 |
| **整個反轉再比（本解）** | O(d) | O(1) | **要**：倒過來可能超過 `INT_MAX` |
| 只反轉後半（§6） | O(d/2) | O(1) | **不用**：後半最多 5 位 |

d 是十進位位數，int 最多 10 位。

### 2.1 檔案地圖

    prob9.cpp                ---- 解答（overflow、isPalindrome）＋ main 跑 4 個例子
    logs/prob9-verify.log    ---- 驗證輸出（main、固定測資、隨機對拍、overflow 公式比對、拿掉檢查的行為、全部 int 掃一次）
    figs/prob9-*.svg / .png  ---- 筆記用圖；figs/prob9-figs.py 產生 svg 並用 inkscape 轉 png

## 3. 總流程

入口：`Solution().isPalindrome(121)`

    isPalindrome(x)->
        if x < 0: return false              ## 1、負數一定不是回文
        x = (x < 0) ? -x : x                ##    （這行不會有作用，見 4.1）
        original = x
        while x > 0:
            digit = x % 10                  ## 2、拿最後一位
            overflow(reverse, digit)->      ## 3、接上去前先查（重點關注）
                reverse > (INT_MAX - digit) / 10
            → 會爆就 return false           ##    會溢位的一定不是回文
            reverse = reverse * 10 + digit  ## 4、接到 reverse 尾巴
            x /= 10
        return reverse == original          ## 5、倒過來跟原數一樣就是回文

## 4. 詳細分析

### 4.1 isPalindrome（[prob9.cpp:11](prob9.cpp#L11)）

```cpp
    bool isPalindrome(int x) {
        if (x < 0) {
            return false; // Negative numbers are not palindromes
        }
        // 上面已經把負數擋掉了，走到這裡 x 一定 >= 0，這行什麼都不做
        // （而且如果真的執行 -x，x = INT_MIN 時 -x 本身就會溢位）
        x = (x < 0) ? -x : x; // Make x positive for processing

        int reverse = 0;
        int original = x; // Store the original number for comparison
        // x == 0 時迴圈不跑，reverse 0 == original 0 → true，對
        while (x > 0) {
            int digit = x % 10;
            // 會溢位的數一定不是回文（回文倒過來就是自己，不會超過 INT_MAX）
            if (overflow(reverse, digit)) {
                return false; // Overflow check
            }
            reverse = reverse * 10 + digit;
            x /= 10;
        }
        // 尾巴是 0 的（10、100）倒過來 0 跑到前面消失，reverse 比原數少位，自然不相等
        return reverse == original; // Check if the reversed number is equal to the original
    }
```

**小結**：先擋負數，剩下的跟 prob7 一樣拆位反轉，最後比一次。`0` 和「尾巴是 0 的正數」都不用特判，比較那一步就處理好了。第 15 行 `x = (x < 0) ? -x : x;` 是多餘的，可以刪掉。

### 4.2 overflow（[prob9.cpp:7](prob9.cpp#L7)）：跟 prob7／prob8 不一樣的寫法

```cpp
    bool overflow(int result, int digit) {
        // 想知道：result * 10 + digit > INT_MAX ？
        // 移項：result * 10 > INT_MAX - digit
        // 兩邊除 10（整數除法往下取整，兩邊都是非負數）：result > (INT_MAX - digit) / 10
        // INT_MAX - digit 不會溢位（digit 是 0～9），所以這行本身是安全的
        return result > (INT_MAX - digit) / 10; // Check for overflow before multiplying and adding
    }
```

**小結**：prob7／prob8 是「先比 `INT_MAX / 10`，剛好相等才看 digit 是否 > 7」，這題把 digit 搬到右邊，一行搞定。兩種寫法在 `result >= 0`、`digit` 是 0～9 時完全一樣：

| digit | `(INT_MAX - digit) / 10` | 意思 |
|---|---|---|
| 0～7 | 214748364 | result 最多可以到 214748364 |
| 8～9 | 214748363 | result 到 214748364 就會爆（等於 prob7 的 `digit > 7`） |

驗證時把兩種寫法跟 `long long` 真值逐一比對，共比了 19 億多組 `(result, digit)`，0 組不同（[logs/prob9-verify.log](logs/prob9-verify.log)）。

**限制**：這個寫法只管正數那一邊。這題已經擋掉負數、result 一路 ≥ 0，夠用；但搬到 prob7（result 會是負的）就不能直接拿來用。

### 4.3 拿掉 overflow 會怎樣

把檢查拿掉，第一筆改成 `1000000003`（倒過來是 `3000000001`，超過 `INT_MAX`）：

| 編譯方式 | 看到什麼 |
|---|---|
| 一般 `-O2` | 輸出 `0`（false），答案碰巧對 |
| `-fsanitize=undefined` | `runtime error: signed integer overflow: 300000000 * 10 cannot be represented in type 'int'` |

更進一步：把 0～`INT_MAX` 全部 21 億個數掃一次，倒過來會溢位的有 9 億多個；如果讓它溢位後「繞回去」，**沒有一個**剛好繞回原數（[logs/prob9-verify.log](logs/prob9-verify.log) 最後一段）。也就是說，在這台機器上拿掉檢查，答案也全對。

但這不代表可以拿掉：有號溢位是 UB，「會繞回去」只是 x86 上 g++ 剛好這樣做，編譯器有權做別的事。答案碰巧對 ≠ 程式是對的。

## 5. 驗證

驗證環境：g++ 11 `-O2 -std=c++17`，x86_64。完整輸出在 [logs/prob9-verify.log](logs/prob9-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| main | 開 UBSan 編譯執行 `prob9.cpp` | `1`、`0`、`0`、`0`，跟題目一致，UBSan 沒報錯 |
| 固定測資 | `0`、`1`、`9`、`10`、`11`、`100`、`101`、`1001`、`12321`、`-121`、`-101`、`-1`、`INT_MIN`、`INT_MAX`、`2147447412`（最大的 int 回文）、`1000000001`、`1999999991`、`2000000002` 等 25 筆，開 UBSan | 全部跟「轉字串比」的參考解一致 |
| 隨機對拍 | 100 萬組（seed 12345，1/4 縮到 5 位數以內，1/4 刻意造回文），開 UBSan | 本解失敗 0；反轉一半解失敗 0 |
| overflow 公式 | `(INT_MAX - digit) / 10` 跟 prob7 寫法、`long long` 真值比 | 19 億多組，0 組不同 |
| 拿掉 overflow | `1000000003`，一般編譯 / 開 UBSan | 前者 false（碰巧對）；後者報 signed integer overflow |
| **全部 int** | 0～`INT_MAX` 全部 2147483648 個，不開 sanitizer | 回文 121474 個；本解、反轉一半解都 0 失敗；約 47.5 s |

## 6. 複雜度與延伸

- **時間 O(d)**，d ≤ 10；**空間 O(1)**
- **只反轉後半**（不用 overflow 檢查）：

  ![只反轉後半](figs/prob9-half.png)

  ```cpp
  bool isPalindrome(int x) {
      // 負數、尾巴是 0 的正數（0 本身除外）一定不是回文
      // 尾巴是 0 一定要先擋：10 會走到 x = 0、rev = 1，然後 0 == 1 / 10 被誤判成 true
      if (x < 0 || (x % 10 == 0 && x != 0)) return false;
      int rev = 0;
      while (x > rev) {          // 拆到前半 <= 後半為止
          rev = rev * 10 + x % 10;
          x /= 10;
      }
      // 偶數位：前半 == 後半；奇數位：rev 多了中間那一位，除 10 丟掉
      return x == rev || x == rev / 10;
  }
  ```

  rev 最多只有一半的位數，永遠不會溢位；而且只跑一半。驗證裡跟本解一起跑過全部 int，0 失敗。
- **小改進**：
  - 刪掉第 15 行 `x = (x < 0) ? -x : x;`
  - `main` 印 bool 會印 `1`／`0`，期望值寫的是 `true`／`false`；在 `main` 開頭加 `cout << boolalpha;` 就會印成 `true`／`false`
- **同類題**：7（整數反轉，同一套拆位）、234（回文鏈結串列，也是「只反轉後半」的想法）、125（驗證回文字串，雙指標）

## 7. 重點整理

- 負數一定不是回文；尾巴是 0 的正數也不是（本解靠最後的比較自然處理掉）
- 整個反轉再比：拆位跟 prob7 一樣，最後 `reverse == original`
- **會溢位的一定不是回文**，所以溢位直接回 false
- `result > (INT_MAX - digit) / 10` 是一行版的溢位檢查，跟 prob7 的兩段寫法等價（只限非負數）
- 拿掉溢位檢查在這台機器上答案碰巧全對，但仍然是 UB
- 只反轉後半更好：不會溢位、只跑一半；記得先擋尾巴是 0 的數
- 一句話：照鏡子只要照一半，另一半本來就一樣

## 參考

- LeetCode 9：https://leetcode.com/problems/palindrome-number/
