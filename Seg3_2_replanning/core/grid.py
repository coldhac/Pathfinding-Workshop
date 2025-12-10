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
        
        self.terrain_type = "plain"
        self.base_weight = COST_PLAIN 
        self.walkable = True
        
        # D* Lite 数据
        self.g = float('inf')
        self.rhs = float('inf')
        self.key = (float('inf'), float('inf'))
        
    def set_terrain(self, terrain_type):
        self.terrain_type = terrain_type
        if terrain_type == "wall":
            self.walkable = False
            self.base_weight = float('inf')
        else:
            self.walkable = True
            if terrain_type == "road": self.base_weight = COST_ROAD
            elif terrain_type == "plain": self.base_weight = COST_PLAIN
            elif terrain_type == "swamp": self.base_weight = COST_SWAMP

    def get_pos(self):
        return self.col, self.row

    def draw(self, surface, override_color=None):
        """通用绘制"""
        if override_color:
            color = override_color
        else:
            if self.terrain_type == "wall": color = COLOR_WALL
            elif self.terrain_type == "road": color = COLOR_ROAD
            elif self.terrain_type == "swamp": color = COLOR_SWAMP
            else: color = COLOR_PLAIN 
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

    def update_neighbors(self):
        # 4 方向
        for row in self.grid:
            for node in row:
                node.neighbors = []
                # 注意：即使是墙，我们也需要邻居关系来传播 D* 消息，
                # 但在 A* 中我们通常跳过不可行走的。
                # 为了兼容两者，我们在这里保留邻居，但在 A* 算法内部判断 walkable
                
                directions = [(-1, 0), (1, 0), (0, -1), (0, 1)] 
                for dr, dc in directions:
                    n_row, n_col = node.row + dr, node.col + dc
                    neighbor = self.get_node(n_row, n_col)
                    if neighbor:
                        # 存储 (neighbor, cost)
                        # 注意：如果 neighbor 是墙，cost 会是 inf
                        node.neighbors.append((neighbor, neighbor.base_weight))

    def draw(self, surface):
        """只绘制网格底色和非墙体地形"""
        for row in self.grid:
            for node in row:
                # 关键修改：如果是墙，先不画（或者只画个底色），留给 main 在最上层画
                if node.terrain_type != "wall":
                    node.draw(surface)
                else:
                    # 墙体位置暂时画空白或默认背景，防止透出奇怪颜色
                    pygame.draw.rect(surface, WHITE, (node.x, node.y, TILE_SIZE, TILE_SIZE))

        # 网格线
        for i in range(self.rows):
            pygame.draw.line(surface, GRID_LINES, (0, i * TILE_SIZE), (SCREEN_WIDTH, i * TILE_SIZE))
        for j in range(self.cols):
            pygame.draw.line(surface, GRID_LINES, (j * TILE_SIZE, 0), (j * TILE_SIZE, SCREEN_HEIGHT))

    def draw_walls(self, surface):
        """专门用于在最上层绘制墙壁"""
        for row in self.grid:
            for node in row:
                if node.terrain_type == "wall":
                    # 黑色墙体
                    pygame.draw.rect(surface, COLOR_WALL, (node.x, node.y, TILE_SIZE - 1, TILE_SIZE - 1))