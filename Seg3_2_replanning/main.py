# main.py
import pygame
import sys
from settings import *
from core.grid import Grid
from core.replanners import CompleteReplanner, LocalReplanner, DStarLiteReplanner

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Lesson Segment 3 Slide 7: Dynamic Replanning")
clock = pygame.time.Clock()
font_header = pygame.font.SysFont('Arial', FONT_SIZE_HEADER, bold=True)
font_text = pygame.font.SysFont('Consolas', FONT_SIZE_TEXT)

def draw_ui(surface, mode_name, stats, instructions):
    info_lines = [
        f"Mode: {mode_name}",
        f"Re-calc Nodes: {stats['recalc']}",
        f"Path Len: {stats['len']}",
        f"Status: {stats['status']}"
    ]
    y = 10
    for line in info_lines:
        t = font_header.render(line, True, BLACK)
        bg = t.get_rect(topleft=(10, y)).inflate(10, 5)
        pygame.draw.rect(surface, (255,255,255,200), bg, border_radius=5)
        surface.blit(t, (10, y))
        y += 35

    bottom_y = SCREEN_HEIGHT - 10
    for line in reversed(instructions):
        t = font_text.render(line, True, BLACK)
        bg = t.get_rect(bottomleft=(10, bottom_y)).inflate(10, 2)
        pygame.draw.rect(surface, (255,255,255,220), bg, border_radius=3)
        surface.blit(t, bg)
        bottom_y -= 22

def reset_simulation(grid, start_node, end_node, mode):
    grid = Grid(ROWS, COLS)
    start_node = grid.get_node(start_node.row, start_node.col)
    end_node = grid.get_node(end_node.row, end_node.col)
    grid.update_neighbors()
    
    init_planner = CompleteReplanner(grid, start_node, end_node)
    while init_planner.step(): pass
    init_planner.reconstruct_path()
    initial_path = init_planner.path
    
    dstar_instance = None
    if mode == 3:
        dstar_instance = DStarLiteReplanner(grid, start_node, end_node)
        
    return grid, start_node, end_node, initial_path, dstar_instance

