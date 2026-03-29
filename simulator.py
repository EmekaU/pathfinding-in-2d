from random import randint
import pygame
from pygame.color import Color
from pygame import font as pgfont
import heapq as hq
import copy
from cell import Cell
from path_finder import PathFinder

BG = Color(12, 14, 18)
PANEL_BG = Color(18, 21, 28)
DIVIDER = Color(40, 44, 56)
ACCENT_D = Color(56, 182, 255)  # Dijkstra — electric blue
ACCENT_A = Color(80, 255, 160)  # A*        — neon green
TEXT_PRI = Color(220, 225, 235)
TEXT_SEC = Color(100, 110, 130)
TEXT_DIM = Color(55, 60, 75)

COLOURS = {
    "wall": Color(22, 24, 32),
    "unvisited": Color(28, 32, 45),
    "visited_d": Color(30, 80, 140),
    "visited_a": Color(30, 120, 80),
    "current_d": Color(56, 182, 255),
    "current_a": Color(80, 255, 160),
    "path_d": Color(255, 210, 60),
    "path_a": Color(255, 210, 60),
    "source": Color(255, 255, 255),
    "destination": Color(220, 70, 70),
    "grid_line": Color(35, 38, 50),
}

GRID_ROWS = 35
GRID_COLS = 35
SIDEBAR_W = 240
TOP_BAR_H = 52
BOTTOM_H = 36
GRID_GAP = 24
SPEED = 60


