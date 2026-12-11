#include <iostream>
#include <vector>
#include <climits>
#include <algorithm>

using namespace std;

class Solution {
public:
    int threeSumClosestBruteForce(vector<int>& nums, int target) {
        //brute force
        int diff = INT_MAX;

        for (int i = 0; i < nums.size(); ++i) {
            for (int j = i + 1; j < nums.size(); ++j) {
                for (int k = j + 1; k < nums.size(); ++k) {
                    int sum = nums[i] + nums[j] + nums[k];
                    if (abs(sum - target) < abs(diff)) {
                        diff = sum - target;
                    }
                }
            }
        }
        return target + diff;
    }

    int threeSumClosest(vector<int>& nums, int target) {
        sort(nums.begin(), nums.end());
        int diff = INT_MAX;

        for (int i = 0; i < nums.size(); i++) {
            int left = i + 1;
            int right = nums.size() - 1;
            
            while (left < right) {
                int sum = nums[i] + nums[left] + nums[right];
                if (abs(sum - target) < abs(diff))
                    diff = sum - target;

                // sum is too small 
                if (sum < target) 
                    left++;
                // sum is too large
                else if (sum > target) 
                    right--;
                else 
                    return sum;
            }
        }

        return diff + target;
    }
};

int main(void)
{
    Solution solution;
    vector<int> nums1 = {-1, 2, 1, -4};
    cout << solution.threeSumClosest(nums1, 1) << endl;
    // expected output: 2

    vector<int> nums2 = {1, 1, 1, 1};
    cout << solution.threeSumClosest(nums2, 3) << endl;
    // expected output: 3

    vector<int> nums3 = {4,0,5,-5,3,3,0,-4,-5};
    cout << solution.threeSumClosest(nums3, -2) << endl;
    // expected output: -2
    return 0;
}