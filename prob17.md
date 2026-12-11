# LeetCode 17. 電話號碼的字母組合（逐層展開；複製 vs move＋reserve）

手機按鍵上每個數字對應 3～4 個字母，給一串數字（例如 `"23"`），列出所有可能拼出的字串。難點是**數字有幾個，迴圈就要套幾層**，但長度是輸入決定的，沒辦法事先寫死幾個 `for`。解法是不要一次決定整個字串，**一次只處理一個數字**：手上先有「前面幾個數字能拼出的所有字串」，讀到下一個數字，就把每個舊字串後面各接一個新字母。一層一層長，迴圈的層數就從「寫死」變成「跑 `digits.size()` 次」。

同一個演算法寫了兩版：`letterCombinationsOrigin` 每層換層時把整個陣列複製一份；`letterCombinations` 改成 `move`＋`reserve`。兩版輸出一模一樣（連順序都一樣），差別只在記憶體怎麼用。大輸入時新版只要原本 28% 的時間。

- 題目：https://leetcode.com/problems/letter-combinations-of-a-phone-number/
- 限制：`digits[i]` 只會是 `'2'`～`'9'`，長度最多 4（結果最多 4⁴ = 256 個），回傳順序不限
- 程式：[prob17.cpp](prob17.cpp)（g++ 12，`-std=c++17`）

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| `table` | 數字 → 字母的對照表，從 `'1'` 開始排（`table[0]` 是 `'1'` 的空字串） |
| `ret` | 「目前為止讀過的數字」能拼出的所有字串；初始是 `{""}` |
| `tmp` | 這一層新長出來的字串，算完整個換掉 `ret` |
| `addup_combination` | 這一層要接上去的字母，例如 `'3'` → `"def"` |
| 層 | 讀一個數字＝一層；n 個數字就展開 n 層 |
| `reserve(n)` | 先跟 vector 說「我要放 n 個」，一次配好空間，之後 `push_back` 不用搬家 |
| `move(x)` | 把 x 的內容「交出去」而不是複製；交完 x 變成空的 |

關鍵性質：結果個數＝每個數字字母數相乘（`"23"` → 3 × 3 = 9）。每一層都是「舊的每一個 × 新的每一個字母」，所以這其實是在算**笛卡兒積**。

## 2. 框架：從 `{""}` 開始，一層乘一次

![digits = "23" 逐層展開](figs/prob17-layers.png)

- **起點**：`ret = {""}`。放一個空字串，不是空陣列，第一層才有東西可以接（空陣列乘任何東西都還是空的）
- **每一層**：查表拿到這個數字的字母，兩層迴圈把「舊字串 × 新字母」全部組出來放進 `tmp`
- **換層**：`tmp` 變成新的 `ret`，下一個數字接著從這批字串往下長。**兩個版本只差這一步怎麼做**（還有 `tmp` 要不要先 `reserve`）
- **結束**：讀完所有數字，`ret` 就是答案

各種解法比較：

| 解法 | 怎麼做 | 備註 |
|---|---|---|
| 寫死 n 層 `for` | `"23"` 就寫兩層 | 長度不固定，不能用 |
| **逐層展開（本解）** | 一層處理一個數字，用 `ret`／`tmp` 兩個陣列輪替 | 像 BFS 一層一層往下；本檔寫了複製版和 move＋reserve 版 |
| 回溯（DFS） | 遞迴，每層選一個字母、走到底就收一個答案、退回來換下一個字母 | 只保留一條路徑，額外空間 O(n)；本筆記拿來當對照組 |
| 佇列（queue） | 從前面拿出一個字串，後面接上每個字母再放回去 | 跟本解一樣，只是一個容器兩頭用 |

### 2.1 檔案地圖

    prob17.cpp               ---- letterCombinationsOrigin（複製版）、letterCombinations（move＋reserve 版）＋ main 跑 "23"
    logs/prob17-verify.log   ---- 驗證輸出（逐步追蹤、固定測資、窮舉對拍、空字串、順序、搬家次數、兩版耗時、拆開比較）
    figs/prob17-*.svg / .png ---- 筆記用圖；figs/prob17-figs.py 產生 svg 並轉 png

## 3. 總流程

入口：`Solution().letterCombinations("23")`

    letterCombinations(digits)->
        ret = {""}                                   ## 1、起點：一個空字串（重點關注：不是空陣列）
        for i in 0..n-1:                             ## 2、一個數字一層
            addup = table[digits[i] - '1']           ## 2.1、查表（重點關注：索引是減 '1'）
            tmp.reserve(ret.size() × addup.size())   ## 2.2、新版才有：一次配好（Origin 沒有這行）
            for j in addup:                          ## 2.3、外層：新字母
                for k in ret:                        ## 2.4、內層：舊字串
                    tmp.push_back(ret[k] + addup[j])
            ret = move(tmp)                          ## 2.5、換層（重點關注：Origin 是 ret = tmp，複製）
        return ret                                   ## 3、讀完就是答案

