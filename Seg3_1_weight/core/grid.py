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
        
        # 地形属性
        self.terrain_type = "plain" # plain, road, swamp, wall
        self.base_weight = COST_PLAIN 
        self.walkable = True
        
    def set_terrain(self, terrain_type):
        self.terrain_type = terrain_type
        if terrain_type == "wall":
            self.walkable = False
            self.base_weight = float('inf')
        else:
            self.walkable = True
            if terrain_type == "road":
                self.base_weight = COST_ROAD
            elif terrain_type == "plain":
                self.base_weight = COST_PLAIN
            elif terrain_type == "swamp":
                self.base_weight = COST_SWAMP

    def get_pos(self):
        return self.col, self.row

    def draw(self, surface, override_color=None):
        """
        绘制节点。
        override_color: 用于算法可视化（如OpenSet颜色），如果为None则显示地形原色
        """
        if override_color:
            color = override_color
        else:
            # 根据地形决定颜色
            if self.terrain_type == "wall":
                color = COLOR_WALL
            elif self.terrain_type == "road":
                color = COLOR_ROAD
            elif self.terrain_type == "swamp":
                color = COLOR_SWAMP
            else:
                color = COLOR_PLAIN # Default
                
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
        for row in self.grid:
            for node in row:
                node.neighbors = []
                if not node.walkable: continue
                
                directions = [(-1, 0), (1, 0), (0, -1), (0, 1)] 
                diagonals = [(-1, -1), (-1, 1), (1, -1), (1, 1)] 

                for dr, dc in directions:
                    self._add_neighbor(node, dr, dc, cost_multiplier=1)
                
                if "8-way" in type:
                    diag_mult = 1 if type == "8-way-uniform" else 1.414
                    for dr, dc in diagonals:
                         self._add_neighbor(node, dr, dc, cost_multiplier=diag_mult)

    def _add_neighbor(self, node, dr, dc, cost_multiplier):
        n_row, n_col = node.row + dr, node.col + dc
        neighbor = self.get_node(n_row, n_col)
        if neighbor and neighbor.walkable:
            # 关键点：移动代价 = 距离乘数 * 目标地形权重
            # 例如：斜向(1.414) 走进 沼泽(10) = 14.14
            node.neighbors.append((neighbor, cost_multiplier))

    def draw(self, surface):
        # 绘制所有格子的地形底色
        for row in self.grid:
            for node in row:
                node.draw(surface)
                
        # 绘制网格线
        for i in range(self.rows):
            pygame.draw.line(surface, GRID_LINES, (0, i * TILE_SIZE), (SCREEN_WIDTH, i * TILE_SIZE))
        for j in range(self.cols):
            pygame.draw.line(surface, GRID_LINES, (j * TILE_SIZE, 0), (j * TILE_SIZE, SCREEN_HEIGHT))