import heapq
from copy import deepcopy
from typing import List, Tuple

from cell import Cell


class PathFinder:
    def __init__(self, grid: List[List[Cell]], source: Cell, destination: Cell, is_star=False):
        self.current = None
        self.grid: List[List[Cell]] = deepcopy(grid)
        self.source: Cell = self.grid[source.row][source.col]
        self.destination: Cell = self.grid[destination.row][destination.col]
        self.pqueue = []
        self.__is_star = is_star
        self.source.distance = 0

    def shortest_path(self):
        """
        We are always guaranteed to find the globally closest node to the source. If a cell is popped
        at any point, we can be certain that the distance to that cell is the shortest it would ever be to the source
        across enqueued cells.
        """
        assert self.grid[self.source.row][self.source.col].is_wall == False
        assert self.grid[self.destination.row][self.destination.col].is_wall == False
        heapq.heappush(self.pqueue, (0, self.source))
        while self.pqueue:
            self.current:Cell = heapq.heappop(self.pqueue)[1]
            if self.current.visited: continue
            self.current.visited = True
            if self.current == self.destination:
                return
            yield
            for neighbour in self.neighbours(self.current):
                actual_distance = self.current.distance + 1
                if actual_distance < neighbour.distance:
                    neighbour.distance = actual_distance
                    priority = self.manhattan(neighbour, self.destination) + actual_distance if self.__is_star else actual_distance
                    heapq.heappush(self.pqueue, (priority, neighbour))
                    neighbour.parent = self.current

    @staticmethod
    def manhattan(cell: Cell, dest: Cell):
        return abs(cell.row - dest.row) + abs(cell.col - dest.col)

    def neighbours(self, cell: Cell) -> List[Cell]:
        row, col = cell.row, cell.col
        candidates = [(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)]
        return [
            self.grid[c[0]][c[1]] for c in candidates
            if 0 <= c[0] < len(self.grid)
               and 0 <= c[1] < len(self.grid[0])
               and self.grid[c[0]][c[1]].is_wall == False
        ]

    def reconstruct_path(self):
        path, current = [], self.destination
        while current:
            path.append(current)
            current = current.parent
        return path[::-1]
