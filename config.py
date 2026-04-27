SCREEN_WIDTH = 480
SCREEN_HEIGHT = 700
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 60, 60)
GREEN = (60, 255, 60)
BLUE = (60, 150, 255)
YELLOW = (255, 220, 60)
PURPLE = (180, 60, 255)
ORANGE = (255, 140, 60)
CYAN = (60, 255, 255)
GRAY = (100, 100, 100)
LIGHT_GRAY = (180, 180, 180)
DARK_GRAY = (40, 40, 40)
DARK_BLUE = (20, 30, 60)
DARK_PURPLE = (30, 20, 50)

MENU_BG_COLOR = DARK_BLUE
GAME_BG_COLOR = BLACK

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
        "accent_color": CYAN,
        "description": "速度快，攻击频率高，适合新手",
        "bullet_count": 1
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
        "accent_color": CYAN,
        "description": "血量高，有护盾技能，生存能力强",
        "bullet_count": 1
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
        "accent_color": ORANGE,
        "description": "攻击力强，追踪导弹技能，伤害高",
        "bullet_count": 2
    }
}

ENEMY_TYPES = {
    "small": {
        "name": "侦察机",
        "health": 20,
        "speed": 4,
        "score": 100,
        "damage": 10,
        "fire_rate": 0,
        "color": (255, 100, 100),
        "size": (25, 25)
    },
    "medium": {
        "name": "战斗机",
        "health": 60,
        "speed": 3,
        "score": 300,
        "damage": 15,
        "fire_rate": 2500,
        "color": (255, 150, 50),
        "size": (40, 40)
    },
    "large": {
        "name": "重型轰炸机",
        "health": 120,
        "speed": 2,
        "score": 500,
        "damage": 25,
        "fire_rate": 2000,
        "color": (200, 50, 50),
        "size": (60, 60)
    },
    "boss": {
        "name": "旗舰BOSS",
        "health": 800,
        "speed": 1,
        "score": 3000,
        "damage": 40,
        "fire_rate": 800,
        "color": (180, 0, 0),
        "size": (90, 90)
    }
}

POWERUP_TYPES = {
    "health": {
        "name": "生命恢复",
        "effect": "health",
        "value": 40,
        "color": GREEN,
        "icon": "+",
        "duration": 0
    },
    "speed": {
        "name": "速度提升",
        "effect": "speed",
        "value": 4,
        "color": YELLOW,
        "icon": "S",
        "duration": 6000
    },
    "fire_rate": {
        "name": "射速提升",
        "effect": "fire_rate",
        "value": 60,
        "color": BLUE,
        "icon": "F",
        "duration": 6000
    },
    "shield": {
        "name": "临时护盾",
        "effect": "shield",
        "value": 80,
        "color": CYAN,
        "icon": "O",
        "duration": 4000
    }
}

LEVELS = [
    {"level": 1, "name": "第一关：新手训练", "enemy_spawn_rate": 1800, "boss_threshold": 4000, "difficulty": 1.0},
    {"level": 2, "name": "第二关：敌袭警报", "enemy_spawn_rate": 1500, "boss_threshold": 10000, "difficulty": 1.3},
    {"level": 3, "name": "第三关：空中绞杀", "enemy_spawn_rate": 1200, "boss_threshold": 20000, "difficulty": 1.6},
    {"level": 4, "name": "第四关：精英围剿", "enemy_spawn_rate": 900, "boss_threshold": 35000, "difficulty": 2.0},
    {"level": 5, "name": "第五关：终极对决", "enemy_spawn_rate": 700, "boss_threshold": 50000, "difficulty": 2.5}
]

MAX_LEVEL = len(LEVELS)

HIGH_SCORE_FILE = "highscore.txt"
