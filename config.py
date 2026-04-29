# 游戏配置文件
import pygame

# 游戏基础设置
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TILE_SIZE = 32

# 地图设置
MAP_WIDTH = 2000
MAP_HEIGHT = 2000
FOG_TILE_SIZE = 32

# 玩家属性
PLAYER_SPEED = 3
PLAYER_MAX_HEALTH = 100
PLAYER_MAX_HUNGER = 100
PLAYER_MAX_THIRST = 100
PLAYER_MAX_STAMINA = 100
PLAYER_MAX_TEMPERATURE = 100
PLAYER_MAX_INFECTION = 100

# 属性衰减速度 (每帧) - 减慢衰减速度，让玩家生存更长时间
# 每帧衰减值 (60帧 = 1秒)
HUNGER_DECAY = 0.008     # 饥饿每秒减少约 0.48，约 3.5 分钟耗尽
THIRST_DECAY = 0.012     # 口渴每秒减少约 0.72，约 2.3 分钟耗尽
STAMINA_REGEN = 0.2      # 体力恢复
TEMPERATURE_DECAY = 0.01 # 体温变化
INFECTION_DECAY = 0.003  # 感染下降

# 背包设置
INVENTORY_SIZE = 36
INVENTORY_COLS = 6
INVENTORY_ROWS = 6
MAX_STACK_SIZE = 99

# 工具耐久度
TOOL_DURABILITY = {
    'fist': 999,
    'stone_axe': 50,
    'iron_axe': 100,
    'stone_pickaxe': 50,
    'iron_pickaxe': 100,
    'wooden_club': 30,
    'iron_sword': 80,
    'bow': 60,
    'gun': 100
}

# 采集时间
GATHER_TIME = {
    'stone': 60,
    'vine': 40,
    'berry': 30,
    'tree': 90,
    'rock': 120,
    'house': 180
}

# 怪物类型
MONSTER_TYPES = {
    'zombie': {
        'health': 50,
        'damage': 10,
        'speed': 1,
        'sight_range': 200,
        'hearing_range': 150
    },
    'wolf': {
        'health': 40,
        'damage': 15,
        'speed': 2,
        'sight_range': 300,
        'hearing_range': 250
    },
    'mutant': {
        'health': 80,
        'damage': 20,
        'speed': 1.5,
        'sight_range': 250,
        'hearing_range': 200
    },
    'night_elite': {
        'health': 120,
        'damage': 25,
        'speed': 2.5,
        'sight_range': 350,
        'hearing_range': 300
    },
    'boss': {
        'health': 500,
        'damage': 40,
        'speed': 1,
        'sight_range': 400,
        'hearing_range': 350
    }
}

# 建筑类型
BUILDING_TYPES = {
    'foundation': {
        'health': 200,
        'cost': {'wood': 10, 'stone': 5}
    },
    'wooden_wall': {
        'health': 150,
        'cost': {'wood': 5}
    },
    'iron_gate': {
        'health': 300,
        'cost': {'iron': 10, 'wood': 5}
    },
    'fence': {
        'health': 80,
        'cost': {'wood': 3}
    },
    'roof': {
        'health': 100,
        'cost': {'wood': 8}
    },
    'storage_box': {
        'health': 120,
        'cost': {'wood': 15}
    },
    'workbench': {
        'health': 100,
        'cost': {'wood': 20, 'stone': 10}
    },
    'farmland': {
        'health': 50,
        'cost': {'wood': 5}
    },
    'campfire': {
        'health': 80,
        'cost': {'wood': 10, 'stone': 5}
    },
    'trap': {
        'health': 50,
        'cost': {'wood': 5, 'vine': 3, 'stone': 2}
    }
}

