"""
main.py - Integrated Courier Delivery Optimization System
============================================================
Combines parcel sorting, knapsack optimization, shortest-path
routing, and TSP delivery planning into a unified pipeline.

Usage:
    python main.py                  # Run with default sample data
    python main.py --benchmark      # Run performance benchmarks
    python main.py --large          # Run with larger dataset
"""

import sys
import os
import csv
import time
from typing import List

from models import Parcel, PerformanceRecord
from sorting import merge_sort, quick_sort, heap_sort, by_deadline, by_value_desc, timed_sort
from knapsack import knapsack_01, timed_knapsack, print_dp_table
from graph import DeliveryGraph, load_graph_from_csv, dijkstra, reconstruct_path, timed_dijkstra
from tsp import nearest_neighbor_tsp, timed_tsp
from performance import run_all_benchmarks


# ===========================================================================
# Data Loading
# ===========================================================================

def load_parcels_from_csv(filepath: str) -> List[Parcel]:
    """Load parcels from a CSV file."""
    parcels = []
    with open(filepath, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            parcels.append(Parcel(
                id=int(row['id']),
                name=row['name'].strip(),
                weight=float(row['weight']),
                value=int(row['value']),
                deadline=int(row['deadline']),
                destination=row['destination'].strip()
            ))
    return parcels


# ===========================================================================
# PHASE 1: Display Problem Design
# ===========================================================================

def phase1_design():
    """Phase 1: Show the problem design and algorithm selection."""
    print("=" * 70)
    print("  PHASE 1: COURIER PROBLEM DESIGN AND PLANNING")
    print("=" * 70)
    print("""
    PROBLEM: Optimize a courier delivery service that must:
      1. Prioritize parcels by urgency/value
      2. Select the best subset of parcels for a delivery trip
      3. Find shortest paths between delivery locations
      4. Plan an optimal delivery route visiting all stops

    PARCEL ATTRIBUTES:
      - ID, Name, Weight (kg), Priority Value, Deadline (hours), Destination

    GRAPH FORMAT:
      - Undirected weighted graph
      - Nodes  = Warehouse + Customer locations
      - Edges  = Roads with distances (km)
      - Stored as adjacency list for efficient Dijkstra traversal

    ALGORITHMS SELECTED:
      ┌─────────────────┬──────────────────────────┬──────────────┐
      │ Step            │ Algorithm                │ Complexity   │
      ├─────────────────┼──────────────────────────┼──────────────┤
      │ 1. Sort parcels │ Merge Sort               │ O(n log n)   │
      │ 2. Select items │ 0/1 Knapsack (DP)        │ O(n × W)     │
      │ 3. Shortest path│ Dijkstra's Algorithm     │ O((V+E)logV) │
      │ 4. Route plan   │ Nearest-Neighbor TSP     │ O(D² × V)    │
      │    + improve    │ 2-opt Local Search        │ O(D³)        │
      └─────────────────┴──────────────────────────┴──────────────┘

    PIPELINE FLOW:
      Raw Parcels
        → [Merge Sort by deadline]
        → Sorted Parcels
        → [0/1 Knapsack DP with vehicle capacity]
        → Selected Parcels for Trip
        → [Extract unique destinations]
        → [Dijkstra's for shortest paths]
        → [Nearest-Neighbor TSP + 2-opt]
        → Optimized Delivery Route
    """)


# ===========================================================================
# PHASE 2: Sort and Select Parcels
# ===========================================================================

def phase2_sort_and_select(parcels: List[Parcel], capacity: float):
    """Phase 2: Sort parcels and apply knapsack optimization."""
    print("\n" + "=" * 70)
    print("  PHASE 2: PACKAGE PRIORITIZATION AND BOX FILLING")
    print("=" * 70)

    records = []

    # --- Step 2a: Sort Parcels ---
    print("\n--- Step 2a: Parcel Sorting (by Deadline - Urgent First) ---\n")
    print(f"{'ID':>3} {'Name':<20} {'Weight':>7} {'Value':>6} {'Deadline':>9} {'Dest':<12}")
    print("-" * 65)
    for p in parcels:
        print(f"{p.id:>3} {p.name:<20} {p.weight:>6.1f}kg {p.value:>6} {p.deadline:>7}h   {p.destination:<12}")

    sorted_parcels, sort_record = timed_sort(merge_sort, parcels, by_deadline)
    records.append(sort_record)

    print(f"\nAfter Merge Sort (by deadline):")
    print(f"{'ID':>3} {'Name':<20} {'Weight':>7} {'Value':>6} {'Deadline':>9} {'Dest':<12}")
    print("-" * 65)
    for p in sorted_parcels:
        print(f"{p.id:>3} {p.name:<20} {p.weight:>6.1f}kg {p.value:>6} {p.deadline:>7}h   {p.destination:<12}")
    print(f"\nSort Runtime: {sort_record.runtime_seconds:.6f}s")

    # Compare all sorting algorithms
    print("\n--- Sorting Algorithm Comparison ---")
    for func in [merge_sort, quick_sort, heap_sort]:
        _, rec = timed_sort(func, parcels, by_deadline)
        records.append(rec)
        print(f"  {func.__name__:<12}: {rec.runtime_seconds:.6f}s")

    # --- Step 2b: Knapsack Optimization ---
    print(f"\n--- Step 2b: Knapsack Optimization ---")
    print(f"Vehicle Capacity: {capacity} kg")
    print(f"Total Parcels Available: {len(sorted_parcels)}")
    total_weight = sum(p.weight for p in sorted_parcels)
    print(f"Total Weight of All Parcels: {total_weight:.1f} kg")

    knapsack_result, ks_record = timed_knapsack(sorted_parcels, capacity, "dp")
    records.append(ks_record)

    print(f"\n{knapsack_result.summary()}")
    print_dp_table(knapsack_result, sorted_parcels)
    print(f"\nKnapsack DP Runtime: {ks_record.runtime_seconds:.6f}s")

    # Greedy comparison
    greedy_result, gr_record = timed_knapsack(sorted_parcels, capacity, "greedy")
    records.append(gr_record)
    print(f"\n--- Greedy Comparison ---")
    print(f"Greedy Value: {greedy_result.total_value} | DP Value: {knapsack_result.total_value}")
    if knapsack_result.total_value > greedy_result.total_value:
        diff = knapsack_result.total_value - greedy_result.total_value
        print(f"DP found {diff} more value than Greedy ({diff/greedy_result.total_value*100:.1f}% better)")

    return knapsack_result.selected_parcels, records


# ===========================================================================
# PHASE 3: Route Planning
# ===========================================================================

def phase3_route_planning(graph: DeliveryGraph, selected_parcels: List[Parcel],
                          warehouse: str = "Warehouse"):
    """Phase 3: Build graph, run Dijkstra, plan delivery route with TSP."""
    print("\n" + "=" * 70)
    print("  PHASE 3: ROUTE MAKER AND GRAPH PROCESSING")
    print("=" * 70)

    records = []

    # --- Step 3a: Display Graph ---
    print("\n--- Step 3a: Delivery Network Graph ---")
    graph.display()

    # Adjacency matrix view
    matrix, labels = graph.to_adjacency_matrix()
    print(f"\nAdjacency Matrix (distances in km):")
    header = f"{'':>12}" + "".join(f"{l[:8]:>9}" for l in labels)
    print(header)
    print("-" * len(header))
    for i, label in enumerate(labels):
        row = f"{label[:11]:>12}"
        for j in range(len(labels)):
            val = matrix[i][j]
            if val == float('inf'):
                row += f"{'∞':>9}"
            else:
                row += f"{val:>9.1f}"
        print(row)

    # --- Step 3b: Dijkstra's Shortest Paths ---
    print(f"\n--- Step 3b: Dijkstra's Algorithm (from {warehouse}) ---\n")
    distances, previous, dijk_record = timed_dijkstra(graph, warehouse)
    records.append(dijk_record)

    print(f"{'Destination':<15} {'Distance':>10} {'Shortest Path'}")
    print("-" * 65)
    for node in sorted(graph.nodes):
        dist = distances[node]
        path = reconstruct_path(previous, warehouse, node)
        path_str = " -> ".join(path) if path else "No path"
        print(f"{node:<15} {dist:>9.1f} km   {path_str}")
    print(f"\nDijkstra Runtime: {dijk_record.runtime_seconds:.6f}s")

    # --- Step 3c: TSP Route Planning ---
    destinations = list(set(p.destination for p in selected_parcels))
    print(f"\n--- Step 3c: TSP Delivery Route ---")
    print(f"Destinations to visit: {', '.join(sorted(destinations))}")
    print(f"Number of stops: {len(destinations)}")

    route_result, tsp_record = timed_tsp(graph, warehouse, destinations, improve=True)
    records.append(tsp_record)

    print(f"\n{route_result.summary()}")
    print(f"\nTSP Runtime: {tsp_record.runtime_seconds:.6f}s")

    # Also show NN-only for comparison
    nn_result, nn_record = timed_tsp(graph, warehouse, destinations, improve=False)
    records.append(nn_record)
    if nn_result.total_distance > route_result.total_distance:
        improvement = ((nn_result.total_distance - route_result.total_distance)
                       / nn_result.total_distance * 100)
        print(f"\n2-opt improved route by {improvement:.1f}% "
              f"(NN: {nn_result.total_distance:.1f} km → "
              f"Optimized: {route_result.total_distance:.1f} km)")

    return route_result, records


# ===========================================================================
# PHASE 4: Performance Testing
# ===========================================================================

def phase4_performance(output_dir: str = "output"):
    """Phase 4: Run benchmarks and generate charts."""
    print("\n" + "=" * 70)
    print("  PHASE 4: PERFORMANCE TESTING AND OPTIMIZATION")
    print("=" * 70)

    return run_all_benchmarks(output_dir)


# ===========================================================================
# Main Pipeline
# ===========================================================================

def run_pipeline(parcel_file: str = None, graph_file: str = None,
                 capacity: float = 25.0, run_benchmarks: bool = True):
    """Run the complete delivery optimization pipeline."""

    overall_start = time.perf_counter()

    # -----------------------------------------------------------------------
    # Phase 1: Design
    # -----------------------------------------------------------------------
    phase1_design()

    # -----------------------------------------------------------------------
    # Load Data
    # -----------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("  DATA LOADING")
    print("=" * 70)

    if parcel_file and os.path.exists(parcel_file):
        parcels = load_parcels_from_csv(parcel_file)
        print(f"\nLoaded {len(parcels)} parcels from {parcel_file}")
    else:
        # Use default small dataset
        parcel_file = os.path.join("datasets", "small_parcels.csv")
        if os.path.exists(parcel_file):
            parcels = load_parcels_from_csv(parcel_file)
            print(f"\nLoaded {len(parcels)} parcels from {parcel_file}")
        else:
            parcels = _default_parcels()
            print(f"\nUsing {len(parcels)} built-in sample parcels")

    if graph_file and os.path.exists(graph_file):
        graph = load_graph_from_csv(graph_file)
        print(f"Loaded graph from {graph_file}: {graph}")
    else:
        graph_file = os.path.join("datasets", "small_graph.csv")
        if os.path.exists(graph_file):
            graph = load_graph_from_csv(graph_file)
            print(f"Loaded graph from {graph_file}: {graph}")
        else:
            from graph import build_sample_graph
            graph = build_sample_graph()
            print(f"Using built-in sample graph: {graph}")

    # -----------------------------------------------------------------------
    # Phase 2: Sort & Select
    # -----------------------------------------------------------------------
    selected_parcels, phase2_records = phase2_sort_and_select(parcels, capacity)

    # -----------------------------------------------------------------------
    # Phase 3: Route Planning
    # -----------------------------------------------------------------------
    route_result, phase3_records = phase3_route_planning(graph, selected_parcels)

    # -----------------------------------------------------------------------
    # Phase 4: Performance Testing
    # -----------------------------------------------------------------------
    if run_benchmarks:
        phase4_performance()

    # -----------------------------------------------------------------------
    # Phase 5: Summary
    # -----------------------------------------------------------------------
    overall_time = time.perf_counter() - overall_start

    print("\n" + "=" * 70)
    print("  PHASE 5: FINAL SUMMARY")
    print("=" * 70)
    print(f"""
    ┌──────────────────────────────────────────────────┐
    │          DELIVERY OPTIMIZATION RESULTS           │
    ├──────────────────────────────────────────────────┤
    │ Parcels Available    : {len(parcels):<24}│
    │ Parcels Selected     : {len(selected_parcels):<24}│
    │ Total Value Loaded   : {sum(p.value for p in selected_parcels):<24}│
    │ Total Weight Loaded  : {sum(p.weight for p in selected_parcels):.1f} kg{'':<19}│
    │ Vehicle Capacity     : {capacity:.1f} kg{'':<19}│
    │ Delivery Stops       : {len(route_result.route) - 2:<24}│
    │ Total Route Distance : {route_result.total_distance:.1f} km{'':<18}│
    │ Total Pipeline Time  : {overall_time:.3f}s{'':<20}│
    └──────────────────────────────────────────────────┘
    """)

    # Timing breakdown
    print("    Pipeline Step Timings:")
    all_records = phase2_records + phase3_records
    for rec in all_records:
        print(f"      {rec.algorithm:<25}: {rec.runtime_seconds:.6f}s")

    print(f"\n    Total execution time: {overall_time:.3f}s")
    print("\n    Output files saved to: output/")
    print("=" * 70)


def _default_parcels() -> List[Parcel]:
    """Fallback parcels if no CSV file is found."""
    return [
        Parcel(1, "Laptop", 3.5, 95, 2, "Customer_A"),
        Parcel(2, "Textbooks", 6.0, 40, 8, "Customer_B"),
        Parcel(3, "Insulin Kit", 1.0, 100, 1, "Customer_C"),
        Parcel(4, "Winter Jacket", 2.5, 35, 6, "Customer_D"),
        Parcel(5, "Fresh Groceries", 4.0, 75, 3, "Customer_E"),
        Parcel(6, "Birthday Gift", 1.5, 50, 4, "Customer_F"),
        Parcel(7, "Office Chair", 12.0, 60, 12, "Customer_G"),
        Parcel(8, "Phone Charger", 0.3, 20, 5, "Customer_A"),
        Parcel(9, "Lab Equipment", 8.0, 85, 2, "Customer_C"),
        Parcel(10, "Board Games", 3.0, 30, 10, "Customer_E"),
    ]


# ===========================================================================
# Entry Point
# ===========================================================================

if __name__ == "__main__":
    args = sys.argv[1:]

    if "--benchmark" in args:
        # Run only benchmarks
        run_all_benchmarks()
    elif "--medium" in args:
        # Run with medium dataset
        run_pipeline(
            parcel_file=os.path.join("datasets", "medium_parcels.csv"),
            graph_file=os.path.join("datasets", "medium_graph.csv"),
            capacity=35.0,
            run_benchmarks=True
        )
    elif "--large" in args:
        # Run with larger dataset
        run_pipeline(
            parcel_file=os.path.join("datasets", "large_parcels.csv"),
            graph_file=os.path.join("datasets", "large_graph.csv"),
            capacity=50.0,
            run_benchmarks=True
        )
    else:
        # Default: small dataset
        run_pipeline(
            parcel_file=os.path.join("datasets", "small_parcels.csv"),
            graph_file=os.path.join("datasets", "small_graph.csv"),
            capacity=25.0,
            run_benchmarks=True
        )

