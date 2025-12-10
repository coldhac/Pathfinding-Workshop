# settings.py

# 屏幕与网格
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

TILE_SIZE = 20
COLS = SCREEN_WIDTH // TILE_SIZE
ROWS = SCREEN_HEIGHT // TILE_SIZE
SPEED_MULTIPLIER = 20 

# 基础颜色
WHITE = (240, 240, 245)
BLACK = (20, 20, 20)
GRAY = (128, 128, 128)
RED = (210, 60, 60)       # 终点 / 热力图高
GREEN = (60, 210, 60)     # 起点
BLUE = (60, 120, 240)     # 路径 / 热力图低
CYAN = (100, 220, 220)    # Open Set
LIGHT_GRAY = (210, 210, 210) # Closed Set
GRID_LINES = (220, 220, 230)
ORANGE = (255, 165, 0)    

# --- Segment 3: 地形颜色与权重 ---
# 地形颜色
COLOR_WALL = (50, 50, 60)         # 墙壁
COLOR_ROAD = (255, 255, 150)      # 道路 (浅黄)
COLOR_PLAIN = (240, 240, 245)     # 平原 (默认白)
COLOR_SWAMP = (50, 120, 50)       # 沼泽 (深绿)

# 地形权重 (移动进入该格子的代价)
COST_ROAD = 1
COST_PLAIN = 3   # 稍微增加平原代价，让道路更具吸引力
COST_SWAMP = 10  # 沼泽代价很高

# UI配置
FONT_SIZE_HEADER = 24
FONT_SIZE_TEXT = 18
UI_BG_COLOR = (0, 0, 0, 180)