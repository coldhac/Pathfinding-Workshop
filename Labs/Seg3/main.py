# main.py
import pygame
import sys
from settings import *
from core.grid import Grid
# 导入两个 Pathfinder
from core.pathfinder import Pathfinder, JPSPathfinder 
from utils.heuristics import Heuristics

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Lesson Segment 3 Part 3: A* vs JPS Optimization")
clock = pygame.time.Clock()

font_header = pygame.font.SysFont('Arial', FONT_SIZE_HEADER, bold=True)
font_text = pygame.font.SysFont('Consolas', FONT_SIZE_TEXT)

def get_clicked_pos(pos):
    x, y = pos
    row = y // TILE_SIZE
    col = x // TILE_SIZE
    return row, col

def draw_ui(surface, algorithm_name, stats):
    # --- 左上角：状态信息 ---
    info_lines = [
        f"Algo: {algorithm_name}",
        f"Nodes Explored: {stats['nodes']}", # 观察这个数值的差异！
        f"Path Length: {stats['length']}",
        f"Status: {stats['status']}"
    ]
    
    y_offset = 10
    for line in info_lines:
        text = font_header.render(line, True, BLACK)
        bg_rect = text.get_rect(topleft=(10, y_offset))
        bg_rect.inflate_ip(10, 5)
        pygame.draw.rect(surface, (255, 255, 255, 200), bg_rect, border_radius=5)
        surface.blit(text, (10, y_offset))
        y_offset += 35

    # --- 左下角：控制指南 ---
    controls = [
        "[1] Dijkstra",
        "[2] Manhattan (A*)",
        "[3] Euclidean (A* Smooth)",
        "[4] Chebyshev (A* 8-Way)",
        "[5] JPS (Optimization!)", # 新增
        "----------------",
        "[L-Click] Draw Wall",
        "[R-Click] Erase",
        "[S] Start | [E] End",
        "[Space] Run | [R] Reset"
    ]
    
    bottom_y = SCREEN_HEIGHT - 10
    for line in reversed(controls):
        text = font_text.render(line, True, BLACK)
        text_rect = text.get_rect(bottomleft=(10, bottom_y))
        bg_rect = text_rect.copy()
        bg_rect.inflate_ip(10, 2)
        pygame.draw.rect(surface, (255, 255, 255, 220), bg_rect, border_radius=3)
        surface.blit(text, text_rect)
        bottom_y -= 22

def main():
    grid = Grid(ROWS, COLS)
    start_node = None
    end_node = None
    pathfinder = None
    
    current_algo_idx = 2 # 默认为 A*
    algo_names = {
        1: "Dijkstra",
        2: "Manhattan (A*)",
        3: "Euclidean (A*)",
        4: "Chebyshev (A* 8-Way)",
        5: "Jump Point Search (JPS)" # 新增
    }
    is_running = False
    
    while True:
        screen.fill(WHITE)
        
        show_smooth = (current_algo_idx == 3)
        if pathfinder:
            pathfinder.draw(screen, show_smooth)
            
        grid.draw(screen)
        for row in grid.grid:
            for node in row:
                if not node.walkable:
                    node.draw(screen, DARK_GRAY)
                elif node == start_node:
                    node.draw(screen, GREEN)
                elif node == end_node:
                    node.draw(screen, RED)
        
        stats = {
            "nodes": pathfinder.nodes_explored if pathfinder else 0,
            "length": len(pathfinder.path) if (pathfinder and pathfinder.finished) else 0,
            "status": "Running" if is_running else ("Done" if (pathfinder and pathfinder.finished) else "Idle")
        }
        draw_ui(screen, algo_names[current_algo_idx], stats)
        
        pygame.display.flip()

        if is_running and pathfinder:
            # JPS 单步计算较重，但步骤极少，稍微调低倍率可以看清过程
            # 普通 A* 依然可以用高倍率
            steps = SPEED_MULTIPLIER if current_algo_idx != 5 else 1
            for _ in range(steps):
                if not pathfinder.step():
                    is_running = False
                    break

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if not is_running: 
                if pygame.mouse.get_pressed()[0] or pygame.mouse.get_pressed()[2]:
                    pos = pygame.mouse.get_pos()
                    row, col = get_clicked_pos(pos)
                    node = grid.get_node(row, col)
                    if node and node != start_node and node != end_node:
                        node.walkable = not pygame.mouse.get_pressed()[0]

                if event.type == pygame.KEYDOWN:
                    row, col = get_clicked_pos(pygame.mouse.get_pos())
                    node = grid.get_node(row, col)
                    if node:
                        if event.key == pygame.K_s:
                            start_node = node; node.walkable = True
                        elif event.key == pygame.K_e:
                            end_node = node; node.walkable = True

                    if event.key == pygame.K_SPACE and start_node and end_node:
                        # 核心配置逻辑
                        algo_type = "4-way"
                        h_func = Heuristics.none
                        
                        if current_algo_idx == 1:
                            algo_type = "4-way"
                            h_func = Heuristics.none
                            pathfinder = Pathfinder(grid, start_node, end_node, h_func)
                        elif current_algo_idx == 2:
                            algo_type = "4-way"
                            h_func = Heuristics.manhattan
                            pathfinder = Pathfinder(grid, start_node, end_node, h_func)
                        elif current_algo_idx == 3:
                            algo_type = "8-way-real"
                            h_func = Heuristics.euclidean
                            pathfinder = Pathfinder(grid, start_node, end_node, h_func)
                        elif current_algo_idx == 4:
                            algo_type = "8-way-uniform"
                            h_func = Heuristics.chebyshev
                            pathfinder = Pathfinder(grid, start_node, end_node, h_func)
                        elif current_algo_idx == 5: # JPS
                            # JPS 强制使用 8方向 + Chebyshev/Octile 距离
                            algo_type = "8-way-uniform" 
                            h_func = Heuristics.chebyshev
                            # 实例化 JPS 类
                            pathfinder = JPSPathfinder(grid, start_node, end_node, h_func)
                        
                        grid.update_neighbors(algo_type)
                        is_running = True
                    
                    if event.key == pygame.K_r:
                        pathfinder = None
                        is_running = False
                    
                    # 切换算法
                    if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5]:
                        current_algo_idx = int(event.unicode)
                        pathfinder = None
                        is_running = False

        clock.tick(FPS)

if __name__ == "__main__":
    main()