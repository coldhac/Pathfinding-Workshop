# settings.py

# 屏幕与网格
SCREEN_WIDTH = 1000  #稍微宽一点以容纳更多信息
SCREEN_HEIGHT = 700
FPS = 60

TILE_SIZE = 20
COLS = SCREEN_WIDTH // TILE_SIZE
ROWS = SCREEN_HEIGHT // TILE_SIZE

# 模拟速度：每帧处理多少个节点？
# 1 = 慢速演示, 10 = 正常, 50+ = 极速
SPEED_MULTIPLIER = 20 

# 颜色定义 (R, G, B)
WHITE = (240, 240, 245) # 稍微带点灰的白，护眼
BLACK = (20, 20, 20)
GRAY = (128, 128, 128)
RED = (210, 60, 60)       # 终点
GREEN = (60, 210, 60)     # 起点
BLUE = (60, 120, 240)     # 路径
CYAN = (100, 220, 220)    # Open Set
LIGHT_GRAY = (210, 210, 210) # Closed Set
DARK_GRAY = (50, 50, 60)  # 墙壁
GRID_LINES = (220, 220, 230)
ORANGE = (255, 165, 0)    # 平滑后的路径颜色

# UI 字体设置
FONT_SIZE_HEADER = 24
FONT_SIZE_TEXT = 18
UI_BG_COLOR = (0, 0, 0, 180) # 半透明黑底