## 4. 詳細分析

### 4.1 table 與 `digits[i] - '1'`（[prob17.cpp:9](prob17.cpp#L9)）

```cpp
    // 索引 0 對應 '1'（沒有字母），索引 1 對應 '2'，……索引 8 對應 '9'
    vector<string> table = {"", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};
```

![table 的索引怎麼算](figs/prob17-index.png)

**小結**：字元 `'2'` 的 ASCII 是 50、`'1'` 是 49，相減得 1，剛好是 `"abc"` 的位置。表從 `'1'` 開始排，所以要減 `'1'`。如果寫成習慣的 `digits[i] - '0'`，就會整個錯一格（`'2'` 查到 `"def"`），而且 `'9'` 會查到 `table[9]` 越界。另一個比較不容易算錯的寫法，是在表前面放兩個空字串，讓「數字＝索引」，用 `- '0'` 查。

### 4.2 letterCombinationsOrigin：複製版（[prob17.cpp:11](prob17.cpp#L11)）

```cpp
    vector<string> letterCombinationsOrigin(string digits) {
        // 起點放一個空字串：第一層會變成 "" + 'a'、"" + 'b'、"" + 'c'
        vector<string> ret = {""};

        // 一個數字一層
        for (int i = 0; i < digits.size(); i++) {
            vector<string> tmp;

            // 這一層要接上去的字母，例如 '3' → "def"
            string addup_combination = table[digits[i] - '1'];

            // 外層 j：新字母；內層 k：舊字串
            // 每個舊字串後面各接一個新字母 → 這一層共 ret.size() × 字母數 個
            for (int j = 0; j < addup_combination.size(); j++) {
                for (int k = 0; k < ret.size(); k++)
                    tmp.push_back(ret[k] + addup_combination[j]);
            }
            // 換層：複製一份給 ret；tmp 下一輪迴圈就被丟掉
            ret = tmp;
        }

        return ret;
    }
```

**小結**：外層跑 n 次（數字個數），每次把 `ret` 放大 3 或 4 倍。整個函式沒有遞迴，「n 層巢狀迴圈」被攤平成「跑 n 次的一個迴圈 ＋ 一個會長大的陣列」。演算法本身沒問題，但有兩個地方多做了工：`tmp` 一邊長一邊搬家，換層時又整份複製（見 §4.4）。

`"23"` 的逐步追蹤（[logs/prob17-verify.log](logs/prob17-verify.log)）：

| i | digit | 索引 | 字母 | ret（之後） | 個數 |
|---|---|---|---|---|---|
| — | — | — | — | `[""]` | 1 |
| 0 | `'2'` | 1 | `"abc"` | `[a, b, c]` | 3 |
| 1 | `'3'` | 2 | `"def"` | `[ad, bd, cd, ae, be, ce, af, bf, cf]` | 9 |

**順序**：因為外層是新字母 j、內層是舊字串 k，同一個尾巴的字串會排在一起（`ad, bd, cd` 都以 d 結尾），不是字典序。題目說任意順序都可以，所以沒問題。兩層迴圈對調（外層 k、內層 j）就會變成字典序 `ad, ae, af, bd, …`，跟回溯解的輸出一樣。

**`{""}` 的作用**：`ret` 如果初始化成空陣列 `{}`，內層 `k` 一次都不會跑，`tmp` 永遠是空的，最後回傳空陣列。乘法要從 1 開始乘，不能從 0 開始，`{""}` 就是這裡的「1」。

**空字串輸入**：`digits = ""` 時迴圈一次都不跑，直接回傳 `{""}`（一個空字串）。現在的題目保證長度至少 1，不會遇到；但如果你看到的題目版本允許空字串（期望輸出是 `[]`），這裡就會判錯，要在開頭加 `if (digits.empty()) return {};`。兩個版本都一樣。

### 4.3 letterCombinations：move＋reserve 版（[prob17.cpp:29](prob17.cpp#L29)）

