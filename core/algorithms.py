"""
GenAI Acknowledgement:
This module was developed with assistance from Generative AI acting in the
capacity of a design assistant and code reviewer, in compliance with
CSC-44102 academic integrity guidelines.

Algorithmic implementations for searching and sorting in the Police Firearms
Issuing System, satisfying Learning Outcome 1 (LO1).
"""

from typing import Any, Callable, List, Optional, TypeVar

T = TypeVar("T")


def merge_sort(
    items: List[T],
    key: Optional[Callable[[T], Any]] = None,
    reverse: bool = False,
) -> List[T]:
    """
    Sorts a sequence using the Divide-and-Conquer Merge Sort algorithm.

    Theoretical Algorithmic Analysis:
    ---------------------------------
    - Time Complexity:
        * Best Case:    O(n log n)
        * Average Case: O(n log n)
        * Worst Case:   O(n log n)
      Unlike Quicksort, Merge Sort guarantees O(n log n) even when input is
      already sorted or contains pathological key distributions.
    - Space Complexity:
        * Auxiliary Space: O(n) required for sub-array merging buffers.
    - Stability:
        * Stable. Retains relative positioning of records with identical keys.

    Parameters:
        items: List of elements to sort.
        key: Function to extract comparison key (defaults to identity).
        reverse: If True, elements are sorted in descending order.

    Returns:
        A new sorted list of elements.
    """
    if len(items) <= 1:
        return list(items)

    key_fn = key if key is not None else (lambda x: x)

    mid = len(items) // 2
    left_half = merge_sort(items[:mid], key=key_fn, reverse=reverse)
    right_half = merge_sort(items[mid:], key=key_fn, reverse=reverse)

    return _merge(left_half, right_half, key_fn=key_fn, reverse=reverse)


def _merge(
    left: List[T],
    right: List[T],
    key_fn: Callable[[T], Any],
    reverse: bool,
) -> List[T]:
    """Helper subroutine to merge two sorted sub-lists."""
    merged: List[T] = []
    i = j = 0

    while i < len(left) and j < len(right):
        left_val = key_fn(left[i])
        right_val = key_fn(right[j])

        # For ascending: take left if left <= right
        # For descending: take left if left >= right
        take_left = (
            (left_val >= right_val) if reverse else (left_val <= right_val)
        )

        if take_left:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    # Append any remaining elements
    if i < len(left):
        merged.extend(left[i:])
    if j < len(right):
        merged.extend(right[j:])

    return merged


def binary_search(
    sorted_items: List[T],
    target: Any,
    key: Optional[Callable[[T], Any]] = None,
) -> int:
    """
    Performs an iterative Binary Search on an ascendingly sorted list.

    Theoretical Algorithmic Analysis:
    ---------------------------------
    - Time Complexity:
        * Best Case:    O(1) (target located at initial midpoint)
        * Average Case: O(log n)
        * Worst Case:   O(log n)
    - Space Complexity:
        * O(1) auxiliary space (iterative pointers low, mid, high).

    Parameters:
        sorted_items: List of elements pre-sorted in ascending order.
        target: The key value to search for.
        key: Function to extract the comparison key from each element.

    Returns:
        Index of the matching element if found; otherwise -1.
    """
    key_fn = key if key is not None else (lambda x: x)

    low = 0
    high = len(sorted_items) - 1

    while low <= high:
        mid = (low + high) // 2
        mid_val = key_fn(sorted_items[mid])

        if mid_val == target:
            return mid
        elif mid_val < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1


def linear_search_filter(
    items: List[T],
    predicate: Callable[[T], bool],
) -> List[T]:
    """
    Linear filtering scan matching elements that satisfy a predicate.

    Theoretical Algorithmic Analysis:
    ---------------------------------
    - Time Complexity:  O(n) linear scan through all records.
    - Space Complexity: O(k) where k <= n elements match the predicate.

    Parameters:
        items: List of elements to scan.
        predicate: Callable returning True for matching items.

    Returns:
        List of all items satisfying the predicate.
    """
    matches: List[T] = []
    for item in items:
        if predicate(item):
            matches.append(item)
    return matches
