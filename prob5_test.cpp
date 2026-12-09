// LeetCode 5. 最長回文子字串：Solution::longestPalindrome 的單元測試
#include "prob5.h"

#include <gmock/gmock.h>
#include <gtest/gtest.h>

#include <random>

using ::testing::AnyOf;
using ::testing::Eq;

namespace {

bool isPalindrome(const string& x) { return equal(x.begin(), x.end(), x.rbegin()); }

// O(n^3) 暴力解，當作對拍的標準答案（只比長度，因為答案可能不唯一）
size_t bruteLongestLen(const string& s) {
    size_t best = s.empty() ? 0 : 1;
    for (size_t i = 0; i < s.size(); i++)
        for (size_t j = i + best; j < s.size(); j++)
            if (isPalindrome(s.substr(i, j - i + 1))) best = j - i + 1;
    return best;
}

string solve(const string& s) { return Solution().longestPalindrome(s); }

}  // namespace

// ---------- 題目範例 ----------

TEST(LongestPalindrome, Example1_Babad) {
    // 題目說 "bab" 和 "aba" 都算對
    EXPECT_THAT(solve("babad"), AnyOf(Eq("bab"), Eq("aba")));
}

TEST(LongestPalindrome, Example2_Cbbd) { EXPECT_EQ(solve("cbbd"), "bb"); }

// ---------- 邊界：答案唯一的情況，用參數化測試一次列出 ----------

struct Case {
    const char* name;
    string input;
    string expected;
};

// 讓失敗訊息印出可讀的測資，而不是一串 hex
void PrintTo(const Case& c, ostream* os) { *os << "\"" << c.input << "\" -> \"" << c.expected << "\""; }

class LongestPalindromeCases : public ::testing::TestWithParam<Case> {};

TEST_P(LongestPalindromeCases, ReturnsExpected) {
    EXPECT_EQ(solve(GetParam().input), GetParam().expected);
}

INSTANTIATE_TEST_SUITE_P(
    EdgeCases, LongestPalindromeCases,
    ::testing::Values(
        // 只有一個字元
        Case{"SingleChar", "a", "a"},
        // 沒有長度 >= 2 的回文時，要回傳第一個字元，不是空字串
        Case{"NoRepeat", "ab", "a"},
        Case{"AllDistinct", "abcde", "a"},
        // 回文貼齊字串兩端（第一版會被 continue 丟掉）
        Case{"OddWholeString", "aba", "aba"},
        Case{"OddWholeString7", "racecar", "racecar"},
        // 偶數長度（第一版只試字元中心，找不到）
        Case{"EvenWholeString", "abba", "abba"},
        Case{"EvenPair", "bb", "bb"},
        // 貼齊左端 / 右端
        Case{"AtLeftEdge", "abaxyz", "aba"},
        Case{"AtRightEdge", "xyzabba", "abba"},
        // 全部相同：每個中心都擴到底，最壞情況
        Case{"AllSameOdd", "aaaaa", "aaaaa"},
        Case{"AllSameEven", "aaaa", "aaaa"},
        // 反轉後相同的子字串不一定是回文（"aba" 才對，不是 "abacd...dcaba"）
        Case{"ReverseTrap", "abacdfgdcaba", "aba"},
        // 數字也是合法字元
        Case{"Digits", "1221x", "1221"}),
    [](const ::testing::TestParamInfo<Case>& info) { return string(info.param.name); });

// ---------- 性質測試：隨機字串跟暴力解對拍 ----------

TEST(LongestPalindrome, MatchesBruteForceOnRandomStrings) {
    mt19937 rng(2026);  // 固定種子，失敗時可以重現
    for (int k = 0; k < 20000; k++) {
        // 字母只用 {a,b,c}，回文才會常出現
        string s(rng() % 15, ' ');
        for (char& c : s) c = 'a' + rng() % 3;

        string got = solve(s);
        ASSERT_TRUE(isPalindrome(got)) << "s = \"" << s << "\", got = \"" << got << "\"";
        ASSERT_NE(s.find(got), string::npos) << "不是子字串：s = \"" << s << "\", got = \"" << got << "\"";
        ASSERT_EQ(got.size(), bruteLongestLen(s)) << "s = \"" << s << "\", got = \"" << got << "\"";
    }
}

// ---------- 題目上限 n = 1000 ----------

TEST(LongestPalindrome, MaxLengthAllSame) {
    // O(n^2) 的最壞情況，主要確認沒有越界或回傳錯長度
    EXPECT_EQ(solve(string(1000, 'a')), string(1000, 'a'));
}

TEST(LongestPalindrome, MaxLengthPalindromeInMiddle) {
    string s = string(400, 'x') + "abcdefgfedcba" + string(587, 'y');
    ASSERT_EQ(s.size(), 1000u);
    // x 和 y 各自連成一串，最長的是 587 個 y
    EXPECT_EQ(solve(s), string(587, 'y'));
}
