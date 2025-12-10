# core/replanners.py
import heapq
import pygame
from settings import *
from utils.heuristics import Heuristics

class BaseReplanner:
    def __init__(self, grid, start, end):
        self.grid = grid
        self.start = start
        self.end = end
        self.path = []
        self.nodes_explored = 0
        self.finished = False
        self.current_algo_name = "Base"
    def step(self): return False
    def draw(self, surface): pass

# ==========================================
# 1. Complete Replanning (A*) - 保持不变
# ==========================================
class CompleteReplanner(BaseReplanner):
    def __init__(self, grid, start, end):
        super().__init__(grid, start, end)
        self.current_algo_name = "Complete Replanning (A*)"
        self.open_set = []
        self.count = 0
        heapq.heappush(self.open_set, (0, self.count, self.start))
        self.came_from = {}
        self.g_score = {node: float("inf") for row in grid.grid for node in row}
        self.g_score[self.start] = 0
        self.f_score = {node: float("inf") for row in grid.grid for node in row}
        self.f_score[self.start] = Heuristics.manhattan(start.get_pos(), end.get_pos())
        self.open_set_hash = {self.start}
        self.closed_set = set()

    def step(self):
        if not self.open_set or self.finished: return False
        current = heapq.heappop(self.open_set)[2]
        self.open_set_hash.remove(current)
        self.nodes_explored += 1
        if current == self.end:
            self.reconstruct_path()
            self.finished = True
            return True
        self.closed_set.add(current)
        for neighbor, move_cost in current.neighbors:
            if not neighbor.walkable: continue
            temp_g = self.g_score[current] + move_cost
            if temp_g < self.g_score[neighbor]:
                self.came_from[neighbor] = current
                self.g_score[neighbor] = temp_g
                h = Heuristics.manhattan(neighbor.get_pos(), self.end.get_pos())
                self.f_score[neighbor] = temp_g + h
                if neighbor not in self.open_set_hash:
                    self.count += 1
                    heapq.heappush(self.open_set, (self.f_score[neighbor], self.count, neighbor))
                    self.open_set_hash.add(neighbor)
        return True

    def reconstruct_path(self):
        path = []
        curr = self.end
        while curr in self.came_from:
            path.append(curr)
            curr = self.came_from[curr]
        path.append(self.start)
        path.reverse()
        self.path = path

    def draw(self, surface):
        for node in self.closed_set: 
            if node != self.start and node != self.end: node.draw(surface, LIGHT_GRAY)
        for node in self.open_set_hash: 
            if node != self.start and node != self.end: node.draw(surface, CYAN)
        for node in self.path: 
            if node != self.start and node != self.end and node.walkable: node.draw(surface, BLUE)

# ... (CompleteReplanner 保持不变) ...

