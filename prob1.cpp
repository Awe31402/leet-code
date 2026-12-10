#include <iostream>
#include <vector>
#include <unordered_map>

using namespace std;

class Solution {
public:
    vector<int> twoSum(vector<int>& nums, int target) {
        unordered_map<int, int> numMap; // Map to store numbers and their indices
        for (int i = 0; i < nums.size(); ++i) {
            int complement = target - nums[i];
            
            bool complementExists = numMap.find(complement) != numMap.end();

            if (complementExists) {
                return {numMap[complement], i}; // Return indices of the two numbers
            }
            numMap[nums[i]] = i; // Store the number and its index
        }
        return {}; // Return empty vector if no solution is found
    }
};

void printVector(const vector<int>& vec) {
    for (int num : vec) {
        cout << num << " ";
    }
    cout << endl;
}

int main()
{
    vector<int> nums = {2, 7, 11, 15};
    int target = 9;
    
    Solution solution;
    vector<int> result = solution.twoSum(nums, target);
    printVector(result);

    nums = {3, 2, 4};
    target = 6;
    
    result = solution.twoSum(nums, target);
    printVector(result);

    return 0;
}