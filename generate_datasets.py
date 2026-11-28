"""
generate_datasets.py - Generate sample datasets for testing
=============================================================
Creates small and large CSV datasets for parcels and graphs.
Run this script to regenerate datasets if needed.
"""

import csv
import random
import os


def generate_large_parcels(filepath: str, n: int = 100, seed: int = 42):
    """Generate a large parcel dataset."""
    rng = random.Random(seed)
    categories = [
        "Electronics", "Books", "Medicine", "Clothing", "Food",
        "Toys", "Tools", "Cosmetics", "Sports", "Furniture",
        "Jewelry", "Appliance", "Stationery", "Garden", "PetSupply",
        "AutoParts", "Musical", "Artwork", "Kitchenware", "Lighting"
    ]
    destinations = [f"Customer_{chr(65 + i)}" for i in range(15)]  # A-O

    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["id", "name", "weight", "value", "deadline", "destination"])

        for i in range(1, n + 1):
            cat = rng.choice(categories)
            name = f"{cat}_{i:03d}"
            weight = round(rng.uniform(0.3, 20.0), 1)
            value = rng.randint(10, 200)
            deadline = rng.randint(1, 48)
            dest = rng.choice(destinations)
            writer.writerow([i, name, weight, value, deadline, dest])

    print(f"Generated {n} parcels -> {filepath}")


def generate_large_graph(filepath: str, num_nodes: int = 20,
                         density: float = 0.35, seed: int = 42):
    """Generate a larger delivery network graph."""
    rng = random.Random(seed)
    nodes = ["Warehouse"] + [f"Customer_{chr(65 + i)}" for i in range(num_nodes - 1)]

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    edges = []

    # Spanning tree for connectivity
    shuffled = nodes[1:]
    rng.shuffle(shuffled)
    for i, node in enumerate(shuffled):
        parent = nodes[0] if i == 0 else rng.choice(nodes[:i+1])
        weight = round(rng.uniform(3, 35), 1)
        edges.append((parent, node, weight))

    # Extra edges
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            existing = any((nodes[i] == e[0] and nodes[j] == e[1]) or
                           (nodes[j] == e[0] and nodes[i] == e[1]) for e in edges)
            if not existing and rng.random() < density:
                weight = round(rng.uniform(3, 35), 1)
                edges.append((nodes[i], nodes[j], weight))

    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["source", "destination", "distance"])
        for u, v, w in edges:
            writer.writerow([u, v, w])

    print(f"Generated graph with {num_nodes} nodes, {len(edges)} edges -> {filepath}")


if __name__ == "__main__":
    # Generate Medium Datasets
    generate_large_parcels(os.path.join("datasets", "medium_parcels.csv"), n=50, seed=123)
    generate_large_graph(os.path.join("datasets", "medium_graph.csv"), num_nodes=12, seed=123)

    # Generate Large Datasets
    generate_large_parcels(os.path.join("datasets", "large_parcels.csv"), n=100, seed=42)
    generate_large_graph(os.path.join("datasets", "large_graph.csv"), num_nodes=20, seed=42)
    print("\nAll sample datasets (medium and large) generated successfully!")

