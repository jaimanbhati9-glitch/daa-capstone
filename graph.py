"""
graph.py - Graph Representation and Dijkstra's Algorithm
==========================================================
Builds the delivery network graph and computes shortest paths
between delivery points using Dijkstra's algorithm.
"""

import heapq
import time
import csv
from typing import Dict, List, Tuple, Optional, Set
from models import PerformanceRecord


class DeliveryGraph:
    """
    Weighted undirected graph representing the delivery network.
    Nodes = delivery locations (warehouse + customer addresses).
    Edges = roads with distances (weights).
    """

    def __init__(self):
        self.adjacency: Dict[str, List[Tuple[str, float]]] = {}
        self.nodes: Set[str] = set()

    def add_node(self, node: str):
        """Add a node to the graph."""
        self.nodes.add(node)
        if node not in self.adjacency:
            self.adjacency[node] = []

    def add_edge(self, u: str, v: str, weight: float):
        """Add an undirected weighted edge."""
        self.add_node(u)
        self.add_node(v)
        self.adjacency[u].append((v, weight))
        self.adjacency[v].append((u, weight))

    def get_neighbors(self, node: str) -> List[Tuple[str, float]]:
        """Get all neighbors and edge weights for a node."""
        return self.adjacency.get(node, [])

    def get_edge_weight(self, u: str, v: str) -> Optional[float]:
        """Get the weight of edge (u, v), or None if not connected."""
        for neighbor, weight in self.adjacency.get(u, []):
            if neighbor == v:
                return weight
        return None

    @property
    def num_nodes(self) -> int:
        return len(self.nodes)

    @property
    def num_edges(self) -> int:
        return sum(len(neighbors) for neighbors in self.adjacency.values()) // 2

    def __repr__(self):
        return f"DeliveryGraph(nodes={self.num_nodes}, edges={self.num_edges})"

    def display(self):
        """Print the adjacency list representation."""
        print(f"\n=== Graph: {self.num_nodes} nodes, {self.num_edges} edges ===")
        for node in sorted(self.nodes):
            neighbors = sorted(self.adjacency[node], key=lambda x: x[0])
            neighbor_str = ", ".join(f"{n}({w:.1f}km)" for n, w in neighbors)
            print(f"  {node} -> [{neighbor_str}]")

    def to_adjacency_matrix(self) -> Tuple[List[List[float]], List[str]]:
        """
        Convert to adjacency matrix for display/evidence.
        Returns (matrix, node_labels).
        """
        nodes_list = sorted(self.nodes)
        n = len(nodes_list)
        node_idx = {node: i for i, node in enumerate(nodes_list)}
        matrix = [[float('inf')] * n for _ in range(n)]

        for i in range(n):
            matrix[i][i] = 0

        for node in nodes_list:
            for neighbor, weight in self.adjacency[node]:
                i, j = node_idx[node], node_idx[neighbor]
                matrix[i][j] = weight

        return matrix, nodes_list


# ---------------------------------------------------------------------------
# Dijkstra's Algorithm
# ---------------------------------------------------------------------------

def dijkstra(graph: DeliveryGraph, source: str) -> Tuple[Dict[str, float],
                                                          Dict[str, Optional[str]]]:
    """
    Dijkstra's Single-Source Shortest Path Algorithm.

    Uses a min-heap (priority queue) for efficient extraction.

    Time Complexity  : O((V + E) log V) with binary heap
    Space Complexity : O(V)

    Returns:
        distances : dict mapping each node to its shortest distance from source
        previous  : dict mapping each node to its predecessor on the shortest path
    """
    distances: Dict[str, float] = {node: float('inf') for node in graph.nodes}
    previous: Dict[str, Optional[str]] = {node: None for node in graph.nodes}
    distances[source] = 0

    # Min-heap: (distance, node)
    pq = [(0, source)]
    visited: Set[str] = set()

    while pq:
        curr_dist, curr_node = heapq.heappop(pq)

        if curr_node in visited:
            continue
        visited.add(curr_node)

        for neighbor, edge_weight in graph.get_neighbors(curr_node):
            if neighbor in visited:
                continue
            new_dist = curr_dist + edge_weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = curr_node
                heapq.heappush(pq, (new_dist, neighbor))

    return distances, previous


