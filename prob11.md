# LeetCode 11. 盛最多水的容器（雙指針，每次移矮的那根）

給一排柱子，挑兩根當容器的兩邊，問最多能裝多少水。最直覺的做法是每一對都算一次，但 n 最多 10 萬，對數有 50 億對，暴力法在 n = 10 萬時要跑 2.3 秒（§5），一定超時。關鍵觀察是：**水位被比較矮的那根卡住**，所以矮的那根一旦算過最寬的情況，就再也沒用了，可以直接丟掉。每一步丟一根，只要走 n − 1 步。

- 題目：https://leetcode.com/problems/container-with-most-water/
- 限制：`2 <= n <= 10^5`、`0 <= height[i] <= 10^4`
- 程式：[prob11.cpp](prob11.cpp)（g++ 11，`-std=c++17`）

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| 面積 | 兩根柱子 `i < j`：`min(height[i], height[j]) * (j - i)` |
| 寬 | 兩根柱子的距離 `j - i` |
| 高 | 兩根裡**比較矮**的那根；水從矮的那邊溢出去 |
| 雙指針 | `left` 從最左、`right` 從最右開始，往中間靠 |
| 中間的柱子 | 不影響這一對的面積（不是「接雨水」那題），只看兩端 |

## 2. 框架：從最寬開始，每次丟掉矮的那根

![例 1 的雙指針每一步](figs/prob11-steps.png)

- **起點**：`left = 0`、`right = n - 1`，寬度最大
- **每一步**：算這一對的面積、更新最大值，然後把**矮的那根**往內移
- **終點**：`left == right`，沒有柱子可以配了

為什麼移矮的那根是對的：

![為什麼可以丟掉比較矮的那根](figs/prob11-why.png)

假設 `height[left] < height[right]`。left 跟 right 左邊任何一根 k 配：寬度一定比現在窄，高度也不會超過 `height[left]`，所以面積一定 ≤ 現在這一對。**left 能拿到的最好結果就是現在這個**，算完就可以丟掉。

一樣高的時候（程式走 `else`，移 right）：兩根都是卡住水位的那根，用一樣的理由，丟哪一根都安全。

各種寫法比較：

| 寫法 | 時間 | 空間 | n = 10 萬實測 |
|---|---|---|---|
| 暴力：每一對都算（`maxAreaBruteForce`） | O(n²) | O(1) | 2.3 s |
| **雙指針（本解，`maxArea`）** | **O(n)** | O(1) | **71 µs** |

### 2.1 檔案地圖

    prob11.cpp                ---- 解答（maxAreaBruteForce、maxArea）＋ main 跑 4 個例子
    logs/prob11-verify.log    ---- 驗證輸出（main、編譯警告、固定測資、隨機對拍、最大值、計時、例 1 每一步）
    figs/prob11-*.svg / .png  ---- 筆記用圖；figs/prob11-figs.py 產生 svg 並用 inkscape 轉 png

## 3. 總流程

入口：`Solution().maxArea(height)`

    maxArea(height)->
        left = 0, right = n - 1                      ## 1、從最寬的一對開始
        while left < right:
            area = min(h[left], h[right]) * (right - left)   ## 2、算這一對
            maxArea = max(maxArea, area)
            if h[left] < h[right]: ++left            ## 3、丟掉矮的那根（重點關注）
            else:                  --right           ##    一樣高時丟 right，丟哪根都對
        return maxArea                               ## 4、走了 n - 1 步

例 1 實際走的 8 步（[logs/prob11-verify.log](logs/prob11-verify.log) 最後一段）：

| 步 | left（高） | right（高） | 面積 | 最大 | 移誰 |
|---|---|---|---|---|---|
| 1 | 0（1） | 8（7） | 8 | 8 | left |
| 2 | 1（8） | 8（7） | **49** | **49** | right |
| 3 | 1（8） | 7（3） | 18 | 49 | right |
| 4 | 1（8） | 6（8） | 40 | 49 | right（一樣高） |
| 5 | 1（8） | 5（4） | 16 | 49 | right |
| 6 | 1（8） | 4（5） | 15 | 49 | right |
| 7 | 1（8） | 3（2） | 4 | 49 | right |
| 8 | 1（8） | 2（6） | 6 | 49 | right |

