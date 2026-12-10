# LeetCode 1. 兩數之和（一趟雜湊表）

給一個整數陣列 `nums` 和 `target`，找出兩個**不同位置**的數加起來等於 `target`，回傳它們的 index。暴力法是兩層迴圈試所有配對，O(n²)，n = 10⁴ 時大約 5×10⁷ 對。雜湊表的想法是換個問法：**走到 `nums[i]` 時，不是去找「誰跟我配」，而是問「我需要的那個數 `target - nums[i]`，前面出現過嗎？」**。查表是 O(1)，所以一趟就做完。

- 題目：https://leetcode.com/problems/two-sum/
- 限制：`2 <= nums.length <= 10^4`，`-10^9 <= nums[i], target <= 10^9`，保證恰好一組解
- 程式：[prob1.cpp](prob1.cpp)（g++ 12，`-std=c++17`）

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| complement | `target - nums[i]`，跟 `nums[i]` 配成 `target` 需要的那個數 |
| `numMap` | 值 → index。只存 **i 左邊**已經走過的數 |
| 先查再存 | 每一輪先查 complement，沒找到才把 `nums[i]` 存進去 |
| 一趟（one-pass） | 只掃一次陣列，邊走邊建表；相對於「先整個建表，再掃一次查」的兩趟 |

關鍵性質：一組答案 `(j, i)`、`j < i`，走到 `i` 的時候 `nums[j]` 一定已經在表裡，所以一定找得到，不會漏。

## 2. 框架：邊走邊建表

![一趟掃描，先查再存](figs/prob1-onepass.png)

- **查**：`complement = target - nums[i]`，在 `numMap` 找
- **找到**：回傳 `{numMap[complement], i}`，前面那個 index 一定比較小
- **沒找到**：把 `nums[i] → i` 存進去，給後面的數查

各種解法比較：

| 解法 | 時間 | 額外空間 | 備註 |
|---|---|---|---|
| 暴力兩層迴圈 | O(n²) | O(1) | n = 10⁴ 還勉強能過 |
| 排序 + 雙指標 | O(n log n) | O(n) | 排序會打亂 index，要另外存原本的位置 |
| 兩趟雜湊表 | O(n) | O(n) | 第二趟要額外檢查 `map[c] != i`，不然會跟自己配對 |
| **一趟雜湊表（本解）** | **O(n)** | **O(n)** | 「先查再存」自然排除自己配自己 |

### 2.1 檔案地圖

    prob1.cpp                ---- 解答（Solution::twoSum）＋ main 跑兩個範例
    logs/prob1-verify.log    ---- 驗證輸出（main 執行結果、固定測資、追蹤、隨機測試、耗時）
    figs/prob1-*.svg / .png  ---- 筆記用圖；figs/prob1-figs.py 產生 svg 並轉 png

## 3. 總流程

入口：`Solution().twoSum({3, 2, 4}, 6)`

    twoSum(nums, target)->
        for i in 0..n-1:
            complement = target - nums[i]        ## 1、我需要的那個數
            if complement 在 numMap:              ## 2、前面出現過（重點關注：先查再存的順序）
                return {numMap[complement], i}
            numMap[nums[i]] = i                  ## 3、把自己存進去，給後面查
        return {}                                ## 4、題目保證有解，實際走不到

## 4. 詳細分析

### 4.1 twoSum（[prob1.cpp:9](prob1.cpp#L9)）

```cpp
    vector<int> twoSum(vector<int>& nums, int target) {
        // 值 → index；裡面只會有 i 左邊的數
        unordered_map<int, int> numMap;
        // nums.size() 是 size_t，跟 int 比會有 -Wsign-compare 警告；n ≤ 10^4 不會出事
        for (int i = 0; i < nums.size(); ++i) {
            // 範圍：target、nums[i] 都在 ±10^9，相減最多 ±2×10^9，
            // 還在 int 範圍內（INT_MAX ≈ 2.147×10^9），不會溢位
            int complement = target - nums[i];

            // 一定要先查再存：這時 numMap 還沒有 nums[i]，
            // 所以 nums[i] 不會跟自己配對（例如 [3,2,4]、target=6 的 3）
            // 把判斷抽成有名字的 bool，if 讀起來就是一句話
            bool complementExists = numMap.find(complement) != numMap.end();

            if (complementExists) {
                // find 找到後又用 [] 查一次，查了兩次表（見 §6）
                return {numMap[complement], i};
            }
            // 有重複值時（例如 [3,3]）後面的會蓋掉前面的 index；
            // 但只要找到解就 return，蓋掉不影響答案
            numMap[nums[i]] = i;
        }
        // 題目保證恰好一組解，走不到這裡；回傳空 vector 只是讓函式每條路徑都有回傳值
        return {};
    }
```

