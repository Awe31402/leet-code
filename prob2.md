# LeetCode 2. 兩數相加（逐位相加＋進位）

兩個非負整數各用一條鏈結串列表示，每個節點放一位數，而且是**逆序**存放（頭是個位）。要回傳相加後的串列。數字最多 100 位，`long long` 只能放 19 位，轉成整數再加一定會溢位。好在逆序存放剛好就是直式加法的順序：**從個位開始，兩條串列一起往後走，每一步算一位、把進位帶到下一步**，不需要先知道數字有多長，也不需要反轉。

- 題目：https://leetcode.com/problems/add-two-numbers/
- 限制：每條串列 1～100 個節點，`0 <= Node.val <= 9`，除了 0 本身之外沒有前導零
- 程式：[prob2.cpp](prob2.cpp)（g++ 12，`-std=c++17`）

## 1. 基本概念

| 名詞 | 意思 |
|---|---|
| 逆序存放 | `342` 存成 `2 → 4 → 3`，串列頭是個位 |
| `carry` | 進位，只會是 0 或 1（兩個個位數加上進位最多 9 + 9 + 1 = 19） |
| 走完的串列 | 指標變成 `nullptr`，之後這條都當作 0 |
| 尾巴進位 | 兩條都走完但 `carry == 1`，結果要多一個節點，例如 `5 + 5 = 10` → `0 → 1` |

## 2. 框架：一個 while 走到底，三個 helper 把 `nullptr` 藏起來

![逆序存放就是直式加法](figs/prob2-add.png)

- **讀**：`nodeToDight(num)` 讀這一位，`nullptr` 回傳 0。長短不一的串列就不用分開處理
- **算**：`sum = d1 + d2 + carry`，`carry = sum / 10`，這一位寫 `sum % 10`
- **走**：`nextNode(num)` 往下一個，`nullptr` 就停在 `nullptr`
- **接**：`appendNode(tail, val)` 在結果尾巴接一個新節點，回傳新的尾巴
- **停**：`num1`、`num2` 都是 `nullptr` **而且** `carry == 0` 才停

| 函式 | 輸入 `nullptr` 時 | 平常 |
|---|---|---|
| `nodeToDight(node)` | 回傳 0 | 回傳 `node->val` |
| `nextNode(node)` | 回傳 `nullptr` | 回傳 `node->next` |
| `appendNode(tail, val)` | 只建新節點，不接 | 建新節點，接在 `tail` 後面 |
| `addTwoNumbers(l1, l2)` | — | 主迴圈，回傳結果的頭 |

### 2.1 檔案地圖

    prob2.cpp                ---- ListNode、解答（Solution::addTwoNumbers 和三個 helper）＋ main 跑 342 + 465
    logs/prob2-verify.log    ---- 驗證輸出（固定測資、進位追蹤、隨機測試、ASan 洩漏檢查）
    figs/prob2-*.svg / .png  ---- 筆記用圖；figs/prob2-figs.py 產生 svg 並轉 png

## 3. 總流程

入口：`Solution().addTwoNumbers(2→4→3, 5→6→4)`，也就是 342 + 465

    addTwoNumbers(l1, l2)->
        carry = 0, tail = nullptr, head = nullptr
        while num1 || num2 || carry:             ## 1、還有位數或還有進位（重點關注：條件裡的 carry）
            sum = nodeToDight(num1)              ## 2、讀兩位，走完的當 0
                + nodeToDight(num2) + carry
            carry = sum / 10, sum %= 10          ## 3、拆成進位和這一位
            num1 = nextNode(num1)                ## 4、兩條各往下一步
            num2 = nextNode(num2)
            if tail == nullptr:                  ## 5、第一個節點要記成 head（重點關注：特例）
                head = tail = appendNode(nullptr, sum)
            else:
                tail = appendNode(tail, sum)
        return head

## 4. 詳細分析

### 4.1 三個 helper（[prob2.cpp:14](prob2.cpp#L14)）

```cpp
    // 讀一位數；串列走完（nullptr）就當作 0，這樣長短不同的串列可以用同一個迴圈處理
    // 名字是 Digit 打成 Dight
    int nodeToDight(ListNode* node) {
        if (node == nullptr) {
            return 0;
        }
        return node->val;
    }

    // 往下一個節點；已經是 nullptr 就停在 nullptr，不會解參考空指標
    ListNode* nextNode(ListNode* node) {
        if (node == nullptr) {
            return nullptr;
        }
        return node->next;
    }

    // 建一個新節點接在 head 後面，回傳新節點（也就是新的尾巴）
    // 參數叫 head，但實際上傳進來的是尾巴；傳 nullptr 時只建節點不接
    ListNode* appendNode(ListNode* head, int val) {
        ListNode* newNode = new ListNode(val);
        if (head != nullptr) {
            head->next = newNode;
        }
        return newNode;
    }
```

**小結**：三個 helper 都把 `nullptr` 的檢查包在裡面，主迴圈就不用寫 `num1 ? num1->val : 0` 這種分支。`appendNode` 的第一個參數其實是尾巴，叫 `tail` 會比 `head` 好懂。