# ==========================================
# 2. Local Replanning (修复：属性初始化防止崩溃)
# ==========================================
class LocalReplanner(BaseReplanner):
    def __init__(self, grid, start, end, old_path):
        super().__init__(grid, start, end)
        self.current_algo_name = "Local Replanning"
        self.old_path = old_path
        
        # [关键修复] 先初始化为 None，防止后面提前返回导致属性不存在
        self.repair_start = None
        self.repair_end = None
        
        collision_index = -1
        for i, node in enumerate(self.old_path):
            if not node.walkable:
                collision_index = i
                break
        
        # 如果路径没有被阻挡 (collision_index == -1)，直接复用旧路径并返回
        if collision_index == -1: 
            self.path = self.old_path
            self.finished = True
            self.sub_planner = None
            self.prefix_path = self.old_path
            self.suffix_path = []
            return
        
        # 确定范围
        start_idx = max(0, collision_index - 4)
        end_idx = min(len(self.old_path) - 1, collision_index + 4)
        while end_idx < len(self.old_path) - 1 and not self.old_path[end_idx].walkable:
            end_idx += 1
            
        self.repair_start = self.old_path[start_idx]
        self.repair_end = self.old_path[end_idx]
        self.prefix_path = self.old_path[:start_idx] 
        self.suffix_path = self.old_path[end_idx+1:] 
        
        self.sub_planner = CompleteReplanner(grid, self.repair_start, self.repair_end)

    def step(self):
        if self.finished: return False
        if not self.sub_planner: return False
        busy = self.sub_planner.step()
        self.nodes_explored = self.sub_planner.nodes_explored
        if not busy: 
            if self.sub_planner.finished:
                self.path = self.prefix_path + self.sub_planner.path + self.suffix_path
            else:
                self.path = self.old_path
            self.finished = True
            return False
        return True

    def draw(self, surface):
        safe_color = (100, 100, 200)
        for node in self.prefix_path: 
            if node.walkable and node != self.start: node.draw(surface, safe_color)
        for node in self.suffix_path: 
            if node.walkable and node != self.end: node.draw(surface, safe_color)

        if not self.sub_planner: return

        for node in self.sub_planner.closed_set:
            if node != self.repair_start and node != self.repair_end:
                node.draw(surface, LIGHT_GRAY)
        for node in self.sub_planner.open_set_hash:
            if node != self.repair_start and node != self.repair_end:
                node.draw(surface, CYAN)

        if self.finished:
            for node in self.sub_planner.path:
                if node != self.repair_start and node != self.repair_end and node.walkable:
                    node.draw(surface, BLUE)

