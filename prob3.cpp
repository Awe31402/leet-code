#include <iostream>
#include <string>
#include <unordered_map>
using namespace std;

class Solution {
public:
    int lengthOfLongestSubstring(string s) {
        int start  = 0;
        int end   = 0;
        int maxLength = 0;
        unordered_map<char, int> charIndexMap;

        while (end < s.length()) {
            char endChar = s[end];
         
            // If can find the character in the map and its index is greater than or equal to start, update start
            if (charIndexMap.find(endChar) != charIndexMap.end() 
                && charIndexMap[endChar] >= start) { // <- Don't forget to check if the index is greater than or equal to start
                start = charIndexMap[endChar] + 1;
            }
            
            maxLength = max(maxLength, end - start + 1);  
            charIndexMap[endChar] = end;
            end++;
        }

        return maxLength;
    }
};

int main(void)
{
    Solution solution;
    // Test cases for lengthOfLongestSubstring
    cout << solution.lengthOfLongestSubstring("abcabcbb") << endl;
    cout << solution.lengthOfLongestSubstring("bbbbb") << endl;
    cout << solution.lengthOfLongestSubstring("pwwkew") << endl;
    cout << solution.lengthOfLongestSubstring("pw") << endl;
    cout << solution.lengthOfLongestSubstring("ccbbcc") << endl;
    // expected output: 3, 1, 3, 2, 2
    return 0;
}