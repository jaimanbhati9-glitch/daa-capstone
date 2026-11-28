"""
tsp.py - Travelling Salesman Problem (Nearest-Neighbor Heuristic)
===================================================================
Plans the overall delivery route visiting all selected customer
destinations and returning to the warehouse.
"""

import time
from typing import List, Tuple, Dict, Optional
from models import RouteResult, PerformanceRecord
from graph import DeliveryGraph, dijkstra, reconstruct_path


def nearest_neighbor_tsp(graph: DeliveryGraph, start: str,
                         destinations: List[str]) -> RouteResult:
    """
    Nearest-Neighbor TSP Approximation.

    Starting from 'start' (warehouse), greedily visit the nearest
    unvisited destination, then return to start.

    Time Complexity: O(D^2 * (V + E) log V)
      where D = number of destinations, and Dijkstra runs for each node.

    Returns a RouteResult with the full route, distances, and paths.
    """
    if not destinations:
        return RouteResult(route=[start], total_distance=0,
                           segment_distances=[], segment_paths=[])

    # Precompute shortest paths from all relevant nodes
    all_nodes = [start] + list(set(destinations))
    shortest_dists: Dict[str, Dict[str, float]] = {}
    shortest_prevs: Dict[str, Dict[str, Optional[str]]] = {}

    for node in all_nodes:
        dists, prevs = dijkstra(graph, node)
        shortest_dists[node] = dists
        shortest_prevs[node] = prevs

    # Nearest-neighbor construction
    route = [start]
    unvisited = set(destinations)
    current = start
    total_distance = 0
    segment_distances = []
    segment_paths = []

    while unvisited:
        # Find nearest unvisited destination
        nearest = None
        nearest_dist = float('inf')

        for dest in unvisited:
            dist = shortest_dists[current].get(dest, float('inf'))
            if dist < nearest_dist:
                nearest_dist = dist
                nearest = dest

        if nearest is None or nearest_dist == float('inf'):
            break  # Unreachable destinations

        # Record this segment
        path = reconstruct_path(shortest_prevs[current], current, nearest)
        segment_paths.append(path)
        segment_distances.append(nearest_dist)
        total_distance += nearest_dist

        route.append(nearest)
        unvisited.discard(nearest)
        current = nearest

    # Return to warehouse
    if current != start:
        return_dist = shortest_dists[current].get(start, float('inf'))
        return_path = reconstruct_path(shortest_prevs[current], current, start)
        segment_paths.append(return_path)
        segment_distances.append(return_dist)
        total_distance += return_dist
        route.append(start)

    return RouteResult(
        route=route,
        total_distance=total_distance,
        segment_distances=segment_distances,
        segment_paths=segment_paths
    )


def two_opt_improve(graph: DeliveryGraph, route_result: RouteResult,
                    start: str) -> RouteResult:
    """
    2-opt local search improvement on the TSP route.
    Tries swapping pairs of edges to find a shorter route.
    
    This is applied after the nearest-neighbor heuristic to
    potentially improve the solution quality.
    """
    # Extract just the intermediate destinations (without start/end warehouse)
    destinations = route_result.route[1:-1]  # Remove warehouse at both ends

    if len(destinations) <= 2:
        return route_result  # Can't improve with 2 or fewer stops

    # Precompute shortest distances
    all_nodes = [start] + destinations
    shortest_dists: Dict[str, Dict[str, float]] = {}
    shortest_prevs: Dict[str, Dict[str, Optional[str]]] = {}

    for node in all_nodes:
        dists, prevs = dijkstra(graph, node)
        shortest_dists[node] = dists
        shortest_prevs[node] = prevs

    def route_distance(order):
        """Calculate total distance for a given ordering."""
        total = 0
        full = [start] + order + [start]
        for i in range(len(full) - 1):
            total += shortest_dists[full[i]].get(full[i+1], float('inf'))
        return total

    best = destinations[:]
    best_dist = route_distance(best)
    improved = True

    while improved:
        improved = False
        for i in range(len(best) - 1):
            for j in range(i + 1, len(best)):
                # Reverse the segment between i and j
                new_route = best[:i] + best[i:j+1][::-1] + best[j+1:]
                new_dist = route_distance(new_route)
                if new_dist < best_dist - 1e-9:
                    best = new_route
                    best_dist = new_dist
                    improved = True

    # Rebuild the RouteResult with the improved route
    full_route = [start] + best + [start]
    segment_distances = []
    segment_paths = []
    for i in range(len(full_route) - 1):
        u, v = full_route[i], full_route[i+1]
        d = shortest_dists[u].get(v, float('inf'))
        p = reconstruct_path(shortest_prevs[u], u, v)
        segment_distances.append(d)
        segment_paths.append(p)

    return RouteResult(
        route=full_route,
        total_distance=best_dist,
        segment_distances=segment_distances,
        segment_paths=segment_paths
    )


def timed_tsp(graph: DeliveryGraph, start: str,
              destinations: List[str],
              improve: bool = True) -> Tuple[RouteResult, PerformanceRecord]:
    """Run TSP and record runtime."""
    start_time = time.perf_counter()

    result = nearest_neighbor_tsp(graph, start, destinations)
    nn_dist = result.total_distance

    if improve and len(destinations) > 2:
        result = two_opt_improve(graph, result, start)

    elapsed = time.perf_counter() - start_time

    record = PerformanceRecord(
        algorithm="tsp_nearest_neighbor" + ("_2opt" if improve else ""),
        input_size=len(destinations),
        runtime_seconds=elapsed,
        extra_info={
            "nn_distance": nn_dist,
            "final_distance": result.total_distance,
            "improvement": f"{((nn_dist - result.total_distance) / nn_dist * 100):.1f}%"
            if nn_dist > 0 else "0%"
        }
    )
    return result, record


# ---------------------------------------------------------------------------
# Demo / Test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    from graph import build_sample_graph

    graph = build_sample_graph()
    destinations = ["Customer_A", "Customer_C", "Customer_E", "Customer_G"]

    print("=== TSP - Delivery Route Planning ===\n")
    print(f"Start/End: Warehouse")
    print(f"Destinations: {', '.join(destinations)}\n")

    # Without 2-opt
    result_nn, perf_nn = timed_tsp(graph, "Warehouse", destinations, improve=False)
    print(f"--- Nearest-Neighbor Only ---")
    print(result_nn.summary())
    print(f"Runtime: {perf_nn.runtime_seconds:.6f}s\n")

    # With 2-opt improvement
    result_opt, perf_opt = timed_tsp(graph, "Warehouse", destinations, improve=True)
    print(f"--- Nearest-Neighbor + 2-opt ---")
    print(result_opt.summary())
    print(f"Runtime: {perf_opt.runtime_seconds:.6f}s")

    if result_nn.total_distance > result_opt.total_distance:
        pct = ((result_nn.total_distance - result_opt.total_distance)
               / result_nn.total_distance * 100)
        print(f"\n2-opt improved route by {pct:.1f}%")

