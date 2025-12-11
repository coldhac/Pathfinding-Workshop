# core/pathfinder.py
import heapq
import pygame
from settings import *

# --- 基类：标准 A* (Segment 2 原版逻辑) ---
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
            # Segment 2/3 的通用逻辑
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

    def draw(self, surface, show_smooth=False):
        # 绘制 Closed Set
        for node in self.closed_set:
            if node != self.start and node != self.end:
                node.draw(surface, LIGHT_GRAY)
        
        # 绘制 Open Set
        for node in self.open_set_hash:
            if node != self.start and node != self.end:
                node.draw(surface, CYAN)

        # 绘制路径
        for node in self.path:
            if node != self.start and node != self.end:
                node.draw(surface, BLUE)

# --- 扩展：JPS Pathfinder (针对 Slide 8 优化) ---
class JPSPathfinder(Pathfinder):
    def __init__(self, grid, start_node, end_node, heuristic_func):
        super().__init__(grid, start_node, end_node, heuristic_func)
        # JPS 的 OpenSet 节点通常很少，用紫色区分
        self.visual_color = PURPLE 

    def step(self):
        if not self.open_set or self.finished:
            return False

        current = heapq.heappop(self.open_set)[2]
        self.open_set_hash.remove(current)
        self.nodes_explored += 1 # 这里的计数是“跳点”的数量，远少于 A*

        if current == self.end:
            self.reconstruct_path()
            self.finished = True
            return True

        self.closed_set.add(current)

        # JPS 核心：不遍历所有邻居，而是寻找跳点 (Successors)
        successors = self.identify_successors(current)
        
        for neighbor in successors:
            # 在 JPS 中，neighbor 已经是远处的跳点，我们需要计算两点间的距离作为 cost
            dist = self.heuristic(current.get_pos(), neighbor.get_pos()) # Euclidean/Chebyshev
            temp_g_score = self.g_score[current] + dist
            
            if temp_g_score < self.g_score[neighbor]:
                self.came_from[neighbor] = current
                self.g_score[neighbor] = temp_g_score
                h_score = self.heuristic(neighbor.get_pos(), self.end.get_pos())
                self.f_score[neighbor] = temp_g_score + h_score
                
                if neighbor not in self.open_set_hash and neighbor not in self.closed_set:
                    self.count += 1
                    heapq.heappush(self.open_set, (self.f_score[neighbor], self.count, neighbor))
                    self.open_set_hash.add(neighbor)
        return True

    def identify_successors(self, current):
        successors = []
        neighbors = self.prune_neighbors(current)
        
        for neighbor in neighbors:
            # 计算方向
            dx = neighbor.col - current.col
            dy = neighbor.row - current.row
            
            jump_point = self.jump(current, dx, dy)
            if jump_point:
                successors.append(jump_point)
        return successors

    def prune_neighbors(self, node):
        """根据进入方向剪枝"""
        if node not in self.came_from:
            # 起点：返回所有 walkable 邻居
            return [n for n, _ in node.neighbors]
        
        parent = self.came_from[node]
        dx = (node.col - parent.col) // max(abs(node.col - parent.col), 1)
        dy = (node.row - parent.row) // max(abs(node.row - parent.row), 1)
        
        neighbors = []
        
        # 辅助函数：安全获取节点
        def is_walkable(r, c):
            n = self.grid.get_node(r, c)
            return n and n.walkable

        if dx != 0 and dy != 0: # 对角线移动
            if is_walkable(node.row + dy, node.col + dx): neighbors.append(self.grid.get_node(node.row + dy, node.col + dx))
            if is_walkable(node.row + dy, node.col): neighbors.append(self.grid.get_node(node.row + dy, node.col))
            if is_walkable(node.row, node.col + dx): neighbors.append(self.grid.get_node(node.row, node.col + dx))
            # 强制邻居检查
            if not is_walkable(node.row, node.col - dx) and is_walkable(node.row + dy, node.col - dx):
                neighbors.append(self.grid.get_node(node.row + dy, node.col - dx))
            if not is_walkable(node.row - dy, node.col) and is_walkable(node.row - dy, node.col + dx):
                neighbors.append(self.grid.get_node(node.row - dy, node.col + dx))
                
        else: # 直线移动
            if dx != 0: # 水平
                if is_walkable(node.row, node.col + dx): neighbors.append(self.grid.get_node(node.row, node.col + dx))
                if not is_walkable(node.row - 1, node.col) and is_walkable(node.row - 1, node.col + dx):
                    neighbors.append(self.grid.get_node(node.row - 1, node.col + dx))
                if not is_walkable(node.row + 1, node.col) and is_walkable(node.row + 1, node.col + dx):
                    neighbors.append(self.grid.get_node(node.row + 1, node.col + dx))
            else: # 垂直
                if is_walkable(node.row + dy, node.col): neighbors.append(self.grid.get_node(node.row + dy, node.col))
                if not is_walkable(node.row, node.col - 1) and is_walkable(node.row + dy, node.col - 1):
                    neighbors.append(self.grid.get_node(node.row + dy, node.col - 1))
                if not is_walkable(node.row, node.col + 1) and is_walkable(node.row + dy, node.col + 1):
                    neighbors.append(self.grid.get_node(node.row + dy, node.col + 1))
                    
        return neighbors

    def jump(self, current, dx, dy):
        """递归(或循环)寻找跳点"""
        r, c = current.row + dy, current.col + dx
        
        # 边界与障碍检查
        node = self.grid.get_node(r, c)
        if not node or not node.walkable:
            return None
        
        if node == self.end:
            return node
        
        # 检查强制邻居 (Forced Neighbors)
        # 如果有强制邻居，则当前点是一个跳点
        if dx != 0 and dy != 0: # 对角线
            # 检查水平分量的强制邻居
            if (not self.grid.get_node(r - dy, c) or not self.grid.get_node(r - dy, c).walkable) and \
               (self.grid.get_node(r - dy, c + dx) and self.grid.get_node(r - dy, c + dx).walkable):
                return node
            # 检查垂直分量的强制邻居
            if (not self.grid.get_node(r, c - dx) or not self.grid.get_node(r, c - dx).walkable) and \
               (self.grid.get_node(r + dy, c - dx) and self.grid.get_node(r + dy, c - dx).walkable):
                return node
            
            # 对角线还需要检查水平和垂直方向是否有跳点
            if self.jump(node, dx, 0) or self.jump(node, 0, dy):
                return node
                
        else: # 直线
            if dx != 0: # 水平
                if (not self.grid.get_node(r - 1, c) or not self.grid.get_node(r - 1, c).walkable) and \
                   (self.grid.get_node(r - 1, c + dx) and self.grid.get_node(r - 1, c + dx).walkable):
                    return node
                if (not self.grid.get_node(r + 1, c) or not self.grid.get_node(r + 1, c).walkable) and \
                   (self.grid.get_node(r + 1, c + dx) and self.grid.get_node(r + 1, c + dx).walkable):
                    return node
            else: # 垂直
                if (not self.grid.get_node(r, c - 1) or not self.grid.get_node(r, c - 1).walkable) and \
                   (self.grid.get_node(r + dy, c - 1) and self.grid.get_node(r + dy, c - 1).walkable):
                    return node
                if (not self.grid.get_node(r, c + 1) or not self.grid.get_node(r, c + 1).walkable) and \
                   (self.grid.get_node(r + dy, c + 1) and self.grid.get_node(r + dy, c + 1).walkable):
                    return node

        # 没发现特殊情况，继续跳
        return self.jump(node, dx, dy)

    def draw(self, surface, show_smooth=False):
        # 复用父类画法，但覆盖颜色
        for node in self.closed_set:
            if node != self.start and node != self.end:
                node.draw(surface, LIGHT_GRAY)
        
        # 重点：JPS 的 OpenSet 节点（跳点）用紫色画
        for node in self.open_set_hash:
            if node != self.start and node != self.end:
                node.draw(surface, self.visual_color)

        # 画路径（JPS的路径是跳点之间的连线，看起来像直线段）
        if len(self.path) > 1:
            points = [(n.x + TILE_SIZE//2, n.y + TILE_SIZE//2) for n in [self.start] + self.path]
            pygame.draw.lines(surface, BLUE, False, points, 3)