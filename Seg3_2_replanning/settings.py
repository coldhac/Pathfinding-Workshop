# settings.py

# ... (保持之前的设置) ...
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
TILE_SIZE = 20
COLS = SCREEN_WIDTH // TILE_SIZE
ROWS = SCREEN_HEIGHT // TILE_SIZE
SPEED_MULTIPLIER = 20  # 适当降低一点速度以看清D* Lite的复杂过程

# 基础颜色
WHITE = (240, 240, 245)
BLACK = (20, 20, 20)
GRAY = (128, 128, 128)
RED = (210, 60, 60)
GREEN = (60, 210, 60)
BLUE = (60, 120, 240)
CYAN = (100, 220, 220)    # Open Set
LIGHT_GRAY = (210, 210, 210) # Closed Set
GRID_LINES = (220, 220, 230)
ORANGE = (255, 165, 0)

# 地形颜色
COLOR_WALL = (50, 50, 60)
COLOR_ROAD = (255, 255, 150)
COLOR_PLAIN = (240, 240, 245)
COLOR_SWAMP = (50, 120, 50)

COST_ROAD = 1
COST_PLAIN = 3
COST_SWAMP = 10

# --- Segment 3 Slide 7: Replanning Colors ---

# Local Replanning
COLOR_LOCAL_FIX = (255, 0, 255)   # 局部修复的锚点颜色 (紫红)

# D* Lite Specifics
COLOR_D_PROCESSING = (255, 255, 0) # 当前正在计算的节点 (黄色)
COLOR_D_RAISE = (200, 50, 50)      # RAISE状态 (红 - 遇到障碍，代价上升)
COLOR_D_LOWER = (50, 200, 50)      # LOWER状态 (绿 - 发现更优，代价下降)
COLOR_D_INCONSISTENT = (150, 50, 200) # 不一致节点 (紫 - 等待更新)

# UI
FONT_SIZE_HEADER = 24
FONT_SIZE_TEXT = 18
UI_BG_COLOR = (0, 0, 0, 180)