#include <iostream>
#include <climits>
#include <string>
using namespace std;

class Solution {
public:
    bool isdigit (char c) {
        return c >= '0' && c <= '9';
    }

    bool overflow(int result, int digit) {
        if (result > INT_MAX / 10 || (result == INT_MAX / 10 && digit > 7)) {
            return true; // Overflow for positive numbers
        }
        if (result < INT_MIN / 10 || (result == INT_MIN / 10 && digit < -8)) {
            return true; // Overflow for negative numbers
        }
        return false;
    }

    int myAtoi(string s) {
        bool isNegative = false;
        int result = 0;
        bool hasStarted = false;
        for (char& c : s) {
            if (c == ' ' && !hasStarted) {
                continue; // Skip leading whitespace
            } else if (c == '+' || c == '-') {
                if (hasStarted) {
                    break; // Stop parsing if a sign is encountered after starting
                }
                hasStarted = true;
                isNegative = (c == '-');
            } else if (isdigit(c)) {
                hasStarted = true;
                if (overflow(result, c - '0')) {
                    return isNegative ? INT_MIN : INT_MAX;
                }
                result = result * 10 + (c - '0');
            } else {
                break;
            }
        }
        return isNegative ? -result : result;
    }
};

int main(void)
{
    Solution solution;
    cout << solution.myAtoi("42") << endl;
    // expected output: 42
    cout << solution.myAtoi("   -42") << endl;
    // expected output: -42
    cout << solution.myAtoi("4193 with words") << endl;
    // expected output: 4193
    cout << solution.myAtoi("words and 987") << endl;
    // expected output: 0
    cout << solution.myAtoi("-91283472332") << endl;
    // expected output: -2147483648 (overflow case)
    cout << solution.myAtoi("0-1") << endl;
    // expected output: 0
    cout << solution.myAtoi("+-12") << endl;
    // expected output: 0
    cout << solution.myAtoi("  +0 123") << endl;
    // expected output: 0
    cout << solution.myAtoi("  -13+8") << endl;
    return 0;
}