### 4.2 addTwoNumbers（[prob2.cpp:36](prob2.cpp#L36)）

```cpp
    ListNode* addTwoNumbers(ListNode* l1, ListNode* l2) {
        ListNode* num1 = l1;
        ListNode* num2 = l2;
        ListNode* nodeToAppend = nullptr;   // 結果的尾巴
        ListNode* returnHead = nullptr;     // 結果的頭，只在第一輪設定

        int carry = 0;
        // 三個條件任一成立就繼續：
        //   num1、num2：還有位數沒加
        //   carry：兩條都走完了，但最後一位有進位，要再生一個節點（例如 5 + 5 = 10）
        while (num1 || num2 || carry) {
            int sum = nodeToDight(num1) + nodeToDight(num2) + carry;
            carry = sum / 10;   // 最多 9 + 9 + 1 = 19，所以 carry 只會是 0 或 1
            sum %= 10;

            num1 = nextNode(num1);
            num2 = nextNode(num2);

            // 第一個節點要同時記成 head 和 tail；之後只更新 tail
            if (nodeToAppend == nullptr) {
                returnHead = nodeToAppend = appendNode(nullptr, sum);
            } else {
                nodeToAppend = appendNode(nodeToAppend, sum);
            }
        }
        return returnHead;
    }
```

**小結**：一個 while 同時處理三種情況：兩條都還有、只剩一條、兩條都沒了只剩進位。關鍵在 while 條件裡的 `carry`：少了它，`[5] + [5]` 只會得到 `[0]`，`[9,9,9,9,9,9,9] + [9,9,9,9]` 會少最後的 `1`（圖中橘色節點）。

迴圈裡的 if／else 是在處理「第一個節點」這個特例。常見的寫法是用 dummy head 把它消掉，見 §6。

### 4.3 main 的記憶體

`main` 用 `new` 建了 `l1`、`l2` 各 3 個節點，加上結果 3 個節點，都沒有 `delete`。用 `-fsanitize=address` 跑，LeakSanitizer 回報 `144 byte(s) leaked in 9 allocation(s)`（[logs/prob2-verify.log](logs/prob2-verify.log)）。

LeetCode 上 `addTwoNumbers` 回傳的串列由評測程式接手，所以 `Solution` 本身這樣寫沒問題。洩漏都在 `main`：程式馬上就結束，影響不大，但本機測試時如果想讓 ASan 安靜，可以在 `main` 結尾把三條串列走一遍 `delete`。

## 5. 驗證

驗證環境：g++ 12 `-O2 -std=c++17`，aarch64。完整輸出在 [logs/prob2-verify.log](logs/prob2-verify.log)。

| 實驗 | 怎麼做 | 看到什麼 |
|---|---|---|
| 固定測資 | 題目三個範例（`342+465`、`0+0`、`9999999+9999`），加上 `5+5`（只剩進位）、`81+0`（長短不同、不進位）、`9+991`（短的那條先走完、一路進位） | 全部正確 |
| 進位追蹤 | 印出 `[9,9,9,9,9,9,9] + [9,9,9,9]` 每一位的計算 | 第 4～6 位 l2 已走完當 0；第 7 位兩條都走完，靠 `carry` 生出最後的 1 |
| 隨機測試 | 10 萬組，每條 1～100 位、沒有前導零（seed 12345），跟陣列版逐位加法比較 | 失敗 0 組 |
| 洩漏檢查 | 原始 `prob2.cpp` 加 `-fsanitize=address` 跑 | 輸出 `7 0 8` 正確；`main` 洩漏 9 個節點（見 §4.3） |

## 6. 複雜度與延伸

- **時間 O(max(m, n))**：迴圈跑 max(m, n) 次，最多再多一次給尾巴進位
- **空間 O(max(m, n))**：結果串列本身；額外變數只有幾個指標和 `carry`
- **dummy head**：先建一個假節點 `ListNode dummy(0); ListNode* tail = &dummy;`，每輪都 `tail->next = new ListNode(sum); tail = tail->next;`，最後回傳 `dummy.next`。第一個節點不再是特例，if／else 和 `returnHead` 都可以拿掉。dummy 放在 stack 上，不用 `delete`
- **正序版（LeetCode 445）**：數字從高位開始存時不能直接走，要先把兩條推進 stack（或反轉串列）再用一樣的方法加
- **同類題**：67（二進位字串相加）、415（字串相加），都是「從低位走、帶 carry、條件裡含 carry」

## 7. 重點整理

- 逆序存放＝直式加法的順序，從頭走就是從個位加，不用轉成整數（100 位會溢位）
- 走完的串列當 0，用 helper 把 `nullptr` 檢查藏起來，主迴圈只剩加法
- while 條件要有 `carry`，才不會漏掉最後的進位（`5 + 5 = 10`）
- 第一個節點的 if／else 可以用 dummy head 消掉
- 小地方：`nodeToDight` 是 Digit 的錯字；`appendNode` 的參數其實是尾巴；`main` 沒有釋放節點
- 一句話：串列已經幫你排好位數了，從頭走就是直式加法

## 參考

- LeetCode 2：https://leetcode.com/problems/add-two-numbers/