```cpp
    vector<string> letterCombinations(string digits) {
        vector<string> ret = {""};

        for (int i = 0; i < digits.size(); i++) {
            vector<string> tmp;

            string addup_combination = table[digits[i] - '1'];
            // 改 1：這一層會有幾個，事先就算得出來 → 一次配好，push_back 時不會搬家
            tmp.reserve(ret.size() * addup_combination.size());

            for (int j = 0; j < addup_combination.size(); j++) {
                for (int k = 0; k < ret.size(); k++)
                    tmp.push_back(ret[k] + addup_combination[j]);
            }
            // 改 2：把 tmp 那塊記憶體直接交給 ret，不複製；tmp 變成空的
            //       （tmp 下一行就離開作用域，之後不會再讀它，所以安全）
            ret = move(tmp);
        }

        return ret;
    }
```

**小結**：跟 Origin 只差兩行，迴圈本體一字不改，所以輸出（含順序）完全相同：4680 組窮舉逐一比過，0 組不同。`move` 在 `<utility>`，本檔沒有直接 include，是 `<vector>`／`<string>` 間接帶進來的；要保險可以自己加 `#include <utility>`。

### 4.4 兩種寫法比較

![複製 vs move、搬家 vs reserve](figs/prob17-move.png)

| | `letterCombinationsOrigin` | `letterCombinations` |
|---|---|---|
| `tmp` 怎麼長大 | 不夠就配 2 倍、舊的全部搬過去 | `reserve` 一次配好 |
| 每層配置次數 | 約 log₂(個數) + 1 次（65536 個那層：17 次） | 1 次 |
| 換層 | `ret = tmp`：另配一塊，逐個複製字串，O(個數) | `ret = move(tmp)`：交出指標，O(1) |
| 換層實測（65536 個） | 1.46 ms | 0.00006 ms |
| 輸出 | 相同（含順序） | 相同（含順序） |
| 題目上限 `"9999"`（256 個） | 0.0155 ms | 0.0089 ms |
| `"79797979"`（65536 個） | 8.39 ms | 2.39 ms |

**1. reserve：為什麼會搬家**。`vector` 的元素必須連續放在一塊記憶體裡。容量用完時，它只能配一塊更大的（GCC 是 2 倍），把舊元素全部搬過去，再釋放舊的。`tmp` 從 0 長到 65536 個，容量會經過 1、2、4、…、65536，共配置 17 次。但這一層會有幾個在進迴圈前就知道（`ret.size() × 字母數`），先 `reserve` 就只配 1 次。`"79797979"` 8 層加起來：不 reserve 配置 80 次，reserve 8 次。

**2. move：為什麼不用複製**。`vector` 物件本身只有三個欄位：指向資料的指標、大小、容量，資料放在另一塊記憶體。`ret = tmp` 要讓 `ret` 有一份**自己的**資料，只能另配一塊、逐個複製。可是 `tmp` 馬上就要被丟掉了，這份複製完全是白做。`ret = move(tmp)` 是說「`tmp` 我不要了，內容直接給你」：`ret` 先釋放自己的舊資料，接著拿走 `tmp` 的指標，`tmp` 清成空的。只動三個欄位，跟裡面有幾個字串無關。

> 這題的字串很短（最長 8 個字元），GCC 的 `std::string` 長度 ≤ 15 時直接存在物件裡（SSO，短字串最佳化），複製一個字串不用另外配記憶體，只是搬 32 bytes。所以 Origin 的複製「只」花 1.46 ms。字串長一點的話，每個字串複製都要配一次記憶體，差距會更大。

**3. 拆開看**：四種組合輪流跑 5 輪取中位數（[logs/prob17-verify.log](logs/prob17-verify.log)）：

| 寫法 | `"9999"`（256 個） | `"79797979"`（65536 個） |
|---|---|---|
| 複製、不 reserve（Origin） | 0.0155 ms（100%） | 8.39 ms（100%） |
| 複製＋reserve | 0.0122 ms（79%） | 6.89 ms（82%） |
| move、不 reserve | 0.0120 ms（77%） | 6.08 ms（72%） |
| **move＋reserve（新版）** | **0.0089 ms（57%）** | **2.39 ms（28%）** |

兩招單獨用各省 20～30%，合起來在大輸入時省得比兩者相加還多（剩 28%）。這是實測結果；原因應該跟配置器怎麼重用剛釋放的記憶體、快取有關，這裡沒有再深究。計時本身也會浮動：同一台機器上，Origin／新版的比值測過 1.7 倍，也測過 3.3 倍。所以上面這張表是四種寫法輪流跑、取中位數，比較可信。

**什麼時候值得改**：題目上限只有 256 個結果，Origin 也只要 0.016 ms，對 LeetCode 來說沒差。但這兩招幾乎不花成本，是 C++ 該養成的習慣：

- **知道最後有幾個，就先 `reserve`**
- **暫存的容器要整個交出去，就用 `move`**（交完不要再讀它）

## 5. 驗證