# ==========================================
# 3. D* Lite (Strict Implementation) - 修复初始化顺序
# ==========================================
class DStarLiteReplanner(BaseReplanner):
    def __init__(self, grid, start, end):
        super().__init__(grid, start, end)
        self.current_algo_name = "D* Lite"
        
        # 1. 核心数据结构
        self.g = {}
        self.rhs = {}
        self.U = [] 
        self.U_dict = {} 
        
        # 初始化所有节点
        for row in grid.grid:
            for node in row:
                self.g[node] = float('inf')
                self.rhs[node] = float('inf')
        
        # [关键修复] 先初始化 km，因为 calculate_key 需要用到它
        self.km = 0 
        self.current_node = None
        self.processing_state = "" 

        # D* Lite 是反向搜索：初始化 Goal
        self.rhs[self.end] = 0
        
        # 现在调用 insert 安全了，因为 self.km 已经存在
        self.insert(self.end, self.calculate_key(self.end))
        
        # 首次运行：快速计算初始路径
        self.compute_shortest_path_fast()
        self.extract_path()
        self.nodes_explored = 0 

    def calculate_key(self, u):
        # Key = [min(g, rhs) + h + km, min(g, rhs)]
        min_val = min(self.g[u], self.rhs[u])
        h = Heuristics.manhattan(u.get_pos(), self.start.get_pos())
        return (min_val + h + self.km, min_val)

    def insert(self, u, key):
        heapq.heappush(self.U, (key, u.col * 1000 + u.row, u)) 
        self.U_dict[u] = key

    def update_vertex(self, u):
        if u != self.end:
            min_rhs = float('inf')
            for neighbor, _ in u.neighbors:
                cost = 1 
                if not u.walkable or not neighbor.walkable:
                    cost = float('inf')
                
                if self.g[neighbor] + cost < min_rhs:
                    min_rhs = self.g[neighbor] + cost
            self.rhs[u] = min_rhs

        if u in self.U_dict:
            del self.U_dict[u] 
            
        if self.g[u] != self.rhs[u]:
            self.insert(u, self.calculate_key(u))

    def on_map_change(self, changed_nodes):
        self.finished = False
        self.nodes_explored = 0
        
        # D* Lite 的 km (Key Modifier) 更新逻辑：
        # 这里为了简化演示，我们假设 heuristic 是一致的，不需要大幅修改 km
        # 在完整版中，如果有大幅移动，km = km + heuristic(last_start, new_start)
        # 本 Demo 起点固定，故 km 保持不变或简单处理
        
        affected_nodes = set()
        for node in changed_nodes:
            if not node.walkable:
                self.g[node] = float('inf')
                self.rhs[node] = float('inf')
            affected_nodes.add(node)
            for neighbor, _ in node.neighbors:
                affected_nodes.add(neighbor)
        
        for node in affected_nodes:
            self.update_vertex(node)

    def step(self):
        # [修改] 将内部步数限制改为 1
        # 这样每次调用只处理一个节点，速度完全由 main.py 的调用频率决定
        steps = 0
        max_steps = 1 
        
        while self.U and steps < max_steps:
            # 1. 取出堆顶
            k_old, _, u = self.U[0]
            k_start = self.calculate_key(self.start)
            
            # 2. 终止条件
            if (k_old >= k_start) and (self.rhs[self.start] == self.g[self.start]):
                self.finished = True
                self.extract_path()
                return False

            # 3. Pop
            k_old, _, u = heapq.heappop(self.U)
            
            # 幽灵节点过滤
            if u in self.U_dict and self.U_dict[u] != k_old: continue
            if u not in self.U_dict: continue
            del self.U_dict[u]
            
            self.current_node = u
            self.nodes_explored += 1
            steps += 1
            
            # 4. Expansion Logic
            k_new = self.calculate_key(u)
            
            if k_old < k_new:
                self.insert(u, k_new)
            elif self.g[u] > self.rhs[u]:
                self.processing_state = "LOWER"
                self.g[u] = self.rhs[u]
                for s, _ in u.neighbors: self.update_vertex(s)
            else:
                self.processing_state = "RAISE"
                self.g[u] = float('inf')
                self.update_vertex(u) 
                for s, _ in u.neighbors: self.update_vertex(s)

        if not self.U:
            self.finished = True
            self.extract_path()
            return False
            
        return True

    def compute_shortest_path_fast(self):
        limit = 0
        max_limit = 100000 
        
        while self.U and limit < max_limit:
            limit += 1
            k_old, _, u = self.U[0]
            k_start = self.calculate_key(self.start)
            
            if (k_old >= k_start) and (self.rhs[self.start] == self.g[self.start]):
                break
            
            k_old, _, u = heapq.heappop(self.U)
            
            if u in self.U_dict and self.U_dict[u] != k_old: continue
            if u not in self.U_dict: continue
            del self.U_dict[u]
            
            k_new = self.calculate_key(u)
            if k_old < k_new:
                self.insert(u, k_new)
            elif self.g[u] > self.rhs[u]:
                self.g[u] = self.rhs[u]
                for s, _ in u.neighbors: self.update_vertex(s)
            else:
                self.g[u] = float('inf')
                self.update_vertex(u) 
                for s, _ in u.neighbors: self.update_vertex(s)

    def extract_path(self):
        path = []
        curr = self.start
        path.append(curr)
        steps = 0
        
        if self.g[self.start] == float('inf'):
            self.path = []
            return

        while curr != self.end and steps < 2000:
            if not curr.walkable: break
            min_cost = float('inf')
            next_node = None
            
            for neighbor, _ in curr.neighbors:
                if not neighbor.walkable: continue
                cost = 1
                total = cost + self.g[neighbor]
                if total < min_cost:
                    min_cost = total
                    next_node = neighbor
            
            if next_node and min_cost != float('inf'):
                curr = next_node
                path.append(curr)
            else:
                break
            steps += 1
        self.path = path

    def draw(self, surface):
        for u in self.U_dict: 
             if u != self.start and u != self.end:
                 u.draw(surface, COLOR_D_INCONSISTENT)
        
        if self.current_node:
            color = COLOR_D_RAISE if self.processing_state == "RAISE" else COLOR_D_LOWER
            self.current_node.draw(surface, color)
            pygame.draw.rect(surface, COLOR_D_PROCESSING, (self.current_node.x, self.current_node.y, TILE_SIZE, TILE_SIZE), 2)