# 物品类型
ITEM_TYPES = {
    # 食物
    'berry': {'type': 'food', 'hunger': 10, 'thirst': 5, 'health': 0, 'cookable': True},
    'raw_meat': {'type': 'food', 'hunger': 20, 'thirst': 0, 'health': -10, 'cookable': True},
    'cooked_meat': {'type': 'food', 'hunger': 35, 'thirst': 0, 'health': 0, 'cookable': False},
    'canned_food': {'type': 'food', 'hunger': 30, 'thirst': 5, 'health': 0, 'cookable': False},
    
    # 饮品
    'dirty_water': {'type': 'drink', 'hunger': 0, 'thirst': 15, 'health': -5, 'cookable': True},
    'clean_water': {'type': 'drink', 'hunger': 0, 'thirst': 30, 'health': 0, 'cookable': False},
    'soda': {'type': 'drink', 'hunger': 5, 'thirst': 25, 'health': 0, 'cookable': False},
    
    # 药品
    'bandage': {'type': 'medicine', 'health': 20, 'infection': 0, 'bleeding': False},
    'antibiotic': {'type': 'medicine', 'health': 10, 'infection': -30, 'bleeding': False},
    'painkiller': {'type': 'medicine', 'health': 30, 'infection': 0, 'bleeding': False},
    'herb': {'type': 'medicine', 'health': 5, 'infection': -5, 'bleeding': False},
    
    # 建材
    'wood': {'type': 'material'},
    'stone': {'type': 'material'},
    'iron': {'type': 'material'},
    'vine': {'type': 'material'},
    'cloth': {'type': 'material'},
    'scrap': {'type': 'material'},
    
    # 工具
    'stone_axe': {'type': 'tool', 'durability': 50},
    'iron_axe': {'type': 'tool', 'durability': 100},
    'stone_pickaxe': {'type': 'tool', 'durability': 50},
    'iron_pickaxe': {'type': 'tool', 'durability': 100},
    
    # 武器
    'wooden_club': {'type': 'weapon', 'damage': 10, 'range': 50, 'durability': 30},
    'iron_sword': {'type': 'weapon', 'damage': 25, 'range': 60, 'durability': 80},
    'bow': {'type': 'weapon', 'damage': 15, 'range': 300, 'durability': 60},
    'gun': {'type': 'weapon', 'damage': 40, 'range': 400, 'durability': 100},
    
    # 弹药
    'arrow': {'type': 'ammo'},
    'bullet': {'type': 'ammo'},
    
    # 种子
    'seed': {'type': 'seed'}
}

# 合成配方
CRAFTING_RECIPES = {
    # 工具
    'stone_axe': {'wood': 3, 'stone': 2},
    'iron_axe': {'wood': 2, 'iron': 3},
    'stone_pickaxe': {'wood': 3, 'stone': 2},
    'iron_pickaxe': {'wood': 2, 'iron': 3},
    
    # 武器
    'wooden_club': {'wood': 5},
    'iron_sword': {'wood': 2, 'iron': 5},
    'bow': {'wood': 4, 'vine': 3},
    'gun': {'iron': 8, 'scrap': 5, 'cloth': 2},
    
    # 弹药
    'arrow': {'wood': 1, 'stone': 1},
    'bullet': {'iron': 1, 'scrap': 1},
    
    # 药品
    'bandage': {'cloth': 2, 'herb': 1},
    'antibiotic': {'herb': 5, 'scrap': 2},
    
    # 建筑材料（已经是基础材料）
    
    # 其他
    'rope': {'vine': 3},
    'cloth': {'vine': 5}
}

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
DARK_RED = (139, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 100, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
BROWN = (139, 69, 19)
DARK_BROWN = (101, 67, 33)
LIGHT_BROWN = (160, 82, 45)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
PINK = (255, 192, 203)
CYAN = (0, 255, 255)
DARK_BLUE = (0, 0, 139)
LIGHT_BLUE = (173, 216, 230)

# 地形颜色
TERRAIN_COLORS = {
    'grass': (34, 139, 34),
    'forest': (0, 100, 0),
    'water': (30, 144, 255),
    'sand': (210, 180, 140),
    'rock': (169, 169, 169),
    'road': (105, 105, 105),
    'building': (128, 128, 128),
    'ruins': (89, 89, 89)
}

# 难度设置
DIFFICULTY_SETTINGS = {
    'peaceful': {
        'monster_damage_multiplier': 0,
        'monster_speed_multiplier': 0,
        'monster_spawn_rate': 0,
        'resource_spawn_rate': 1.5,
        'stat_decay_multiplier': 0.5
    },
    'normal': {
        'monster_damage_multiplier': 1,
        'monster_speed_multiplier': 1,
        'monster_spawn_rate': 1,
        'resource_spawn_rate': 1,
        'stat_decay_multiplier': 1
    },
    'nightmare': {
        'monster_damage_multiplier': 1.5,
        'monster_speed_multiplier': 1.2,
        'monster_spawn_rate': 1.5,
        'resource_spawn_rate': 0.7,
        'stat_decay_multiplier': 1.3
    }
}

# 时间设置
DAY_LENGTH = 1800  # 30秒一天
NIGHT_START = 0.75  # 75%的时间是白天
DAY_VISION_RANGE = 400
NIGHT_VISION_RANGE = 200

# 天气类型
WEATHER_TYPES = ['sunny', 'cloudy', 'light_rain', 'heavy_rain', 'foggy']
WEATHER_TRANSITION_CHANCE = 0.001

# 事件设置
EVENT_TYPES = ['airdrop', 'plague', 'horde', 'storm']
HORDE_INTERVAL = 7  # 每7天一次尸潮
