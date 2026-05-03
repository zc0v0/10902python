import pygame
import os
import sys

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
GRID_SIZE = 50

SELL_REFUND_RATIO = 0.5

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

GRAY = (180, 180, 180)
DARK_GRAY = (120, 120, 120)
LIGHT_GRAY = (230, 230, 230)
VERY_LIGHT_GRAY = (245, 245, 245)

YELLOW = (255, 200, 50)
DARK_YELLOW = (200, 150, 0)
LIGHT_YELLOW = (255, 235, 150)

BLUE = (50, 130, 246)
DARK_BLUE = (30, 80, 180)
LIGHT_BLUE = (130, 190, 255)
VERY_LIGHT_BLUE = (210, 235, 255)

RED = (255, 80, 80)
DARK_RED = (200, 40, 40)
LIGHT_RED = (255, 150, 150)

GREEN = (50, 180, 100)
DARK_GREEN = (30, 130, 60)
LIGHT_GREEN = (130, 220, 160)
VERY_LIGHT_GREEN = (200, 245, 220)

PURPLE = (150, 100, 220)
LIGHT_PURPLE = (200, 160, 255)

ORANGE = (255, 140, 50)
LIGHT_ORANGE = (255, 190, 120)

CYAN = (50, 200, 200)
LIGHT_CYAN = (150, 240, 240)

BG_COLOR = (240, 245, 250)
GRID_COLOR = (220, 230, 240)
GRID_BORDER_COLOR = (200, 215, 230)

PANEL_BG = (250, 250, 252)
PANEL_BORDER = (180, 190, 200)

TEXT_COLOR = (50, 60, 80)
TEXT_LIGHT = (100, 110, 130)

CABLE_COLOR = (70, 130, 180)
CABLE_LIGHT = (100, 170, 220)
CABLE_BORDER = (50, 100, 150)

CORE_COLOR = (255, 215, 0)
CORE_LIGHT = (255, 240, 150)
CORE_GLOW = (255, 250, 200)

STARTING_HEALTH = 100
STARTING_ENERGY = 150
ENEMY_DAMAGE = 10

WAVE_INTERVAL = 5000
ENEMY_SPAWN_INTERVAL = 1000

CAPACITOR_COST = 30
INDUCTOR_COST = 40
COMPENSATOR_COST = 60

CAPACITOR_NAME = "滤波电容"
INDUCTOR_NAME = "电感"
COMPENSATOR_NAME = "补偿器"

CAPACITOR_DESC = "净化高频噪声，对高频开关噪声伤害+50%"
INDUCTOR_DESC = "抑制电涌，对电涌怪兽伤害+50%"
COMPENSATOR_DESC = "全面净化，所有敌人伤害+30%，范围更大"

NOISE_NAME = "高频开关噪声"
SURGE_NAME = "电涌怪兽"

FREQUENCY_LOW = 50
FREQUENCY_MEDIUM = 500
FREQUENCY_HIGH = 5000

def get_chinese_font(size):
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/msyhbd.ttc",
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return pygame.font.Font(font_path, size)
            except:
                continue
    
    return pygame.font.SysFont('microsoftyahei', size) or pygame.font.Font(None, size)
