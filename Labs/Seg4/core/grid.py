# core/grid.py
import pygame
from settings import *

class Node:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = col * TILE_SIZE
        self.y = row * TILE_SIZE
        self.neighbors = []
        self.walkable = True
        
    def get_pos(self):
        return self.col, self.row

    def draw(self, surface):
        # 只画网格线，不画方块底色，保持画面干净
        pass

class Grid:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.grid = [[Node(i, j) for j in range(cols)] for i in range(rows)]

    def get_node(self, row, col):
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def update_neighbors(self):
        # 标准 4 方向连接
        for row in self.grid:
            for node in row:
                node.neighbors = []
                directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
                for dr, dc in directions:
                    n_row, n_col = node.row + dr, node.col + dc
                    neighbor = self.get_node(n_row, n_col)
                    if neighbor and neighbor.walkable:
                        node.neighbors.append(neighbor)

    def draw(self, surface):
        # 绘制淡色网格线
        for i in range(self.rows):
            pygame.draw.line(surface, GRID_LINES, (0, i * TILE_SIZE), (SCREEN_WIDTH, i * TILE_SIZE))
        for j in range(self.cols):
            pygame.draw.line(surface, GRID_LINES, (j * TILE_SIZE, 0), (j * TILE_SIZE, SCREEN_HEIGHT))