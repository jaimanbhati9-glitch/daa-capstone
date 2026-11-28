"""
models.py - Data Models for the Courier Delivery Optimization System
=====================================================================
Defines Parcel and DeliveryResult data structures used across all modules.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict


@dataclass
class Parcel:
    """Represents a parcel to be delivered."""
    id: int
    name: str
    weight: float        # Weight in kg
    value: int           # Priority value (higher = more important)
    deadline: int        # Delivery deadline in hours from now
    destination: str     # Destination node ID in the delivery graph

    def __repr__(self):
        return (f"Parcel(id={self.id}, name='{self.name}', "
                f"weight={self.weight}kg, value={self.value}, "
                f"deadline={self.deadline}h, dest='{self.destination}')")

    def __lt__(self, other):
        """Default comparison by deadline (earliest first)."""
        return self.deadline < other.deadline


@dataclass
class KnapsackResult:
    """Result of the knapsack (box-filling) optimization."""
    selected_parcels: List[Parcel]
    total_weight: float
    total_value: int
    capacity: float
    dp_table: Optional[list] = None  # Optional DP table for evidence

    def summary(self) -> str:
        lines = [
            f"=== Knapsack Result ===",
            f"Vehicle Capacity : {self.capacity} kg",
            f"Parcels Selected : {len(self.selected_parcels)}",
            f"Total Weight     : {self.total_weight:.2f} kg",
            f"Total Value      : {self.total_value}",
            f"Utilization      : {(self.total_weight / self.capacity * 100):.1f}%",
            f"",
            f"Selected Parcels:",
        ]
        for p in self.selected_parcels:
            lines.append(f"  - {p.name} (w={p.weight}kg, v={p.value}, "
                         f"deadline={p.deadline}h, dest={p.destination})")
        return "\n".join(lines)


@dataclass
class RouteResult:
    """Result of route planning (TSP + Dijkstra)."""
    route: List[str]              # Ordered list of nodes to visit
    total_distance: float         # Total route distance
    segment_distances: List[float]  # Distance for each segment
    segment_paths: List[List[str]]  # Detailed path for each segment

    def summary(self) -> str:
        lines = [
            f"=== Delivery Route ===",
            f"Route Sequence   : {' -> '.join(self.route)}",
            f"Total Distance   : {self.total_distance:.2f} km",
            f"Number of Stops  : {len(self.route) - 2}",  # Exclude start/end warehouse
            f"",
            f"Segment Details:",
        ]
        for i, (path, dist) in enumerate(zip(self.segment_paths, self.segment_distances)):
            lines.append(f"  Leg {i+1}: {' -> '.join(path)} ({dist:.2f} km)")
        return "\n".join(lines)


@dataclass
class PerformanceRecord:
    """Records the runtime of an algorithm execution."""
    algorithm: str
    input_size: int
    runtime_seconds: float
    extra_info: Dict = field(default_factory=dict)

    def __repr__(self):
        return (f"{self.algorithm} | n={self.input_size} | "
                f"time={self.runtime_seconds:.6f}s")

