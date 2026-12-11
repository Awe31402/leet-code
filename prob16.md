# LeetCode 16. 最接近的三數之和（排序＋固定一個數＋雙指針）

在陣列裡挑三個數，讓總和最接近 `target`，回傳那個總和。暴力法三層迴圈試所有組合，O(n³)，n = 1000 時約 1.7×10⁸ 組，實測 313 ms。跟 [prob15](prob15.md) 一樣的降維想法：**排序後外層固定第一個數，剩下兩個數用左右指針往中間夾**。總和太小就讓左指針變大、太大就讓右指針變小，每一步都能確定排除一個數，所以內層只要 O(n)。這題第一版試著只用兩個指針解三個數，結果卡在無窮迴圈。

- 題目：https://leetcode.com/problems/3sum-closest/
- 限制：`3 <= nums.length <= 500`（實測時放大到 1000），`-1000 <= nums[i] <= 1000`，`-10^4 <= target <= 10^4`，保證答案唯一
- 程式：[prob16.cpp](prob16.cpp)（g++ 12，`-std=c++17`）
- 前置題目：[prob15.md](prob15.md)（三數之和）

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| `diff` | 目前最佳總和減 `target`，**帶正負號**；最後回傳 `diff + target` 就是那個總和 |
| 距離 | `abs(sum - target)`，越小越接近 |
| 固定 i | 外層迴圈選定第一個數 `nums[i]`，剩下兩個數只在 i 右邊找 |
| `left`、`right` | 內層兩個指針，從 `i+1` 和 `n-1` 往中間走 |
| 排除 | 確定某個數搭配剩下任何數都不會更好，就不再考慮它 |

關鍵性質：排序後，固定 i 和 `right` 時，`left` 往右總和只會變大；固定 i 和 `left` 時，`right` 往左總和只會變小。

## 2. 框架：排序、固定 i、兩邊夾

![固定 i 後的總和表，每一步刪一列或一欄](figs/prob16-matrix.png)

- **排序**：讓「指針往哪移，總和往哪變」變得確定
- **固定 i**：外層 `i` 從 0 走到底
- **夾**：`left = i+1`、`right = n-1`，算 `sum`，比目前最佳更近就更新 `diff`
  - `sum < target`：`left++`（`nums[left]` 搭配任何剩下的數都只會更小，排除它）
  - `sum > target`：`right--`（同理排除 `nums[right]`）
  - `sum == target`：距離 0，不可能更好，直接回傳

把固定 i 後的所有 `(left, right)` 組合排成一張表：往右總和變大、往下總和變大。從右上角出發，每一步都可以整列或整欄刪掉，所以 28 格只要走幾格。這就是雙指針正確又快的原因。

各種解法比較：

| 解法 | 時間 | 備註 |
|---|---|---|
| 暴力三層迴圈 | O(n³) | 本檔的 `threeSumClosestBruteForce`，拿來對拍 |
| 固定兩個數 ＋ 二分搜第三個 | O(n² log n) | 排序後對 `target - a - b` 做 `lower_bound`，看左右兩個 |
| **固定一個數 ＋ 雙指針（本解）** | **O(n²)** | 排序 O(n log n) 被 O(n²) 吃掉 |

### 2.1 檔案地圖

    prob16.cpp               ---- 暴力解 threeSumClosestBruteForce、雙指針解 threeSumClosest ＋ main 跑三個範例
    logs/prob16-verify.log   ---- 驗證輸出（第一版卡死重現、逐步追蹤、固定測資、隨機對拍、耗時）
    figs/prob16-*.svg / .png ---- 筆記用圖；figs/prob16-figs.py 產生 svg 並轉 png

## 3. 總流程

入口：`Solution().threeSumClosest({-1, 2, 1, -4}, 1)`

    threeSumClosest(nums, target)->
        sort(nums)                              ## 1、排序：指針移動方向決定總和變大或變小
        diff = INT_MAX                          ## 2、還沒有候選，距離無限大
        for i in 0..n-1:                        ## 3、固定第一個數
            left = i+1, right = n-1
            while left < right:                 ## 4、兩邊夾（重點關注：每一輪一定有指針在動）
                sum = nums[i] + nums[left] + nums[right]
                if |sum - target| < |diff|:     ## 4.1、更近就記下來
                    diff = sum - target
                if sum < target: left++         ## 4.2、太小 → 排除 nums[left]
                elif sum > target: right--      ## 4.3、太大 → 排除 nums[right]
                else: return sum                ## 4.4、剛好相等，不可能更好
        return diff + target                    ## 5、還原成總和

## 4. 詳細分析

### 4.1 threeSumClosestBruteForce（[prob16.cpp:10](prob16.cpp#L10)）