驗證環境：g++ 12 `-O2 -std=c++17`，aarch64。完整輸出在 [logs/prob17-verify.log](logs/prob17-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| main | `-Wall -Wextra -fsanitize=address,undefined` 編譯執行 `prob17.cpp` | 六個 `-Wsign-compare` 警告（兩個函式各三個：第 14、19、20、32、38、39 行，`int` 跟 `size()` 比）；輸出 `ad,bd,cd,ae,be,ce,af,bf,cf,` 跟註解一致 |
| 逐步追蹤 | `"23"` 每一層印出 `ret` | 見 §4.2 |
| 固定測資 | `"2"`、`"7"`、`"9"`（4 個字母）、`"79"`、`"234"`、`"2222"`、`"9999"`、`"23456789"`（超過題目上限，11664 個） | 個數都等於字母數相乘、沒有重複，排序後跟回溯解一樣；兩版輸出相同 |
| 窮舉對拍 | 長度 1～4、每位 2～9 的所有輸入，共 8 + 64 + 512 + 4096 = 4680 組 | 跟回溯解（排序後）不一致 0 組；Origin 和新版逐元素比（含順序）不同 0 組。另外在 sanitizer 下整個跑過一次，無錯誤 |
| 空字串 | `letterCombinations("")` | 回傳 `[""]`（一個元素），見 §4.2 |
| 搬家次數 | `"79797979"` 每層記錄 `tmp.capacity()` 變了幾次 | 不 reserve：每層 3、5、7、…、17 次，合計 80；reserve：每層 1 次，合計 8 |
| 換層那一行 | 65536 個字串，`ret = tmp` vs `ret = move(tmp)`，100 次平均 | 1.463 ms vs 0.000055 ms |
| 拆開比較 | 四種組合（複製／move × 有無 reserve）輪流跑 5 輪取中位數 | 見 §4.4 第 3 點 |

## 6. 複雜度與延伸

- **時間 O(n · 4ⁿ)**：最後有最多 4ⁿ 個字串，每個長 n；每層至少乘 3，前面各層的量加起來不超過最後一層的 1/3 + 1/9 + … < 1/2，所以由最後一層決定。兩個版本的複雜度一樣，move＋reserve 省的是常數
- **空間 O(n · 4ⁿ)**：輸出本身就這麼大；換層時 Origin 會同時有 `tmp`、新 `ret`、舊 `ret` 三份（新版只有 `tmp` 和舊 `ret` 兩份）
- **還可以再改的地方**：
  - `string addup_combination = table[...]` → `const string&`：不用把 `"def"` 複製一份（很短，影響小）
  - 迴圈變數改 `size_t`，或用 range-for，消掉六個 `-Wsign-compare` 警告
  - 更進一步可以完全不要 `tmp`：先算出總個數，一次配好最後的陣列，直接把每個位置的字串算出來（第 m 個字串＝把 m 當成「每位進位數不同」的數字逐位拆開）
- **回溯寫法**（對照組，也是這類題目最常見的寫法）：

```cpp
void dfs(const string& d, int i, string& cur, vector<string>& out) {
    if (i == d.size()) { out.push_back(cur); return; }     // 走到底：收一個答案
    for (char c : table[d[i] - '1']) {
        cur.push_back(c);          // 選
        dfs(d, i + 1, cur, out);   // 往下一個數字
        cur.pop_back();            // 退回來，換下一個字母
    }
}
```

- **同類題**：22（括號生成，回溯）、39／46／78（組合總和、全排列、子集，回溯）、784（字母大小寫全排列，也可以逐層展開）

## 7. 重點整理

- 層數不固定的巢狀迴圈 → 一次處理一層，用 `ret`／`tmp` 存「到目前為止的所有答案」
- 起點是 `{""}` 不是 `{}`：乘法要從 1 開始乘
- 表從 `'1'` 開始排就要減 `'1'`；減錯一格是這題最容易犯的錯
- 結果個數＝各數字字母數相乘，最多 4⁴ = 256 個；時間 O(n · 4ⁿ)，再快也快不過輸出本身
- 兩版只差兩行、輸出完全一樣：`reserve` 讓 `tmp` 不用一路搬家，`move` 讓換層從 O(個數) 變 O(1)；大輸入時合起來剩 28% 的時間
- 一句話：不知道要套幾層迴圈，就讓答案自己一層一層長；暫存的東西用完就交出去，不要複製一份再丟掉

## 參考

- LeetCode 17：https://leetcode.com/problems/letter-combinations-of-a-phone-number/
- `std::vector::reserve`：https://en.cppreference.com/w/cpp/container/vector/reserve
- `std::move`：https://en.cppreference.com/w/cpp/utility/move
