import pygame

SCREEN_WIDTH = 480
SCREEN_HEIGHT = 700
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)

GAME_STATE_MENU = "menu"
GAME_STATE_PLANE_SELECT = "plane_select"
GAME_STATE_PLAYING = "playing"
GAME_STATE_PAUSED = "paused"
GAME_STATE_GAME_OVER = "game_over"

PLANE_TYPES = {
    "lightning": {
        "name": "闪电战机",
        "health": 100,
        "speed": 8,
        "fire_rate": 150,
        "damage": 10,
        "skill": "激光束",
        "skill_cooldown": 10000,
        "color": BLUE,
        "description": "速度快，攻击频率高，适合新手"
    },
    "warrior": {
        "name": "勇士战机",
        "health": 150,
        "speed": 6,
        "fire_rate": 200,
        "damage": 15,
        "skill": "护盾",
        "skill_cooldown": 15000,
        "color": GREEN,
        "description": "血量高，有护盾技能，生存能力强"
    },
    "phoenix": {
        "name": "凤凰战机",
        "health": 120,
        "speed": 7,
        "fire_rate": 180,
        "damage": 20,
        "skill": "追踪导弹",
        "skill_cooldown": 12000,
        "color": RED,
        "description": "攻击力强，追踪导弹技能，伤害高"
    }
}

ENEMY_TYPES = {
    "small": {
        "name": "小型敌机",
        "health": 20,
        "speed": 3,
        "score": 100,
        "damage": 10,
        "fire_rate": 0,
        "color": (255, 100, 100)
    },
    "medium": {
        "name": "中型敌机",
        "health": 50,
        "speed": 2,
        "score": 300,
        "damage": 15,
        "fire_rate": 2000,
        "color": (255, 150, 50)
    },
    "large": {
        "name": "大型敌机",
        "health": 100,
        "speed": 1,
        "score": 500,
        "damage": 20,
        "fire_rate": 1500,
        "color": (200, 50, 50)
    },
    "boss": {
        "name": "BOSS",
        "health": 500,
        "speed": 1,
        "score": 2000,
        "damage": 30,
        "fire_rate": 1000,
        "color": (150, 0, 0)
    }
}

POWERUP_TYPES = {
    "health": {
        "name": "生命恢复",
        "effect": "health",
        "value": 30,
        "color": GREEN,
        "duration": 0
    },
    "speed": {
        "name": "速度提升",
        "effect": "speed",
        "value": 3,
        "color": YELLOW,
        "duration": 5000
    },
    "fire_rate": {
        "name": "射速提升",
        "effect": "fire_rate",
        "value": 50,
        "color": BLUE,
        "duration": 5000
    },
    "shield": {
        "name": "临时护盾",
        "effect": "shield",
        "value": 50,
        "color": (0, 200, 255),
        "duration": 3000
    }
}

LEVELS = [
    {"level": 1, "name": "第一关：新手训练", "enemy_spawn_rate": 1500, "boss_threshold": 5000, "difficulty": 1.0},
    {"level": 2, "name": "第二关：敌袭警报", "enemy_spawn_rate": 1200, "boss_threshold": 12000, "difficulty": 1.2},
    {"level": 3, "name": "第三关：空中绞杀", "enemy_spawn_rate": 1000, "boss_threshold": 25000, "difficulty": 1.5},
    {"level": 4, "name": "第四关：精英围剿", "enemy_spawn_rate": 800, "boss_threshold": 40000, "difficulty": 1.8},
    {"level": 5, "name": "第五关：终极对决", "enemy_spawn_rate": 600, "boss_threshold": 60000, "difficulty": 2.0}
]

MAX_LEVEL = len(LEVELS)

DATA_DIR = "data"
HIGH_SCORE_FILE = "high_score.txt"

ASSETS_DIR = "assets"
IMAGES_DIR = "assets/images"
SOUNDS_DIR = "assets/sounds"
