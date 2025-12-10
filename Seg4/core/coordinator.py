# core/coordinator.py
import heapq
from settings import *
from utils.heuristics import Heuristics

class Coordinator:
    def __init__(self, grid, agents, enemies):
        self.grid = grid
        self.agents = agents
        self.enemies = enemies
        # 预约表：记录 {(time, node_index): True}
        # 为了哈希方便，我们存 node 对象或者 (row, col)
        self.reservation_table = set() 

    def clear_paths(self):
        for agent in self.agents:
            agent.reset()
            agent.path = []
        self.reservation_table.clear()

    # -----------------------------------------------------------
    # Mode 1: Naive (各自运行标准 A*)
    # -----------------------------------------------------------
    def solve_naive(self):
        self.clear_paths()
        for agent in self.agents:
            # 忽略所有约束，只找最短路
            path = self._astar_standard(agent.start_node, agent.end_node)
            agent.path = path

    def _astar_standard(self, start, end):
        open_set = []
        heapq.heappush(open_set, (0, 0, start))
        
        came_from = {}
        g_score = {node: float("inf") for row in self.grid.grid for node in row}
        g_score[start] = 0
        
        count = 0
        
        while open_set:
            _, _, curr = heapq.heappop(open_set)
            
            if curr == end:
                return self._reconstruct(came_from, curr)
            
            for neighbor in curr.neighbors:
                temp_g = g_score[curr] + 1
                if temp_g < g_score[neighbor]:
                    came_from[neighbor] = curr
                    g_score[neighbor] = temp_g
                    f = temp_g + Heuristics.manhattan(neighbor.get_pos(), end.get_pos())
                    count += 1
                    heapq.heappush(open_set, (f, count, neighbor))
        return []

    # -----------------------------------------------------------
    # Mode 2: Coordinated (时空 A* + 预约表 + 威胁回避)
    # -----------------------------------------------------------
    def solve_coordinated(self):
        self.clear_paths()
        
        # 按 Agent ID 顺序规划 (简单的优先级：ID小的先走)
        for agent in self.agents:
            # Space-Time A*
            path = self._astar_spacetime(agent)
            agent.path = path
            
            # 将规划好的路径写入预约表，阻止后续 Agent 占用
            for t, node in enumerate(path):
                self.reservation_table.add((t, node))
            
            # 终点驻留保护：到达终点后，假设它一直停在那里
            if path:
                final_t = len(path)
                final_node = path[-1]
                for t in range(final_t, final_t + 50): # 保护未来50帧
                    self.reservation_table.add((t, final_node))

    def _astar_spacetime(self, agent):
        start = agent.start_node
        end = agent.end_node
        
        # State: (node, time)
        open_set = []
        count = 0
        # Priority: (f_score, count, node, time)
        heapq.heappush(open_set, (0, count, start, 0))
        
        came_from = {} # Key: (node, time) -> Value: (prev_node, prev_time)
        g_score = {}   # Key: (node, time) -> Value: cost
        g_score[(start, 0)] = 0
        
        # 限制搜索深度防止死循环
        max_time = 200 
        
        while open_set:
            f, _, curr_node, curr_time = heapq.heappop(open_set)
            
            # 到达目标？注意：我们允许在该点等待，所以只要当前是end节点即可
            if curr_node == end:
                return self._reconstruct_spacetime(came_from, curr_node, curr_time)
            
            if curr_time >= max_time: continue

            # 生成动作：移动到邻居 OR 原地等待
            next_time = curr_time + 1
            candidates = []
            
            # 1. 移动
            for neighbor in curr_node.neighbors:
                candidates.append((neighbor, 1)) # cost = 1
            
            # 2. 等待 (Wait)
            candidates.append((curr_node, WAIT_PENALTY)) # 等待有惩罚，鼓励移动
            
            for next_node, move_cost in candidates:
                # [核心逻辑 1] 预约表检查 (碰撞避免)
                if (next_time, next_node) in self.reservation_table:
                    continue
                
                # [核心逻辑 2] 威胁启发式 (战术规避)
                threat_cost = 0
                for enemy in self.enemies:
                    dist = Heuristics.euclidean(next_node.get_pos(), enemy.node.get_pos())
                    if dist <= enemy.radius:
                        # 距离越近，惩罚越高
                        threat_cost += THREAT_PENALTY * (1 - dist / (enemy.radius + 1))
                
                new_g = g_score[(curr_node, curr_time)] + move_cost + threat_cost
                
                if (next_node, next_time) not in g_score or new_g < g_score[(next_node, next_time)]:
                    g_score[(next_node, next_time)] = new_g
                    
                    h = Heuristics.manhattan(next_node.get_pos(), end.get_pos())
                    # f = g + h
                    count += 1
                    heapq.heappush(open_set, (new_g + h, count, next_node, next_time))
                    came_from[(next_node, next_time)] = (curr_node, curr_time)
                    
        return [] # No path found

    def _reconstruct(self, came_from, current):
        path = []
        while current in came_from:
            path.append(current)
            current = came_from[current]
        path.append(current)
        path.reverse()
        return path

    def _reconstruct_spacetime(self, came_from, curr_node, curr_time):
        path = []
        curr = (curr_node, curr_time)
        while curr in came_from:
            path.append(curr[0]) # 只取 node，丢弃 time
            curr = came_from[curr]
        path.append(curr[0])
        path.reverse()
        return path