```cpp
    int threeSumClosestBruteForce(vector<int>& nums, int target) {
        //brute force
        // diff 存「總和 − target」，帶正負號；最後 target + diff 就還原成總和
        int diff = INT_MAX;

        // 三層迴圈，i < j < k，每個組合恰好試一次
        for (int i = 0; i < nums.size(); ++i) {
            for (int j = i + 1; j < nums.size(); ++j) {
                for (int k = j + 1; k < nums.size(); ++k) {
                    int sum = nums[i] + nums[j] + nums[k];
                    // 用絕對值比遠近；abs(INT_MAX) 不會溢位，第一個組合一定會被記下來
                    if (abs(sum - target) < abs(diff)) {
                        diff = sum - target;
                    }
                }
            }
        }
        return target + diff;
    }
```

**小結**：O(n³)，太慢，但絕對正確。把它留在同一個 class 裡當對照組是好習慣：本筆記的隨機對拍就是拿它當標準答案。prob3、prob5、prob15 的 bug 都是靠暴力解對拍才抓到的，這題一開始就自己準備好了。

### 4.2 threeSumClosest（[prob16.cpp:27](prob16.cpp#L27)）

```cpp
    int threeSumClosest(vector<int>& nums, int target) {
        // 排序：之後 left 往右總和變大、right 往左總和變小
        sort(nums.begin(), nums.end());
        int diff = INT_MAX;

        for (int i = 0; i < nums.size(); i++) {
            // 第二、三個數只在 i 右邊找：i 左邊的數當過「第一個數」，那些組合已經試過
            int left = i + 1;
            int right = nums.size() - 1;

            while (left < right) {
                int sum = nums[i] + nums[left] + nums[right];
                // 範圍：三個 ±1000 相加最多 ±3000，減 target（±10^4）最多 ±13000，不會溢位
                if (abs(sum - target) < abs(diff))
                    diff = sum - target;

                // sum is too small
                // nums[left] 搭配 right 左邊任何數，總和只會更小、離 target 更遠 → 排除 nums[left]
                if (sum < target)
                    left++;
                // sum is too large
                // nums[right] 搭配 left 右邊任何數，總和只會更大 → 排除 nums[right]
                else if (sum > target)
                    right--;
                // 距離 0，不可能更好，直接結束整個函式
                else
                    return sum;
            }
        }

        return diff + target;
    }
```

![第一版為什麼會卡死](figs/prob16-stuck.png)

**小結**：外層 n 次，內層每一輪必定移動一個指針（或直接回傳），`right - left` 每輪少 1，所以內層最多 n 步，總共 O(n²)。三個分支（`<`、`>`、`==`）涵蓋了所有情況，**每一輪都保證會前進**。這是跟第一版最關鍵的差別。

`[-1,2,1,-4]`、target = 1 的逐步追蹤（排序後 `[-4,-1,1,2]`）：

| i | left | right | sum | 距離 | 動作 |
|---|---|---|---|---|---|
| 0 | 1 | 3 | −4 + −1 + 2 = −3 | 4 | 更新最佳；太小，`left++` |
| 0 | 2 | 3 | −4 + 1 + 2 = −1 | 2 | 更新最佳；太小，`left++` |
| 1 | 2 | 3 | −1 + 1 + 2 = 2 | 1 | 更新最佳；太大，`right--` |

最後 `diff = 1`，回傳 `1 + 1 = 2`。

### 4.3 第一版：只用兩個指針

第一版的程式（`left`、`right` 從兩端開始，第三個數寫死成 `nums[left + 1]`）：

```cpp
        while (right - left > 2) {
            int x = target - nums[left] - nums[right];   // 第三個數「理想上」要是 x
            if (x >= nums[right - 1]) left++;
            if (x <= nums[left + 1]) right--;
        }
        return nums[left] + nums[right] + nums[left + 1];
```

實測（[logs/prob16-verify.log](logs/prob16-verify.log)）：

| 輸入 | 第一版 | 正確 |
|---|---|---|
| `[-1,2,1,-4]`, 1 | 2 | 2 |
| `[1,1,1,1]`, 3 | 3 | 3 |
| `[4,0,5,-5,3,3,0,-4,-5]`, −2 | **無窮迴圈** | −2 |
| 隨機 10 萬組 | 卡死 45392 組、有結束但答錯 11027 組 | — |

卡死的原因：`x = -2` 落在 `nums[left+1] = -5` 和 `nums[right-1] = 4` 之間，兩個 if 都不成立，`left`、`right` 都不動，下一輪一模一樣。

**思路盲點**：

