"""
GenAI Acknowledgement:
This test module was developed with assistance from Generative AI acting in the
capacity of a design assistant and code reviewer, in compliance with
CSC-44102 academic integrity guidelines.

Automated unit tests for Merge Sort, Binary Search, and Linear Filter implementations (LO1).
"""

import unittest

from core.algorithms import binary_search, linear_search_filter, merge_sort


class TestAlgorithms(unittest.TestCase):
    def test_merge_sort_integers(self) -> None:
        data = [38, 27, 43, 3, 9, 82, 10]
        sorted_asc = merge_sort(data)
        self.assertEqual(sorted_asc, [3, 9, 10, 27, 38, 43, 82])

        sorted_desc = merge_sort(data, reverse=True)
        self.assertEqual(sorted_desc, [82, 43, 38, 27, 10, 9, 3])

    def test_merge_sort_edge_cases(self) -> None:
        # Empty list
        self.assertEqual(merge_sort([]), [])
        # Single element
        self.assertEqual(merge_sort([42]), [42])
        # Already sorted list
        self.assertEqual(merge_sort([1, 2, 3, 4]), [1, 2, 3, 4])
        # List with duplicate values
        self.assertEqual(merge_sort([5, 1, 5, 3, 1]), [1, 1, 3, 5, 5])

    def test_merge_sort_objects_with_key(self) -> None:
        records = [
            {"name": "Charlie", "age": 35},
            {"name": "Alice", "age": 28},
            {"name": "Bob", "age": 42},
        ]
        sorted_by_name = merge_sort(records, key=lambda x: x["name"])
        self.assertEqual(
            [r["name"] for r in sorted_by_name], ["Alice", "Bob", "Charlie"]
        )

        sorted_by_age = merge_sort(
            records, key=lambda x: x["age"], reverse=True
        )
        self.assertEqual([r["age"] for r in sorted_by_age], [42, 35, 28])

    def test_binary_search(self) -> None:
        sorted_arr = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]

        # Target at beginning
        self.assertEqual(binary_search(sorted_arr, 2), 0)
        # Target in middle
        self.assertEqual(binary_search(sorted_arr, 23), 5)
        # Target at end
        self.assertEqual(binary_search(sorted_arr, 91), 9)
        # Target missing (lower, middle, upper bounds)
        self.assertEqual(binary_search(sorted_arr, 1), -1)
        self.assertEqual(binary_search(sorted_arr, 20), -1)
        self.assertEqual(binary_search(sorted_arr, 100), -1)
        # Empty list
        self.assertEqual(binary_search([], 10), -1)

    def test_linear_search_filter(self) -> None:
        numbers = list(range(1, 11))
        evens = linear_search_filter(numbers, predicate=lambda x: x % 2 == 0)
        self.assertEqual(evens, [2, 4, 6, 8, 10])

        greater_than_seven = linear_search_filter(
            numbers, predicate=lambda x: x > 7
        )
        self.assertEqual(greater_than_seven, [8, 9, 10])


if __name__ == "__main__":
    unittest.main()
