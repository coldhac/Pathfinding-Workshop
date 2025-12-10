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
        # 记录 A* 实际探索的 G 值
        self.g_score = {node: float("inf") for row in grid.grid for node in row}
        self.g_score[self.start] = 0
        
        self.f_score = {node: float("inf") for row in grid.grid for node in row}
        self.f_score[self.start] = self.heuristic(self.start.get_pos(), self.end.get_pos())
        
        self.open_set_hash = {self.start}
        self.closed_set = set()
        self.path = []
        self.finished = False
        self.nodes_explored = 0

    def step(self):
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

        for neighbor, move_mult in current.neighbors:
            move_cost = move_mult * neighbor.base_weight
            temp_g_score = self.g_score[current] + move_cost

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

    def draw(self, surface, show_smooth=False):
        # 普通模式下，只绘制 OpenSet (Cyan) 和 ClosedSet (Gray)
        # 注意：如果有全图热力图，通常我们就不画 Open/Closed 颜色了，否则会遮挡热力图
        # 这里我们只画路径
        
        # 1. 绘制 Open/Closed (仅当没有热力图覆盖时，或者叠加显示)
        # 为了简洁，我们把这部分逻辑移交给 main.py 控制
        # 如果不开热力图，这里绘制探索过程：
        pass # 逻辑在 Main 中统一处理以免冲突

    @staticmethod
    def get_heat_color(g_val, max_g):
        """工具函数：生成颜色"""
        if g_val == float('inf'): return None
        if max_g == 0: max_g = 1
        
        ratio = min(g_val / max_g, 1.0)
        
        # 颜色插值: Blue (Low Cost) -> Red (High Cost)
        r = int(BLUE[0] + (RED[0] - BLUE[0]) * ratio)
        g = int(BLUE[1] + (RED[1] - BLUE[1]) * ratio)
        b = int(BLUE[2] + (RED[2] - BLUE[2]) * ratio)
        return (r, g, b)

    @staticmethod
    def run_flood_fill(grid, start_node):
        """
        运行一次全图 Dijkstra 泛洪，用于生成背景热力图。
        这不会影响当前的 A* 实例，只返回一个 {node: g_score} 字典。
        """
        flood_g = {node: float("inf") for row in grid.grid for node in row}
        flood_g[start_node] = 0
        
        # 修复点：增加 count 以避免直接比较 Node 对象
        count = 0 
        pq = [(0, count, start_node)] 
        
        visited = set()
        max_g = 1
        
        while pq:
            # 修复点：解包时忽略中间的 count
            curr_g, _, current = heapq.heappop(pq)
            
            if current in visited: continue
            visited.add(current)
            
            if curr_g > max_g: max_g = curr_g
            
            for neighbor, move_mult in current.neighbors:
                move_cost = move_mult * neighbor.base_weight
                new_cost = curr_g + move_cost
                
                if new_cost < flood_g[neighbor]:
                    flood_g[neighbor] = new_cost
                    # 修复点：入堆时加入 count
                    count += 1
                    heapq.heappush(pq, (new_cost, count, neighbor))
                    
        return flood_g, max_g