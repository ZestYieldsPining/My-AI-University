# 数据结构与算法高频路线（大一新生零基础导学与实战手册）

> **给大一新生的定心丸**：大厂面试考的算法不是竞赛偏题怪题，85% 以上集中在 **6 个高频数据结构与固定套路**。你在大一上还没系统学《数据结构》课没关系，下面我们先用 5 分钟建立复杂度直觉，然后直接看穿 4 个经典套路。

---

## 一、5 分钟搞懂“时间复杂度 $O(\cdot)$”（为什么暴力双层循环会超时？）

写算法题提交到 OJ（如 LeetCode）时，服务器通常只给你 **1 秒钟**。Python 1 秒钟大约只能执行 **$10^7 \sim 10^8$（一千万到一亿）次**简单基本操作。

对照看下面这张数据规模表，你就知道为什么“能用哈希表就别写两层 `for`”：

| 数据规模 $n$ | $O(n^2)$ 暴力双层循环操作数 | 能否在 1 秒内跑完？ | 你必须想出的优化目标 |
| :--- | :--- | :--- | :--- |
| $n = 100$ | $10^4$（1 万次） | ✅ 轻松 | $O(n^2)$ 也能过 |
| $n = 10^4$ | $10^8$（1 亿次） | ⚠️ 危险边缘，Python 必超时 | 必须降到 $O(n \log n)$ 或 $O(n)$ |
| $n = 10^5$ | $10^{10}$（100 亿次） | ❌ **绝对超时（TLE）！** | 必须用 **$O(n \log n)$（排序/二分/堆）** 或 **$O(n)$（哈希/双指针/栈）** |

### 大一必避坑：Python 内置容器真实复杂度表
很多同学以为调一行 `x in my_list` 算 1 次操作，其实是隐藏的一整层循环！

| 操作写法 | 真实复杂度 | 工程避坑建议 |
| :--- | :--- | :--- |
| `my_list.append(x)` / `my_list.pop()` | **$O(1)$** | 列表当**栈**用，飞快！ |
| `my_list.pop(0)` / `my_list.insert(0, x)` | **$O(n)$** | 每次都要把后面所有元素往前挪一位！**当队列用必须换 `collections.deque`（`popleft()` 是 $O(1)$）** |
| `x in my_list` | **$O(n)$** | 要把列表从头扫到尾！ |
| `x in my_set` / `x in my_dict` | **$O(1)$** | **用空间换时间**的核心神器，查找几乎零耗时 |

---

## 二、精读 `patterns.py` 里的 4 个大厂高频母题（附干跑推演）

打开 [patterns.py](./patterns.py)，对照下面推演逐行看懂：

### 1. 哈希表：`two_sum`（两数之和）
- **痛点**：暴力枚举所有 `(i, j)` 要 $O(n^2)$。
- **核心思路（边走边记，空间换时间）**：遍历到当前数字 `value` 时，与其回头找所有人，不如直接问哈希表 `seen`：“我之前见过 `target - value` 吗？”查表只需 $O(1)$！
- **干跑示例**：`nums = [2, 7, 11, 15], target = 9`
  - `idx=0, value=2`：`9-2=7` 不在 `seen` → 记下 `seen[2] = 0`
  - `idx=1, value=7`：`9-7=2` 在 `seen` 里（下标 `0`）→ 立即返回 `(0, 1)`！

### 2. 滑动窗口：`length_of_longest_substring`（无重复字符的最长子串）
- **痛点**：枚举所有子串检查是否重复要 $O(n^2)$ 到 $O(n^3)$。
- **核心思路（双指针维护一个“合法窗口”）**：右指针 `right` 一直往右扩；如果新字符 `ch` 曾经出现过**且就在当前窗口里**（`last_pos[ch] >= left`），就把左边界 `left` 直接跳到旧位置的右边 `last_pos[ch] + 1`，瞬间恢复窗口合法性！
- **易错细节**：为什么必须写 `and last_pos[ch] >= left`？因为 `left` 只能向右走、**绝不能往回退**（之前已经被踢出窗口的更早重复字符不算数）。

### 3. 栈：`is_valid_brackets`（有效的括号）
- **核心思路**：后遇到的左括号必须先闭合（后进先出 LIFO）。遇到左括号入栈；遇到右括号时，如果栈空了或者栈顶不是配对的左括号，直接 `return False`；遍历结束后必须检查 `not stack`（防止多出未闭合的左括号如 `"((("`）。

### 4. 二分左边界：`binary_search_leftmost`（有序数组找首次出现位置）
- **核心细节**：
  1. 用 `mid = left + (right - left) // 2` 计算中点（虽然 Python 整数不会溢出，但在 C/Java 里直接写 `(left + right) // 2` 会在大数时溢出，大一就养成好习惯）。
  2. 当 `nums[mid] == target` 时**不要直接返回**！先记下候选答案 `ans = mid`，然后继续向左收缩 `right = mid - 1`，看看左边还有没有更早出现的 `target`。

---

## 三、6 大核心模块学习路径表

| 阶段 | 核心模块 | 本仓库代码 / 练习 | 大一目标题量 |
| :--- | :--- | :--- | :---: |
| **第 1 步** | 数组与哈希表 | `two_sum` + 练习 1 `top_k_frequent` | 10 题 |
| **第 2 步** | 双指针与滑动窗口 | `length_of_longest_substring` | 10 题 |
| **第 3 步** | 栈与队列 / 排序区间 | `is_valid_brackets` + 练习 2 `merge_intervals` | 10 题 |
| **第 4 步** | 二分查找 | `binary_search_leftmost` | 8 题 |
| **第 5 步** | 二叉树与图（BFS/DFS） | 大一下配合《数据结构》课展开 | 20 题 |
| **第 6 步** | 动态规划基础 | 爬楼梯 / 打家劫舍 / 背包基础 | 15 题 |

---

## 四、留给你亲手实现的两道练习题（手把手提示）

打开 [patterns.py](./patterns.py) 末尾的 2 个 `NotImplementedError` 函数：

### 练习 1：`top_k_frequent(nums: list[int], k: int) -> list[int]`（前 K 个高频元素）
- **分步提示**：
  1. 用 `counts = Counter(nums)` 一行统计每个数字出现了几次（例如 `{1: 3, 2: 2, 3: 1}`）。
  2. 使用标准库 `import heapq`，调用 `heapq.nlargest(k, counts.keys(), key=counts.get)`（或者用 `sorted(counts.keys(), key=lambda x: counts[x], reverse=True)[:k]` 先写通再优化成堆！）。
- **验证断言（完成后加到 [test_patterns.py](./test_patterns.py)）**：
  ```python
  assert top_k_frequent([1, 1, 1, 2, 2, 3], 2) == [1, 2]
  assert top_k_frequent([1], 1) == [1]
  ```

### 练习 2：`merge_intervals(intervals: list[list[int]]) -> list[list[int]]`（合并区间）
- **分步提示**：
  1. 先处理空列表边界：`if not intervals: return []`。
  2. 按每个区间的左端点排序：`ordered = sorted(intervals, key=lambda item: item[0])`。
  3. 建结果列表 `merged = [ordered[0][:]]`（注意复制一份避免修改原输入）。
  4. 从第 2 个区间遍历 `start, end in ordered[1:]`：如果 `start <= merged[-1][1]`（说明重叠了！），就把上一个区间的右端点拉大 `merged[-1][1] = max(merged[-1][1], end)`；否则互不重叠，直接 `merged.append([start, end])`。
- **验证命令**：
  ```powershell
  .\.venv\Scripts\python.exe -m pytest -v 01-learning/dsa/test_patterns.py
  ```
