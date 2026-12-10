#include <iostream>
#include <vector>
using namespace std;

class Solution {
public:
    int maxAreaBruteForce(vector<int>& height) {
        int maxArea= 0;
        for (int i = 0; i < height.size(); ++i) {
            for (int j = i + 1; j < height.size(); ++j) {
                int area = min(height[i], height[j]) * (j - i);
                maxArea = max(maxArea, area);
            }
        }
        return maxArea;
    }

    // 雙指針：O(n)
    // 左右各一根，每次把「比較矮」的那根往內移。
    // 理由：面積被矮的那根卡住，移高的那根只會讓寬度變小、高度不會變高，不可能更大。
    int maxArea(vector<int>& height) {
        int left = 0;
        int right = height.size() - 1;
        int maxArea = 0;
        while (left < right) {
            int area = min(height[left], height[right]) * (right - left);
            maxArea = max(maxArea, area);
            if (height[left] < height[right]) {
                ++left;
            } else {
                --right;
            }
        }
        return maxArea;
    }
};

int main(void)
{
    Solution solution;
    vector<int> height1 = {1,8,6,2,5,4,8,3,7};
    cout << solution.maxArea(height1) << endl;
    // expected output: 49
    vector<int> height2 = {1,1};
    cout << solution.maxArea(height2) << endl;
    // expected output: 1
    vector<int> height3 = {4,3,2,1,4};
    cout << solution.maxArea(height3) << endl;
    // expected output: 16
    vector<int> height4 = {1,2,1};
    cout << solution.maxArea(height4) << endl;
    // expected output: 2
    return 0;
}