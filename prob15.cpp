#include <iostream>
#include <vector>
#include <unordered_map>

using namespace std;

class Solution {
public:
    void sort_array(vector<int>& nums) {
        int n = nums.size();
        for (int i = 0; i < n - 1; ++i) {
            for (int j = 0; j < n - i - 1; ++j) {
                if (nums[j] > nums[j + 1]) {
                    swap(nums[j], nums[j + 1]);
                }
            }
        }
    }

    unordered_map<int, int> build_number_map(const vector<int>& nums) {
        unordered_map<int, int> numberMap;
        for (int i = 0; i < nums.size(); ++i) {
            numberMap[nums[i]] = i;
        }
        return numberMap;
    }

    vector<vector<int>> threeSum(vector<int>& nums) {
        vector<vector<int>> result;
        sort_array(nums);
        unordered_map<int, int> numberMap = build_number_map(nums);

        for (int i = 0; i < nums.size(); ++i) {
            // 排序過了，相同的值會相鄰；第一個數跟上一輪一樣就跳過，不然會找出一樣的三元組
            if (i > 0 && nums[i] == nums[i - 1]) {
                continue;
            }
            for (int j = i + 1; j < nums.size(); ++j) {
                // 第二個數也一樣：同一個 i 底下，相同的 nums[j] 只試一次
                if (j > i + 1 && nums[j] == nums[j - 1]) {
                    continue;
                }
                int complement = - (nums[i] + nums[j]);
                if (numberMap.find(complement) != numberMap.end() && numberMap[complement] > j) {
                    result.push_back({nums[i], nums[j], complement});
                    // 不能 break：同一個 i 可能還有別組，例如 [-2,0,2] 和 [-2,1,1]
                }
            }
        }

        return result;
    }
};

int main(void)
{
    Solution solution;
    vector<int> nums1 = {-1, 0, 1, 2, -1, -4};
    vector<vector<int>> result1 = solution.threeSum(nums1);
    for (const auto& triplet : result1) {
        cout << "[";
        for (size_t i = 0; i < triplet.size(); ++i) {
            cout << triplet[i];
            if (i < triplet.size() - 1) {
                cout << ", ";
            }
        }
        cout << "]" << endl;
    }
    // expected output: [-1, -1, 2], [-1, 0, 1]
    cout << endl;
    vector<int> nums2 = {0, 0, 0, 0};
    vector<vector<int>> result2 = solution.threeSum(nums2);
    for (const auto& triplet : result2) {
        cout << "[";
        for (size_t i = 0; i < triplet.size(); ++i) {
            cout << triplet[i];
            if (i < triplet.size() - 1) {
                cout << ", ";
            }
        }
        cout << "]" << endl;
    }
    // expected output: [0, 0, 0]
    
    return 0;
}