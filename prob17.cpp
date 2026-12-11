#include <iostream>
#include <string>
#include <vector>

using namespace std;

class Solution {
public:
    vector<string> table = {"", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};

    vector<string> letterCombinationsOrigin(string digits) {
        vector<string> ret = {""};

        for (int i = 0; i < digits.size(); i++) {
            vector<string> tmp;

            string addup_combination = table[digits[i] - '1'];

            for (int j = 0; j < addup_combination.size(); j++) {
                for (int k = 0; k < ret.size(); k++)
                    tmp.push_back(ret[k] + addup_combination[j]);
            }
            ret = tmp;
        }

        return ret;
    }

    vector<string> letterCombinations(string digits) {
        vector<string> ret = {""};

        for (int i = 0; i < digits.size(); i++) {
            vector<string> tmp;

            string addup_combination = table[digits[i] - '1'];
            tmp.reserve(ret.size() * addup_combination.size());

            for (int j = 0; j < addup_combination.size(); j++) {
                for (int k = 0; k < ret.size(); k++)
                    tmp.push_back(ret[k] + addup_combination[j]);
            }
            ret = move(tmp);
        }

        return ret;
    }
};

int main(void)
{
    // digit 23
    Solution sol;
    vector<string> vstring1 = sol.letterCombinations("23");

    for (auto str : vstring1) {
        cout << str << ",";
    }
    cout << endl;
    // ad,bd,cd,ae,be,ce,af,bf,cf, 
    return 0;
}