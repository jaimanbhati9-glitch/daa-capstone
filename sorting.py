"""
sorting.py - Sorting Algorithms for Parcel Prioritization
===========================================================
Implements Merge Sort, Quick Sort, and Heap Sort for comparing
parcel prioritization strategies. Parcels are sorted by deadline
(urgent-first) or by value (high-priority-first).
"""

import time
from typing import List, Callable, Tuple
from models import Parcel, PerformanceRecord


# ---------------------------------------------------------------------------
# Key extraction helpers
# ---------------------------------------------------------------------------

def by_deadline(p: Parcel):
    """Sort key: earliest deadline first."""
    return p.deadline


def by_value_desc(p: Parcel):
    """Sort key: highest value/priority first (negate for ascending sort)."""
    return -p.value


def by_value_per_weight(p: Parcel):
    """Sort key: highest value-to-weight ratio first."""
    return -(p.value / p.weight) if p.weight > 0 else float('-inf')


# ---------------------------------------------------------------------------
# Merge Sort
# ---------------------------------------------------------------------------

def merge_sort(arr: List[Parcel], key: Callable = by_deadline) -> List[Parcel]:
    """
    Merge Sort - O(n log n) guaranteed.
    Stable sort, good for deadline-based ordering.
    """
    if len(arr) <= 1:
        return arr[:]

    mid = len(arr) // 2
    left = merge_sort(arr[:mid], key)
    right = merge_sort(arr[mid:], key)

    return _merge(left, right, key)


def _merge(left: List[Parcel], right: List[Parcel], key: Callable) -> List[Parcel]:
    """Merge two sorted lists."""
    result = []
    i = j = 0

    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result


# ---------------------------------------------------------------------------
# Quick Sort
# ---------------------------------------------------------------------------

def quick_sort(arr: List[Parcel], key: Callable = by_deadline) -> List[Parcel]:
    """
    Quick Sort - O(n log n) average, O(n^2) worst case.
    Uses median-of-three pivot selection for better performance.
    """
    result = arr[:]
    _quick_sort_helper(result, 0, len(result) - 1, key)
    return result


def _quick_sort_helper(arr: List[Parcel], low: int, high: int, key: Callable):
    """Recursive quick sort with median-of-three pivot."""
    if low < high:
        pivot_idx = _partition(arr, low, high, key)
        _quick_sort_helper(arr, low, pivot_idx - 1, key)
        _quick_sort_helper(arr, pivot_idx + 1, high, key)


def _partition(arr: List[Parcel], low: int, high: int, key: Callable) -> int:
    """Partition using median-of-three pivot selection."""
    mid = (low + high) // 2
    # Median of three
    if key(arr[low]) > key(arr[mid]):
        arr[low], arr[mid] = arr[mid], arr[low]
    if key(arr[low]) > key(arr[high]):
        arr[low], arr[high] = arr[high], arr[low]
    if key(arr[mid]) > key(arr[high]):
        arr[mid], arr[high] = arr[high], arr[mid]
    # Use mid as pivot
    arr[mid], arr[high] = arr[high], arr[mid]
    pivot_key = key(arr[high])

    i = low - 1
    for j in range(low, high):
        if key(arr[j]) <= pivot_key:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


# ---------------------------------------------------------------------------
# Heap Sort
# ---------------------------------------------------------------------------

def heap_sort(arr: List[Parcel], key: Callable = by_deadline) -> List[Parcel]:
    """
    Heap Sort - O(n log n) guaranteed, in-place.
    Good for priority-based selection.
    """
    result = arr[:]
    n = len(result)

    # Build max heap
    for i in range(n // 2 - 1, -1, -1):
        _heapify(result, n, i, key)

    # Extract elements one by one
    for i in range(n - 1, 0, -1):
        result[0], result[i] = result[i], result[0]
        _heapify(result, i, 0, key)

    return result


def _heapify(arr: List[Parcel], n: int, i: int, key: Callable):
    """Heapify subtree rooted at index i."""
    largest = i
    left = 2 * i + 1
    right = 2 * i + 2

    if left < n and key(arr[left]) > key(arr[largest]):
        largest = left
    if right < n and key(arr[right]) > key(arr[largest]):
        largest = right

    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]
        _heapify(arr, n, largest, key)


# ---------------------------------------------------------------------------
# Timed wrapper for benchmarking
# ---------------------------------------------------------------------------

def timed_sort(sort_func: Callable, parcels: List[Parcel],
               key: Callable = by_deadline) -> Tuple[List[Parcel], PerformanceRecord]:
    """
    Run a sort function and record its runtime.
    Returns (sorted_list, performance_record).
    """
    start = time.perf_counter()
    result = sort_func(parcels, key)
    elapsed = time.perf_counter() - start

    record = PerformanceRecord(
        algorithm=sort_func.__name__,
        input_size=len(parcels),
        runtime_seconds=elapsed,
        extra_info={"key": key.__name__}
    )
    return result, record


# ---------------------------------------------------------------------------
# Demo / Test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Quick test with sample parcels
    test_parcels = [
        Parcel(1, "Electronics", 3.0, 90, 2, "A"),
        Parcel(2, "Books", 5.0, 40, 8, "B"),
        Parcel(3, "Medicine", 1.0, 100, 1, "C"),
        Parcel(4, "Clothing", 2.5, 30, 6, "D"),
        Parcel(5, "Food", 4.0, 70, 3, "E"),
    ]

    print("=== Sorting Algorithms Comparison ===\n")

    for sort_func in [merge_sort, quick_sort, heap_sort]:
        sorted_parcels, perf = timed_sort(sort_func, test_parcels, by_deadline)
        print(f"{sort_func.__name__}:")
        for p in sorted_parcels:
            print(f"  {p.name} (deadline={p.deadline}h, value={p.value})")
        print(f"  Runtime: {perf.runtime_seconds:.6f}s\n")

    print("--- Sorted by Value (descending) ---")
    sorted_by_val, _ = timed_sort(merge_sort, test_parcels, by_value_desc)
    for p in sorted_by_val:
        print(f"  {p.name} (value={p.value}, deadline={p.deadline}h)")

