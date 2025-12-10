# core/pathfinder.py
import heapq
import pygame
from settings import *

class Pathfinder:
    def __init__(self, grid, start_node, end_node, heuristic_func):
        self.grid = grid
        self.start = start_node
        self.end = end_node
        self.heuristic = heuristic_func
        
        self.open_set = [] 
        self.count = 0 
        heapq.heappush(self.open_set, (0, self.count, self.start))
        
        self.came_from = {}
        self.g_score = {node: float("inf") for row in grid.grid for node in row}
        self.g_score[self.start] = 0
        
        self.f_score = {node: float("inf") for row in grid.grid for node in row}
        self.f_score[self.start] = self.heuristic(self.start.get_pos(), self.end.get_pos())
        
        self.open_set_hash = {self.start}
        self.closed_set = set()
        self.path = []
        self.smoothed_path = [] # 存储平滑后的直线路径点
        self.finished = False
        self.nodes_explored = 0

    def step(self):
        """执行一步算法"""
        if not self.open_set or self.finished:
            return False 

        current = heapq.heappop(self.open_set)[2]
        self.open_set_hash.remove(current)
        self.nodes_explored += 1

        if current == self.end:
            self.reconstruct_path()
            self.finished = True
            return True

        self.closed_set.add(current)

        for neighbor, move_cost in current.neighbors:
            # g_score更新：现在move_cost可能是1 或 1.414
            temp_g_score = self.g_score[current] + (move_cost * neighbor.weight)

            if temp_g_score < self.g_score[neighbor]:
                self.came_from[neighbor] = current
                self.g_score[neighbor] = temp_g_score
                h_score = self.heuristic(neighbor.get_pos(), self.end.get_pos())
                self.f_score[neighbor] = temp_g_score + h_score
                
                if neighbor not in self.open_set_hash:
                    self.count += 1
                    heapq.heappush(self.open_set, (self.f_score[neighbor], self.count, neighbor))
                    self.open_set_hash.add(neighbor)
                    if neighbor in self.closed_set:
                        self.closed_set.remove(neighbor)
        return True

    def reconstruct_path(self):
        current = self.end
        while current in self.came_from:
            self.path.append(current)
            current = self.came_from[current]
        self.path.reverse()
        
        # 路径生成后，执行平滑 (仅用于Euclidean视觉优化)
        # 这里仅仅是一个简单的后处理，用于教学演示 "任意角度" 的概念
        self.smoothed_path = [self.start.get_pos()]
        # (实际平滑逻辑在 main.py 调用或单独处理，为了保持 Pathfinder 纯净，
        # 我们这里只存储原始 grid path，main中决定是否绘制平滑线)

    def draw(self, surface, show_smooth=False):
        # 1. 绘制 Closed Set
        for node in self.closed_set:
            if node != self.start and node != self.end:
                node.draw(surface, LIGHT_GRAY)
        
        # 2. 绘制 Open Set
        for node in self.open_set_hash:
            if node != self.start and node != self.end:
                node.draw(surface, CYAN)

        # 3. 绘制 Grid 路径 (蓝色方块)
        if not show_smooth:
            for node in self.path:
                if node != self.start and node != self.end:
                    node.draw(surface, BLUE)
        else:
            # 绘制平滑线 (Euclidean 模式)
            if len(self.path) > 1:
                # 简单画一条连接所有路径中心点的线，或者使用真正的LineOfSight逻辑
                # 这里为了简单展示“非网格化”，我们直接画连线
                points = [(n.x + TILE_SIZE//2, n.y + TILE_SIZE//2) for n in [self.start] + self.path]
                if len(points) >= 2:
                    pygame.draw.lines(surface, ORANGE, False, points, 4)