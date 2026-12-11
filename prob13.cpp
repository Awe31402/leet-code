#include <iostream>
#include <string>
#include <unordered_map>
using namespace std;

class Solution {
public:
    Solution() {
        char characters[] = {'I', 'V', 'X', 'L', 'C', 'D', 'M'};
        int values[] = {1, 5, 10, 50, 100, 500, 1000};
        for (int i = 0; i < 7; i++) {
            romanMap[characters[i]] = values[i];
        }
    }

    int romanToInt(string s) {
        int result = 0;
        int prevValue = 0;

        for (int i = s.length() - 1; i >= 0; i--) {
            int currentValue = romanMap[s[i]];
            if (currentValue < prevValue) {
                result -= currentValue;
            } else {
                result += currentValue;
            }
            prevValue = currentValue;
        }
        return result;
    }
    
private:
    unordered_map<char, int> romanMap;
};

int main(void)
{
    Solution solution;
    cout << solution.romanToInt("MCMXCIV") << endl;
    // expected output: 1994
    cout << solution.romanToInt("LVIII") << endl;
    // expected output: 58
    cout << solution.romanToInt("III") << endl;
    // expected output: 3
    return 0;
}