**小結**：一趟掃描，每個數做一次查詢、最多一次插入。正確性靠兩件事：答案 `(j, i)` 中的 `nums[j]` 在走到 `i` 時一定已經存好；「先查再存」讓 `nums[i]` 查的時候表裡還沒有自己。

### 4.2 為什麼一定要「先查再存」

如果先把整個陣列存進表、再掃一次查，`[3, 2, 4]`、`target = 6` 在 i=0 會查到 complement = 3，而表裡的 3 就是自己（index 0），回傳 `[0, 0]`（[logs/prob1-verify.log](logs/prob1-verify.log) 的「對照」段）。兩趟寫法要另外加 `numMap[c] != i`。一趟寫法把「存」放在「查」後面，自動避開這個問題。

再看 `[3, 3]`、`target = 6`：i=0 時表是空的，沒找到，存 `3 → 0`；i=1 時查到 `3 → 0`，回傳 `[0, 1]`。重複值剛好也被這個順序處理掉。

### 4.3 可讀性修改與 main 的重複宣告（[prob1.cpp:14](prob1.cpp#L14)、[prob1.cpp:44](prob1.cpp#L44)）

第二版做了兩個修改，演算法沒有變。

**1. 把查表條件抽成具名 bool**

```cpp
            // 第一版：條件直接寫在 if 裡，要自己解讀 find != end 是什麼意思
            if (numMap.find(complement) != numMap.end()) {

            // 第二版：先給條件一個名字，if 讀起來就是「如果 complement 存在」
            bool complementExists = numMap.find(complement) != numMap.end();
            if (complementExists) {
```

`find(x) != end()` 是 C++ 的慣用寫法，但要多想一步才知道它在問「x 在不在表裡」。抽成 `complementExists` 之後，名字直接說出意圖。編譯器會把這個 bool 最佳化掉，不影響效能。（第一次抽出來時拼成了 `complememtExists`，已改正。）

另一種寫法是 `numMap.count(complement)`（回傳 0 或 1），或 C++20 的 `numMap.contains(complement)`，本身就讀得懂，不用另外取名字。

**2. 修掉 main 的重複宣告**

第一版第二個範例照抄第一段，連型別一起複製了，編譯不過：

```
prob1.cpp:42:17: error: redeclaration of 'std::vector<int> result'
```

第二版改成 `result = solution.twoSum(nums, target);`（去掉 `vector<int>`），現在可以編譯，兩個範例輸出 `0 1`、`1 2`。

## 5. 驗證

驗證環境：g++ 12 `-O2 -std=c++17`，aarch64。完整輸出在 [logs/prob1-verify.log](logs/prob1-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| main | 直接編譯執行 `prob1.cpp` | 輸出 `0 1`、`1 2`，跟題目範例一致 |
| 固定測資 | 題目範例，加上重複值 `[3,3]`、`[3,2,3]`、全負數、含 0、`±10^9` 邊界 | 全部正確；`[-10^9, 5, 999999995]`、target = 10⁹ 時 complement 算到 2×10⁹，沒有溢位 |
| 追蹤 | 印出 `[3,2,4]` 每一步的 complement 和查表結果 | i=2 查到 2 → 1，回傳 `[1,2]` |
| 對照 | 先存再查的寫法跑同一筆 | 回傳 `[0,0]`，同一個元素用了兩次 |
| 隨機測試 | 10 萬組長度 2～31、值 -20～20，隨機挑兩個位置當答案（seed 12345），檢查回傳的兩個 index 不同而且加起來等於 target | 失敗 0 組 |
| 耗時 | n = 10⁴（題目上限），答案放在最後兩個 | 約 1 ms |

## 6. 複雜度與延伸

- **時間 O(n)**：每個元素一次查詢、最多一次插入（雜湊表平均 O(1)）
- **空間 O(n)**：最壞情況整個陣列都存進表
- **少查一次表**：`auto it = numMap.find(complement); if (it != numMap.end()) return {it->second, i};`，用 iterator 拿值，不用再 `[]` 查一次
- **同類題**：167（陣列已排序 → 雙指標，O(1) 空間）、15（三數之和 → 固定一個數，剩下做兩數之和）、560（和為 k 的子陣列 → 前綴和 + 同樣的「查 complement」）

## 7. 重點整理

- 換個問法：不是找「誰跟我配」，而是查「我需要的 `target - nums[i]` 前面出現過嗎」
- 表裡只放 i 左邊的數；**先查再存**，自然不會自己配自己，重複值也一起處理掉
- 範圍 ±10⁹ 相減最多 ±2×10⁹，還在 int 內
- 條件抽成具名 bool（`complementExists`），讓 if 直接說出意圖；第一版 `main` 重複宣告 `result` 的編譯錯誤已修掉
- 一句話：與其兩兩配對，不如記住看過什麼，讓答案自己找上門

## 參考

- LeetCode 1：https://leetcode.com/problems/two-sum/
