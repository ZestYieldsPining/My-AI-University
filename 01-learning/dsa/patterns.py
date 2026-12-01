"""大厂高频算法模板参考库与动手练习区。

说明：
- 前 4 个函数为已实现并附带完整单测的高频模板，供精读与复用。
- 后 2 个函数预留为你的亲手练习题（带清晰输入输出契约）。
"""

from collections import Counter


def two_sum(nums: list[int], target: int) -> tuple[int, int] | None:
    """哈希表模板：两数之和。

    时间复杂度：O(n)，空间复杂度：O(n)。
    """
    seen: dict[int, int] = {}
    for idx, value in enumerate(nums):
        complement = target - value
        if complement in seen:
            return seen[complement], idx
        seen[value] = idx
    return None


def length_of_longest_substring(s: str) -> int:
    """滑动窗口模板：无重复字符的最长子串。

    时间复杂度：O(n)，空间复杂度：O(min(n, 字符集大小))。
    """
    last_pos: dict[str, int] = {}
    left = 0
    best = 0

    for right, ch in enumerate(s):
        if ch in last_pos and last_pos[ch] >= left:
            left = last_pos[ch] + 1
        last_pos[ch] = right
        best = max(best, right - left + 1)
    return best


def is_valid_brackets(s: str) -> bool:
    """栈模板：有效的括号匹配。

    时间复杂度：O(n)，空间复杂度：O(n)。
    """
    pairs = {")": "(", "]": "[", "}": "{"}
    stack: list[str] = []

    for ch in s:
        if ch in pairs.values():
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
        else:
            return False
    return not stack


def binary_search_leftmost(nums: list[int], target: int) -> int:
    """二分左边界模板：在有序数组中寻找 target 首次出现的下标，不存在返回 -1。

    时间复杂度：O(log n)，空间复杂度：O(1)。
    """
    left, right = 0, len(nums) - 1
    ans = -1

    while left <= right:
        mid = left + (right - left) // 2
        if nums[mid] >= target:
            if nums[mid] == target:
                ans = mid
            right = mid - 1
        else:
            left = mid + 1
    return ans


def top_k_frequent(nums: list[int], k: int) -> list[int]:
    """练习 1（堆/桶排序）：返回出现频率最高的 k 个元素（按频率降序）。

    提示：可先使用 Counter(nums) 统计频次，再用 heapq.nlargest 或桶排序实现。
    """
    _ = Counter  # 保留导入提示，练习时可直接使用
    raise NotImplementedError("留给你亲手练习：完成后在 test_patterns.py 中补充断言")


def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    """练习 2（排序与贪心）：合并所有重叠区间，例如 [[1,3],[2,6],[8,10]] -> [[1,6],[8,10]]。

    提示：按区间起点 sorted(intervals, key=lambda x: x[0]) 排序后线性合并。
    """
    raise NotImplementedError("留给你亲手练习：完成后在 test_patterns.py 中补充断言")
