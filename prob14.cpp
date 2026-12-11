#include <iostream>
#include <climits>
#include <string>
#include <vector>
using namespace std;


class Solution {
public:
    string longestCommonPrefix(vector<string>& strs) {
        size_t minLength = INT_MAX;
        int numStrings = strs.size();
        
        // get minimum length of the strings in the vector
        for (int i = 0; i < numStrings; ++i) {
            minLength = min(minLength, strs[i].length());
        }

        for (int i = 0; i < minLength; i++) {
            char currentChar = strs[0][i];
            for (int j = 1; j < numStrings; j++) {
                if (strs[j][i] != currentChar) {
                    return strs[0].substr(0, i);
                }
            }
        }
        return strs[0].substr(0, minLength);
    }
};

int main(void)
{
    Solution solution;
    vector<string> strs1 = {"flower", "flow", "flight"};
    cout << solution.longestCommonPrefix(strs1) << endl;
    // expected output: "fl"
    
    vector<string> strs2 = {"dog", "racecar", "car"};
    cout << solution.longestCommonPrefix(strs2) << endl;
    // expected output: "" (no common prefix)
    
    vector<string> strs3 = {"interspecies", "interstellar", "interstate"};
    cout << solution.longestCommonPrefix(strs3) << endl;
    // expected output: "inters"
    
    vector<string> strs4 = {"throne", "dungeon"};
    cout << solution.longestCommonPrefix(strs4) << endl;
    // expected output: "" (no common prefix)
    
    vector<string> strs5 = {"throne", "throne"};
    cout << solution.longestCommonPrefix(strs5) << endl;
    // expected output: "throne" (entire string is the common prefix)
    
    return 0;
}