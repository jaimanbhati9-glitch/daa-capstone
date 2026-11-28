# 🚚 Courier Delivery Optimization System
> **Design and Analysis of Algorithms (DAA) Capstone Project**  
> An algorithmic pipeline integrating **Sorting**, **0/1 Knapsack Dynamic Programming**, **Dijkstra's Algorithm**, and **Travelling Salesman Problem (TSP)** heuristics to optimize courier logistics.

---

## 📌 Table of Contents
1. [Project Overview](#-project-overview)
2. [Algorithmic Architecture](#-algorithmic-architecture)
3. [Algorithm Breakdown & Complexity](#-algorithm-breakdown--complexity)
4. [Sample Datasets](#-sample-datasets)
5. [Execution Steps & CLI Guide](#-execution-steps--cli-guide)
6. [Runtime Performance & Empirical Analysis](#-runtime-performance--empirical-analysis)
7. [Visual Charts & Route Map](#-visual-charts--route-map)
8. [Project File Structure](#-project-file-structure)

---

## 🎯 Project Overview

In urban logistics, courier companies face a complex multi-objective optimization challenge:
1. **Urgency & Priority**: Parcels have tight delivery deadlines and customer priority values.
2. **Vehicle Constraints**: Delivery vans have strict physical payload limits (weight capacity).
3. **Network Routing**: Road networks vary in distance, requiring true shortest paths between delivery points.
4. **Tour Optimization**: Vehicles must depart from the central warehouse, visit all assigned stops in the most fuel-efficient sequence, and return to the warehouse (TSP).

This project models and solves this end-to-end pipeline using classic and heuristic algorithm designs implemented in pure Python with empirical runtime evaluation.

```mermaid
flowchart TD
    A["Raw Parcel Pool (CSV)"] --> B["Phase 1: Sorting Strategy<br/>(Merge Sort / Heap Sort / Quick Sort)"]
    B --> C["Phase 2: Knapsack Optimization<br/>(0/1 Knapsack via Bottom-Up DP)"]
    C --> D["Optimal Parcel Payload<br/>(Maximized Priority within Capacity)"]
    D --> E["Phase 3A: Network Pathfinding<br/>(Dijkstra's Algorithm via Min-Heap)"]
    E --> F["Phase 3B: Route Synthesis<br/>(Nearest-Neighbor TSP + 2-Opt Improvement)"]
    F --> G["Final Courier Tour & Dispatch Plan"]
```

---

## ⚙️ Algorithm Breakdown & Complexity

| Pipeline Stage | Algorithm | Paradigm | Time Complexity | Space Complexity | Practical Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Parcel Prioritization** | **Merge Sort** | Divide & Conquer | $\mathcal{O}(n \log n)$ guaranteed | $\mathcal{O}(n)$ | Stable sorting by delivery deadline (urgent-first) |
| **Alternative Sorting** | **Quick Sort** | Divide & Conquer | $\mathcal{O}(n \log n)$ avg, $\mathcal{O}(n^2)$ worst | $\mathcal{O}(\log n)$ stack | Median-of-three pivot selection |
| **Alternative Sorting** | **Heap Sort** | Selection / Heap | $\mathcal{O}(n \log n)$ | $\mathcal{O}(1)$ aux | In-place priority queue sorting |
| **Box Filling (Payload)** | **0/1 Knapsack DP** | Dynamic Programming | $\mathcal{O}(n \cdot W)$ pseudo-polynomial | $\mathcal{O}(n \cdot W)$ | Maximizes loaded priority value within weight capacity |
| **Baseline Box Filling** | **Greedy Knapsack** | Greedy | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n)$ | Value-to-weight density ratio baseline |
| **Shortest Path** | **Dijkstra's Algorithm** | Greedy / Graph | $\mathcal{O}((V + E) \log V)$ | $\mathcal{O}(V)$ | Min-heap single-source shortest paths on road graph |
| **Tour Construction** | **Nearest Neighbor TSP** | Greedy Heuristic | $\mathcal{O}(D^2 \cdot (V + E) \log V)$ | $\mathcal{O}(D + V)$ | Generates valid round-trip delivery tour |
| **Tour Optimization** | **2-Opt Local Search** | Local Improvement | $\mathcal{O}(D^3)$ | $\mathcal{O}(D)$ | Untangles crossing edges to minimize total km |

---

## 📊 Sample Datasets

The project includes structured datasets under `datasets/` covering various problem scales:

### 1. Small Dataset (Default Demo)
* **Parcels (`datasets/small_parcels.csv`)**: 12 items (Laptop, Insulin Kit, Lab Equipment, Fresh Groceries, etc.) with attributes `id`, `name`, `weight`, `value`, `deadline`, `destination`.
* **Graph (`datasets/small_graph.csv`)**: 8 nodes (Warehouse + Customers A–G) connected by 13 weighted undirected road segments.

### 2. Medium Dataset
* **Parcels (`datasets/medium_parcels.csv`)**: 50 items with diverse product categories, weights from $0.3\text{ kg}$ to $20\text{ kg}$, deadlines $1\text{--}48\text{ h}$.
* **Graph (`datasets/medium_graph.csv`)**: 12 nodes (Warehouse + Customers A–K) with 22 edges.

### 3. Large Dataset
* **Parcels (`datasets/large_parcels.csv`)**: 100 items for high-volume stress testing.
* **Graph (`datasets/large_graph.csv`)**: 20 nodes with 77 road connections.

> To regenerate or customize datasets, run `python generate_datasets.py`.

---

## 🚀 Execution Steps & CLI Guide

### Prerequisites
* Python 3.10+ (tested on Python 3.12 and 3.14)
* `pip` package manager

### 1. Installation
Clone repository and install dependencies:
```bash
git clone https://github.com/jaimanbhati9-glitch/daa-capstone.git
cd daa-capstone
pip install -r requirements.txt
```

### 2. Run Default Pipeline (Small Dataset)
Executes Phase 1 through 5, including full pipeline execution and algorithmic benchmarking:
```bash
python main.py
```
*(On Windows systems with multiple Pythons, you can use `py -3.12 main.py`)*

### 3. Run with Medium Dataset
```bash
python main.py --medium
```

### 4. Run with Large Dataset
```bash
python main.py --large
```

### 5. Run Benchmarking Suite Only
Runs scaling benchmarks for Sorting ($n=50\text{ to }5000$), Knapsack ($n=10\text{ to }500$), Dijkstra ($V=10\text{ to }500$), and TSP ($D=3\text{ to }20$):
```bash
python main.py --benchmark
# or
python performance.py
```

### 6. Generate Route Network Visualization Map
```bash
python visualize_route.py
```

---

## 📈 Runtime Performance & Empirical Analysis

Below is an empirical benchmark summary generated during execution:

### Sorting Algorithms ($n = 50$ to $5000$)
| $n$ | Merge Sort | Quick Sort | Heap Sort |
| :---: | :---: | :---: | :---: |
| **50** | $0.000078\text{ s}$ | $0.000076\text{ s}$ | $0.000103\text{ s}$ |
| **100** | $0.000149\text{ s}$ | $0.000139\text{ s}$ | $0.000196\text{ s}$ |
| **500** | $0.000854\text{ s}$ | $0.000787\text{ s}$ | $0.001150\text{ s}$ |
| **1000** | $0.001815\text{ s}$ | $0.001672\text{ s}$ | $0.002492\text{ s}$ |
| **2000** | $0.003923\text{ s}$ | $0.003588\text{ s}$ | $0.005527\text{ s}$ |
| **5000** | $0.010534\text{ s}$ | $0.009848\text{ s}$ | $0.015383\text{ s}$ |

### Knapsack Optimization: 0/1 DP vs. Greedy
| Items ($n$) | DP Runtime | Greedy Runtime | DP Value | Greedy Value |
| :---: | :---: | :---: | :---: | :---: |
| **10** | $0.000793\text{ s}$ | $0.000014\text{ s}$ | 588 | 588 |
| **20** | $0.003630\text{ s}$ | $0.000022\text{ s}$ | 1192 | 1189 |
| **50** | $0.031654\text{ s}$ | $0.000074\text{ s}$ | 3100 | 3090 |
| **100** | $0.127622\text{ s}$ | $0.000070\text{ s}$ | 6238 | 6238 |
| **200** | $0.676502\text{ s}$ | $0.000136\text{ s}$ | 12323 | 12317 |
| **500** | $3.550733\text{ s}$ | $0.000257\text{ s}$ | 31580 | 31577 |

### Dijkstra's Shortest Paths Scaling
| Graph Nodes ($V$) | Graph Edges ($E$) | Dijkstra Runtime |
| :---: | :---: | :---: |
| **10** | 19 | $0.000025\text{ s}$ |
| **20** | 74 | $0.000044\text{ s}$ |
| **50** | 377 | $0.000140\text{ s}$ |
| **100** | 1,531 | $0.000467\text{ s}$ |
| **200** | 6,164 | $0.001650\text{ s}$ |
| **500** | 37,822 | $0.016948\text{ s}$ |

### TSP Route Planning: Nearest Neighbor vs. 2-Opt Local Search
| Destinations ($D$) | NN Distance | 2-Opt Distance | Route Improvement |
| :---: | :---: | :---: | :---: |
| **3** | $84.6\text{ km}$ | $79.7\text{ km}$ | **5.8%** |
| **5** | $85.0\text{ km}$ | $80.6\text{ km}$ | **5.2%** |
| **8** | $86.4\text{ km}$ | $77.4\text{ km}$ | **10.4%** |
| **10** | $142.9\text{ km}$ | $126.8\text{ km}$ | **11.3%** |
| **15** | $133.2\text{ km}$ | $133.2\text{ km}$ | 0.0% |
| **20** | $137.4\text{ km}$ | $132.9\text{ km}$ | **3.3%** |

---

## 🖼️ Visual Charts & Route Map

### 1. Delivery Route Network & Optimal TSP Tour
Highlights the warehouse departure, customer stop sequence, edge distances, and return loop:
![Delivery Route Map](output/delivery_route_map.png)

### 2. Multi-Algorithm Performance Benchmark Charts
Scaling curves across sorting, knapsack DP vs greedy, Dijkstra graph size, and TSP heuristics:
![Performance Charts](output/performance_charts.png)

### 3. Pipeline Step Execution Time Breakdown
Runtime share of each stage in a complete operational cycle:
![Pipeline Breakdown](output/pipeline_breakdown.png)

---

## 📂 Project File Structure

```text
daa-capstone/
├── datasets/
│   ├── small_parcels.csv       # Small test dataset (12 parcels)
│   ├── small_graph.csv         # Small test road network (8 nodes, 13 edges)
│   ├── medium_parcels.csv      # Medium test dataset (50 parcels)
│   ├── medium_graph.csv        # Medium road network (12 nodes, 22 edges)
│   ├── large_parcels.csv       # Large test dataset (100 parcels)
│   └── large_graph.csv         # Large road network (20 nodes, 77 edges)
├── output/
│   ├── delivery_route_map.png  # Generated network & TSP route map
│   ├── performance_charts.png  # 4-quadrant algorithm benchmark chart
│   ├── pipeline_breakdown.png  # Bar chart of execution breakdown
│   ├── performance_data.csv    # Raw benchmark timing data
│   └── performance_results.txt # Human-readable text performance report
├── models.py                   # Dataclasses: Parcel, KnapsackResult, RouteResult, PerformanceRecord
├── sorting.py                  # Merge Sort, Quick Sort, Heap Sort implementations
├── knapsack.py                 # 0/1 Knapsack (DP table & backtracking) + Greedy baseline
├── graph.py                    # DeliveryGraph (Adjacency list & matrix) + Dijkstra's algorithm
├── tsp.py                      # Nearest-Neighbor heuristic + 2-Opt local search
├── main.py                     # Integrated multi-phase execution pipeline & CLI
├── performance.py              # Benchmarking suite & Matplotlib visualization engine
├── generate_datasets.py        # Automated synthetic dataset generator
├── visualize_route.py          # Custom graph & route plotting script
├── requirements.txt            # Project dependencies (matplotlib)
├── .gitignore                  # Git ignore rules
└── README.md                   # Comprehensive project documentation
```
