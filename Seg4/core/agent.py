# core/agent.py
import pygame
from settings import *

class Agent:
    def __init__(self, id, start_node, end_node):
        self.id = id
        self.start_node = start_node
        self.end_node = end_node
        self.current_node = start_node
        self.path = [] # 路径列表 [Node, Node, ...]
        self.path_step = 0 
        self.finished = False

    def reset(self):
        self.current_node = self.start_node
        self.path_step = 0
        self.finished = False

    def update(self):
        """动画更新逻辑：一步步沿着路径走"""
        if not self.path: return

        if self.path_step < len(self.path):
            self.current_node = self.path[self.path_step]
            self.path_step += 1
        else:
            self.finished = True
            # 保持在终点
            self.current_node = self.path[-1]

    def draw(self, surface):
        # 绘制蓝色圆形单位
        cx = self.current_node.x + TILE_SIZE // 2
        cy = self.current_node.y + TILE_SIZE // 2
        pygame.draw.circle(surface, COLOR_UNIT_START, (cx, cy), TILE_SIZE // 2 - 2)
        
        # 绘制ID (白色数字)
        # font = pygame.font.SysFont('Arial', 12)
        # text = font.render(str(self.id), True, WHITE)
        # surface.blit(text, (cx - 3, cy - 6))

    def draw_path(self, surface, color):
        """绘制路径线"""
        if len(self.path) < 2: return
        
        points = []
        for node in self.path:
            # 微小的偏移量，防止多条路径重叠看不清
            offset = (self.id - 2) * 3 
            cx = node.x + TILE_SIZE // 2 + offset
            cy = node.y + TILE_SIZE // 2 + offset
            points.append((cx, cy))
            
        pygame.draw.lines(surface, color, False, points, 2)

class Enemy:
    def __init__(self, node, radius=THREAT_RADIUS):
        self.node = node
        self.radius = radius

    def draw(self, surface):
        cx = self.node.x + TILE_SIZE // 2
        cy = self.node.y + TILE_SIZE // 2
        
        # 1. 绘制威胁圈 (使用透明层)
        radius_px = self.radius * TILE_SIZE
        # 创建一个支持透明度的 Surface
        temp_surface = pygame.Surface((radius_px * 2, radius_px * 2), pygame.SRCALPHA)
        # 画半透明红圈 (Alpha = 60)
        pygame.draw.circle(temp_surface, (*COLOR_THREAT_ZONE, 60), (radius_px, radius_px), radius_px)
        # 贴回主屏幕
        surface.blit(temp_surface, (cx - radius_px, cy - radius_px))
        
        # 2. 绘制敌人本体
        rect = (self.node.x, self.node.y, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(surface, COLOR_ENEMY, rect, border_radius=4)