1. **三個未知數只給了兩個自由度**。雙指針能處理「兩個數」，是因為固定其他東西之後，兩個指針的移動能涵蓋所有組合。三個數時，第三個數也得有自己的迴圈。第一版把它寫死成 `nums[left + 1]`，大部分組合根本沒機會被試到，就算沒卡住也常答錯（11%）
   > 自問：未知數有幾個？每一個是用迴圈枚舉、用指針掃、還是用公式算出來的？少一個，就有組合被漏掉
2. **while 迴圈沒有「保證前進」**。兩個 `if` 各自獨立，存在兩個都不成立的情況。正確版用 `if / else if / else` 三分支，每輪必定有事發生
   > 自問：迴圈的每一輪，有沒有一個量「一定」會變（例如 `right - left` 一定變小）？只是「通常」會變不夠
3. **宣告了 `diff` 卻沒用**。第一版沒有記錄最佳解，回傳的是迴圈停下來時那三個數的和。「最接近」這種題目，答案可能出現在中間任何一步，一定要邊走邊記

另外，`main` 一開始把 `[1,1,1,1]`、target = 3 的期望輸出寫成 2（正確是 3，三個 1 剛好等於 target），後來已經改正。期望輸出寫錯時，程式對了反而會以為錯。有暴力解在手時，可以先用暴力解算出期望值，再填進註解。

## 5. 驗證

驗證環境：g++ 12 `-O2 -std=c++17`，aarch64。完整輸出在 [logs/prob16-verify.log](logs/prob16-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| main | `-Wall -Wextra -fsanitize=address,undefined` 編譯執行 `prob16.cpp` | 四個 `-Wsign-compare` 警告（第 14、15、16、31 行）；輸出 `2`、`3`、`-2`，跟註解一致 |
| 第一版重現 | 照原始程式重建（加步數上限） | 第三個範例卡死；隨機 10 萬組卡死 45%、答錯 11% |
| 逐步追蹤 | `[-1,2,1,-4]`、target = 1 | 見 §4.2 |
| 固定測資 | 範例，加上 `[0,0,0]`、target 遠大於／遠小於所有總和、全部 ±1000 | 全部跟暴力解一致 |
| 隨機對拍 | 10 萬組，長度 3～14、值 -20～20、target -60～60（seed 12345），跟暴力解比「離 target 的距離」 | 距離不同 0 組。其中 97696 組總和也相同，其餘 2304 組是「距離相同、總和不同」的平手，題目保證不會出現 |
| 耗時 | n = 1000、值 ±1000、target = 10000（不會提早遇到相等，跑滿） | 暴力 312.7 ms；雙指針 1.07 ms，快約 300 倍 |

對拍時比「距離」而不是比「總和」，是因為隨機資料會有平手：例如 target = 0 時，總和 −1 和 1 一樣近，暴力解和雙指針可能各挑一個，兩個都對。

## 6. 複雜度與延伸

- **時間 O(n²)**：排序 O(n log n)，外層 n 次 × 內層最多 n 步
- **空間 O(1)**：除了排序（`std::sort` 用 O(log n) 的遞迴堆疊）
- **剪枝**：
  - `nums[i] == nums[i-1]` 就跳過：跟上一輪的 i 值一樣，能組出的總和完全相同
  - 固定 i 後，最小可能總和 `nums[i] + nums[i+1] + nums[i+2]` 已經 > target，就記下它然後整個結束（後面只會更大）；最大可能總和 `nums[i] + nums[n-2] + nums[n-1]` < target，就記下它然後換下一個 i
- **`diff` 的初值**：`INT_MAX` 可以用，因為第一個組合一定會更新它；另一種寫法是直接用 `nums[0] + nums[1] + nums[2]` 當初始的最佳總和，就不用擔心 `abs` 和溢位
- **同類題**：15（三數之和，雙指針找等於 0）、18（四數之和，外面再套一層）、259（較小的三數之和，雙指針計數）

## 7. 重點整理

- 排序後固定第一個數，剩下兩個用左右指針夾：太小 `left++`、太大 `right--`、相等直接回傳
- 為什麼能移：太小時 `nums[left]` 搭配任何剩下的數都只會更小，可以安全排除；每步排除一個，內層 O(n)
- 「最接近」要邊走邊記：每一步都比一次距離，`diff` 帶正負號，最後 `diff + target` 還原
- 第一版的盲點：三個數只用兩個指針（少一個自由度）、while 沒有保證前進（卡死）、`diff` 宣告了沒用
- 暴力解留在 class 裡當對照組，對拍時比距離不比總和（平手）
- 一句話：兩個指針管兩個數，第三個數要自己找一個迴圈來管

## 參考

- LeetCode 16：https://leetcode.com/problems/3sum-closest/
