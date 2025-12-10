# core/grid.py
import pygame
import math
from settings import *

class Node:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = col * TILE_SIZE
        self.y = row * TILE_SIZE
        # neighbors存储元组: (neighbor_node, move_cost)
        self.neighbors = [] 
        self.walkable = True
        self.weight = 1  # 基础地形权重 (预留给Segment 3)
        
    def get_pos(self):
        return self.col, self.row

    def draw(self, surface, color):
        pygame.draw.rect(surface, color, (self.x, self.y, TILE_SIZE - 1, TILE_SIZE - 1))

class Grid:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.grid = [[Node(i, j) for j in range(cols)] for i in range(rows)]

    def get_node(self, row, col):
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def update_neighbors(self, type="4-way"):
        """
        根据算法类型更新邻居连接方式
        type: "4-way" (Manhattan/Dijkstra) | "8-way-uniform" (Chebyshev) | "8-way-real" (Euclidean)
        """
        for row in self.grid:
            for node in row:
                node.neighbors = []
                if not node.walkable: continue
                
                # 基础4方向
                directions = [(-1, 0), (1, 0), (0, -1), (0, 1)] # 上下左右
                # 8方向增量
                diagonals = [(-1, -1), (-1, 1), (1, -1), (1, 1)] 

                # 1. 添加正交邻居 (代价 1)
                for dr, dc in directions:
                    self._add_neighbor(node, dr, dc, cost=1)
                
                # 2. 如果是8方向，添加对角线
                if "8-way" in type:
                    # Chebyshev: 对角线代价 = 1
                    # Euclidean: 对角线代价 = sqrt(2) ≈ 1.414
                    diag_cost = 1 if type == "8-way-uniform" else 1.414
                    
                    for dr, dc in diagonals:
                         self._add_neighbor(node, dr, dc, cost=diag_cost)

    def _add_neighbor(self, node, dr, dc, cost):
        n_row, n_col = node.row + dr, node.col + dc
        neighbor = self.get_node(n_row, n_col)
        if neighbor and neighbor.walkable:
            node.neighbors.append((neighbor, cost))

    def draw(self, surface):
        # 仅绘制网格线，稍微淡一点
        for i in range(self.rows):
            pygame.draw.line(surface, GRID_LINES, (0, i * TILE_SIZE), (SCREEN_WIDTH, i * TILE_SIZE))
        for j in range(self.cols):
            pygame.draw.line(surface, GRID_LINES, (j * TILE_SIZE, 0), (j * TILE_SIZE, SCREEN_HEIGHT))