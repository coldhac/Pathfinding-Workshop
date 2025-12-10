# settings.py

# 屏幕与网格设置
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

TILE_SIZE = 20
COLS = SCREEN_WIDTH // TILE_SIZE
ROWS = SCREEN_HEIGHT // TILE_SIZE

# 颜色定义 (R, G, B)
WHITE = (240, 240, 245)
BLACK = (20, 20, 20)
GRAY = (128, 128, 128)
GRID_LINES = (230, 230, 240)

# --- Segment 4 战术演示配色 ---
COLOR_UNIT_START = (65, 105, 225)  # RoyalBlue (友方单位)
COLOR_UNIT_GOAL = (176, 196, 222)  # LightSteelBlue (目标点幽灵)
COLOR_ENEMY = (220, 20, 60)        # Crimson (敌人本体)
COLOR_THREAT_ZONE = (255, 160, 122)# LightSalmon (威胁圈)

# 路径颜色
COLOR_PATH_NAIVE = (169, 169, 169) # DarkGray (重叠的傻瓜路径)
COLOR_PATH_TACTICAL = (100, 149, 237) # CornflowerBlue (战术路径)

# 战术参数
THREAT_RADIUS = 6        # 敌人的威胁半径 (格子数)
THREAT_PENALTY = 200     # 进入威胁圈的基础惩罚 (很高，迫使绕路)
WAIT_PENALTY = 5         # 原地等待一回合的惩罚
COLLISION_PENALTY = 1000 # 撞车惩罚

# UI 字体
FONT_SIZE_HEADER = 24
FONT_SIZE_TEXT = 18