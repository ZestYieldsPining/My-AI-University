"""dsa/patterns.py 的单元测试。"""

from pathlib import Path
import sys

DSA_DIR = str(Path(__file__).resolve().parent)
if DSA_DIR not in sys.path:
    sys.path.insert(0, DSA_DIR)

from patterns import (  # noqa: E402
    binary_search_leftmost,
    is_valid_brackets,
    length_of_longest_substring,
    two_sum,
)


def test_two_sum() -> None:
    assert two_sum([2, 7, 11, 15], 9) == (0, 1)
    assert two_sum([3, 3], 6) == (0, 1)
    assert two_sum([1, 2, 3], 10) is None


def test_length_of_longest_substring() -> None:
    assert length_of_longest_substring("abcabcbb") == 3
    assert length_of_longest_substring("bbbbb") == 1
    assert length_of_longest_substring("pwwkew") == 3
    assert length_of_longest_substring("") == 0


def test_is_valid_brackets() -> None:
    assert is_valid_brackets("()[]{}") is True
    assert is_valid_brackets("{[()]}") is True
    assert is_valid_brackets("(]") is False
    assert is_valid_brackets("([)]") is False
    assert is_valid_brackets("") is True


def test_binary_search_leftmost() -> None:
    assert binary_search_leftmost([1, 2, 2, 2, 5, 9], 2) == 1
    assert binary_search_leftmost([1, 2, 3], 4) == -1
    assert binary_search_leftmost([], 1) == -1