def reconstruct_path(previous: Dict[str, Optional[str]],
                     source: str, target: str) -> List[str]:
    """Reconstruct the shortest path from source to target."""
    path = []
    current = target
    while current is not None:
        path.append(current)
        if current == source:
            break
        current = previous.get(current)

    if not path or path[-1] != source:
        return []  # No path found

    path.reverse()
    return path


def shortest_path(graph: DeliveryGraph, source: str,
                  target: str) -> Tuple[float, List[str]]:
    """
    Find the shortest path and distance between two nodes.
    Returns (distance, path_as_list_of_nodes).
    """
    distances, previous = dijkstra(graph, source)
    dist = distances.get(target, float('inf'))
    path = reconstruct_path(previous, source, target)
    return dist, path


def timed_dijkstra(graph: DeliveryGraph,
                   source: str) -> Tuple[Dict[str, float],
                                          Dict[str, Optional[str]],
                                          PerformanceRecord]:
    """Run Dijkstra's and record runtime."""
    start = time.perf_counter()
    distances, previous = dijkstra(graph, source)
    elapsed = time.perf_counter() - start

    record = PerformanceRecord(
        algorithm="dijkstra",
        input_size=graph.num_nodes,
        runtime_seconds=elapsed,
        extra_info={"source": source, "edges": graph.num_edges}
    )
    return distances, previous, record


# ---------------------------------------------------------------------------
# Graph Construction Helpers
# ---------------------------------------------------------------------------

def load_graph_from_csv(filepath: str) -> DeliveryGraph:
    """
    Load a graph from a CSV file.
    Expected columns: source, destination, distance
    """
    graph = DeliveryGraph()
    with open(filepath, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            graph.add_edge(
                row['source'].strip(),
                row['destination'].strip(),
                float(row['distance'])
            )
    return graph


def build_sample_graph() -> DeliveryGraph:
    """Build a sample delivery network for testing."""
    graph = DeliveryGraph()
    edges = [
        ("Warehouse", "Customer_A", 10),
        ("Warehouse", "Customer_B", 15),
        ("Warehouse", "Customer_F", 20),
        ("Customer_A", "Customer_B", 8),
        ("Customer_A", "Customer_C", 12),
        ("Customer_B", "Customer_D", 10),
        ("Customer_B", "Customer_E", 14),
        ("Customer_C", "Customer_D", 7),
        ("Customer_C", "Customer_F", 11),
        ("Customer_D", "Customer_E", 6),
        ("Customer_D", "Customer_G", 9),
        ("Customer_E", "Customer_G", 5),
        ("Customer_F", "Customer_G", 13),
    ]
    for u, v, w in edges:
        graph.add_edge(u, v, w)
    return graph


# ---------------------------------------------------------------------------
# Demo / Test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    graph = build_sample_graph()
    graph.display()

    print("\n=== Dijkstra's Algorithm from Warehouse ===\n")
    distances, previous, perf = timed_dijkstra(graph, "Warehouse")

    print(f"{'Destination':<15} {'Distance':>10} {'Path'}")
    print("-" * 60)
    for node in sorted(graph.nodes):
        dist = distances[node]
        path = reconstruct_path(previous, "Warehouse", node)
        path_str = " -> ".join(path) if path else "No path"
        print(f"{node:<15} {dist:>10.1f} km   {path_str}")

    print(f"\nDijkstra Runtime: {perf.runtime_seconds:.6f}s")

    # Test specific shortest path
    print("\n=== Shortest Path: Warehouse -> Customer_G ===")
    dist, path = shortest_path(graph, "Warehouse", "Customer_G")
    print(f"Distance: {dist:.1f} km")
    print(f"Path: {' -> '.join(path)}")