def main():
    grid = Grid(ROWS, COLS)
    start_node = grid.get_node(ROWS//2, 5)
    end_node = grid.get_node(ROWS//2, COLS - 5)
    
    replanning_mode = 1 
    mode_names = {1: "Complete A*", 2: "Local Repair", 3: "D* Lite"}
    
    grid.update_neighbors()
    init_planner = CompleteReplanner(grid, start_node, end_node)
    while init_planner.step(): pass
    init_planner.reconstruct_path()
    
    initial_path = init_planner.path
    active_planner = None
    dstar_instance = None
    phase = "EDIT"

    while True:
        screen.fill(WHITE)
        
        # --- Layer 1: 地形 (Floor) ---
        grid.draw(screen)

        # --- Layer 2: 动态搜索范围 (Algorithm Internals) ---
        if active_planner:
            active_planner.draw(screen)
        
        # --- Layer 3: 墙壁 (Walls on top) ---
        grid.draw_walls(screen)

        # --- Layer 4: 路径显示 (Path) ---
        
        path_nodes_to_draw = []
        
        if phase == "EDIT":
            # 编辑模式下，显示静态初始路径
            # 如果 D* 存在，优先显示 D* 的路径(因为它可能已经变了)
            if replanning_mode == 3 and dstar_instance:
                path_nodes_to_draw = dstar_instance.path
            else:
                path_nodes_to_draw = initial_path
        
        elif phase == "REPLANNING":
            # 重规划模式下，完全不画 initial_path，由 planner 接管
            if active_planner and active_planner.finished:
                 path_nodes_to_draw = active_planner.path
            # 如果是 D*，路径实时变化
            elif replanning_mode == 3 and dstar_instance:
                 path_nodes_to_draw = dstar_instance.path
            
            # 关键：LocalReplanner 在 draw() 里已经画了自己的 prefix/suffix
            # 这里如果不 finished，我们就不需要 main 来画额外的路径
            if replanning_mode == 2 and not active_planner.finished:
                path_nodes_to_draw = [] 

        # 统一绘制 Main 控制的路径 (深蓝色)
        for node in path_nodes_to_draw:
            if node != start_node and node != end_node and node.walkable:
                color = BLUE
                if phase == "EDIT" and replanning_mode != 3: color = (100, 149, 237)
                node.draw(screen, color)

        # --- Layer 5: 特殊锚点 (Pink Anchors for Local) ---
        # 显式在最上层绘制，防止被覆盖
        if replanning_mode == 2 and active_planner and isinstance(active_planner, LocalReplanner):
            if active_planner.repair_start: active_planner.repair_start.draw(screen, COLOR_LOCAL_FIX)
            if active_planner.repair_end: active_planner.repair_end.draw(screen, COLOR_LOCAL_FIX)

        # --- Layer 6: 起终点 (Start/End) ---
        start_node.draw(screen, GREEN)
        end_node.draw(screen, RED)

        # --- Layer 7: UI ---
        status_text = phase
        calc_count = active_planner.nodes_explored if active_planner else 0
        p_len = len(path_nodes_to_draw) if path_nodes_to_draw else len(initial_path)
            
        instr = [
            f"Current: {mode_names[replanning_mode]}",
            "[1] Complete A* | [2] Local | [3] D* Lite",
            "-----------------------------------",
            "[L-Click] Draw Wall | [R-Click] Erase",
            "[Space] Replan | [R] Reset",
        ]
        draw_ui(screen, mode_names[replanning_mode], 
                {"recalc": calc_count, "len": p_len, "status": status_text}, 
                instr)

        pygame.display.flip()

        # --- 逻辑 ---
        if phase == "REPLANNING" and active_planner:
            current_speed = 2 if replanning_mode == 3 else SPEED_MULTIPLIER
            for _ in range(current_speed):
                running = active_planner.step()
                if not running:
                    phase = "EDIT"
                    if replanning_mode != 3:
                        initial_path = active_planner.path
                    else:
                        initial_path = dstar_instance.path
                    break

        # --- 输入 ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if phase == "EDIT":
                    if event.key == pygame.K_1: replanning_mode = 1
                    elif event.key == pygame.K_2: replanning_mode = 2
                    elif event.key == pygame.K_3: 
                        replanning_mode = 3
                        grid.update_neighbors()
                        dstar_instance = DStarLiteReplanner(grid, start_node, end_node)

                if event.key == pygame.K_SPACE and phase == "EDIT":
                    phase = "REPLANNING"
                    grid.update_neighbors()
                    
                    if replanning_mode == 1:
                        active_planner = CompleteReplanner(grid, start_node, end_node)
                    elif replanning_mode == 2:
                        active_planner = LocalReplanner(grid, start_node, end_node, initial_path)
                    elif replanning_mode == 3 and dstar_instance:
                        changed_nodes = []
                        for row in grid.grid:
                            for node in row:
                                if not node.walkable: changed_nodes.append(node)
                        dstar_instance.on_map_change(changed_nodes)
                        active_planner = dstar_instance 

                if event.key == pygame.K_r:
                    grid, start_node, end_node, initial_path, dstar_instance = \
                        reset_simulation(grid, start_node, end_node, replanning_mode)
                    phase = "EDIT"
                    active_planner = None

            if phase == "EDIT":
                mouse_pressed = pygame.mouse.get_pressed()
                if mouse_pressed[0] or mouse_pressed[2]: 
                    pos = pygame.mouse.get_pos()
                    r, c = pos[1]//TILE_SIZE, pos[0]//TILE_SIZE
                    node = grid.get_node(r, c)
                    if node and node != start_node and node != end_node:
                        if mouse_pressed[0]: node.set_terrain("wall")
                        elif mouse_pressed[2]: node.set_terrain("plain")

        clock.tick(FPS)

if __name__ == "__main__":
    main()