暴力法要看 9 × 8 / 2 = 36 對，雙指針只看 8 對。

## 4. 詳細分析

### 4.1 maxAreaBruteForce（[prob11.cpp:7](prob11.cpp#L7)）：暴力法，拿來對照

```cpp
    int maxAreaBruteForce(vector<int>& height) {
        int maxArea= 0;
        // 每一對 (i, j) 都算一次：n(n-1)/2 對 → O(n²)
        // i 是 int、size() 是 unsigned，-Wall 會警告 sign-compare（§6）
        for (int i = 0; i < height.size(); ++i) {
            for (int j = i + 1; j < height.size(); ++j) {
                int area = min(height[i], height[j]) * (j - i);
                maxArea = max(maxArea, area);
            }
        }
        return maxArea;
    }
```

**小結**：一定對，但 n = 10 萬時要算約 50 億對。留著當對拍的標準答案。

### 4.2 maxArea（[prob11.cpp:21](prob11.cpp#L21)）：雙指針

```cpp
    int maxArea(vector<int>& height) {
        int left = 0;
        // n >= 2，所以 right >= 1
        int right = height.size() - 1;
        int maxArea = 0;
        while (left < right) {
            // 最大 10^4 * (10^5 - 1) = 999990000 < INT_MAX，int 夠用
            int area = min(height[left], height[right]) * (right - left);
            maxArea = max(maxArea, area);
            // 矮的那根已經拿到它最好的結果了，丟掉
            if (height[left] < height[right]) {
                ++left;
            } else {
                // 一樣高也走這裡：兩根都卡水位，丟哪根都對
                --right;
            }
        }
        return maxArea;
    }
```

**小結**：每一圈 left 或 right 移一格，兩個指針合起來最多走 n − 1 步，所以是 O(n)。不需要額外陣列。

## 5. 驗證

驗證環境：g++ 11 `-O2 -std=c++17`，x86_64。完整輸出在 [logs/prob11-verify.log](logs/prob11-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| main | 開 UBSan + ASan 編譯執行 `prob11.cpp` | `49`、`1`、`16`、`2`，跟題目一致，sanitizer 沒報錯 |
| 固定測資 | 例 1～4，加上 `[0,0]`、`[0,10000]`、`[10000,10000]`、遞增、遞減、全部一樣高、`[1,100,100,1]` 等共 13 筆 | 雙指針、暴力法、期望值三個全部一致 |
| 隨機對拍 | 100 萬組（seed 12345，n 2～201，1/3 高度只到 4 讓很多柱子一樣高），雙指針 vs 暴力 | 失敗 0 |
| 最大值 | n = 10 萬、全部高 10000 | `999990000`，沒超過 `INT_MAX`（2147483647） |
| 計時 | 隨機高度，n = 1000 / 1 萬 / 10 萬 | 雙指針 0 / 7 / 71 µs；暴力 0.24 / 23 / 2302 ms；答案都一樣 |

n 變 10 倍：雙指針時間約 10 倍（O(n)），暴力約 100 倍（O(n²)）。

## 6. 複雜度與延伸

- **時間 O(n)**、**空間 O(1)**
- **小改進**：
  - `maxAreaBruteForce` 用 `int i < height.size()`，`-Wall -Wextra` 會出 `-Wsign-compare` 警告。改成 `int n = height.size();` 再用 `i < n` 就沒了
  - 可以再快一點（常數）：移動時直接跳過比目前矮的柱子，例如 `int h = min(...); while (left < right && height[left] <= h) ++left;`。複雜度一樣是 O(n)，只是少算幾次面積
- **同類題**：42（接雨水，也是左右雙指針，但中間柱子會擋水）、15（三數之和，排序後雙指針）、167（兩數之和 II，排序陣列雙指針）

## 7. 重點整理

- 面積 = 矮的那根 × 距離；中間的柱子不影響
- 從最寬的一對開始，每次把**矮的那根**往內移
- 矮的那根跟更裡面的任何柱子配，都不會比現在大，所以可以丟掉
- 一樣高時丟哪根都對
- 每步丟一根，最多 n − 1 步 → O(n)；n = 10 萬時從 2.3 s 變 71 µs
- 一句話：木桶能裝多少水，看最短的那塊板

## 參考

- LeetCode 11：https://leetcode.com/problems/container-with-most-water/
