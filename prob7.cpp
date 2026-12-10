#include <iostream>
#include <climits>
using namespace std;


class Solution {
public:
    bool overflow(int result, int digit) {
        if (result > INT_MAX / 10 || (result == INT_MAX / 10 && digit > 7)) {
            return true; // Overflow for positive numbers
        }
        if (result < INT_MIN / 10 || (result == INT_MIN / 10 && digit < -8)) {
            return true; // Overflow for negative numbers
        }
        return false;
    }

    int reverse(int x) {
        int result = 0;
        while (x != 0) {
            int digit = x % 10;
            x /= 10;
            if (overflow(result, digit)) {
                return 0; // Overflow detected
            }
            result = result * 10 + digit;
        }
        return result;
    }
};

int main(void)
{
    Solution solution;
    cout << "Limit of int: " << endl;
    cout << INT_MAX << endl;
    cout << INT_MIN << endl;
    cout << "==============" << endl;
    cout << solution.reverse(123) << endl;
    // expected output: 321
    cout << solution.reverse(-123) << endl;
    // expected output: -321
    cout << solution.reverse(120) << endl;
    // expected output: 21
    cout << solution.reverse(0) << endl;
    // expected output: 0
    cout << solution.reverse(1534236469) << endl;
    // expected output: 0 (overflow case)
    return 0;
}