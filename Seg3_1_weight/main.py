# main.py
import pygame
import sys
from settings import *
from core.grid import Grid
from core.pathfinder import Pathfinder
from utils.heuristics import Heuristics

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Lesson Segment 3: Terrain & Heatmaps")
clock = pygame.time.Clock()

font_header = pygame.font.SysFont('Arial', FONT_SIZE_HEADER, bold=True)
font_text = pygame.font.SysFont('Consolas', FONT_SIZE_TEXT)

def get_clicked_pos(pos):
    return pos[1] // TILE_SIZE, pos[0] // TILE_SIZE

def draw_ui(surface, algorithm_name, stats, current_brush, show_heatmap):
    # 左上角信息
    info_lines = [
        f"Algo: {algorithm_name}",
        f"Brush: {current_brush.upper()} (Z/X/C/V)",
        f"Heatmap (H): {'ON (Global)' if show_heatmap else 'OFF'}",
        f"Nodes Explored: {stats['nodes']}",
        f"Cost: {stats['cost']:.1f}",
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

    # 左下角操作指南
    controls = [
        "[1-4] Switch Algorithm",
        "[H] Toggle Global Heatmap",
        "----------------",
        "[Z] Wall (Block)",
        "[X] Road (Cost 1)",
        "[C] Plain (Cost 3)",
        "[V] Swamp (Cost 10)",
        "----------------",
        "[S] Start | [E] End",
        "[L-Click] Paint | [R-Click] Clear",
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
    
    # 交互状态
    current_algo_idx = 2
    algo_names = {1:"Dijkstra", 2:"Manhattan", 3:"Euclidean", 4:"Chebyshev"}
    current_brush = "wall" 
    show_heatmap = False
    is_running = False
    
    # 全图热力图缓存 (避免每帧重复计算)
    cached_flood_data = None 
    cached_max_g = 1
    map_dirty = True # 标记地图是否发生改变

    while True:
        screen.fill(WHITE)
        
        # --- 1. 逻辑更新 ---
        if is_running and pathfinder:
            for _ in range(SPEED_MULTIPLIER):
                if not pathfinder.step():
                    is_running = False
                    break
        
        # 只有在开启热力图且地图/起点脏了的情况下，才重新计算全图势能场
        if show_heatmap and map_dirty and start_node:
            cached_flood_data, cached_max_g = Pathfinder.run_flood_fill(grid, start_node)
            map_dirty = False # 重置脏标记
            
        # --- 2. 渲染 ---
        
        # 层级 A: 地形底层
        grid.draw(screen) 
        
        # 层级 B: 算法可视化 (Heatmap 或 Open/Closed)
        if show_heatmap and cached_flood_data:
            # 绘制全图热力图
            for row in grid.grid:
                for node in row:
                    if node.walkable and node in cached_flood_data:
                        g = cached_flood_data[node]
                        color = Pathfinder.get_heat_color(g, cached_max_g)
                        if color:
                            node.draw(screen, color)
        else:
            # 绘制普通的 A* 探索过程
            if pathfinder:
                # Closed Set
                for node in pathfinder.closed_set:
                    if node != start_node and node != end_node:
                        node.draw(screen, LIGHT_GRAY)
                # Open Set
                for node in pathfinder.open_set_hash:
                    if node != start_node and node != end_node:
                        node.draw(screen, CYAN)
        
        # 层级 C: 路径线 (始终最上层)
        if pathfinder:
            # 绘制路径
            show_smooth = (current_algo_idx == 3)
            if not show_smooth:
                for node in pathfinder.path:
                    if node != start_node and node != end_node:
                        node.draw(screen, BLUE)
            else: # Euclidean 平滑线
                if len(pathfinder.path) > 1:
                    points = [(n.x + TILE_SIZE//2, n.y + TILE_SIZE//2) for n in [start_node] + pathfinder.path]
                    pygame.draw.lines(screen, ORANGE, False, points, 4)

        # 层级 D: 起点终点与墙壁 (覆盖在颜色之上)
        if start_node: start_node.draw(screen, GREEN)
        if end_node: end_node.draw(screen, RED)
        
        # 层级 E: UI
        path_cost = 0
        if pathfinder and pathfinder.finished and pathfinder.end in pathfinder.g_score:
             path_cost = pathfinder.g_score[pathfinder.end]

        stats = {
            "nodes": pathfinder.nodes_explored if pathfinder else 0,
            "cost": path_cost,
            "status": "Running" if is_running else ("Done" if (pathfinder and pathfinder.finished) else "Idle")
        }
        draw_ui(screen, algo_names[current_algo_idx], stats, current_brush, show_heatmap)

        pygame.display.flip()

        # --- 3. 输入处理 ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            # 仅在非运行状态允许编辑
            if not is_running:
                mouse_pressed = pygame.mouse.get_pressed()
                if mouse_pressed[0] or mouse_pressed[2]: # 左键绘制，右键擦除
                    row, col = get_clicked_pos(pygame.mouse.get_pos())
                    node = grid.get_node(row, col)
                    if node and node != start_node and node != end_node:
                        if mouse_pressed[0]:
                            node.set_terrain(current_brush)
                        else:
                            node.set_terrain("plain") # 右键默认擦回平原
                        map_dirty = True # 地形变了，热力图需要重算

                if event.type == pygame.KEYDOWN:
                    # 切换笔刷 (Z, X, C, V)
                    if event.key == pygame.K_z: current_brush = "wall"
                    elif event.key == pygame.K_x: current_brush = "road"
                    elif event.key == pygame.K_c: current_brush = "plain"
                    elif event.key == pygame.K_v: current_brush = "swamp"
                    
                    # 切换全图热力图
                    elif event.key == pygame.K_h: 
                        show_heatmap = not show_heatmap
                        if show_heatmap: map_dirty = True 

                    # 设置起终点 (S, E)
                    row, col = get_clicked_pos(pygame.mouse.get_pos())
                    node = grid.get_node(row, col)
                    if node:
                        if event.key == pygame.K_s:
                            start_node = node; node.set_terrain("plain")
                            map_dirty = True # 起点变了，热力图重算
                        elif event.key == pygame.K_e:
                            end_node = node; node.set_terrain("plain")

                    # 运行 (Space)
                    if event.key == pygame.K_SPACE and start_node and end_node:
                        # 准备算法
                        algo_type = "4-way"
                        h_func = Heuristics.none
                        if current_algo_idx == 2: h_func = Heuristics.manhattan
                        elif current_algo_idx == 3: 
                            algo_type = "8-way-real"
                            h_func = Heuristics.euclidean
                        elif current_algo_idx == 4: 
                            algo_type = "8-way-uniform"
                            h_func = Heuristics.chebyshev
                        
                        grid.update_neighbors(algo_type)
                        pathfinder = Pathfinder(grid, start_node, end_node, h_func)
                        is_running = True
                    
                    # 重置 (R)
                    if event.key == pygame.K_r:
                        pathfinder = None
                        is_running = False
                        # 不清除地形，只重置路径
                        
                    # 切换算法 (1-4)
                    if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]:
                        current_algo_idx = int(event.unicode)
                        pathfinder = None; is_running = False

        clock.tick(FPS)

if __name__ == "__main__":
    main()