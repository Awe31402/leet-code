#include <iostream>
#include <string>
#include <vector>
using namespace std;

class Solution {
public:
    string convert(string s, int numRows) {
        // Edge case: if numRows is 1 or greater than or equal to the length of the string, return the original string
        if (numRows <= 1 || numRows >= s.length()) {
            return s; // No conversion needed
        }

        // Init strings for each row
        vector<string> rows;

        for (int i = 0; i < numRows; ++i) {
            rows.push_back("");
        }

        int step = 1;
        int rowIndex = 0;
        for (int i = 0; i < s.length(); ++i) {
            rows[rowIndex] += s[i];

            if (rowIndex + step >= numRows || rowIndex + step < 0) {
                step = -step; // Change direction
            }
            
            rowIndex += step;
        }

        string result = "";
        for (const string& row : rows) {
            result += row;
        }
        return result;
    }
};


int main(void)
{
    Solution solution;
    cout << solution.convert("PAYPALISHIRING", 3) << endl;
    // expected output: "PAHNAPLSIIGYIR"
    cout << solution.convert("PAYPALISHIRING", 4) << endl;
    // expected output: "PINALSIGYAHRPI"
    cout << solution.convert("AB", 1) << endl;
    // expected output: "AB" <- edge case missed!!
    return 0;
}