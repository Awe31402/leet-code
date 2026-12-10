#include <iostream>
#include <climits>
using namespace std;

class Solution {
public:
    bool overflow(int result, int digit) {
        return result > (INT_MAX - digit) / 10; // Check for overflow before multiplying and adding
    }

    bool isPalindrome(int x) {
        if (x < 0) {
            return false; // Negative numbers are not palindromes
        }
        x = (x < 0) ? -x : x; // Make x positive for processing

        int reverse = 0;
        int original = x; // Store the original number for comparison
        while (x > 0) {
            int digit = x % 10;
            if (overflow(reverse, digit)) {
                return false; // Overflow check
            }
            reverse = reverse * 10 + digit;
            x /= 10;
        }
        return reverse == original; // Check if the reversed number is equal to the original
    }
};

int main(void)
{
    Solution solution;
    cout << solution.isPalindrome(121) << endl;
    // expected output: true
    cout << solution.isPalindrome(-121) << endl;
    // expected output: false
    cout << solution.isPalindrome(10) << endl;
    // expected output: false
    cout << solution.isPalindrome(-101) << endl;
    // expected output: false
    return 0;
}