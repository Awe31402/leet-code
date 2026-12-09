#include <iostream>
#include <string>
using namespace std;


class Solution {
public:
    string longestPalindrome(string s) {
        int n = s.size();
        int bestL = 0;
        int bestLen = s.empty() ? 0 : 1;

        // 擴張中心法
        auto expand = [&](int left, int right) {
            while (left >= 0 && right < n && s[left] == s[right]) {
                left--;
                right++;
            }
            return right - left - 1; // length of the palindrome
        };

        for (int i = 0; i < n; ++i) {
            int len1 = expand(i, i);     // 奇數 length palindromes
            int len2 = expand(i, i + 1); // 偶數 length palindromes
            int len = max(len1, len2);
            if (len > bestLen) {
                bestLen = len;
                bestL = i - (len - 1) / 2;
            }
        }

        return s.substr(bestL, bestLen);
    }
};


int main(void)
{
    Solution solution;
    cout << solution.longestPalindrome("babad") << endl;
    cout << solution.longestPalindrome("cbbd") << endl;
    return 0;
}