class Simulator:
    def __init__(self):
        self.grid = self._generate_grid(GRID_ROWS, GRID_COLS)
        self.grid[0][0].is_wall = False
        self.grid[GRID_ROWS - 1][GRID_COLS - 1].is_wall = False

        self.dijkstra = PathFinder(self.grid, self.grid[0][0], self.grid[GRID_ROWS - 1][GRID_COLS - 1], False)
        self.astar = PathFinder(self.grid, self.grid[0][0], self.grid[GRID_ROWS - 1][GRID_COLS - 1], True)

        self.dijkstra_done = False
        self.astar_done = False
        self.dijkstra_path = []
        self.astar_path = []
        self.dijkstra_steps = 0
        self.astar_steps = 0

        self.screen = None
        self.clock = pygame.time.Clock()
        self.font_sm = None
        self.font_md = None
        self.font_mono = None
        self.W = 1700
        self.H = 960

    @staticmethod
    def _generate_grid(rows, cols):
        return [[Cell(i, j, randint(1, 10) <= 1) for j in range(cols)] for i in range(rows)]

    def _grid_rect(self, side: str) -> pygame.Rect:
        available = self.W - SIDEBAR_W * 2 - 24
        gw = available // 2
        gh = self.H - TOP_BAR_H - BOTTOM_H
        if side == "left":
            return pygame.Rect(SIDEBAR_W, TOP_BAR_H, gw, gh)
        else:
            return pygame.Rect(SIDEBAR_W + gw + 24, TOP_BAR_H, gw, gh)

    def _draw_grid(self, pathfinder, grid_rect, current, path, visited_key, current_key, path_key):
        grid = pathfinder.grid
        rows = len(grid)
        cols = len(grid[0])
        cw = grid_rect.width / cols
        ch = grid_rect.height / rows
        path_set = set(path)

        for r in range(rows):
            for c in range(cols):
                cell = grid[r][c]
                x = grid_rect.x + c * cw
                y = grid_rect.y + r * ch
                rect = pygame.Rect(x, y, cw, ch)

                if cell.is_wall:
                    colour = COLOURS["wall"]
                elif cell == pathfinder.source:
                    colour = COLOURS["source"]
                elif cell == pathfinder.destination:
                    colour = COLOURS["destination"]
                elif cell in path_set:
                    colour = COLOURS[path_key]
                elif current and cell.row == current.row and cell.col == current.col:
                    colour = COLOURS[current_key]
                elif cell.visited:
                    colour = COLOURS[visited_key]
                else:
                    colour = COLOURS["unvisited"]

                pygame.draw.rect(self.screen, colour, rect)
                pygame.draw.rect(self.screen, COLOURS["grid_line"], rect, 1)

    def _draw_sidebar(self, x, label, accent, pathfinder, steps, path, done):
        rect = pygame.Rect(x, TOP_BAR_H, SIDEBAR_W, self.H - TOP_BAR_H - BOTTOM_H)
        pygame.draw.rect(self.screen, PANEL_BG, rect)

        lbl = self.font_md.render(label, True, accent)
        self.screen.blit(lbl, (x + 12, TOP_BAR_H + 12))

        step_txt = self.font_sm.render(f"steps: {steps}", True, TEXT_SEC)
        self.screen.blit(step_txt, (x + 12, TOP_BAR_H + 38))

        if done and path:
            pl = self.font_sm.render(f"path:  {len(path) - 1} cells", True, accent)
            self.screen.blit(pl, (x + 12, TOP_BAR_H + 56))
        elif done:
            pl = self.font_sm.render("unreachable", True, Color(200, 60, 60))
            self.screen.blit(pl, (x + 12, TOP_BAR_H + 56))
        else:
            pl = self.font_sm.render("searching...", True, TEXT_DIM)
            self.screen.blit(pl, (x + 12, TOP_BAR_H + 56))

        qh = self.font_sm.render("QUEUE  (cost, row, col)", True, TEXT_DIM)
        self.screen.blit(qh, (x + 12, TOP_BAR_H + 88))
        pygame.draw.line(self.screen, DIVIDER,
                         (x + 12, TOP_BAR_H + 104),
                         (x + SIDEBAR_W - 12, TOP_BAR_H + 104), 1)

        if not done:
            tmp = copy.copy(pathfinder.pqueue)
            shown = 0
            seen = set()
            while tmp and shown < 10:
                item = hq.heappop(tmp)
                cell = item[1] if isinstance(item, tuple) else item
                key = (cell.row, cell.col)
                if key in seen:
                    continue
                seen.add(key)
                cost = item[0] if isinstance(item, tuple) else cell.distance
                line = self.font_mono.render(
                    f"  {cost:5.1f}  ({cell.row:2d},{cell.col:2d})", True, TEXT_PRI)
                self.screen.blit(line, (x + 8, TOP_BAR_H + 112 + shown * 18))
                shown += 1
        else:
            finished = self.font_sm.render("complete", True, accent)
            self.screen.blit(finished, (x + 12, TOP_BAR_H + 112))


    def _draw_topbar(self):
        pygame.draw.rect(self.screen, PANEL_BG, pygame.Rect(0, 0, self.W, TOP_BAR_H))
        title = self.font_md.render("PATHFINDER  —  Dijkstra  vs  A*", True, TEXT_PRI)
        self.screen.blit(title, (self.W // 2 - title.get_width() // 2, 12))

        hint = self.font_sm.render("R — new maze    Q — quit", True, TEXT_DIM)
        self.screen.blit(hint, (self.W - hint.get_width() - 16, 16))

    def _draw_bottombar(self):
        y = self.H - BOTTOM_H
        pygame.draw.rect(self.screen, PANEL_BG, pygame.Rect(0, y, self.W, BOTTOM_H))

        # Legend
        items = [
            (COLOURS["source"], "source"),
            (COLOURS["destination"], "destination"),
            (COLOURS["visited_d"], "visited (D)"),
            (COLOURS["visited_a"], "visited (A*)"),
            (COLOURS["path_d"], "path"),
            (COLOURS["wall"], "wall"),
        ]
        lx = 16
        for colour, name in items:
            pygame.draw.rect(self.screen, colour, pygame.Rect(lx, y + 9, 12, 12))
            pygame.draw.rect(self.screen, DIVIDER, pygame.Rect(lx, y + 9, 12, 12), 1)
            lbl = self.font_sm.render(name, True, TEXT_SEC)
            self.screen.blit(lbl, (lx + 16, y + 9))
            lx += lbl.get_width() + 36

    def _draw_divider(self):
        mid = SIDEBAR_W + (self.W - SIDEBAR_W * 2 - 24) // 2 + 12
        pygame.draw.line(self.screen, DIVIDER, (mid, TOP_BAR_H), (mid, self.H - BOTTOM_H), 1)

    def _reset(self):
        self.grid = self._generate_grid(GRID_ROWS, GRID_COLS)
        self.grid[0][0].is_wall = False
        self.grid[GRID_ROWS - 1][GRID_COLS - 1].is_wall = False
        self.dijkstra = PathFinder(self.grid, self.grid[0][0], self.grid[GRID_ROWS - 1][GRID_COLS - 1], False)
        self.astar = PathFinder(self.grid, self.grid[0][0], self.grid[GRID_ROWS - 1][GRID_COLS - 1], True)
        self.dijkstra_done = False
        self.astar_done = False
        self.dijkstra_path = []
        self.astar_path = []
        self.dijkstra_steps = 0
        self.astar_steps = 0
        return self.dijkstra.shortest_path(), self.astar.shortest_path()

    def simulate(self):
        pygame.init()
        pgfont.init()

        self.screen = pygame.display.set_mode((self.W, self.H))
        pygame.display.set_caption("Pathfinder — Dijkstra vs A*")

        self.font_sm = pgfont.SysFont("monospace", 13)
        self.font_md = pgfont.SysFont("monospace", 16, bold=True)
        self.font_mono = pgfont.SysFont("monospace", 13)

        dijkstra_gen, astar_gen = self._reset()
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        running = False
                    if event.key == pygame.K_r:
                        dijkstra_gen, astar_gen = self._reset()

            if not self.dijkstra_done:
                try:
                    next(dijkstra_gen)
                    self.dijkstra_steps += 1
                except StopIteration:
                    self.dijkstra_done = True
                    self.dijkstra_path = self.dijkstra.reconstruct_path()

            if not self.astar_done:
                try:
                    next(astar_gen)
                    self.astar_steps += 1
                except StopIteration:
                    self.astar_done = True
                    self.astar_path = self.astar.reconstruct_path()

            self.screen.fill(BG)

            gl = self._grid_rect("left")
            gr = self._grid_rect("right")

            self._draw_grid(self.dijkstra, gl,
                            self.dijkstra.current, self.dijkstra_path,
                            "visited_d", "current_d", "path_d")
            self._draw_grid(self.astar, gr,
                            self.astar.current, self.astar_path,
                            "visited_a", "current_a", "path_a")

            self._draw_sidebar(0, "DIJKSTRA", ACCENT_D,
                               self.dijkstra, self.dijkstra_steps,
                               self.dijkstra_path, self.dijkstra_done)
            self._draw_sidebar(self.W - SIDEBAR_W, "A*  (manhattan)", ACCENT_A,
                               self.astar, self.astar_steps,
                               self.astar_path, self.astar_done)

            self._draw_topbar()
            self._draw_bottombar()
            self._draw_divider()

            pygame.display.update()
            self.clock.tick(SPEED)

        pygame.quit()


if __name__ == "__main__":
    simulator = Simulator()
    simulator.simulate()
