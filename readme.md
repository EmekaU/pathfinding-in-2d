# Pathfinder — Dijkstra vs A*

A visual side-by-side simulation of Dijkstra's algorithm and A* running on the same randomly generated maze. 
Built to refamiliarize myself with the fundamentals of pathfinding.

---

## What it does

- Generates a random 2D grid maze with configurable wall density
- Runs Dijkstra (left) and A* (right) simultaneously on identical grids
- Animates each algorithm
- Displays live queue contents, number of visited cells (step count), and the length of the final path
- Highlights the final path once each algorithm reaches the destination

---

## How to run

```bash
pip install pygame
python simulator.py
```

**Controls**

| Key | Action |
|-----|--------|
| `R` | Generate a new maze and restart |
| `Q` | Quit |

---

## Project structure

```
cell.py          — Cell class: coordinates, wall flag, visited state, distance, parent
path_finder.py   — PathFinder class: Dijkstra and A* as a Python generator
simulator.py     — Pygame visualiser: renders both algorithms side by side
```

---

## The algorithms

**Dijkstra** sorts the priority queue by `g`(the actual cost from the source). It expands outward equally in all directions until it reaches the destination.

**A*** sorts by `g + h` where `h` is the Manhattan distance from the current cell to the destination. The heuristic pulls the search toward the goal, which results in the algorithm visiting fewer cells on average.

Both algorithms are guaranteed to find the shortest path. A* is faster in open environments. In dense mazes the advantage shrinks, because forced corridors remove the heuristic's directional advantage.

---

## Configuration

At the top of `simulator.py`:

```python
GRID_ROWS = 35      # grid height
GRID_COLS = 35      # grid width
SPEED     = 30      # steps per second
```

In `generate_grid`:

```python
randint(1, 10) <= 3   # 30% walls — increase for denser mazes
```

---

## Preview

![Pathfinder simulation](screenshot.png)