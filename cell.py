from math import inf


class Cell:
    def __init__(self, row, col, is_wall=False):
        self.row = row
        self.col = col
        self.visited = False
        self.distance = inf
        self.parent = None
        self.is_wall = is_wall

    def __lt__(self, other):
        return self.distance < other.distance