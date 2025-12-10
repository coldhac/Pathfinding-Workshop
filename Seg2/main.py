# main.py
import pygame
import sys
from settings import *
from core.grid import Grid
from core.pathfinder import Pathfinder
from utils.heuristics import Heuristics

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Lesson Segment 2: Interactive Pathfinding")
clock = pygame.time.Clock()

# UI 字体
font_header = pygame.font.SysFont('Times New Roman', FONT_SIZE_HEADER, bold=True)
font_text = pygame.font.SysFont('Consolas', FONT_SIZE_TEXT)

def get_clicked_pos(pos):
    x, y = pos
    row = y // TILE_SIZE
    col = x // TILE_SIZE
    return row, col

def draw_ui(surface, algorithm_name, stats):
    """绘制UI，左上角信息，左下角控制"""
    
    # --- 左上角：状态信息 ---
    info_lines = [
        f"Algo: {algorithm_name}",
        f"Nodes Explored: {stats['nodes']}",
        f"Path Length: {stats['length']}",
        f"Status: {stats['status']}"
    ]
    
    y_offset = 10
    for line in info_lines:
        text = font_header.render(line, True, BLACK)
        # 背景框
        bg_rect = text.get_rect(topleft=(10, y_offset))
        bg_rect.inflate_ip(10, 5) # 稍微大一点
        pygame.draw.rect(surface, (255, 255, 255, 200), bg_rect, border_radius=5)
        surface.blit(text, (10, y_offset))
        y_offset += 35

    # --- 左下角：控制指南 ---
    controls = [
        "[1] Dijkstra (BFS)",
        "[2] Manhattan (A* 4-way)",
        "[3] Euclidean (A* Smooth)",
        "[4] Chebyshev (A* 8-Way)",
        "----------------",
        "[L-Click] Draw Wall",
        "[R-Click] Erase",
        "[S] Start | [E] End",
        "[Space] Run | [R] Reset"
    ]
    
    # 从底部向上绘制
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
    
    # 状态管理
    current_algo_idx = 1 # 1=Dijkstra, 2=Manhattan, 3=Euclidean, 4=Chebyshev
    algo_names = {
        1: "Dijkstra",
        2: "Manhattan",
        3: "Euclidean",
        4: "Chebyshev"
    }
    is_running = False
    
    while True:
        # 1. 渲染
        screen.fill(WHITE)
        
        # 绘制路径层
        show_smooth = (current_algo_idx == 3) # 只有 Euclidean 开启平滑显示
        if pathfinder:
            pathfinder.draw(screen, show_smooth)
            
        # 绘制网格层
        grid.draw(screen)
        for row in grid.grid:
            for node in row:
                if not node.walkable:
                    node.draw(screen, DARK_GRAY)
                elif node == start_node:
                    node.draw(screen, GREEN)
                elif node == end_node:
                    node.draw(screen, RED)
        
        # 绘制UI
        stats = {
            "nodes": pathfinder.nodes_explored if pathfinder else 0,
            "length": len(pathfinder.path) if (pathfinder and pathfinder.finished) else 0,
            "status": "Running" if is_running else ("Done" if (pathfinder and pathfinder.finished) else "Idle")
        }
        draw_ui(screen, algo_names[current_algo_idx], stats)
        
        pygame.display.flip()

        # 2. 逻辑更新 (加速处理)
        if is_running and pathfinder:
            # 批量执行多步，实现加速
            for _ in range(SPEED_MULTIPLIER):
                if not pathfinder.step():
                    is_running = False
                    break

        # 3. 输入处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            # 编辑模式
            if not is_running: 
                # 鼠标绘制
                if pygame.mouse.get_pressed()[0] or pygame.mouse.get_pressed()[2]:
                    pos = pygame.mouse.get_pos()
                    row, col = get_clicked_pos(pos)
                    node = grid.get_node(row, col)
                    if node and node != start_node and node != end_node:
                        # 左键墙，右键空
                        node.walkable = not pygame.mouse.get_pressed()[0]

                if event.type == pygame.KEYDOWN:
                    # 设置起点终点
                    row, col = get_clicked_pos(pygame.mouse.get_pos())
                    node = grid.get_node(row, col)
                    if node:
                        if event.key == pygame.K_s:
                            start_node = node; node.walkable = True
                        elif event.key == pygame.K_e:
                            end_node = node; node.walkable = True

                    # 运行/重置
                    if event.key == pygame.K_SPACE and start_node and end_node:
                        # 根据算法选择配置 Grid 邻居和 Heuristic
                        algo_type = "4-way"
                        h_func = Heuristics.none
                        
                        if current_algo_idx == 1: # Dijkstra
                            algo_type = "4-way"
                            h_func = Heuristics.none
                        elif current_algo_idx == 2: # Manhattan
                            algo_type = "4-way"
                            h_func = Heuristics.manhattan
                        elif current_algo_idx == 3: # Euclidean
                            algo_type = "8-way-real"
                            h_func = Heuristics.euclidean
                        elif current_algo_idx == 4: # Chebyshev
                            algo_type = "8-way-uniform"
                            h_func = Heuristics.chebyshev
                        
                        grid.update_neighbors(algo_type)
                        pathfinder = Pathfinder(grid, start_node, end_node, h_func)
                        is_running = True
                    
                    if event.key == pygame.K_r:
                        pathfinder = None
                        is_running = False
                        # 保持墙壁不清除，只重置路径
                    
                    # 切换算法
                    if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]:
                        current_algo_idx = int(event.unicode)
                        # 切换时自动重置路径
                        pathfinder = None
                        is_running = False

        clock.tick(FPS)

if __name__ == "__main__":
    main()