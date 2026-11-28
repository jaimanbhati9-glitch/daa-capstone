"""
knapsack.py - 0/1 Knapsack via Dynamic Programming
=====================================================
Determines the optimal set of parcels for one delivery trip
given a vehicle's weight capacity. Maximises total priority value.
"""

import time
from typing import List, Tuple
from models import Parcel, KnapsackResult, PerformanceRecord


def knapsack_01(parcels: List[Parcel], capacity: float,
                weight_scale: int = 10) -> KnapsackResult:
    """
    0/1 Knapsack using bottom-up Dynamic Programming.

    Since weights can be floating point, we scale them to integers.
    weight_scale: multiply weights by this factor for integer granularity.
                  10 means 0.1 kg precision.

    Time Complexity  : O(n * W)  where W = capacity * weight_scale
    Space Complexity : O(n * W)

    Returns a KnapsackResult with selected parcels, totals, and DP table.
    """
    n = len(parcels)
    W = int(capacity * weight_scale)

    # Scale parcel weights to integers
    int_weights = [int(p.weight * weight_scale) for p in parcels]

    # DP table: dp[i][w] = max value using first i items with capacity w
    dp = [[0] * (W + 1) for _ in range(n + 1)]

    # Fill DP table
    for i in range(1, n + 1):
        for w in range(W + 1):
            # Don't take item i
            dp[i][w] = dp[i - 1][w]
            # Take item i if it fits
            if int_weights[i - 1] <= w:
                val_with = dp[i - 1][w - int_weights[i - 1]] + parcels[i - 1].value
                dp[i][w] = max(dp[i][w], val_with)

    # Backtrack to find selected items
    selected = []
    w = W
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected.append(parcels[i - 1])
            w -= int_weights[i - 1]

    selected.reverse()  # Maintain original order

    total_weight = sum(p.weight for p in selected)
    total_value = dp[n][W]

    # Store a compact version of the DP table (last few rows) for evidence
    dp_evidence = []
    display_rows = min(n + 1, 12)  # Show at most 12 rows
    display_cols = min(W + 1, 25)  # Show at most 25 columns
    for i in range(display_rows):
        dp_evidence.append(dp[i][:display_cols])

    return KnapsackResult(
        selected_parcels=selected,
        total_weight=total_weight,
        total_value=total_value,
        capacity=capacity,
        dp_table=dp_evidence
    )


def knapsack_greedy(parcels: List[Parcel], capacity: float) -> KnapsackResult:
    """
    Greedy approximation: sort by value/weight ratio, pick greedily.
    Used as a comparison baseline for the DP approach.

    Time Complexity: O(n log n)
    """
    # Sort by value-to-weight ratio (descending)
    sorted_parcels = sorted(parcels, key=lambda p: p.value / p.weight
                            if p.weight > 0 else float('inf'), reverse=True)

    selected = []
    remaining_capacity = capacity

    for p in sorted_parcels:
        if p.weight <= remaining_capacity:
            selected.append(p)
            remaining_capacity -= p.weight

    total_weight = sum(p.weight for p in selected)
    total_value = sum(p.value for p in selected)

    return KnapsackResult(
        selected_parcels=selected,
        total_weight=total_weight,
        total_value=total_value,
        capacity=capacity,
        dp_table=None
    )


def timed_knapsack(parcels: List[Parcel], capacity: float,
                   method: str = "dp") -> Tuple[KnapsackResult, PerformanceRecord]:
    """
    Run knapsack and record runtime.
    method: "dp" for dynamic programming, "greedy" for greedy approach.
    """
    start = time.perf_counter()
    if method == "dp":
        result = knapsack_01(parcels, capacity)
    else:
        result = knapsack_greedy(parcels, capacity)
    elapsed = time.perf_counter() - start

    record = PerformanceRecord(
        algorithm=f"knapsack_{method}",
        input_size=len(parcels),
        runtime_seconds=elapsed,
        extra_info={"capacity": capacity, "method": method}
    )
    return result, record


def print_dp_table(result: KnapsackResult, parcels: List[Parcel]):
    """Print a formatted view of the DP table for demonstration."""
    if result.dp_table is None:
        print("No DP table available (greedy method used).")
        return

    print("\n=== DP Table (partial view) ===")
    print(f"Rows = items (0..n), Columns = capacity (0..W)\n")

    # Header row
    header = "Item\\Cap |"
    for w in range(len(result.dp_table[0])):
        header += f" {w:3d}"
    print(header)
    print("-" * len(header))

    for i, row in enumerate(result.dp_table):
        if i == 0:
            label = "  (none)"
        elif i - 1 < len(parcels):
            label = f"  {parcels[i-1].name[:7]:>7s}"
        else:
            label = f"  item{i}"
        line = f"{label} |"
        for val in row:
            line += f" {val:3d}"
        print(line)

    if len(result.dp_table) < len(parcels) + 1:
        print(f"  ... ({len(parcels) + 1 - len(result.dp_table)} more rows)")


# ---------------------------------------------------------------------------
# Demo / Test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    test_parcels = [
        Parcel(1, "Electronics", 3.0, 90, 2, "A"),
        Parcel(2, "Books", 5.0, 40, 8, "B"),
        Parcel(3, "Medicine", 1.0, 100, 1, "C"),
        Parcel(4, "Clothing", 2.5, 30, 6, "D"),
        Parcel(5, "Food", 4.0, 70, 3, "E"),
    ]
    capacity = 8.0  # kg

    print("=== 0/1 Knapsack - Optimal Parcel Selection ===\n")
    print(f"Available Parcels ({len(test_parcels)}):")
    for p in test_parcels:
        ratio = p.value / p.weight
        print(f"  {p.name}: weight={p.weight}kg, value={p.value}, ratio={ratio:.1f}")

    # DP solution
    dp_result, dp_perf = timed_knapsack(test_parcels, capacity, "dp")
    print(f"\n{dp_result.summary()}")
    print_dp_table(dp_result, test_parcels)
    print(f"\nDP Runtime: {dp_perf.runtime_seconds:.6f}s")

    # Greedy solution
    greedy_result, greedy_perf = timed_knapsack(test_parcels, capacity, "greedy")
    print(f"\n--- Greedy Comparison ---")
    print(f"{greedy_result.summary()}")
    print(f"Greedy Runtime: {greedy_perf.runtime_seconds:.6f}s")

    # Compare
    print(f"\n--- Comparison ---")
    print(f"DP Value    : {dp_result.total_value}")
    print(f"Greedy Value: {greedy_result.total_value}")
    if dp_result.total_value > greedy_result.total_value:
        improvement = ((dp_result.total_value - greedy_result.total_value)
                       / greedy_result.total_value * 100)
        print(f"DP is {improvement:.1f}% better than Greedy")
    else:
        print("Greedy achieved optimal (or near-optimal) solution")

