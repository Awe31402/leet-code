#include <iostream>
using namespace std;

class ListNode {
public:
    int val;
    ListNode* next;
    ListNode(int x) : val(x), next(nullptr) {}
};


class Solution {
public:
    int nodeToDight(ListNode* node) {
        if (node == nullptr) {
            return 0;
        }
        return node->val;
    }

    ListNode* nextNode(ListNode* node) {
        if (node == nullptr) {
            return nullptr;
        }
        return node->next;
    }

    ListNode* appendNode(ListNode* head, int val) {
        ListNode* newNode = new ListNode(val);
        if (head != nullptr) {
            head->next = newNode;
        }
        return newNode;
    }

    ListNode* addTwoNumbers(ListNode* l1, ListNode* l2) {
        ListNode* num1 = l1;
        ListNode* num2 = l2;
        ListNode* nodeToAppend = nullptr;
        ListNode* returnHead = nullptr;

        int carry = 0;
        while (num1 || num2 || carry) {
            int sum = nodeToDight(num1) + nodeToDight(num2) + carry;
            carry = sum / 10;
            sum %= 10;

            num1 = nextNode(num1);
            num2 = nextNode(num2);
            
            if (nodeToAppend == nullptr) {
                returnHead = nodeToAppend = appendNode(nullptr, sum);
            } else {
                nodeToAppend = appendNode(nodeToAppend, sum);
            }
        }
        return returnHead;
    }
};

int main(void)
{
    ListNode* l1 = new ListNode(2);
    l1->next = new ListNode(4);
    l1->next->next = new ListNode(3);

    ListNode* l2 = new ListNode(5);
    l2->next = new ListNode(6);
    l2->next->next = new ListNode(4);

    Solution solution;
    ListNode* result = solution.addTwoNumbers(l1, l2);

    while (result) {
        cout << result->val << " ";
        result = result->next;
    }
    cout << endl;

    return 0;
}