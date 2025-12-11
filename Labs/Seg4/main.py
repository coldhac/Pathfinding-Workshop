# main.py
import pygame
import sys
from settings import *
from core.grid import Grid
from core.agent import Agent, Enemy
from core.coordinator import Coordinator

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Lesson Segment 4: Multi-Agent Tactics & Coordination")
clock = pygame.time.Clock()

font_header = pygame.font.SysFont('Arial', FONT_SIZE_HEADER, bold=True)
font_text = pygame.font.SysFont('Consolas', FONT_SIZE_TEXT)

def draw_ui(surface, mode_name, is_playing, frame):
    # 左上角信息
    info_lines = [
        f"Mode: {mode_name}",
        f"Time Step: {frame}",
        f"Animation: {'PLAYING' if is_playing else 'PAUSED'}"
    ]
    y = 10
    for line in info_lines:
        t = font_header.render(line, True, BLACK)
        bg = t.get_rect(topleft=(10, y)).inflate(10, 5)
        pygame.draw.rect(surface, (255, 255, 255, 200), bg, border_radius=5)
        surface.blit(t, (10, y))
        y += 35

    # 左下角控制
    controls = [
        "[1] Naive (Independent A*)",
        "[2] Coordinated (Space-Time A*)",
        "----------------",
        "[Space] Play/Pause",
        "[R] Reset All"
    ]
    bottom_y = SCREEN_HEIGHT - 10
    for line in reversed(controls):
        t = font_text.render(line, True, BLACK)
        bg = t.get_rect(bottomleft=(10, bottom_y)).inflate(10, 2)
        pygame.draw.rect(surface, (255, 255, 255, 220), bg, border_radius=3)
        surface.blit(t, bg)
        bottom_y -= 22

def main():
    grid = Grid(ROWS, COLS)
    grid.update_neighbors()
    
    # --- 场景搭建 (Slide 9: 5 units vs 1 threat) ---
    # 1. 创建敌人 (放在中间)
    enemy_node = grid.get_node(ROWS//2, COLS//2)
    enemies = [Enemy(enemy_node, radius=THREAT_RADIUS)]
    
    # 2. 创建5个单位 (左侧) 和 5个目标 (右侧)
    agents = []
    start_col = 5
    goal_col = COLS - 6
    
    # 垂直排开，间距2格
    center_row = ROWS//2
    offsets = [-4, -2, 0, 2, 4] 
    
    for i, offset in enumerate(offsets):
        s_node = grid.get_node(center_row + offset, start_col)
        e_node = grid.get_node(center_row + offset, goal_col)
        agents.append(Agent(i, s_node, e_node))
        
    coordinator = Coordinator(grid, agents, enemies)
    
    mode_name = "Ready (Select Mode)"
    is_playing = False
    sim_time = 0
    
    # 动画帧率控制: 每隔多少个真实帧(60fps) 更新一次逻辑帧
    # 设置为 10 表示每秒更新 6 次位置，让移动看起来清晰可见
    ANIM_DELAY = 10 
    anim_counter = 0

    while True:
        screen.fill(WHITE)
        
        # --- 渲染层级 ---
        # 1. 网格线
        grid.draw(screen)
        
        # 2. 威胁圈 (最底层)
        for e in enemies: e.draw(screen)
            
        # 3. 目标点 (幽灵框)
        for a in agents:
            r = (a.end_node.x, a.end_node.y, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(screen, COLOR_UNIT_GOAL, r, 2)
            
        # 4. 路径线 (Ghost Paths)
        for a in agents:
            # 根据模式选择路径颜色
            c = COLOR_PATH_NAIVE if "Naive" in mode_name else COLOR_PATH_TACTICAL
            a.draw_path(screen, c)
            
        # 5. 单位本体
        for a in agents: a.draw(screen)
            
        # 6. UI
        draw_ui(screen, mode_name, is_playing, sim_time)
        
        pygame.display.flip()

        # --- 逻辑更新 ---
        if is_playing:
            anim_counter += 1
            if anim_counter >= ANIM_DELAY:
                anim_counter = 0
                sim_time += 1
                
                any_moving = False
                for a in agents:
                    if not a.finished:
                        a.update()
                        any_moving = True
                
                # 如果所有人都到了，停止播放
                if not any_moving:
                    is_playing = False

        # --- 输入处理 ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
                
            if event.type == pygame.KEYDOWN:
                # 模式 1: Naive
                if event.key == pygame.K_1:
                    mode_name = "Naive"
                    is_playing = False
                    sim_time = 0
                    coordinator.solve_naive()
                    for a in agents: a.reset()
                    
                # 模式 2: Coordinated
                elif event.key == pygame.K_2:
                    mode_name = "Coordinated"
                    is_playing = False
                    sim_time = 0
                    coordinator.solve_coordinated()
                    for a in agents: a.reset()
                    
                # 播放控制
                elif event.key == pygame.K_SPACE:
                    is_playing = not is_playing
                    
                # 重置
                elif event.key == pygame.K_r:
                    mode_name = "Ready"
                    is_playing = False
                    sim_time = 0
                    coordinator.clear_paths()

        clock.tick(FPS)

if __name__ == "__main__":
    main()