"""
performance.py - Performance Testing and Benchmarking
========================================================
Tests sorting, knapsack, Dijkstra, and TSP with varying
input sizes and generates runtime comparison charts.
"""

import time
import random
import os
import csv
from typing import List, Dict

from models import Parcel, PerformanceRecord
from sorting import merge_sort, quick_sort, heap_sort, by_deadline, timed_sort
from knapsack import knapsack_01, knapsack_greedy, timed_knapsack
from graph import DeliveryGraph, dijkstra, timed_dijkstra
from tsp import nearest_neighbor_tsp, timed_tsp

# Try importing matplotlib; fall back to text-based charts
try:
    import matplotlib
    matplotlib.use('Agg')  # Non-interactive backend
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
    print("[Warning] matplotlib not found. Charts will be text-based.")


# ---------------------------------------------------------------------------
# Data Generators
# ---------------------------------------------------------------------------

def generate_parcels(n: int, seed: int = 42) -> List[Parcel]:
    """Generate n random parcels for testing."""
    rng = random.Random(seed)
    names = ["Electronics", "Books", "Medicine", "Clothing", "Food",
             "Toys", "Tools", "Cosmetics", "Sports", "Furniture",
             "Jewelry", "Appliance", "Stationery", "Garden", "Pet"]
    destinations = [f"C_{i}" for i in range(max(5, n // 5))]

    parcels = []
    for i in range(n):
        parcels.append(Parcel(
            id=i + 1,
            name=f"{rng.choice(names)}_{i+1}",
            weight=round(rng.uniform(0.5, 15.0), 1),
            value=rng.randint(10, 200),
            deadline=rng.randint(1, 48),
            destination=rng.choice(destinations)
        ))
    return parcels


def generate_graph(num_nodes: int, density: float = 0.4,
                   seed: int = 42) -> DeliveryGraph:
    """
    Generate a random connected graph with num_nodes nodes.
    density: probability of edge between any two nodes (0-1).
    """
    rng = random.Random(seed)
    graph = DeliveryGraph()

    nodes = ["Warehouse"] + [f"C_{i}" for i in range(num_nodes - 1)]
    for node in nodes:
        graph.add_node(node)

    # Ensure connectivity: create a spanning tree first
    shuffled = nodes[1:]
    rng.shuffle(shuffled)
    for i, node in enumerate(shuffled):
        parent = nodes[0] if i == 0 else rng.choice(nodes[:i+1])
        weight = round(rng.uniform(3, 30), 1)
        graph.add_edge(parent, node, weight)

    # Add extra edges based on density
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if graph.get_edge_weight(nodes[i], nodes[j]) is None:
                if rng.random() < density:
                    weight = round(rng.uniform(3, 30), 1)
                    graph.add_edge(nodes[i], nodes[j], weight)

    return graph


# ---------------------------------------------------------------------------
# Benchmark Functions
# ---------------------------------------------------------------------------

def benchmark_sorting(sizes: List[int] = None) -> Dict[str, List[PerformanceRecord]]:
    """Benchmark sorting algorithms across different input sizes."""
    if sizes is None:
        sizes = [50, 100, 500, 1000, 2000, 5000]

    results = {
        "merge_sort": [],
        "quick_sort": [],
        "heap_sort": [],
    }

    print("\n=== Benchmarking Sorting Algorithms ===")
    print(f"{'Size':>8} | {'Merge Sort':>12} | {'Quick Sort':>12} | {'Heap Sort':>12}")
    print("-" * 55)

    for n in sizes:
        parcels = generate_parcels(n)
        for sort_func, name in [(merge_sort, "merge_sort"),
                                 (quick_sort, "quick_sort"),
                                 (heap_sort, "heap_sort")]:
            _, record = timed_sort(sort_func, parcels, by_deadline)
            results[name].append(record)

        m = results["merge_sort"][-1].runtime_seconds
        q = results["quick_sort"][-1].runtime_seconds
        h = results["heap_sort"][-1].runtime_seconds
        print(f"{n:>8} | {m:>12.6f}s | {q:>12.6f}s | {h:>12.6f}s")

    return results


def benchmark_knapsack(sizes: List[int] = None) -> Dict[str, List[PerformanceRecord]]:
    """Benchmark knapsack algorithms across different input sizes."""
    if sizes is None:
        sizes = [10, 20, 50, 100, 200, 500]

    results = {"knapsack_dp": [], "knapsack_greedy": []}

    print("\n=== Benchmarking Knapsack Algorithms ===")
    print(f"{'Items':>8} | {'DP':>12} | {'Greedy':>12} | {'DP Value':>10} | {'Greedy Val':>10}")
    print("-" * 65)

    for n in sizes:
        parcels = generate_parcels(n)
        capacity = sum(p.weight for p in parcels) * 0.3  # 30% of total weight

        dp_result, dp_record = timed_knapsack(parcels, capacity, "dp")
        gr_result, gr_record = timed_knapsack(parcels, capacity, "greedy")

        results["knapsack_dp"].append(dp_record)
        results["knapsack_greedy"].append(gr_record)

        print(f"{n:>8} | {dp_record.runtime_seconds:>12.6f}s | "
              f"{gr_record.runtime_seconds:>12.6f}s | "
              f"{dp_result.total_value:>10} | {gr_result.total_value:>10}")

    return results


def benchmark_dijkstra(sizes: List[int] = None) -> Dict[str, List[PerformanceRecord]]:
    """Benchmark Dijkstra's algorithm across different graph sizes."""
    if sizes is None:
        sizes = [10, 20, 50, 100, 200, 500]

    results = {"dijkstra": []}

    print("\n=== Benchmarking Dijkstra's Algorithm ===")
    print(f"{'Nodes':>8} | {'Edges':>8} | {'Runtime':>12}")
    print("-" * 35)

    for n in sizes:
        graph = generate_graph(n, density=0.3)
        _, _, record = timed_dijkstra(graph, "Warehouse")
        results["dijkstra"].append(record)

        print(f"{n:>8} | {graph.num_edges:>8} | {record.runtime_seconds:>12.6f}s")

    return results


def benchmark_tsp(sizes: List[int] = None) -> Dict[str, List[PerformanceRecord]]:
    """Benchmark TSP across different numbers of destinations."""
    if sizes is None:
        sizes = [3, 5, 8, 10, 15, 20]

    results = {"tsp_nn": [], "tsp_nn_2opt": []}

    print("\n=== Benchmarking TSP (Nearest-Neighbor) ===")
    print(f"{'Dests':>8} | {'NN Only':>12} | {'NN + 2-opt':>12} | "
          f"{'NN Dist':>10} | {'Opt Dist':>10}")
    print("-" * 65)

    for d in sizes:
        graph = generate_graph(d + 5, density=0.5)
        destinations = [f"C_{i}" for i in range(d)]

        nn_result, nn_record = timed_tsp(graph, "Warehouse", destinations, improve=False)
        opt_result, opt_record = timed_tsp(graph, "Warehouse", destinations, improve=True)

        results["tsp_nn"].append(nn_record)
        results["tsp_nn_2opt"].append(opt_record)

        print(f"{d:>8} | {nn_record.runtime_seconds:>12.6f}s | "
              f"{opt_record.runtime_seconds:>12.6f}s | "
              f"{nn_result.total_distance:>10.1f} | "
              f"{opt_result.total_distance:>10.1f}")

    return results


# ---------------------------------------------------------------------------
# Chart Generation
# ---------------------------------------------------------------------------

def generate_charts(sorting_results, knapsack_results,
                    dijkstra_results, tsp_results,
                    output_dir: str = "output"):
    """Generate performance comparison charts."""
    os.makedirs(output_dir, exist_ok=True)

    if not HAS_MATPLOTLIB:
        print("\n[Skipping chart generation - matplotlib not installed]")
        print("Install with: pip install matplotlib")
        generate_text_charts(sorting_results, knapsack_results,
                             dijkstra_results, tsp_results, output_dir)
        return

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Courier Delivery System - Algorithm Performance Analysis",
                 fontsize=14, fontweight='bold')

    # 1. Sorting comparison
    ax = axes[0][0]
    for algo, records in sorting_results.items():
        sizes = [r.input_size for r in records]
        times = [r.runtime_seconds * 1000 for r in records]  # ms
        ax.plot(sizes, times, 'o-', label=algo.replace('_', ' ').title(), linewidth=2)
    ax.set_xlabel("Number of Parcels")
    ax.set_ylabel("Runtime (ms)")
    ax.set_title("Sorting Algorithms Comparison")
    ax.legend()
    ax.grid(True, alpha=0.3)

    # 2. Knapsack comparison
    ax = axes[0][1]
    for algo, records in knapsack_results.items():
        sizes = [r.input_size for r in records]
        times = [r.runtime_seconds * 1000 for r in records]
        label = "Dynamic Programming" if "dp" in algo else "Greedy"
        ax.plot(sizes, times, 'o-', label=label, linewidth=2)
    ax.set_xlabel("Number of Items")
    ax.set_ylabel("Runtime (ms)")
    ax.set_title("Knapsack: DP vs Greedy")
    ax.legend()
    ax.grid(True, alpha=0.3)

    # 3. Dijkstra scaling
    ax = axes[1][0]
    records = dijkstra_results["dijkstra"]
    sizes = [r.input_size for r in records]
    times = [r.runtime_seconds * 1000 for r in records]
    ax.plot(sizes, times, 'o-', color='green', label="Dijkstra's Algorithm", linewidth=2)
    ax.set_xlabel("Number of Nodes")
    ax.set_ylabel("Runtime (ms)")
    ax.set_title("Dijkstra's Algorithm Scaling")
    ax.legend()
    ax.grid(True, alpha=0.3)

    # 4. TSP comparison
    ax = axes[1][1]
    for algo, records in tsp_results.items():
        sizes = [r.input_size for r in records]
        times = [r.runtime_seconds * 1000 for r in records]
        label = "Nearest-Neighbor" if algo == "tsp_nn" else "NN + 2-opt"
        ax.plot(sizes, times, 'o-', label=label, linewidth=2)
    ax.set_xlabel("Number of Destinations")
    ax.set_ylabel("Runtime (ms)")
    ax.set_title("TSP Heuristic Comparison")
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    chart_path = os.path.join(output_dir, "performance_charts.png")
    plt.savefig(chart_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"\n[Chart saved to {chart_path}]")

    # --- Additional: System Pipeline Breakdown Bar Chart ---
    fig2, ax2 = plt.subplots(figsize=(10, 5))

    # Use the medium-sized test from each benchmark
    mid_idx = len(list(sorting_results.values())[0]) // 2
    steps = ["Sorting\n(Merge Sort)", "Knapsack\n(DP)", "Dijkstra's\nAlgorithm",
             "TSP\n(NN + 2-opt)"]
    times_ms = [
        sorting_results["merge_sort"][mid_idx].runtime_seconds * 1000,
        knapsack_results["knapsack_dp"][mid_idx].runtime_seconds * 1000,
        dijkstra_results["dijkstra"][mid_idx].runtime_seconds * 1000,
        tsp_results["tsp_nn_2opt"][mid_idx].runtime_seconds * 1000,
    ]
    colors = ['#2196F3', '#4CAF50', '#FF9800', '#F44336']

    bars = ax2.bar(steps, times_ms, color=colors, edgecolor='black', linewidth=0.5)
    for bar, t in zip(bars, times_ms):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                 f'{t:.2f} ms', ha='center', va='bottom', fontweight='bold')

    ax2.set_ylabel("Runtime (ms)")
    ax2.set_title("Pipeline Step Runtime Breakdown (Medium Dataset)")
    ax2.grid(True, axis='y', alpha=0.3)

    breakdown_path = os.path.join(output_dir, "pipeline_breakdown.png")
    plt.savefig(breakdown_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"[Chart saved to {breakdown_path}]")


def generate_text_charts(sorting_results, knapsack_results,
                         dijkstra_results, tsp_results,
                         output_dir: str = "output"):
    """Generate text-based performance tables when matplotlib is unavailable."""
    report_lines = [
        "=" * 70,
        "PERFORMANCE RESULTS (TEXT FORMAT)",
        "=" * 70,
        "",
        "--- Sorting ---",
    ]
    for algo, records in sorting_results.items():
        report_lines.append(f"\n{algo}:")
        for r in records:
            bar = "#" * max(1, int(r.runtime_seconds * 10000))
            report_lines.append(f"  n={r.input_size:>5}: {r.runtime_seconds:.6f}s  {bar}")

    report_lines.append("\n--- Knapsack ---")
    for algo, records in knapsack_results.items():
        report_lines.append(f"\n{algo}:")
        for r in records:
            bar = "#" * max(1, int(r.runtime_seconds * 10000))
            report_lines.append(f"  n={r.input_size:>5}: {r.runtime_seconds:.6f}s  {bar}")

    report_lines.append("\n--- Dijkstra ---")
    for r in dijkstra_results["dijkstra"]:
        bar = "#" * max(1, int(r.runtime_seconds * 10000))
        report_lines.append(f"  n={r.input_size:>5}: {r.runtime_seconds:.6f}s  {bar}")

    report_lines.append("\n--- TSP ---")
    for algo, records in tsp_results.items():
        report_lines.append(f"\n{algo}:")
        for r in records:
            bar = "#" * max(1, int(r.runtime_seconds * 10000))
            report_lines.append(f"  n={r.input_size:>5}: {r.runtime_seconds:.6f}s  {bar}")

    report = "\n".join(report_lines)
    path = os.path.join(output_dir, "performance_results.txt")
    with open(path, 'w') as f:
        f.write(report)
    print(f"\n[Text report saved to {path}]")


def save_results_csv(all_results: Dict[str, List[PerformanceRecord]],
                     output_dir: str = "output"):
    """Save all performance results to CSV."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "performance_data.csv")

    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Algorithm", "Input_Size", "Runtime_Seconds"])
        for algo, records in all_results.items():
            for r in records:
                writer.writerow([algo, r.input_size, f"{r.runtime_seconds:.8f}"])

    print(f"[Performance data saved to {path}]")


# ---------------------------------------------------------------------------
# Main benchmark runner
# ---------------------------------------------------------------------------

def run_all_benchmarks(output_dir: str = "output"):
    """Run all benchmarks, generate charts, save results."""
    print("=" * 70)
    print("  COURIER DELIVERY SYSTEM - PERFORMANCE BENCHMARKING")
    print("=" * 70)

    sorting_results = benchmark_sorting()
    knapsack_results = benchmark_knapsack()
    dijkstra_results = benchmark_dijkstra()
    tsp_results = benchmark_tsp()

    # Merge all results for CSV export
    all_results = {}
    all_results.update(sorting_results)
    all_results.update(knapsack_results)
    all_results.update(dijkstra_results)
    all_results.update(tsp_results)

    save_results_csv(all_results, output_dir)
    generate_charts(sorting_results, knapsack_results,
                    dijkstra_results, tsp_results, output_dir)

    # Print optimization suggestions
    print("\n" + "=" * 70)
    print("  OPTIMIZATION SUGGESTIONS")
    print("=" * 70)
    print("""
    1. SORTING: Merge Sort provides O(n log n) guaranteed performance and
       stability, making it ideal for deadline-based sorting. For very
       large datasets, Timsort (Python's built-in) could be even faster
       due to its adaptive nature on partially sorted data.

    2. KNAPSACK: The DP approach guarantees optimality but scales as O(nW).
       For very large item counts or capacities, consider:
       - Branch-and-bound for exact solutions with pruning
       - FPTAS (Fully Polynomial-Time Approximation Scheme) for near-optimal
       - The greedy approach when speed is critical and near-optimality suffices

    3. DIJKSTRA: Current O((V+E) log V) with binary heap is efficient.
       For even larger graphs, consider:
       - Fibonacci heap for O(V log V + E) theoretical improvement
       - A* search with geographic heuristics for point-to-point queries
       - Bidirectional Dijkstra for specific source-target queries

    4. TSP: Nearest-neighbor with 2-opt gives reasonable routes quickly.
       For better solutions on larger instances, consider:
       - Christofides algorithm (3/2 approximation guarantee)
       - Simulated annealing or genetic algorithms for metaheuristic optimization
       - Or-opt and 3-opt for additional local search moves
    """)

    return all_results


if __name__ == "__main__":
    run_all_benchmarks()

