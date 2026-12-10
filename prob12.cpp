#include <iostream>
using namespace std;

class Solution {
public:
    string intToRoman(int num) {
        string symbols[] = {"I", "V", "X", "L", "C", "D", "M"};
        string result = "";

        int i = 0;
        while (num > 0) {
            int digit = num % 10;

            if (digit  == 9) {
                // Handle 9 case
                // prepend one and ten
                result = symbols[i] + symbols[i + 2] + result; 
            }
            else if (digit >= 5) {
                // Handle 5-8 case
                // prepend ones
                for (int j = 0; j < digit - 5; j++) {
                    result = symbols[i] + result;
                }
                // prepend five
                result =  symbols[i + 1] + result; 
            }
            else if (digit == 4) {
                // Handle 4 case
                // prepend one and five
                result = symbols[i] + symbols[i + 1] + result;
            }
            else {
                // Handle 1-3 case
                for (int j = 0; j < digit; j++) {
                    result = symbols[i] + result;
                }
            }

            num /= 10;
            i += 2;
        }
        return result;
    }
};

int main(void)
{
    Solution solution;
    cout << solution.intToRoman(3749) << endl;
    cout << solution.intToRoman(58) << endl;
    cout << solution.intToRoman(1994) << endl;
    return 0;
}